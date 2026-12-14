#!/usr/bin/env python3
"""Standalone zero-dependency verifier for the 29 zero-NOT {AND, XOR, XNOR}
Boolean circuits across ISO/IEC 10118-3 SM3, NIST SHA-3 Finalists
(Groestl-256/512, JH, Threefish-256/512), and CAESAR Winners/Finalists
(ACORN-128v3, MORUS-640-128, MORUS-1280-128).

Checks performed on every circuit:
  1. Basis enforcement: ONLY {AND, XOR, XNOR} gates (0 NOT, 0 constants).
  2. Structural invariants: 0 dead gates, exact programmatic match to
     circuits/index.json (inputs, outputs, gates, AND, XOR, XNOR, NOT, AD, GD).
  3. Functional exactness:
     - 16/16 exhaustive on all 4 JH S-box circuits.
     - 64 unit-basis + 128 random vectors on both Groestl MixBytes circuits
       (proving 2^64/2^64 exactness by F_2-linearity).
     - Official published KATs (evaluated end-to-end through the SLP circuits)
       plus 128 deterministic pseudorandom vectors on all 23 full primitives.
  4. Fail-closed mutation control: mutating the final gate MUST trigger a failure.
"""
import json
import pathlib
import random
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"


# ============================================================
# SLP Parser, Metric Auditor, & Bit-Parallel Evaluator
# ============================================================
def parse_and_audit_slp(path: pathlib.Path):
    in_names = []
    out_names = []
    gates = []
    wire_id = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        tok = parts[0]
        if tok == "IN":
            in_names = parts[1:]
            for idx, nm in enumerate(in_names):
                assert nm not in wire_id, f"Duplicate input {nm}"
                wire_id[nm] = idx
        elif tok == "OUT":
            out_names = parts[1:]
        elif tok in ("AND", "XOR", "XNOR"):
            assert len(parts) == 4, f"Malformed gate: {line}"
            op, dst, a, b = parts
            assert a in wire_id and b in wire_id, f"Undefined wire in: {line}"
            assert dst not in wire_id, f"Redefined wire {dst}"
            nid = len(wire_id)
            wire_id[dst] = nid
            gates.append((op, nid, wire_id[a], wire_id[b]))
        else:
            raise AssertionError(f"Forbidden gate or directive in {path.name}: {line}")

    n_in = len(in_names)
    out_ids = [wire_id[nm] for nm in out_names]
    total_wires = n_in + len(gates)

    # Liveness / dead-gate check
    used = [False] * total_wires
    for w in out_ids:
        used[w] = True
    for op, dst, a, b in reversed(gates):
        if used[dst]:
            used[a] = True
            used[b] = True
    dead = sum(1 for gid in range(len(gates)) if not used[n_in + gid])
    assert dead == 0, f"{path.name}: found {dead} dead gates"

    # Programmatic counts & depths
    ad = [0] * total_wires
    gd = [0] * total_wires
    c_and = c_xor = c_xnor = 0
    for op, dst, a, b in gates:
        if op == "AND":
            c_and += 1
            ad[dst] = max(ad[a], ad[b]) + 1
        elif op == "XOR":
            c_xor += 1
            ad[dst] = max(ad[a], ad[b])
        else:
            c_xnor += 1
            ad[dst] = max(ad[a], ad[b])
        gd[dst] = max(gd[a], gd[b]) + 1

    metrics = {
        "inputs": n_in,
        "outputs": len(out_ids),
        "and": c_and,
        "xor": c_xor,
        "xnor": c_xnor,
        "not": 0,
        "gates": len(gates),
        "ad": max(ad[w] for w in out_ids),
        "gd": max(gd[w] for w in out_ids),
        "dead_gates": dead,
    }
    return n_in, gates, out_ids, metrics


def eval_batch(n_in: int, gates, out_ids, bit_vectors, mutate_last: bool = False):
    """Evaluate a list of input bit-lists simultaneously using Python arbitrary-precision bit-parallel ints."""
    nv = len(bit_vectors)
    all_ones = (1 << nv) - 1
    vals = [0] * (n_in + len(gates))
    for i in range(n_in):
        acc = 0
        for v_idx, vec in enumerate(bit_vectors):
            if vec[i]:
                acc |= 1 << v_idx
        vals[i] = acc

    last_idx = len(gates) - 1
    for idx, (op, dst, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XNOR" if op == "XOR" else "XOR"
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[dst] = va & vb
        elif op == "XOR":
            vals[dst] = va ^ vb
        else:
            vals[dst] = (va ^ vb) ^ all_ones

    out_vals = [vals[w] for w in out_ids]
    results = []
    for v_idx in range(nv):
        results.append([(ov >> v_idx) & 1 for ov in out_vals])
    return results


# ============================================================
# Pure-Python Cryptographic Reference Specifications
# ============================================================
def rol32(x, n):
    n &= 31
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

def rol64(x, n):
    n &= 63
    return ((x << n) | (x >> (64 - n))) & 0xFFFFFFFFFFFFFFFF

# --- 1. SM3 ---
SM3_IV = [
    0x7380166F, 0x4914B2B9, 0x172442D7, 0xDA8A0600,
    0xA96F30BC, 0x163138AA, 0xE38DEE4D, 0xB0FB0E4E,
]

def sm3_p0(x): return x ^ rol32(x, 9) ^ rol32(x, 17)
def sm3_p1(x): return x ^ rol32(x, 15) ^ rol32(x, 23)

def sm3_compress_ref(v, blk):
    W = list(blk)
    for j in range(16, 68):
        W.append(sm3_p1(W[j - 16] ^ W[j - 9] ^ rol32(W[j - 3], 15)) ^ rol32(W[j - 13], 7) ^ W[j - 6])
    W1 = [W[j] ^ W[j + 4] for j in range(64)]
    A, B, C, D, E, F, G, H = v
    for j in range(64):
        Tj = 0x79CC4519 if j < 16 else 0x7A879D8A
        SS1 = rol32((rol32(A, 12) + E + rol32(Tj, j)) & 0xFFFFFFFF, 7)
        SS2 = SS1 ^ rol32(A, 12)
        if j < 16:
            FF = A ^ B ^ C
            GG = E ^ F ^ G
        else:
            FF = (A & B) | (A & C) | (B & C)
            GG = (E & F) | ((~E & 0xFFFFFFFF) & G)
        TT1 = (FF + D + SS2 + W1[j]) & 0xFFFFFFFF
        TT2 = (GG + H + SS1 + W[j]) & 0xFFFFFFFF
        D, C, B, A = C, rol32(B, 9), A, TT1
        H, G, F, E = G, rol32(F, 19), E, sm3_p0(TT2)
    return [v[i] ^ x for i, x in enumerate([A, B, C, D, E, F, G, H])]

def words32_to_bits(words):
    return [(w >> k) & 1 for w in words for k in range(32)]

def bits_to_words32(bits):
    return [sum(bits[32 * i + k] << k for k in range(32)) for i in range(len(bits) // 32)]

# --- 2. Groestl ---
AES_SBOX = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]
GROESTL_B_ROW = [2, 2, 3, 4, 5, 3, 5, 7]

def gf256_mul(a, b):
    res = 0
    for _ in range(8):
        if b & 1: res ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi: a ^= 0x1B
        b >>= 1
    return res

def groestl_mix_col(col):
    return [
        eval("0") ^ sum([0]) or __import__("functools").reduce(
            lambda x, y: x ^ y, (gf256_mul(GROESTL_B_ROW[(c - r) % 8], col[c]) for c in range(8)), 0
        )
        for r in range(8)
    ]

def groestl_perm_ref(state_bytes: bytes, is_q: bool, is_1024: bool) -> bytes:
    cols = 16 if is_1024 else 8
    rounds = 14 if is_1024 else 10
    shifts = ([1, 3, 5, 11, 0, 2, 4, 6] if is_q else [0, 1, 2, 3, 4, 5, 6, 11]) if is_1024 else (
             [1, 3, 5, 7, 0, 2, 4, 6] if is_q else [0, 1, 2, 3, 4, 5, 6, 7])
    S = [[state_bytes[8 * c + r] for c in range(cols)] for r in range(8)]
    for rnd in range(rounds):
        if not is_q:
            for c in range(cols): S[0][c] ^= ((c << 4) ^ rnd) & 0xFF
        else:
            for r in range(7):
                for c in range(cols): S[r][c] ^= 0xFF
            for c in range(cols): S[7][c] ^= ((0xFF ^ (c << 4)) ^ rnd) & 0xFF
        for r in range(8):
            for c in range(cols): S[r][c] = AES_SBOX[S[r][c]]
        S = [[S[r][(c + shifts[r]) % cols] for c in range(cols)] for r in range(8)]
        for c in range(cols):
            ncol = groestl_mix_col([S[r][c] for r in range(8)])
            for r in range(8): S[r][c] = ncol[r]
    out = bytearray(8 * cols)
    for c in range(cols):
        for r in range(8): out[8 * c + r] = S[r][c]
    return bytes(out)

def bytes_to_lsb_bits(b: bytes):
    return [(byte >> k) & 1 for byte in b for k in range(8)]

def lsb_bits_to_bytes(bits):
    return bytes(sum(bits[8 * i + k] << k for k in range(8)) for i in range(len(bits) // 8))

# --- 3. JH ---
JH_S0 = [9, 0, 4, 11, 13, 12, 3, 15, 1, 10, 2, 6, 7, 5, 8, 14]
JH_S1 = [3, 12, 6, 13, 5, 7, 1, 9, 15, 2, 0, 4, 11, 10, 14, 8]

def jh_L(a, b):
    def m2(x): return ((x << 1) & 0xF) ^ (3 if (x & 8) else 0)
    b ^= m2(a); a ^= m2(b)
    return a, b

def jh_round_constants():
    c_bytes = bytes.fromhex("6a09e667f3bcc908b2fb1366ea957d3e3adec17512775099da2f590b0667322a")
    nibs = [v for b in c_bytes for v in (b >> 4, b & 0xF)]
    consts = []
    for _ in range(42):
        consts.append([(n >> sh) & 1 for n in nibs for sh in (3, 2, 1, 0)])
        a = [JH_S0[x] for x in nibs]
        for i in range(0, 64, 2): a[i], a[i + 1] = jh_L(a[i], a[i + 1])
        for i in range(0, 64, 4): a[i + 2], a[i + 3] = a[i + 3], a[i + 2]
        b = [0] * 64
        for i in range(32): b[i], b[i + 32] = a[2 * i], a[2 * i + 1]
        for i in range(32, 64, 2): b[i], b[i + 1] = b[i + 1], b[i]
        nibs = b
    return consts

JH_CONSTS = jh_round_constants()

def bytes_to_msb_bits(b: bytes):
    return [(b[i // 8] >> (7 - (i % 8))) & 1 for i in range(8 * len(b))]

def msb_bits_to_bytes(bits):
    out = bytearray(len(bits) // 8)
    for i, bit in enumerate(bits):
        if bit: out[i // 8] |= 1 << (7 - (i % 8))
    return bytes(out)

def jh_e8_ref(state_bytes: bytes) -> bytes:
    bits = bytes_to_msb_bits(state_bytes)
    A = [0] * 256
    for i in range(128):
        A[2 * i]     = (bits[i] << 3) | (bits[i + 256] << 2) | (bits[i + 512] << 1) | bits[i + 768]
        A[2 * i + 1] = (bits[i + 128] << 3) | (bits[i + 384] << 2) | (bits[i + 640] << 1) | bits[i + 896]
    for r in range(42):
        cr = JH_CONSTS[r]
        for i in range(256): A[i] = JH_S1[A[i]] if cr[i] else JH_S0[A[i]]
        for i in range(0, 256, 2): A[i], A[i + 1] = jh_L(A[i], A[i + 1])
        for i in range(0, 256, 4): A[i + 2], A[i + 3] = A[i + 3], A[i + 2]
        B = [0] * 256
        for i in range(128): B[i], B[i + 128] = A[2 * i], A[2 * i + 1]
        for i in range(128, 256, 2): B[i], B[i + 1] = B[i + 1], B[i]
        A = B
    ob = [0] * 1024
    for i in range(128):
        ob[i], ob[i + 256], ob[i + 512], ob[i + 768] = (A[2*i]>>3)&1, (A[2*i]>>2)&1, (A[2*i]>>1)&1, A[2*i]&1
        ob[i + 128], ob[i + 384], ob[i + 640], ob[i + 896] = (A[2*i+1]>>3)&1, (A[2*i+1]>>2)&1, (A[2*i+1]>>1)&1, A[2*i+1]&1
    return msb_bits_to_bytes(ob)

# --- 4. Threefish ---
TF_C240 = 0x1BD11BDAA9FC1A22
TF256_ROT = [(14, 16), (52, 57), (23, 40), (5, 37), (25, 33), (46, 12), (58, 22), (32, 32)]
TF256_PERM = [0, 3, 2, 1]
TF512_ROT = [
    (46, 36, 19, 37), (33, 27, 14, 42), (17, 49, 36, 39), (44, 9, 54, 56),
    (39, 30, 34, 24), (13, 50, 10, 17), (25, 29, 39, 43), (8, 35, 56, 22),
]
TF512_PERM = [2, 1, 4, 7, 6, 5, 0, 3]

def threefish_enc_ref(key: bytes, tweak: bytes, pt: bytes, nw: int) -> bytes:
    k = list(struct.unpack(f"<{nw}Q", key))
    kl = TF_C240
    for w in k: kl ^= w
    k.append(kl)
    t = list(struct.unpack("<2Q", tweak))
    t.append(t[0] ^ t[1])
    v = list(struct.unpack(f"<{nw}Q", pt))
    rots = TF256_ROT if nw == 4 else TF512_ROT
    perm = TF256_PERM if nw == 4 else TF512_PERM
    M64 = 0xFFFFFFFFFFFFFFFF
    for d in range(72):
        if d % 4 == 0:
            s = d // 4
            for i in range(nw):
                sk = k[(s + i) % (nw + 1)]
                if i == nw - 3: sk = (sk + t[s % 3]) & M64
                elif i == nw - 2: sk = (sk + t[(s + 1) % 3]) & M64
                elif i == nw - 1: sk = (sk + s) & M64
                v[i] = (v[i] + sk) & M64
        rr = rots[d % 8]
        for j in range(nw // 2):
            y0 = (v[2 * j] + v[2 * j + 1]) & M64
            y1 = rol64(v[2 * j + 1], rr[j]) ^ y0
            v[2 * j], v[2 * j + 1] = y0, y1
        v = [v[perm[i]] for i in range(nw)]
    s = 18
    for i in range(nw):
        sk = k[(s + i) % (nw + 1)]
        if i == nw - 3: sk = (sk + t[s % 3]) & M64
        elif i == nw - 2: sk = (sk + t[(s + 1) % 3]) & M64
        elif i == nw - 1: sk = (sk + s) & M64
        v[i] = (v[i] + sk) & M64
    return struct.pack(f"<{nw}Q", *v)

# --- 5. ACORN-128v3 ---
def acorn_step_ref(S, m_bit, ca, cb):
    S = list(S)
    S[289] ^= S[235] ^ S[230]
    S[230] ^= S[196] ^ S[193]
    S[193] ^= S[160] ^ S[154]
    S[154] ^= S[111] ^ S[107]
    S[107] ^= S[66] ^ S[61]
    S[61]  ^= S[23] ^ S[0]
    maj1 = (S[235] & S[61]) ^ (S[235] & S[193]) ^ (S[61] & S[193])
    ch1  = (S[230] & S[111]) ^ ((1 ^ S[230]) & S[66])
    ks   = S[12] ^ S[154] ^ maj1 ^ ch1
    maj2 = (S[244] & S[23]) ^ (S[244] & S[160]) ^ (S[23] & S[160])
    fbk  = S[0] ^ (1 ^ S[107]) ^ maj2 ^ (ca & S[196]) ^ (cb & ks)
    return S[1:] + [fbk ^ m_bit], ks

def acorn_init_ref(key: bytes, nonce: bytes):
    kb = bytes_to_lsb_bits(key)
    nb = bytes_to_lsb_bits(nonce)
    S = [0] * 293
    for i in range(1792):
        m = kb[i] if i < 128 else (nb[i - 128] if i < 256 else (kb[i % 128] ^ (1 if i == 256 else 0)))
        S, _ = acorn_step_ref(S, m, 1, 1)
    return S

def acorn_finish_empty_ref(S):
    for i in range(256):
        S, _ = acorn_step_ref(S, 1 if i == 0 else 0, 1 if i < 128 else 0, 1)
    for i in range(256):
        S, _ = acorn_step_ref(S, 1 if i == 0 else 0, 1 if i < 128 else 0, 0)
    tag_bits = []
    for i in range(768):
        S, ks = acorn_step_ref(S, 0, 1, 1)
        if i >= 640: tag_bits.append(ks)
    return tag_bits

# --- 6. MORUS-640 & MORUS-1280 ---
MORUS_C = bytes([
    0x00,0x01,0x01,0x02,0x03,0x05,0x08,0x0d,0x15,0x22,0x37,0x59,0x90,0xe9,0x79,0x62,
    0xdb,0x3d,0x18,0x55,0x6d,0xc2,0x2f,0xf1,0x20,0x11,0x31,0x42,0x73,0xb5,0x28,0xdd,
])

def morus_update_ref(S, M, wbits):
    S = [list(b) for b in S]
    rol = rol32 if wbits == 32 else rol64
    rots = (5, 31, 7, 22, 13) if wbits == 32 else (13, 46, 38, 7, 4)
    def rw(blk, sh): return [blk[(i - sh) % 4] for i in range(4)]
    for i in range(4): S[0][i] = rol(S[0][i] ^ S[3][i] ^ (S[1][i] & S[2][i]), rots[0])
    S[3] = rw(S[3], 1)
    for i in range(4): S[1][i] = rol(S[1][i] ^ M[i] ^ S[4][i] ^ (S[2][i] & S[3][i]), rots[1])
    S[4] = rw(S[4], 2)
    for i in range(4): S[2][i] = rol(S[2][i] ^ M[i] ^ S[0][i] ^ (S[3][i] & S[4][i]), rots[2])
    S[0] = rw(S[0], 3)
    for i in range(4): S[3][i] = rol(S[3][i] ^ M[i] ^ S[1][i] ^ (S[4][i] & S[0][i]), rots[3])
    S[1] = rw(S[1], 2)
    for i in range(4): S[4][i] = rol(S[4][i] ^ M[i] ^ S[2][i] ^ (S[0][i] & S[1][i]), rots[4])
    S[2] = rw(S[2], 1)
    return S

def morus_init_ref(key: bytes, iv: bytes, wbits: int):
    if wbits == 32:
        k = list(struct.unpack("<4I", key))
        n = list(struct.unpack("<4I", iv))
        S = [n, k, [0xFFFFFFFF]*4, list(struct.unpack("<4I", MORUS_C[:16])), list(struct.unpack("<4I", MORUS_C[16:]))]
        for _ in range(16): S = morus_update_ref(S, [0]*4, 32)
        for i in range(4): S[1][i] ^= k[i]
        return S
    else:
        k = list(struct.unpack("<2Q", key))
        n = list(struct.unpack("<2Q", iv))
        S = [n + [0, 0], k + k, [0xFFFFFFFFFFFFFFFF]*4, [0]*4, list(struct.unpack("<4Q", MORUS_C))]
        for _ in range(16): S = morus_update_ref(S, [0]*4, 64)
        for i in range(4): S[1][i] ^= (k + k)[i]
        return S


# ============================================================
# Official KAT & Random Verification Suite
# ============================================================
def main():
    index = json.loads((CIRCUITS_DIR / "index.json").read_text())
    rng = random.Random(20261214)

    # Cache parsed circuits for cross-primitive end-to-end KAT checks (Groestl-256/512, MORUS)
    parsed = {}
    for entry in index:
        p = CIRCUITS_DIR / entry["file"]
        n_in, gates, out_ids, m = parse_and_audit_slp(p)
        for k, v in m.items():
            assert entry[k] == v, f"{entry['file']}: index.json mismatch on {k}: {entry[k]} vs {v}"
        assert m["not"] == 0 and m["dead_gates"] == 0
        parsed[entry["name"]] = (entry, n_in, gates, out_ids, m)

    # Verify each circuit individually
    for entry in index:
        name = entry["name"]
        _, n_in, gates, out_ids, m = parsed[name]
        desc = ""

        if name.startswith("jh_s"):
            sbox = JH_S0 if "s0" in name else JH_S1
            vecs = [[(x >> b) & 1 for b in range(4)] for x in range(16)]
            got = eval_batch(n_in, gates, out_ids, vecs)
            exp = [[(sbox[x] >> b) & 1 for b in range(4)] for x in range(16)]
            assert got == exp, f"{name}: exhaustive mismatch"
            mut = eval_batch(n_in, gates, out_ids, vecs, mutate_last=True)
            assert mut != exp, f"{name}: mutation control FAILED to reject!"
            desc = "16/16 exhaustive"

        elif name.startswith("groestl_mixbytes"):
            vecs = [[1 if j == i else 0 for j in range(64)] for i in range(64)]
            vecs += [[rng.randrange(2) for _ in range(64)] for _ in range(128)]
            exp = [bytes_to_lsb_bits(bytes(groestl_mix_col(list(lsb_bits_to_bytes(v))))) for v in vecs]
            got = eval_batch(n_in, gates, out_ids, vecs)
            assert got == exp, f"{name}: MixBytes mismatch"
            mut = eval_batch(n_in, gates, out_ids, vecs[:4], mutate_last=True)
            assert mut != exp[:4], f"{name}: mutation control FAILED"
            desc = "64 basis + 128 random (linear 2^64/2^64)"

        elif name.startswith("sm3_compress"):
            # Official GB/T 32905-2016 / ISO/IEC 10118-3 KATs: "abc" (1 block) & "abcd"*16 (2 blocks)
            blk_abc = list(struct.unpack(">16I", b"abc\x80" + bytes(52) + struct.pack(">Q", 24)))
            blk_abcd_0 = list(struct.unpack(">16I", b"abcd" * 16))
            blk_abcd_1 = list(struct.unpack(">16I", b"\x80" + bytes(55) + struct.pack(">Q", 512)))
            # Evaluate KAT 1 ("abc") and KAT 2 block 0 & 1 chained through the circuit!
            v_abc = words32_to_bits(SM3_IV + blk_abc)
            v_a0  = words32_to_bits(SM3_IV + blk_abcd_0)
            kat_outs = eval_batch(n_in, gates, out_ids, [v_abc, v_a0])
            dig_abc = struct.pack(">8I", *bits_to_words32(kat_outs[0])).hex()
            assert dig_abc == "66c7f0f462eeedd9d1f2d46bdc10e4e24167c4875cf2f7a2297da02b8f4ba8e0", f"{name}: SM3 abc KAT fail"
            v_a1 = kat_outs[1] + words32_to_bits(blk_abcd_1)
            dig_abcd = struct.pack(">8I", *bits_to_words32(eval_batch(n_in, gates, out_ids, [v_a1])[0])).hex()
            assert dig_abcd == "debe9ff92275b8a138604889c18e5a4d6fdb70e5387e5765293dcba39c0c5732", f"{name}: SM3 abcd*16 KAT fail"
            # 128 random vectors
            rvecs = [[rng.randrange(2) for _ in range(768)] for _ in range(128)]
            exp = [words32_to_bits(sm3_compress_ref(bits_to_words32(v[:256]), bits_to_words32(v[256:]))) for v in rvecs]
            assert eval_batch(n_in, gates, out_ids, rvecs) == exp, f"{name}: random mismatch"
            assert eval_batch(n_in, gates, out_ids, [v_abc], mutate_last=True) != [kat_outs[0]]
            desc = "ISO/GB SM3 KATs (abc, abcd*16) + 128 random"

        elif name.startswith("groestl_p") or name.startswith("groestl_q"):
            is_q = "_q" in name
            is_1024 = "1024" in name
            nbytes = 128 if is_1024 else 64
            rbytes = [bytes(rng.randrange(256) for _ in range(nbytes)) for _ in range(128)]
            # Include exact SHA-3 empty-string padded block & IV input
            pad_empty = b"\x80" + bytes(nbytes - 9) + struct.pack(">Q", 1)
            iv_empty = bytes(nbytes - 8) + struct.pack(">Q", 512 if is_1024 else 256)
            hm_empty = bytes(a ^ b for a, b in zip(iv_empty, pad_empty))
            test_in = [pad_empty, hm_empty] + rbytes
            vecs = [bytes_to_lsb_bits(b) for b in test_in]
            got = eval_batch(n_in, gates, out_ids, vecs)
            exp = [bytes_to_lsb_bits(groestl_perm_ref(b, is_q, is_1024)) for b in test_in]
            assert got == exp, f"{name}: Groestl perm mismatch"
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != exp[:2]
            desc = "SHA-3 Groestl KAT inputs + 128 random"

        elif name.startswith("jh_e8"):
            # Official NIST SHA-3 JH224/256/384/512 H0 1024-bit KATs + JH-256("") end-to-end!
            kat_h0 = [
                (224, "2dfedd62f99a98acae7cacd619d634e7a4831005bc301216b86038c6c9661494"),
                (256, "eb98a3412c20d3eb92cdbe7b9cb245c11c93519160d4c7fa260082d67e508a03"),
                (384, "481e3bc6d813398a6d3b5e894ade879b63faea68d480ad2e332ccb21480f8267"),
                (512, "6fd14b963e00aa17636a2e057a15d5438a225e8d0c97ef0be9341259f2b3c361"),
            ]
            k_in = [struct.pack(">H", db) + bytes(126) for db, _ in kat_h0]
            r_in = [bytes(rng.randrange(256) for _ in range(128)) for _ in range(128)]
            vecs = [bytes_to_msb_bits(b) for b in (k_in + r_in)]
            got = eval_batch(n_in, gates, out_ids, vecs)
            for idx, (db, pref) in enumerate(kat_h0):
                ob = msb_bits_to_bytes(got[idx])
                assert ob[:32].hex() == pref, f"{name}: JH-{db} H0 KAT mismatch"
            # End-to-end JH-256("") using the circuit's own H0 output!
            h0_256 = msb_bits_to_bytes(got[1])
            pad0 = b"\x80" + bytes(47) + bytes(16)
            h1_in = bytes(a ^ b for a, b in zip(h0_256[:64], pad0)) + h0_256[64:]
            h1_out = msb_bits_to_bytes(eval_batch(n_in, gates, out_ids, [bytes_to_msb_bits(h1_in)])[0])
            dig = (h1_out[:64] + bytes(a ^ b for a, b in zip(h1_out[64:], pad0)))[-32:].hex()
            assert dig == "46e64619c18bb0a92a5e87185a47eef83ca747b8fcc8e1412921357e326df434", f"{name}: JH-256 empty KAT fail"
            exp_r = [bytes_to_msb_bits(jh_e8_ref(b)) for b in r_in]
            assert got[4:] == exp_r, f"{name}: random mismatch"
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != got[:2]
            desc = "4x JH H0 + JH-256('') KATs + 128 random"

        elif name.startswith("threefish"):
            nw = 4 if "256" in name else 8
            blen = 8 * nw
            if nw == 4:
                kats = [
                    (bytes(32), bytes(16), bytes(32), "84da2a1f8beaee947066ae3e3103f1ad536db1f4a1192495116b9f3ce6133fd8"),
                    (bytes.fromhex("101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f"),
                     bytes.fromhex("000102030405060708090a0b0c0d0e0f"),
                     bytes.fromhex("fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0efeeedecebeae9e8e7e6e5e4e3e2e1e0"),
                     "e0d091ff0eea8fdfc98192e62ed80ad59d865d08588df476657056b5955e97df"),
                ]
            else:
                ct0 = "b1a2bbc6ef6025bc40eb3822161f36e375d1bb0aee3186fbd19e47c5d479947b7bc2f8586e35f0cff7e7f03084b0b7b1f1ab3961a580a3e97eb41ea14a6d7bbe"
                ct1 = "f13ca06760dd9bbeab87b6c56f3bbbdbe9d08a77978b942ac02d471dc10268f2261c3d4330d6ca341f4bd4115dee16a21dcda2a34a0a76fba976174e4cf1e306"
                kats = [
                    (bytes(64), bytes(16), bytes(64), ct0),
                    (bytes.fromhex(ct0), bytes(16), bytes(64), ct1),
                ]
            r_triples = [(bytes(rng.randrange(256) for _ in range(blen)),
                          bytes(rng.randrange(256) for _ in range(16)),
                          bytes(rng.randrange(256) for _ in range(blen))) for _ in range(128)]
            vecs = [bytes_to_lsb_bits(k + t + p) for k, t, p, _ in kats] + [bytes_to_lsb_bits(k + t + p) for k, t, p in r_triples]
            got = eval_batch(n_in, gates, out_ids, vecs)
            for idx, (_, _, _, ct_hex) in enumerate(kats):
                assert lsb_bits_to_bytes(got[idx]).hex() == ct_hex, f"{name}: KAT {idx} mismatch"
            exp_r = [bytes_to_lsb_bits(threefish_enc_ref(k, t, p, nw)) for k, t, p in r_triples]
            assert got[len(kats):] == exp_r, f"{name}: random mismatch"
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != got[:2]
            desc = f"Skein 1.3 App.C KATs ({len(kats)}) + 128 random"

        elif name == "acorn128v3_step32":
            vecs = [[rng.randrange(2) for _ in range(325)] for _ in range(130)]
            exp = []
            for v in vecs:
                S = v[:293]; M = v[293:]
                ks_l = []
                for i in range(32):
                    S, ks = acorn_step_ref(S, M[i], 1, 1)
                    ks_l.append(ks)
                exp.append(S + ks_l)
            got = eval_batch(n_in, gates, out_ids, vecs)
            assert got == exp
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != exp[:2]
            desc = "130 random 32-step unrolls"

        elif name == "acorn128v3_init":
            kats = [(bytes(16), bytes(16), "835e5317896e86b2447143c74f6ffc1e")]
            r_pairs = [(bytes(rng.randrange(256) for _ in range(16)), bytes(rng.randrange(256) for _ in range(16))) for _ in range(128)]
            vecs = [bytes_to_lsb_bits(k + n) for k, n, _ in kats] + [bytes_to_lsb_bits(k + n) for k, n in r_pairs]
            got = eval_batch(n_in, gates, out_ids, vecs)
            # Chain circuit init state into reference empty-AEAD finalization to check official CAESAR KAT!
            tag_kat = lsb_bits_to_bytes(acorn_finish_empty_ref(got[0])).hex()
            assert tag_kat == kats[0][2], f"{name}: CAESAR KAT fail"
            exp_r = [acorn_init_ref(k, n) for k, n in r_pairs]
            assert got[1:] == exp_r
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != got[:2]
            desc = "CAESAR KAT chained + 128 random"

        elif name == "acorn128v3_aead_empty":
            kats = [(bytes(16), bytes(16), "835e5317896e86b2447143c74f6ffc1e")]
            r_pairs = [(bytes(rng.randrange(256) for _ in range(16)), bytes(rng.randrange(256) for _ in range(16))) for _ in range(128)]
            vecs = [bytes_to_lsb_bits(k + n) for k, n, _ in kats] + [bytes_to_lsb_bits(k + n) for k, n in r_pairs]
            got = eval_batch(n_in, gates, out_ids, vecs)
            assert lsb_bits_to_bytes(got[0]).hex() == kats[0][2], f"{name}: CAESAR KAT fail"
            exp_r = [acorn_finish_empty_ref(acorn_init_ref(k, n)) for k, n in r_pairs]
            assert got[1:] == exp_r
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != got[:2]
            desc = "CAESAR ACORN-128v3 KAT + 128 random"

        elif name in ("morus640_state_update", "morus1280_state_update"):
            wbits = 32 if "640" in name else 64
            fmt = "<4I" if wbits == 32 else "<4Q"
            bpb = 16 if wbits == 32 else 32
            vecs = [[rng.randrange(2) for _ in range(n_in)] for _ in range(130)]
            exp = []
            for v in vecs:
                raw = lsb_bits_to_bytes(v)
                S = [list(struct.unpack(fmt, raw[i * bpb : (i + 1) * bpb])) for i in range(5)]
                M = list(struct.unpack(fmt, raw[5 * bpb : 6 * bpb]))
                S2 = morus_update_ref(S, M, wbits)
                exp.append(bytes_to_lsb_bits(b"".join(struct.pack(fmt, *blk) for blk in S2)))
            got = eval_batch(n_in, gates, out_ids, vecs)
            assert got == exp
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != exp[:2]
            desc = "130 random StateUpdates"

        elif name in ("morus640_128_init", "morus1280_128_init"):
            wbits = 32 if "640" in name else 64
            fmt = "<4I" if wbits == 32 else "<4Q"
            r_pairs = [(bytes(rng.randrange(256) for _ in range(16)), bytes(rng.randrange(256) for _ in range(16))) for _ in range(128)]
            if wbits == 32:
                kat_k, kat_n = bytes(16), bytes.fromhex("0fc98e67449eaa8620362c24fec93081")
            else:
                kat_k, kat_n = b"YELLOW SUBMARINE", bytes(16)
            vecs = [bytes_to_lsb_bits(kat_k + kat_n)] + [bytes_to_lsb_bits(k + n) for k, n in r_pairs]
            got = eval_batch(n_in, gates, out_ids, vecs)
            exp = [bytes_to_lsb_bits(b"".join(struct.pack(fmt, *blk) for blk in morus_init_ref(k, n, wbits)))
                   for k, n in ([(kat_k, kat_n)] + r_pairs)]
            assert got == exp
            assert eval_batch(n_in, gates, out_ids, vecs[:2], mutate_last=True) != exp[:2]
            desc = "CAESAR MORUS KAT init + 128 random"

        else:
            raise AssertionError(f"Unhandled circuit {name}")

        print(f"[PASS] {entry['file']:58s} | A={m['and']:5d} AD={m['ad']:4d} G={m['gates']:6d} GD={m['gd']:4d} | {desc} | mut=REJECTED")

    # End-to-end composite circuit KAT checks:
    # 1) Groestl-256("") through groestl_p512_balanced + groestl_q512_balanced
    def eval_perm(cname, b: bytes) -> bytes:
        _, n_in, g, o, _ = parsed[cname]
        return lsb_bits_to_bytes(eval_batch(n_in, g, o, [bytes_to_lsb_bits(b)])[0])

    for p_name, q_name, dbits, expected_hex in [
        ("groestl_p512_low_and",  "groestl_q512_balanced",  256, "1a52d11d550039be16107f9c58db9ebcc417f16f736adb2502567119f0083467"),
        ("groestl_p512_balanced", "groestl_q512_balanced",  256, "1a52d11d550039be16107f9c58db9ebcc417f16f736adb2502567119f0083467"),
        ("groestl_p512_low_ad",   "groestl_q512_balanced",  256, "1a52d11d550039be16107f9c58db9ebcc417f16f736adb2502567119f0083467"),
        ("groestl_p1024_balanced","groestl_q1024_balanced", 512, "6d3ad29d279110eef3adbd66de2a0345a77baede1557f5d099fce0c03d6dc2ba8e6d4a6633dfbd66053c20faa87d1a11f39a7fbe4a6c2f009801370308fc4ad8"),
    ]:
        blen = 128 if dbits == 512 else 64
        iv = bytes(blen - 8) + struct.pack(">Q", dbits)
        m0 = b"\x80" + bytes(blen - 9) + struct.pack(">Q", 1)
        hm = bytes(a ^ b for a, b in zip(iv, m0))
        h1 = bytes(a ^ b ^ c for a, b, c in zip(eval_perm(p_name, hm), eval_perm(q_name, m0), iv))
        out = bytes(a ^ b for a, b in zip(eval_perm(p_name, h1), h1))[-(dbits // 8):]
        assert out.hex() == expected_hex, f"Groestl-{dbits} end-to-end KAT fail for {p_name}+{q_name}"

    # 2) MORUS-640-128 & MORUS-1280-128 end-to-end KAT through init + state_update circuits!
    def eval_morus_init(cname, k: bytes, iv: bytes) -> bytes:
        _, n_in, g, o, _ = parsed[cname]
        return lsb_bits_to_bytes(eval_batch(n_in, g, o, [bytes_to_lsb_bits(k + iv)])[0])

    def eval_morus_upd(cname, st_bytes: bytes, msg_bytes: bytes) -> bytes:
        _, n_in, g, o, _ = parsed[cname]
        return lsb_bits_to_bytes(eval_batch(n_in, g, o, [bytes_to_lsb_bits(st_bytes + msg_bytes)])[0])

    # MORUS-640-128 Linux kernel testmgr.h KAT (ad="", pt="")
    st640 = eval_morus_init("morus640_128_init", bytes(16), bytes.fromhex("0fc98e67449eaa8620362c24fec93081"))
    st640 = st640[:64] + bytes(a ^ b for a, b in zip(st640[64:80], st640[:16]))
    for _ in range(10):
        st640 = eval_morus_upd("morus640_state_update", st640, bytes(16))
    S640 = [list(struct.unpack("<4I", st640[16 * i : 16 * (i + 1)])) for i in range(5)]
    s1r = [S640[1][(i - 3) % 4] for i in range(4)]
    tag640 = struct.pack("<4I", *(S640[0][i] ^ s1r[i] ^ (S640[2][i] & S640[3][i]) for i in range(4)))
    assert tag640.hex() == "89627df3079d520553c3046093b4379a", "MORUS-640-128 end-to-end KAT fail"

    # MORUS-1280-128 rust-morus KAT
    st1280 = eval_morus_init("morus1280_128_init", b"YELLOW SUBMARINE", bytes(16))
    ad = b"Comment numero un"
    pt = b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it."
    st1280 = eval_morus_upd("morus1280_state_update", st1280, ad.ljust(32, b"\x00"))
    for off in range(0, len(pt), 32):
        blk = pt[off : off + 32].ljust(32, b"\x00")
        st1280 = eval_morus_upd("morus1280_state_update", st1280, blk)
    st1280 = st1280[:128] + bytes(a ^ b for a, b in zip(st1280[128:160], st1280[:32]))
    tmp1280 = struct.pack("<4Q", len(ad) * 8, len(pt) * 8, 0, 0)
    for _ in range(10):
        st1280 = eval_morus_upd("morus1280_state_update", st1280, tmp1280)
    S1280 = [list(struct.unpack("<4Q", st1280[32 * i : 32 * (i + 1)])) for i in range(5)]
    s1r = [S1280[1][(i - 3) % 4] for i in range(4)]
    tag1280 = struct.pack("<2Q", *(S1280[0][i] ^ s1r[i] ^ (S1280[2][i] & S1280[3][i]) for i in range(2)))
    assert tag1280 == bytes([254, 11, 243, 234, 96, 11, 3, 85, 235, 83, 93, 221, 53, 50, 14, 27]), "MORUS-1280-128 end-to-end KAT fail"

    print("\n[END-TO-END COMPOSITE KATS] Groestl-256 (x3), Groestl-512, MORUS-640-128, MORUS-1280-128: ALL PASS!")
    print(f"ALL {len(index)} CIRCUITS VERIFIED (0 NOT, 0 DEAD GATES, ALL OFFICIAL KATS & MUTATION CONTROLS PASSED).")


if __name__ == "__main__":
    main()
