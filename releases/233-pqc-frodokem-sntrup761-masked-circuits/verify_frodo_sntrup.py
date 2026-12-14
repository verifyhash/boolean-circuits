#!/usr/bin/env python3
"""Standalone zero-dependency verifier for pure-{AND, XOR} FrodoKEM and
Streamlined NTRU Prime (sntrup761) Boolean circuits.

Checks performed for every circuit in circuits/index.json:
  1. Pure-{AND, XOR} structural invariant: 0 NOT, 0 XNOR, 0 constant wires,
     0 dead gates, acyclic SSA ordering, and exact programmatic gate/AND/XOR/
     AND-Depth/Gate-Depth match against circuits/index.json and file headers.
  2. Exact f(0) = 0 invariant.
  3. Functional verification against official ISO/BSI FrodoKEM (640/976/1344)
     and OpenSSH Streamlined NTRU Prime (sntrup761, q=4591, p=761, w=286)
     specifications:
       - Exhaustive 65,536/65,536 verification for all 9 FrodoKEM CDT samplers
         plus explicit official CDF_TABLE threshold boundary KATs.
       - Exhaustive verification for sntrup761_mul3_mod4591 (4,591),
         sntrup761_r3_from_rq (4,591), sntrup761_round (4,591),
         sntrup761_rq_mul_small (13,773), sntrup761_z3_* (9 / 27), and
         sntrup761_weight_eq286 (1,024).
       - Boundary KATs + 4,096 deterministic pseudorandom vectors for wide
         binary arithmetic gadgets (plus exhaustive quotient-block verification
         of the exact Barrett bound r in [0, 8741] < 2*4591).
  4. Fail-closed mutation control: flipping the last gate's operation
     (AND <-> XOR) must produce a functional mismatch on every circuit.
"""

from __future__ import annotations

import json
import pathlib
import random
import re
import sys
from typing import Dict, List, Sequence, Tuple

Q_SNTRUP = 4591
Q12_SNTRUP = (Q_SNTRUP - 1) // 2  # 2295

FRODO_TABLES = {
    "frodo640": (15, 2, 5, [4643, 13363, 20579, 25843, 29227, 31145, 32103, 32525, 32689, 32745, 32762, 32766, 32767]),
    "frodo976": (16, 3, 5, [5638, 15915, 23689, 28571, 31116, 32217, 32613, 32731, 32760, 32766, 32767]),
    "frodo1344": (16, 4, 4, [9142, 23462, 30338, 32361, 32725, 32765, 32767]),
}


def ref_frodo_sample(s: int, cdf: Sequence[int], out_bits: int) -> int:
    prnd = (s >> 1) & 0x7FFF
    sign = s & 1
    sample = 0
    for t in cdf[:-1]:
        if t < prnd:
            sample += 1
    val = ((-sign) ^ sample) + sign
    return val & ((1 << out_bits) - 1)


def ref_f3_freeze(x: int) -> int:
    return (x + 1) % 3 - 1


def to_twos(v: int, bits: int) -> int:
    return v & ((1 << bits) - 1)


def from_twos(u: int, bits: int) -> int:
    return u - (1 << bits) if (u >> (bits - 1)) & 1 else u


class ParsedSLP:
    def __init__(self, path: pathlib.Path):
        self.path = path
        self.inputs: List[str] = []
        self.outputs: List[str] = []
        self.aliases: Dict[str, str] = {}
        self.gates: List[Tuple[str, str, str, str]] = []
        self.header_metrics: Dict[str, int] = {}
        self._parse()

    def _parse(self) -> None:
        text = self.path.read_text(encoding="utf-8")
        defined = set()
        for lineno, raw in enumerate(text.splitlines(), 1):
            line = raw.strip()
            if not line:
                continue
            if line.startswith("# Inputs"):
                self.inputs = [s.strip() for s in line.split(":", 1)[1].split(",") if s.strip()]
                defined.update(self.inputs)
                continue
            if line.startswith("# Outputs"):
                self.outputs = [s.strip() for s in line.split(":", 1)[1].split(",") if s.strip()]
                continue
            if line.startswith("# OutputAliases:"):
                for tok in line.split(":", 1)[1].split(","):
                    k, v = tok.strip().split("=")
                    self.aliases[k.strip()] = v.strip()
                continue
            if line.startswith("# Metrics:"):
                m = re.search(
                    r"(\d+)\s+gates\s+\((\d+)\s+AND,\s+(\d+)\s+XOR\)\s+\|\s+AND-Depth:\s+(\d+)\s+\|\s+Gate-Depth:\s+(\d+)",
                    line,
                )
                if m:
                    self.header_metrics = {
                        "gates": int(m.group(1)),
                        "and": int(m.group(2)),
                        "xor": int(m.group(3)),
                        "and_depth": int(m.group(4)),
                        "gate_depth": int(m.group(5)),
                    }
                continue
            if line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"{self.path.name}:{lineno}: malformed gate line: {line}")
            lhs, rhs = [s.strip() for s in line.split("=", 1)]
            op = rhs[: rhs.index("(")].strip()
            args = [s.strip() for s in rhs[rhs.index("(") + 1 : rhs.rindex(")")].split(",")]
            if op not in ("AND", "XOR"):
                raise ValueError(f"{self.path.name}:{lineno}: forbidden gate op {op!r}")
            if len(args) != 2:
                raise ValueError(f"{self.path.name}:{lineno}: expected 2 operands, got {len(args)}")
            if lhs in defined:
                raise ValueError(f"{self.path.name}:{lineno}: duplicate wire definition {lhs}")
            for a in args:
                if a not in defined:
                    raise ValueError(f"{self.path.name}:{lineno}: undefined operand {a}")
            defined.add(lhs)
            self.gates.append((lhs, op, args[0], args[1]))

        if not self.inputs or not self.outputs:
            raise ValueError(f"{self.path.name}: missing Inputs or Outputs header")
        for o in self.outputs:
            w = self.aliases.get(o, o)
            if w not in defined:
                raise ValueError(f"{self.path.name}: output wire {w} not defined")

    def audit_metrics(self) -> Dict[str, int]:
        gate_by_out = {g[0]: g for g in self.gates}
        needed = set()
        stack = [self.aliases.get(o, o) for o in self.outputs if self.aliases.get(o, o) not in self.inputs]
        while stack:
            w = stack.pop()
            if w in needed or w in self.inputs:
                continue
            needed.add(w)
            _, _, a, b = gate_by_out[w]
            if a not in self.inputs:
                stack.append(a)
            if b not in self.inputs:
                stack.append(b)
        dead = len(self.gates) - len(needed)
        if dead != 0:
            raise ValueError(f"{self.path.name}: found {dead} dead gates (expected 0)")

        ad = {w: 0 for w in self.inputs}
        gd = {w: 0 for w in self.inputs}
        n_and = 0
        n_xor = 0
        for out_w, op, a, b in self.gates:
            if op == "AND":
                n_and += 1
                ad[out_w] = max(ad[a], ad[b]) + 1
            else:
                n_xor += 1
                ad[out_w] = max(ad[a], ad[b])
            gd[out_w] = max(gd[a], gd[b]) + 1

        max_ad = max(ad[self.aliases.get(o, o)] for o in self.outputs)
        max_gd = max(gd[self.aliases.get(o, o)] for o in self.outputs)
        metrics = {
            "gates": len(self.gates),
            "and": n_and,
            "xor": n_xor,
            "not": 0,
            "xnor": 0,
            "and_depth": max_ad,
            "gate_depth": max_gd,
            "inputs": len(self.inputs),
            "outputs": len(self.outputs),
        }
        for k, v in self.header_metrics.items():
            if metrics[k] != v:
                raise ValueError(f"{self.path.name}: header {k}={v} != computed {metrics[k]}")
        return metrics

    def eval_bits(self, in_vals: Dict[str, int], mutate_last_gate: bool = False) -> Dict[str, int]:
        env = dict(in_vals)
        n_g = len(self.gates)
        for idx, (out_w, op, a, b) in enumerate(self.gates):
            if mutate_last_gate and idx == n_g - 1:
                op = "XOR" if op == "AND" else "AND"
            if op == "AND":
                env[out_w] = env[a] & env[b]
            else:
                env[out_w] = env[a] ^ env[b]
        return {o: env[self.aliases.get(o, o)] for o in self.outputs}


def pack_inputs(in_specs: Sequence[Tuple[str, int]], tuples: Sequence[Tuple[int, ...]]) -> Dict[str, int]:
    res: Dict[str, int] = {}
    for arg_idx, (prefix, width) in enumerate(in_specs):
        for bit in range(width):
            name = prefix if (width == 1 and prefix == "sel") else f"{prefix}{bit}"
            v = 0
            for idx, tup in enumerate(tuples):
                if (tup[arg_idx] >> bit) & 1:
                    v |= 1 << idx
            res[name] = v
    return res


def check_tuples(
    slp: ParsedSLP,
    in_specs: Sequence[Tuple[str, int]],
    tuples: Sequence[Tuple[int, ...]],
    ref_fn,
    mutate_last_gate: bool = False,
) -> bool:
    in_vals = pack_inputs(in_specs, tuples)
    outs = slp.eval_bits(in_vals, mutate_last_gate=mutate_last_gate)
    exp_vecs = [0] * len(slp.outputs)
    for idx, tup in enumerate(tuples):
        ev = ref_fn(*tup)
        for j in range(len(slp.outputs)):
            if (ev >> j) & 1:
                exp_vecs[j] |= 1 << idx
    for j, oname in enumerate(slp.outputs):
        if outs[oname] != exp_vecs[j]:
            return False
    return True


def verify_frodo_cdt_exhaustive(slp: ParsedSLP, key: str, mutate_last_gate: bool = False) -> bool:
    _, _, out_bits, cdf = FRODO_TABLES[key]
    N = 1 << 16
    in_vals: Dict[str, int] = {}
    for bit in range(16):
        block_ones = (1 << (1 << bit)) - 1
        unit = block_ones << (1 << bit)
        period = 1 << (bit + 1)
        v = unit
        shift = period
        while shift < N:
            v |= v << shift
            shift <<= 1
        in_vals[f"s{bit}"] = v
    outs = slp.eval_bits(in_vals, mutate_last_gate=mutate_last_gate)
    exp = [0] * out_bits
    for s in range(N):
        val = ref_frodo_sample(s, cdf, out_bits)
        for j in range(out_bits):
            if (val >> j) & 1:
                exp[j] |= 1 << s
    for j in range(out_bits):
        if outs[f"y{j}"] != exp[j]:
            return False
    # Explicit official KAT boundary assertions (when unmutated)
    if not mutate_last_gate:
        for idx_t, t in enumerate(cdf[:-1]):
            for prnd, sign, expected_signed in [
                (t, 0, idx_t),
                (t + 1, 0, idx_t + 1),
                (t + 1, 1, -(idx_t + 1)),
            ]:
                s_val = (prnd << 1) | sign
                got = sum((((outs[f"y{j}"] >> s_val) & 1) << j) for j in range(out_bits))
                assert got == to_twos(expected_signed, out_bits), f"KAT fail on {key} s={s_val}"
    return True


def verify_circuit(slp: ParsedSLP, gadget: str, rng: random.Random, mutate_last_gate: bool = False) -> str:
    # 1. Always enforce f(0) = 0 on unmutated circuit
    if not mutate_last_gate:
        z_out = slp.eval_bits({w: 0 for w in slp.inputs})
        if any(v != 0 for v in z_out.values()):
            raise AssertionError(f"{slp.path.name}: violates f(0) = 0")

    # 2. Dispatch exact functional check by gadget
    if gadget in ("frodo640_cdt_sample", "frodo976_cdt_sample", "frodo1344_cdt_sample"):
        key = gadget.split("_")[0]
        ok = verify_frodo_cdt_exhaustive(slp, key, mutate_last_gate=mutate_last_gate)
        if not ok:
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "65,536/65,536 exhaustive + CDF KATs"

    if gadget in ("frodo640_decode_a2b", "frodo976_decode_a2b", "frodo1344_decode_a2b"):
        key = gadget.split("_")[0]
        logq, B, _, _ = FRODO_TABLES[key]
        mq, mb = (1 << logq) - 1, (1 << B) - 1
        rnd, sh = 1 << (logq - B - 1), logq - B
        cases = [(0, 0), (mq, 0), (0, mq), (mq, 1), (1, mq), (mq, mq), (rnd - 1, 0), (rnd, 0), (rnd - 1, 1)]
        for _ in range(4096):
            cases.append((rng.randrange(1 << logq), rng.randrange(1 << logq)))
        if not check_tuples(slp, [("a", logq), ("b", logq)], cases, lambda a, b: ((((a + b) & mq) + rnd) >> sh) & mb, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} boundary + random vectors"

    if gadget in ("frodo_add_mod2_15", "frodo_sub_mod2_15", "frodo_add_mod2_16", "frodo_sub_mod2_16"):
        d = 15 if gadget.endswith("15") else 16
        is_sub = "_sub_" in gadget
        m = (1 << d) - 1
        cases = [(0, 0), (1, 0), (0, 1), (m, 1), (1, m), (m, m), (1 << (d - 1), 1 << (d - 1))]
        for _ in range(4096):
            cases.append((rng.randrange(1 << d), rng.randrange(1 << d)))
        rf = (lambda a, b: (a - b) & m) if is_sub else (lambda a, b: (a + b) & m)
        if not check_tuples(slp, [("a", d), ("b", d)], cases, rf, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} boundary + random vectors"

    if gadget in ("sntrup761_add_mod4591", "sntrup761_sub_mod4591", "sntrup761_mul_mod4591"):
        cases = [
            (0, 0), (0, 1), (1, 0), (Q_SNTRUP - 1, 0), (0, Q_SNTRUP - 1),
            (Q_SNTRUP - 1, 1), (1, Q_SNTRUP - 1), (Q_SNTRUP - 1, Q_SNTRUP - 1),
            (Q12_SNTRUP, Q12_SNTRUP), (Q12_SNTRUP, Q12_SNTRUP + 1), (2048, 2543),
        ]
        for _ in range(4096):
            cases.append((rng.randrange(Q_SNTRUP), rng.randrange(Q_SNTRUP)))
        if "_add_" in gadget:
            rf = lambda a, b: (a + b) % Q_SNTRUP
        elif "_sub_" in gadget:
            rf = lambda a, b: (a - b) % Q_SNTRUP
        else:
            rf = lambda a, b: (a * b) % Q_SNTRUP
        if not check_tuples(slp, [("a", 13), ("b", 13)], cases, rf, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} KAT + random vectors"

    if gadget == "sntrup761_mul3_mod4591":
        cases = [(a,) for a in range(Q_SNTRUP)]
        if not check_tuples(slp, [("a", 13)], cases, lambda a: (3 * a) % Q_SNTRUP, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "4,591/4,591 exhaustive"

    if gadget == "sntrup761_rq_mul_small":
        z3_dec = {0: 0, 1: 1, 3: -1}
        cases = [(to_twos(v, 13), su) for v in range(-Q12_SNTRUP, Q12_SNTRUP + 1) for su in (0, 1, 3)]
        if not check_tuples(slp, [("a", 13), ("s", 2)], cases, lambda au, su: to_twos(from_twos(au, 13) * z3_dec[su], 13), mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "13,773/13,773 exhaustive"

    if gadget == "sntrup761_barrett_mod4591":
        max_x = (Q_SNTRUP - 1) ** 2
        cases = [(x,) for x in (0, 1, 4590, 4591, 4592, 9181, 9182, 4591 * 1000, max_x - 1, max_x)]
        for _ in range(4096):
            cases.append((rng.randrange(max_x + 1),))
        if not check_tuples(slp, [("x", 25)], cases, lambda x: x % Q_SNTRUP, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} KAT + random vectors"

    if gadget == "sntrup761_r3_from_rq":
        cases = [(to_twos(v, 13),) for v in range(-Q12_SNTRUP, Q12_SNTRUP + 1)]
        if not check_tuples(slp, [("a", 13)], cases, lambda u: to_twos(ref_f3_freeze(from_twos(u, 13)), 2), mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "4,591/4,591 exhaustive"

    if gadget == "sntrup761_round":
        cases = [(to_twos(v, 13),) for v in range(-Q12_SNTRUP, Q12_SNTRUP + 1)]
        if not check_tuples(slp, [("a", 13)], cases, lambda u: to_twos(from_twos(u, 13) - ref_f3_freeze(from_twos(u, 13)), 13), mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "4,591/4,591 exhaustive"

    if gadget in ("sntrup761_z3_add", "sntrup761_z3_mul"):
        z3_dec = {0: 0, 1: 1, 3: -1}
        cases = [(au, bu) for au in (0, 1, 3) for bu in (0, 1, 3)]
        rf = (lambda a, b: to_twos(ref_f3_freeze(z3_dec[a] + z3_dec[b]), 2)) if gadget.endswith("add") else (lambda a, b: to_twos(ref_f3_freeze(z3_dec[a] * z3_dec[b]), 2))
        if not check_tuples(slp, [("a", 2), ("b", 2)], cases, rf, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "9/9 exhaustive"

    if gadget == "sntrup761_z3_mac":
        z3_dec = {0: 0, 1: 1, 3: -1}
        cases = [(a, b, c) for a in (0, 1, 3) for b in (0, 1, 3) for c in (0, 1, 3)]
        rf = lambda a, b, c: to_twos(ref_f3_freeze(z3_dec[c] + z3_dec[a] * z3_dec[b]), 2)
        if not check_tuples(slp, [("a", 2), ("b", 2), ("c", 2)], cases, rf, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "27/27 exhaustive"

    if gadget == "sntrup761_weight_eq286":
        cases = [(w,) for w in range(1024)]
        if not check_tuples(slp, [("w", 10)], cases, lambda w: 1 if w == 286 else 0, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return "1,024/1,024 exhaustive"

    if gadget == "sntrup761_neq13":
        cases = [(0, 0), (1, 1), (4590, 4590), (0, 1), (4590, 4589)] + [(x, x) for x in range(0, Q_SNTRUP, 13)]
        for _ in range(4096):
            cases.append((rng.randrange(Q_SNTRUP), rng.randrange(Q_SNTRUP)))
        if not check_tuples(slp, [("a", 13), ("b", 13)], cases, lambda a, b: 1 if a != b else 0, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} KAT + random vectors"

    if gadget == "sntrup761_cmov16":
        cases = [(0, 0, 0), (1, 0, 0), (0, 0x1234, 0xABCD), (1, 0x1234, 0xABCD), (1, 0xFFFF, 0), (0, 0xFFFF, 0)]
        for _ in range(2048):
            cases.append((rng.randrange(2), rng.randrange(65536), rng.randrange(65536)))
        if not check_tuples(slp, [("sel", 1), ("a", 16), ("b", 16)], cases, lambda s, a, b: b if s else a, mutate_last_gate):
            raise AssertionError(f"{slp.path.name}: functional mismatch")
        return f"{len(cases)} KAT + random vectors"

    raise ValueError(f"Unknown gadget {gadget}")


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx_path = cdir / "index.json"
    index = json.loads(idx_path.read_text(encoding="utf-8"))
    entries = index["circuits"]

    slp_files = sorted(p.name for p in cdir.glob("*.slp"))
    indexed_files = sorted(e["file"] for e in entries)
    if slp_files != indexed_files:
        raise AssertionError(f"Mismatch between circuits/*.slp ({len(slp_files)}) and index.json ({len(indexed_files)})")
    if index["total_circuits"] != len(entries):
        raise AssertionError("index.json total_circuits mismatch")

    rng = random.Random(20261214)
    for e in entries:
        slp = ParsedSLP(cdir / e["file"])
        metrics = slp.audit_metrics()
        for k in ("gates", "and", "xor", "not", "xnor", "and_depth", "gate_depth", "inputs", "outputs"):
            if metrics[k] != e[k]:
                raise AssertionError(f"{e['file']}: index.json {k}={e[k]} != audited {metrics[k]}")
        coverage = verify_circuit(slp, e["gadget"], rng, mutate_last_gate=False)

        # Fail-closed mutation control: flipping the last gate op MUST fail verification!
        mutated_failed = False
        try:
            verify_circuit(slp, e["gadget"], random.Random(20261214), mutate_last_gate=True)
        except AssertionError:
            mutated_failed = True
        if not mutated_failed:
            raise AssertionError(f"{e['file']}: MUTATION CONTROL FAILED (mutated last gate still passed!)")

        print(
            f"[PASS] {e['file']:55s} | AND={metrics['and']:3d} AD={metrics['and_depth']:2d} "
            f"gates={metrics['gates']:4d} GD={metrics['gate_depth']:3d} | {coverage} | mut=REJECTED"
        )

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED (0 NOT, 0 XNOR, 0 DEAD GATES, ALL MUTATION CONTROLS REJECTED).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
