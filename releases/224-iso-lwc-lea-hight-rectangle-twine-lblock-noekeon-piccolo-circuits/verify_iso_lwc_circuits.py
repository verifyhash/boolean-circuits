#!/usr/bin/env python3
"""Standalone zero-dependency verifier for the 50 zero-NOT {AND, XOR, XNOR} Boolean circuits
covering ISO/IEC 29192-2 (LEA-128, HIGHT), lightweight 4-bit S-box block ciphers
(RECTANGLE-80/128, TWINE-80/128, LBlock, NOEKEON direct/indirect, Piccolo-80/128),
standalone 4-bit S-boxes, and 8-bit/32-bit modular adders.
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
CIRC_DIR = ROOT / "circuits"


def rol(x, n, w):
    n %= w
    mask = (1 << w) - 1
    return ((x << n) | (x >> (w - n))) & mask


def ror(x, n, w):
    return rol(x, w - (n % w), w)


# ==============================================================================
# Official Reference Cipher & S-Box Specifications
# ==============================================================================
RECT_SBOX = [0x6, 0x5, 0xC, 0xA, 0x1, 0xE, 0x7, 0x9, 0xB, 0x0, 0x3, 0xD, 0x8, 0xF, 0x4, 0x2]
RECT_RC = [
    0x01, 0x02, 0x04, 0x09, 0x12, 0x05, 0x0B, 0x16, 0x0C, 0x19,
    0x13, 0x07, 0x0F, 0x1F, 0x1E, 0x1C, 0x18, 0x11, 0x03, 0x06,
    0x0D, 0x1B, 0x17, 0x0E, 0x1D,
]
TWINE_SBOX = [0xC, 0x0, 0xF, 0xA, 0x2, 0xB, 0x9, 0x5, 0x8, 0x3, 0xD, 0x7, 0x1, 0xE, 0x6, 0x4]
TWINE_PI = [5, 0, 1, 4, 7, 12, 3, 8, 13, 6, 9, 2, 15, 10, 11, 14]
TWINE_CON = [
    0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x03, 0x06, 0x0C, 0x18, 0x30, 0x23,
    0x05, 0x0A, 0x14, 0x28, 0x13, 0x26, 0x0F, 0x1E, 0x3C, 0x3B, 0x35, 0x29,
    0x11, 0x22, 0x07, 0x0E, 0x1C, 0x38, 0x33, 0x25, 0x09, 0x12, 0x24, 0x0B,
]
LBLOCK_SBOX = [
    [14, 9, 15, 0, 13, 4, 10, 11, 1, 2, 8, 3, 7, 6, 12, 5],
    [4, 11, 14, 9, 15, 13, 0, 10, 7, 12, 5, 6, 2, 8, 1, 3],
    [1, 14, 7, 12, 15, 13, 0, 6, 11, 5, 9, 3, 2, 4, 8, 10],
    [7, 6, 8, 11, 0, 15, 3, 14, 9, 10, 12, 13, 5, 2, 4, 1],
    [14, 5, 15, 0, 7, 2, 12, 13, 1, 8, 4, 9, 11, 10, 6, 3],
    [2, 13, 11, 12, 15, 14, 0, 9, 7, 10, 6, 3, 1, 8, 4, 5],
    [11, 9, 4, 14, 0, 15, 10, 13, 6, 12, 5, 7, 3, 8, 1, 2],
    [13, 10, 15, 0, 14, 4, 9, 11, 2, 1, 8, 3, 7, 5, 12, 6],
    [8, 7, 14, 5, 15, 13, 0, 6, 11, 12, 9, 10, 2, 4, 1, 3],
    [11, 5, 15, 0, 7, 2, 9, 13, 4, 8, 1, 12, 14, 10, 3, 6],
]
NOEKEON_SBOX = [14, 10, 2, 12, 4, 8, 15, 13, 5, 9, 1, 11, 3, 7, 0, 6]
NOEKEON_RC = [
    0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB, 0x4D, 0x9A,
    0x2F, 0x5E, 0xBC, 0x63, 0xC6, 0x97, 0x35, 0x6A, 0xD4,
]
PICCOLO_SBOX = [0xE, 0x4, 0xB, 0x2, 0x3, 0x8, 0x0, 0x9, 0x1, 0xA, 0x7, 0xF, 0x6, 0xC, 0x5, 0xD]
PICCOLO_M = [[2, 3, 1, 1], [1, 2, 3, 1], [1, 1, 2, 3], [3, 1, 1, 2]]
LEA_DELTA = [0xC3EFE9DB, 0x44626B02, 0x79E27C8A, 0x78DF30EC]
HIGHT_DELTA = [
    0x5A, 0x6D, 0x36, 0x1B, 0x0D, 0x06, 0x03, 0x41, 0x60, 0x30, 0x18, 0x4C, 0x66, 0x33, 0x59, 0x2C,
    0x56, 0x2B, 0x15, 0x4A, 0x65, 0x72, 0x39, 0x1C, 0x4E, 0x67, 0x73, 0x79, 0x3C, 0x5E, 0x6F, 0x37,
    0x5B, 0x2D, 0x16, 0x0B, 0x05, 0x42, 0x21, 0x50, 0x28, 0x54, 0x2A, 0x55, 0x6A, 0x75, 0x7A, 0x7D,
    0x3E, 0x5F, 0x2F, 0x17, 0x4B, 0x25, 0x52, 0x29, 0x14, 0x0A, 0x45, 0x62, 0x31, 0x58, 0x6C, 0x76,
    0x3B, 0x1D, 0x0E, 0x47, 0x63, 0x71, 0x78, 0x7C, 0x7E, 0x7F, 0x3F, 0x1F, 0x0F, 0x07, 0x43, 0x61,
    0x70, 0x38, 0x5C, 0x6E, 0x77, 0x7B, 0x3D, 0x1E, 0x4F, 0x27, 0x53, 0x69, 0x34, 0x1A, 0x4D, 0x26,
    0x13, 0x49, 0x24, 0x12, 0x09, 0x04, 0x02, 0x01, 0x40, 0x20, 0x10, 0x08, 0x44, 0x22, 0x11, 0x48,
    0x64, 0x32, 0x19, 0x0C, 0x46, 0x23, 0x51, 0x68, 0x74, 0x3A, 0x5D, 0x2E, 0x57, 0x6B, 0x35, 0x5A,
]


def rect_sub(rows, ncols):
    out = list(rows)
    for c in range(ncols):
        v = ((rows[0] >> c) & 1) | (((rows[1] >> c) & 1) << 1) | (((rows[2] >> c) & 1) << 2) | (((rows[3] >> c) & 1) << 3)
        sv = RECT_SBOX[v]
        for r in range(4):
            if (sv >> r) & 1:
                out[r] |= (1 << c)
            else:
                out[r] &= ~(1 << c)
    return out


def rectangle_encrypt(pt64, key_int, key_bits):
    a = [(pt64 >> (16 * i)) & 0xFFFF for i in range(4)]
    if key_bits == 80:
        k = [(key_int >> (16 * i)) & 0xFFFF for i in range(5)]
        for r in range(25):
            for i in range(4): a[i] ^= k[i]
            a = rect_sub(a, 16)
            a[1] = rol(a[1], 1, 16); a[2] = rol(a[2], 12, 16); a[3] = rol(a[3], 13, 16)
            k[:4] = rect_sub(k[:4], 4)
            r0 = k[0]
            k[0] = (rol(k[0], 8, 16) ^ k[1]) & 0xFFFF
            k[1] = k[2]; k[2] = k[3]
            k[3] = (rol(k[3], 12, 16) ^ k[4]) & 0xFFFF
            k[4] = r0
            k[0] ^= RECT_RC[r]
        for i in range(4): a[i] ^= k[i]
    else:
        k = [(key_int >> (32 * i)) & 0xFFFFFFFF for i in range(4)]
        for r in range(25):
            for i in range(4): a[i] ^= (k[i] & 0xFFFF)
            a = rect_sub(a, 16)
            a[1] = rol(a[1], 1, 16); a[2] = rol(a[2], 12, 16); a[3] = rol(a[3], 13, 16)
            k = rect_sub(k, 8)
            r0 = k[0]
            k[0] = (rol(k[0], 8, 32) ^ k[1]) & 0xFFFFFFFF
            k[1] = k[2]
            k[2] = (rol(k[2], 16, 32) ^ k[3]) & 0xFFFFFFFF
            k[3] = r0
            k[0] ^= RECT_RC[r]
        for i in range(4): a[i] ^= (k[i] & 0xFFFF)
    return a[0] | (a[1] << 16) | (a[2] << 32) | (a[3] << 48)


def twine_encrypt(pt64, key_int, key_bits):
    x = [(pt64 >> (60 - 4 * i)) & 0xF for i in range(16)]
    n_knib = key_bits // 4
    wk = [(key_int >> (key_bits - 4 - 4 * i)) & 0xF for i in range(n_knib)]
    rk_idx = [1, 3, 4, 6, 13, 14, 15, 16] if key_bits == 80 else [2, 3, 12, 15, 17, 18, 28, 31]
    for r in range(36):
        rk = [wk[idx] for idx in rk_idx]
        for j in range(8):
            x[2 * j + 1] ^= TWINE_SBOX[x[2 * j] ^ rk[j]]
        if r < 35:
            nx = [0] * 16
            for h in range(16): nx[TWINE_PI[h]] = x[h]
            x = nx
            wk[1] ^= TWINE_SBOX[wk[0]]
            wk[4] ^= TWINE_SBOX[wk[16]]
            if key_bits == 128: wk[23] ^= TWINE_SBOX[wk[30]]
            con = TWINE_CON[r]
            wk[7] ^= (con >> 3) & 0x7
            wk[19] ^= con & 0x7
            wk[0], wk[1], wk[2], wk[3] = wk[1], wk[2], wk[3], wk[0]
            wk = wk[4:] + wk[:4]
    out = 0
    for i in range(16): out = (out << 4) | x[i]
    return out


def lblock_encrypt(pt64, key80):
    L = (pt64 >> 32) & 0xFFFFFFFF
    R = pt64 & 0xFFFFFFFF
    K = key80 & ((1 << 80) - 1)
    wp = [1, 3, 0, 2, 5, 7, 4, 6]
    sb = [6, 4, 7, 5, 2, 0, 3, 1]
    for r in range(1, 33):
        t = L ^ ((K >> 48) & 0xFFFFFFFF)
        nibs = [(t >> (28 - 4 * i)) & 0xF for i in range(8)]
        fo = 0
        for i in range(8): fo = (fo << 4) | LBLOCK_SBOX[sb[i]][nibs[wp[i]]]
        L, R = fo ^ rol(R, 8, 32), L
        if r < 32:
            K = rol(K, 29, 80)
            hi9 = LBLOCK_SBOX[9][(K >> 76) & 0xF]
            hi8 = LBLOCK_SBOX[8][(K >> 72) & 0xF]
            K = (hi9 << 76) | (hi8 << 72) | (K & ((1 << 72) - 1))
            K ^= (r << 46)
    return (R << 32) | L


def noekeon_direct(pt128, key128):
    a = [(pt128 >> (96 - 32 * i)) & 0xFFFFFFFF for i in range(4)]
    k = [(key128 >> (96 - 32 * i)) & 0xFFFFFFFF for i in range(4)]
    def theta(s, kw):
        t = s[0] ^ s[2]; t ^= rol(t, 8, 32) ^ ror(t, 8, 32)
        s[1] ^= t ^ kw[1]; s[3] ^= t ^ kw[3]
        t = s[1] ^ s[3]; t ^= rol(t, 8, 32) ^ ror(t, 8, 32)
        s[0] ^= t ^ kw[0]; s[2] ^= t ^ kw[2]
    def gamma(s):
        M = 0xFFFFFFFF
        s[1] ^= (~(s[3] | s[2])) & M
        s[0] ^= s[2] & s[1]
        s[0], s[3] = s[3], s[0]
        s[2] ^= s[0] ^ s[1] ^ s[3]
        s[1] ^= (~(s[3] | s[2])) & M
        s[0] ^= s[2] & s[1]
    for r in range(16):
        a[0] ^= NOEKEON_RC[r]
        theta(a, k)
        a[1] = rol(a[1], 1, 32); a[2] = rol(a[2], 5, 32); a[3] = rol(a[3], 2, 32)
        gamma(a)
        a[1] = ror(a[1], 1, 32); a[2] = ror(a[2], 5, 32); a[3] = ror(a[3], 2, 32)
    a[0] ^= NOEKEON_RC[16]
    theta(a, k)
    return (a[0] << 96) | (a[1] << 64) | (a[2] << 32) | a[3]


def noekeon_indirect(pt128, key128):
    return noekeon_direct(pt128, noekeon_direct(key128, 0))


def gf16_mul(a, b):
    g = 0
    for _ in range(4):
        if b & 1: g ^= a
        hi = a & 8
        a = (a << 1) & 0xF
        if hi: a ^= 0x3
        b >>= 1
    return g


def piccolo_f(x16):
    n = [PICCOLO_SBOX[(x16 >> (12 - 4 * i)) & 0xF] for i in range(4)]
    y = [0] * 4
    for r in range(4):
        v = 0
        for c in range(4): v ^= gf16_mul(PICCOLO_M[r][c], n[c])
        y[r] = PICCOLO_SBOX[v]
    return (y[0] << 12) | (y[1] << 8) | (y[2] << 4) | y[3]


def piccolo_encrypt(pt64, key_int, key_bits):
    N = key_bits // 8
    kb = [(key_int >> (8 * (N - 1 - i))) & 0xFF for i in range(N)]
    if key_bits == 80:
        rn = 25
        wk0, wk1 = (kb[0] << 8) | kb[3], (kb[2] << 8) | kb[1]
        wk2, wk3 = (kb[8] << 8) | kb[7], (kb[6] << 8) | kb[9]
        rks = []
        for r in range(rn):
            c = (((r + 1) << 27) ^ ((r + 1) << 17) ^ ((r + 1) << 10) ^ (r + 1) ^ 0x0F1E2D3C) & 0xFFFFFFFF
            if r % 5 in (0, 2): kv = (kb[4] << 24) | (kb[5] << 16) | (kb[6] << 8) | kb[7]
            elif r % 5 in (1, 4): kv = (kb[0] << 24) | (kb[1] << 16) | (kb[2] << 8) | kb[3]
            else: kv = (kb[8] << 24) | (kb[9] << 16) | (kb[8] << 8) | kb[9]
            rk32 = c ^ kv
            rks.append(((rk32 >> 16) & 0xFFFF, rk32 & 0xFFFF))
    else:
        rn = 31
        wk0, wk1 = (kb[0] << 8) | kb[3], (kb[2] << 8) | kb[1]
        wk2, wk3 = (kb[8] << 8) | kb[15], (kb[14] << 8) | kb[9]
        cur = [(kb[2 * i] << 8) | kb[2 * i + 1] for i in range(8)]
        rks = []
        for r in range(rn):
            c = (((r + 1) << 27) ^ ((r + 1) << 17) ^ ((r + 1) << 10) ^ (r + 1) ^ 0x6547A98B) & 0xFFFFFFFF
            pair = []
            for j in range(2):
                idx = (2 * r + j + 2) % 8
                if idx == 0: cur = [cur[2], cur[1], cur[6], cur[7], cur[0], cur[3], cur[4], cur[5]]
                pair.append(cur[idx])
            rks.append((((c >> 16) & 0xFFFF) ^ pair[0], (c & 0xFFFF) ^ pair[1]))
    x = [(pt64 >> (48 - 16 * i)) & 0xFFFF for i in range(4)]
    x[0] ^= wk0; x[2] ^= wk1
    for r in range(rn):
        x[1] ^= piccolo_f(x[0]) ^ rks[r][0]
        x[3] ^= piccolo_f(x[2]) ^ rks[r][1]
        if r < rn - 1:
            b = [(x[i // 2] >> (8 * (1 - (i % 2)))) & 0xFF for i in range(8)]
            nb = [b[2], b[7], b[4], b[1], b[6], b[3], b[0], b[5]]
            x = [(nb[2 * i] << 8) | nb[2 * i + 1] for i in range(4)]
    x[0] ^= wk2; x[2] ^= wk3
    return (x[0] << 48) | (x[1] << 32) | (x[2] << 16) | x[3]


def lea128_key_schedule(key128):
    kb = key128.to_bytes(16, "big")
    T = [int.from_bytes(kb[4 * i : 4 * i + 4], "little") for i in range(4)]
    M = 0xFFFFFFFF
    rks = []
    for r in range(24):
        d = LEA_DELTA[r % 4]
        T[0] = rol((T[0] + rol(d, r, 32)) & M, 1, 32)
        T[1] = rol((T[1] + rol(d, r + 1, 32)) & M, 3, 32)
        T[2] = rol((T[2] + rol(d, r + 2, 32)) & M, 6, 32)
        T[3] = rol((T[3] + rol(d, r + 3, 32)) & M, 11, 32)
        rks.append(tuple(T))
    return rks


def lea128_encrypt_with_rks(pt128, rks):
    pb = pt128.to_bytes(16, "big")
    x = [int.from_bytes(pb[4 * i : 4 * i + 4], "little") for i in range(4)]
    M = 0xFFFFFFFF
    for t0, t1, t2, t3 in rks:
        nx0 = rol(((x[0] ^ t0) + (x[1] ^ t1)) & M, 9, 32)
        nx1 = ror(((x[1] ^ t2) + (x[2] ^ t1)) & M, 5, 32)
        nx2 = ror(((x[2] ^ t3) + (x[3] ^ t1)) & M, 3, 32)
        x = [nx0, nx1, nx2, x[0]]
    return int.from_bytes(b"".join(w.to_bytes(4, "little") for w in x), "big")


def lea128_encrypt(pt128, key128):
    return lea128_encrypt_with_rks(pt128, lea128_key_schedule(key128))


def hight_key_schedule(key128):
    mk = [(key128 >> (8 * i)) & 0xFF for i in range(16)]
    wk = [mk[i + 12] if i < 4 else mk[i - 4] for i in range(8)]
    sk = [0] * 128
    for i in range(8):
        for j in range(8):
            sk[16 * i + j] = (mk[(j - i) % 8] + HIGHT_DELTA[16 * i + j]) & 0xFF
            sk[16 * i + j + 8] = (mk[((j - i) % 8) + 8] + HIGHT_DELTA[16 * i + j + 8]) & 0xFF
    return wk, sk


def hight_encrypt_with_ks(pt64, wk, sk):
    p = [(pt64 >> (8 * i)) & 0xFF for i in range(8)]
    f0 = lambda v: rol(v, 1, 8) ^ rol(v, 2, 8) ^ rol(v, 7, 8)
    f1 = lambda v: rol(v, 3, 8) ^ rol(v, 4, 8) ^ rol(v, 6, 8)
    x = [(p[0] + wk[0]) & 0xFF, p[1], p[2] ^ wk[1], p[3], (p[4] + wk[2]) & 0xFF, p[5], p[6] ^ wk[3], p[7]]
    for r in range(32):
        x = [
            x[7] ^ ((f0(x[6]) + sk[4 * r + 3]) & 0xFF),
            x[0],
            (x[1] + (f1(x[0]) ^ sk[4 * r + 0])) & 0xFF,
            x[2],
            x[3] ^ ((f0(x[2]) + sk[4 * r + 1]) & 0xFF),
            x[4],
            (x[5] + (f1(x[4]) ^ sk[4 * r + 2])) & 0xFF,
            x[6],
        ]
    c = [(x[1] + wk[4]) & 0xFF, x[2], x[3] ^ wk[5], x[4], (x[5] + wk[6]) & 0xFF, x[6], x[7] ^ wk[7], x[0]]
    out = 0
    for i in range(7, -1, -1): out = (out << 8) | c[i]
    return out


def hight_encrypt(pt64, key128):
    wk, sk = hight_key_schedule(key128)
    return hight_encrypt_with_ks(pt64, wk, sk)


# ==============================================================================
# SLP Parser, Metric Auditor, and Bit-Sliced Evaluator
# ==============================================================================
def parse_and_audit_slp(path):
    inputs = []
    outputs = []
    gates = []  # (op, a_idx, b_idx)
    name_to_idx = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("INPUTS "):
            inputs = line.split()[1:]
            for idx, nm in enumerate(inputs):
                name_to_idx[nm] = idx
        elif line.startswith("OUTPUTS "):
            outputs = [name_to_idx[nm] for nm in line.split()[1:]]
        else:
            lhs, rhs = line.split("=", 1)
            lhs = lhs.strip()
            parts = rhs.strip().split()
            assert len(parts) == 3, f"{path.name}: expected 2-input gate, got {line}"
            op, sa, sb = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path.name}: forbidden op {op}"
            a = name_to_idx[sa]
            b = name_to_idx[sb]
            wid = len(inputs) + len(gates)
            assert a < wid and b < wid, f"{path.name}: non-topological gate {line}"
            assert a != b, f"{path.name}: self-input gate {line}"
            assert lhs not in name_to_idx, f"{path.name}: duplicate wire {lhs}"
            name_to_idx[lhs] = wid
            gates.append((op, a, b))

    n_in = len(inputs)
    N = n_in + len(gates)
    # Dead gate check
    live = [False] * N
    for o in outputs:
        live[o] = True
    for w in range(N - 1, n_in - 1, -1):
        if live[w]:
            _, a, b = gates[w - n_in]
            live[a] = live[b] = True
    dead = sum(1 for w in range(n_in, N) if not live[w])
    assert dead == 0, f"{path.name}: found {dead} dead gates"

    # Compute exact metrics
    gd = [0] * N
    ad = [0] * N
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for idx, (op, a, b) in enumerate(gates):
        counts[op] += 1
        gd[n_in + idx] = 1 + max(gd[a], gd[b])
        ad[n_in + idx] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
    metrics = {
        "inputs": n_in,
        "outputs": len(outputs),
        "total": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gd": max(gd[o] for o in outputs),
        "ad": max(ad[o] for o in outputs),
    }
    return n_in, gates, outputs, metrics


def eval_batch(n_in, gates, outputs, in_bits_list, mutate_last=False):
    """Evaluate a list of input bit-vectors (each length n_in) in one bit-sliced pass."""
    k = len(in_bits_list)
    mask = (1 << k) - 1
    vals = [0] * (n_in + len(gates))
    for i in range(n_in):
        acc = 0
        for lane in range(k):
            if in_bits_list[lane][i]:
                acc |= (1 << lane)
        vals[i] = acc
    last_idx = len(gates) - 1
    for idx, (op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        if op == "AND":
            vals[n_in + idx] = vals[a] & vals[b]
        elif op == "XOR":
            vals[n_in + idx] = vals[a] ^ vals[b]
        else:
            vals[n_in + idx] = (~(vals[a] ^ vals[b])) & mask
    out_list = []
    for lane in range(k):
        out_list.append([(vals[o] >> lane) & 1 for o in outputs])
    return out_list


def int_to_msb(val, nbits):
    return [(val >> (nbits - 1 - i)) & 1 for i in range(nbits)]


def int_to_lsb(val, nbits):
    return [(val >> i) & 1 for i in range(nbits)]


def main():
    idx_data = json.loads((CIRC_DIR / "index.json").read_text())
    entries = idx_data["circuits"]
    slp_files = sorted(p.name for p in CIRC_DIR.glob("*.slp"))
    idx_files = sorted(e["file"] for e in entries)
    assert slp_files == idx_files, f"Mismatch between directory .slp files and circuits/index.json"

    rng = random.Random(20261214)

    # Pre-verify official reference KATs
    assert rectangle_encrypt(0, 0, 80) == 0x0874E8B1E3542D96
    assert rectangle_encrypt((1 << 64) - 1, (1 << 80) - 1, 80) == 0x0112AE3DAA349945
    assert rectangle_encrypt(0, 0, 128) == 0x99EE44A43613AEE6
    assert rectangle_encrypt((1 << 64) - 1, (1 << 128) - 1, 128) == 0x7A464A15EFEEE83E
    assert twine_encrypt(0x0123456789ABCDEF, 0x00112233445566778899, 80) == 0x7C1F0F80B1DF9C28
    assert twine_encrypt(0x0123456789ABCDEF, 0x00112233445566778899AABBCCDDEEFF, 128) == 0x979FF9B379B5A9B8
    assert lblock_encrypt(0, 0) == 0xC218185308E75BCD
    assert lblock_encrypt(0x0123456789ABCDEF, 0x0123456789ABCDEFFEDC) == 0x4B7179D8EBEE0C26
    assert noekeon_direct(0, 0) == 0xB1656851699E29FA24B70148503D2DFC
    assert noekeon_direct(0xE4966CD313A06CAFD023C9FD45322316, 0xAA3C8C86D98BF8BE21E0360978FBE490) == 0xA6ECB8A861FD62D91302FE9E47013FC3
    assert noekeon_direct(0xE33832CCF22F2F0A4A8B8F18122017D3, 0xED43D187217EE0973D76C3372E7DAED3) == 0x94A5DFF5AE1CBB22ADEBA70DB78290A0
    assert piccolo_encrypt(0x0123456789ABCDEF, 0x00112233445566778899, 80) == 0x8D2BFF9935F84056
    assert piccolo_encrypt(0x0123456789ABCDEF, 0x00112233445566778899AABBCCDDEEFF, 128) == 0x5EC42CEA657B89FF
    assert lea128_encrypt(0x101112131415161718191A1B1C1D1E1F, 0x0F1E2D3C4B5A69788796A5B4C3D2E1F0) == 0x9FC84E3528C6C6185532C7A704648BFD
    assert hight_encrypt(0x0011223344556677, 0xFFEEDDCCBBAA99887766554433221100) == 0x23CE9F72E543E6D8
    assert hight_encrypt(0x0000000000000000, 0x00112233445566778899AABBCCDDEEFF) == 0x00F418AED94F03F2

    sbox_tables = {
        "sbox_rectangle": RECT_SBOX,
        "sbox_noekeon": NOEKEON_SBOX,
        "sbox_piccolo": PICCOLO_SBOX,
        "sbox_twine": TWINE_SBOX,
        **{f"sbox_lblock_s{i}": LBLOCK_SBOX[i] for i in range(10)},
    }

    verified = 0
    for entry in entries:
        fname = entry["file"]
        n_in, gates, outputs, m = parse_and_audit_slp(CIRC_DIR / fname)
        for k, v in m.items():
            assert entry[k] == v, f"{fname}: metric {k} mismatch: index={entry[k]} vs actual={v}"

        in_vecs = []
        exp_vecs = []

        if fname.startswith("sbox_"):
            matched_tb = None
            for prefix, tb in sorted(sbox_tables.items(), key=lambda kv: -len(kv[0])):
                if fname.startswith(prefix + "_"):
                    matched_tb = tb
                    break
            assert matched_tb is not None, f"Unknown S-box {fname}"
            for x in range(16):
                in_vecs.append(int_to_msb(x, 4))
                exp_vecs.append(int_to_msb(matched_tb[x], 4))

        elif fname.startswith("add8_"):
            # Exhaustive 256 x 256 = 65,536 verification in 1,024-vector chunks? Wait: single 65536-bit Python int pass!
            # Even faster: check 256 chunks of 256 lanes!
            for a in range(256):
                chunk_in = [int_to_lsb(a, 8) + int_to_lsb(b, 8) for b in range(256)]
                chunk_exp = [int_to_lsb((a + b) & 0xFF, 8) for b in range(256)]
                got = eval_batch(n_in, gates, outputs, chunk_in)
                assert got == chunk_exp, f"{fname}: exhaustive mismatch at a={a}"
            # Also keep 16 vectors for mutation test
            for a, b in [(0, 0), (255, 1), (170, 85), (127, 129)]:
                in_vecs.append(int_to_lsb(a, 8) + int_to_lsb(b, 8))
                exp_vecs.append(int_to_lsb((a + b) & 0xFF, 8))

        elif fname.startswith("add32_"):
            pairs = [(0, 0), (0xFFFFFFFF, 1), (0xFFFFFFFF, 0xFFFFFFFF), (0x55555555, 0xAAAAAAAA)]
            pairs += [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(128)]
            for a, b in pairs:
                in_vecs.append(int_to_lsb(a, 32) + int_to_lsb(b, 32))
                exp_vecs.append(int_to_lsb((a + b) & 0xFFFFFFFF, 32))

        elif fname.startswith("rectangle80_"):
            kats = [(0, 0, 0x0874E8B1E3542D96), ((1 << 64) - 1, (1 << 80) - 1, 0x0112AE3DAA349945)]
            for pt, k, ct in kats:
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(ct, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(80)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(rectangle_encrypt(pt, k, 80), 64))

        elif fname.startswith("rectangle128_"):
            kats = [(0, 0, 0x99EE44A43613AEE6), ((1 << 64) - 1, (1 << 128) - 1, 0x7A464A15EFEEE83E)]
            for pt, k, ct in kats:
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(ct, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(rectangle_encrypt(pt, k, 128), 64))

        elif fname.startswith("twine80_"):
            in_vecs.append(int_to_msb(0x0123456789ABCDEF, 64) + int_to_msb(0x00112233445566778899, 80))
            exp_vecs.append(int_to_msb(0x7C1F0F80B1DF9C28, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(80)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(twine_encrypt(pt, k, 80), 64))

        elif fname.startswith("twine128_"):
            in_vecs.append(int_to_msb(0x0123456789ABCDEF, 64) + int_to_msb(0x00112233445566778899AABBCCDDEEFF, 128))
            exp_vecs.append(int_to_msb(0x979FF9B379B5A9B8, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(twine_encrypt(pt, k, 128), 64))

        elif fname.startswith("lblock_"):
            for pt, k, ct in [
                (0, 0, 0xC218185308E75BCD),
                (0x0123456789ABCDEF, 0x0123456789ABCDEFFEDC, 0x4B7179D8EBEE0C26),
            ]:
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(ct, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(80)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(lblock_encrypt(pt, k), 64))

        elif fname.startswith("noekeon_direct_"):
            kats = [
                (0, 0, 0xB1656851699E29FA24B70148503D2DFC),
                (0xE4966CD313A06CAFD023C9FD45322316, 0xAA3C8C86D98BF8BE21E0360978FBE490, 0xA6ECB8A861FD62D91302FE9E47013FC3),
                (0xE33832CCF22F2F0A4A8B8F18122017D3, 0xED43D187217EE0973D76C3372E7DAED3, 0x94A5DFF5AE1CBB22ADEBA70DB78290A0),
                (0xDB29EDB55FB3603A92A8EB9C6D9D3E8F, 0x6FDC2338F210FBD3C18C02F6B46AD5A8, 0x78F36FF89EBB8C6AE810F7002215303D),
            ]
            for pt, k, ct in kats:
                in_vecs.append(int_to_msb(pt, 128) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(ct, 128))
            for _ in range(128):
                pt, k = rng.getrandbits(128), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 128) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(noekeon_direct(pt, k), 128))

        elif fname.startswith("noekeon_indirect_"):
            in_vecs.append(int_to_msb(0, 128) + int_to_msb(0, 128))
            exp_vecs.append(int_to_msb(noekeon_indirect(0, 0), 128))
            for _ in range(128):
                pt, k = rng.getrandbits(128), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 128) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(noekeon_indirect(pt, k), 128))

        elif fname.startswith("piccolo80_"):
            in_vecs.append(int_to_msb(0x0123456789ABCDEF, 64) + int_to_msb(0x00112233445566778899, 80))
            exp_vecs.append(int_to_msb(0x8D2BFF9935F84056, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(80)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 80))
                exp_vecs.append(int_to_msb(piccolo_encrypt(pt, k, 80), 64))

        elif fname.startswith("piccolo128_"):
            in_vecs.append(int_to_msb(0x0123456789ABCDEF, 64) + int_to_msb(0x00112233445566778899AABBCCDDEEFF, 128))
            exp_vecs.append(int_to_msb(0x5EC42CEA657B89FF, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(piccolo_encrypt(pt, k, 128), 64))

        elif fname.startswith("lea128_full_"):
            in_vecs.append(int_to_msb(0x101112131415161718191A1B1C1D1E1F, 128) + int_to_msb(0x0F1E2D3C4B5A69788796A5B4C3D2E1F0, 128))
            exp_vecs.append(int_to_msb(0x9FC84E3528C6C6185532C7A704648BFD, 128))
            for _ in range(128):
                pt, k = rng.getrandbits(128), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 128) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(lea128_encrypt(pt, k), 128))

        elif fname.startswith("lea128_rk_"):
            kat_pt, kat_k = 0x101112131415161718191A1B1C1D1E1F, 0x0F1E2D3C4B5A69788796A5B4C3D2E1F0
            kat_rks = lea128_key_schedule(kat_k)
            rk_bits = [b for r_t in kat_rks for w in r_t for b in int_to_msb(w, 32)]
            in_vecs.append(int_to_msb(kat_pt, 128) + rk_bits)
            exp_vecs.append(int_to_msb(0x9FC84E3528C6C6185532C7A704648BFD, 128))
            for _ in range(128):
                pt = rng.getrandbits(128)
                rks = [tuple(rng.getrandbits(32) for _ in range(4)) for _ in range(24)]
                rk_bits = [b for r_t in rks for w in r_t for b in int_to_msb(w, 32)]
                in_vecs.append(int_to_msb(pt, 128) + rk_bits)
                exp_vecs.append(int_to_msb(lea128_encrypt_with_rks(pt, rks), 128))

        elif fname.startswith("hight_full_"):
            for pt, k, ct in [
                (0x0011223344556677, 0xFFEEDDCCBBAA99887766554433221100, 0x23CE9F72E543E6D8),
                (0x0000000000000000, 0x00112233445566778899AABBCCDDEEFF, 0x00F418AED94F03F2),
            ]:
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(ct, 64))
            for _ in range(128):
                pt, k = rng.getrandbits(64), rng.getrandbits(128)
                in_vecs.append(int_to_msb(pt, 64) + int_to_msb(k, 128))
                exp_vecs.append(int_to_msb(hight_encrypt(pt, k), 64))

        elif fname.startswith("hight_rk_"):
            for pt, k, ct in [
                (0x0011223344556677, 0xFFEEDDCCBBAA99887766554433221100, 0x23CE9F72E543E6D8),
                (0x0000000000000000, 0x00112233445566778899AABBCCDDEEFF, 0x00F418AED94F03F2),
            ]:
                wk, sk = hight_key_schedule(k)
                ks_bits = [b for v in wk for b in int_to_msb(v, 8)] + [b for v in sk for b in int_to_msb(v, 8)]
                in_vecs.append(int_to_msb(pt, 64) + ks_bits)
                exp_vecs.append(int_to_msb(ct, 64))
            for _ in range(128):
                pt = rng.getrandbits(64)
                wk = [rng.getrandbits(8) for _ in range(8)]
                sk = [rng.getrandbits(8) for _ in range(128)]
                ks_bits = [b for v in wk for b in int_to_msb(v, 8)] + [b for v in sk for b in int_to_msb(v, 8)]
                in_vecs.append(int_to_msb(pt, 64) + ks_bits)
                exp_vecs.append(int_to_msb(hight_encrypt_with_ks(pt, wk, sk), 64))
        else:
            raise ValueError(f"Unhandled circuit file: {fname}")

        got = eval_batch(n_in, gates, outputs, in_vecs, mutate_last=False)
        assert got == exp_vecs, f"{fname}: functional verification FAILED!"

        # Fail-closed last-gate mutation control
        got_mut = eval_batch(n_in, gates, outputs, in_vecs, mutate_last=True)
        assert got_mut != exp_vecs, f"{fname}: fail-closed mutation control FAILED (mutated last gate still matched!)"
        verified += 1

    print(
        f"ALL {verified}/{len(entries)} CIRCUITS VERIFIED "
        "(100% official KATs + >=128 random vectors + exhaustive 4-bit S-boxes & 8-bit adders "
        "+ 0 NOT + 0 dead gates + fail-closed last-gate mutation controls)."
    )


if __name__ == "__main__":
    main()
