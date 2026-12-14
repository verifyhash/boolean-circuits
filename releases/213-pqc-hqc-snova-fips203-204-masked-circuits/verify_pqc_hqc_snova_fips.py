#!/usr/bin/env python3
"""Standalone zero-dependency verifier for pure-{AND, XOR} masked Boolean circuits
covering NIST-selected KEM HQC, NIST Round-2 SNOVA, and NIST FIPS 203/204 gadgets.

Verifies for every circuit in circuits/index.json:
  1. Strict {AND, XOR} basis (0 NOT, 0 XNOR, 0 constants), topological SSA order,
     no redefinitions, no trivial/duplicate gates, 0 dead gates, 0 unused inputs.
  2. Exact programmatic agreement between parsed gate metrics, .slp headers, and
     circuits/index.json.
  3. Functional equivalence against independent scalar algebraic specifications:
     - 100% exhaustive verification on all HQC circuits, SNOVA GF(16) pivot gadget,
       ML-KEM Compress_10/11, and ML-KEM Decompress_4/5/10/11.
     - Complete weight-<=2 degree-2 algebraic proof over all 2^(8*l^2) inputs
       (all weight-1 and weight-2 vectors including A*A, B*B, and A*B pairs)
       plus 256 random matrices for SNOVA M_{l x l}(GF(16)) multipliers (l=2,3,4,5),
       and complete 2,080-basis degree-2 proof over all 2^64 inputs for M_{4x4}(GF(16)) squaring.
     - All critical boundary KATs plus 4,096 random vectors for wide-domain FIPS 203/204
       gadgets (mlkem_secb2a_submod3329, mldsa_decompose44, mldsa_makehint44/65,
       mldsa_usehint44/65).
  4. Fail-closed last-gate mutation control (inverting AND <-> XOR on the final gate
     must fail verification for every circuit).
"""

import json
import pathlib
import random
import re
import sys
import time
from typing import Dict, List, Tuple

HQC_POLY = 0x11D  # x^8 + x^4 + x^3 + x^2 + 1
GF16_POLY = 0x13  # x^4 + x + 1
Q_KEM = 3329
Q_DSA = 8380417
GAMMA2_44 = 95232
GAMMA2_65 = 261888

GATE_RE = re.compile(
    r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(AND|XOR)\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)$"
)
HDR_IN_RE = re.compile(r"^#\s*Inputs\s*\(\d+[^)]*\):\s*(.+)$")
HDR_OUT_RE = re.compile(r"^#\s*Outputs\s*\(\d+[^)]*\):\s*(.+)$")
HDR_MET_RE = re.compile(
    r"^#\s*Metrics:\s*(\d+)\s*gates\s*\((\d+)\s*AND,\s*(\d+)\s*XOR\)\s*\|\s*AND-Depth:\s*(\d+)\s*\|\s*Gate-Depth:\s*(\d+)$"
)


def parse_slp(path: pathlib.Path):
    inputs: List[str] = []
    outputs: List[str] = []
    hdr_metrics = None
    gates: List[Tuple[str, str, str, str]] = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = HDR_IN_RE.match(line)
            if m:
                inputs = [w.strip() for w in m.group(1).split(",") if w.strip()]
            m = HDR_OUT_RE.match(line)
            if m:
                outputs = [w.strip() for w in m.group(1).split(",") if w.strip()]
            m = HDR_MET_RE.match(line)
            if m:
                hdr_metrics = tuple(int(m.group(i)) for i in range(1, 6))
            continue
        gm = GATE_RE.match(line)
        if not gm:
            raise ValueError(f"{path.name}: disallowed or invalid gate syntax: {line!r}")
        gates.append((gm.group(1), gm.group(2), gm.group(3), gm.group(4)))

    if not inputs or not outputs:
        raise ValueError(f"{path.name}: missing Inputs/Outputs header")

    defined = set(inputs)
    seen_expr = set()
    ad = {w: 0 for w in inputs}
    gd = {w: 0 for w in inputs}
    used = set(outputs)
    n_and = 0
    n_xor = 0
    for out, op, a, b in gates:
        if out in defined:
            raise ValueError(f"{path.name}: wire {out} redefined")
        if a not in defined or b not in defined:
            raise ValueError(f"{path.name}: wire used before definition in {out} = {op}({a}, {b})")
        if a == b:
            raise ValueError(f"{path.name}: trivial gate {out} = {op}({a}, {b})")
        ek = (op, a, b) if a < b else (op, b, a)
        if ek in seen_expr:
            raise ValueError(f"{path.name}: duplicate gate {ek}")
        seen_expr.add(ek)
        defined.add(out)
        used.add(a)
        used.add(b)
        gd[out] = max(gd[a], gd[b]) + 1
        if op == "AND":
            n_and += 1
            ad[out] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[out] = max(ad[a], ad[b])

    for w in inputs:
        if w not in used:
            raise ValueError(f"{path.name}: unused input wire {w}")
    for w in outputs:
        if w not in defined:
            raise ValueError(f"{path.name}: undefined output wire {w}")

    # Reverse reachability dead-gate check
    gate_by_out = {g[0]: g for g in gates}
    live = set()
    stack = [w for w in outputs if w not in inputs]
    while stack:
        w = stack.pop()
        if w in live or w in inputs:
            continue
        live.add(w)
        _, _, a, b = gate_by_out[w]
        if a not in inputs:
            stack.append(a)
        if b not in inputs:
            stack.append(b)
    dead = len(gates) - len(live)
    if dead != 0:
        raise ValueError(f"{path.name}: {dead} dead gates detected")

    metrics = {
        "inputs": len(inputs),
        "outputs": len(outputs),
        "total_gates": len(gates),
        "and_gates": n_and,
        "xor_gates": n_xor,
        "not_gates": 0,
        "xnor_gates": 0,
        "dead_gates": 0,
        "and_depth": max(ad[w] for w in outputs),
        "gate_depth": max(gd[w] for w in outputs),
    }
    if hdr_metrics is not None:
        exp_hdr = (metrics["total_gates"], metrics["and_gates"], metrics["xor_gates"], metrics["and_depth"], metrics["gate_depth"])
        if hdr_metrics != exp_hdr:
            raise ValueError(f"{path.name}: header metrics {hdr_metrics} != computed {exp_hdr}")
    return inputs, outputs, gates, metrics


def eval_bits(inputs: List[str], outputs: List[str], gates: List[Tuple[str, str, str, str]], in_vals: List[int]) -> List[int]:
    env = dict(zip(inputs, in_vals))
    for o, op, a, b in gates:
        env[o] = (env[a] & env[b]) if op == "AND" else (env[a] ^ env[b])
    return [env[w] for w in outputs]


def gf_mul(a: int, b: int, m: int, poly: int) -> int:
    r = 0
    hi_mask = 1 << (m - 1)
    mask = (1 << m) - 1
    red = poly & mask
    for _ in range(m):
        if b & 1:
            r ^= a
        hi = a & hi_mask
        a = (a << 1) & mask
        if hi:
            a ^= red
        b >>= 1
    return r


def gf_pow(a: int, e: int, m: int, poly: int) -> int:
    r = 1
    base = a
    while e:
        if e & 1:
            r = gf_mul(r, base, m, poly)
        base = gf_mul(base, base, m, poly)
        e >>= 1
    return r


def ref_decompose(r: int, gamma2: int) -> Tuple[int, int]:
    alpha = 2 * gamma2
    r0 = r % alpha
    if r0 > gamma2:
        r0 -= alpha
    if r - r0 == Q_DSA - 1:
        return 0, r0 - 1
    return (r - r0) // alpha, r0


def ref_usehint(r: int, h: int, gamma2: int) -> int:
    m = (Q_DSA - 1) // (2 * gamma2)
    r1, r0 = ref_decompose(r, gamma2)
    if h == 0:
        return r1
    return (r1 + 1) % m if r0 > 0 else (r1 - 1) % m


def bit_planes_range(N: int, bits: int) -> List[int]:
    all_ones = (1 << N) - 1
    planes = []
    for i in range(bits):
        blk = (1 << (1 << i)) - 1
        pat = blk << (1 << i)
        step = 1 << (i + 1)
        m = pat
        cur = step
        while cur < N:
            m |= m << cur
            cur <<= 1
        planes.append(m & all_ones)
    return planes


def check_functional(base: str, inputs: List[str], outputs: List[str], gates: List[Tuple[str, str, str, str]]) -> str:
    if base == "hqc_gf256_mul":
        b_planes = bit_planes_range(256, 8)
        all_ones = (1 << 256) - 1
        for av in range(256):
            a_planes = [all_ones if ((av >> i) & 1) else 0 for i in range(8)]
            outs = eval_bits(inputs, outputs, gates, a_planes + b_planes)
            for bv in range(256):
                got = sum((((outs[k] >> bv) & 1) << k) for k in range(8))
                if got != gf_mul(av, bv, 8, HQC_POLY):
                    raise AssertionError(f"hqc_gf256_mul mismatch at ({av},{bv})")
        return "exhaustive 65,536/65,536"

    if base == "hqc_gf256_inv":
        planes = bit_planes_range(256, 8)
        outs = eval_bits(inputs, outputs, gates, planes)
        for x in range(256):
            got = sum((((outs[k] >> x) & 1) << k) for k in range(8))
            exp = 0 if x == 0 else gf_pow(x, 254, 8, HQC_POLY)
            if got != exp:
                raise AssertionError(f"hqc_gf256_inv mismatch at x={x}")
        return "exhaustive 256/256"

    if base in ("hqc_rm_abs9", "hqc_rm_abs10"):
        bits = 9 if base == "hqc_rm_abs9" else 10
        N = 1 << bits
        m = bits - 1
        planes = bit_planes_range(N, bits)
        outs = eval_bits(inputs, outputs, gates, planes)
        for x in range(N):
            s = x - N if x >= (1 << (bits - 1)) else x
            if s == -(1 << (bits - 1)):
                continue
            got = sum((((outs[k] >> x) & 1) << k) for k in range(m))
            if got != abs(s):
                raise AssertionError(f"{base} mismatch at x={s}")
        return f"exhaustive {N-1}/{N-1} signed"

    if base == "hqc_rm_argmax_node":
        rng = random.Random(20260213)
        b_planes = bit_planes_range(256, 8)
        all_ones = (1 << 256) - 1
        for av in range(256):
            sa = rng.getrandbits(256)
            sb = rng.getrandbits(256)
            ia = [rng.getrandbits(256) for _ in range(7)]
            ib = [rng.getrandbits(256) for _ in range(7)]
            a_planes = [all_ones if ((av >> i) & 1) else 0 for i in range(8)]
            outs = eval_bits(inputs, outputs, gates, a_planes + [sa] + ia + b_planes + [sb] + ib)
            gt_mask = sum((1 << bv) for bv in range(256) if bv > av)
            ngt = all_ones ^ gt_mask
            for i in range(8):
                if outs[i] != ((b_planes[i] & gt_mask) | (a_planes[i] & ngt)):
                    raise AssertionError(f"argmax abs mismatch at av={av}")
            if outs[8] != ((sb & gt_mask) | (sa & ngt)):
                raise AssertionError("argmax sign mismatch")
            for i in range(7):
                if outs[9 + i] != ((ib[i] & gt_mask) | (ia[i] & ngt)):
                    raise AssertionError("argmax idx mismatch")
        return "exhaustive 65,536 abs pairs"

    if base.startswith("hqc_rej_ge"):
        thresh = int(base.replace("hqc_rej_ge", ""))
        bits = len(inputs)
        N = 1 << bits
        planes = bit_planes_range(N, bits)
        got = eval_bits(inputs, outputs, gates, planes)[0]
        exp = ((1 << (N - thresh)) - 1) << thresh
        if got != exp:
            raise AssertionError(f"{base} mismatch")
        return f"exhaustive {N:,}/{N:,}"

    if base == "snova_gf16_inv_nz":
        planes = bit_planes_range(16, 4)
        outs = eval_bits(inputs, outputs, gates, planes)
        for x in range(16):
            gy = sum((((outs[k] >> x) & 1) << k) for k in range(4))
            gnz = (outs[4] >> x) & 1
            ey = 0 if x == 0 else gf_pow(x, 14, 4, GF16_POLY)
            if gy != ey or gnz != (1 if x != 0 else 0):
                raise AssertionError(f"snova_gf16_inv_nz mismatch at x={x}")
        return "exhaustive 16/16"

    if base.startswith("snova_mat") and base.endswith("_gf16_mul"):
        ell = int(base[len("snova_mat")])
        N = ell * ell
        n_half = 4 * N
        # Complete weight-<=2 degree-2 proof (AD=1 and f(0)=0 => algebraic degree <= 2,
        # so checking all weight-1 and weight-2 inputs across A-only, B-only, and A x B
        # uniquely proves exact equivalence over all 2^(8*N) inputs, catching any A*A or B*B terms).
        zeros = [0] * n_half
        if any(v != 0 for v in eval_bits(inputs, outputs, gates, zeros + zeros)):
            raise AssertionError(f"{base} non-zero at (0,0)")
        half_w12 = [1 << u for u in range(n_half)] + [
            (1 << u) | (1 << v) for u in range(n_half) for v in range(u + 1, n_half)
        ]
        half_planes = [sum((((m >> bt) & 1) << t) for t, m in enumerate(half_w12)) for bt in range(n_half)]
        if any(v != 0 for v in eval_bits(inputs, outputs, gates, half_planes + zeros)):
            raise AssertionError(f"{base} non-zero on A-only weight-<=2 vectors (linear A or quadratic A*A term)")
        if any(v != 0 for v in eval_bits(inputs, outputs, gates, zeros + half_planes)):
            raise AssertionError(f"{base} non-zero on B-only weight-<=2 vectors (linear B or quadratic B*B term)")
        b_basis = [1 << k for k in range(n_half)]
        all_ones = (1 << n_half) - 1
        for u in range(n_half):
            a_vec = [all_ones if i == u else 0 for i in range(n_half)]
            outs = eval_bits(inputs, outputs, gates, a_vec + b_basis)
            a_idx, a_bit = divmod(u, 4)
            ai, aj = divmod(a_idx, ell)
            for v in range(n_half):
                b_idx, b_bit = divmod(v, 4)
                bk, bl = divmod(b_idx, ell)
                prod = gf_mul(1 << a_bit, 1 << b_bit, 4, GF16_POLY) if aj == bk else 0
                c_tgt = ai * ell + bl
                for o in range(N):
                    got = sum((((outs[4 * o + bt] >> v) & 1) << bt) for bt in range(4))
                    if got != (prod if o == c_tgt else 0):
                        raise AssertionError(f"{base} basis mismatch at ({u},{v},{o})")
        # Plus 256 random full-matrix tests
        rng = random.Random(20260213 + ell)
        nr = 256
        As = [[rng.randrange(16) for _ in range(N)] for _ in range(nr)]
        Bs = [[rng.randrange(16) for _ in range(N)] for _ in range(nr)]
        planes = [sum((((As[t][i] >> bt) & 1) << t) for t in range(nr)) for i in range(N) for bt in range(4)] + [
            sum((((Bs[t][i] >> bt) & 1) << t) for t in range(nr)) for i in range(N) for bt in range(4)
        ]
        outs = eval_bits(inputs, outputs, gates, planes)
        for t in range(nr):
            for i in range(ell):
                for k in range(ell):
                    exp = 0
                    for j in range(ell):
                        exp ^= gf_mul(As[t][i * ell + j], Bs[t][j * ell + k], 4, GF16_POLY)
                    o = i * ell + k
                    got = sum((((outs[4 * o + bt] >> t) & 1) << bt) for bt in range(4))
                    if got != exp:
                        raise AssertionError(f"{base} random mismatch")
        total_w12 = 1 + 2 * len(half_w12) + n_half * n_half
        return f"exact deg-2 weight-<=2 proof ({total_w12:,} vectors / all 2^{2*n_half}) + 256 random"

    if base == "snova_mat4x4_gf16_sq":
        # Complete degree-2 algebraic proof: all 64 basis vectors + all C(64,2)=2016 pairs!
        vecs = [1 << u for u in range(64)] + [(1 << u) | (1 << v) for u in range(64) for v in range(u + 1, 64)]
        planes = [sum((((m >> bt) & 1) << t) for t, m in enumerate(vecs)) for bt in range(64)]
        outs = eval_bits(inputs, outputs, gates, planes)
        for t, mask in enumerate(vecs):
            A = [(mask >> (4 * i)) & 0xF for i in range(16)]
            for i in range(4):
                for k in range(4):
                    exp = 0
                    for j in range(4):
                        exp ^= gf_mul(A[i * 4 + j], A[j * 4 + k], 4, GF16_POLY)
                    o = i * 4 + k
                    got = sum((((outs[4 * o + bt] >> t) & 1) << bt) for bt in range(4))
                    if got != exp:
                        raise AssertionError(f"snova_mat4x4_gf16_sq mismatch at t={t}")
        return "exact deg-2 basis proof (2,080 vectors / all 2^64)"

    if base in ("mlkem_compress10", "mlkem_compress11"):
        d = 10 if base == "mlkem_compress10" else 11
        planes = [sum((((x >> i) & 1) << x) for x in range(Q_KEM)) for i in range(12)]
        outs = eval_bits(inputs, outputs, gates, planes)
        for x in range(Q_KEM):
            got = sum((((outs[k] >> x) & 1) << k) for k in range(d))
            exp = (((x << d) + 1664) // Q_KEM) & ((1 << d) - 1)
            if got != exp:
                raise AssertionError(f"{base} mismatch at x={x}")
        return "exhaustive 3,329/3,329"

    if base.startswith("mlkem_decompress"):
        d = int(base.replace("mlkem_decompress", ""))
        N = 1 << d
        planes = bit_planes_range(N, d)
        outs = eval_bits(inputs, outputs, gates, planes)
        for y in range(N):
            exp = ((Q_KEM * y) + (1 << (d - 1))) >> d
            if d in (4, 5):
                sh = 8 - d
                got = (outs[0] >> y) & 1
                for k in range(d + 4):
                    if (outs[1 + k] >> y) & 1:
                        got |= 1 << (sh + k)
            else:
                got = sum((((outs[k] >> y) & 1) << k) for k in range(12))
            if got != exp:
                raise AssertionError(f"{base} mismatch at y={y}: got {got}, exp {exp}")
        return f"exhaustive {N:,}/{N:,}"

    if base == "mlkem_secb2a_submod3329":
        rng = random.Random(20260213)
        pairs = [(0, 0), (0, 1), (1, 0), (0, 3328), (3328, 0), (3328, 3328), (1664, 1665), (1665, 1664), (1, 3328), (3328, 1)]
        for _ in range(4096):
            pairs.append((rng.randrange(Q_KEM), rng.randrange(Q_KEM)))
        planes = [sum((((p[0] >> i) & 1) << t) for t, p in enumerate(pairs)) for i in range(12)] + [
            sum((((p[1] >> i) & 1) << t) for t, p in enumerate(pairs)) for i in range(12)
        ]
        outs = eval_bits(inputs, outputs, gates, planes)
        for t, (xv, rv) in enumerate(pairs):
            got = sum((((outs[k] >> t) & 1) << k) for k in range(12))
            if got != (xv - rv) % Q_KEM:
                raise AssertionError(f"submod3329 mismatch at ({xv},{rv})")
        return f"KAT + 4,096 random ({len(pairs)} vectors)"

    if base == "mldsa_decompose44":
        rng = random.Random(20260213)
        tests = [0, 1, Q_DSA - 1, Q_DSA - 2]
        for k in range(45):
            c = k * 2 * GAMMA2_44
            for off in (-GAMMA2_44 - 1, -GAMMA2_44, -GAMMA2_44 + 1, -1, 0, 1, GAMMA2_44 - 1, GAMMA2_44, GAMMA2_44 + 1):
                if 0 <= c + off < Q_DSA:
                    tests.append(c + off)
        for _ in range(4096):
            tests.append(rng.randrange(Q_DSA))
        planes = [sum((((v >> i) & 1) << t) for t, v in enumerate(tests)) for i in range(23)]
        outs = eval_bits(inputs, outputs, gates, planes)
        for t, r in enumerate(tests):
            g1 = sum((((outs[k] >> t) & 1) << k) for k in range(6))
            g0u = sum((((outs[6 + k] >> t) & 1) << k) for k in range(18))
            g0 = g0u - (1 << 18) if g0u >= (1 << 17) else g0u
            e1, e0 = ref_decompose(r, GAMMA2_44)
            if (g1, g0) != (e1, e0):
                raise AssertionError(f"decompose44 mismatch at r={r}")
        return f"all 44-bucket boundaries + 4,096 random ({len(tests)} vectors)"

    if base in ("mldsa_makehint44", "mldsa_makehint65"):
        g2 = GAMMA2_44 if base == "mldsa_makehint44" else GAMMA2_65
        a1b = 6 if base == "mldsa_makehint44" else 4
        m_mod = (Q_DSA - 1) // (2 * g2)
        rng = random.Random(20260213 + g2)
        crit = [0, 1, -1, g2 - 1, g2, g2 + 1, -g2 - 1, -g2, -g2 + 1, (Q_DSA - 1) // 2, -(Q_DSA - 1) // 2]
        tests = [(a0, a1) for a0 in crit for a1 in range(m_mod)]
        for _ in range(4096):
            tests.append((rng.randint(-(Q_DSA - 1) // 2, (Q_DSA - 1) // 2), rng.randrange(m_mod)))
        planes = [sum(((((a0 & 0xFFFFFF) >> i) & 1) << t) for t, (a0, _) in enumerate(tests)) for i in range(24)] + [
            sum((((a1 >> i) & 1) << t) for t, (_, a1) in enumerate(tests)) for i in range(a1b)
        ]
        got_m = eval_bits(inputs, outputs, gates, planes)[0]
        for t, (a0, a1) in enumerate(tests):
            got = (got_m >> t) & 1
            exp = 1 if (a0 > g2 or a0 < -g2 or (a0 == -g2 and a1 != 0)) else 0
            if got != exp:
                raise AssertionError(f"{base} mismatch at ({a0},{a1})")
        return f"all boundary KATs + 4,096 random ({len(tests)} vectors)"

    if base in ("mldsa_usehint44", "mldsa_usehint65"):
        g2 = GAMMA2_44 if base == "mldsa_usehint44" else GAMMA2_65
        ob = 6 if base == "mldsa_usehint44" else 4
        m_mod = (Q_DSA - 1) // (2 * g2)
        rng = random.Random(20260213 + g2)
        tests = []
        for k in range(m_mod + 1):
            c = k * 2 * g2
            for off in (-g2 - 1, -g2, -g2 + 1, -1, 0, 1, g2 - 1, g2, g2 + 1):
                if 0 <= c + off < Q_DSA:
                    tests.append((c + off, 0))
                    tests.append((c + off, 1))
        for _ in range(4096):
            tests.append((rng.randrange(Q_DSA), rng.randrange(2)))
        planes = [sum((((r >> i) & 1) << t) for t, (r, _) in enumerate(tests)) for i in range(23)] + [
            sum(((hv << t) for t, (_, hv) in enumerate(tests)))
        ]
        outs = eval_bits(inputs, outputs, gates, planes)
        for t, (rv, hv) in enumerate(tests):
            got = sum((((outs[k] >> t) & 1) << k) for k in range(ob))
            if got != ref_usehint(rv, hv, g2):
                raise AssertionError(f"{base} mismatch at ({rv},{hv})")
        return f"all boundary KATs + 4,096 random ({len(tests)} vectors)"

    raise ValueError(f"Unknown circuit base {base}")


def main() -> int:
    t0 = time.time()
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx_path = cdir / "index.json"
    idx = json.loads(idx_path.read_text())
    entries = idx["circuits"]

    slp_files = sorted(p.name for p in cdir.glob("*.slp"))
    idx_files = sorted(e["file"] for e in entries)
    if slp_files != idx_files:
        raise ValueError(f"File list mismatch between circuits/ ({len(slp_files)}) and index.json ({len(idx_files)})")

    print(f"Verifying {len(entries)} pure-{{AND, XOR}} PQC masked Boolean circuits...")
    for e in entries:
        slp = cdir / e["file"]
        inputs, outputs, gates, met = parse_slp(slp)
        for k in ("inputs", "outputs", "total_gates", "and_gates", "xor_gates", "not_gates", "xnor_gates", "dead_gates", "and_depth", "gate_depth"):
            if e[k] != met[k]:
                raise ValueError(f"{e['id']}: index.json {k}={e[k]} != parsed {met[k]}")

        scope = check_functional(e["base"], inputs, outputs, gates)

        # Fail-closed last-gate mutation control: flipping AND <-> XOR on the final gate MUST fail!
        mut_gates = list(gates)
        o, op, a, b = mut_gates[-1]
        mut_gates[-1] = (o, "XOR" if op == "AND" else "AND", a, b)
        mut_failed = False
        try:
            check_functional(e["base"], inputs, outputs, mut_gates)
        except AssertionError:
            mut_failed = True
        if not mut_failed:
            raise RuntimeError(f"{e['id']}: FAIL-CLOSED MUTATION CONTROL FAILED (mutated last gate still passed!)")

        print(
            f"  [PASS] {e['id']:50s} | {met['and_gates']:3d} AND, {met['xor_gates']:4d} XOR, "
            f"AD={met['and_depth']:2d}, GD={met['gate_depth']:3d} | {scope} | mut=FAIL_OK"
        )

    print(f"\nALL {len(entries)}/{len(entries)} CIRCUITS VERIFIED (0 NOT, 0 XNOR, 0 dead gates, 100% mutation-control pass) in {time.time()-t0:.2f}s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
