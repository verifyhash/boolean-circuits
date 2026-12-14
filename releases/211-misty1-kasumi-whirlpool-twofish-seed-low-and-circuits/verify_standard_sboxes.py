#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Standard Cipher & Hash S-Box Circuits:
  - MISTY1 (RFC 2994 / ISO/IEC 18033-3): S7 (7->7), S9 (9->9) + Full ECB KAT
  - KASUMI (3GPP TS 35.202):             S7 (7->7), S9 (9->9) + Full ECB KAT
  - Whirlpool (ISO/IEC 10118-3):         S, S^-1 (8->8)       + Full 512-bit Hash KAT
  - Twofish (Schneier et al. 1998):      q0, q1 (8->8)        + Full 128-bit ECB KAT
  - SEED (RFC 4269 / ISO/IEC 18033-3):   S1, S2 (8->8)        + Full 128-bit ECB KAT

Checks:
  1. Strict {AND, XOR, XNOR} basis (0 NOT, 0 OR, 0 constants), topological order,
     no duplicate/trivial gates, 0 unused inputs, 0 dead gates.
  2. Exact agreement between .slp header, filename, and circuits/index.json.
  3. 100% exhaustive truth-table equivalence across all 2^n inputs (128 / 256 / 512).
  4. Official standard full-cipher / hash KATs evaluated directly via the parsed .slp circuits.
  5. Fail-closed last-gate mutation control on every circuit.
"""
import json, pathlib, re, struct, sys, time

ROOT = pathlib.Path(__file__).resolve().parent

# --- Pure algebraic specifications of all 10 S-boxes ---
def gf_mul(a, b, poly, deg):
    r = 0
    hi = 1 << (deg - 1)
    red = poly & ((1 << deg) - 1)
    for _ in range(deg):
        if b & 1: r ^= a
        h = a & hi
        a = (a << 1) & ((1 << deg) - 1)
        if h: a ^= red
        b >>= 1
    return r

def gf_pow(a, e, poly, deg):
    if a == 0: return 0
    r = 1
    while e:
        if e & 1: r = gf_mul(r, a, poly, deg)
        a = gf_mul(a, a, poly, deg)
        e >>= 1
    return r

def apply_cols(cols, x, n):
    y = 0
    for j in range(n):
        if (x >> j) & 1: y ^= cols[j]
    return y

# 1. MISTY1 & KASUMI S7 (x^13 in GF(2^7) mod z^7 + z^3 + 1 = 0x89)
_MISTY_S7_B = [0x29, 0x3a, 0x76, 0x44, 0x58, 0x54, 0x0a]
MISTY1_S7 = [apply_cols(_MISTY_S7_B, gf_pow(x, 13, 0x89, 7), 7) ^ 0x1b for x in range(128)]
def _rev7(x):
    r = 0
    for i in range(7):
        if (x >> i) & 1: r |= (1 << (6 - i))
    return r
_KAS_S7_POUT = [6, 2, 5, 1, 3, 0, 4]
def _perm7(v, p):
    r = 0
    for i, pi in enumerate(p):
        if (v >> i) & 1: r |= (1 << pi)
    return r
KASUMI_S7 = [_perm7(MISTY1_S7[_rev7(x)] ^ 0x1b, _KAS_S7_POUT) ^ 0x36 for x in range(128)]

# MISTY1 S9 (RFC 2994 Section 2.2) and KASUMI S9 (3GPP TS 35.202 Section 4.5)
MISTY1_S9 = [451, 203, 339, 415, 483, 233, 251, 53, 385, 185, 279, 491, 307, 9, 45, 211, 199, 330, 55, 126, 235, 356, 403, 472, 163, 286, 85, 44, 29, 418, 355, 280, 331, 338, 466, 15, 43, 48, 314, 229, 273, 312, 398, 99, 227, 200, 500, 27, 1, 157, 248, 416, 365, 499, 28, 326, 125, 209, 130, 490, 387, 301, 244, 414, 467, 221, 482, 296, 480, 236, 89, 145, 17, 303, 38, 220, 176, 396, 271, 503, 231, 364, 182, 249, 216, 337, 257, 332, 259, 184, 340, 299, 430, 23, 113, 12, 71, 88, 127, 420, 308, 297, 132, 349, 413, 434, 419, 72, 124, 81, 458, 35, 317, 423, 357, 59, 66, 218, 402, 206, 193, 107, 159, 497, 300, 388, 250, 406, 481, 361, 381, 49, 384, 266, 148, 474, 390, 318, 284, 96, 373, 463, 103, 281, 101, 104, 153, 336, 8, 7, 380, 183, 36, 25, 222, 295, 219, 228, 425, 82, 265, 144, 412, 449, 40, 435, 309, 362, 374, 223, 485, 392, 197, 366, 478, 433, 195, 479, 54, 238, 494, 240, 147, 73, 154, 438, 105, 129, 293, 11, 94, 180, 329, 455, 372, 62, 315, 439, 142, 454, 174, 16, 149, 495, 78, 242, 509, 133, 253, 246, 160, 367, 131, 138, 342, 155, 316, 263, 359, 152, 464, 489, 3, 510, 189, 290, 137, 210, 399, 18, 51, 106, 322, 237, 368, 283, 226, 335, 344, 305, 327, 93, 275, 461, 121, 353, 421, 377, 158, 436, 204, 34, 306, 26, 232, 4, 391, 493, 407, 57, 447, 471, 39, 395, 198, 156, 208, 334, 108, 52, 498, 110, 202, 37, 186, 401, 254, 19, 262, 47, 429, 370, 475, 192, 267, 470, 245, 492, 269, 118, 276, 427, 117, 268, 484, 345, 84, 287, 75, 196, 446, 247, 41, 164, 14, 496, 119, 77, 378, 134, 139, 179, 369, 191, 270, 260, 151, 347, 352, 360, 215, 187, 102, 462, 252, 146, 453, 111, 22, 74, 161, 313, 175, 241, 400, 10, 426, 323, 379, 86, 397, 358, 212, 507, 333, 404, 410, 135, 504, 291, 167, 440, 321, 60, 505, 320, 42, 341, 282, 417, 408, 213, 294, 431, 97, 302, 343, 476, 114, 394, 170, 150, 277, 239, 69, 123, 141, 325, 83, 95, 376, 178, 46, 32, 469, 63, 457, 487, 428, 68, 56, 20, 177, 363, 171, 181, 90, 386, 456, 468, 24, 375, 100, 207, 109, 256, 409, 304, 346, 5, 288, 443, 445, 224, 79, 214, 319, 452, 298, 21, 6, 255, 411, 166, 67, 136, 80, 351, 488, 289, 115, 382, 188, 194, 201, 371, 393, 501, 116, 460, 486, 424, 405, 31, 65, 13, 442, 50, 61, 465, 128, 168, 87, 441, 354, 328, 217, 261, 98, 122, 33, 511, 274, 264, 448, 169, 285, 432, 422, 205, 243, 92, 258, 91, 473, 324, 502, 173, 165, 58, 459, 310, 383, 70, 225, 30, 477, 230, 311, 506, 389, 140, 143, 64, 437, 190, 120, 0, 172, 272, 350, 292, 2, 444, 162, 234, 112, 508, 278, 348, 76, 450]
KASUMI_S9 = [167, 239, 161, 379, 391, 334, 9, 338, 38, 226, 48, 358, 452, 385, 90, 397, 183, 253, 147, 331, 415, 340, 51, 362, 306, 500, 262, 82, 216, 159, 356, 177, 175, 241, 489, 37, 206, 17, 0, 333, 44, 254, 378, 58, 143, 220, 81, 400, 95, 3, 315, 245, 54, 235, 218, 405, 472, 264, 172, 494, 371, 290, 399, 76, 165, 197, 395, 121, 257, 480, 423, 212, 240, 28, 462, 176, 406, 507, 288, 223, 501, 407, 249, 265, 89, 186, 221, 428, 164, 74, 440, 196, 458, 421, 350, 163, 232, 158, 134, 354, 13, 250, 491, 142, 191, 69, 193, 425, 152, 227, 366, 135, 344, 300, 276, 242, 437, 320, 113, 278, 11, 243, 87, 317, 36, 93, 496, 27, 487, 446, 482, 41, 68, 156, 457, 131, 326, 403, 339, 20, 39, 115, 442, 124, 475, 384, 508, 53, 112, 170, 479, 151, 126, 169, 73, 268, 279, 321, 168, 364, 363, 292, 46, 499, 393, 327, 324, 24, 456, 267, 157, 460, 488, 426, 309, 229, 439, 506, 208, 271, 349, 401, 434, 236, 16, 209, 359, 52, 56, 120, 199, 277, 465, 416, 252, 287, 246, 6, 83, 305, 420, 345, 153, 502, 65, 61, 244, 282, 173, 222, 418, 67, 386, 368, 261, 101, 476, 291, 195, 430, 49, 79, 166, 330, 280, 383, 373, 128, 382, 408, 155, 495, 367, 388, 274, 107, 459, 417, 62, 454, 132, 225, 203, 316, 234, 14, 301, 91, 503, 286, 424, 211, 347, 307, 140, 374, 35, 103, 125, 427, 19, 214, 453, 146, 498, 314, 444, 230, 256, 329, 198, 285, 50, 116, 78, 410, 10, 205, 510, 171, 231, 45, 139, 467, 29, 86, 505, 32, 72, 26, 342, 150, 313, 490, 431, 238, 411, 325, 149, 473, 40, 119, 174, 355, 185, 233, 389, 71, 448, 273, 372, 55, 110, 178, 322, 12, 469, 392, 369, 190, 1, 109, 375, 137, 181, 88, 75, 308, 260, 484, 98, 272, 370, 275, 412, 111, 336, 318, 4, 504, 492, 259, 304, 77, 337, 435, 21, 357, 303, 332, 483, 18, 47, 85, 25, 497, 474, 289, 100, 269, 296, 478, 270, 106, 31, 104, 433, 84, 414, 486, 394, 96, 99, 154, 511, 148, 413, 361, 409, 255, 162, 215, 302, 201, 266, 351, 343, 144, 441, 365, 108, 298, 251, 34, 182, 509, 138, 210, 335, 133, 311, 352, 328, 141, 396, 346, 123, 319, 450, 281, 429, 228, 443, 481, 92, 404, 485, 422, 248, 297, 23, 213, 130, 466, 22, 217, 283, 70, 294, 360, 419, 127, 312, 377, 7, 468, 194, 2, 117, 295, 463, 258, 224, 447, 247, 187, 80, 398, 284, 353, 105, 390, 299, 471, 470, 184, 57, 200, 348, 63, 204, 188, 33, 451, 97, 30, 310, 219, 94, 160, 129, 493, 64, 179, 263, 102, 189, 207, 114, 402, 438, 477, 387, 122, 192, 42, 381, 5, 145, 118, 180, 449, 293, 323, 136, 380, 43, 66, 60, 455, 341, 445, 202, 432, 8, 237, 15, 376, 436, 464, 59, 461]

# 2. Whirlpool S & S^-1 (ISO/IEC 10118-3 mini-boxes E, E^-1, R)
_WP_E = [0x1,0xb,0x9,0xc,0xd,0x6,0xf,0x3,0xe,0x8,0x7,0x4,0xa,0x2,0x5,0x0]
_WP_Ei = [0]*16
for _i, _v in enumerate(_WP_E): _WP_Ei[_v] = _i
_WP_R = [0x7,0xc,0xb,0xd,0xe,0x4,0x9,0xf,0x6,0x3,0x8,0xa,0x2,0x5,0x1,0x0]
WHIRLPOOL_S = [(_WP_E[_WP_E[x>>4] ^ _WP_R[_WP_E[x>>4] ^ _WP_Ei[x&0xf]]] << 4) |
                _WP_Ei[_WP_Ei[x&0xf] ^ _WP_R[_WP_E[x>>4] ^ _WP_Ei[x&0xf]]] for x in range(256)]
WHIRLPOOL_S_INV = [WHIRLPOOL_S.index(y) for y in range(256)]

# 3. Twofish q0 & q1 (Schneier et al. 1998, Section 4.3.5)
_TF_Q0_T = [
    [0x8,0x1,0x7,0xd,0x6,0xf,0x3,0x2,0x0,0xb,0x5,0x9,0xe,0xc,0xa,0x4],
    [0xe,0xc,0xb,0x8,0x1,0x2,0x3,0x5,0xf,0x4,0xa,0x6,0x7,0x0,0x9,0xd],
    [0xb,0xa,0x5,0xe,0x6,0xd,0x9,0x0,0xc,0x8,0xf,0x3,0x2,0x4,0x7,0x1],
    [0xd,0x7,0xf,0x4,0x1,0x2,0x6,0xe,0x9,0xb,0x3,0x0,0x8,0x5,0xc,0xa],
]
_TF_Q1_T = [
    [0x2,0x8,0xb,0xd,0xf,0x7,0x6,0xe,0x3,0x1,0x9,0x4,0x0,0xa,0xc,0x5],
    [0x1,0xe,0x2,0xb,0x4,0xc,0x3,0x7,0x6,0xd,0xa,0x5,0xf,0x9,0x0,0x8],
    [0x4,0xc,0x7,0x5,0x1,0x6,0x9,0xa,0x0,0xe,0xd,0x8,0x2,0xb,0x3,0xf],
    [0xb,0x9,0x5,0x1,0xc,0x3,0xd,0xe,0x6,0x4,0x7,0xf,0x2,0x0,0x8,0xa],
]
def _eval_tf_q(x, t):
    a0, b0 = x >> 4, x & 0xf
    a1 = a0 ^ b0
    b1 = a0 ^ ((b0 >> 1) | ((b0 & 1) << 3)) ^ ((8 * a0) & 0xf)
    a2, b2 = t[0][a1], t[1][b1]
    a3 = a2 ^ b2
    b3 = a2 ^ ((b2 >> 1) | ((b2 & 1) << 3)) ^ ((8 * a2) & 0xf)
    return (t[3][b3] << 4) | t[2][a3]
TWOFISH_Q0 = [_eval_tf_q(x, _TF_Q0_T) for x in range(256)]
TWOFISH_Q1 = [_eval_tf_q(x, _TF_Q1_T) for x in range(256)]

# 4. SEED S1 & S2 (RFC 4269: x^247 and x^251 in GF(2^8) mod 0x163 + affine)
_SEED_M1 = [0x2c, 0xd0, 0x69, 0xc2, 0x41, 0x44, 0x58, 0xe2]
_SEED_M2 = [0xd0, 0x2a, 0xe1, 0x2c, 0x21, 0x30, 0xa2, 0x6c]
SEED_S1 = [apply_cols(_SEED_M1, gf_pow(x, 247, 0x163, 8), 8) ^ 0xa9 for x in range(256)]
SEED_S2 = [apply_cols(_SEED_M2, gf_pow(x, 251, 0x163, 8), 8) ^ 0x38 for x in range(256)]

TABLES = {
    ("MISTY1", "S9"): MISTY1_S9,
    ("KASUMI", "S9"): KASUMI_S9,
    ("MISTY1", "S7"): MISTY1_S7,
    ("KASUMI", "S7"): KASUMI_S7,
    ("Whirlpool", "S"): WHIRLPOOL_S,
    ("Whirlpool", "S^-1"): WHIRLPOOL_S_INV,
    ("Twofish", "q0"): TWOFISH_Q0,
    ("Twofish", "q1"): TWOFISH_Q1,
    ("SEED", "S1"): SEED_S1,
    ("SEED", "S2"): SEED_S2,
}

# --- SLP parser & bit-parallel exhaustive evaluator ---
def parse_slp(path):
    lines = path.read_text().splitlines()
    hdr = {}
    in_names, out_pairs, gates = [], [], []
    in_body = False
    for line in lines:
        s = line.strip()
        if not s: continue
        if s.startswith("# Metrics:"):
            for k, v in re.findall(r"(\w+)=(\d+)", s):
                hdr[k.lower()] = int(v)
            continue
        if s.startswith("#"): continue
        if s.startswith("INPUTS "):
            in_names = s.split()[1:]
        elif s.startswith("OUTPUTS "):
            for tok in s.split()[1:]:
                y, w = tok.split("=")
                out_pairs.append((y, w))
        elif s == "BEGIN":
            in_body = True
        elif s == "END":
            in_body = False
        elif in_body:
            m = re.match(r"^(\w+)\s*=\s*(AND|XOR|XNOR)\s+(\w+)\s+(\w+)$", s)
            if not m:
                raise ValueError(f"Invalid/forbidden gate syntax in {path.name}: {s}")
            gates.append((m.group(1), m.group(2), m.group(3), m.group(4)))
    return hdr, in_names, out_pairs, gates

def evaluate_slp_exhaustive(in_names, out_pairs, gates, mutate_last=False):
    n_in = len(in_names)
    N = 1 << n_in
    mask_all = (1 << N) - 1
    env = {}
    gd = {}
    ad = {}
    for i, nm in enumerate(in_names):
        tt = 0
        for x in range(N):
            if (x >> i) & 1: tt |= (1 << x)
        env[nm] = tt
        gd[nm] = 0
        ad[nm] = 0

    n_and = n_xor = n_xnor = 0
    seen_gates = set()
    used = set(w for _, w in out_pairs)
    for idx, (dst, op, a, b) in enumerate(gates):
        assert dst not in env, f"Redefined wire {dst}"
        assert a in env and b in env, f"Topological error on {dst}: {a}, {b}"
        assert a != b, f"Trivial gate {dst} = {op} {a} {b}"
        key = (op, min(a, b), max(a, b))
        assert key not in seen_gates, f"Duplicate gate {key}"
        seen_gates.add(key)
        used.add(a); used.add(b)
        eff_op = op
        if mutate_last and idx == len(gates) - 1:
            eff_op = "XOR" if op == "AND" else ("AND" if op == "XOR" else "XOR")
        if eff_op == "AND":
            env[dst] = env[a] & env[b]
            n_and += 1
            ad[dst] = max(ad[a], ad[b]) + 1
        elif eff_op == "XOR":
            env[dst] = env[a] ^ env[b]
            n_xor += 1
            ad[dst] = max(ad[a], ad[b])
        elif eff_op == "XNOR":
            env[dst] = (env[a] ^ env[b]) ^ mask_all
            n_xnor += 1
            ad[dst] = max(ad[a], ad[b])
        gd[dst] = max(gd[a], gd[b]) + 1

    if not mutate_last:
        for nm in in_names:
            assert nm in used, f"Unused input {nm}"
        for dst, _, _, _ in gates:
            assert dst in used, f"Dead gate {dst}"

    out_table = [0] * N
    for b_idx, (_, w) in enumerate(out_pairs):
        tt = env[w]
        for x in range(N):
            if (tt >> x) & 1:
                out_table[x] |= (1 << b_idx)

    metrics = {
        "inputs": n_in, "outputs": len(out_pairs),
        "and": n_and, "xor": n_xor, "xnor": n_xnor, "not": 0,
        "total": len(gates),
        "ad": max(ad[w] for _, w in out_pairs),
        "gd": max(gd[w] for _, w in out_pairs),
    }
    return out_table, metrics

# --- Official Full-Cipher / Hash KATs evaluated using parsed .slp tables ---
def kat_misty1(s7, s9):
    def fi(x, k):
        d9, d7 = (x >> 7) & 0x1ff, x & 0x7f
        d9 = s9[d9] ^ d7
        d7 = (s7[d7] ^ d9) & 0x7f
        d7 ^= (k >> 9) & 0x7f
        d9 ^= k & 0x1ff
        d9 = s9[d9] ^ d7
        return (d7 << 9) | d9
    def fl(x, k0, k1):
        d0, d1 = (x >> 16) & 0xffff, x & 0xffff
        d1 ^= (d0 & k0)
        d0 ^= (d1 | k1)
        return (d0 << 16) | d1
    key = bytes.fromhex("00112233445566778899aabbccddeeff")
    K = list(struct.unpack(">8H", key))
    EK = K + [fi(K[i], K[(i+1)%8]) for i in range(8)]
    def fo(x, k):
        t0, t1 = (x >> 16) & 0xffff, x & 0xffff
        t0 = fi(t0 ^ EK[k], EK[(k+5)%8 + 8]) ^ t1
        t1 = fi(t1 ^ EK[(k+2)%8], EK[(k+1)%8 + 8]) ^ t0
        t0 = fi(t0 ^ EK[(k+7)%8], EK[(k+3)%8 + 8]) ^ t1
        t1 ^= EK[(k+4)%8]
        return (t1 << 16) | t0

    def fl_rfc(x, k):
        if k % 2 == 0:
            k0, k1 = EK[(k//2)%8], EK[(k//2 + 6)%8 + 8]
        else:
            k0, k1 = EK[((k-1)//2 + 2)%8 + 8], EK[((k-1)//2 + 4)%8]
        return fl(x, k0, k1)
    def enc_rfc(blk):
        d0, d1 = struct.unpack(">2I", blk)
        d0 = fl_rfc(d0, 0); d1 = fl_rfc(d1, 1); d1 ^= fo(d0, 0); d0 ^= fo(d1, 1)
        d0 = fl_rfc(d0, 2); d1 = fl_rfc(d1, 3); d1 ^= fo(d0, 2); d0 ^= fo(d1, 3)
        d0 = fl_rfc(d0, 4); d1 = fl_rfc(d1, 5); d1 ^= fo(d0, 4); d0 ^= fo(d1, 5)
        d0 = fl_rfc(d0, 6); d1 = fl_rfc(d1, 7); d1 ^= fo(d0, 6); d0 ^= fo(d1, 7)
        d0 = fl_rfc(d0, 8); d1 = fl_rfc(d1, 9)
        return struct.pack(">2I", d1, d0)
    c1 = enc_rfc(bytes.fromhex("0123456789abcdef")).hex()
    c2 = enc_rfc(bytes.fromhex("fedcba9876543210")).hex()
    assert c1 == "8b1da5f56ab3d07c" and c2 == "04b68240b13be95d", (c1, c2)

def kat_kasumi(s7, s9):
    def rol16(v, s): return ((v << s) | (v >> (16 - s))) & 0xffff
    def fi(x, k):
        nine, seven = (x >> 7) & 0x1ff, x & 0x7f
        nine = s9[nine] ^ seven
        seven = (s7[seven] ^ nine) & 0x7f
        seven ^= (k >> 9) & 0x7f
        nine ^= k & 0x1ff
        nine = s9[nine] ^ seven
        seven = (s7[seven] ^ nine) & 0x7f
        return (seven << 9) | nine
    C = [0x0123,0x4567,0x89AB,0xCDEF,0xFEDC,0xBA98,0x7654,0x3210]
    def enc(key_hex, pt_hex):
        K = list(struct.unpack(">8H", bytes.fromhex(key_hex)))
        Kp = [K[i] ^ C[i] for i in range(8)]
        KL1 = [rol16(K[i], 1) for i in range(8)]
        KL2 = [Kp[(i+2)%8] for i in range(8)]
        KO1 = [rol16(K[(i+1)%8], 5) for i in range(8)]
        KO2 = [rol16(K[(i+5)%8], 8) for i in range(8)]
        KO3 = [rol16(K[(i+6)%8], 13) for i in range(8)]
        KI1 = [Kp[(i+4)%8] for i in range(8)]
        KI2 = [Kp[(i+3)%8] for i in range(8)]
        KI3 = [Kp[(i+7)%8] for i in range(8)]
        def fl(x, i):
            l, r = (x >> 16) & 0xffff, x & 0xffff
            r ^= rol16(l & KL1[i], 1)
            l ^= rol16(r | KL2[i], 1)
            return (l << 16) | r
        def fo(x, i):
            l, r = (x >> 16) & 0xffff, x & 0xffff
            l = fi(l ^ KO1[i], KI1[i]) ^ r
            r = fi(r ^ KO2[i], KI2[i]) ^ l
            l = fi(l ^ KO3[i], KI3[i]) ^ r
            return (r << 16) | l
        L, R = struct.unpack(">2I", bytes.fromhex(pt_hex))
        for i in range(8):
            if i % 2 == 0:
                f = fo(fl(L, i), i)
            else:
                f = fl(fo(L, i), i)
            L, R = R ^ f, L
        return struct.pack(">2I", L, R).hex()
    assert enc("00000000000000000000000000000001", "0000000000000000") == "2e1491cf70aa465d"
    assert enc("00008000000000000000000000000000", "0000000000000000") == "5f140686d7ad5a39"

def kat_whirlpool(sbox):
    # ISO/IEC 10118-3 Whirlpool 512-bit hash of "" and "abc"
    C_ROW = [1, 1, 4, 1, 8, 5, 2, 9]
    def gmul(a, b): return gf_mul(a, b, 0x11d, 8)
    def round_fn(state, rkey):
        # gamma (SubBytes)
        s = [[sbox[state[r][c]] for c in range(8)] for r in range(8)]
        # pi (ShiftColumns: column j shifted down by j)
        p = [[s[(r - c) % 8][c] for c in range(8)] for r in range(8)]
        # theta (MixRows: row * circulant(1,1,4,1,8,5,2,9))
        t = [[0]*8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                acc = 0
                for k in range(8):
                    acc ^= gmul(p[r][k], C_ROW[(c - k) % 8])
                t[r][c] = acc ^ rkey[r][c]
        return t
    def compress(H, blk):
        K = [list(H[r]) for r in range(8)]
        st = [[H[r][c] ^ blk[r*8 + c] for c in range(8)] for r in range(8)]
        for rnd in range(1, 11):
            rc = [[sbox[8*(rnd-1) + c] if r == 0 else 0 for c in range(8)] for r in range(8)]
            K = round_fn(K, rc)
            st = round_fn(st, K)
        return [[H[r][c] ^ st[r][c] ^ blk[r*8 + c] for c in range(8)] for r in range(8)]
    def wp_hash(msg: bytes):
        bitlen = len(msg) * 8
        padded = msg + b"\x80"
        while len(padded) % 64 != 32:
            padded += b"\x00"
        padded += bitlen.to_bytes(32, "big")
        H = [[0]*8 for _ in range(8)]
        for off in range(0, len(padded), 64):
            H = compress(H, padded[off:off+64])
        return bytes(H[r][c] for r in range(8) for c in range(8)).hex()
    assert wp_hash(b"") == "19fa61d75522a4669b44e39c1d2e1726c530232130d407f89afee0964997f7a73e83be698b288febcf88e3e03c4f0757ea8964e59b63d93708b138cc42a66eb3"
    assert wp_hash(b"abc") == "4e2448a4c6f486bb16b6562c73b4020bf3043e3a731bce721ae1b303d97e6d4c7181eebdb6c57e277d0e34957114cbd6c797fc9d95d8b582d225292076d4eef5"

def kat_twofish(q0, q1):
    # Schneier et al. 1998, 128-bit ECB zero-key zero-plaintext KAT -> 9f589f5cf6122c32b6bfec2f2ae8c35a
    MDS = [[0x01,0xef,0x5b,0x5b],[0x5b,0xef,0xef,0x01],[0xef,0x5b,0x01,0xef],[0xef,0x01,0xef,0x5b]]
    RS  = [[0x01,0xa4,0x55,0x87,0x5a,0x58,0xdb,0x9e],
           [0xa4,0x56,0x82,0xf3,0x1e,0xc6,0x68,0xe5],
           [0x02,0xa1,0xfc,0xc1,0x47,0xae,0x3d,0x19],
           [0xa4,0x55,0x87,0x5a,0x58,0xdb,0x9e,0x03]]
    def mds_mul(a, b): return gf_mul(a, b, 0x169, 8)
    def rs_mul(a, b):  return gf_mul(a, b, 0x14d, 8)
    def rol32(v, s): return ((v << s) | (v >> (32 - s))) & 0xffffffff
    def ror32(v, s): return ((v >> s) | (v << (32 - s))) & 0xffffffff
    def h_fn(x, L):
        y = [(x >> (8*i)) & 0xff for i in range(4)]
        y = [q0[y[0]] ^ L[1][0], q1[y[1]] ^ L[1][1], q0[y[2]] ^ L[1][2], q1[y[3]] ^ L[1][3]]
        y = [q1[q0[y[0]] ^ L[0][0]], q0[q0[y[1]] ^ L[0][1]], q1[q1[y[2]] ^ L[0][2]], q0[q1[y[3]] ^ L[0][3]]]
        z = [0]*4
        for r in range(4):
            for c in range(4): z[r] ^= mds_mul(MDS[r][c], y[c])
        return z[0] | (z[1]<<8) | (z[2]<<16) | (z[3]<<24)
    key = bytes(16)
    Me = [list(key[0:4]), list(key[8:12])]
    Mo = [list(key[4:8]), list(key[12:16])]
    S = []
    for i in range(2):
        blk = key[8*i:8*i+8]
        s_vec = [0]*4
        for r in range(4):
            for c in range(8): s_vec[r] ^= rs_mul(RS[r][c], blk[c])
        S.append(s_vec)
    S_rev = [S[1], S[0]]
    K = []
    rho = 0x01010101
    for i in range(20):
        A = h_fn((2*i)*rho, Me)
        B = rol32(h_fn((2*i+1)*rho, Mo), 8)
        K.append((A + B) & 0xffffffff)
        K.append(rol32((A + 2*B) & 0xffffffff, 9))
    R = list(struct.unpack("<4I", bytes(16)))
    R = [R[i] ^ K[i] for i in range(4)]
    for rnd in range(16):
        T0 = h_fn(R[0], S_rev)
        T1 = h_fn(rol32(R[1], 8), S_rev)
        F0 = (T0 + T1 + K[2*rnd + 8]) & 0xffffffff
        F1 = (T0 + 2*T1 + K[2*rnd + 9]) & 0xffffffff
        R2 = ror32(R[2] ^ F0, 1)
        R3 = rol32(R[3], 1) ^ F1
        R = [R2, R3, R[0], R[1]]
    out = [R[2]^K[4], R[3]^K[5], R[0]^K[6], R[1]^K[7]]
    assert struct.pack("<4I", *out).hex() == "9f589f5cf6122c32b6bfec2f2ae8c35a"

def kat_seed(s1, s2):
    # RFC 4269 Appendix B.1: key=00..00, pt=000102..0f -> 5ebac6e0054e166819aff1cc6d346cdb
    KC = [0x9e3779b9,0x3c6ef373,0x78dde6e6,0xf1bbcdcc,0xe3779b99,0xc6ef3733,0x8dde6e67,0x1bbcdccf,
          0x3779b99e,0x6ef3733c,0xdde6e678,0xbbcdccf1,0x779b99e3,0xef3733c6,0xde6e678d,0xbcdccf1b]
    def G(x):
        x0, x1, x2, x3 = x & 0xff, (x>>8)&0xff, (x>>16)&0xff, (x>>24)&0xff
        y0, y1, y2, y3 = s1[x0], s2[x1], s1[x2], s2[x3]
        z0 = (y0 & 0xfc) ^ (y1 & 0xf3) ^ (y2 & 0xcf) ^ (y3 & 0x3f)
        z1 = (y0 & 0xf3) ^ (y1 & 0xcf) ^ (y2 & 0x3f) ^ (y3 & 0xfc)
        z2 = (y0 & 0xcf) ^ (y1 & 0x3f) ^ (y2 & 0xfc) ^ (y3 & 0xf3)
        z3 = (y0 & 0x3f) ^ (y1 & 0xfc) ^ (y2 & 0xf3) ^ (y3 & 0xcf)
        return z0 | (z1<<8) | (z2<<16) | (z3<<24)
    def F(ki0, ki1, r0, r1):
        c = r0 ^ ki0
        d = r1 ^ ki1
        d ^= c; d = G(d)
        c = (c + d) & 0xffffffff; c = G(c)
        d = (d + c) & 0xffffffff; d = G(d)
        c = (c + d) & 0xffffffff
        return c, d
    A = B = C = D = 0
    K = []
    for i in range(16):
        K.append((G((A + C - KC[i]) & 0xffffffff), G((B - D + KC[i]) & 0xffffffff)))
        if i % 2 == 0:
            t = A; A = ((A >> 8) | (B << 24)) & 0xffffffff; B = ((B >> 8) | (t << 24)) & 0xffffffff
        else:
            t = C; C = ((C << 8) | (D >> 24)) & 0xffffffff; D = ((D << 8) | (t >> 24)) & 0xffffffff
    L0, L1, R0, R1 = struct.unpack(">4I", bytes.fromhex("000102030405060708090a0b0c0d0e0f"))
    for i in range(16):
        f0, f1 = F(K[i][0], K[i][1], R0, R1)
        L0, L1, R0, R1 = R0, R1, L0 ^ f0, L1 ^ f1
    ct = struct.pack(">4I", R0, R1, L0, L1).hex()
    assert ct == "5ebac6e0054e166819aff1cc6d346cdb", ct

def main():
    t0 = time.perf_counter()
    idx = json.loads((ROOT / "circuits" / "index.json").read_text())
    circuits = idx["circuits"]
    eval_tables = {}

    for entry in circuits:
        p = ROOT / entry["file"]
        hdr, in_names, out_pairs, gates = parse_slp(p)
        tab, m = evaluate_slp_exhaustive(in_names, out_pairs, gates, mutate_last=False)
        for k in ("inputs", "outputs", "and", "xor", "xnor", "not", "total", "ad", "gd"):
            assert hdr.get(k) == m[k] == entry[k], f"Metric mismatch on {entry['id']} key {k}"
        expected_id = f"{entry['id'].split('_a')[0]}_a{m['and']}_ad{m['ad']}_g{m['total']}_gd{m['gd']}"
        assert entry["id"] == expected_id and p.stem == expected_id, f"Filename mismatch: {entry['id']} vs {expected_id}"

        key = (entry["family"], entry["primitive"])
        exp_tab = TABLES[key]
        assert tab == exp_tab, f"Truth-table mismatch on {entry['id']}!"
        eval_tables[key] = tab

        # Fail-closed last-gate mutation control
        mut_tab, _ = evaluate_slp_exhaustive(in_names, out_pairs, gates, mutate_last=True)
        diff = sum(1 for a, b in zip(mut_tab, exp_tab) if a != b)
        assert diff > 0, f"Mutation control failed to break {entry['id']}!"
        print(f"[PASS] {entry['id']:44s} | AND={m['and']:2d} XOR={m['xor']:3d} XNOR={m['xnor']:2d} TOT={m['total']:3d} AD={m['ad']} GD={m['gd']:2d} | EXHAUSTIVE {len(exp_tab):3d}/{len(exp_tab):3d} | mut={diff}/{len(exp_tab)}")

    # Run all 5 official full-cipher / hash KATs directly on .slp-evaluated S-box tables!
    kat_misty1(eval_tables[("MISTY1", "S7")], eval_tables[("MISTY1", "S9")])
    print("[PASS] Official KAT: MISTY1 (RFC 2994 Section 4 ECB, 2 blocks)")
    kat_kasumi(eval_tables[("KASUMI", "S7")], eval_tables[("KASUMI", "S9")])
    print("[PASS] Official KAT: KASUMI (3GPP TS 35.202 ECB, 2 vectors)")
    kat_whirlpool(eval_tables[("Whirlpool", "S")])
    print("[PASS] Official KAT: Whirlpool (ISO/IEC 10118-3 512-bit hash, '' and 'abc')")
    kat_twofish(eval_tables[("Twofish", "q0")], eval_tables[("Twofish", "q1")])
    print("[PASS] Official KAT: Twofish (Schneier et al. 1998 128-bit ECB)")
    kat_seed(eval_tables[("SEED", "S1")], eval_tables[("SEED", "S2")])
    print("[PASS] Official KAT: SEED (RFC 4269 Appendix B.1 128-bit ECB)")

    el = time.perf_counter() - t0
    print(f"\nALL {len(circuits)} CIRCUITS + 5 OFFICIAL CIPHER/HASH KATS PASSED (0 NOT, 0 OR, 0 dead gates) in {el:.2f}s.")

if __name__ == "__main__":
    main()
