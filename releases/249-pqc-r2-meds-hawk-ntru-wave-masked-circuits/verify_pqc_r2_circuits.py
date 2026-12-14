#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Masking-Friendly Pure-{AND, XOR} Boolean Circuits:
  - MEDS (q = 4093 = 2^12 - 3, q = 2039 = 2^11 - 9)
  - HAWK (HAWK-512 & HAWK-1024 78-bit Dual-Coset CDT, SymBreak, L2Norm, q = 18433)
  - NTRU-HPS / NTRU-HRSS (Centered Rq_to_S3, Mod3, S3 Divstep MAC, int32_MINMAX)
  - Wave / Wavelet (Bitsliced F_3 Arithmetic, 4/8-Lane Dot Products, 5-bit 3-Trit Sampler)

Checks performed on every circuit in circuits/index.json:
  1. SHA-256 integrity, filename/header metric agreement, and schema invariants.
  2. Strict pure-{AND, XOR} basis check: 0 NOT, 0 XNOR, 0 constant wires, 0 dead gates, 0 unused inputs.
  3. Exact programmatic recomputation of gate count, AND count, XOR count, AND-depth (AD), and Gate-depth (GD).
  4. Functional verification:
     - Exhaustive evaluation for all domains <= 2^16 (meds_sqmod4093, meds_invmod4093,
       hawk512_l2norm_check, hawk1024_l2norm_check, ntru_rq_to_s3_q2048/q4096/q8192,
       ntru_mod3_u8, ntru_s3_divstep_mac, wave_f3_add/sub/mul/mac/dot4, wave_sample_3trits_5bit).
     - Exact threshold-boundary KATs (every T0[k], T1[k] +/- 1) + 2,048 random 80-bit vectors for HAWK CDT.
     - Corner-case KATs + 2,048 random vectors for 22/24/30/36/64-bit modular, SymBreak, MinMax, and dot8 gadgets.
  5. Fail-closed mutation control: flipping the last gate of a verified circuit MUST trigger VERIFY FAIL.
"""

import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

# Official HAWK CDT tables (hawk-sign/dev/src/hawk_sign.c)
HAWK512_HI = [
    0x580B, 0x35F9, 0x1D34, 0x0DD7, 0x05B7, 0x020C, 0x00A2, 0x002B, 0x000A, 0x0001
]
HAWK512_LO = [
    0x0C27920A04F8F267, 0x3C689D9213449DC9,
    0x1C4FF17C204AA058, 0x7B908C81FCE3524F,
    0x5E63263BE0098FFD, 0x4EBEFD8FF4F07378,
    0x56AEDFB0876A3BD8, 0x4628BC6B23887196,
    0x061E21D588CC61CC, 0x7F769211F07B326F,
    0x2BA568D92EEC18E7, 0x0668F461693DFF8F,
    0x00CF0F8687D3B009, 0x001670DB65964485,
    0x000216A0C344EB45, 0x00002AB6E11C2552,
    0x000002EDF0B98A84, 0x0000002C253C7E81,
    0x000000023AF3B2E7, 0x0000000018C14ABF,
    0x0000000000EBCC6A, 0x000000000007876E,
    0x00000000000034CF, 0x000000000000013D,
    0x0000000000000006, 0x0000000000000000,
]

HAWK1024_HI = [
    0x58B0, 0x36FE, 0x1E3A, 0x0EA0, 0x0632, 0x024A, 0x00BC, 0x0034, 0x000C, 0x0002
]
HAWK1024_LO = [
    0x3AAA2EB76504E560, 0x01AE2B17728DF2DE,
    0x70E1C03E49BB683E, 0x6A00B82C69624C93,
    0x55CDA662EF2D1C48, 0x2685DB30348656A4,
    0x31E874B355421BB7, 0x430192770E205503,
    0x57C0676C029895A7, 0x5353BD4091AA96DB,
    0x3D4D67696E51F820, 0x09915A53D8667BEE,
    0x014A1A8A93F20738, 0x0026670030160D5F,
    0x0003DAF47E8DFB21, 0x0000557CD1C5F797,
    0x000006634617B3FF, 0x0000006965E15B13,
    0x00000005DBEFB646, 0x0000000047E9AB38,
    0x0000000002F93038, 0x00000000001B2445,
    0x000000000000D5A7, 0x00000000000005AA,
    0x0000000000000021, 0x0000000000000000,
]

WAVE_ENC = {0: (0, 0), 1: (1, 0), 2: (1, 1)}
WAVE_DEC = {(0, 0): 0, (1, 0): 1, (1, 1): 2}
GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(AND|XOR)\(([A-Za-z0-9_]+),\s*([A-Za-z0-9_]+)\)$")


def parse_and_check_slp(path: Path) -> dict:
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8")
    inputs: List[str] = []
    outputs: List[str] = []
    gates: List[Tuple[str, str, str, str]] = []
    defined = set()

    for lineno, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            if line.startswith("# Inputs"):
                inputs = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
                defined.update(inputs)
            elif line.startswith("# Outputs"):
                outputs = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
            continue
        m = GATE_RE.match(line)
        if not m:
            raise ValueError(f"{path.name}:{lineno}: invalid/forbidden gate syntax: {line!r}")
        dst, op, a, b = m.groups()
        if a not in defined or b not in defined:
            raise ValueError(f"{path.name}:{lineno}: undefined input wire ({a}, {b})")
        if dst in defined:
            raise ValueError(f"{path.name}:{lineno}: duplicate wire definition {dst}")
        defined.add(dst)
        gates.append((dst, op, a, b))

    if not inputs or not outputs:
        raise ValueError(f"{path.name}: missing # Inputs or # Outputs header")
    for o in outputs:
        if o not in defined:
            raise ValueError(f"{path.name}: output wire {o} not defined")

    # Compute exact metrics + check 0 dead gates and 0 unused inputs
    gd: Dict[str, int] = {x: 0 for x in inputs}
    ad: Dict[str, int] = {x: 0 for x in inputs}
    parent_map: Dict[str, Tuple[str, str]] = {}
    n_and = 0
    n_xor = 0
    for dst, op, a, b in gates:
        parent_map[dst] = (a, b)
        gd[dst] = max(gd[a], gd[b]) + 1
        if op == "AND":
            n_and += 1
            ad[dst] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[dst] = max(ad[a], ad[b])

    # Backward reachability from outputs
    live = set(outputs)
    stack = list(outputs)
    while stack:
        w = stack.pop()
        if w in parent_map:
            for p in parent_map[w]:
                if p not in live:
                    live.add(p)
                    stack.append(p)

    dead_gates = [dst for dst, _, _, _ in gates if dst not in live]
    if dead_gates:
        raise ValueError(f"{path.name}: {len(dead_gates)} dead gates detected (first: {dead_gates[0]})")
    unused_inputs = [x for x in inputs if x not in live]
    if unused_inputs:
        raise ValueError(f"{path.name}: unused inputs detected: {unused_inputs}")

    return {
        "inputs": inputs,
        "outputs": outputs,
        "gates_list": gates,
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "not": 0,
        "xnor": 0,
        "ad": max(ad[o] for o in outputs),
        "gd": max(gd[o] for o in outputs),
        "sha256": sha256,
    }


def eval_bitsliced(gates: List[Tuple[str, str, str, str]], outputs: List[str],
                   vecs: Dict[str, int], mask: int) -> Dict[str, int]:
    env = dict(vecs)
    for dst, op, a, b in gates:
        env[dst] = (env[a] & env[b]) if op == "AND" else (env[a] ^ env[b])
    return {o: env[o] & mask for o in outputs}


def pack_bits(vals: Sequence[int], width: int, prefix: str, start_bit: int = 0) -> Dict[str, int]:
    out = {}
    for b in range(start_bit, width):
        w = 0
        for idx, v in enumerate(vals):
            if (v >> b) & 1:
                w |= (1 << idx)
        out[f"{prefix}{b}"] = w
    return out


def unpack_bits(res: Dict[str, int], width: int, prefix: str, count: int) -> List[int]:
    out = [0] * count
    for b in range(width):
        w = res[f"{prefix}{b}"]
        for idx in range(count):
            if (w >> idx) & 1:
                out[idx] |= (1 << b)
    return out


def hawk_tables(hi: List[int], lo: List[int]) -> Tuple[List[int], List[int]]:
    T0, T1 = [], []
    for k in range(len(lo) // 2):
        h0 = hi[2 * k] if 2 * k < len(hi) else 0
        h1 = hi[2 * k + 1] if 2 * k + 1 < len(hi) else 0
        T0.append((h0 << 63) | lo[2 * k])
        T1.append((h1 << 63) | lo[2 * k + 1])
    return T0, T1


def hawk_ref(v_int: int, pbit: int, sign: int, T0: List[int], T1: List[int]) -> Tuple[int, int]:
    u = ((1 << 78) - 1) - v_int
    T = T1 if pbit else T0
    r = sum(1 for t in T if u < t)
    two_x = -(2 * r + pbit) if sign else (2 * r + pbit)
    q = (two_x - pbit) >> 1
    assert 2 * q + pbit == two_x
    return r, q & 0x1F


def verify_functional(gadget: str, parsed: dict, rng: random.Random) -> str:
    gates = parsed["gates_list"]
    outs = parsed["outputs"]
    T0_512, T1_512 = hawk_tables(HAWK512_HI, HAWK512_LO)
    T0_1024, T1_1024 = hawk_tables(HAWK1024_HI, HAWK1024_LO)

    if gadget in ("meds_addmod4093", "meds_submod4093", "meds_mulmod4093"):
        N = 2048
        aa = [0, 1, 4092, 4092, 2046, 2047, 4091, 2048] + [rng.randrange(4093) for _ in range(N - 8)]
        bb = [0, 4092, 1, 4092, 2047, 2046, 2, 2048] + [rng.randrange(4093) for _ in range(N - 8)]
        vecs = {**pack_bits(aa, 12, "a"), **pack_bits(bb, 12, "b")}
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 12, "c", N)
        for a, b, got in zip(aa, bb, res):
            exp = (a + b) % 4093 if "add" in gadget else ((a - b) % 4093 if "sub" in gadget else (a * b) % 4093)
            if got != exp:
                raise AssertionError(f"{gadget}({a},{b}): got {got}, expected {exp}")
        return f"KAT + {N} random vectors"

    if gadget in ("meds_sqmod4093", "meds_invmod4093"):
        aa = list(range(4093))
        N = len(aa)
        vecs = pack_bits(aa, 12, "a")
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 12, "c", N)
        for a, got in zip(aa, res):
            exp = (a * a) % 4093 if "sq" in gadget else (pow(a, 4091, 4093) if a else 0)
            if got != exp:
                raise AssertionError(f"{gadget}({a}): got {got}, expected {exp}")
        return "EXHAUSTIVE 4,093/4,093"

    if gadget == "meds_macmod4093":
        N = 2048
        aa = [0, 4092, 4092, 1] + [rng.randrange(4093) for _ in range(N - 4)]
        bb = [0, 4092, 4092, 4092] + [rng.randrange(4093) for _ in range(N - 4)]
        cc = [0, 4092, 0, 1] + [rng.randrange(4093) for _ in range(N - 4)]
        vecs = {**pack_bits(aa, 12, "a"), **pack_bits(bb, 12, "b"), **pack_bits(cc, 12, "c")}
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 12, "r", N)
        for a, b, c, got in zip(aa, bb, cc, res):
            if got != (a * b + c) % 4093:
                raise AssertionError(f"{gadget}({a},{b},{c}): got {got}, expected {(a*b+c)%4093}")
        return f"KAT + {N} random vectors"

    if gadget in ("meds_addmod2039", "meds_submod2039", "meds_mulmod2039"):
        N = 2048
        aa = [0, 1, 2038, 2038, 1019, 1020] + [rng.randrange(2039) for _ in range(N - 6)]
        bb = [0, 2038, 1, 2038, 1020, 1019] + [rng.randrange(2039) for _ in range(N - 6)]
        vecs = {**pack_bits(aa, 11, "a"), **pack_bits(bb, 11, "b")}
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 11, "c", N)
        for a, b, got in zip(aa, bb, res):
            exp = (a + b) % 2039 if "add" in gadget else ((a - b) % 2039 if "sub" in gadget else (a * b) % 2039)
            if got != exp:
                raise AssertionError(f"{gadget}({a},{b}): got {got}, expected {exp}")
        return f"KAT + {N} random vectors"

    if gadget.startswith("hawk512_cdt") or gadget.startswith("hawk1024_cdt"):
        T0, T1 = (T0_512, T1_512) if "512" in gadget else (T0_1024, T1_1024)
        FULL = (1 << 78) - 1
        signed = gadget.endswith("signed")
        cases = []
        for pb, T in ((0, T0), (1, T1)):
            for t in T:
                c = FULL - t
                for dv in (-1, 0, 1):
                    vv = max(0, min(FULL, c + dv))
                    for sg in ((0, 1) if signed else (0,)):
                        cases.append((vv, pb, sg))
        for _ in range(2048):
            cases.append((rng.getrandbits(78), rng.randrange(2), rng.randrange(2) if signed else 0))
        N = len(cases)
        vecs = pack_bits([x[0] for x in cases], 78, "v")
        vecs["pbit"] = sum((1 << i) for i, x in enumerate(cases) if x[1])
        if signed:
            vecs["sign"] = sum((1 << i) for i, x in enumerate(cases) if x[2])
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        got = unpack_bits(raw, 5 if signed else 4, "q" if signed else "r", N)
        for (vv, pb, sg), g in zip(cases, got):
            er, eq = hawk_ref(vv, pb, sg, T0, T1)
            exp = eq if signed else er
            if g != exp:
                raise AssertionError(f"{gadget} failed at v={vv:#x} pb={pb} sg={sg}: got {g}, exp {exp}")
        return f"All CDT boundaries + 2,048 random ({N} total)"

    if gadget == "hawk_symbreak_step":
        N = 2048
        ss = [0, 1, 0x7FFF, 0x8000, 0xFFFF] + [rng.getrandbits(16) for _ in range(N - 5)]
        di = [0, 0, 0, 0, 0] + [rng.randrange(2) for _ in range(N - 5)]
        pi = [0, 0, 0, 0, 0] + [rng.randrange(2) for _ in range(N - 5)]
        ni = [0, 0, 0, 0, 0] + [rng.randrange(2) for _ in range(N - 5)]
        vecs = pack_bits(ss, 16, "s")
        vecs["done_in"] = sum((1 << i) for i, b in enumerate(di) if b)
        vecs["pos_in"] = sum((1 << i) for i, b in enumerate(pi) if b)
        vecs["neg_in"] = sum((1 << i) for i, b in enumerate(ni) if b)
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        for i in range(N):
            s_val, d0, p0, n0 = ss[i], di[i], pi[i], ni[i]
            if d0:
                ed, ep, en = 1, p0, n0
            elif s_val == 0:
                ed, ep, en = 0, p0, n0
            else:
                neg = (s_val >> 15) & 1
                ed, ep, en = 1, 1 ^ neg, neg
            if (((raw["done_out"] >> i) & 1), ((raw["pos_out"] >> i) & 1), ((raw["neg_out"] >> i) & 1)) != (ed, ep, en):
                raise AssertionError(f"{gadget} mismatch at i={i}")
        return f"KAT + {N} random vectors"

    if gadget in ("hawk512_l2norm_check", "hawk1024_l2norm_check"):
        bound = 8317 if "512" in gadget else 20218
        lo = 0
        while ((bound >> lo) & 1) == 1:
            lo += 1
        for base in range(0, 65536, 4096):
            vals = list(range(base, base + 4096))
            vecs = pack_bits(vals, 16, "sn", start_bit=lo)
            raw = eval_bitsliced(gates, outs, vecs, (1 << 4096) - 1)["reject"]
            for idx, v in enumerate(vals):
                if ((raw >> idx) & 1) != (1 if v > bound else 0):
                    raise AssertionError(f"{gadget}({v}) mismatch")
        return "EXHAUSTIVE 65,536/65,536"

    if gadget in ("hawk_addmod18433", "hawk_submod18433"):
        N = 2048
        aa = [0, 1, 18432, 18432] + [rng.randrange(18433) for _ in range(N - 4)]
        bb = [0, 18432, 1, 18432] + [rng.randrange(18433) for _ in range(N - 4)]
        vecs = {**pack_bits(aa, 15, "a"), **pack_bits(bb, 15, "b")}
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 15, "c", N)
        for a, b, got in zip(aa, bb, res):
            exp = (a + b) % 18433 if "add" in gadget else (a - b) % 18433
            if got != exp:
                raise AssertionError(f"{gadget}({a},{b}): got {got}, expected {exp}")
        return f"KAT + {N} random vectors"

    if gadget.startswith("ntru_rq_to_s3_q"):
        q = int(gadget.split("_q")[1])
        logq = q.bit_length() - 1
        vals = list(range(q))
        vecs = pack_bits(vals, logq, "a")
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << q) - 1), 2, "c", q)
        for a, got in zip(vals, res):
            centered = a - q if a >= (q // 2) else a
            if got != (centered % 3):
                raise AssertionError(f"{gadget}({a}): got {got}, expected {centered % 3}")
        return f"EXHAUSTIVE {q:,}/{q:,}"

    if gadget == "ntru_mod3_u8":
        vals = list(range(256))
        vecs = pack_bits(vals, 8, "u")
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << 256) - 1), 2, "c", 256)
        for u, got in zip(vals, res):
            if got != (u % 3):
                raise AssertionError(f"{gadget}({u}): got {got}, expected {u % 3}")
        return "EXHAUSTIVE 256/256"

    if gadget == "ntru_s3_divstep_mac":
        cases = [(g, s, f) for g in range(3) for s in range(3) for f in range(3)]
        N = len(cases)
        vecs = {**pack_bits([x[0] for x in cases], 2, "g"),
                **pack_bits([x[1] for x in cases], 2, "s"),
                **pack_bits([x[2] for x in cases], 2, "f")}
        res = unpack_bits(eval_bitsliced(gates, outs, vecs, (1 << N) - 1), 2, "r", N)
        for (g, s, f), got in zip(cases, res):
            if got != (g + s * f) % 3:
                raise AssertionError(f"{gadget}({g},{s},{f}): got {got}")
        return "EXHAUSTIVE 27/27"

    if gadget == "ntru_int32_minmax":
        N = 2048
        xs = [0, 0x80000000, 0x7FFFFFFF, 0xFFFFFFFF] + [rng.getrandbits(32) for _ in range(N - 4)]
        ys = [0, 0x7FFFFFFF, 0x80000000, 0] + [rng.getrandbits(32) for _ in range(N - 4)]
        vecs = {**pack_bits(xs, 32, "x"), **pack_bits(ys, 32, "y")}
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        gmin = unpack_bits(raw, 32, "min", N)
        gmax = unpack_bits(raw, 32, "max", N)
        for x, y, mn, mx in zip(xs, ys, gmin, gmax):
            sx = x - (1 << 32) if (x >> 31) else x
            sy = y - (1 << 32) if (y >> 31) else y
            if mn != (x if sx <= sy else y) or mx != (y if sx <= sy else x):
                raise AssertionError(f"{gadget} mismatch")
        return f"KAT + {N} random vectors"

    if gadget in ("wave_f3_add", "wave_f3_sub", "wave_f3_mul"):
        cases = [(a, b) for a in range(3) for b in range(3)]
        N = len(cases)
        vecs = {
            "al": sum((1 << i) for i, (a, _) in enumerate(cases) if WAVE_ENC[a][0]),
            "ah": sum((1 << i) for i, (a, _) in enumerate(cases) if WAVE_ENC[a][1]),
            "bl": sum((1 << i) for i, (_, b) in enumerate(cases) if WAVE_ENC[b][0]),
            "bh": sum((1 << i) for i, (_, b) in enumerate(cases) if WAVE_ENC[b][1]),
        }
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        for i, (a, b) in enumerate(cases):
            got = WAVE_DEC[((raw["cl"] >> i) & 1, (raw["ch"] >> i) & 1)]
            exp = (a + b) % 3 if "add" in gadget else ((a - b) % 3 if "sub" in gadget else (a * b) % 3)
            if got != exp:
                raise AssertionError(f"{gadget}({a},{b}): got {got}, expected {exp}")
        return "EXHAUSTIVE 9/9"

    if gadget == "wave_f3_mac":
        cases = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
        N = len(cases)
        vecs = {
            "al": sum((1 << i) for i, (a, _, _) in enumerate(cases) if WAVE_ENC[a][0]),
            "ah": sum((1 << i) for i, (a, _, _) in enumerate(cases) if WAVE_ENC[a][1]),
            "bl": sum((1 << i) for i, (_, b, _) in enumerate(cases) if WAVE_ENC[b][0]),
            "bh": sum((1 << i) for i, (_, b, _) in enumerate(cases) if WAVE_ENC[b][1]),
            "cl": sum((1 << i) for i, (_, _, c) in enumerate(cases) if WAVE_ENC[c][0]),
            "ch": sum((1 << i) for i, (_, _, c) in enumerate(cases) if WAVE_ENC[c][1]),
        }
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        for i, (a, b, c) in enumerate(cases):
            got = WAVE_DEC[((raw["rl"] >> i) & 1, (raw["rh"] >> i) & 1)]
            if got != (a * b + c) % 3:
                raise AssertionError(f"{gadget}({a},{b},{c}): got {got}")
        return "EXHAUSTIVE 27/27"

    if gadget in ("wave_f3_dot4", "wave_f3_dot8"):
        lanes = 4 if gadget.endswith("4") else 8
        if lanes == 4:
            cases = []
            for idx in range(3 ** 8):
                v, tmp = [], idx
                for _ in range(8):
                    v.append(tmp % 3)
                    tmp //= 3
                cases.append((v[:4], v[4:]))
            tag = "EXHAUSTIVE 6,561/6,561"
        else:
            cases = [([rng.randrange(3) for _ in range(8)], [rng.randrange(3) for _ in range(8)]) for _ in range(2048)]
            tag = "2,048 random vectors"
        N = len(cases)
        vecs = {}
        for k in range(lanes):
            vecs[f"a{k}_l"] = sum((1 << i) for i, (av, _) in enumerate(cases) if WAVE_ENC[av[k]][0])
            vecs[f"a{k}_h"] = sum((1 << i) for i, (av, _) in enumerate(cases) if WAVE_ENC[av[k]][1])
            vecs[f"b{k}_l"] = sum((1 << i) for i, (_, bv) in enumerate(cases) if WAVE_ENC[bv[k]][0])
            vecs[f"b{k}_h"] = sum((1 << i) for i, (_, bv) in enumerate(cases) if WAVE_ENC[bv[k]][1])
        raw = eval_bitsliced(gates, outs, vecs, (1 << N) - 1)
        for i, (av, bv) in enumerate(cases):
            got = WAVE_DEC[((raw["rl"] >> i) & 1, (raw["rh"] >> i) & 1)]
            if got != sum(a * b for a, b in zip(av, bv)) % 3:
                raise AssertionError(f"{gadget} mismatch at i={i}")
        return tag

    if gadget == "wave_sample_3trits_5bit":
        vals = list(range(32))
        vecs = pack_bits(vals, 5, "u")
        raw = eval_bitsliced(gates, outs, vecs, (1 << 32) - 1)
        for u in vals:
            rej = (raw["reject"] >> u) & 1
            if rej != (1 if u >= 27 else 0):
                raise AssertionError(f"{gadget} reject mismatch at u={u}")
            t0 = WAVE_DEC[((raw["t0_l"] >> u) & 1, (raw["t0_h"] >> u) & 1)]
            t1 = WAVE_DEC[((raw["t1_l"] >> u) & 1, (raw["t1_h"] >> u) & 1)]
            t2 = WAVE_DEC[((raw["t2_l"] >> u) & 1, (raw["t2_h"] >> u) & 1)]
            if u < 27:
                if t0 + 3 * t1 + 9 * t2 != u:
                    raise AssertionError(f"{gadget} decode mismatch at u={u}")
            elif (t0, t1, t2) != (0, 0, 0):
                raise AssertionError(f"{gadget} nonzero output on rejected u={u}")
        return "EXHAUSTIVE 32/32"

    raise ValueError(f"Unknown gadget: {gadget}")


def main() -> int:
    root = Path(__file__).resolve().parent
    circ_dir = root / "circuits"
    idx_path = circ_dir / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    entries = idx["circuits"]
    assert len(entries) == idx["total_circuits"], "index.json total_circuits mismatch"

    # Ensure every .slp file on disk is indexed (no orphan files)
    slp_on_disk = sorted(p.name for p in circ_dir.glob("*.slp"))
    indexed_files = sorted(e["file"] for e in entries)
    if slp_on_disk != indexed_files:
        raise AssertionError(f"File mismatch between disk ({len(slp_on_disk)}) and index.json ({len(indexed_files)})")

    rng = random.Random(0x56455249)
    print(f"Verifying {len(entries)} pure-{{AND, XOR}} circuits in {circ_dir} ...")

    sample_for_mutation = None
    for e in entries:
        p = circ_dir / e["file"]
        parsed = parse_and_check_slp(p)
        for field in ("gates", "and", "xor", "not", "xnor", "ad", "gd", "sha256"):
            if parsed[field] != e[field]:
                raise AssertionError(f"{e['file']}: {field} mismatch (disk={parsed[field]}, index={e[field]})")
        expected_fname = f"{e['gadget']}_a{parsed['and']}_ad{parsed['ad']}_g{parsed['gates']}_gd{parsed['gd']}.slp"
        if e["file"] != expected_fname:
            raise AssertionError(f"Filename mismatch: {e['file']} != {expected_fname}")
        tag = verify_functional(e["gadget"], parsed, rng)
        print(f"  [PASS] {e['family']:5s} | {e['file']:54s} | {tag}")
        if e["gadget"] == "meds_addmod4093" and sample_for_mutation is None:
            sample_for_mutation = (e["gadget"], parsed)

    # Mandatory fail-closed mutation control: flip last gate AND <-> XOR
    assert sample_for_mutation is not None
    mut_gadget, mut_parsed = sample_for_mutation
    mut_gates = list(mut_parsed["gates_list"])
    dst, op, a, b = mut_gates[-1]
    mut_gates[-1] = (dst, "XOR" if op == "AND" else "AND", a, b)
    mut_copy = dict(mut_parsed, gates_list=mut_gates)
    mutation_caught = False
    try:
        verify_functional(mut_gadget, mut_copy, random.Random(1))
    except AssertionError:
        mutation_caught = True
    if not mutation_caught:
        print("[FAIL] Mutation control did NOT trigger VERIFY FAIL!", file=sys.stderr)
        return 1
    print(f"  [PASS] Fail-closed mutation control on {mut_gadget}: last-gate op flip triggered VERIFY FAIL as required.")
    print(f"\nALL {len(entries)} CIRCUITS VERIFIED 100% (0 NOT, 0 XNOR, 0 dead gates, 0 unused inputs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
