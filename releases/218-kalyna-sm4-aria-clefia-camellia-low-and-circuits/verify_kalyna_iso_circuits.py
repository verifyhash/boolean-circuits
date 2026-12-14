#!/usr/bin/env python3
"""Standalone zero-dependency verifier for VerifyHash Release 218:
Kalyna (DSTU 7624:2014) & Full-Round ISO Block Ciphers (SM4-128, ARIA-128, CLEFIA-128, Camellia-128).

Independently verifies:
  1. All 38 circuits in circuits/index.json strictly over {AND, XOR, XNOR}
     (0 NOT gates, 0 dead gates, exact gate/AND/XOR/XNOR/GD/AD metric parity).
  2. Exhaustive 256/256 evaluation of all 16 Kalyna S-box circuits (pi0..pi3 and
     pi0_inv..pi3_inv at AD=4 and AD=3), plus bijection/inverse identities.
  3. Exact 64x64 linear verification of kalyna_mds64_xor471_gd6 over GF(2^8)/(x^8+x^4+x^3+x^2+1)
     on all 64 unit basis vectors and 128 random 64-bit vectors.
  4. Official DSTU/RFC/ISO Known-Answer Tests (KATs) + 128 random vectors (including both
     encryption and decryption checks) for all 21 full-round cipher circuits:
     Kalyna-128/128, SM4-128, ARIA-128, CLEFIA-128, and Camellia-128.
  5. Fail-closed last-gate mutation control on every single circuit (flipping the last
     gate type MUST cause verification to fail).
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Pure-Python Independent Reference Specifications
# ---------------------------------------------------------------------------
def gf_mul(a: int, b: int, poly: int) -> int:
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= poly & 0xFF
        b >>= 1
    return r

def gf_pow(a: int, e: int, poly: int) -> int:
    r, base = 1, a
    while e > 0:
        if e & 1:
            r = gf_mul(r, base, poly)
        base = gf_mul(base, base, poly)
        e >>= 1
    return r

def gf_inv(a: int, poly: int) -> int:
    return 0 if a == 0 else gf_pow(a, 254, poly)

def rotl8(x: int, n: int) -> int:
    return ((x << n) | (x >> (8 - n))) & 0xFF

def rotl32(x: int, n: int) -> int:
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

def rotl128(x: int, n: int) -> int:
    n &= 127
    return ((x << n) | (x >> (128 - n))) & ((1 << 128) - 1)

def rotr128(x: int, n: int) -> int:
    return rotl128(x, 128 - (n & 127))

def _parity(x: int) -> int:
    return x.bit_count() & 1

def _apply_cols(cols, x: int) -> int:
    y = 0
    for j in range(8):
        if (x >> j) & 1:
            y ^= cols[j]
    return y

def _bxor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))

# --- 1. Kalyna (DSTU 7624:2014) ---
KALYNA_PI0 = [
    0xa8, 0x43, 0x5f, 0x06, 0x6b, 0x75, 0x6c, 0x59, 0x71, 0xdf, 0x87, 0x95, 0x17, 0xf0, 0xd8, 0x09,
    0x6d, 0xf3, 0x1d, 0xcb, 0xc9, 0x4d, 0x2c, 0xaf, 0x79, 0xe0, 0x97, 0xfd, 0x6f, 0x4b, 0x45, 0x39,
    0x3e, 0xdd, 0xa3, 0x4f, 0xb4, 0xb6, 0x9a, 0x0e, 0x1f, 0xbf, 0x15, 0xe1, 0x49, 0xd2, 0x93, 0xc6,
    0x92, 0x72, 0x9e, 0x61, 0xd1, 0x63, 0xfa, 0xee, 0xf4, 0x19, 0xd5, 0xad, 0x58, 0xa4, 0xbb, 0xa1,
    0xdc, 0xf2, 0x83, 0x37, 0x42, 0xe4, 0x7a, 0x32, 0x9c, 0xcc, 0xab, 0x4a, 0x8f, 0x6e, 0x04, 0x27,
    0x2e, 0xe7, 0xe2, 0x5a, 0x96, 0x16, 0x23, 0x2b, 0xc2, 0x65, 0x66, 0x0f, 0xbc, 0xa9, 0x47, 0x41,
    0x34, 0x48, 0xfc, 0xb7, 0x6a, 0x88, 0xa5, 0x53, 0x86, 0xf9, 0x5b, 0xdb, 0x38, 0x7b, 0xc3, 0x1e,
    0x22, 0x33, 0x24, 0x28, 0x36, 0xc7, 0xb2, 0x3b, 0x8e, 0x77, 0xba, 0xf5, 0x14, 0x9f, 0x08, 0x55,
    0x9b, 0x4c, 0xfe, 0x60, 0x5c, 0xda, 0x18, 0x46, 0xcd, 0x7d, 0x21, 0xb0, 0x3f, 0x1b, 0x89, 0xff,
    0xeb, 0x84, 0x69, 0x3a, 0x9d, 0xd7, 0xd3, 0x70, 0x67, 0x40, 0xb5, 0xde, 0x5d, 0x30, 0x91, 0xb1,
    0x78, 0x11, 0x01, 0xe5, 0x00, 0x68, 0x98, 0xa0, 0xc5, 0x02, 0xa6, 0x74, 0x2d, 0x0b, 0xa2, 0x76,
    0xb3, 0xbe, 0xce, 0xbd, 0xae, 0xe9, 0x8a, 0x31, 0x1c, 0xec, 0xf1, 0x99, 0x94, 0xaa, 0xf6, 0x26,
    0x2f, 0xef, 0xe8, 0x8c, 0x35, 0x03, 0xd4, 0x7f, 0xfb, 0x05, 0xc1, 0x5e, 0x90, 0x20, 0x3d, 0x82,
    0xf7, 0xea, 0x0a, 0x0d, 0x7e, 0xf8, 0x50, 0x1a, 0xc4, 0x07, 0x57, 0xb8, 0x3c, 0x62, 0xe3, 0xc8,
    0xac, 0x52, 0x64, 0x10, 0xd0, 0xd9, 0x13, 0x0c, 0x12, 0x29, 0x51, 0xb9, 0xcf, 0xd6, 0x73, 0x8d,
    0x81, 0x54, 0xc0, 0xed, 0x4e, 0x44, 0xa7, 0x2a, 0x85, 0x25, 0xe6, 0xca, 0x7c, 0x8b, 0x56, 0x80,
]
KALYNA_PI1 = [
    0xce, 0xbb, 0xeb, 0x92, 0xea, 0xcb, 0x13, 0xc1, 0xe9, 0x3a, 0xd6, 0xb2, 0xd2, 0x90, 0x17, 0xf8,
    0x42, 0x15, 0x56, 0xb4, 0x65, 0x1c, 0x88, 0x43, 0xc5, 0x5c, 0x36, 0xba, 0xf5, 0x57, 0x67, 0x8d,
    0x31, 0xf6, 0x64, 0x58, 0x9e, 0xf4, 0x22, 0xaa, 0x75, 0x0f, 0x02, 0xb1, 0xdf, 0x6d, 0x73, 0x4d,
    0x7c, 0x26, 0x2e, 0xf7, 0x08, 0x5d, 0x44, 0x3e, 0x9f, 0x14, 0xc8, 0xae, 0x54, 0x10, 0xd8, 0xbc,
    0x1a, 0x6b, 0x69, 0xf3, 0xbd, 0x33, 0xab, 0xfa, 0xd1, 0x9b, 0x68, 0x4e, 0x16, 0x95, 0x91, 0xee,
    0x4c, 0x63, 0x8e, 0x5b, 0xcc, 0x3c, 0x19, 0xa1, 0x81, 0x49, 0x7b, 0xd9, 0x6f, 0x37, 0x60, 0xca,
    0xe7, 0x2b, 0x48, 0xfd, 0x96, 0x45, 0xfc, 0x41, 0x12, 0x0d, 0x79, 0xe5, 0x89, 0x8c, 0xe3, 0x20,
    0x30, 0xdc, 0xb7, 0x6c, 0x4a, 0xb5, 0x3f, 0x97, 0xd4, 0x62, 0x2d, 0x06, 0xa4, 0xa5, 0x83, 0x5f,
    0x2a, 0xda, 0xc9, 0x00, 0x7e, 0xa2, 0x55, 0xbf, 0x11, 0xd5, 0x9c, 0xcf, 0x0e, 0x0a, 0x3d, 0x51,
    0x7d, 0x93, 0x1b, 0xfe, 0xc4, 0x47, 0x09, 0x86, 0x0b, 0x8f, 0x9d, 0x6a, 0x07, 0xb9, 0xb0, 0x98,
    0x18, 0x32, 0x71, 0x4b, 0xef, 0x3b, 0x70, 0xa0, 0xe4, 0x40, 0xff, 0xc3, 0xa9, 0xe6, 0x78, 0xf9,
    0x8b, 0x46, 0x80, 0x1e, 0x38, 0xe1, 0xb8, 0xa8, 0xe0, 0x0c, 0x23, 0x76, 0x1d, 0x25, 0x24, 0x05,
    0xf1, 0x6e, 0x94, 0x28, 0x9a, 0x84, 0xe8, 0xa3, 0x4f, 0x77, 0xd3, 0x85, 0xe2, 0x52, 0xf2, 0x82,
    0x50, 0x7a, 0x2f, 0x74, 0x53, 0xb3, 0x61, 0xaf, 0x39, 0x35, 0xde, 0xcd, 0x1f, 0x99, 0xac, 0xad,
    0x72, 0x2c, 0xdd, 0xd0, 0x87, 0xbe, 0x5e, 0xa6, 0xec, 0x04, 0xc6, 0x03, 0x34, 0xfb, 0xdb, 0x59,
    0xb6, 0xc2, 0x01, 0xf0, 0x5a, 0xed, 0xa7, 0x66, 0x21, 0x7f, 0x8a, 0x27, 0xc7, 0xc0, 0x29, 0xd7,
]
KALYNA_PI2 = [
    0x93, 0xd9, 0x9a, 0xb5, 0x98, 0x22, 0x45, 0xfc, 0xba, 0x6a, 0xdf, 0x02, 0x9f, 0xdc, 0x51, 0x59,
    0x4a, 0x17, 0x2b, 0xc2, 0x94, 0xf4, 0xbb, 0xa3, 0x62, 0xe4, 0x71, 0xd4, 0xcd, 0x70, 0x16, 0xe1,
    0x49, 0x3c, 0xc0, 0xd8, 0x5c, 0x9b, 0xad, 0x85, 0x53, 0xa1, 0x7a, 0xc8, 0x2d, 0xe0, 0xd1, 0x72,
    0xa6, 0x2c, 0xc4, 0xe3, 0x76, 0x78, 0xb7, 0xb4, 0x09, 0x3b, 0x0e, 0x41, 0x4c, 0xde, 0xb2, 0x90,
    0x25, 0xa5, 0xd7, 0x03, 0x11, 0x00, 0xc3, 0x2e, 0x92, 0xef, 0x4e, 0x12, 0x9d, 0x7d, 0xcb, 0x35,
    0x10, 0xd5, 0x4f, 0x9e, 0x4d, 0xa9, 0x55, 0xc6, 0xd0, 0x7b, 0x18, 0x97, 0xd3, 0x36, 0xe6, 0x48,
    0x56, 0x81, 0x8f, 0x77, 0xcc, 0x9c, 0xb9, 0xe2, 0xac, 0xb8, 0x2f, 0x15, 0xa4, 0x7c, 0xda, 0x38,
    0x1e, 0x0b, 0x05, 0xd6, 0x14, 0x6e, 0x6c, 0x7e, 0x66, 0xfd, 0xb1, 0xe5, 0x60, 0xaf, 0x5e, 0x33,
    0x87, 0xc9, 0xf0, 0x5d, 0x6d, 0x3f, 0x88, 0x8d, 0xc7, 0xf7, 0x1d, 0xe9, 0xec, 0xed, 0x80, 0x29,
    0x27, 0xcf, 0x99, 0xa8, 0x50, 0x0f, 0x37, 0x24, 0x28, 0x30, 0x95, 0xd2, 0x3e, 0x5b, 0x40, 0x83,
    0xb3, 0x69, 0x57, 0x1f, 0x07, 0x1c, 0x8a, 0xbc, 0x20, 0xeb, 0xce, 0x8e, 0xab, 0xee, 0x31, 0xa2,
    0x73, 0xf9, 0xca, 0x3a, 0x1a, 0xfb, 0x0d, 0xc1, 0xfe, 0xfa, 0xf2, 0x6f, 0xbd, 0x96, 0xdd, 0x43,
    0x52, 0xb6, 0x08, 0xf3, 0xae, 0xbe, 0x19, 0x89, 0x32, 0x26, 0xb0, 0xea, 0x4b, 0x64, 0x84, 0x82,
    0x6b, 0xf5, 0x79, 0xbf, 0x01, 0x5f, 0x75, 0x63, 0x1b, 0x23, 0x3d, 0x68, 0x2a, 0x65, 0xe8, 0x91,
    0xf6, 0xff, 0x13, 0x58, 0xf1, 0x47, 0x0a, 0x7f, 0xc5, 0xa7, 0xe7, 0x61, 0x5a, 0x06, 0x46, 0x44,
    0x42, 0x04, 0xa0, 0xdb, 0x39, 0x86, 0x54, 0xaa, 0x8c, 0x34, 0x21, 0x8b, 0xf8, 0x0c, 0x74, 0x67,
]
KALYNA_PI3 = [
    0x68, 0x8d, 0xca, 0x4d, 0x73, 0x4b, 0x4e, 0x2a, 0xd4, 0x52, 0x26, 0xb3, 0x54, 0x1e, 0x19, 0x1f,
    0x22, 0x03, 0x46, 0x3d, 0x2d, 0x4a, 0x53, 0x83, 0x13, 0x8a, 0xb7, 0xd5, 0x25, 0x79, 0xf5, 0xbd,
    0x58, 0x2f, 0x0d, 0x02, 0xed, 0x51, 0x9e, 0x11, 0xf2, 0x3e, 0x55, 0x5e, 0xd1, 0x16, 0x3c, 0x66,
    0x70, 0x5d, 0xf3, 0x45, 0x40, 0xcc, 0xe8, 0x94, 0x56, 0x08, 0xce, 0x1a, 0x3a, 0xd2, 0xe1, 0xdf,
    0xb5, 0x38, 0x6e, 0x0e, 0xe5, 0xf4, 0xf9, 0x86, 0xe9, 0x4f, 0xd6, 0x85, 0x23, 0xcf, 0x32, 0x99,
    0x31, 0x14, 0xae, 0xee, 0xc8, 0x48, 0xd3, 0x30, 0xa1, 0x92, 0x41, 0xb1, 0x18, 0xc4, 0x2c, 0x71,
    0x72, 0x44, 0x15, 0xfd, 0x37, 0xbe, 0x5f, 0xaa, 0x9b, 0x88, 0xd8, 0xab, 0x89, 0x9c, 0xfa, 0x60,
    0xea, 0xbc, 0x62, 0x0c, 0x24, 0xa6, 0xa8, 0xec, 0x67, 0x20, 0xdb, 0x7c, 0x28, 0xdd, 0xac, 0x5b,
    0x34, 0x7e, 0x10, 0xf1, 0x7b, 0x8f, 0x63, 0xa0, 0x05, 0x9a, 0x43, 0x77, 0x21, 0xbf, 0x27, 0x09,
    0xc3, 0x9f, 0xb6, 0xd7, 0x29, 0xc2, 0xeb, 0xc0, 0xa4, 0x8b, 0x8c, 0x1d, 0xfb, 0xff, 0xc1, 0xb2,
    0x97, 0x2e, 0xf8, 0x65, 0xf6, 0x75, 0x07, 0x04, 0x49, 0x33, 0xe4, 0xd9, 0xb9, 0xd0, 0x42, 0xc7,
    0x6c, 0x90, 0x00, 0x8e, 0x6f, 0x50, 0x01, 0xc5, 0xda, 0x47, 0x3f, 0xcd, 0x69, 0xa2, 0xe2, 0x7a,
    0xa7, 0xc6, 0x93, 0x0f, 0x0a, 0x06, 0xe6, 0x2b, 0x96, 0xa3, 0x1c, 0xaf, 0x6a, 0x12, 0x84, 0x39,
    0xe7, 0xb0, 0x82, 0xf7, 0xfe, 0x9d, 0x87, 0x5c, 0x81, 0x35, 0xde, 0xb4, 0xa5, 0xfc, 0x80, 0xef,
    0xcb, 0xbb, 0x6b, 0x76, 0xba, 0x5a, 0x7d, 0x78, 0x0b, 0x95, 0xe3, 0xad, 0x74, 0x98, 0x3b, 0x36,
    0x64, 0x6d, 0xdc, 0xf0, 0x59, 0xa9, 0x4c, 0x17, 0x7f, 0x91, 0xb8, 0xc9, 0x57, 0x1b, 0xe0, 0x61,
]
KALYNA_S = [KALYNA_PI0, KALYNA_PI1, KALYNA_PI2, KALYNA_PI3]
KALYNA_IS = []
for _s in KALYNA_S:
    _inv = [0] * 256
    for _i, _v in enumerate(_s):
        _inv[_v] = _i
    assert len(set(_s)) == 256 and all(_inv[_s[x]] == x for x in range(256))
    KALYNA_IS.append(_inv)

KALYNA_SBOX_MAP = {
    "pi0": KALYNA_S[0], "pi1": KALYNA_S[1], "pi2": KALYNA_S[2], "pi3": KALYNA_S[3],
    "pi0_inv": KALYNA_IS[0], "pi1_inv": KALYNA_IS[1], "pi2_inv": KALYNA_IS[2], "pi3_inv": KALYNA_IS[3],
}
KALYNA_MDS_ROW0 = [1, 1, 5, 1, 8, 6, 7, 4]

def kalyna_mds_col(col):
    out = [0] * 8
    for r in range(8):
        acc = 0
        for c in range(8):
            acc ^= gf_mul(col[c], KALYNA_MDS_ROW0[(c - r) % 8], 0x11D)
        out[r] = acc
    return out

def _kalyna_round_core(st):
    sb = [KALYNA_S[i % 4][st[i]] for i in range(16)]
    sr = [sb[0],sb[1],sb[2],sb[3],sb[12],sb[13],sb[14],sb[15], sb[8],sb[9],sb[10],sb[11],sb[4],sb[5],sb[6],sb[7]]
    return kalyna_mds_col(sr[:8]) + kalyna_mds_col(sr[8:])

def _kalyna_add64(a, b):
    w0 = (int.from_bytes(bytes(a[:8]), "little") + int.from_bytes(bytes(b[:8]), "little")) & ((1<<64)-1)
    w1 = (int.from_bytes(bytes(a[8:]), "little") + int.from_bytes(bytes(b[8:]), "little")) & ((1<<64)-1)
    return list(w0.to_bytes(8, "little") + w1.to_bytes(8, "little"))

def kalyna128_expand_key(key: bytes):
    kl = list(key)
    t1 = [0] * 16
    t1[0] = 5
    t2 = _kalyna_add64(t1, kl)
    t1 = [x ^ y for x, y in zip(_kalyna_round_core(t2), kl)]
    t2 = _kalyna_add64(_kalyna_round_core(t1), kl)
    ks = _kalyna_round_core(t2)
    rkeys = [None] * 11
    cval = 0x0001000100010001
    ksw = kl[8:] + kl[:8]
    for r in range(0, 11, 2):
        cb = list(cval.to_bytes(8, "little") * 2)
        ksc = _kalyna_add64(ks, cb)
        sk = kl if (r % 4 == 0) else ksw
        t2 = _kalyna_add64(sk, ksc)
        t1 = [x ^ y for x, y in zip(_kalyna_round_core(t2), ksc)]
        rkeys[r] = _kalyna_add64(_kalyna_round_core(t1), ksc)
        if r < 10:
            rkeys[r + 1] = rkeys[r][7:] + rkeys[r][:7]
        cval <<= 1
    return [bytes(rk) for rk in rkeys]

def kalyna128_enc_with_rk(pt: bytes, rkeys) -> bytes:
    st = _kalyna_add64(list(pt), list(rkeys[0]))
    for r in range(1, 10):
        st = [x ^ y for x, y in zip(_kalyna_round_core(st), list(rkeys[r]))]
    st = _kalyna_add64(_kalyna_round_core(st), list(rkeys[10]))
    return bytes(st)

# --- 2. SM4-128 (RFC 8998 / ISO/IEC 18033-3) ---
def _sm4_aff(x: int) -> int:
    y = 0
    for i in range(8):
        if _parity(x & rotl8(0xA7, i)):
            y |= 1 << i
    return y ^ 0xD3

SM4_SBOX = [_sm4_aff(gf_inv(_sm4_aff(x), 0x1F5)) for x in range(256)]
SM4_FK = [0xA3B1BAC6, 0x56AA3350, 0x677D9197, 0xB27022DC]
SM4_CK = [
    (((4 * i + 0) * 7) & 0xFF) << 24 | (((4 * i + 1) * 7) & 0xFF) << 16
    | (((4 * i + 2) * 7) & 0xFF) << 8 | (((4 * i + 3) * 7) & 0xFF)
    for i in range(32)
]

def _sm4_tau(a: int) -> int:
    return (
        (SM4_SBOX[(a >> 24) & 0xFF] << 24) | (SM4_SBOX[(a >> 16) & 0xFF] << 16)
        | (SM4_SBOX[(a >> 8) & 0xFF] << 8) | SM4_SBOX[a & 0xFF]
    )

def sm4_expand_key(key: bytes):
    mk = [int.from_bytes(key[4 * i : 4 * i + 4], "big") for i in range(4)]
    k = [mk[i] ^ SM4_FK[i] for i in range(4)]
    rk = []
    for i in range(32):
        b = _sm4_tau(k[i + 1] ^ k[i + 2] ^ k[i + 3] ^ SM4_CK[i])
        t = k[i] ^ b ^ rotl32(b, 13) ^ rotl32(b, 23)
        k.append(t)
        rk.append(t)
    return rk

def sm4_enc_with_rk(pt: bytes, rk) -> bytes:
    x = [int.from_bytes(pt[4 * i : 4 * i + 4], "big") for i in range(4)]
    for i in range(32):
        b = _sm4_tau(x[i + 1] ^ x[i + 2] ^ x[i + 3] ^ rk[i])
        t = x[i] ^ b ^ rotl32(b, 2) ^ rotl32(b, 10) ^ rotl32(b, 18) ^ rotl32(b, 24)
        x.append(t)
    return b"".join(w.to_bytes(4, "big") for w in (x[35], x[34], x[33], x[32]))

# --- 3. ARIA-128 (RFC 5794 / KS X 1213) ---
def _aes_aff(x: int) -> int:
    y = 0
    for i in range(8):
        if _parity(x & rotl8(0xF1, i)):
            y |= 1 << i
    return y ^ 0x63

ARIA_S1 = [_aes_aff(gf_inv(x, 0x11B)) for x in range(256)]
ARIA_S2 = [_apply_cols((0xAC, 0xFD, 0xC6, 0x83, 0x26, 0xA7, 0xFB, 0x5F), gf_inv(x, 0x11B)) ^ 0xE2 for x in range(256)]
ARIA_X1 = [0] * 256
ARIA_X2 = [0] * 256
for _i in range(256):
    ARIA_X1[ARIA_S1[_i]] = _i
    ARIA_X2[ARIA_S2[_i]] = _i
ARIA_CK = [
    bytes.fromhex("517cc1b727220a94fe13abe8fa9a6ee0"),
    bytes.fromhex("6db14acc9e21c820ff28b1d5ef5de2b0"),
    bytes.fromhex("db92371d2126e9700324977504e8c90e"),
]

def aria_diff(x: bytes) -> bytes:
    idx = [
        (3,4,6,8,9,13,14), (2,5,7,8,9,12,15), (1,4,6,10,11,12,15), (0,5,7,10,11,13,14),
        (0,2,5,8,11,14,15), (1,3,4,9,10,14,15), (0,2,7,9,10,12,13), (1,3,6,8,11,12,13),
        (0,1,4,7,10,13,15), (0,1,5,6,11,12,14), (2,3,5,6,8,13,15), (2,3,4,7,9,12,14),
        (1,2,6,7,9,11,12), (0,3,6,7,8,10,13), (0,3,4,5,9,11,14), (1,2,4,5,8,10,15),
    ]
    out = bytearray(16)
    for i, js in enumerate(idx):
        v = 0
        for j in js:
            v ^= x[j]
        out[i] = v
    return bytes(out)

def _aria_sl(b: bytes, kind: int) -> bytes:
    t = (ARIA_S1, ARIA_S2, ARIA_X1, ARIA_X2) if kind == 1 else (ARIA_X1, ARIA_X2, ARIA_S1, ARIA_S2)
    return bytes(t[i & 3][b[i]] for i in range(16))

def aria128_expand_key(key: bytes):
    w0 = key
    w1 = aria_diff(_aria_sl(_bxor(w0, ARIA_CK[0]), 1))
    w2 = _bxor(aria_diff(_aria_sl(_bxor(w1, ARIA_CK[1]), 2)), w0)
    w3 = _bxor(aria_diff(_aria_sl(_bxor(w2, ARIA_CK[2]), 1)), w1)
    ws = [int.from_bytes(w, "big") for w in (w0, w1, w2, w3)]
    spec = [
        (0,1,19),(1,2,19),(2,3,19),(3,0,19),
        (0,1,31),(1,2,31),(2,3,31),(3,0,31),
        (0,1,67),(1,2,67),(2,3,67),(3,0,67),
        (0,1,97),
    ]
    return [(ws[a] ^ rotr128(ws[b], r)).to_bytes(16, "big") for a, b, r in spec]

def aria128_enc_with_ek(pt: bytes, ek) -> bytes:
    st = pt
    for r in range(1, 12):
        st = aria_diff(_aria_sl(_bxor(st, ek[r - 1]), 1 if (r & 1) else 2))
    return _bxor(_aria_sl(_bxor(st, ek[11]), 2), ek[12])

# --- 4. CLEFIA-128 (RFC 6114 / ISO/IEC 29192-2) ---
_SS0 = [0xE,0x6,0xC,0xA,0x8,0x7,0x2,0xF,0xB,0x1,0x4,0x0,0x5,0x9,0xD,0x3]
_SS1 = [0x6,0x4,0x0,0xD,0x2,0xB,0xA,0x3,0x9,0xC,0xE,0xF,0x8,0x7,0x5,0x1]
_SS2 = [0xB,0x8,0x5,0xE,0xA,0x6,0x4,0xC,0xF,0x7,0x2,0x3,0x1,0x0,0xD,0x9]
_SS3 = [0xA,0x2,0x6,0xD,0x3,0x4,0x5,0xE,0x0,0x7,0x8,0x9,0xB,0xF,0xC,0x1]
def _gf16_mul2(a: int) -> int:
    return ((a << 1) & 0xF) ^ (0x3 if (a & 0x8) else 0)
CLEFIA_S0 = [(_SS2[_SS0[x>>4] ^ _gf16_mul2(_SS1[x&0xF])] << 4) | _SS3[_gf16_mul2(_SS0[x>>4]) ^ _SS1[x&0xF]] for x in range(256)]
CLEFIA_S1 = [_apply_cols((0xE3,0x82,0x8D,0x81,0x26,0x45,0xD9,0x2D), gf_inv(_apply_cols((0x01,0x26,0x68,0xA6,0x97,0xEE,0x75,0xA4), x) ^ 0x62, 0x11B)) ^ 0x69 for x in range(256)]

def _cl_mat(M, z):
    return [(gf_mul(M[r][0],z[0],0x11D)^gf_mul(M[r][1],z[1],0x11D)^gf_mul(M[r][2],z[2],0x11D)^gf_mul(M[r][3],z[3],0x11D)) for r in range(4)]

def _cl_F0(rk: int, x: int) -> int:
    t = rk ^ x
    y = _cl_mat(((1,2,4,6),(2,1,6,4),(4,6,1,2),(6,4,2,1)), [CLEFIA_S0[(t>>24)&0xFF],CLEFIA_S1[(t>>16)&0xFF],CLEFIA_S0[(t>>8)&0xFF],CLEFIA_S1[t&0xFF]])
    return (y[0]<<24)|(y[1]<<16)|(y[2]<<8)|y[3]

def _cl_F1(rk: int, x: int) -> int:
    t = rk ^ x
    y = _cl_mat(((1,8,2,10),(8,1,10,2),(2,10,1,8),(10,2,8,1)), [CLEFIA_S1[(t>>24)&0xFF],CLEFIA_S0[(t>>16)&0xFF],CLEFIA_S1[(t>>8)&0xFF],CLEFIA_S0[t&0xFF]])
    return (y[0]<<24)|(y[1]<<16)|(y[2]<<8)|y[3]

def _cl_con128():
    def r16(v, n): return ((v << n) | (v >> (16 - n))) & 0xFFFF
    t = 0x428A
    cons = []
    for _ in range(30):
        nt = (~t) & 0xFFFF
        cons.append(((t ^ 0xB7E1) << 16) | r16(nt, 1))
        cons.append(((nt ^ 0x243F) << 16) | r16(t, 8))
        t = (t >> 1) ^ (0xD418 if (t & 1) else 0)
    return cons

CLEFIA_CON128 = _cl_con128()

def _cl_gfn4(xw, rks, rounds):
    x0, x1, x2, x3 = xw
    for i in range(rounds):
        t1 = x1 ^ _cl_F0(rks[2*i], x0)
        t3 = x3 ^ _cl_F1(rks[2*i+1], x2)
        if i < rounds - 1:
            x0, x1, x2, x3 = t1, x2, t3, x0
        else:
            x0, x1, x2, x3 = x0, t1, x2, t3
    return [x0, x1, x2, x3]

def clefia128_expand_key(key: bytes):
    kw = [int.from_bytes(key[4*i:4*i+4], "big") for i in range(4)]
    ki = int.from_bytes(key, "big")
    lw = _cl_gfn4(kw, CLEFIA_CON128[:24], 12)
    T = (lw[0]<<96)|(lw[1]<<64)|(lw[2]<<32)|lw[3]
    rks = []
    for i in range(9):
        ci = (CLEFIA_CON128[24+4*i]<<96)|(CLEFIA_CON128[24+4*i+1]<<64)|(CLEFIA_CON128[24+4*i+2]<<32)|CLEFIA_CON128[24+4*i+3]
        tv = T ^ ci
        a, b, c, d = (T>>64)&((1<<57)-1), T&0x7F, (T>>121)&0x7F, (T>>7)&((1<<57)-1)
        T = (a<<71)|(b<<64)|(c<<57)|d
        if i & 1:
            tv ^= ki
        rks.extend([(tv>>96)&0xFFFFFFFF,(tv>>64)&0xFFFFFFFF,(tv>>32)&0xFFFFFFFF,tv&0xFFFFFFFF])
    return kw, rks

def clefia128_enc_with_rk(pt: bytes, wk, rks) -> bytes:
    x = [int.from_bytes(pt[4*i:4*i+4], "big") for i in range(4)]
    x[1] ^= wk[0]; x[3] ^= wk[1]
    x = _cl_gfn4(x, rks, 18)
    x[1] ^= wk[2]; x[3] ^= wk[3]
    return b"".join(w.to_bytes(4, "big") for w in x)

def clefia128_dec_with_rk(ct: bytes, wk, rks) -> bytes:
    x0, x1, x2, x3 = [int.from_bytes(ct[4*i:4*i+4], "big") for i in range(4)]
    x1 ^= wk[2]; x3 ^= wk[3]
    for i in range(17, -1, -1):
        x1 ^= _cl_F0(rks[2*i], x0)
        x3 ^= _cl_F1(rks[2*i+1], x2)
        if i > 0:
            x0, x1, x2, x3 = x3, x0, x1, x2
    x1 ^= wk[0]; x3 ^= wk[1]
    return b"".join(w.to_bytes(4, "big") for w in (x0, x1, x2, x3))

# --- 5. Camellia-128 (RFC 3713 / ISO/IEC 18033-3) ---
CAMELLIA_S1 = [_apply_cols((0xF1,0xBB,0x8E,0x09,0xFA,0xD7,0x21,0xE1), gf_inv(_apply_cols((0x01,0x19,0xB1,0xAB,0xA7,0x93,0x61,0xD9), x) ^ 0x08, 0x11B)) ^ 0x6E for x in range(256)]
CAMELLIA_S2 = [rotl8(CAMELLIA_S1[x], 1) for x in range(256)]
CAMELLIA_S3 = [rotl8(CAMELLIA_S1[x], 7) for x in range(256)]
CAMELLIA_S4 = [CAMELLIA_S1[rotl8(x, 1)] for x in range(256)]
CAMELLIA_SIGMA = [0xA09E667F3BCC908B, 0xB67AE8584CAA73B2, 0xC6EF372FE94F82BE, 0x54FF53A5F1D36F1C]

def _cam_F(x: int, k: int) -> int:
    t = x ^ k
    t1,t2,t3,t4 = CAMELLIA_S1[(t>>56)&0xFF],CAMELLIA_S2[(t>>48)&0xFF],CAMELLIA_S3[(t>>40)&0xFF],CAMELLIA_S4[(t>>32)&0xFF]
    t5,t6,t7,t8 = CAMELLIA_S2[(t>>24)&0xFF],CAMELLIA_S3[(t>>16)&0xFF],CAMELLIA_S4[(t>>8)&0xFF],CAMELLIA_S1[t&0xFF]
    return ((t1^t3^t4^t6^t7^t8)<<56)|((t1^t2^t4^t5^t7^t8)<<48)|((t1^t2^t3^t5^t6^t8)<<40)|((t2^t3^t4^t5^t6^t7)<<32)|((t1^t2^t6^t7^t8)<<24)|((t2^t3^t5^t7^t8)<<16)|((t3^t4^t5^t6^t8)<<8)|(t1^t4^t5^t6^t7)

def _cam_FL(x: int, kl: int) -> int:
    xL, xR = (x>>32)&0xFFFFFFFF, x&0xFFFFFFFF
    kL, kR = (kl>>32)&0xFFFFFFFF, kl&0xFFFFFFFF
    yR = xR ^ rotl32(xL & kL, 1)
    yL = xL ^ (yR | kR)
    return (yL<<32)|yR

def _cam_FLinv(y: int, kl: int) -> int:
    yL, yR = (y>>32)&0xFFFFFFFF, y&0xFFFFFFFF
    kL, kR = (kl>>32)&0xFFFFFFFF, kl&0xFFFFFFFF
    xL = yL ^ (yR | kR)
    xR = yR ^ rotl32(xL & kL, 1)
    return (xL<<32)|xR

def camellia128_expand_key(key: bytes):
    KL = int.from_bytes(key, "big")
    D1, D2 = (KL>>64)&0xFFFFFFFFFFFFFFFF, KL&0xFFFFFFFFFFFFFFFF
    D2 ^= _cam_F(D1, CAMELLIA_SIGMA[0]); D1 ^= _cam_F(D2, CAMELLIA_SIGMA[1])
    D1 ^= (KL>>64)&0xFFFFFFFFFFFFFFFF; D2 ^= KL&0xFFFFFFFFFFFFFFFF
    D2 ^= _cam_F(D1, CAMELLIA_SIGMA[2]); D1 ^= _cam_F(D2, CAMELLIA_SIGMA[3])
    KA = (D1<<64)|D2
    hi = lambda v: (v>>64)&0xFFFFFFFFFFFFFFFF
    lo = lambda v: v&0xFFFFFFFFFFFFFFFF
    kw = [hi(KL), lo(KL), hi(rotl128(KA, 111)), lo(rotl128(KA, 111))]
    ke = [hi(rotl128(KA, 30)), lo(rotl128(KA, 30)), hi(rotl128(KL, 77)), lo(rotl128(KL, 77))]
    k = [
        hi(KA), lo(KA), hi(rotl128(KL,15)), lo(rotl128(KL,15)), hi(rotl128(KA,15)), lo(rotl128(KA,15)),
        hi(rotl128(KL,45)), lo(rotl128(KL,45)), hi(rotl128(KA,45)), lo(rotl128(KL,60)),
        hi(rotl128(KA,60)), lo(rotl128(KA,60)), hi(rotl128(KL,94)), lo(rotl128(KL,94)),
        hi(rotl128(KA,94)), lo(rotl128(KA,94)), hi(rotl128(KL,111)), lo(rotl128(KL,111)),
    ]
    return kw, k, ke

def camellia128_enc_with_rk(pt: bytes, kw, k, ke) -> bytes:
    D1 = int.from_bytes(pt[:8], "big") ^ kw[0]
    D2 = int.from_bytes(pt[8:], "big") ^ kw[1]
    for r in range(6):
        if r % 2 == 0: D2 ^= _cam_F(D1, k[r])
        else: D1 ^= _cam_F(D2, k[r])
    D1 = _cam_FL(D1, ke[0]); D2 = _cam_FLinv(D2, ke[1])
    for r in range(6, 12):
        if r % 2 == 0: D2 ^= _cam_F(D1, k[r])
        else: D1 ^= _cam_F(D2, k[r])
    D1 = _cam_FL(D1, ke[2]); D2 = _cam_FLinv(D2, ke[3])
    for r in range(12, 18):
        if r % 2 == 0: D2 ^= _cam_F(D1, k[r])
        else: D1 ^= _cam_F(D2, k[r])
    D2 ^= kw[2]; D1 ^= kw[3]
    return D2.to_bytes(8, "big") + D1.to_bytes(8, "big")

# ---------------------------------------------------------------------------
# SLP Parser, Metric Auditor & Bit-Parallel Evaluator
# ---------------------------------------------------------------------------
def parse_slp(path: str):
    wire_map = {}
    gates = []
    out_names = []
    n_in = 0
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            ln = raw.strip()
            if not ln or ln.startswith("#"):
                continue
            if ln.startswith("INPUTS"):
                ins = ln.split()[1:]
                n_in = len(ins)
                for i, nm in enumerate(ins):
                    wire_map[nm] = i
            elif ln.startswith("OUTPUTS"):
                out_names = ln.split()[1:]
            else:
                lhs, rhs = [s.strip() for s in ln.split("=")]
                op, a, b = rhs.split()
                if op not in ("AND", "XOR", "XNOR"):
                    raise AssertionError(f"Disallowed gate op {op} in {path}")
                wid = n_in + len(gates)
                gates.append((op, wire_map[a], wire_map[b]))
                wire_map[lhs] = wid
    out_wires = [wire_map[nm] for nm in out_names]
    return n_in, gates, out_wires

def audit_metrics(n_in: int, gates, out_wires):
    gd = [0] * (n_in + len(gates))
    ad = [0] * (n_in + len(gates))
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0, "NOT": 0}
    for idx, (op, a, b) in enumerate(gates):
        cnt[op] += 1
        w = n_in + idx
        gd[w] = max(gd[a], gd[b]) + 1
        ad[w] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
    used = [False] * (n_in + len(gates))
    st = list(out_wires)
    while st:
        w = st.pop()
        if used[w]:
            continue
        used[w] = True
        if w >= n_in:
            _, a, b = gates[w - n_in]
            st.append(a)
            st.append(b)
    dead = sum(1 for i in range(len(gates)) if not used[n_in + i])
    return {
        "inputs": n_in, "outputs": len(out_wires), "total_gates": len(gates),
        "and": cnt["AND"], "xor": cnt["XOR"], "xnor": cnt["XNOR"], "not": cnt["NOT"],
        "gate_depth": max(gd[w] for w in out_wires),
        "and_depth": max(ad[w] for w in out_wires),
        "dead_gates": dead,
    }

def eval_batch(n_in: int, gates, out_wires, in_vecs, n_vecs: int):
    mask = (1 << n_vecs) - 1
    wires = list(in_vecs) + [0] * len(gates)
    for idx, (op, a, b) in enumerate(gates):
        va, vb = wires[a], wires[b]
        if op == "AND":
            wires[n_in + idx] = va & vb
        elif op == "XOR":
            wires[n_in + idx] = va ^ vb
        elif op == "XNOR":
            wires[n_in + idx] = (va ^ vb) ^ mask
    return [wires[w] for w in out_wires]

def pack_batch(byte_vecs, lsb_first: bool = False):
    nb = len(byte_vecs[0])
    vecs = [0] * (8 * nb)
    for vi, bs in enumerate(byte_vecs):
        bp = 1 << vi
        for bi, bv in enumerate(bs):
            for k in range(8):
                if ((bv >> k) & 1) if lsb_first else ((bv >> (7 - k)) & 1):
                    vecs[8 * bi + k] |= bp
    return vecs

def unpack_batch(out_vecs, n_vecs: int, lsb_first: bool = False):
    nb = len(out_vecs) // 8
    res = []
    for vi in range(n_vecs):
        bs = bytearray(nb)
        for bi in range(nb):
            v = 0
            for k in range(8):
                if (out_vecs[8 * bi + k] >> vi) & 1:
                    v |= (1 << k) if lsb_first else (1 << (7 - k))
            bs[bi] = v
        res.append(bytes(bs))
    return res

def mutate_last_gate(gates):
    g = list(gates)
    op, a, b = g[-1]
    new_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
    g[-1] = (new_op, a, b)
    return g

def main():
    rng = random.Random(20261214)
    index_path = os.path.join(HERE, "circuits", "index.json")
    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)

    # Pre-build test batches (Official KATs + decryption KATs + 128 random vectors each)
    # 1. Kalyna-128/128 (DSTU 7624:2014)
    k_kat_k = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    k_kat_p = bytes.fromhex("101112131415161718191a1b1c1d1e1f")
    k_kat_c = bytes.fromhex("81bf1c7d779bac20e1c9ea39b4d2ad06")
    assert kalyna128_enc_with_rk(k_kat_p, kalyna128_expand_key(k_kat_k)) == k_kat_c
    k_rk_in = [k_kat_p + b"".join(kalyna128_expand_key(k_kat_k))]
    k_rk_out = [k_kat_c]
    for _ in range(128):
        p = bytes(rng.getrandbits(8) for _ in range(16))
        rks = [bytes(rng.getrandbits(8) for _ in range(16)) for _ in range(11)]
        k_rk_in.append(p + b"".join(rks))
        k_rk_out.append(kalyna128_enc_with_rk(p, rks))
    k_rk_vecs = pack_batch(k_rk_in, lsb_first=True)

    # 2. SM4-128 (RFC 8998) — includes both Enc KAT and Dec KAT (reversed RK)!
    sm4_k = bytes.fromhex("0123456789abcdeffedcba9876543210")
    sm4_c = bytes.fromhex("681edf34d206965e86b3e94f536e4246")
    sm4_rk_kat = sm4_expand_key(sm4_k)
    assert sm4_enc_with_rk(sm4_k, sm4_rk_kat) == sm4_c
    assert sm4_enc_with_rk(sm4_c, list(reversed(sm4_rk_kat))) == sm4_k
    sm4_rk_in = [
        sm4_k + b"".join(w.to_bytes(4, "big") for w in sm4_rk_kat),
        sm4_c + b"".join(w.to_bytes(4, "big") for w in reversed(sm4_rk_kat)),
    ]
    sm4_rk_out = [sm4_c, sm4_k]
    sm4_full_in = [sm4_k + sm4_k]
    sm4_full_out = [sm4_c]
    for _ in range(128):
        p = bytes(rng.getrandbits(8) for _ in range(16))
        k = bytes(rng.getrandbits(8) for _ in range(16))
        rks = [rng.getrandbits(32) for _ in range(32)]
        sm4_rk_in.append(p + b"".join(w.to_bytes(4, "big") for w in rks))
        sm4_rk_out.append(sm4_enc_with_rk(p, rks))
        sm4_full_in.append(p + k)
        sm4_full_out.append(sm4_enc_with_rk(p, sm4_expand_key(k)))
    sm4_rk_vecs, sm4_full_vecs = pack_batch(sm4_rk_in), pack_batch(sm4_full_in)

    # 3. ARIA-128 (RFC 5794 Appendix A.1) — includes both Enc KAT and Dec KAT!
    ar_k = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    ar_p = bytes.fromhex("00112233445566778899aabbccddeeff")
    ar_c = bytes.fromhex("d718fbd6ab644c739da95f3be6451778")
    ar_ek = aria128_expand_key(ar_k)
    ar_dk = [ar_ek[12]] + [aria_diff(ar_ek[i]) for i in range(11, 0, -1)] + [ar_ek[0]]
    assert aria128_enc_with_ek(ar_p, ar_ek) == ar_c
    assert aria128_enc_with_ek(ar_c, ar_dk) == ar_p
    ar_rk_in = [ar_p + b"".join(ar_ek), ar_c + b"".join(ar_dk)]
    ar_rk_out = [ar_c, ar_p]
    ar_full_in = [ar_p + ar_k]
    ar_full_out = [ar_c]
    for _ in range(128):
        p = bytes(rng.getrandbits(8) for _ in range(16))
        k = bytes(rng.getrandbits(8) for _ in range(16))
        eks = [bytes(rng.getrandbits(8) for _ in range(16)) for _ in range(13)]
        ar_rk_in.append(p + b"".join(eks))
        ar_rk_out.append(aria128_enc_with_ek(p, eks))
        ar_full_in.append(p + k)
        ar_full_out.append(aria128_enc_with_ek(p, aria128_expand_key(k)))
    ar_rk_vecs, ar_full_vecs = pack_batch(ar_rk_in), pack_batch(ar_full_in)

    # 4. CLEFIA-128 (RFC 6114 Appendix A.1) — Enc RK, Dec RK, Full KS!
    cl_k = bytes.fromhex("ffeeddccbbaa99887766554433221100")
    cl_p = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    cl_c = bytes.fromhex("de2bf2fd9b74aacdf1298555459494fd")
    cl_wk, cl_rk = clefia128_expand_key(cl_k)
    assert clefia128_enc_with_rk(cl_p, cl_wk, cl_rk) == cl_c
    assert clefia128_dec_with_rk(cl_c, cl_wk, cl_rk) == cl_p
    cl_rk_in = [cl_p + b"".join(w.to_bytes(4, "big") for w in (cl_wk + cl_rk))]
    cl_rk_out = [cl_c]
    cl_full_in = [cl_p + cl_k]
    cl_full_out = [cl_c]
    for _ in range(128):
        p = bytes(rng.getrandbits(8) for _ in range(16))
        k = bytes(rng.getrandbits(8) for _ in range(16))
        wk = [rng.getrandbits(32) for _ in range(4)]
        rks = [rng.getrandbits(32) for _ in range(36)]
        cl_rk_in.append(p + b"".join(w.to_bytes(4, "big") for w in (wk + rks)))
        cl_rk_out.append(clefia128_enc_with_rk(p, wk, rks))
        cl_full_in.append(p + k)
        wk2, rk2 = clefia128_expand_key(k)
        cl_full_out.append(clefia128_enc_with_rk(p, wk2, rk2))
    cl_dec_in = [ct + inp[16:] for ct, inp in zip(cl_rk_out, cl_rk_in)]
    cl_dec_out = [inp[:16] for inp in cl_rk_in]
    cl_rk_vecs, cl_dec_vecs, cl_full_vecs = pack_batch(cl_rk_in), pack_batch(cl_dec_in), pack_batch(cl_full_in)

    # 5. Camellia-128 (RFC 3713 Appendix A) — includes both Enc KAT and Dec KAT!
    cm_k = bytes.fromhex("0123456789abcdeffedcba9876543210")
    cm_c = bytes.fromhex("67673138549669730857065648eabe43")
    cm_kw, cm_ks, cm_ke = camellia128_expand_key(cm_k)
    assert camellia128_enc_with_rk(cm_k, cm_kw, cm_ks, cm_ke) == cm_c
    assert camellia128_enc_with_rk(cm_c, [cm_kw[2],cm_kw[3],cm_kw[0],cm_kw[1]], list(reversed(cm_ks)), [cm_ke[3],cm_ke[2],cm_ke[1],cm_ke[0]]) == cm_k
    cm_rk_in = [
        cm_k + b"".join(w.to_bytes(8, "big") for w in (cm_kw + cm_ks + cm_ke)),
        cm_c + b"".join(w.to_bytes(8, "big") for w in ([cm_kw[2],cm_kw[3],cm_kw[0],cm_kw[1]] + list(reversed(cm_ks)) + [cm_ke[3],cm_ke[2],cm_ke[1],cm_ke[0]])),
    ]
    cm_rk_out = [cm_c, cm_k]
    cm_full_in = [cm_k + cm_k]
    cm_full_out = [cm_c]
    for _ in range(128):
        p = bytes(rng.getrandbits(8) for _ in range(16))
        k = bytes(rng.getrandbits(8) for _ in range(16))
        kw = [rng.getrandbits(64) for _ in range(4)]
        ks = [rng.getrandbits(64) for _ in range(18)]
        ke = [rng.getrandbits(64) for _ in range(4)]
        cm_rk_in.append(p + b"".join(w.to_bytes(8, "big") for w in (kw + ks + ke)))
        cm_rk_out.append(camellia128_enc_with_rk(p, kw, ks, ke))
        cm_full_in.append(p + k)
        kw2, ks2, ke2 = camellia128_expand_key(k)
        cm_full_out.append(camellia128_enc_with_rk(p, kw2, ks2, ke2))
    cm_rk_vecs, cm_full_vecs = pack_batch(cm_rk_in), pack_batch(cm_full_in)

    # Kalyna 8x8 MDS vectors (64 unit basis + 128 random)
    mds_in = [(1 << i).to_bytes(8, "little") for i in range(64)] + [bytes(rng.getrandbits(8) for _ in range(8)) for _ in range(128)]
    mds_out = [bytes(kalyna_mds_col(list(b))) for b in mds_in]
    mds_vecs = pack_batch(mds_in, lsb_first=True)

    # Exhaustive 256-entry batch for 8-bit S-boxes (MSB-first)
    sb_in_vecs = pack_batch([bytes([x]) for x in range(256)], lsb_first=False)

    checked = 0
    for rec in index:
        name = rec["name"]
        slp_path = os.path.join(HERE, rec["slp"])
        n_in, gates, out_wires = parse_slp(slp_path)
        m = audit_metrics(n_in, gates, out_wires)
        assert m["not"] == 0, f"{name}: nonzero NOT gates"
        assert m["dead_gates"] == 0, f"{name}: nonzero dead gates"
        for k in ("inputs", "outputs", "total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert m[k] == rec[k], f"{name}: metric mismatch {k}: got {m[k]} vs index {rec[k]}"

        # Functional test + fail-closed last-gate mutation control
        if name.startswith("kalyna_pi"):
            sb_key = name.split("_")[1]
            if "_inv_" in name:
                sb_key += "_inv"
            ref_tt = KALYNA_SBOX_MAP[sb_key]
            exp_bytes = [bytes([v]) for v in ref_tt]
            got = unpack_batch(eval_batch(8, gates, out_wires, sb_in_vecs, 256), 256, lsb_first=False)
            assert got == exp_bytes, f"{name}: exhaustive 256/256 S-box check failed"
            mut = unpack_batch(eval_batch(8, mutate_last_gate(gates), out_wires, sb_in_vecs, 256), 256, lsb_first=False)
            assert mut != exp_bytes, f"{name}: mutation control did NOT fail!"
        elif name == "kalyna_mds64_xor471_gd6":
            got = unpack_batch(eval_batch(64, gates, out_wires, mds_vecs, len(mds_in)), len(mds_in), lsb_first=True)
            assert got == mds_out, f"{name}: MDS verification failed"
            mut = unpack_batch(eval_batch(64, mutate_last_gate(gates), out_wires, mds_vecs, len(mds_in)), len(mds_in), lsb_first=True)
            assert mut != mds_out, f"{name}: mutation control did NOT fail!"
        else:
            if name.startswith("kalyna128_enc_rk_"):
                vecs, exp, lsb = k_rk_vecs, k_rk_out, True
            elif name.startswith("sm4_128_enc_rk_"):
                vecs, exp, lsb = sm4_rk_vecs, sm4_rk_out, False
            elif name.startswith("sm4_128_enc_full_"):
                vecs, exp, lsb = sm4_full_vecs, sm4_full_out, False
            elif name.startswith("aria_128_enc_rk_"):
                vecs, exp, lsb = ar_rk_vecs, ar_rk_out, False
            elif name.startswith("aria_128_enc_full_"):
                vecs, exp, lsb = ar_full_vecs, ar_full_out, False
            elif name.startswith("clefia_128_enc_rk_"):
                vecs, exp, lsb = cl_rk_vecs, cl_rk_out, False
            elif name.startswith("clefia_128_dec_rk_"):
                vecs, exp, lsb = cl_dec_vecs, cl_dec_out, False
            elif name.startswith("clefia_128_enc_full_"):
                vecs, exp, lsb = cl_full_vecs, cl_full_out, False
            elif name.startswith("camellia_128_enc_rk_"):
                vecs, exp, lsb = cm_rk_vecs, cm_rk_out, False
            elif name.startswith("camellia_128_enc_full_"):
                vecs, exp, lsb = cm_full_vecs, cm_full_out, False
            else:
                raise AssertionError(f"Unhandled circuit {name}")
            got = unpack_batch(eval_batch(n_in, gates, out_wires, vecs, len(exp)), len(exp), lsb_first=lsb)
            assert got == exp, f"{name}: KAT/random verification failed"
            mut = unpack_batch(eval_batch(n_in, mutate_last_gate(gates), out_wires, vecs, len(exp)), len(exp), lsb_first=lsb)
            assert mut != exp, f"{name}: mutation control did NOT fail!"

        checked += 1
        print(f"PASS [{checked:2d}/{len(index)}] {name:40s} | G={m['total_gates']:6d} A={m['and']:5d} AD={m['and_depth']:3d} GD={m['gate_depth']:4d} NOT=0 dead=0 mut=FAIL")

    print(f"\nALL {checked}/{len(index)} CIRCUITS VERIFIED (100% KAT + 128 random + 256/256 S-boxes + mutation controls).")

if __name__ == "__main__":
    main()
