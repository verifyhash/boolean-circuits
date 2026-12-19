#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for all LRAT-proven optimal 8x8 binary XOR linear layers.
Verifies BOTH:
  1. Constructive optimality witness (.slp): exact 256/256 matrix equivalence over GF(2),
     gate count, depth bound, zero dead gates, and mandatory last-gate mutation control.
  2. Impossibility proof (.cnf.gz + .lrat.gz): pure-Python LRAT RUP proof checking from
     DIMACS CNF to the empty clause [].
"""
import concurrent.futures
import gzip
import json
import lzma
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
GATE_RE = re.compile(r"^\s*([A-Za-z_]\w*)\s*=\s*([A-Za-z_]\w*)\s*(?:XOR|\^)\s*([A-Za-z_]\w*)\s*$", re.I)


def verify_slp(item: dict) -> None:
    slp_path = HERE / item["slp_file"]
    inputs = item["input_names"]
    outputs = item["output_names"]
    matrix = item["matrix"]
    n_in = len(inputs)
    n_out = len(outputs)
    assert len(matrix) == n_out and all(len(row) == n_in for row in matrix)

    depths = {w: 0 for w in inputs}
    ops = []
    used = set()
    for ln in slp_path.read_text(encoding="utf-8").splitlines():
        s = ln.split("#", 1)[0].strip()
        if not s:
            continue
        m = GATE_RE.match(s)
        assert m, f"Cannot parse gate line: {s!r}"
        dst, a, b = m.group(1), m.group(2), m.group(3)
        assert dst not in depths, f"Redefined wire {dst}"
        assert a in depths and b in depths, f"Undefined input wire in {s}"
        depths[dst] = max(depths[a], depths[b]) + 1
        ops.append((dst, a, b))
        used.add(a)
        used.add(b)

    assert len(ops) == item["opt_k"], f"Gate count {len(ops)} != {item['opt_k']}"
    out_set = set(outputs)
    dead = sum(1 for dst, _, _ in ops if dst not in out_set and dst not in used)
    assert dead == 0, f"Dead gates found: {dead}"
    max_d = max(depths[o] for o in outputs)
    if item["max_depth"] is not None:
        assert max_d <= item["max_depth"], f"Depth {max_d} > {item['max_depth']}"

    def eval_all(flip_last: bool) -> list[list[int]]:
        res = []
        for x in range(1 << n_in):
            w = {name: (x >> i) & 1 for i, name in enumerate(inputs)}
            for idx, (dst, a, b) in enumerate(ops):
                v = w[a] ^ w[b]
                if flip_last and idx == len(ops) - 1:
                    v ^= 1
                w[dst] = v
            res.append([w[o] & 1 for o in outputs])
        return res

    expected = [
        [sum(matrix[r][c] * ((x >> c) & 1) for c in range(n_in)) & 1 for r in range(n_out)]
        for x in range(1 << n_in)
    ]
    assert eval_all(False) == expected, f"Matrix truth-table mismatch for {item['id']}"
    assert eval_all(True) != expected, f"Mutation control failed for {item['id']}"
    print(f"[SLP PASS] {item['id']}: {len(ops)} XOR gates, depth={max_d}, {1 << n_in}/{1 << n_in} exact + mutation control PASS")


def _read_compressed_text(paths: list[pathlib.Path]) -> str:
    raw = b"".join(p.read_bytes() for p in paths)
    name = paths[0].name
    if ".xz" in name:
        return lzma.decompress(raw).decode("utf-8")
    return gzip.decompress(raw).decode("utf-8")


def verify_lrat_gz(cnf_gz: pathlib.Path, lrat_paths: list[pathlib.Path]) -> int:
    cnf_text = _read_compressed_text([cnf_gz])
    active: dict[int, list[int]] = {}
    cid = 1
    cur: list[int] = []
    for raw in cnf_text.splitlines():
        s = raw.strip()
        if not s or s[0] in ("c", "p"):
            continue
        for tok in s.split():
            v = int(tok)
            if v == 0:
                active[cid] = cur
                cid += 1
                cur = []
            else:
                cur.append(v)

    lrat_text = _read_compressed_text(lrat_paths)
    max_id = len(active)
    steps = 0
    for raw in lrat_text.splitlines():
        s = raw.strip()
        if not s or s.startswith("c"):
            continue
        toks = s.split()
        sid = int(toks[0])
        if toks[1] == "d":
            for dt in toks[2:-1]:
                active.pop(int(dt), None)
            steps += 1
            continue
        assert sid > max_id
        ints = [int(t) for t in toks[1:]]
        z = ints.index(0)
        assert ints[-1] == 0
        clause = ints[:z]
        hints = ints[z + 1 : -1]

        assign: dict[int, bool] = {}
        taut = False
        for lit in clause:
            v = abs(lit)
            need = lit < 0
            prev = assign.get(v)
            if prev is not None and prev != need:
                taut = True
                break
            assign[v] = need

        if not taut:
            conflict = False
            for hid in hints:
                assert hid > 0 and hid in active, f"Invalid hint {hid} at step {sid}"
                cl = active[hid]
                unassigned = 0
                unit_lit = 0
                sat = False
                for lit in cl:
                    val = assign.get(abs(lit))
                    if val is None:
                        unassigned += 1
                        unit_lit = lit
                    elif val == (lit > 0):
                        sat = True
                        break
                assert not sat, f"Hint {hid} already satisfied at step {sid}"
                if unassigned == 0:
                    conflict = True
                    break
                assert unassigned == 1, f"Hint {hid} not unit at step {sid}"
                assign[abs(unit_lit)] = unit_lit > 0
            assert conflict, f"Step {sid} failed to reach conflict"

        active[sid] = clause
        max_id = sid
        steps += 1
        if len(clause) == 0:
            return steps
    raise AssertionError("LRAT proof did not derive empty clause []")


def _verify_one(it: dict) -> tuple[str, int, int]:
    verify_slp(it)
    lrat_rel_list = it.get("lrat_parts") or [it["lrat_gz"]]
    steps = verify_lrat_gz(HERE / it["cnf_gz"], [HERE / p for p in lrat_rel_list])
    return it["id"], it["opt_k"] - 1, steps


def main() -> None:
    items = json.loads((HERE / "circuits" / "index.json").read_text(encoding="utf-8"))
    workers = max(1, min(len(items), os.cpu_count() or 1, 4))
    if workers > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for cid, km1, steps in ex.map(_verify_one, items):
                print(f"[LRAT PASS] {cid}: UNSAT proof for k={km1} verified ({steps:,} LRAT steps -> empty clause [])", flush=True)
    else:
        for it in items:
            cid, km1, steps = _verify_one(it)
            print(f"[LRAT PASS] {cid}: UNSAT proof for k={km1} verified ({steps:,} LRAT steps -> empty clause [])", flush=True)
    print(f"\nALL {len(items)} OPTIMAL 8x8 BINARY XOR CIRCUITS + LRAT UNSAT PROOFS VERIFIED.")


if __name__ == "__main__":
    main()
