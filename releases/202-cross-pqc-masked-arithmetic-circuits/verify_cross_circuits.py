#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for NIST PQC Round-2 CROSS v2.2 Boolean circuits.

Checks every circuit listed in circuits/index.json for:
  1. Strict {AND, XOR} or {AND, XOR, XNOR} basis (0 NOT, 0 OR, 0 constants),
     topological ordering, 0 duplicate gates, 0 identical-operand gates, and 0 dead gates.
  2. Exact programmatic agreement of gate counts, Gate Depth (GD), and AND-Depth (AD)
     with circuits/index.json and filename tags.
  3. 100% exhaustive functional equivalence over the entire domain of every circuit
     (including official CROSS v2.2 RESTR_G_GEN power-of-two KATs and double-zero inputs).
  4. Fail-closed last-gate mutation control (mutating the final gate must fail).
"""

import json
import pathlib
import re
import sys
import time
from typing import Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"
INDEX_PATH = CIRCUITS_DIR / "index.json"

# Official CROSS v2.2 (NIST PQC Round 2) parameters
CROSS_RSDP_P = 127
CROSS_RSDP_Z = 7
CROSS_RSDP_G = 2

CROSS_RSDPG_P = 509
CROSS_RSDPG_Z = 127
CROSS_RSDPG_G = 16

# Official CROSS v2.2 fp_arith.h precomputed powers 16^(2^i) mod 509 for i in {0..6}
CROSS_RSDPG_POW2_KATS = {
    0: 1,
    1: 16,
    2: 256,
    4: 384,
    8: 355,
    16: 302,
    32: 93,
    64: 505,
    127: 1,  # double-zero representation in Z_127
}

GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*([A-Za-z0-9_]+)\s+(AND|XOR|XNOR)\s+([A-Za-z0-9_]+)$")
TAG_RE = re.compile(r"_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$")


def parse_slp(path: pathlib.Path) -> dict:
    inputs: List[str] = []
    outputs: List[str] = []
    gates: List[Tuple[str, str, str, str]] = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if line.startswith("# Inputs"):
                inputs = line.split(":", 1)[1].strip().split()
            elif line.startswith("# Outputs"):
                outputs = line.split(":", 1)[1].strip().split()
            continue
        m = GATE_RE.match(line)
        if not m:
            raise ValueError(f"{path.name}: invalid gate line: {line!r}")
        dst, a, op, b = m.groups()
        gates.append((dst, op, a, b))

    if not inputs or not outputs:
        raise ValueError(f"{path.name}: missing Inputs/Outputs header")

    # Topological ordering & uniqueness checks
    wire_to_idx: Dict[str, int] = {}
    for i, name in enumerate(inputs):
        if name in wire_to_idx:
            raise ValueError(f"{path.name}: duplicate input {name}")
        wire_to_idx[name] = i
    n_in = len(inputs)

    parsed_gates: List[Tuple[str, int, int]] = []
    seen_canonical = set()
    gd = [0] * (n_in + len(gates))
    ad = [0] * (n_in + len(gates))
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}

    for g_i, (dst, op, a_name, b_name) in enumerate(gates):
        if dst in wire_to_idx:
            raise ValueError(f"{path.name}: wire redefined: {dst}")
        if a_name not in wire_to_idx or b_name not in wire_to_idx:
            raise ValueError(f"{path.name}: undefined operand in {dst} = {a_name} {op} {b_name}")
        ai = wire_to_idx[a_name]
        bi = wire_to_idx[b_name]
        if ai == bi:
            raise ValueError(f"{path.name}: identical operands in {dst} = {a_name} {op} {b_name}")
        canon = (op, min(ai, bi), max(ai, bi))
        if canon in seen_canonical:
            raise ValueError(f"{path.name}: duplicate gate {dst} = {a_name} {op} {b_name}")
        seen_canonical.add(canon)

        widx = n_in + g_i
        wire_to_idx[dst] = widx
        parsed_gates.append((op, ai, bi))
        counts[op] += 1
        gd[widx] = max(gd[ai], gd[bi]) + 1
        ad[widx] = max(ad[ai], ad[bi]) + (1 if op == "AND" else 0)

    out_indices = []
    for oname in outputs:
        if oname not in wire_to_idx:
            raise ValueError(f"{path.name}: missing output wire {oname}")
        out_indices.append(wire_to_idx[oname])

    # Backward reachability for dead-gate and unused-input checks
    live = [False] * (n_in + len(parsed_gates))
    stack = list(out_indices)
    while stack:
        u = stack.pop()
        if live[u]:
            continue
        live[u] = True
        if u >= n_in:
            _, ai, bi = parsed_gates[u - n_in]
            if not live[ai]:
                stack.append(ai)
            if not live[bi]:
                stack.append(bi)

    dead_gates = sum(1 for g_i in range(len(parsed_gates)) if not live[n_in + g_i])
    unused_inputs = sum(1 for i in range(n_in) if not live[i])
    if dead_gates != 0:
        raise ValueError(f"{path.name}: found {dead_gates} dead gates")
    if unused_inputs != 0:
        raise ValueError(f"{path.name}: found {unused_inputs} unused inputs")

    return {
        "inputs": inputs,
        "outputs": outputs,
        "out_indices": out_indices,
        "gates": parsed_gates,
        "total_gates": len(parsed_gates),
        "and_gates": counts["AND"],
        "xor_gates": counts["XOR"],
        "xnor_gates": counts["XNOR"],
        "not_gates": 0,
        "gate_depth": max(gd[u] for u in out_indices),
        "and_depth": max(ad[u] for u in out_indices),
    }


def eval_vec(circ: dict, in_vecs: List[int], mask: int, mutate_last: bool = False) -> List[int]:
    n_in = len(circ["inputs"])
    gates = circ["gates"]
    n_g = len(gates)
    vals = list(in_vecs) + [0] * n_g
    for g_i, (op, ai, bi) in enumerate(gates):
        if mutate_last and g_i == n_g - 1:
            op = "XOR" if op in ("AND", "XNOR") else "AND"
        if op == "AND":
            vals[n_in + g_i] = vals[ai] & vals[bi]
        elif op == "XOR":
            vals[n_in + g_i] = vals[ai] ^ vals[bi]
        elif op == "XNOR":
            vals[n_in + g_i] = (vals[ai] ^ vals[bi]) ^ mask
    return [vals[u] for u in circ["out_indices"]]


def check_1var_exhaustive(circ: dict, n_in: int, n_out: int, fn, kats: Dict[int, int] = None, mutate_last: bool = False) -> bool:
    N = 1 << n_in
    mask = (1 << N) - 1
    in_vecs = [0] * n_in
    for x in range(N):
        for i in range(n_in):
            if (x >> i) & 1:
                in_vecs[i] |= (1 << x)
    out_vecs = eval_vec(circ, in_vecs, mask, mutate_last=mutate_last)
    for x in range(N):
        got = sum(((out_vecs[i] >> x) & 1) << i for i in range(n_out))
        exp = fn(x)
        if got != exp:
            return False
        if kats and x in kats and got != kats[x]:
            return False
    return True


def check_2var_exhaustive(circ: dict, na: int, nb: int, n_out: int, dom_a: int, dom_b: int, fn, mutate_last: bool = False) -> bool:
    chunk = 4096
    pairs = [(a, b) for a in range(dom_a) for b in range(dom_b)]
    for start in range(0, len(pairs), chunk):
        batch = pairs[start:start + chunk]
        m = len(batch)
        mask = (1 << m) - 1
        in_vecs = [0] * (na + nb)
        exp_vecs = [0] * n_out
        for idx, (a, b) in enumerate(batch):
            bit = 1 << idx
            for i in range(na):
                if (a >> i) & 1:
                    in_vecs[i] |= bit
            for j in range(nb):
                if (b >> j) & 1:
                    in_vecs[na + j] |= bit
            y = fn(a, b)
            for k in range(n_out):
                if (y >> k) & 1:
                    exp_vecs[k] |= bit
        out_vecs = eval_vec(circ, in_vecs, mask, mutate_last=mutate_last)
        for k in range(n_out):
            if out_vecs[k] != exp_vecs[k]:
                return False
    return True


def verify_functional(name: str, circ: dict, mutate_last: bool = False) -> Tuple[bool, str]:
    if name.startswith("cross_exp509_"):
        ok = check_1var_exhaustive(
            circ, 7, 9,
            lambda x: pow(CROSS_RSDPG_G, x % CROSS_RSDPG_Z, CROSS_RSDPG_P),
            kats=CROSS_RSDPG_POW2_KATS,
            mutate_last=mutate_last,
        )
        return ok, "128/128 exhaustive + CROSS v2.2 KATs"
    if name.startswith("cross_exp127_"):
        ok = check_1var_exhaustive(
            circ, 3, 7,
            lambda e: pow(CROSS_RSDP_G, e % CROSS_RSDP_Z, CROSS_RSDP_P),
            kats={0: 1, 1: 2, 2: 4, 3: 8, 4: 16, 5: 32, 6: 64, 7: 1},
            mutate_last=mutate_last,
        )
        return ok, "8/8 exhaustive + double-zero KAT"
    if name.startswith("cross_mulexp127_"):
        ok = check_2var_exhaustive(
            circ, 7, 3, 7, 127, 8,
            lambda a, e: (a * pow(CROSS_RSDP_G, e % CROSS_RSDP_Z, CROSS_RSDP_P)) % CROSS_RSDP_P,
            mutate_last=mutate_last,
        )
        return ok, "1,016/1,016 exhaustive"
    if name.startswith("cross_addmod7_"):
        ok = check_2var_exhaustive(circ, 3, 3, 3, 7, 7, lambda a, b: (a + b) % 7, mutate_last=mutate_last)
        return ok, "49/49 exhaustive"
    if name.startswith("cross_addmod127_"):
        ok = check_2var_exhaustive(circ, 7, 7, 7, 127, 127, lambda a, b: (a + b) % 127, mutate_last=mutate_last)
        return ok, "16,129/16,129 exhaustive"
    if name.startswith("cross_addmod509_"):
        ok = check_2var_exhaustive(circ, 9, 9, 9, 509, 509, lambda a, b: (a + b) % 509, mutate_last=mutate_last)
        return ok, "259,081/259,081 exhaustive"
    if name.startswith("cross_mulmod127_"):
        ok = check_2var_exhaustive(circ, 7, 7, 7, 127, 127, lambda a, b: (a * b) % 127, mutate_last=mutate_last)
        return ok, "16,129/16,129 exhaustive"
    if name.startswith("cross_mulmod509_"):
        ok = check_2var_exhaustive(circ, 9, 9, 9, 509, 509, lambda a, b: (a * b) % 509, mutate_last=mutate_last)
        return ok, "259,081/259,081 exhaustive"
    raise ValueError(f"Unknown circuit prefix: {name}")


def main() -> int:
    t0 = time.time()
    index = json.loads(INDEX_PATH.read_text())
    entries = index["circuits"]
    print(f"Verifying {len(entries)} CROSS v2.2 Boolean circuits from circuits/index.json...")

    # Sanity-check CROSS v2.2 KAT table directly against number theory
    for k, v in CROSS_RSDPG_POW2_KATS.items():
        assert pow(CROSS_RSDPG_G, k % CROSS_RSDPG_Z, CROSS_RSDPG_P) == v

    for entry in entries:
        name = entry["name"]
        fpath = CIRCUITS_DIR / entry["file"]
        if not fpath.exists():
            raise FileNotFoundError(f"Missing circuit file: {fpath}")

        circ = parse_slp(fpath)

        # Verify filename metric tags
        tm = TAG_RE.search(entry["file"])
        if not tm:
            raise ValueError(f"Filename missing metric tags: {entry['file']}")
        fg, fa, fgd, fad = map(int, tm.groups())
        if (fg, fa, fgd, fad) != (circ["total_gates"], circ["and_gates"], circ["gate_depth"], circ["and_depth"]):
            raise AssertionError(f"{name}: filename tags mismatch parsed metrics")

        # Verify index.json exact equality
        for key in ("total_gates", "and_gates", "xor_gates", "xnor_gates", "not_gates", "gate_depth", "and_depth"):
            if entry[key] != circ[key]:
                raise AssertionError(f"{name}: index.json {key}={entry[key]} != parsed {circ[key]}")
        if entry["inputs"] != len(circ["inputs"]) or entry["outputs"] != len(circ["outputs"]):
            raise AssertionError(f"{name}: I/O width mismatch")
        if circ["not_gates"] != 0:
            raise AssertionError(f"{name}: nonzero NOT gates")

        # Pure {AND, XOR} enforcement on zero-preserving primitives
        if not name.startswith(("cross_exp509_", "cross_exp127_")):
            if circ["xnor_gates"] != 0:
                raise AssertionError(f"{name}: expected 0 XNOR gates for zero-preserving primitive")

        # 100% exhaustive functional verification
        ok, desc = verify_functional(name, circ, mutate_last=False)
        if not ok:
            raise AssertionError(f"{name}: functional verification FAILED")

        # Fail-closed last-gate mutation control
        mut_ok, _ = verify_functional(name, circ, mutate_last=True)
        if mut_ok:
            raise AssertionError(f"{name}: last-gate mutation control UNEXPECTEDLY PASSED")

        print(
            f"  [PASS] {name:25s} | Total={circ['total_gates']:4d} | AND={circ['and_gates']:3d} | "
            f"XOR={circ['xor_gates']:4d} | XNOR={circ['xnor_gates']:1d} | NOT=0 | "
            f"GD={circ['gate_depth']:2d} | AD={circ['and_depth']:2d} | {desc} | mut=FAIL_OK"
        )

    print(f"ALL {len(entries)} CIRCUITS VERIFIED 100% EXHAUSTIVELY (0 NOT, 0 DEAD, MUTATION CONTROL PASSED) in {time.time() - t0:.2f}s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
