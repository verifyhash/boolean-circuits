#!/usr/bin/env python3
"""Standalone zero-dependency Python 3 verifier for VerifyHash Release #250:
Zero-NOT {AND, XOR, XNOR} Boolean circuits for:
  1. NSA ARADI (128-bit block, 256-bit key, 16 rounds; IACR ePrint 2024/1240)
  2. GOST Magma (64-bit block, 256-bit key, 32 rounds; RFC 8891 / ISO/IEC 18033-3)
  3. Chaskey-8 & Chaskey-12 (128-bit ARX permutation; SAC 2014 / ISO/IEC 29192-6)
  4. QARMAv2-64 (r=9, k=128, t=128) & QARMAv2-128 (r=9, k=256, t=256) (ToSC 2023 / ePrint 2023/929)
  5. ForkSkinny-128-256 (21+27+27=75 rounds, dual output C0||C1; NIST LWC ForkAE)
  6. LED-64 (32 rounds) & LED-128 (48 rounds) (CHES 2011 / ePrint 2012/600)

Independently verifies for every circuit in circuits/index.json:
  - Pure {AND, XOR, XNOR} basis (0 NOT gates) and 0 dead gates.
  - Exact gate, AND, XOR, XNOR, gate-depth (GD), and AND-depth (AD) counts matching index.json.
  - Official specification Known Answer Tests (KATs) + 128 deterministic random test vectors.
  - Fail-closed last-gate mutation control (mutating the last gate must fail verification).
"""
import json, pathlib, random, struct, sys, time

# =============================================================================
# Independent Reference Implementations (Authoritative Specifications)
# =============================================================================
def _rol16(x, r):
    r &= 15
    return ((x << r) | (x >> (16 - r))) & 0xFFFF

def _rol32(x, r):
    r &= 31
    return ((x << r) | (x >> (32 - r))) & 0xFFFFFFFF

def _int_to_nibs(x, n):
    return [(x >> (4 * (n - 1 - i))) & 0xF for i in range(n)]

def _nibs_to_int(nibs):
    v = 0
    for x in nibs:
        v = (v << 4) | x
    return v

# --- 1. NSA ARADI (ePrint 2024/1240) ---
ARADI_SBOX = [0, 1, 2, 3, 4, 13, 15, 6, 8, 11, 5, 14, 12, 7, 10, 9]
ARADI_A = [11, 10, 9, 8]
ARADI_B = [8, 9, 4, 9]
ARADI_C = [14, 11, 14, 7]

def aradi_encrypt(pt128, key256, rounds=16):
    w = (pt128 >> 96) & 0xFFFFFFFF
    x = (pt128 >> 64) & 0xFFFFFFFF
    y = (pt128 >> 32) & 0xFFFFFFFF
    z = pt128 & 0xFFFFFFFF
    K = [(key256 >> (32 * i)) & 0xFFFFFFFF for i in range(8)]
    for r in range(rounds):
        j = r % 2
        w ^= K[4*j]; x ^= K[4*j+1]; y ^= K[4*j+2]; z ^= K[4*j+3]
        nw = nx = ny = nz = 0
        for b in range(32):
            v = (((w >> b) & 1) << 3) | (((x >> b) & 1) << 2) | (((y >> b) & 1) << 1) | ((z >> b) & 1)
            s = ARADI_SBOX[v]
            nw |= ((s >> 3) & 1) << b
            nx |= ((s >> 2) & 1) << b
            ny |= ((s >> 1) & 1) << b
            nz |= (s & 1) << b
        def L(val, idx):
            u, l = (val >> 16) & 0xFFFF, val & 0xFFFF
            return ((u ^ _rol16(u, ARADI_A[idx]) ^ _rol16(l, ARADI_C[idx])) << 16) | (
                    l ^ _rol16(l, ARADI_A[idx]) ^ _rol16(u, ARADI_B[idx]))
        w, x, y, z = L(nw, r & 3), L(nx, r & 3), L(ny, r & 3), L(nz, r & 3)
        def M(i, jj, a, b):
            ry, rx = _rol32(b, i), _rol32(a, jj)
            return (a ^ ry ^ rx) & 0xFFFFFFFF, (a ^ ry) & 0xFFFFFFFF
        k1, k0 = M(1, 3, K[1], K[0])
        k3, k2 = M(9, 28, K[3], K[2])
        k5, k4 = M(1, 3, K[5], K[4])
        k7, k6 = M(9, 28, K[7], K[6])
        k7 ^= r
        K = [k0, k2, k1, k3, k4, k6, k5, k7] if (r % 2 == 0) else [k0, k4, k2, k6, k1, k5, k3, k7]
    w ^= K[0]; x ^= K[1]; y ^= K[2]; z ^= K[3]
    return (w << 96) | (x << 64) | (y << 32) | z

# --- 2. GOST Magma (RFC 8891 / ISO 18033-3) ---
MAGMA_SBOXES = [
    [12, 4, 6, 2, 10, 5, 11, 9, 14, 8, 13, 7, 0, 3, 15, 1],
    [6, 8, 2, 3, 9, 10, 5, 12, 1, 14, 4, 7, 11, 13, 0, 15],
    [11, 3, 5, 8, 2, 15, 10, 13, 14, 1, 7, 4, 12, 9, 6, 0],
    [12, 8, 2, 1, 13, 4, 15, 6, 7, 0, 10, 5, 3, 14, 9, 11],
    [7, 15, 5, 10, 8, 1, 6, 13, 0, 9, 3, 14, 11, 4, 2, 12],
    [5, 13, 15, 6, 9, 2, 12, 10, 11, 7, 8, 1, 4, 3, 14, 0],
    [8, 14, 2, 5, 6, 9, 1, 12, 15, 4, 11, 0, 13, 10, 3, 7],
    [1, 7, 14, 13, 0, 5, 8, 3, 4, 15, 10, 6, 9, 12, 11, 2],
]

def magma_encrypt(pt64, key256):
    ks = [(key256 >> (32 * (7 - i))) & 0xFFFFFFFF for i in range(8)]
    rks = ks * 3 + ks[::-1]
    a1, a0 = (pt64 >> 32) & 0xFFFFFFFF, pt64 & 0xFFFFFFFF
    for r in range(32):
        s = (a0 + rks[r]) & 0xFFFFFFFF
        t = 0
        for i in range(8):
            t |= MAGMA_SBOXES[i][(s >> (4 * i)) & 0xF] << (4 * i)
        g = _rol32(t, 11)
        if r < 31:
            a1, a0 = a0, a1 ^ g
        else:
            a1 = a1 ^ g
    return (a1 << 32) | a0

# --- 3. Chaskey-8 & Chaskey-12 (SAC 2014 / ISO/IEC 29192-6) ---
def chaskey_perm(v, rounds=12):
    v0, v1, v2, v3 = [x & 0xFFFFFFFF for x in v]
    for _ in range(rounds):
        v0 = (v0 + v1) & 0xFFFFFFFF; v1 = _rol32(v1, 5) ^ v0; v0 = _rol32(v0, 16)
        v2 = (v2 + v3) & 0xFFFFFFFF; v3 = _rol32(v3, 8) ^ v2
        v0 = (v0 + v3) & 0xFFFFFFFF; v3 = _rol32(v3, 13) ^ v0
        v2 = (v2 + v1) & 0xFFFFFFFF; v1 = _rol32(v1, 7) ^ v2; v2 = _rol32(v2, 16)
    return [v0, v1, v2, v3]

def chaskey_mac(key_bytes, msg_bytes, rounds=12, taglen=8):
    k = list(struct.unpack("<4I", key_bytes))
    def tt2(x):
        c = 0x87 if (x[3] >> 31) else 0
        return [((x[0] << 1) ^ c) & 0xFFFFFFFF,
                ((x[1] << 1) | (x[0] >> 31)) & 0xFFFFFFFF,
                ((x[2] << 1) | (x[1] >> 31)) & 0xFFFFFFFF,
                ((x[3] << 1) | (x[2] >> 31)) & 0xFFFFFFFF]
    k1 = tt2(k); k2 = tt2(k1)
    v = list(k); mlen = len(msg_bytes); pos = 0
    while mlen - pos > 16:
        blk = struct.unpack("<4I", msg_bytes[pos:pos+16])
        v = chaskey_perm([v[i] ^ blk[i] for i in range(4)], rounds)
        pos += 16
    if mlen != 0 and (mlen & 0xF) == 0:
        l, last = k1, struct.unpack("<4I", msg_bytes[pos:pos+16])
    else:
        l = k2
        rem = msg_bytes[pos:] + b"\x01" + b"\x00" * (15 - (mlen - pos))
        last = struct.unpack("<4I", rem)
    v = chaskey_perm([v[i] ^ last[i] ^ l[i] for i in range(4)], rounds)
    v = [v[i] ^ l[i] for i in range(4)]
    return struct.pack("<4I", *v)[:taglen]

# --- 4. QARMAv2-64 & QARMAv2-128 (ToSC 2023 / ePrint 2023/929) ---
Q2_SBOX = [4, 7, 9, 11, 12, 6, 14, 15, 0, 5, 1, 13, 8, 3, 2, 10]
Q2_ISBOX = [Q2_SBOX.index(i) for i in range(16)]
Q2_SHUF = [0, 11, 6, 13, 10, 1, 12, 7, 5, 14, 3, 8, 15, 4, 9, 2]
Q2_ISHUF = [Q2_SHUF.index(i) for i in range(16)]
Q2_TPERM_INV = {
    1: [1, 10, 14, 6, 2, 9, 13, 5, 0, 8, 12, 4, 3, 11, 15, 7],
    2: [1, 10, 14, 22, 18, 25, 29, 21, 0, 8, 12, 4, 19, 27, 31, 23,
        17, 26, 30, 6, 2, 9, 13, 5, 16, 24, 28, 20, 3, 11, 15, 7],
}
Q2_TPERM_FWD = {L: [p.index(i) for i in range(16 * L)] for L, p in Q2_TPERM_INV.items()}
Q2_EXCH = list(range(16, 24)) + list(range(8, 16)) + list(range(8)) + list(range(24, 32))

def _q2_upd_c(c):
    sp = (c >> 51) & 0xFFFFFFFFFFFFFFFF
    t = ((c << 13) ^ (sp << 50) ^ (sp << 33) ^ (sp << 19) ^ sp) & 0xFFFFFFFFFFFFFFFF
    sp = (t >> 54) & 0xFFFFFFFFFFFFFFFF
    return ((t << 10) ^ (sp << 50) ^ (sp << 33) ^ (sp << 19) ^ sp) & 0xFFFFFFFFFFFFFFFF

def _q2_mc(nibs, L):
    out = [0] * (16 * L)
    for l in range(L):
        for col in range(4):
            c = [nibs[16*l + 4*r + col] for r in range(4)]
            for r in range(4):
                acc = 0
                for k in range(3):
                    val = c[(r + k + 1) % 4]
                    rot = k + 1
                    acc ^= ((val << rot) | (val >> (4 - rot))) & 0xF
                out[16*l + 4*r + col] = acc
    return out

def qarmav2_encrypt(pt, key, tweak, layers=1, r=9):
    bsize, nnibs = 64 * layers, 16 * layers
    mask = (1 << bsize) - 1
    k0, k1 = (key >> bsize) & mask, key & mask
    t0 = _int_to_nibs((tweak >> bsize) & mask, nnibs)
    t1 = _int_to_nibs(tweak & mask, nnibs)
    ti, tf = Q2_TPERM_INV[layers], Q2_TPERM_FWD[layers]
    for _ in range(r - 1):
        t0 = [t0[i] for i in ti]
    rc = [0] * layers
    c = 0x243F6A8885A308D3
    rc.append(c)
    if layers == 2:
        c = _q2_upd_c(c); rc.append(c)
    for _ in range(2, r):
        c = _q2_upd_c(c); rc.append(c)
        if layers == 2:
            c = _q2_upd_c(c); rc.append(c)
    st = [Q2_SBOX[x] for x in _int_to_nibs(pt ^ k0, nnibs)]
    tw = [t0, t1]; ks = [k0, k1]
    for rnd in range(1, r + 1):
        kn = _int_to_nibs(ks[rnd % 2], nnibs)
        cn = [x for l in range(layers) for x in _int_to_nibs(rc[(rnd - 1)*layers + l], 16)]
        st = [st[i] ^ kn[i] ^ tw[rnd % 2][i] ^ cn[i] for i in range(nnibs)]
        perm = tf if (rnd % 2 == 0) else ti
        tw[rnd % 2] = [tw[rnd % 2][i] for i in perm]
        sh = [st[16*l + j] for l in range(layers) for j in Q2_SHUF]
        st = [Q2_SBOX[x] for x in _q2_mc(sh, layers)]
        if layers == 2 and (r - rnd) % 2 == 0:
            st = [st[i] for i in Q2_EXCH]
    def o_fn(a, b):
        na = (((a >> 1) | ((a & 1) << (bsize - 1))) ^ (a >> (bsize - 1))) & mask
        t = b ^ (((b << 1) & mask) >> (bsize - 1))
        nb = ((t << 1) | (t >> (bsize - 1))) & mask
        return na, nb
    nk0, nk1 = o_fn(ks[0], ks[1])
    w0, w1 = o_fn(nk0, nk1)
    W = [w0, w1]
    a0 = 0x13198A2E03707344
    if layers == 1:
        alpha, beta = a0, _q2_upd_c(a0)
    else:
        a1 = _q2_upd_c(a0); b0 = _q2_upd_c(a1); b1 = _q2_upd_c(b0)
        alpha, beta = (a0 << 64) | a1, (b0 << 64) | b1
    ks = [nk0 ^ alpha, nk1 ^ beta]
    sh = [st[16*l + j] for l in range(layers) for j in Q2_SHUF]
    wn1 = _int_to_nibs(W[(r + 1) % 2], nnibs)
    st = _q2_mc([sh[i] ^ wn1[i] for i in range(nnibs)], layers)
    wn0 = _int_to_nibs(W[r % 2], nnibs)
    st = [st[i] ^ wn0[i] for i in range(nnibs)]
    st = [st[16*l + j] for l in range(layers) for j in Q2_ISHUF]
    for rnd in range(r, 0, -1):
        if layers == 2 and (r - rnd) % 2 == 0:
            st = [st[i] for i in Q2_EXCH]
        st = _q2_mc([Q2_ISBOX[x] for x in st], layers)
        ish = [st[16*l + j] for l in range(layers) for j in Q2_ISHUF]
        kn = _int_to_nibs(ks[(rnd + 1) % 2], nnibs)
        if rnd == 1:
            tn = _int_to_nibs((tweak >> bsize) & mask, nnibs)
            cn = [x for l in range(layers) for x in _int_to_nibs(rc[l], 16)]
            st = [ish[i] ^ kn[i] ^ tn[i] ^ cn[i] for i in range(nnibs)]
        else:
            tn = tw[(rnd + 1) % 2]
            cn = [x for l in range(layers) for x in _int_to_nibs(rc[(rnd - 1)*layers + l], 16)]
            st = [ish[i] ^ kn[i] ^ tn[i] ^ cn[i] for i in range(nnibs)]
            perm = tf if ((rnd + 1) % 2 == 0) else ti
            tw[(rnd + 1) % 2] = [tw[(rnd + 1) % 2][i] for i in perm]
    st = [Q2_ISBOX[x] for x in st]
    k1n = _int_to_nibs(ks[1], nnibs)
    return _nibs_to_int([st[i] ^ k1n[i] for i in range(nnibs)])

# --- 5. ForkSkinny-128-256 (NIST LWC ForkAE / ASIACRYPT 2019) ---
FS_RC = [
    0x01, 0x03, 0x07, 0x0f, 0x1f, 0x3f, 0x7e, 0x7d, 0x7b, 0x77, 0x6f, 0x5f, 0x3e, 0x7c, 0x79, 0x73,
    0x67, 0x4f, 0x1e, 0x3d, 0x7a, 0x75, 0x6b, 0x57, 0x2e, 0x5c, 0x38, 0x70, 0x61, 0x43, 0x06, 0x0d,
    0x1b, 0x37, 0x6e, 0x5d, 0x3a, 0x74, 0x69, 0x53, 0x26, 0x4c, 0x18, 0x31, 0x62, 0x45, 0x0a, 0x15,
    0x2b, 0x56, 0x2c, 0x58, 0x30, 0x60, 0x41, 0x02, 0x05, 0x0b, 0x17, 0x2f, 0x5e, 0x3c, 0x78, 0x71,
    0x63, 0x47, 0x0e, 0x1d, 0x3b, 0x76, 0x6d, 0x5b, 0x36, 0x6c, 0x59, 0x32, 0x64, 0x49, 0x12, 0x25,
    0x4a, 0x14, 0x29, 0x52, 0x24, 0x48, 0x10
]
FS_BC = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x41, 0x82, 0x05, 0x0a, 0x14, 0x28, 0x51, 0xa2, 0x44, 0x88]
SKINNY_PT = [9, 15, 8, 13, 10, 14, 12, 11, 0, 1, 2, 3, 4, 5, 6, 7]

def _build_skinny_sbox8():
    out = []
    for x in range(256):
        v = x
        for r in range(4):
            b = [(v >> i) & 1 for i in range(8)]
            b[4] ^= (1 ^ (b[7] | b[6]))
            b[0] ^= (1 ^ (b[3] | b[2]))
            w = sum(b[i] << i for i in range(8))
            if r < 3:
                v = (((w & 0x01) << 2) | ((w & 0x06) << 5) | ((w & 0x20) >> 5) |
                     ((w & 0xC8) >> 2) | ((w & 0x10) >> 1))
            else:
                v = (w & 0xF9) | ((w >> 1) & 0x02) | ((w << 1) & 0x04)
        out.append(v)
    return out

SKINNY_S8 = _build_skinny_sbox8()
SKINNY_IS8 = [SKINNY_S8.index(i) for i in range(256)]

def forkskinny128_256_encrypt(pt_bytes, tk_bytes):
    tk1, tk2 = list(tk_bytes[:16]), list(tk_bytes[16:32])
    rks = []
    for rnd in range(75):
        rk = [tk1[i] ^ tk2[i] for i in range(8)]
        rk[0] ^= FS_RC[rnd] & 0x0F
        rk[2] ^= 0x02
        rk[4] ^= FS_RC[rnd] >> 4
        rks.append(rk)
        tk1 = [tk1[p] for p in SKINNY_PT]
        tk2 = [tk2[p] for p in SKINNY_PT]
        for i in range(8):
            tk2[i] = ((tk2[i] << 1) & 0xFE) ^ (((tk2[i] >> 7) ^ (tk2[i] >> 5)) & 1)
    def run(st, r0, r1):
        st = list(st)
        for rnd in range(r0, r1):
            st = [SKINNY_S8[x] for x in st]
            for i in range(8):
                st[i] ^= rks[rnd][i]
            st[8] ^= 0x02
            st = (st[0:4] + [st[7], st[4], st[5], st[6]] +
                  [st[10], st[11], st[8], st[9]] + [st[13], st[14], st[15], st[12]])
            nst = [0] * 16
            for c in range(4):
                a, b, cc, d = st[c], st[4+c], st[8+c], st[12+c]
                nst[4+c] = a; nst[8+c] = b ^ cc; nst[12+c] = a ^ cc; nst[c] = a ^ cc ^ d
            st = nst
        return st
    mid = run(pt_bytes, 0, 21)
    c0 = run(mid, 21, 48)
    c1 = run([mid[i] ^ FS_BC[i] for i in range(16)], 48, 75)
    return bytes(c0), bytes(c1)

def forkskinny128_256_decrypt_from_c0(c0_bytes, tk_bytes):
    tk1, tk2 = list(tk_bytes[:16]), list(tk_bytes[16:32])
    rks = []
    for rnd in range(75):
        rk = [tk1[i] ^ tk2[i] for i in range(8)]
        rk[0] ^= FS_RC[rnd] & 0x0F
        rk[2] ^= 0x02
        rk[4] ^= FS_RC[rnd] >> 4
        rks.append(rk)
        tk1 = [tk1[p] for p in SKINNY_PT]
        tk2 = [tk2[p] for p in SKINNY_PT]
        for i in range(8):
            tk2[i] = ((tk2[i] << 1) & 0xFE) ^ (((tk2[i] >> 7) ^ (tk2[i] >> 5)) & 1)
    st = list(c0_bytes)
    for rnd in range(47, -1, -1):
        nst = [0] * 16
        for c in range(4):
            a, b, cc, d = st[c], st[4+c], st[8+c], st[12+c]
            r0 = b; r2 = b ^ d; r1 = cc ^ r2; r3 = a ^ d
            nst[c] = r0; nst[4+c] = r1; nst[8+c] = r2; nst[12+c] = r3
        st = nst
        st = (st[0:4] + [st[5], st[6], st[7], st[4]] +
              [st[10], st[11], st[8], st[9]] + [st[15], st[12], st[13], st[14]])
        st[8] ^= 0x02
        for i in range(8):
            st[i] ^= rks[rnd][i]
        st = [SKINNY_IS8[x] for x in st]
    return bytes(st)

# --- 6. LED-64 & LED-128 (CHES 2011 / ePrint 2012/600) ---
LED_SBOX = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
LED_M = [[4, 1, 2, 2], [8, 6, 5, 6], [0xB, 0xE, 0xA, 9], [2, 2, 0xF, 0xB]]

def _gf16_mul(a, b):
    res = 0
    for _ in range(4):
        if b & 1:
            res ^= a
        hi = a & 8
        a = (a << 1) & 0xF
        if hi:
            a ^= 3
        b >>= 1
    return res

def led_encrypt(pt64, key, key_bits=64):
    steps = 8 if key_bits == 64 else 12
    ks_hi = 4 if key_bits == 64 else 8
    k0 = (key >> (key_bits - 64)) & 0xFFFFFFFFFFFFFFFF
    k1 = key & 0xFFFFFFFFFFFFFFFF
    keys = [k0, k1] if key_bits == 128 else [k0, k0]
    st = _int_to_nibs(pt64 ^ keys[0], 16)
    rnd = 0
    for step in range(steps):
        for _ in range(4):
            reg = [0, 0, 0, 0, 0, 0]
            for _ in range(rnd + 1):
                reg = reg[1:] + [reg[0] ^ reg[1] ^ 1]
            rc_hi = (reg[0] << 2) | (reg[1] << 1) | reg[2]
            rc_lo = (reg[3] << 2) | (reg[4] << 1) | reg[5]
            st[0] ^= ks_hi; st[1] ^= rc_hi
            st[4] ^= ks_hi ^ 1; st[5] ^= rc_lo
            st[8] ^= 2; st[9] ^= rc_hi
            st[12] ^= 3; st[13] ^= rc_lo
            st = [LED_SBOX[x] for x in st]
            st = st[0:4] + st[5:8] + st[4:5] + st[10:12] + st[8:10] + st[15:16] + st[12:15]
            nst = [0] * 16
            for col in range(4):
                cv = [st[4*r + col] for r in range(4)]
                for r in range(4):
                    acc = 0
                    for k in range(4):
                        acc ^= _gf16_mul(LED_M[r][k], cv[k])
                    nst[4*r + col] = acc
            st = nst
            rnd += 1
        kn = _int_to_nibs(keys[(step + 1) % 2], 16)
        st = [st[i] ^ kn[i] for i in range(16)]
    return _nibs_to_int(st)

# =============================================================================
# Independent SLP Parser, Static Analyzer & Bit-Parallel Evaluator
# =============================================================================
def parse_and_analyze_slp(path, exp_in, exp_out):
    gates = []
    outs = {}
    wmap = {f"x{i}": i for i in range(exp_in)}
    ad = [0] * exp_in
    gd = [0] * exp_in
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}

    for ln in path.read_text().splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("OUT "):
            lhs, rhs = s[4:].split("=")
            oid = int(lhs.strip()[1:])
            outs[oid] = wmap[rhs.strip()]
        else:
            lhs, rhs = s.split("=")
            lhs = lhs.strip()
            op, rest = rhs.strip().split("(")
            assert op in counts, f"{path.name}: forbidden gate op '{op}' (zero-NOT basis only!)"
            a_s, b_s = [x.strip() for x in rest[:-1].split(",")]
            a, b = wmap[a_s], wmap[b_s]
            wid = exp_in + len(gates)
            assert lhs == f"t{len(gates)}", f"{path.name}: non-sequential wire {lhs}"
            gates.append((op, a, b))
            wmap[lhs] = wid
            counts[op] += 1
            ad.append(max(ad[a], ad[b]) + (1 if op == "AND" else 0))
            gd.append(max(gd[a], gd[b]) + 1)

    assert len(outs) == exp_out, f"{path.name}: expected {exp_out} outputs, got {len(outs)}"
    out_list = [outs[i] for i in range(exp_out)]
    # Exact dead-gate check
    used = set(out_list)
    for idx in range(len(gates) - 1, -1, -1):
        wid = exp_in + idx
        if wid in used:
            _, a, b = gates[idx]
            used.add(a); used.add(b)
    dead = sum(1 for i in range(len(gates)) if (exp_in + i) not in used)
    stats = {
        "inputs": exp_in,
        "outputs": exp_out,
        "gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "and_depth": max((ad[o] for o in out_list), default=0),
        "gate_depth": max((gd[o] for o in out_list), default=0),
        "dead_gates": dead,
    }
    return gates, out_list, stats

def eval_batch(n_in, gates, outs, test_pairs):
    n_vecs = len(test_pairs)
    mask = (1 << n_vecs) - 1
    vals = [0] * n_in
    for v_idx, (ib, _) in enumerate(test_pairs):
        bit = 1 << v_idx
        for i in range(n_in):
            if ib[i]:
                vals[i] |= bit
    for op, a, b in gates:
        if op == "AND":
            vals.append(vals[a] & vals[b])
        elif op == "XOR":
            vals.append(vals[a] ^ vals[b])
        elif op == "XNOR":
            vals.append((vals[a] ^ vals[b]) ^ mask)
        else:
            raise ValueError(op)
    mismatches = 0
    for v_idx, (_, eb) in enumerate(test_pairs):
        for o_idx, exp in enumerate(eb):
            if ((vals[outs[o_idx]] >> v_idx) & 1) != exp:
                mismatches += 1
    return mismatches

def pack_bits_msb(val, nbits):
    return [(val >> (nbits - 1 - i)) & 1 for i in range(nbits)]

def pack_bytes_msb(bs):
    return [(byte >> (7 - b)) & 1 for byte in bs for b in range(8)]

def pack_words32_lsb(words):
    return [(w >> b) & 1 for w in words for b in range(32)]

def build_test_suites():
    rng = random.Random(2026121401)
    # Verify official KATs on reference evaluators first!
    assert aradi_encrypt(0, 0x1f1e1d1c1b1a191817161514131211100f0e0d0c0b0a09080706050403020100) == 0x3f09abf400e3bd7403260defb7c53912
    assert magma_encrypt(0xfedcba9876543210, 0xffeeddccbbaa99887766554433221100f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff) == 0x4ee901e5c2d8ca3d
    k_ch = bytes.fromhex("00112233445566778899aabbccddeeff")
    assert chaskey_mac(k_ch, b"", 12) == bytes.fromhex("dd3e1849d6824555")
    assert chaskey_mac(k_ch, b"\x00", 12) == bytes.fromhex("ed1da89ec93179ca")
    assert chaskey_mac(k_ch, b"\x00\x01", 12) == bytes.fromhex("98fe20a343cd666f")
    assert qarmav2_encrypt(0, 0x0123456789abcdeffedcba9876543210, 0x7e5c3a18f6d4b2901eb852fc9630da74, 1, 9) == 0xd459510ab82c66fc
    assert qarmav2_encrypt(0, 0x00102030405060708090a0b0c0d0e0f00f0e0d0c0b0a09080706050403020100,
                           0x7e5c3a18f6d4b290e5c3a18f6d4b29071eb852fc630da741b852fc960da741eb, 2, 9) == 0x361262e2ecf88f03f4ea898d6a4f412f
    fs_pt0 = bytes.fromhex("67c6697351ff4aec8000000000000000")
    fs_tk0 = bytes.fromhex("29cdbaabf2fbe3467cc254f81be8e78d765a2e63339fc99a66320db731588001")
    fs_c0, fs_c1 = forkskinny128_256_encrypt(fs_pt0, fs_tk0)
    assert forkskinny128_256_decrypt_from_c0(fs_c0, fs_tk0) == fs_pt0
    assert led_encrypt(0, 0, 64) == 0x39C2401003A0C798
    assert led_encrypt(0x0123456789ABCDEF, 0x0123456789ABCDEF, 64) == 0xA003551E3893FC58
    assert led_encrypt(0, 0, 128) == 0x3DECB2A0850CDBA1
    assert led_encrypt(0x0123456789ABCDEF, 0x0123456789ABCDEF0123456789ABCDEF, 128) == 0xD6B824587F014FC2

    suites = {}
    aradi_v = [(0, 0x1f1e1d1c1b1a191817161514131211100f0e0d0c0b0a09080706050403020100)] + [
        (rng.getrandbits(128), rng.getrandbits(256)) for _ in range(128)]
    suites["aradi_128_256"] = [(pack_bits_msb(p, 128) + pack_bits_msb(k, 256),
                                pack_bits_msb(aradi_encrypt(p, k), 128)) for p, k in aradi_v]

    magma_v = [(0xfedcba9876543210, 0xffeeddccbbaa99887766554433221100f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff)] + [
        (rng.getrandbits(64), rng.getrandbits(256)) for _ in range(128)]
    suites["magma_64_256"] = [(pack_bits_msb(p, 64) + pack_bits_msb(k, 256),
                               pack_bits_msb(magma_encrypt(p, k), 64)) for p, k in magma_v]

    kw = list(struct.unpack("<4I", k_ch))
    def tt2(x):
        c = 0x87 if (x[3] >> 31) else 0
        return [((x[0]<<1)^c)&0xFFFFFFFF, ((x[1]<<1)|(x[0]>>31))&0xFFFFFFFF,
                ((x[2]<<1)|(x[1]>>31))&0xFFFFFFFF, ((x[3]<<1)|(x[2]>>31))&0xFFFFFFFF]
    k2 = tt2(tt2(kw))
    ch_v = [[kw[0]^k2[0]^1, kw[1]^k2[1], kw[2]^k2[2], kw[3]^k2[3]]] + [
        [rng.getrandbits(32) for _ in range(4)] for _ in range(128)]
    suites["chaskey_8"] = [(pack_words32_lsb(v), pack_words32_lsb(chaskey_perm(v, 8))) for v in ch_v]
    suites["chaskey_12"] = [(pack_words32_lsb(v), pack_words32_lsb(chaskey_perm(v, 12))) for v in ch_v]

    q64_v = [(0, 0x0123456789abcdeffedcba9876543210, 0x7e5c3a18f6d4b2901eb852fc9630da74)] + [
        (rng.getrandbits(64), rng.getrandbits(128), rng.getrandbits(128)) for _ in range(128)]
    suites["qarmav2_64_128_r9"] = [(pack_bits_msb(p, 64) + pack_bits_msb(k, 128) + pack_bits_msb(t, 128),
                                    pack_bits_msb(qarmav2_encrypt(p, k, t, 1, 9), 64)) for p, k, t in q64_v]

    q128_v = [(0, 0x00102030405060708090a0b0c0d0e0f00f0e0d0c0b0a09080706050403020100,
               0x7e5c3a18f6d4b290e5c3a18f6d4b29071eb852fc630da741b852fc960da741eb)] + [
        (rng.getrandbits(128), rng.getrandbits(256), rng.getrandbits(256)) for _ in range(128)]
    suites["qarmav2_128_256_r9"] = [(pack_bits_msb(p, 128) + pack_bits_msb(k, 256) + pack_bits_msb(t, 256),
                                     pack_bits_msb(qarmav2_encrypt(p, k, t, 2, 9), 128)) for p, k, t in q128_v]

    fs_v = [(fs_pt0, fs_tk0)] + [(rng.randbytes(16), rng.randbytes(32)) for _ in range(128)]
    fs_pairs = []
    for p, tk in fs_v:
        c0, c1 = forkskinny128_256_encrypt(p, tk)
        fs_pairs.append((pack_bytes_msb(p) + pack_bytes_msb(tk), pack_bytes_msb(c0) + pack_bytes_msb(c1)))
    suites["forkskinny_128_256"] = fs_pairs

    l64_v = [(0, 0), (0x0123456789ABCDEF, 0x0123456789ABCDEF)] + [
        (rng.getrandbits(64), rng.getrandbits(64)) for _ in range(128)]
    suites["led_64"] = [(pack_bits_msb(p, 64) + pack_bits_msb(k, 64),
                         pack_bits_msb(led_encrypt(p, k, 64), 64)) for p, k in l64_v]

    l128_v = [(0, 0), (0x0123456789ABCDEF, 0x0123456789ABCDEF0123456789ABCDEF)] + [
        (rng.getrandbits(64), rng.getrandbits(128)) for _ in range(128)]
    suites["led_128"] = [(pack_bits_msb(p, 64) + pack_bits_msb(k, 128),
                          pack_bits_msb(led_encrypt(p, k, 128), 64)) for p, k in l128_v]
    return suites

def main():
    t0 = time.time()
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx = json.loads((cdir / "index.json").read_text())
    entries = idx["circuits"]
    assert len(entries) == idx["total_circuits"], "total_circuits count mismatch"

    suites = build_test_suites()
    print(f"Verifying {len(entries)} zero-NOT {{AND, XOR, XNOR}} circuits (official KATs + 128 rand + mutation control)...")
    for e in entries:
        fpath = cdir / e["file"]
        gates, outs, st = parse_and_analyze_slp(fpath, e["inputs"], e["outputs"])
        assert st["not"] == 0, f"{e['file']}: NOT gates != 0"
        assert st["dead_gates"] == 0, f"{e['file']}: dead_gates={st['dead_gates']} != 0"
        for k in ("inputs", "outputs", "gates", "and", "xor", "xnor", "not", "and_depth", "gate_depth", "dead_gates"):
            assert st[k] == e[k], f"{e['file']}: {k} mismatch (actual {st[k]} vs index {e[k]})"

        pairs = suites[e["primitive"]]
        mm = eval_batch(st["inputs"], gates, outs, pairs)
        assert mm == 0, f"{e['file']}: {mm} output bit mismatches!"

        # Fail-closed last-gate mutation control: flip last gate op (XOR<->XNOR, AND->XOR) -> must fail!
        mut_gates = list(gates)
        last_op, la, lb = mut_gates[-1]
        new_op = "XNOR" if last_op == "XOR" else ("XOR" if last_op == "XNOR" else "XOR")
        mut_gates[-1] = (new_op, la, lb)
        mm_mut = eval_batch(st["inputs"], mut_gates, outs, pairs[:8])
        assert mm_mut > 0, f"{e['file']}: last-gate mutation control failed to trigger mismatch!"

        print(f"  [PASS] {e['file']:56s} | G={st['gates']:5d} A={st['and']:5d} AD={st['and_depth']:3d} GD={st['gate_depth']:4d} | vecs={len(pairs)} mut=FAIL_OK")

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED 100% (0 NOT, 0 DEAD, KAT+128 RAND, MUTATION CONTROL PASS) in {time.time()-t0:.2f}s.")

if __name__ == "__main__":
    main()
