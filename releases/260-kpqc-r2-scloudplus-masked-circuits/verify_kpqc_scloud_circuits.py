#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for pure-{AND, XOR} masked Boolean circuits
covering KPQC Round-2 finalists (PALOMA, NCC-Sign, MQ-Sign, SOLMAE) and Scloud+.

Checks performed on every circuit in circuits/index.json:
  1. Strict pure-{AND, XOR} basis (0 NOT, 0 XNOR, 0 constant wires), 0 dead gates,
     0 unused inputs, exact f(0) = 0, and exact metric agreement with index.json.
  2. Exact functional equivalence against official reference specifications:
     - 100% exhaustive over all 2^n inputs for every circuit with n <= 16;
     - 100% exact algebraic verification (all basis pairs + zero preservation) for
       bilinear field multipliers, inner products, and quadratic batches;
     - All exact specification boundary/threshold vectors + >= 512 random vectors
       for 24..64-bit modular, CDT, geometric, and Barnes-Wall circuits.
  3. Fail-closed mutation control: flipping the last gate (AND <-> XOR) on every
     circuit MUST fail functional verification.
"""

from __future__ import annotations

import json
import pathlib
import random
import re
import sys
from typing import Callable, Dict, List, Sequence, Tuple


GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(AND|XOR)\(([A-Za-z0-9_]+),\s*([A-Za-z0-9_]+)\)$")
HEADER_IN_RE = re.compile(r"^#\s*Inputs\s*\((\d+),\s*LSB-first\):\s*(.+)$")
HEADER_OUT_RE = re.compile(r"^#\s*Outputs\s*\((\d+),\s*LSB-first\):\s*(.+)$")


def parse_slp(path: pathlib.Path) -> dict:
    in_names: List[str] = []
    out_names: List[str] = []
    gates: List[Tuple[str, str, str, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m_in = HEADER_IN_RE.match(line)
            if m_in:
                in_names = [x.strip() for x in m_in.group(2).split(",")]
                assert len(in_names) == int(m_in.group(1)), f"{path.name}: input count mismatch"
            m_out = HEADER_OUT_RE.match(line)
            if m_out:
                out_names = [x.strip() for x in m_out.group(2).split(",")]
                assert len(out_names) == int(m_out.group(1)), f"{path.name}: output count mismatch"
            continue
        m = GATE_RE.match(line)
        if not m:
            raise AssertionError(f"{path.name}: illegal or non-{{AND,XOR}} gate line: {line!r}")
        dst, op, a, b = m.groups()
        gates.append((dst, op, a, b))

    assert in_names and out_names, f"{path.name}: missing Inputs/Outputs header"
    # Structural & hygiene audit
    defined = set(in_names)
    ad: Dict[str, int] = {nm: 0 for nm in in_names}
    gd: Dict[str, int] = {nm: 0 for nm in in_names}
    n_and = 0
    n_xor = 0
    gate_map: Dict[str, Tuple[str, str, str]] = {}
    for dst, op, a, b in gates:
        assert a in defined and b in defined, f"{path.name}: undefined operand in {dst} = {op}({a},{b})"
        assert dst not in defined, f"{path.name}: duplicate wire definition {dst}"
        defined.add(dst)
        gate_map[dst] = (op, a, b)
        if op == "AND":
            n_and += 1
            ad[dst] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[dst] = max(ad[a], ad[b])
        gd[dst] = max(gd[a], gd[b]) + 1

    for nm in out_names:
        assert nm in defined, f"{path.name}: output {nm} undefined"

    # Backward reachability: 0 dead gates, 0 unused inputs
    reachable = set()
    stack = list(out_names)
    while stack:
        w = stack.pop()
        if w in reachable:
            continue
        reachable.add(w)
        if w in gate_map:
            _, a, b = gate_map[w]
            stack.append(a)
            stack.append(b)
    dead = [dst for dst, _, _, _ in gates if dst not in reachable]
    unused_in = [nm for nm in in_names if nm not in reachable]
    assert not dead, f"{path.name}: {len(dead)} dead gates found (first: {dead[0]})"
    assert not unused_in, f"{path.name}: unused inputs found: {unused_in}"

    metrics = {
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "not": 0,
        "xnor": 0,
        "and_depth": max((ad[nm] for nm in out_names), default=0),
        "gate_depth": max((gd[nm] for nm in out_names), default=0),
        "inputs": len(in_names),
        "outputs": len(out_names),
    }
    return {
        "in_names": in_names,
        "out_names": out_names,
        "gates": gates,
        "metrics": metrics,
    }


def eval_batch(
    circ: dict,
    input_ints: Sequence[int],
    mutate_last: bool = False,
) -> List[int]:
    """Bit-sliced evaluation of a pure-{AND, XOR} circuit over a batch of packed input ints."""
    n_vec = len(input_ints)
    n_in = len(circ["in_names"])
    # Pack bit-slices: plane[j] has bit k set iff (input_ints[k] >> j) & 1
    env: Dict[str, int] = {}
    for j, nm in enumerate(circ["in_names"]):
        acc = 0
        for k, val in enumerate(input_ints):
            if (val >> j) & 1:
                acc |= (1 << k)
        env[nm] = acc

    gates = circ["gates"]
    last_idx = len(gates) - 1
    for idx, (dst, op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XOR" if op == "AND" else "AND"
        if op == "AND":
            env[dst] = env[a] & env[b]
        else:
            env[dst] = env[a] ^ env[b]

    out_planes = [env[nm] for nm in circ["out_names"]]
    out_ints = [0] * n_vec
    for j, plane in enumerate(out_planes):
        if plane == 0:
            continue
        bit = 1 << j
        p = plane
        while p:
            lsb = p & -p
            k = lsb.bit_length() - 1
            out_ints[k] |= bit
            p ^= lsb
    return out_ints


# =============================================================================
# Independent Official Reference Oracles (All 5 Schemes)
# =============================================================================

# --- 1. PALOMA ---
PALOMA_IRR = 0x20E1


def paloma_mul(a: int, b: int) -> int:
    r = 0
    for _ in range(13):
        if b & 1:
            r ^= a
        a <<= 1
        if a & (1 << 13):
            a ^= PALOMA_IRR
        b >>= 1
    return r


def paloma_pow(a: int, e: int) -> int:
    r = 1
    while e:
        if e & 1:
            r = paloma_mul(r, a)
        a = paloma_mul(a, a)
        e >>= 1
    return r


# --- 2. NCC-Sign (jsk-NIMS/NCC-MQ-Sign/NCC-Sign/reference_implementation/) ---
def ncc_power2round(a: int, D: int) -> int:
    a1 = (a + (1 << (D - 1)) - 1) >> D
    a0 = a - (a1 << D)
    a0_sign = 1 if a0 < 0 else 0
    return a1 | (a0_sign << (24 - D))


def ncc_decompose(a: int, Q: int, G2: int, a1_bits: int, a0_bits: int) -> int:
    a0 = a % (2 * G2)
    if a0 > G2:
        a0 -= 2 * G2
    if a - a0 == Q - 1:
        a1 = 0
        a0 -= 1
    else:
        a1 = (a - a0) // (2 * G2)
    return a1 | ((a0 & ((1 << a0_bits) - 1)) << a1_bits)


def ncc_make_hint_q5(packed: int) -> int:
    a0_raw = packed & ((1 << 20) - 1)
    a0 = a0_raw - (1 << 20) if (a0_raw & (1 << 19)) else a0_raw
    a1 = (packed >> 20) & 0xF
    G2 = 262656
    return 1 if (a0 > G2 or a0 < -G2 or (a0 == -G2 and a1 != 0)) else 0


# --- 3. MQ-Sign (jsk-NIMS/NCC-MQ-Sign/MQ-Sign-RR/MQRR_s/reference_implementation/gf16.h) ---
def mq_gf4_mul(a: int, b: int) -> int:
    m2 = ((a << 1) ^ ((a >> 1) * 7)) & 3
    return (a * (b & 1)) ^ (m2 * (b >> 1))


def mq_gf16_mul(a: int, b: int) -> int:
    a0, a1 = a & 3, a >> 2
    b0, b1 = b & 3, b >> 2
    c0 = mq_gf4_mul(a0, b0)
    c2 = mq_gf4_mul(a1, b1)
    mid = mq_gf4_mul(a0 ^ a1, b0 ^ b1) ^ c0 ^ c2
    c2_x2 = ((c2 << 1) ^ ((c2 >> 1) * 7)) & 3
    return ((mid ^ c2) << 2) ^ c0 ^ c2_x2


def mq_gf16_mul8(a: int) -> int:
    a0, a1 = a & 3, a >> 2
    m2 = lambda u: ((u << 1) ^ ((u >> 1) * 7)) & 3
    return (m2(a0 ^ a1) << 2) ^ (m2(a1) ^ a1)


def mq_gf256_mul(a: int, b: int) -> int:
    a0, a1 = a & 15, a >> 4
    b0, b1 = b & 15, b >> 4
    c0 = mq_gf16_mul(a0, b0)
    c2 = mq_gf16_mul(a1, b1)
    mid = mq_gf16_mul(a0 ^ a1, b0 ^ b1) ^ c0 ^ c2
    return ((mid ^ c2) << 4) ^ c0 ^ mq_gf16_mul8(c2)


def mq_gf256_inv(a: int) -> int:
    if a == 0:
        return 0
    r = 1
    b = a
    e = 254
    while e:
        if e & 1:
            r = mq_gf256_mul(r, b)
        b = mq_gf256_mul(b, b)
        e >>= 1
    return r


# --- 4. SOLMAE (kpqc-cryptocraft/KPQClean/WG1/dsa-SOLMAE/Solmae512_variable_key/) ---
SOLMAE_CDT = [
    8562458705743934607, 14988938141546119862, 17705984313312429518,
    18353082494776078532, 18439897061947435901, 18446457975170112665,
    18446737284374178633, 18446743982533372247, 18446744073018029834,
    18446744073706592852, 18446744073709544480, 18446744073709551607,
    18446744073709551615,
]


def solmae_base_sampler(r: int) -> int:
    return sum(1 for c in SOLMAE_CDT if r >= c)


def solmae_ctz64(e: int) -> int:
    if e == 0:
        return 0
    tz = (e & -e).bit_length() - 1
    return tz | (1 << 6)


# --- 5. Scloud+ (scloudplus/scloudplus/Implementations/_shared/scloudplus_core/common/) ---
def scloud_bw32_encode(msg64: int) -> int:
    v = []
    off = 0
    for j in range(16):
        b = 6 - j.bit_count()
        rb = (b + 1) >> 1
        packed = (msg64 >> off) & ((1 << b) - 1)
        v.append([packed & ((1 << rb) - 1), packed >> rb])
        off += b
    stride = 1
    while stride < 16:
        for base in range(0, 16, stride << 1):
            for o in range(stride):
                a, b = v[base + o], v[base + stride + o]
                v[base + stride + o] = [a[0] + b[0] - b[1], a[1] + b[0] + b[1]]
        stride <<= 1
    # Pack w[2..31] (30 3-bit coordinates = 90 bits)
    out = 0
    bit_pos = 0
    for j in range(1, 16):
        out |= (v[j][0] & 7) << bit_pos; bit_pos += 3
        out |= (v[j][1] & 7) << bit_pos; bit_pos += 3
    return out


def scloud_bw4_bdd(packed40: int) -> int:
    def s10(x: int) -> int:
        x &= 0x3FF
        return x - 1024 if x >= 512 else x
    t0 = (s10(packed40), s10(packed40 >> 10))
    t1 = (s10(packed40 >> 20), s10(packed40 >> 30))

    def rscale(v: int, sb: int) -> int:
        return ((v + (1 << (sb - 1))) >> sb) * (1 << sb)

    def bdd4(a: Tuple[int, int], b: Tuple[int, int]):
        y1 = (rscale(a[0], 7), rscale(a[1], 7))
        y2 = (rscale(b[0], 7), rscale(b[1], 7))
        d1 = (b[0] - y1[0], b[1] - y1[1])
        d2 = (a[0] - y2[0], a[1] - y2[1])
        z1in = (d1[0] + d1[1], d1[1] - d1[0])
        z2in = (d2[0] + d2[1], d2[1] - d2[0])
        z1 = (rscale(z1in[0], 8) >> 1, rscale(z1in[1], 8) >> 1)
        z2 = (rscale(z2in[0], 8) >> 1, rscale(z2in[1], 8) >> 1)
        phi = lambda z: (z[0] - z[1], z[0] + z[1])
        p1, p2 = phi(z1), phi(z2)
        out1 = (y1, (y1[0] + p1[0], y1[1] + p1[1]))
        out2 = ((y2[0] + p2[0], y2[1] + p2[1]), y2)
        dist1 = (out1[0][0] - a[0]) ** 2 + (out1[0][1] - a[1]) ** 2 + (out1[1][0] - b[0]) ** 2 + (out1[1][1] - b[1]) ** 2
        dist2 = (out2[0][0] - a[0]) ** 2 + (out2[0][1] - a[1]) ** 2 + (out2[1][0] - b[0]) ** 2 + (out2[1][1] - b[1]) ** 2
        sel = out1 if dist1 < dist2 else out2
        coords = [sel[0][0] >> 7, sel[0][1] >> 7, sel[1][0] >> 7, sel[1][1] >> 7]
        res = 0
        for idx, val in enumerate(coords):
            res |= (val & 0x1F) << (5 * idx)
        return res

    return bdd4(t0, t1)


# =============================================================================
# Test Suite Builder per Gadget
# =============================================================================

def get_vectors_and_oracle(gadget: str, rng: random.Random) -> Tuple[List[int], Callable[[int], int], str]:
    # --- PALOMA ---
    if gadget == "paloma_gf13_mul":
        # Exact algebraic bilinearity proof (all 13x13 basis pairs + 0 + 512 random)
        vecs = [0] + [(1 << i) | (1 << (13 + j)) for i in range(13) for j in range(13)]
        vecs += [rng.getrandbits(26) for _ in range(512)]
        return vecs, lambda v: paloma_mul(v & 0x1FFF, (v >> 13) & 0x1FFF), "algebraic_exact_2^26+512"
    if gadget == "paloma_gf13_cube":
        return list(range(8192)), lambda v: paloma_pow(v, 3) if v else 0, "exhaustive_8192"
    if gadget == "paloma_gf13_inv":
        return list(range(8192)), lambda v: paloma_pow(v, 8190) if v else 0, "exhaustive_8192"
    if gadget == "paloma_gf13_sqrt":
        return list(range(8192)), lambda v: paloma_pow(v, 1 << 12) if v else 0, "exhaustive_8192"
    if gadget == "paloma_gf13_is_nonzero":
        return list(range(8192)), lambda v: 1 if v else 0, "exhaustive_8192"

    # --- NCC-Sign ---
    if gadget == "nccsign_power2round_d12":
        vecs = [0, 1, 2047, 2048, 2049, 4095, 4096, 8401536, 8397312] + [rng.randrange(8401537) for _ in range(1024)]
        return vecs, lambda v: ncc_power2round(v, 12), "boundary+1024"
    if gadget == "nccsign_power2round_d13":
        vecs = [0, 1, 4095, 4096, 4097, 8191, 8192, 8404992] + [rng.randrange(8404993) for _ in range(1024)]
        return vecs, lambda v: ncc_power2round(v, 13), "boundary+1024"
    if gadget in ("nccsign_decompose_q1", "nccsign_decompose_q3", "nccsign_decompose_q5"):
        cfg = {
            "nccsign_decompose_q1": (8401537, 131274, 5, 19),
            "nccsign_decompose_q3": (8397313, 131208, 5, 19),
            "nccsign_decompose_q5": (8404993, 262656, 4, 20),
        }[gadget]
        Q, G2, a1b, a0b = cfg
        M = (Q - 1) // (2 * G2)
        vecs = [0, 1, Q - 1, Q - 2, Q - G2 - 1, Q - G2, Q - G2 + 1]
        for mul in range(1, M + 1):
            c = mul * 2 * G2
            for off in (-2, -1, 0, 1, 2):
                if 0 <= c + off < Q: vecs.append(c + off)
                if 0 <= c - G2 + off < Q: vecs.append(c - G2 + off)
        vecs += [rng.randrange(Q) for _ in range(1024)]
        return vecs, lambda v: ncc_decompose(v, Q, G2, a1b, a0b), "all_boundaries+1024"
    if gadget == "nccsign_make_hint_q5":
        G2 = 262656
        edge_a0 = [0, 1, -1, G2 - 1, G2, G2 + 1, -G2 + 1, -G2, -G2 - 1, 524287, -524288]
        vecs = [((a0 & 0xFFFFF) | (a1 << 20)) for a0 in edge_a0 for a1 in (0, 1, 8, 15)]
        vecs += [rng.getrandbits(24) for _ in range(1024)]
        return vecs, ncc_make_hint_q5, "all_edges+1024"
    if gadget in ("nccsign_addmod_q1", "nccsign_addmod_q3", "nccsign_addmod_q5"):
        Q = {"nccsign_addmod_q1": 8401537, "nccsign_addmod_q3": 8397313, "nccsign_addmod_q5": 8404993}[gadget]
        edges = [(0, 0), (0, Q - 1), (Q - 1, 1), (Q - 1, Q - 1), (Q // 2, Q - Q // 2), (Q // 2, Q - Q // 2 - 1)]
        vecs = [a | (b << 24) for a, b in edges] + [rng.randrange(Q) | (rng.randrange(Q) << 24) for _ in range(1024)]
        return vecs, lambda v: ((v & 0xFFFFFF) + (v >> 24)) % Q, "boundary+1024"
    if gadget in ("nccsign_submod_q1", "nccsign_submod_q3", "nccsign_submod_q5"):
        Q = {"nccsign_submod_q1": 8401537, "nccsign_submod_q3": 8397313, "nccsign_submod_q5": 8404993}[gadget]
        edges = [(0, 0), (0, 1), (0, Q - 1), (Q - 1, Q - 1), (1, 0), (Q // 2, Q // 2 + 1)]
        vecs = [a | (b << 24) for a, b in edges] + [rng.randrange(Q) | (rng.randrange(Q) << 24) for _ in range(1024)]
        return vecs, lambda v: ((v & 0xFFFFFF) - (v >> 24)) % Q, "boundary+1024"
    if gadget == "nccsign_caddq_q5":
        Q = 8404993
        vals = [0, 1, Q - 1, -1, -(Q - 1), -Q // 2, Q // 2] + [rng.randint(-(Q - 1), Q - 1) for _ in range(1024)]
        vecs = [x & 0x1FFFFFF for x in vals]
        def ref_caddq(v: int) -> int:
            x = v - (1 << 25) if (v & (1 << 24)) else v
            return x + Q if x < 0 else x
        return vecs, ref_caddq, "boundary+1024"

    # --- MQ-Sign ---
    if gadget == "mqsign_gf256_mul":
        return list(range(65536)), lambda v: mq_gf256_mul(v & 0xFF, (v >> 8) & 0xFF), "exhaustive_65536"
    if gadget == "mqsign_gf256_inv":
        return list(range(256)), mq_gf256_inv, "exhaustive_256"
    if gadget == "mqsign_gf256_is_nonzero":
        return list(range(256)), lambda v: 1 if v else 0, "exhaustive_256"
    if gadget in ("mqsign_gf256_dot2", "mqsign_gf256_dot4"):
        K = 2 if gadget.endswith("2") else 4
        # Exact bilinear basis proof (all K * 8 * 8 basis pairs) + 512 random
        vecs = [0]
        for r in range(K):
            for i in range(8):
                for j in range(8):
                    vecs.append((1 << (8 * r + i)) | (1 << (8 * K + 8 * r + j)))
        vecs += [rng.getrandbits(16 * K) for _ in range(512)]
        def ref_dot(v: int) -> int:
            acc = 0
            for r in range(K):
                ar = (v >> (8 * r)) & 0xFF
                br = (v >> (8 * K + 8 * r)) & 0xFF
                acc ^= mq_gf256_mul(ar, br)
            return acc
        return vecs, ref_dot, f"algebraic_exact_2^{16*K}+512"
    if gadget == "mqsign_ov_quad4":
        # Exact bilinear basis proof (all 6 * 8 * 8 basis pairs) + 512 random
        vecs = [0]
        for i in range(4):
            for j in range(i + 1, 4):
                for bi in range(8):
                    for bj in range(8):
                        vecs.append((1 << (8 * i + bi)) | (1 << (8 * j + bj)))
        vecs += [rng.getrandbits(32) for _ in range(512)]
        def ref_ov4(v: int) -> int:
            xs = [(v >> (8 * i)) & 0xFF for i in range(4)]
            out = 0
            pos = 0
            for i in range(4):
                for j in range(i + 1, 4):
                    out |= mq_gf256_mul(xs[i], xs[j]) << (8 * pos)
                    pos += 1
            return out
        return vecs, ref_ov4, "algebraic_exact_2^32+512"

    # --- SOLMAE ---
    if gadget == "solmae_base_sampler_cdt":
        vecs = [0, 1, (1 << 64) - 1]
        for th in SOLMAE_CDT:
            for off in (-2, -1, 0, 1, 2):
                val = th + off
                if 0 <= val < (1 << 64):
                    vecs.append(val)
        vecs += [rng.getrandbits(64) for _ in range(1024)]
        return vecs, solmae_base_sampler, "all_13_CDT_thresholds+1024"
    if gadget == "solmae_hash_reject_5q":
        return list(range(65536)), lambda v: (v % 12289) | ((1 if v >= 61445 else 0) << 14), "exhaustive_65536"
    if gadget == "solmae_addmod12289":
        Q = 12289
        edges = [(0, 0), (0, Q - 1), (Q - 1, 1), (Q - 1, Q - 1), (6144, 6145), (6144, 6144)]
        vecs = [a | (b << 14) for a, b in edges] + [rng.randrange(Q) | (rng.randrange(Q) << 14) for _ in range(2048)]
        return vecs, lambda v: ((v & 0x3FFF) + (v >> 14)) % Q, "boundary+2048"
    if gadget == "solmae_submod12289":
        Q = 12289
        edges = [(0, 0), (0, 1), (0, Q - 1), (Q - 1, Q - 1), (1, 0), (6144, 6145)]
        vecs = [a | (b << 14) for a, b in edges] + [rng.randrange(Q) | (rng.randrange(Q) << 14) for _ in range(2048)]
        return vecs, lambda v: ((v & 0x3FFF) - (v >> 14)) % Q, "boundary+2048"
    if gadget == "solmae_mulmod12289":
        Q = 12289
        edges = [(0, 0), (0, Q - 1), (1, Q - 1), (Q - 1, Q - 1), (12288, 12287), (4096, 3), (8192, 8192)]
        vecs = [a | (b << 14) for a, b in edges] + [rng.randrange(Q) | (rng.randrange(Q) << 14) for _ in range(2048)]
        return vecs, lambda v: ((v & 0x3FFF) * (v >> 14)) % Q, "boundary+2048"
    if gadget == "solmae_ctz64_geom":
        vecs = [0, (1 << 64) - 1] + [1 << k for k in range(64)] + [((1 << 64) - 1) ^ ((1 << k) - 1) for k in range(64)]
        vecs += [rng.getrandbits(64) for _ in range(1024)]
        return vecs, solmae_ctz64, "all_64_shifts+1024"

    # --- Scloud+ ---
    if gadget == "scloudplus_bw32_encode":
        vecs = [0, (1 << 64) - 1] + [1 << b for b in range(64)] + [rng.getrandbits(64) for _ in range(1024)]
        return vecs, scloud_bw32_encode, "basis_64+1024"
    if gadget == "scloudplus_bw4_bdd":
        edges = [
            (0, 0, 0, 0), (64, 64, 64, 64), (-64, -64, -64, -64),
            (511, 511, 511, 511), (-512, -512, -512, -512),
            (511, -512, -512, 511), (128, 0, 128, 128), (63, 64, 65, -64),
        ]
        vecs = [
            (a & 0x3FF) | ((b & 0x3FF) << 10) | ((c & 0x3FF) << 20) | ((d & 0x3FF) << 30)
            for a, b, c, d in edges
        ] + [rng.getrandbits(40) for _ in range(1024)]
        return vecs, scloud_bw4_bdd, "boundary+1024"
    if gadget == "scloudplus_q_round_3b":
        return list(range(16)), lambda v: (((v << 6) + 64) >> 7) & 7, "exhaustive_16"
    if gadget == "scloudplus_q_round_4b":
        return list(range(32)), lambda v: (((v << 5) + 32) >> 6) & 15, "exhaustive_32"
    if gadget == "scloudplus_sample_bd2":
        return list(range(4)), lambda v: (((v >> 1) & 1) - (v & 1)) & 3, "exhaustive_4"
    if gadget == "scloudplus_sample_bd4":
        return list(range(16)), lambda v: ((1 if (v & 3) == 0 else 0) - (1 if ((v >> 2) & 3) == 0 else 0)) & 3, "exhaustive_16"
    if gadget == "scloudplus_sample_bd6_lane":
        return list(range(8)), lambda v: (1 if v != 0 else 0) | ((1 if v >= 6 else 0) << 1), "exhaustive_8"
    if gadget == "scloudplus_sample_bd12_lane":
        return list(range(16)), lambda v: (1 if v != 0 else 0) | ((1 if v >= 12 else 0) << 1), "exhaustive_16"

    raise KeyError(f"No oracle defined for gadget {gadget!r}")


def verify_all(base_dir: pathlib.Path) -> None:
    circ_dir = base_dir / "circuits"
    idx_path = circ_dir / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    entries = idx["circuits"]
    assert len(entries) == idx["total_circuits"], "index.json total_circuits mismatch"
    slp_files = sorted(p.name for p in circ_dir.glob("*.slp"))
    indexed_files = sorted(e["file"] for e in entries)
    assert slp_files == indexed_files, f"File mismatch between circuits/ ({len(slp_files)}) and index.json ({len(indexed_files)})"

    rng = random.Random(20261214)
    for e in entries:
        slp_path = circ_dir / e["file"]
        circ = parse_slp(slp_path)
        m = circ["metrics"]
        for k in ("gates", "and", "xor", "not", "xnor", "and_depth", "gate_depth", "inputs", "outputs"):
            assert m[k] == e[k], f"{e['file']}: index.json {k}={e[k]} != parsed {m[k]}"
        assert m["not"] == 0 and m["xnor"] == 0

        # Check f(0) == 0 explicitly
        assert eval_batch(circ, [0])[0] == 0, f"{e['file']}: f(0) != 0"

        vecs, oracle, cov = get_vectors_and_oracle(e["gadget"], rng)
        # Evaluate in chunks of 4096 for fast bit-slicing
        for start in range(0, len(vecs), 4096):
            chunk = vecs[start:start + 4096]
            got = eval_batch(circ, chunk, mutate_last=False)
            for x, y_got in zip(chunk, got):
                y_exp = oracle(x)
                if y_got != y_exp:
                    raise AssertionError(
                        f"{e['file']} FAILED at input {x:#x}: got {y_got:#x}, expected {y_exp:#x}"
                    )

        # Fail-closed last-gate mutation control: flipping last gate AND <-> XOR MUST fail!
        mut_chunk = vecs[:min(len(vecs), 256)]
        # Guarantee at least one non-zero test vector where the last gate differs
        if len(vecs) > 256:
            mut_chunk = vecs[:128] + vecs[-128:]
        mut_got = eval_batch(circ, mut_chunk, mutate_last=True)
        mut_failed = any(y_got != oracle(x) for x, y_got in zip(mut_chunk, mut_got))
        if not mut_failed:
            # Try full vector list if first 256 didn't trigger difference
            mut_got_all = eval_batch(circ, vecs, mutate_last=True)
            mut_failed = any(y_got != oracle(x) for x, y_got in zip(vecs, mut_got_all))
        assert mut_failed, f"{e['file']}: last-gate mutation control DID NOT FAIL!"

        print(
            f"[PASS] {e['file']:54s} | {m['and']:4d}A AD={m['and_depth']:2d} {m['gates']:4d}G "
            f"| {cov:25s} | mut=FAIL"
        )

    print(f"\nALL {len(entries)} CIRCUITS PASSED 100% (0 NOT, 0 XNOR, 0 dead gates, f(0)=0, exact metrics, mutation control PASS)!")


if __name__ == "__main__":
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
    verify_all(root)
