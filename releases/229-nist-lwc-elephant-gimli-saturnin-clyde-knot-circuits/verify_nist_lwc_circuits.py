#!/usr/bin/env python3
"""Standalone zero-dependency verifier for zero-NOT {AND, XOR, XNOR} Boolean
circuits (.slp) of NIST LWC permutations and tweakable block ciphers:
  - Elephant: Spongent-pi[160], Spongent-pi[176], Keccak-f[200]
  - Gimli-384
  - Subterranean 2.0 (257-bit round function)
  - Saturnin-256 (R=10, D=1: Min-AND and Min-AD)
  - Spook Clyde-128 (Encryption, Decryption Min-AD, Decryption Min-Gates)
  - KNOT-256
  - Standalone 4-bit S-box primitives

Checks performed for every circuit in circuits/index.json:
  1. Exact SLP syntax, basis {AND, XOR, XNOR} (0 NOT), 0 dead gates, and exact
     metric parity against circuits/index.json (inputs, outputs, total_gates,
     and, xor, xnor, not, gate_depth, and_depth, dead_gates).
  2. Exhaustive 16/16 truth-table verification for all 4-bit S-box circuits.
  3. Official NIST LWC Known Answer Test (KAT) vectors + 128 random vectors
     (evaluated bit-parallel) against independent Python reference models.
  4. Fail-closed last-gate mutation control: flipping the final gate on every
     circuit must trigger VERIFY FAIL.
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
INDEX_PATH = ROOT / "circuits" / "index.json"


# ============================================================================
# 1. SLP Parser, Structural Analyzer, and Bit-Parallel Evaluator
# ============================================================================

def parse_slp(path: pathlib.Path):
    inputs = None
    outputs = None
    gates = []
    wire_id = {}
    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("INPUTS "):
            inputs = line.split()[1:]
            for idx, name in enumerate(inputs):
                wire_id[name] = idx
        elif line.startswith("OUTPUTS "):
            outputs = [wire_id[name] for name in line.split()[1:]]
        else:
            lhs, eq, op, a, b = line.split()
            assert eq == "=", f"Malformed gate line: {line}"
            assert op in ("AND", "XOR", "XNOR"), f"Disallowed gate op {op} in {path.name}"
            wid = len(wire_id)
            gates.append((op, wire_id[a], wire_id[b]))
            wire_id[lhs] = wid
    assert inputs is not None and outputs is not None, f"Missing INPUTS/OUTPUTS in {path.name}"
    return len(inputs), gates, outputs


def compute_metrics(n_in: int, gates, outputs):
    gd = [0] * n_in
    ad = [0] * n_in
    counts = {"AND": 0, "XOR": 0, "XNOR": 0, "NOT": 0}
    for op, a, b in gates:
        counts[op] += 1
        gd.append(max(gd[a], gd[b]) + 1)
        ad.append(max(ad[a], ad[b]) + (1 if op == "AND" else 0))
    used = set(outputs)
    for idx in range(len(gates) - 1, -1, -1):
        wid = n_in + idx
        if wid in used:
            used.add(gates[idx][1])
            used.add(gates[idx][2])
    dead = sum(1 for idx in range(len(gates)) if (n_in + idx) not in used)
    return {
        "inputs": n_in,
        "outputs": len(outputs),
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": counts["NOT"],
        "gate_depth": max(gd[o] for o in outputs),
        "and_depth": max(ad[o] for o in outputs),
        "dead_gates": dead,
    }


def eval_slp_batch(n_in: int, gates, outputs, input_bit_slices, n_lanes: int):
    """Evaluate n_lanes test vectors simultaneously using Python big-int bitmasks."""
    mask = (1 << n_lanes) - 1
    w = list(input_bit_slices) + [0] * len(gates)
    for i, (op, a, b) in enumerate(gates):
        if op == "AND":
            w[n_in + i] = w[a] & w[b]
        elif op == "XOR":
            w[n_in + i] = w[a] ^ w[b]
        elif op == "XNOR":
            w[n_in + i] = (w[a] ^ w[b]) ^ mask
        else:
            raise ValueError(f"Unsupported op {op}")
    return [w[o] for o in outputs]


def pack_vectors(bit_vectors, n_bits: int):
    slices = [0] * n_bits
    for lane, vec in enumerate(bit_vectors):
        bit_pos = 1 << lane
        for i in range(n_bits):
            if vec[i]:
                slices[i] |= bit_pos
    return slices


def unpack_vectors(out_slices, n_lanes: int):
    vecs = []
    for lane in range(n_lanes):
        vecs.append([(s >> lane) & 1 for s in out_slices])
    return vecs


def bytes_to_bits_le(bs: bytes):
    return [(b >> i) & 1 for b in bs for i in range(8)]


def bits_to_bytes_le(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for j in range(min(8, len(bits) - i)):
            v |= (bits[i + j] & 1) << j
        out.append(v)
    return bytes(out)


# ============================================================================
# 2. Independent Reference Implementations (Official NIST LWC Specifications)
# ============================================================================

SPONGENT_SBOX = [0xE, 0xD, 0xB, 0x0, 0x2, 0x1, 0x4, 0xF,
                 0x7, 0xA, 0x8, 0x5, 0x9, 0xC, 0x3, 0x6]

SATURNIN_CORE_SBOX = [0x0, 0xC, 0xD, 0x2, 0xF, 0x8, 0xE, 0xB,
                      0x3, 0x1, 0x9, 0xA, 0x4, 0x5, 0x6, 0x7]

CLYDE_INV_SBOX = [0x0, 0x2, 0x4, 0xD, 0x8, 0xA, 0xB, 0x6,
                  0x1, 0x7, 0x5, 0xE, 0xF, 0x9, 0xC, 0x3]

KNOT_SBOX = [0x4, 0x0, 0xA, 0x7, 0xB, 0xE, 0x1, 0xD,
             0x9, 0xF, 0x6, 0x8, 0x5, 0x2, 0xC, 0x3]


def _bitrev8(x: int) -> int:
    return int(f"{x:08b}"[::-1], 2)


def ref_spongent(state_bytes: bytes, nbits: int) -> bytes:
    rounds = 80 if nbits == 160 else 90
    lfsr = 0x75 if nbits == 160 else 0x45
    st = bytearray(state_bytes)
    nbytes = nbits // 8
    step = nbits // 4
    for _ in range(rounds):
        st[0] ^= lfsr
        st[nbytes - 1] ^= _bitrev8(lfsr)
        for i in range(nbytes):
            st[i] = SPONGENT_SBOX[st[i] & 0xF] | (SPONGENT_SBOX[st[i] >> 4] << 4)
        bits = bytes_to_bits_le(st)
        nb = [0] * nbits
        for j in range(nbits - 1):
            nb[(j * step) % (nbits - 1)] = bits[j]
        nb[nbits - 1] = bits[nbits - 1]
        st = bytearray(bits_to_bytes_le(nb))
        lfsr = ((lfsr << 1) | (((lfsr >> 6) ^ (lfsr >> 5)) & 1)) & 0x7F
    return bytes(st)


def _rotl8(v: int, r: int) -> int:
    r &= 7
    return ((v << r) | (v >> (8 - r))) & 0xFF


def ref_keccak200(state_bytes: bytes) -> bytes:
    rc = [0x01, 0x82, 0x8A, 0x00, 0x8B, 0x01, 0x81, 0x09, 0x8A,
          0x88, 0x09, 0x0A, 0x8B, 0x8B, 0x89, 0x03, 0x02, 0x80]
    rho = [
        [0, 1, 62, 28, 27],
        [36, 44, 6, 55, 20],
        [3, 10, 43, 25, 39],
        [41, 45, 15, 21, 8],
        [18, 2, 61, 56, 14],
    ]
    A = [[state_bytes[5 * y + x] for x in range(5)] for y in range(5)]
    for r in range(18):
        C = [A[0][x] ^ A[1][x] ^ A[2][x] ^ A[3][x] ^ A[4][x] for x in range(5)]
        D = [C[(x - 1) % 5] ^ _rotl8(C[(x + 1) % 5], 1) for x in range(5)]
        for y in range(5):
            for x in range(5):
                A[y][x] ^= D[x]
        B = [[0] * 5 for _ in range(5)]
        for y in range(5):
            for x in range(5):
                B[(2 * x + 3 * y) % 5][y] = _rotl8(A[y][x], rho[y][x] % 8)
        for y in range(5):
            for x in range(5):
                A[y][x] = B[y][x] ^ ((~B[y][(x + 1) % 5] & 0xFF) & B[y][(x + 2) % 5])
        A[0][0] ^= rc[r]
    return bytes(A[y][x] for y in range(5) for x in range(5))


def _rotl32(v: int, r: int) -> int:
    return ((v << r) | (v >> (32 - r))) & 0xFFFFFFFF


def _rotr32(v: int, r: int) -> int:
    return ((v >> r) | (v << (32 - r))) & 0xFFFFFFFF


def ref_gimli384(state_bytes: bytes) -> bytes:
    s = [int.from_bytes(state_bytes[4 * i:4 * i + 4], "little") for i in range(12)]
    for rnd in range(24, 0, -1):
        for col in range(4):
            x = _rotl32(s[col], 24)
            y = _rotl32(s[4 + col], 9)
            z = s[8 + col]
            s[8 + col] = (x ^ ((z << 1) & 0xFFFFFFFF) ^ (((y & z) << 2) & 0xFFFFFFFF)) & 0xFFFFFFFF
            s[4 + col] = (y ^ x ^ (((x | z) << 1) & 0xFFFFFFFF)) & 0xFFFFFFFF
            s[col] = (z ^ y ^ (((x & y) << 3) & 0xFFFFFFFF)) & 0xFFFFFFFF
        if (rnd & 3) == 0:
            s[0], s[1], s[2], s[3] = s[1], s[0], s[3], s[2]
            s[0] ^= (0x9E377900 ^ rnd)
        elif (rnd & 3) == 2:
            s[0], s[1], s[2], s[3] = s[2], s[3], s[0], s[1]
    return b"".join(w.to_bytes(4, "little") for w in s)


def ref_subterranean2_round(bits257):
    s = [bits257[i] ^ ((bits257[(i + 1) % 257] ^ 1) & bits257[(i + 2) % 257]) for i in range(257)]
    s[0] ^= 1
    s = [s[i] ^ s[(i + 3) % 257] ^ s[(i + 8) % 257] for i in range(257)]
    return [s[(12 * i) % 257] for i in range(257)]


def _sat_rc(R: int, D: int):
    x0 = x1 = 0xFE00 | (R << 4) | D
    rcs = []
    for _ in range(R):
        for _ in range(16):
            x0 = ((x0 << 1) ^ (0x1002D if (x0 & 0x8000) else 0)) & 0xFFFF
            x1 = ((x1 << 1) ^ (0x10053 if (x1 & 0x8000) else 0)) & 0xFFFF
        rcs.append(x0 | (x1 << 16))
    return rcs


def ref_saturnin256(pt_bytes: bytes, key_bytes: bytes, domain: int = 1) -> bytes:
    def load32(b, off):
        return b[off] | (b[off + 1] << 8) | (b[off + 16] << 16) | (b[off + 17] << 24)

    def store32(buf, off, val):
        buf[off] = val & 0xFF
        buf[off + 1] = (val >> 8) & 0xFF
        buf[off + 16] = (val >> 16) & 0xFF
        buf[off + 17] = (val >> 24) & 0xFF

    def sbox(a, b, c, d):
        a ^= b & c
        b ^= a | d
        d ^= b | c
        c ^= b & d
        b ^= a | c
        a ^= b | d
        return a, b, c, d

    def swap(a):
        return ((a << 16) | (a >> 16)) & 0xFFFFFFFF

    def mds(x0, x1, x2, x3, x4, x5, x6, x7):
        x0 ^= x4; x1 ^= x5; x2 ^= x6; x3 ^= x7
        x4 ^= x5
        x5 ^= swap(x0); x6 ^= swap(x1); x7 ^= swap(x2); x4 ^= swap(x3)
        x0 ^= x1; x1 ^= x2
        x2 ^= x5; x3 ^= x6; x0 ^= x7; x1 ^= x4
        x5 ^= swap(x2); x6 ^= swap(x3); x7 ^= swap(x0); x4 ^= swap(x1)
        return x0, x1, x2, x3, x4, x5, x6, x7

    def lr4(a, m1, b1, m2, b2):
        return ((((a & m1) << b1) | ((a & (m1 ^ 0xFFFF)) >> (4 - b1))) & 0xFFFF) | \
               ((((a & (m2 << 16)) << b2) | ((a & ((m2 << 16) ^ 0xFFFF0000)) >> (4 - b2))) & 0xFFFF0000)

    def lr16(a, m1, b1, m2, b2):
        return ((((a & m1) << b1) | ((a & (m1 ^ 0xFFFF)) >> (16 - b1))) & 0xFFFF) | \
               ((((a & (m2 << 16)) << b2) | ((a & ((m2 << 16) ^ 0xFFFF0000)) >> (16 - b2))) & 0xFFFF0000)

    k = [load32(key_bytes, 2 * i) for i in range(8)]
    kr = [((v & 0x001F001F) << 11) | ((v >> 5) & 0x07FF07FF) for v in k]
    x = [load32(pt_bytes, 2 * i) ^ k[i] for i in range(8)]
    rc = _sat_rc(10, domain)
    for r in range(5):
        x[0], x[1], x[2], x[3] = sbox(x[0], x[1], x[2], x[3])
        x[4], x[5], x[6], x[7] = sbox(x[4], x[5], x[6], x[7])
        x[1], x[2], x[3], x[0], x[7], x[5], x[4], x[6] = mds(x[1], x[2], x[3], x[0], x[7], x[5], x[4], x[6])
        x[3], x[0], x[1], x[2] = sbox(x[3], x[0], x[1], x[2])
        x[5], x[4], x[6], x[7] = sbox(x[5], x[4], x[6], x[7])
        for i in (0, 1, 2, 3): x[i] = lr4(x[i], 0xFFFF, 0, 0x3333, 2)
        for i in (7, 4, 5, 6): x[i] = lr4(x[i], 0x7777, 1, 0x1111, 3)
        x[0], x[1], x[2], x[3], x[7], x[4], x[5], x[6] = mds(x[0], x[1], x[2], x[3], x[7], x[4], x[5], x[6])
        for i in (2, 3, 0, 1): x[i] = lr4(x[i], 0xFFFF, 0, 0x3333, 2)
        for i in (4, 5, 6, 7): x[i] = lr4(x[i], 0x1111, 3, 0x7777, 1)
        x[2] ^= rc[2 * r]
        for idx, ki in zip((2, 3, 0, 1, 4, 5, 6, 7), range(8)): x[idx] ^= kr[ki]

        x[2], x[3], x[0], x[1] = sbox(x[2], x[3], x[0], x[1])
        x[4], x[5], x[6], x[7] = sbox(x[4], x[5], x[6], x[7])
        x[3], x[0], x[1], x[2], x[7], x[5], x[4], x[6] = mds(x[3], x[0], x[1], x[2], x[7], x[5], x[4], x[6])
        x[1], x[2], x[3], x[0] = sbox(x[1], x[2], x[3], x[0])
        x[5], x[4], x[6], x[7] = sbox(x[5], x[4], x[6], x[7])
        for i in (2, 3, 0, 1): x[i] = lr16(x[i], 0xFFFF, 0, 0x00FF, 8)
        for i in (7, 4, 5, 6): x[i] = lr16(x[i], 0x0FFF, 4, 0x000F, 12)
        x[2], x[3], x[0], x[1], x[7], x[4], x[5], x[6] = mds(x[2], x[3], x[0], x[1], x[7], x[4], x[5], x[6])
        for i in (0, 1, 2, 3): x[i] = lr16(x[i], 0xFFFF, 0, 0x00FF, 8)
        for i in (4, 5, 6, 7): x[i] = lr16(x[i], 0x000F, 12, 0x0FFF, 4)
        x[0] ^= rc[2 * r + 1]
        for i in range(8): x[i] ^= k[i]
    out = bytearray(32)
    for i in range(8):
        store32(out, 2 * i, x[i])
    return bytes(out)


CLYDE_RC = [
    [1, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 0, 0, 0, 1, 1, 0],
    [0, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 1, 0, 1],
    [1, 1, 1, 0, 0, 1, 1, 1],
]


def ref_clyde128_enc(pt_bytes: bytes, key_bytes: bytes, tweak_bytes: bytes) -> bytes:
    def lbox(x, y):
        c = x ^ _rotr32(x, 12); d = y ^ _rotr32(y, 12)
        c ^= _rotr32(c, 3);     d ^= _rotr32(d, 3)
        x = c ^ _rotl32(x, 15); y = d ^ _rotl32(y, 15)
        c = x ^ _rotl32(x, 1);  d = y ^ _rotl32(y, 1)
        x ^= _rotl32(d, 6);     y ^= _rotl32(c, 7)
        x ^= _rotr32(c, 15);    y ^= _rotr32(d, 15)
        return x, y

    s = [int.from_bytes(pt_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    k = [int.from_bytes(key_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    t = [int.from_bytes(tweak_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    s = [s[i] ^ k[i] ^ t[i] for i in range(4)]
    for step in range(6):
        for half in (0, 4):
            c = (s[0] & s[1]) ^ s[2]
            d = (s[3] & s[0]) ^ s[1]
            s[2] = (c & d) ^ s[3]
            s[3] = (c & s[3]) ^ s[0]
            s[0], s[1] = d, c
            s[0], s[1] = lbox(s[0], s[1])
            s[2], s[3] = lbox(s[2], s[3])
            for i in range(4):
                s[i] ^= CLYDE_RC[step][half + i]
        t = [t[2] ^ t[0], t[3] ^ t[1], t[0], t[1]]
        s = [s[i] ^ k[i] ^ t[i] for i in range(4)]
    return b"".join(w.to_bytes(4, "little") for w in s)


def ref_clyde128_dec(ct_bytes: bytes, key_bytes: bytes, tweak_bytes: bytes) -> bytes:
    def inv_lbox(x, y):
        a = x ^ _rotl32(x, 7);  b = y ^ _rotl32(y, 7)
        x ^= _rotl32(a, 1);     y ^= _rotl32(b, 1)
        x ^= _rotl32(a, 12);    y ^= _rotl32(b, 12)
        a = x ^ _rotl32(x, 1);  b = y ^ _rotl32(y, 1)
        x ^= _rotl32(b, 6);     y ^= _rotl32(a, 7)
        a ^= _rotl32(x, 15);    b ^= _rotl32(y, 15)
        return _rotr32(a, 16), _rotr32(b, 16)

    s = [int.from_bytes(ct_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    k = [int.from_bytes(key_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    t = [int.from_bytes(tweak_bytes[4 * i:4 * i + 4], "little") for i in range(4)]
    for step in range(5, -1, -1):
        s = [s[i] ^ k[i] ^ t[i] for i in range(4)]
        t = [t[2], t[3], t[2] ^ t[0], t[3] ^ t[1]]
        for half in (4, 0):
            for i in range(4):
                s[i] ^= CLYDE_RC[step][half + i]
            s[0], s[1] = inv_lbox(s[0], s[1])
            s[2], s[3] = inv_lbox(s[2], s[3])
            d = (s[0] & s[1]) ^ s[2]
            a = (s[1] & d) ^ s[3]
            b = (d & a) ^ s[0]
            s[2] = (a & b) ^ s[1]
            s[0], s[1], s[3] = a, b, d
    s = [s[i] ^ k[i] ^ t[i] for i in range(4)]
    return b"".join(w.to_bytes(4, "little") for w in s)


def _rotl64(v: int, r: int) -> int:
    return ((v << r) | (v >> (64 - r))) & 0xFFFFFFFFFFFFFFFF


def ref_knot256(state_bytes: bytes) -> bytes:
    rc6 = [
        0x01, 0x02, 0x04, 0x08, 0x10, 0x21, 0x03, 0x06, 0x0C, 0x18, 0x31, 0x22,
        0x05, 0x0A, 0x14, 0x29, 0x13, 0x27, 0x0F, 0x1E, 0x3D, 0x3A, 0x34, 0x28,
        0x11, 0x23, 0x07, 0x0E, 0x1C, 0x39, 0x32, 0x24, 0x09, 0x12, 0x25, 0x0B,
        0x16, 0x2D, 0x1B, 0x37, 0x2E, 0x1D, 0x3B, 0x36, 0x2C, 0x19, 0x33, 0x26,
        0x0D, 0x1A, 0x35, 0x2A,
    ]
    x0, x1, x2, x3 = [int.from_bytes(state_bytes[8 * i:8 * i + 8], "little") for i in range(4)]
    M = 0xFFFFFFFFFFFFFFFF
    for r in range(52):
        x0 ^= rc6[r]
        t1 = (~x0) & M
        t3 = x2 ^ (x1 & t1)
        b3 = x3 ^ t3
        t6 = x3 ^ t1
        b2 = (x1 | x2) ^ t6
        t1 = x1 ^ x3
        x0 = t1 ^ (t3 & t6)
        b1 = t3 ^ (b2 & t1)
        x1 = _rotl64(b1, 1)
        x2 = _rotl64(b2, 8)
        x3 = _rotl64(b3, 25)
    return b"".join(w.to_bytes(8, "little") for w in (x0, x1, x2, x3))


# ============================================================================
# 3. Official NIST LWC Known Answer Tests (KATs)
# ============================================================================

KATS = {
    "spongent160_perm": (
        bytes.fromhex("000102030405060708090a0b0c0d0e0f10111213"),
        bytes.fromhex("7c800edf9a560df7cc19f1a2262c7d73267bf77b"),
    ),
    "spongent176_perm": (
        bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415"),
        bytes.fromhex("d26976eb3534b585cdd061e7c6e49b5beed9e8d86626"),
    ),
    "keccak200_perm": (
        bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415161718"),
        bytes.fromhex("7f0340bd5ef9a9ce6c77d141ea9123772d83f040bf231ca51c"),
    ),
    "gimli384_perm": (
        bytes.fromhex(
            "00000000ba79379e7af36e3c466da6da24e7dd781a611517"
            "2edb4cb566558453c8cfbbf15a4af38f22c52a2e264062cc"
        ),
        bytes.fromhex(
            "5ac811ba19d1ba9180e80c38682c4cd2eaffce3e1c927a27"
            "bda0734fd89c5adaf073b684f72fe53449ef2b9ed6b81bf4"
        ),
    ),
    "subterranean2_round": (
        bytes.fromhex(
            "81bbd3e3a19d4e80ac00fef58f220fbc1c8440378f494371846948310bf0a57101"
        ),
        bytes.fromhex(
            "b57c2a14e0a80244113d31af4b91d0e27c809d13d9336718ce84a103f007659c00"
        ),
    ),
    "saturnin256_d1_zero": (
        bytes(32),
        bytes(32),
        bytes.fromhex("a99a26b918e00fc78020a5aaa3f6664f18f01bca70a415d7f795516e2fe1e514"),
    ),
    "saturnin256_d3_ref": (
        bytes.fromhex("11913867484e4b8ea759f19dbcf4241b0f659d00a88a41bab6780f9a57d79492"),
        bytes.fromhex("4479650b43a04bc09dae858bd2d9701c9fb6fb15b60b47ceb392f9b23d728d1e"),
        bytes.fromhex("a87c318db5668e840ebd66b9720a781db4060712b2e6945de067acf491f6bafd"),
    ),
    "clyde128": (
        bytes.fromhex("d08440223680404fa209b21cf7ff86a6"),
        bytes.fromhex("c65af8ddcf9d4a70b7202e959b4bfdb7"),
        bytes.fromhex("9cc976bd0c21484c9d19f927b1aa3fe1"),
        bytes.fromhex("6b73fa3e9a5a89952cd29d3ee2038501"),
    ),
    "knot256_perm": (
        bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"),
        bytes.fromhex("0c8601e97f5930fde23c45a603057f850ea56d6ec58467d3a425e735a3856609"),
    ),
}


def verify_functional(name: str, n_in: int, gates, outputs, rng: random.Random) -> bool:
    sbox_map = {
        "spongent_sbox_a4_ad2_g15_gd5": SPONGENT_SBOX,
        "saturnin_sbox_min_and_a5_ad3_g20_gd7": SATURNIN_CORE_SBOX,
        "saturnin_sbox_min_ad_a6_ad2_g20_gd6": SATURNIN_CORE_SBOX,
        "clyde128_inv_sbox_a4_ad2_g11_gd6": CLYDE_INV_SBOX,
        "knot_sbox_a4_ad2_g14_gd5": KNOT_SBOX,
    }
    if name in sbox_map:
        lut = sbox_map[name]
        in_vecs = [[(x >> i) & 1 for i in range(4)] for x in range(16)]
        got_vecs = unpack_vectors(eval_slp_batch(4, gates, outputs, pack_vectors(in_vecs, 4), 16), 16)
        for x in range(16):
            val = sum(got_vecs[x][i] << i for i in range(4))
            if val != lut[x]:
                return False
        return True

    # Build KAT + 128 random vectors
    in_vecs = []
    exp_vecs = []

    if name in ("spongent160_perm", "spongent176_perm"):
        nbits = 160 if name == "spongent160_perm" else 176
        nbytes = nbits // 8
        ki, ko = KATS[name]
        assert ref_spongent(ki, nbits) == ko
        in_vecs.append(bytes_to_bits_le(ki))
        exp_vecs.append(bytes_to_bits_le(ko))
        for _ in range(128):
            b = bytes(rng.getrandbits(8) for _ in range(nbytes))
            in_vecs.append(bytes_to_bits_le(b))
            exp_vecs.append(bytes_to_bits_le(ref_spongent(b, nbits)))
    elif name == "keccak200_perm":
        ki, ko = KATS[name]
        assert ref_keccak200(ki) == ko
        in_vecs.append(bytes_to_bits_le(ki))
        exp_vecs.append(bytes_to_bits_le(ko))
        for _ in range(128):
            b = bytes(rng.getrandbits(8) for _ in range(25))
            in_vecs.append(bytes_to_bits_le(b))
            exp_vecs.append(bytes_to_bits_le(ref_keccak200(b)))
    elif name == "gimli384_perm":
        ki, ko = KATS[name]
        assert ref_gimli384(ki) == ko
        in_vecs.append(bytes_to_bits_le(ki))
        exp_vecs.append(bytes_to_bits_le(ko))
        for _ in range(128):
            b = bytes(rng.getrandbits(8) for _ in range(48))
            in_vecs.append(bytes_to_bits_le(b))
            exp_vecs.append(bytes_to_bits_le(ref_gimli384(b)))
    elif name == "subterranean2_round":
        ki, ko = KATS[name]
        ki_bits = bytes_to_bits_le(ki)[:257]
        ko_bits = bytes_to_bits_le(ko)[:257]
        assert ref_subterranean2_round(ki_bits) == ko_bits
        in_vecs.append(ki_bits)
        exp_vecs.append(ko_bits)
        for _ in range(128):
            v = [rng.getrandbits(1) for _ in range(257)]
            in_vecs.append(v)
            exp_vecs.append(ref_subterranean2_round(v))
    elif name in ("saturnin256_enc_min_and", "saturnin256_enc_min_ad"):
        pt3, key3, ct3 = KATS["saturnin256_d3_ref"]
        assert ref_saturnin256(pt3, key3, domain=3) == ct3
        pt0, key0, ct0 = KATS["saturnin256_d1_zero"]
        assert ref_saturnin256(pt0, key0, domain=1) == ct0
        in_vecs.append(bytes_to_bits_le(pt0 + key0))
        exp_vecs.append(bytes_to_bits_le(ct0))
        for _ in range(128):
            pt = bytes(rng.getrandbits(8) for _ in range(32))
            ky = bytes(rng.getrandbits(8) for _ in range(32))
            in_vecs.append(bytes_to_bits_le(pt + ky))
            exp_vecs.append(bytes_to_bits_le(ref_saturnin256(pt, ky, domain=1)))
    elif name == "clyde128_enc":
        pt, ky, tw, ct = KATS["clyde128"]
        assert ref_clyde128_enc(pt, ky, tw) == ct
        in_vecs.append(bytes_to_bits_le(pt + ky + tw))
        exp_vecs.append(bytes_to_bits_le(ct))
        for _ in range(128):
            p = bytes(rng.getrandbits(8) for _ in range(16))
            k = bytes(rng.getrandbits(8) for _ in range(16))
            t = bytes(rng.getrandbits(8) for _ in range(16))
            in_vecs.append(bytes_to_bits_le(p + k + t))
            exp_vecs.append(bytes_to_bits_le(ref_clyde128_enc(p, k, t)))
    elif name in ("clyde128_dec_min_ad", "clyde128_dec_min_gates"):
        pt, ky, tw, ct = KATS["clyde128"]
        assert ref_clyde128_dec(ct, ky, tw) == pt
        in_vecs.append(bytes_to_bits_le(ct + ky + tw))
        exp_vecs.append(bytes_to_bits_le(pt))
        for _ in range(128):
            c = bytes(rng.getrandbits(8) for _ in range(16))
            k = bytes(rng.getrandbits(8) for _ in range(16))
            t = bytes(rng.getrandbits(8) for _ in range(16))
            in_vecs.append(bytes_to_bits_le(c + k + t))
            exp_vecs.append(bytes_to_bits_le(ref_clyde128_dec(c, k, t)))
    elif name == "knot256_perm":
        ki, ko = KATS[name]
        assert ref_knot256(ki) == ko
        in_vecs.append(bytes_to_bits_le(ki))
        exp_vecs.append(bytes_to_bits_le(ko))
        for _ in range(128):
            b = bytes(rng.getrandbits(8) for _ in range(32))
            in_vecs.append(bytes_to_bits_le(b))
            exp_vecs.append(bytes_to_bits_le(ref_knot256(b)))
    else:
        raise ValueError(f"Unknown circuit name: {name}")

    n_lanes = len(in_vecs)
    got_vecs = unpack_vectors(eval_slp_batch(n_in, gates, outputs, pack_vectors(in_vecs, n_in), n_lanes), n_lanes)
    return got_vecs == exp_vecs


def main():
    index = json.loads(INDEX_PATH.read_text())
    rng = random.Random(20261214)
    all_ok = True

    for entry in index:
        name = entry["name"]
        slp_path = ROOT / entry["slp"]
        n_in, gates, outputs = parse_slp(slp_path)
        metrics = compute_metrics(n_in, gates, outputs)

        # 1. Exact metric check vs index.json
        for k, v in metrics.items():
            if entry[k] != v:
                print(f"[FAIL] {name}: metric {k} mismatch: index={entry[k]} actual={v}")
                all_ok = False
        if metrics["not"] != 0 or metrics["dead_gates"] != 0:
            print(f"[FAIL] {name}: NOT={metrics['not']} dead={metrics['dead_gates']}")
            all_ok = False

        # 2. Functional KAT + 128-random (or exhaustive 16/16) check
        if not verify_functional(name, n_in, gates, outputs, rng):
            print(f"[FAIL] {name}: functional verification failed")
            all_ok = False
            continue

        # 3. Fail-closed last-gate mutation control
        mut_gates = list(gates)
        last_op, la, lb = mut_gates[-1]
        mut_op = "XNOR" if last_op == "XOR" else "XOR"
        mut_gates[-1] = (mut_op, la, lb)
        if verify_functional(name, n_in, mut_gates, outputs, random.Random(7)):
            print(f"[FAIL] {name}: mutation control did NOT fail!")
            all_ok = False
            continue

        print(f"[PASS] {name:36s} G={metrics['total_gates']:5d} A={metrics['and']:5d} "
              f"X={metrics['xor']:5d} XN={metrics['xnor']:4d} NOT=0 GD={metrics['gate_depth']:3d} "
              f"AD={metrics['and_depth']:3d} dead=0 (KAT+128rand+mutOK)")

    if not all_ok:
        print("VERIFY FAIL")
        sys.exit(1)
    print(f"ALL {len(index)} CIRCUITS VERIFIED 100% (KAT + 128 random / exhaustive + mutation control).")


if __name__ == "__main__":
    main()
