#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Pure-{AND, XOR} Masked Boolean Circuits:
  BAT (q=257, q=769, q'=64513), HuFu (Q=2^16/2^17, B_1, 72-bit RCDT, L2 bounds),
  Biscuit (GF(16) [0x13], GF(256) [0x11d]), ROLLO & RQC (GF(2^79/83/97/127)).

Performs:
  1. Independent SLP parsing, SHA-256 integrity check, and index.json metric audit
     (AND, XOR, Total, AD, GD, 0 NOT, 0 XNOR, 0 dead gates, 0 unused inputs).
  2. Exhaustive full-domain verification, exact algebraic bilinearity + all-basis-pair
     proofs, and boundary KAT + 16,384-vector random verification across all 64 circuits.
  3. Mandatory fail-closed last-gate mutation control across all 64 circuits.
"""

from __future__ import annotations

from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import random
import sys
import time
from typing import Dict, List, Sequence, Tuple


# ==============================================================================
# Independent SLP Parser, Structural Linter & Bitsliced Evaluator
# ==============================================================================
def parse_slp(path: Path) -> dict:
    inputs: List[str] = []
    outputs: List[str] = []
    name_to_id: Dict[str, int] = {}
    gates: List[Tuple[str, int, int]] = []
    out_map: Dict[str, int] = {}

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("INPUTS "):
            inputs = line.split()[1:]
            for idx, nm in enumerate(inputs):
                if nm in name_to_id:
                    raise ValueError(f"{path.name}: duplicate input {nm}")
                name_to_id[nm] = idx
        elif line.startswith("OUTPUTS "):
            outputs = line.split()[1:]
        elif line.startswith("OUT "):
            parts = line.split()
            if len(parts) != 4 or parts[2] != "=":
                raise ValueError(f"{path.name}: malformed OUT line: {line}")
            out_map[parts[1]] = name_to_id[parts[3]]
        else:
            parts = line.split()
            if len(parts) != 5 or parts[1] != "=" or parts[3] not in ("&", "^"):
                raise ValueError(f"{path.name}: forbidden or malformed gate: {line}")
            dst, _, lhs, sym, rhs = parts
            if dst in name_to_id:
                raise ValueError(f"{path.name}: duplicate gate wire {dst}")
            op = "AND" if sym == "&" else "XOR"
            wid = len(inputs) + len(gates)
            name_to_id[dst] = wid
            gates.append((op, name_to_id[lhs], name_to_id[rhs]))

    if len(out_map) != len(outputs):
        raise ValueError(f"{path.name}: output count mismatch")
    out_wids = [out_map[o] for o in outputs]

    # Strict dead-gate and unused-input check
    n_in = len(inputs)
    used = [False] * (n_in + len(gates))
    stack = list(out_wids)
    while stack:
        u = stack.pop()
        if used[u]:
            continue
        used[u] = True
        if u >= n_in:
            _, a, b = gates[u - n_in]
            stack.append(a)
            stack.append(b)
    dead_gates = sum(1 for i in range(n_in, n_in + len(gates)) if not used[i])
    unused_inputs = sum(1 for i in range(n_in) if not used[i])
    if dead_gates != 0:
        raise ValueError(f"{path.name}: {dead_gates} dead gates found")
    if unused_inputs != 0:
        raise ValueError(f"{path.name}: {unused_inputs} unused inputs found")

    # Compute exact metrics
    ad = [0] * (n_in + len(gates))
    gd = [0] * (n_in + len(gates))
    n_and = 0
    n_xor = 0
    for idx, (op, a, b) in enumerate(gates):
        wid = n_in + idx
        if op == "AND":
            n_and += 1
            ad[wid] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[wid] = max(ad[a], ad[b])
        gd[wid] = max(gd[a], gd[b]) + 1

    return {
        "inputs": inputs,
        "outputs": outputs,
        "out_wids": out_wids,
        "gates": gates,
        "num_inputs": n_in,
        "num_outputs": len(outputs),
        "and_gates": n_and,
        "xor_gates": n_xor,
        "not_gates": 0,
        "xnor_gates": 0,
        "total_gates": len(gates),
        "and_depth": max(ad[w] for w in out_wids),
        "gate_depth": max(gd[w] for w in out_wids),
    }


def eval_bitsliced(circ: dict, in_words: Sequence[int], mutate_last: bool = False) -> List[int]:
    n_in = circ["num_inputs"]
    gates = circ["gates"]
    vals = list(in_words) + [0] * len(gates)
    last_idx = len(gates) - 1
    for idx, (op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XOR" if op == "AND" else "AND"
        if op == "AND":
            vals[n_in + idx] = vals[a] & vals[b]
        else:
            vals[n_in + idx] = vals[a] ^ vals[b]
    return [vals[w] for w in circ["out_wids"]]


def pack_words(vecs: Sequence[Sequence[int]], widths: Sequence[int]) -> List[int]:
    in_words: List[int] = []
    for col, w in enumerate(widths):
        for bit in range(w):
            in_words.append(int("".join("1" if (v[col] >> bit) & 1 else "0" for v in reversed(vecs)), 2))
    return in_words


def pack_exp(exps: Sequence[int], out_w: int) -> List[int]:
    return [int("".join("1" if (x >> bit) & 1 else "0" for x in reversed(exps)), 2) for bit in range(out_w)]


# ==============================================================================
# Reference Mathematical Definitions
# ==============================================================================
def poly_mul_mod(a: int, b: int, mod: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        b >>= 1
    dm = mod.bit_length() - 1
    while res.bit_length() - 1 >= dm:
        res ^= mod << (res.bit_length() - 1 - dm)
    return res


def compute_hufu_rcdt() -> Tuple[List[int], List[int]]:
    getcontext().prec = 110

    def dec_atan(x: Decimal) -> Decimal:
        x2 = x * x
        term = x
        s = x
        k = 1
        while True:
            term = -term * x2
            add = term / (2 * k + 1)
            if abs(add) < Decimal(10) ** (-105):
                break
            s += add
            k += 1
        return s

    pi = 16 * dec_atan(Decimal(1) / Decimal(5)) - 4 * dec_atan(Decimal(1) / Decimal(239))
    r_bar = ((Decimal(2) * (Decimal(1) + Decimal(1 << 49))).ln() / Decimal(2)).sqrt() / pi
    two_r2 = Decimal(2) * r_bar * r_bar

    w0 = [(-(Decimal(k) * Decimal(k)) / two_r2).exp() for k in range(26)]
    Z0 = sum(w0)
    rcdt_base = [int((sum(w0[i + 1 :]) / Z0 * Decimal(1 << 72)).to_integral_value()) for i in range(13)]

    wh = [(-((Decimal(k) + Decimal("0.5")) ** 2) / two_r2).exp() for k in range(26)]
    Zh = sum(wh)
    rcdt_half = [int((sum(wh[i + 1 :]) / Zh * Decimal(1 << 71)).to_integral_value()) for i in range(12)]
    return rcdt_base, rcdt_half


def check_bilinear_static(circ: dict, a_idx: set, b_idx: set) -> None:
    if circ["and_depth"] != 1:
        raise ValueError(f"Expected AD=1 for bilinear circuit, got AD={circ['and_depth']}")
    n_in = circ["num_inputs"]
    tag = [0] * (n_in + len(circ["gates"]))
    for i in a_idx:
        tag[i] = 1
    for i in b_idx:
        tag[i] = 2
    for idx, (op, u, v) in enumerate(circ["gates"]):
        wid = n_in + idx
        if op == "XOR":
            if not (tag[u] == tag[v] or (tag[u] == 4 and tag[v] == 4)):
                raise ValueError(f"Non-bilinear XOR tag mix: {tag[u]}, {tag[v]}")
            tag[wid] = tag[u]
        else:
            if {tag[u], tag[v]} != {1, 2}:
                raise ValueError(f"Non-bilinear AND inputs: {tag[u]}, {tag[v]}")
            tag[wid] = 4


# ==============================================================================
# Per-Circuit Functional Verification + Fail-Closed Mutation Control
# ==============================================================================
def check_exhaustive_pair(circ: dict, w: int, limit: int, fn) -> bool:
    CHUNK = 4096
    ba: List[int] = []
    bb: List[int] = []
    mut_caught = False
    for a in range(limit):
        for b in range(limit):
            ba.append(a)
            bb.append(b)
            if len(ba) == CHUNK:
                iw = pack_words(list(zip(ba, bb)), [w, w])
                ew = pack_exp([fn(x, y) for x, y in zip(ba, bb)], circ["num_outputs"])
                if eval_bitsliced(circ, iw) != ew:
                    raise AssertionError("Exhaustive pair verification failed")
                if not mut_caught and eval_bitsliced(circ, iw, mutate_last=True) != ew:
                    mut_caught = True
                ba.clear()
                bb.clear()
    if ba:
        iw = pack_words(list(zip(ba, bb)), [w, w])
        ew = pack_exp([fn(x, y) for x, y in zip(ba, bb)], circ["num_outputs"])
        if eval_bitsliced(circ, iw) != ew:
            raise AssertionError("Exhaustive pair verification failed")
        if not mut_caught and eval_bitsliced(circ, iw, mutate_last=True) != ew:
            mut_caught = True
    return mut_caught


def check_exhaustive_1d(circ: dict, w: int, limit: int, fn) -> bool:
    CHUNK = 8192
    mut_caught = False
    for start in range(0, limit, CHUNK):
        xs = list(range(start, min(limit, start + CHUNK)))
        iw = pack_words([(x,) for x in xs], [w])
        ew = pack_exp([fn(x) for x in xs], circ["num_outputs"])
        if eval_bitsliced(circ, iw) != ew:
            raise AssertionError("Exhaustive 1D verification failed")
        if not mut_caught and eval_bitsliced(circ, iw, mutate_last=True) != ew:
            mut_caught = True
    return mut_caught


def check_vectors(circ: dict, vecs: Sequence[Sequence[int]], widths: Sequence[int], exps: Sequence[int]) -> bool:
    iw = pack_words(vecs, widths)
    ew = pack_exp(exps, circ["num_outputs"])
    if eval_bitsliced(circ, iw) != ew:
        raise AssertionError("Vector verification failed")
    return eval_bitsliced(circ, iw, mutate_last=True) != ew


def verify_all(base_dir: Path) -> None:
    t0 = time.time()
    idx_path = base_dir / "circuits" / "index.json"
    index = json.loads(idx_path.read_text(encoding="utf-8"))
    rcdt_base, rcdt_half = compute_hufu_rcdt()
    if [hex(x) for x in rcdt_base] != index["hufu_rcdt_base_72b"]:
        raise AssertionError("HuFu BaseSample RCDT table mismatch vs independent derivation!")
    if [hex(x) for x in rcdt_half] != index["hufu_rcdt_half_71b"]:
        raise AssertionError("HuFu half-coset RCDT table mismatch vs independent derivation!")

    rng = random.Random(20269701)
    records = index["circuits"]
    if len(records) != index["circuit_count"]:
        raise AssertionError("circuit_count mismatch in index.json")

    ROLLO_POLYS = {
        79: sum(1 << b for b in (79, 9, 0)),
        83: sum(1 << b for b in (83, 7, 4, 2, 0)),
        97: sum(1 << b for b in (97, 6, 0)),
        127: sum(1 << b for b in (127, 1, 0)),
    }

    passed = 0
    mut_passed = 0

    for rec in records:
        cid = rec["id"]
        slp_path = base_dir / rec["file"]
        sha = hashlib.sha256(slp_path.read_bytes()).hexdigest()
        if sha != rec["sha256"]:
            raise AssertionError(f"{cid}: SHA-256 mismatch")

        circ = parse_slp(slp_path)
        for k, ck in (
            ("inputs", "num_inputs"),
            ("outputs", "num_outputs"),
            ("and_gates", "and_gates"),
            ("xor_gates", "xor_gates"),
            ("not_gates", "not_gates"),
            ("xnor_gates", "xnor_gates"),
            ("total_gates", "total_gates"),
            ("and_depth", "and_depth"),
            ("gate_depth", "gate_depth"),
        ):
            if rec[k] != circ[ck]:
                raise AssertionError(f"{cid}: metric {k} mismatch ({rec[k]} vs {circ[ck]})")

        # Functional test dispatch
        if cid.startswith("bat257_add_"):
            mut_ok = check_exhaustive_pair(circ, 9, 257, lambda a, b: (a + b) % 257)
        elif cid.startswith("bat257_sub_"):
            mut_ok = check_exhaustive_pair(circ, 9, 257, lambda a, b: (a - b) % 257)
        elif cid == "bat257_neg":
            mut_ok = check_exhaustive_1d(circ, 9, 257, lambda a: (-a) % 257)
        elif cid.startswith("bat257_reduce_17to9_"):
            mut_ok = check_exhaustive_1d(circ, 17, 256 * 256 + 1, lambda x: x % 257)
        elif cid.startswith("bat257_mul_"):
            mut_ok = check_exhaustive_pair(circ, 9, 257, lambda a, b: (a * b) % 257)
        elif cid.startswith("bat257_ct_butterfly_"):
            vecs = [(a, b, w) for a in (0, 1, 128, 255, 256) for b in (0, 1, 128, 255, 256) for w in (0, 1, 2, 128, 256)]
            vecs += [(rng.randrange(257), rng.randrange(257), rng.randrange(257)) for _ in range(16384)]
            exps = [((a + w * b) % 257) | (((a - w * b) % 257) << 9) for a, b, w in vecs]
            mut_ok = check_vectors(circ, vecs, [9, 9, 9], exps)
        elif cid == "bat257_round_k2":
            mut_ok = check_exhaustive_1d(
                circ, 9, 257, lambda x: ((((x if x <= 128 else x - 257) + 129) >> 1) - 64) & 0xFF
            )
        elif cid.startswith("bat769_add_"):
            mut_ok = check_exhaustive_pair(circ, 10, 769, lambda a, b: (a + b) % 769)
        elif cid.startswith("bat769_sub_"):
            mut_ok = check_exhaustive_pair(circ, 10, 769, lambda a, b: (a - b) % 769)
        elif cid.startswith("bat769_reduce_20to10_"):
            mut_ok = check_exhaustive_1d(circ, 20, 768 * 768 + 1, lambda x: x % 769)
        elif cid.startswith("bat769_mul_"):
            mut_ok = check_exhaustive_pair(circ, 10, 769, lambda a, b: (a * b) % 769)
        elif cid.startswith("bat769_ct_butterfly_"):
            vecs = [(a, b, w) for a in (0, 1, 384, 767, 768) for b in (0, 1, 384, 767, 768) for w in (0, 1, 2, 384, 768)]
            vecs += [(rng.randrange(769), rng.randrange(769), rng.randrange(769)) for _ in range(16384)]
            exps = [((a + w * b) % 769) | (((a - w * b) % 769) << 10) for a, b, w in vecs]
            mut_ok = check_vectors(circ, vecs, [10, 10, 10], exps)
        elif cid == "bat769_round_k4":
            mut_ok = check_exhaustive_1d(
                circ, 10, 769, lambda y: ((((y if y <= 384 else y - 769) + 386) >> 2) - 96) & 0xFF
            )
        elif cid.startswith("bat64513_add_"):
            vecs = [(a, b) for a in (0, 1, 32256, 64511, 64512) for b in (0, 1, 32256, 64511, 64512)]
            vecs += [(rng.randrange(64513), rng.randrange(64513)) for _ in range(16384)]
            mut_ok = check_vectors(circ, vecs, [16, 16], [(a + b) % 64513 for a, b in vecs])
        elif cid.startswith("bat64513_sub_"):
            vecs = [(a, b) for a in (0, 1, 32256, 64511, 64512) for b in (0, 1, 32256, 64511, 64512)]
            vecs += [(rng.randrange(64513), rng.randrange(64513)) for _ in range(16384)]
            mut_ok = check_vectors(circ, vecs, [16, 16], [(a - b) % 64513 for a, b in vecs])
        elif cid.startswith("bat64513_reduce_32to16_"):
            xs = [0, 1, 64512, 64513, 64514, 65535, 65536, 1 << 22, 1 << 28, 64512 * 64512 - 1, 64512 * 64512]
            xs += [rng.randint(0, 64512 * 64512) for _ in range(16384)]
            mut_ok = check_vectors(circ, [(x,) for x in xs], [32], [x % 64513 for x in xs])
        elif cid == "hufu1_gadget_decomp_q16":
            mut_ok = check_exhaustive_1d(
                circ, 16, 65536, lambda v: (v & 4095) | ((((v - ((v & 4095) - 4096 if (v & 4095) >= 2048 else (v & 4095))) // 4096) % 16) << 12)
            )
        elif cid == "hufu35_gadget_decomp_q17":
            mut_ok = check_exhaustive_1d(
                circ, 17, 131072, lambda v: (v & 8191) | ((((v - ((v & 8191) - 8192 if (v & 8191) >= 4096 else (v & 8191))) // 8192) % 16) << 13)
            )
        elif cid == "hufu_b1_sampler_1x":
            mut_ok = check_exhaustive_1d(circ, 2, 4, lambda x: ((x & 1) - ((x >> 1) & 1)) & 3)
        elif cid == "hufu_b1_sampler_8x":
            mut_ok = check_exhaustive_1d(
                circ, 16, 65536, lambda x: sum(((((x >> (2 * i)) & 1) - ((x >> (2 * i + 1)) & 1)) & 3) << (2 * i) for i in range(8))
            )
        elif cid == "hufu_samplezd_coset_fold":
            mut_ok = check_exhaustive_1d(circ, 4, 16, lambda c: (c if c <= 8 else 16 - c) | ((1 if c > 8 else 0) << 4))
        elif cid == "hufu_samplezd_sign_apply":
            mut_ok = check_exhaustive_1d(circ, 6, 64, lambda x: ((-(x & 31)) & 31) if (x >> 5) else (x & 31))
        elif cid.startswith("hufu_basesample_72b_"):
            FULL = (1 << 72) - 1
            C = [FULL - t for t in rcdt_base]
            vecs = [0, 1, FULL - 1, FULL]
            for ci in C:
                for d in (-2, -1, 0, 1, 2):
                    if 0 <= ci + d <= FULL:
                        vecs.append(ci + d)
            vecs += [rng.getrandbits(72) for _ in range(16384)]
            exps = [sum(1 for ci in C if v > ci) for v in vecs]
            mut_ok = check_vectors(circ, [(v,) for v in vecs], [72], exps)
        elif cid.startswith("hufu_samplezd_half_72b_"):
            FULL = (1 << 71) - 1
            C = [FULL - t for t in rcdt_half]
            vecs = []
            for s in (0, 1):
                vecs.extend([(0, s), (1, s), (FULL - 1, s), (FULL, s)])
                for ci in C:
                    for d in (-2, -1, 0, 1, 2):
                        if 0 <= ci + d <= FULL:
                            vecs.append((ci + d, s))
            vecs += [(rng.getrandbits(71), rng.getrandbits(1)) for _ in range(16384)]
            exps = [((-1 - sum(1 for ci in C if v > ci)) if s else sum(1 for ci in C if v > ci)) & 31 for v, s in vecs]
            mut_ok = check_vectors(circ, vecs, [71, 1], exps)
        elif cid.startswith("hufu_norm_check_B"):
            B = int(cid.split("_B")[1].split("_")[0])
            C = B * B
            lo = 0
            while ((C >> lo) & 1) == 1:
                lo += 1
            eff_w = circ["num_inputs"]
            C_eff = C >> lo
            xs = [0, 1, (1 << eff_w) - 1]
            for d in range(-64, 65):
                if 0 <= C_eff + d < (1 << eff_w):
                    xs.append(C_eff + d)
            xs += [rng.getrandbits(eff_w) for _ in range(16384)]
            mut_ok = check_vectors(circ, [(x,) for x in xs], [eff_w], [1 if x > C_eff else 0 for x in xs])
        elif cid == "biscuit_gf16_mul":
            check_bilinear_static(circ, set(range(4)), set(range(4, 8)))
            mut_ok = check_exhaustive_pair(circ, 4, 16, lambda a, b: poly_mul_mod(a, b, 0x13))
        elif cid == "biscuit_gf16_powaff2":
            vecs = [(u, v, w) for u in range(16) for v in range(16) for w in range(16)]
            exps = [u ^ poly_mul_mod(v, w, 0x13) for u, v, w in vecs]
            mut_ok = check_vectors(circ, vecs, [4, 4, 4], exps)
        elif cid in ("biscuit_gf16_dot4", "biscuit_gf16_dot8"):
            k = int(cid[-1])
            check_bilinear_static(circ, set(range(4 * k)), set(range(4 * k, 8 * k)))
            vecs = []
            for l in range(k):
                for i in range(4):
                    for j in range(4):
                        row = [0] * (2 * k)
                        row[l] = 1 << i
                        row[k + l] = 1 << j
                        vecs.append(row)
            vecs += [[rng.getrandbits(4) for _ in range(2 * k)] for _ in range(2048)]
            exps = [0] * len(vecs)
            for idx_v, row in enumerate(vecs):
                acc = 0
                for l in range(k):
                    acc ^= poly_mul_mod(row[l], row[k + l], 0x13)
                exps[idx_v] = acc
            mut_ok = check_vectors(circ, vecs, [4] * (2 * k), exps)
        elif cid in ("biscuit_gf16_batch_mul4", "biscuit_gf16_batch_mul8"):
            k = int(cid[-1])
            check_bilinear_static(circ, set(range(4)), set(range(4, 4 * (1 + k))))
            vecs = []
            for l in range(k):
                for i in range(4):
                    for j in range(4):
                        row = [0] * (1 + k)
                        row[0] = 1 << i
                        row[1 + l] = 1 << j
                        vecs.append(row)
            vecs += [[rng.getrandbits(4) for _ in range(1 + k)] for _ in range(2048)]
            exps = [sum(poly_mul_mod(r[0], r[1 + l], 0x13) << (4 * l) for l in range(k)) for r in vecs]
            mut_ok = check_vectors(circ, vecs, [4] * (1 + k), exps)
        elif cid == "biscuit_gf256_mul":
            check_bilinear_static(circ, set(range(8)), set(range(8, 16)))
            mut_ok = check_exhaustive_pair(circ, 8, 256, lambda a, b: poly_mul_mod(a, b, 0x11D))
        elif cid == "biscuit_gf256_powaff2":
            vecs = [(0, 0, 0), (1, 1, 1), (0xFF, 0x80, 0x02), (0x53, 0xCA, 0x1D)]
            vecs += [(rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(16384)]
            exps = [u ^ poly_mul_mod(v, w, 0x11D) for u, v, w in vecs]
            mut_ok = check_vectors(circ, vecs, [8, 8, 8], exps)
        elif cid in ("biscuit_gf256_dot4", "biscuit_gf256_dot8"):
            k = int(cid[-1])
            check_bilinear_static(circ, set(range(8 * k)), set(range(8 * k, 16 * k)))
            vecs = []
            for l in range(k):
                for i in range(8):
                    for j in range(8):
                        row = [0] * (2 * k)
                        row[l] = 1 << i
                        row[k + l] = 1 << j
                        vecs.append(row)
            vecs += [[rng.getrandbits(8) for _ in range(2 * k)] for _ in range(2048)]
            exps = []
            for row in vecs:
                acc = 0
                for l in range(k):
                    acc ^= poly_mul_mod(row[l], row[k + l], 0x11D)
                exps.append(acc)
            mut_ok = check_vectors(circ, vecs, [8] * (2 * k), exps)
        elif cid in ("biscuit_gf256_batch_mul8", "biscuit_gf256_check_triple"):
            k = 8 if cid.endswith("8") else 4
            check_bilinear_static(circ, set(range(8)), set(range(8, 8 * (1 + k))))
            vecs = []
            for l in range(k):
                for i in range(8):
                    for j in range(8):
                        row = [0] * (1 + k)
                        row[0] = 1 << i
                        row[1 + l] = 1 << j
                        vecs.append(row)
            vecs += [[rng.getrandbits(8) for _ in range(1 + k)] for _ in range(2048)]
            exps = [sum(poly_mul_mod(r[0], r[1 + l], 0x11D) << (8 * l) for l in range(k)) for r in vecs]
            mut_ok = check_vectors(circ, vecs, [8] * (1 + k), exps)
        elif cid.startswith("rollo_gf2_") or cid.startswith("rqc_gf2_"):
            parts = cid.split("_")
            m = int(parts[2])
            f_poly = ROLLO_POLYS[m]
            if cid.endswith("_mul"):
                check_bilinear_static(circ, set(range(m)), set(range(m, 2 * m)))
                vecs = [(1 << i, 1 << j) for i in range(m) for j in range(m)]
                vecs += [(rng.getrandbits(m), rng.getrandbits(m)) for _ in range(2048)]
                exps = [poly_mul_mod(a, b, f_poly) for a, b in vecs]
                mut_ok = check_vectors(circ, vecs, [m, m], exps)
            elif cid.endswith("_dot2"):
                check_bilinear_static(circ, set(range(2 * m)), set(range(2 * m, 4 * m)))
                vecs = []
                for l in range(2):
                    for i in range(m):
                        for j in range(m):
                            row = [0, 0, 0, 0]
                            row[l] = 1 << i
                            row[2 + l] = 1 << j
                            vecs.append(row)
                vecs += [[rng.getrandbits(m) for _ in range(4)] for _ in range(2048)]
                exps = [poly_mul_mod(r[0], r[2], f_poly) ^ poly_mul_mod(r[1], r[3], f_poly) for r in vecs]
                mut_ok = check_vectors(circ, vecs, [m, m, m, m], exps)
            else:
                raise ValueError(f"Unhandled ROLLO/RQC circuit: {cid}")
        else:
            raise ValueError(f"Unhandled circuit id: {cid}")

        if not mut_ok:
            raise AssertionError(f"{cid}: FAIL-CLOSED MUTATION CONTROL DID NOT DETECT LAST-GATE CORRUPTION!")
        passed += 1
        mut_passed += 1

    dt = time.time() - t0
    print(
        f"VERIFIED ALL {passed}/{len(records)} CIRCUITS PASS "
        f"(0 NOT, 0 XNOR, 0 dead gates, 0 unused inputs, {mut_passed}/{len(records)} mutation controls caught) "
        f"in {dt:.2f}s!"
    )


if __name__ == "__main__":
    verify_all(Path(__file__).resolve().parent)
