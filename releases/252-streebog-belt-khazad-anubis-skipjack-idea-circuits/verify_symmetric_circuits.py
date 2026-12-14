#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Zero-NOT {AND, XOR, XNOR} Boolean Circuits:
  - Streebog (GOST R 34.11-2012 / RFC 6986): 64x64 L, 512-bit adder, full 12-round g_N(h, m)
  - BelT-256 (STB 34.101.31-2011 / 2020): 8-bit H S-box, full 8-round BelT-256
  - Khazad-64 & Anubis-128 (Tweaked NESSIE Finalists): shared involutory S-box, full ciphers
  - NSA Skipjack-64: 8-bit F-table S-box, full 32-round Skipjack-64
  - IDEA-128 (ISO/IEC 18033 / PGP): 16-bit mod-65537 multiplier, full 8.5-round IDEA-128

Checks performed on every circuit in circuits/index.json:
  1. SHA-256 integrity, filename/header/index metric agreement, and SSA topological order.
  2. Strict zero-NOT {AND, XOR, XNOR} basis check: 0 NOT, 0 dead gates, 0 unused inputs.
  3. Exact programmatic recomputation of gate count, AND/XOR/XNOR/NOT counts, AD, and GD.
  4. Exhaustive 256/256 verification of all 8-bit S-boxes, official RFC/STB/NESSIE/NSA/ISO
     KAT vectors, 100 corner pairs + 2,048 random pairs for idea_mulmod65537, and >=128
     random vectors for all linear layers, adders, ciphers, and hash compression circuits.
  5. Fail-closed last-gate mutation control: flipping the last gate must trigger VERIFY FAIL.
"""
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

STREEBOG_PI = [252, 238, 221, 17, 207, 110, 49, 22, 251, 196, 250, 218, 35, 197, 4, 77, 233, 119, 240, 219, 147, 46, 153, 186, 23, 54, 241, 187, 20, 205, 95, 193, 249, 24, 101, 90, 226, 92, 239, 33, 129, 28, 60, 66, 139, 1, 142, 79, 5, 132, 2, 174, 227, 106, 143, 160, 6, 11, 237, 152, 127, 212, 211, 31, 235, 52, 44, 81, 234, 200, 72, 171, 242, 42, 104, 162, 253, 58, 206, 204, 181, 112, 14, 86, 8, 12, 118, 18, 191, 114, 19, 71, 156, 183, 93, 135, 21, 161, 150, 41, 16, 123, 154, 199, 243, 145, 120, 111, 157, 158, 178, 177, 50, 117, 25, 61, 255, 53, 138, 126, 109, 84, 198, 128, 195, 189, 13, 87, 223, 245, 36, 169, 62, 168, 67, 201, 215, 121, 214, 246, 124, 34, 185, 3, 224, 15, 236, 222, 122, 148, 176, 188, 220, 232, 40, 80, 78, 51, 10, 74, 167, 151, 96, 115, 30, 0, 98, 68, 26, 184, 56, 130, 100, 159, 38, 65, 173, 69, 70, 146, 39, 94, 85, 47, 140, 163, 165, 125, 105, 213, 149, 59, 7, 88, 179, 64, 134, 172, 29, 247, 48, 55, 107, 228, 136, 217, 231, 137, 225, 27, 131, 73, 76, 63, 248, 254, 141, 83, 170, 144, 202, 216, 133, 97, 32, 113, 103, 164, 45, 43, 9, 91, 203, 155, 37, 208, 190, 229, 108, 82, 89, 166, 116, 210, 230, 244, 180, 192, 209, 102, 175, 194, 57, 75, 99, 182]
STREEBOG_A = [10241461148538942576, 5120731167067232824, 12468410047768571164, 15565663454169962510, 7782831729257630727, 3891415866600138381, 1985536642513638344, 9459682407487014756, 11534232669555429184, 5802579435438197024, 2901440900576963088, 1490673956378146056, 781787989577348100, 423967304552176130, 10119902832491179265, 5095276525830510734, 10437854279325378415, 5219060730325499321, 2645981896492773586, 1322990948246386793, 661629067092835514, 9950503947520319069, 5009451183430504352, 12451499320283924816, 11334980120984556625, 13882478482664131238, 6941239243714266451, 3470619621865131175, 1735309813114226397, 901996504954577888, 451145037279633264, 225573111445307704, 9666798413180086952, 4872226810457511252, 12664210371452249130, 15663563615944659477, 16298549109340514692, 8149275110868556354, 13117866180572368161, 6559084273135036574, 5002431046872466873, 12409134703651359954, 6204567353729893993, 3135499373384246202, 11227267738987503453, 14116852178442830240, 17292153162716999248, 17977673556417476392, 16499535732793881244, 8249767866405689678, 4156831343068283431, 10545183492837949853, 5272591748466192064, 12255984678304175968, 6128148527793546544, 11856648851277863960, 8117357270855080334, 4058829818276389447, 2064740540553908653, 1071073603652986584, 567617802345927532, 10191861674357729078, 14427389804108963099, 7213694902063784067]
STREEBOG_C = ['b1085bda1ecadae9ebcb2f81c0657c1f2f6a76432e45d016714eb88d7585c4fc4b7ce09192676901a2422a08a460d31505767436cc744d23dd806559f2a64507', '6fa3b58aa99d2f1a4fe39d460f70b5d7f3feea720a232b9861d55e0f16b501319ab5176b12d699585cb561c2db0aa7ca55dda21bd7cbcd56e679047021b19bb7', 'f574dcac2bce2fc70a39fc286a3d843506f15e5f529c1f8bf2ea7514b1297b7bd3e20fe490359eb1c1c93a376062db09c2b6f443867adb31991e96f50aba0ab2', 'ef1fdfb3e81566d2f948e1a05d71e4dd488e857e335c3c7d9d721cad685e353fa9d72c82ed03d675d8b71333935203be3453eaa193e837f1220cbebc84e3d12e', '4bea6bacad4747999a3f410c6ca923637f151c1f1686104a359e35d7800fffbdbfcd1747253af5a3dfff00b723271a167a56a27ea9ea63f5601758fd7c6cfe57', 'ae4faeae1d3ad3d96fa4c33b7a3039c02d66c4f95142a46c187f9ab49af08ec6cffaa6b71c9ab7b40af21f66c2bec6b6bf71c57236904f35fa68407a46647d6e', 'f4c70e16eeaac5ec51ac86febf240954399ec6c7e6bf87c9d3473e33197a93c90992abc52d822c3706476983284a05043517454ca23c4af38886564d3a14d493', '9b1f5b424d93c9a703e7aa020c6e41414eb7f8719c36de1e89b4443b4ddbc49af4892bcb929b069069d18d2bd1a5c42f36acc2355951a8d9a47f0dd4bf02e71e', '378f5a541631229b944c9ad8ec165fde3a7d3a1b258942243cd955b7e00d0984800a440bdbb2ceb17b2b8a9aa6079c540e38dc92cb1f2a607261445183235adb', 'abbedea680056f52382ae548b2e4f3f38941e71cff8a78db1fffe18a1b3361039fe76702af69334b7a1e6c303b7652f43698fad1153bb6c374b4c7fb98459ced', '7bcd9ed0efc889fb3002c6cd635afe94d8fa6bbbebab076120018021148466798a1d71efea48b9caefbacd1d7d476e98dea2594ac06fd85d6bcaa4cd81f32d1b', '378ee767f11631bad21380b00449b17acda43c32bcdf1d77f82012d430219f9b5d80ef9d1891cc86e71da4aa88e12852faf417d5d9b21b9948bc924af11bd720']
BELT_H = [177, 148, 186, 200, 10, 8, 245, 59, 54, 109, 0, 142, 88, 74, 93, 228, 133, 4, 250, 157, 27, 182, 199, 172, 37, 46, 114, 194, 2, 253, 206, 13, 91, 227, 214, 18, 23, 185, 97, 129, 254, 103, 134, 173, 113, 107, 137, 11, 92, 176, 192, 255, 51, 195, 86, 184, 53, 196, 5, 174, 216, 224, 127, 153, 225, 43, 220, 26, 226, 130, 87, 236, 112, 63, 204, 240, 149, 238, 141, 241, 193, 171, 118, 56, 159, 230, 120, 202, 247, 198, 248, 96, 213, 187, 156, 79, 243, 60, 101, 123, 99, 124, 48, 106, 221, 78, 167, 121, 158, 178, 61, 49, 62, 152, 181, 110, 39, 211, 188, 207, 89, 30, 24, 31, 76, 90, 183, 147, 233, 222, 231, 44, 143, 12, 15, 166, 45, 219, 73, 244, 111, 115, 150, 71, 6, 7, 83, 22, 237, 36, 122, 55, 57, 203, 163, 131, 3, 169, 139, 246, 146, 189, 155, 28, 229, 209, 65, 1, 84, 69, 251, 201, 94, 77, 14, 242, 104, 32, 128, 170, 34, 125, 100, 47, 38, 135, 249, 52, 144, 64, 85, 17, 190, 50, 151, 19, 67, 252, 154, 72, 160, 42, 136, 95, 25, 75, 9, 161, 126, 205, 164, 208, 21, 68, 175, 140, 165, 132, 80, 191, 102, 210, 232, 138, 162, 215, 70, 82, 66, 168, 223, 179, 105, 116, 197, 81, 235, 35, 41, 33, 212, 239, 217, 180, 58, 98, 40, 117, 145, 20, 16, 234, 119, 108, 218, 29]
SKIPJACK_F = [163, 215, 9, 131, 248, 72, 246, 244, 179, 33, 21, 120, 153, 177, 175, 249, 231, 45, 77, 138, 206, 76, 202, 46, 82, 149, 217, 30, 78, 56, 68, 40, 10, 223, 2, 160, 23, 241, 96, 104, 18, 183, 122, 195, 233, 250, 61, 83, 150, 132, 107, 186, 242, 99, 154, 25, 124, 174, 229, 245, 247, 22, 106, 162, 57, 182, 123, 15, 193, 147, 129, 27, 238, 180, 26, 234, 208, 145, 47, 184, 85, 185, 218, 133, 63, 65, 191, 224, 90, 88, 128, 95, 102, 11, 216, 144, 53, 213, 192, 167, 51, 6, 101, 105, 69, 0, 148, 86, 109, 152, 155, 118, 151, 252, 178, 194, 176, 254, 219, 32, 225, 235, 214, 228, 221, 71, 74, 29, 66, 237, 158, 110, 73, 60, 205, 67, 39, 210, 7, 212, 222, 199, 103, 24, 137, 203, 48, 31, 141, 198, 143, 170, 200, 116, 220, 201, 93, 92, 49, 164, 112, 136, 97, 44, 159, 13, 43, 135, 80, 130, 84, 100, 38, 125, 3, 64, 52, 75, 28, 115, 209, 196, 253, 59, 204, 251, 127, 171, 230, 62, 91, 165, 173, 4, 35, 156, 20, 81, 34, 240, 41, 121, 113, 126, 255, 140, 14, 226, 12, 239, 188, 114, 117, 111, 55, 161, 236, 211, 142, 98, 139, 134, 16, 232, 8, 119, 17, 190, 146, 79, 36, 197, 50, 54, 157, 207, 243, 166, 187, 172, 94, 108, 169, 19, 87, 37, 181, 227, 189, 168, 58, 1, 5, 89, 42, 70]

STREEBOG_C_BYTES = [bytes.fromhex(h) for h in STREEBOG_C]
STREEBOG_TAU = [(i % 8) * 8 + (i // 8) for i in range(64)]

KHAZAD_P = [0x3, 0xF, 0xE, 0x0, 0x5, 0x4, 0xB, 0xC, 0xD, 0xA, 0x9, 0x6, 0x7, 0x8, 0x2, 0x1]
KHAZAD_Q = [0x9, 0xE, 0x5, 0x6, 0xA, 0x2, 0x3, 0xC, 0xF, 0x0, 0x4, 0xD, 0x7, 0xB, 0x1, 0x8]

def _pq_sbox(x: int) -> int:
    u, v = KHAZAD_P[x >> 4], KHAZAD_Q[x & 0xf]
    u2, v2 = (u & 0xc) | (v >> 2), ((u & 0x3) << 2) | (v & 0x3)
    u3, v3 = KHAZAD_Q[u2], KHAZAD_P[v2]
    u4, v4 = (u3 & 0xc) | (v3 >> 2), ((u3 & 0x3) << 2) | (v3 & 0x3)
    u5, v5 = KHAZAD_P[u4], KHAZAD_Q[v4]
    return (u5 << 4) | v5

KHAZAD_S = [_pq_sbox(x) for x in range(256)]

def _gmul_11d(a: int, b: int) -> int:
    r = 0
    for _ in range(8):
        if b & 1: r ^= a
        a <<= 1
        if a & 0x100: a ^= 0x11d
        b >>= 1
    return r

KHAZAD_H = [
    [1,3,4,5,6,8,11,7], [3,1,5,4,8,6,7,11], [4,5,1,3,11,7,6,8], [5,4,3,1,7,11,8,6],
    [6,8,11,7,1,3,4,5], [8,6,7,11,3,1,5,4], [11,7,6,8,4,5,1,3], [7,11,8,6,5,4,3,1],
]
ANUBIS_H = [[1,2,4,6], [2,1,6,4], [4,6,1,2], [6,4,2,1]]

# ---- Reference specifications ----
def streebog_L64(val: int) -> int:
    acc = 0
    for j in range(64):
        if (val >> (63 - j)) & 1:
            acc ^= STREEBOG_A[j]
    return acc

def streebog_L(b: bytes) -> bytes:
    out = bytearray(64)
    for chunk in range(8):
        val = int.from_bytes(b[8*chunk:8*chunk+8], "big")
        out[8*chunk:8*chunk+8] = streebog_L64(val).to_bytes(8, "big")
    return bytes(out)

def streebog_g(N: bytes, h: bytes, m: bytes) -> bytes:
    def lps(x: bytes) -> bytes:
        s = bytes(STREEBOG_PI[v] for v in x)
        p = bytes(s[STREEBOG_TAU[i]] for i in range(64))
        return streebog_L(p)
    def bxor(a: bytes, b: bytes) -> bytes:
        return bytes(x ^ y for x, y in zip(a, b))
    K = lps(bxor(h, N))
    st = m
    for i in range(12):
        st = lps(bxor(st, K))
        K = lps(bxor(K, STREEBOG_C_BYTES[i]))
    return bxor(bxor(bxor(st, K), h), m)

def _rol32(x: int, r: int) -> int:
    return ((x << r) | (x >> (32 - r))) & 0xffffffff

def belt_G(u: int, r: int) -> int:
    b0 = BELT_H[u & 0xff]
    b1 = BELT_H[(u >> 8) & 0xff]
    b2 = BELT_H[(u >> 16) & 0xff]
    b3 = BELT_H[(u >> 24) & 0xff]
    return _rol32(b0 | (b1 << 8) | (b2 << 16) | (b3 << 24), r)

def belt256_encrypt(pt: bytes, key: bytes) -> bytes:
    a, b, c, d = [int.from_bytes(pt[4*i:4*i+4], "little") for i in range(4)]
    k = [int.from_bytes(key[4*i:4*i+4], "little") for i in range(8)]
    def ki(i, delta): return k[(7 * i - delta - 1) % 8]
    for i in range(1, 9):
        b ^= belt_G((a + ki(i, 6)) & 0xffffffff, 5)
        c ^= belt_G((d + ki(i, 5)) & 0xffffffff, 21)
        a = (a - belt_G((b + ki(i, 4)) & 0xffffffff, 13)) & 0xffffffff
        e = belt_G((b + c + ki(i, 3)) & 0xffffffff, 21) ^ i
        b = (b + e) & 0xffffffff
        c = (c - e) & 0xffffffff
        d = (d + belt_G((c + ki(i, 2)) & 0xffffffff, 13)) & 0xffffffff
        b ^= belt_G((a + ki(i, 1)) & 0xffffffff, 21)
        c ^= belt_G((d + ki(i, 0)) & 0xffffffff, 5)
        a, b = b, a; c, d = d, c; b, c = c, b
    return b"".join(w.to_bytes(4, "little") for w in (b, d, a, c))

def khazad64_encrypt(pt: bytes, key: bytes) -> bytes:
    def theta(st):
        out = [0] * 8
        for j in range(8):
            acc = 0
            for i in range(8): acc ^= _gmul_11d(st[i], KHAZAD_H[i][j])
            out[j] = acc
        return out
    K2, K1 = list(key[:8]), list(key[8:16])
    rkeys = []
    for r in range(9):
        c_r = [KHAZAD_S[8*r + j] for j in range(8)]
        s = theta([KHAZAD_S[b] for b in K1])
        Kr = [s[j] ^ c_r[j] ^ K2[j] for j in range(8)]
        rkeys.append(Kr); K2, K1 = K1, Kr
    st = [pt[j] ^ rkeys[0][j] for j in range(8)]
    for r in range(1, 8):
        st = theta([KHAZAD_S[b] for b in st])
        st = [st[j] ^ rkeys[r][j] for j in range(8)]
    return bytes(KHAZAD_S[b] ^ rkeys[8][j] for j, b in enumerate(st))

def anubis128_encrypt(pt: bytes, key: bytes) -> bytes:
    def theta(st):
        out = [[0]*4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                acc = 0
                for k in range(4): acc ^= _gmul_11d(st[i][k], ANUBIS_H[k][j])
                out[i][j] = acc
        return out
    def tau(st): return [[st[j][i] for j in range(4)] for i in range(4)]
    def pi(st): return [[st[(i - j) % 4][j] for j in range(4)] for i in range(4)]
    def omega(st):
        alphas = [1, 2, 6, 8]
        out = [[0]*4 for _ in range(4)]
        for j in range(4):
            for c in range(4):
                acc = 0
                for k in range(3, -1, -1): acc = _gmul_11d(acc, alphas[c]) ^ KHAZAD_S[st[k][j]]
                out[j][c] = acc
        return out
    kappa = [[key[4*i + j] for j in range(4)] for i in range(4)]
    rkeys = []
    for r in range(13):
        rkeys.append(omega(kappa))
        if r == 12: break
        t = theta(pi([[KHAZAD_S[kappa[i][j]] for j in range(4)] for i in range(4)]))
        for j in range(4): t[0][j] ^= KHAZAD_S[4*r + j]
        kappa = t
    st = [[pt[4*i + j] ^ rkeys[0][i][j] for j in range(4)] for i in range(4)]
    for r in range(1, 12):
        st = theta(tau([[KHAZAD_S[st[i][j]] for j in range(4)] for i in range(4)]))
        st = [[st[i][j] ^ rkeys[r][i][j] for j in range(4)] for i in range(4)]
    st = tau([[KHAZAD_S[st[i][j]] for j in range(4)] for i in range(4)])
    return bytes(st[i][j] ^ rkeys[12][i][j] for i in range(4) for j in range(4))

def skipjack_encrypt(pt: bytes, key: bytes) -> bytes:
    w1, w2, w3, w4 = [int.from_bytes(pt[2*i:2*i+2], "big") for i in range(4)]
    kp = 0
    def G(w):
        nonlocal kp
        g1, g2 = (w >> 8) & 0xff, w & 0xff
        g3 = SKIPJACK_F[g2 ^ key[kp % 10]] ^ g1; kp += 1
        g4 = SKIPJACK_F[g3 ^ key[kp % 10]] ^ g2; kp += 1
        g5 = SKIPJACK_F[g4 ^ key[kp % 10]] ^ g3; kp += 1
        g6 = SKIPJACK_F[g5 ^ key[kp % 10]] ^ g4; kp += 1
        return (g5 << 8) | g6
    for rnd in range(1, 33):
        gw1 = G(w1)
        if rnd <= 8 or (17 <= rnd <= 24):
            w1, w2, w3, w4 = gw1 ^ w4 ^ rnd, gw1, w2, w3
        else:
            w1, w2, w3, w4 = w4, gw1, w1 ^ w2 ^ rnd, w3
    return b"".join(w.to_bytes(2, "big") for w in (w1, w2, w3, w4))

def idea_mul(a: int, b: int) -> int:
    aa = 65536 if a == 0 else a
    bb = 65536 if b == 0 else b
    r = (aa * bb) % 65537
    return 0 if r == 65536 else r

def idea_encrypt(pt: bytes, key: bytes) -> bytes:
    ek = [int.from_bytes(key[2*i:2*i+2], "big") for i in range(8)]
    for i in range(8, 52):
        j = (i - i % 8) - 8
        ek.append(((ek[j + (i + 1) % 8] << 9) | (ek[j + (i + 2) % 8] >> 7)) & 0xffff)
    x1, x2, x3, x4 = [int.from_bytes(pt[2*i:2*i+2], "big") for i in range(4)]
    k = 0
    for _ in range(8):
        x1 = idea_mul(x1, ek[k]); k += 1
        x2 = (x2 + ek[k]) & 0xffff; k += 1
        x3 = (x3 + ek[k]) & 0xffff; k += 1
        x4 = idea_mul(x4, ek[k]); k += 1
        t2 = idea_mul(x1 ^ x3, ek[k]); k += 1
        t1 = idea_mul((t2 + (x2 ^ x4)) & 0xffff, ek[k]); k += 1
        t2 = (t1 + t2) & 0xffff
        x1 ^= t1; x4 ^= t2; t2 ^= x2; x2 = x3 ^ t1; x3 = t2
    y1 = idea_mul(x1, ek[48]); y2 = (x3 + ek[49]) & 0xffff
    y3 = (x2 + ek[50]) & 0xffff; y4 = idea_mul(x4, ek[51])
    return b"".join(w.to_bytes(2, "big") for w in (y1, y2, y3, y4))

# ---- SLP Parser, Structural Auditor & Bitsliced Evaluator ----
def parse_and_audit_slp(path: Path) -> dict:
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    txt = raw.decode("utf-8")
    n_in = n_out = None
    in_slp = False
    raw_gates = []
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("Inputs:"):
            m = re.match(r"Inputs:\s*x1:x(\d+)$", s)
            assert m, f"Bad Inputs line in {path.name}: {s}"
            n_in = int(m.group(1))
        elif s.startswith("Outputs:"):
            m = re.match(r"Outputs:\s*y1:y(\d+)$", s)
            assert m, f"Bad Outputs line in {path.name}: {s}"
            n_out = int(m.group(1))
        elif s == "begin SLP":
            in_slp = True
        elif s == "end SLP":
            in_slp = False
        elif in_slp and s:
            parts = s.split()
            assert len(parts) == 4, f"Malformed gate in {path.name}: {s}"
            raw_gates.append(tuple(parts))

    assert n_in is not None and n_out is not None
    w2id = {f"x{i+1}": i for i in range(n_in)}
    gates = []
    gd = [0] * n_in
    ad = [0] * n_in
    n_and = n_xor = n_xnor = 0
    for op, out_s, a_s, b_s in raw_gates:
        assert op in ("AND", "XOR", "XNOR"), f"Forbidden op {op} in {path.name}"
        assert out_s not in w2id, f"Non-SSA redefinition of {out_s} in {path.name}"
        assert a_s in w2id and b_s in w2id, f"Undefined input ({a_s}, {b_s}) in {path.name}"
        a_id, b_id = w2id[a_s], w2id[b_s]
        nid = len(w2id)
        w2id[out_s] = nid
        gates.append((op, a_id, b_id))
        gd.append(max(gd[a_id], gd[b_id]) + 1)
        if op == "AND":
            n_and += 1; ad.append(max(ad[a_id], ad[b_id]) + 1)
        elif op == "XOR":
            n_xor += 1; ad.append(max(ad[a_id], ad[b_id]))
        else:
            n_xnor += 1; ad.append(max(ad[a_id], ad[b_id]))

    out_ids = [w2id[f"y{i+1}"] for i in range(n_out)]
    # Exact dead-gate and unused-input check
    live = set(out_ids)
    stack = [o for o in out_ids if o >= n_in]
    while stack:
        wid = stack.pop()
        _, a, b = gates[wid - n_in]
        for dep in (a, b):
            if dep not in live:
                live.add(dep)
                if dep >= n_in: stack.append(dep)
    assert len(live) == n_in + len(gates), f"Dead gates or unused inputs in {path.name}: live={len(live)} total={n_in+len(gates)}"

    return {
        "sha256": sha, "n_in": n_in, "n_out": n_out, "gates": gates, "out_ids": out_ids,
        "n_gates": len(gates), "n_and": n_and, "n_xor": n_xor, "n_xnor": n_xnor, "n_not": 0,
        "ad": max(ad[o] for o in out_ids), "gd": max(gd[o] for o in out_ids),
    }

def eval_slp(circ: dict, in_vecs: List[int], mask: int, mutate_last: bool = False) -> List[int]:
    n_in = circ["n_in"]
    gates = circ["gates"]
    vals = list(in_vecs) + [0] * len(gates)
    last_idx = len(gates) - 1
    for idx, (op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XOR" if op == "AND" else ("AND" if op == "XOR" else "XOR")
        if op == "AND":
            vals[n_in + idx] = vals[a] & vals[b]
        elif op == "XOR":
            vals[n_in + idx] = vals[a] ^ vals[b]
        else:
            vals[n_in + idx] = vals[a] ^ vals[b] ^ mask
    return [vals[o] for o in circ["out_ids"]]

def pack_bytes(blist: List[bytes]) -> List[int]:
    nb = len(blist[0])
    vecs = [0] * (nb * 8)
    for idx, b in enumerate(blist):
        bit = 1 << idx
        for bi, val in enumerate(b):
            for k in range(8):
                if (val >> k) & 1: vecs[8*bi + k] |= bit
    return vecs

def unpack_bytes(ovecs: List[int], n: int) -> List[bytes]:
    nb = len(ovecs) // 8
    out = []
    for idx in range(n):
        arr = bytearray(nb)
        for bi in range(nb):
            v = 0
            for k in range(8):
                if (ovecs[8*bi + k] >> idx) & 1: v |= 1 << k
            arr[bi] = v
        out.append(bytes(arr))
    return out

def pack_ints(vals: List[int], w: int) -> List[int]:
    vecs = [0] * w
    for idx, v in enumerate(vals):
        bit = 1 << idx
        for k in range(w):
            if (v >> k) & 1: vecs[k] |= bit
    return vecs

def unpack_ints(ovecs: List[int], n: int) -> List[int]:
    res = [0] * n
    for k, vec in enumerate(ovecs):
        for idx in range(n):
            if (vec >> idx) & 1: res[idx] |= 1 << k
    return res

def verify_functional(gadget: str, circ: dict, rng: random.Random, mutate_last: bool = False) -> str:
    if gadget == "streebog_l_64x64":
        vals = [0, 1, 1 << 63, (1 << 64) - 1] + [1 << i for i in range(64)] + [rng.getrandbits(64) for _ in range(128)]
        outs = unpack_ints(eval_slp(circ, pack_ints(vals, 64), (1 << len(vals)) - 1, mutate_last), len(vals))
        for v, got in zip(vals, outs):
            if got != streebog_L64(v): raise AssertionError("streebog_l_64x64 mismatch")
        return f"64 basis + corners + 128 random ({len(vals)} total)"
    elif gadget == "streebog_add512":
        pairs = [(0, 0), ((1<<512)-1, 1), ((1<<512)-1, (1<<512)-1)] + [(rng.getrandbits(512), rng.getrandbits(512)) for _ in range(128)]
        iv = pack_ints([p[0] for p in pairs], 512) + pack_ints([p[1] for p in pairs], 512)
        outs = unpack_ints(eval_slp(circ, iv, (1 << len(pairs)) - 1, mutate_last), len(pairs))
        for (a, b), got in zip(pairs, outs):
            if got != ((a + b) & ((1 << 512) - 1)): raise AssertionError("streebog_add512 mismatch")
        return f"Corners + 128 random ({len(pairs)} total)"
    elif gadget == "streebog_g_compress":
        M1 = bytes.fromhex("323130393837363534333231303938373635343332313039383736353433323130393837363534333231303938373635343332313039383736353433323130")
        m1_pad = b"\x01" + M1
        h0_512 = bytes(64)
        h1_512 = streebog_g(bytes(64), h0_512, m1_pad)
        h2_512 = streebog_g(bytes(64), h1_512, (len(M1) * 8).to_bytes(64, "big"))
        h3_512 = streebog_g(bytes(64), h2_512, m1_pad)
        assert h3_512.hex() == "486f64c1917879417fef082b3381a4e211c324f074654c38823a7b76f830ad00fa1fbae42b1285c0352f227524bc9ab16254288dd6863dccd5b9f54a1ad0541b"
        cases = [
            (bytes(64), h0_512, m1_pad),
            (bytes(64), h1_512, (len(M1) * 8).to_bytes(64, "big")),
            (bytes(64), h2_512, m1_pad),
            (bytes(64), bytes([1]*64), m1_pad),
        ] + [(rng.randbytes(64), rng.randbytes(64), rng.randbytes(64)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([N + h + m for N, h, m in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for (N, h, m), got in zip(cases, outs):
            if got != streebog_g(N, h, m): raise AssertionError("streebog_g_compress mismatch")
        return f"RFC 6986 M1 (512/256) KATs + 128 random ({len(cases)} total)"
    elif gadget == "belt_sbox_h":
        outs = unpack_ints(eval_slp(circ, pack_ints(list(range(256)), 8), (1 << 256) - 1, mutate_last), 256)
        if outs != BELT_H: raise AssertionError("belt_sbox_h mismatch")
        return "EXHAUSTIVE 256/256"
    elif gadget == "belt256_enc":
        kats = [
            (bytes.fromhex("B194BAC80A08F53B366D008E584A5DE4"), bytes.fromhex("E9DEE72C8F0C0FA62DDB49F46F73964706075316ED247A3739CBA38303A98BF6"), "69CCA1C93557C9E3D66BC3E0FA88FA6E"),
            (bytes.fromhex("0DC5300600CAB840B38448E5E993F421"), bytes.fromhex("92BD9B1CE5D141015445FBC95E4D0EF2682080AA227D642F2687F93490405511"), "E12BDC1AE28257EC703FCCF095EE8DF1"),
        ]
        cases = [(p, k) for p, k, _ in kats] + [(rng.randbytes(16), rng.randbytes(32)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([p + k for p, k in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for idx, ((p, k), got) in enumerate(zip(cases, outs)):
            exp = belt256_encrypt(p, k)
            if idx < len(kats): assert exp.hex().upper() == kats[idx][2]
            if got != exp: raise AssertionError("belt256_enc mismatch")
        return "STB 34.101.31 Table A.1/A.2 KATs + 128 random"
    elif gadget == "khazad_anubis_sbox":
        outs = unpack_ints(eval_slp(circ, pack_ints(list(range(256)), 8), (1 << 256) - 1, mutate_last), 256)
        if outs != KHAZAD_S: raise AssertionError("khazad_anubis_sbox mismatch")
        return "EXHAUSTIVE 256/256"
    elif gadget == "khazad64_enc":
        kats = [
            (bytes.fromhex("0000000000000000"), bytes.fromhex("80000000000000000000000000000000"), "49A4CE32AC190E3F"),
            (bytes.fromhex("0000000000000000"), bytes.fromhex("00000000000000000000000000000001"), "645D773E40ABDD53"),
            (bytes.fromhex("8000000000000000"), bytes.fromhex("00000000000000000000000000000000"), "9E399864F78ECA02"),
            (bytes.fromhex("0000000000000001"), bytes.fromhex("00000000000000000000000000000000"), "A9DF3D2C64D3EA28"),
        ]
        cases = [(p, k) for p, k, _ in kats] + [(rng.randbytes(8), rng.randbytes(16)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([p + k for p, k in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for idx, ((p, k), got) in enumerate(zip(cases, outs)):
            exp = khazad64_encrypt(p, k)
            if idx < len(kats): assert exp.hex().upper() == kats[idx][2]
            if got != exp: raise AssertionError("khazad64_enc mismatch")
        return "4 NESSIE Finalist KATs + 128 random"
    elif gadget == "anubis128_enc":
        kats = [
            (bytes.fromhex("00000000000000000000000000000000"), bytes.fromhex("80000000000000000000000000000000"), "B835BDC334829D8371BFA371E4B3C4FD"),
            (bytes.fromhex("00000000000000000000000000000000"), bytes.fromhex("00000000000000000000000000000001"), "E6141EAFEBE0593C48E1CDF21BBAA189"),
        ]
        cases = [(p, k) for p, k, _ in kats] + [(rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([p + k for p, k in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for idx, ((p, k), got) in enumerate(zip(cases, outs)):
            exp = anubis128_encrypt(p, k)
            if idx < len(kats): assert exp.hex().upper() == kats[idx][2]
            if got != exp: raise AssertionError("anubis128_enc mismatch")
        return "2 Tweaked NESSIE KATs + 128 random"
    elif gadget == "skipjack_sbox_f":
        outs = unpack_ints(eval_slp(circ, pack_ints(list(range(256)), 8), (1 << 256) - 1, mutate_last), 256)
        if outs != SKIPJACK_F: raise AssertionError("skipjack_sbox_f mismatch")
        return "EXHAUSTIVE 256/256"
    elif gadget == "skipjack64_enc":
        kats = [(bytes.fromhex("33221100ddccbbaa"), bytes.fromhex("00998877665544332211"), "2587CAE27A12D300")]
        cases = [(p, k) for p, k, _ in kats] + [(rng.randbytes(8), rng.randbytes(10)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([p + k for p, k in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for idx, ((p, k), got) in enumerate(zip(cases, outs)):
            exp = skipjack_encrypt(p, k)
            if idx < len(kats): assert exp.hex().upper() == kats[idx][2]
            if got != exp: raise AssertionError("skipjack64_enc mismatch")
        return "Official NSA/NIST KAT + 128 random"
    elif gadget == "idea_mulmod65537":
        corners = [0, 1, 2, 3, 255, 256, 32767, 32768, 65534, 65535]
        pairs = [(a, b) for a in corners for b in corners] + [(rng.randrange(65536), rng.randrange(65536)) for _ in range(2048)]
        iv = pack_ints([p[0] for p in pairs], 16) + pack_ints([p[1] for p in pairs], 16)
        outs = unpack_ints(eval_slp(circ, iv, (1 << len(pairs)) - 1, mutate_last), len(pairs))
        for (a, b), got in zip(pairs, outs):
            if got != idea_mul(a, b): raise AssertionError("idea_mulmod65537 mismatch")
        return f"100 corners + 2,048 random ({len(pairs)} total)"
    elif gadget == "idea128_enc":
        kats = [
            (bytes.fromhex("0000000000000000"), bytes.fromhex("80000000000000000000000000000000"), "B1F5F7F87901370F"),
            (bytes.fromhex("0000000000000000"), bytes.fromhex("40000000000000000000000000000000"), "B3927DFFB6358626"),
            (bytes.fromhex("0000000000000000"), bytes.fromhex("20000000000000000000000000000000"), "E987E0029FB99785"),
            (bytes.fromhex("0000000000000000"), bytes.fromhex("10000000000000000000000000000000"), "754A03CE08DB7DAA"),
            (bytes.fromhex("0000000000000000"), bytes.fromhex("08000000000000000000000000000000"), "F015F9FB0CFC7E1C"),
        ]
        cases = [(p, k) for p, k, _ in kats] + [(rng.randbytes(8), rng.randbytes(16)) for _ in range(128)]
        outs = unpack_bytes(eval_slp(circ, pack_bytes([p + k for p, k in cases]), (1 << len(cases)) - 1, mutate_last), len(cases))
        for idx, ((p, k), got) in enumerate(zip(cases, outs)):
            exp = idea_encrypt(p, k)
            if idx < len(kats): assert exp.hex().upper() == kats[idx][2]
            if got != exp: raise AssertionError("idea128_enc mismatch")
        return "5 ISO/PGP KATs + 128 random"
    else:
        raise ValueError(f"Unknown gadget: {gadget}")

def main():
    root = Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx = json.loads((cdir / "index.json").read_text(encoding="utf-8"))
    entries = idx["circuits"]
    assert len(entries) == idx["total_circuits"]
    print(f"Verifying {len(entries)} zero-NOT {{AND, XOR, XNOR}} circuits in {cdir} ...")
    rng = random.Random(20261214)

    first_for_mutation = None
    for e in entries:
        fpath = cdir / e["file"]
        circ = parse_and_audit_slp(fpath)
        assert circ["sha256"] == e["sha256"], f"SHA mismatch on {e["file"]}"
        assert circ["n_in"] == e["inputs"] and circ["n_out"] == e["outputs"]
        assert circ["n_gates"] == e["gates"] and circ["n_and"] == e["and"]
        assert circ["n_xor"] == e["xor"] and circ["n_xnor"] == e["xnor"] and circ["n_not"] == 0
        assert circ["ad"] == e["ad"] and circ["gd"] == e["gd"]
        # Check filename agreement
        exp_suffix = f"_a{circ["n_and"]}_ad{circ["ad"]}_g{circ["n_gates"]}_gd{circ["gd"]}.slp"
        assert e["file"].endswith(exp_suffix), f"Filename metric mismatch: {e["file"]} vs {exp_suffix}"
        note = verify_functional(e["gadget"], circ, rng, mutate_last=False)
        print(f"  [PASS] {e["family"]:13s} | {e["file"]:58s} | {note}")
        if first_for_mutation is None and e["gadget"] == "belt_sbox_h":
            first_for_mutation = (e["gadget"], circ, e["file"])

    # Fail-closed last-gate mutation control
    assert first_for_mutation is not None
    g_name, g_circ, g_file = first_for_mutation
    try:
        verify_functional(g_name, g_circ, random.Random(1), mutate_last=True)
        print("FAIL: mutation control did NOT fail!")
        sys.exit(1)
    except AssertionError:
        print(f"  [PASS] Fail-closed mutation control on {g_file}: last-gate op flip triggered VERIFY FAIL as required.")

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED 100% (0 NOT, 0 dead gates, 0 unused inputs).")

if __name__ == "__main__":
    main()
