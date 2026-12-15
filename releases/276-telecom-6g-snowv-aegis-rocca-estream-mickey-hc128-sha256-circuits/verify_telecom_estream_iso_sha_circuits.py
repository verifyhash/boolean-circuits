#!/usr/bin/env python3
"""Standalone zero-dependency verifier for the 35 zero-NOT Boolean (.slp) circuits
covering FIPS 180-4 (SHA-256, SHA-512), 5G/6G Telecom (SNOW-V, Rocca-S),
IETF CFRG (AEGIS-128L, AEGIS-256), eSTREAM (MICKEY 2.0, HC-128), and
ISO/IEC 29192-5 / Lightweight Hash (Lesamnta-LW, U/D/S/C-Quark).
"""
import hashlib
import json
import pathlib
import random
import sys
import time

BASE = pathlib.Path(__file__).resolve().parent
CIRC_DIR = BASE / "circuits"

# ---------------------------------------------------------------------------
# Strict SLP Parser, Metric Auditor, Bit-Sliced Evaluator & Mutation Control
# ---------------------------------------------------------------------------
class SLPCircuit:
    def __init__(self, path: pathlib.Path):
        self.path = path
        self.name = path.stem
        lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip() and not ln.strip().startswith("#")]
        assert lines[0].startswith("INPUTS "), f"{self.name}: missing INPUTS"
        assert lines[-1].startswith("OUTPUTS "), f"{self.name}: missing OUTPUTS"
        in_names = lines[0].split()[1:]
        self.n_in = len(in_names)
        wmap = {}
        for i, nm in enumerate(in_names):
            assert nm == f"x{i}", f"{self.name}: non-canonical input {nm}"
            wmap[nm] = i

        gates = []
        n_and = n_xor = n_xnor = 0
        gd = [0] * (self.n_in + len(lines) - 2)
        ad = [0] * (self.n_in + len(lines) - 2)
        for idx, ln in enumerate(lines[1:-1]):
            parts = ln.split()
            assert len(parts) == 5 and parts[1] == "=", f"{self.name}: bad gate line '{ln}'"
            dst, _, op, sa, sb = parts
            assert dst == f"t{idx}", f"{self.name}: non-topological wire {dst}"
            assert op in ("AND", "XOR", "XNOR"), f"{self.name}: disallowed gate op '{op}' (0 NOT required)"
            assert sa in wmap and sb in wmap, f"{self.name}: undefined operand in '{ln}'"
            a, b = wmap[sa], wmap[sb]
            wid = self.n_in + idx
            wmap[dst] = wid
            gates.append((op, a, b))
            gd[wid] = max(gd[a], gd[b]) + 1
            if op == "AND":
                n_and += 1
                ad[wid] = max(ad[a], ad[b]) + 1
            elif op == "XOR":
                n_xor += 1
                ad[wid] = max(ad[a], ad[b])
            else:
                n_xnor += 1
                ad[wid] = max(ad[a], ad[b])

        out_names = lines[-1].split()[1:]
        self.outs = [wmap[nm] for nm in out_names]
        self.n_out = len(self.outs)
        self.gates = gates

        # Dead-gate audit via backward reachability
        used = set(self.outs)
        for gi in range(len(gates) - 1, -1, -1):
            wid = self.n_in + gi
            if wid in used:
                _, a, b = gates[gi]
                used.add(a)
                used.add(b)
        dead = sum(1 for gi in range(len(gates)) if (self.n_in + gi) not in used)
        assert dead == 0, f"{self.name}: {dead} dead gates found"

        basis = "{XOR}" if (n_and == 0 and n_xnor == 0) else ("{AND, XOR}" if n_xnor == 0 else "{AND, XOR, XNOR}")
        self.metrics = {
            "inputs": self.n_in,
            "outputs": self.n_out,
            "and": n_and,
            "xor": n_xor,
            "xnor": n_xnor,
            "not": 0,
            "total": len(gates),
            "gd": max((gd[w] for w in self.outs), default=0),
            "ad": max((ad[w] for w in self.outs), default=0),
            "basis": basis,
        }

    def eval_bitsliced(self, in_lanes, mask: int, mutate_last: bool = False):
        """Evaluate K vectors simultaneously (bit k of each int = lane k, mask = (1<<K)-1)."""
        vals = [0] * (self.n_in + len(self.gates))
        vals[:self.n_in] = in_lanes
        n_in = self.n_in
        last_gi = len(self.gates) - 1
        for gi, (op, a, b) in enumerate(self.gates):
            if mutate_last and gi == last_gi:
                op = "XOR" if op == "AND" else ("XNOR" if op == "XOR" else "XOR")
            if op == "AND":
                vals[n_in + gi] = vals[a] & vals[b]
            elif op == "XOR":
                vals[n_in + gi] = vals[a] ^ vals[b]
            else:
                vals[n_in + gi] = (vals[a] ^ vals[b] ^ mask)
        return [vals[w] for w in self.outs]

    def eval_single(self, bits):
        return self.eval_bitsliced(bits, 1, False)

# ---------------------------------------------------------------------------
# Bit-Packing Helpers
# ---------------------------------------------------------------------------
def int_to_bits(val: int, w: int):
    return [(val >> i) & 1 for i in range(w)]

def bits_to_int(bits):
    v = 0
    for i, b in enumerate(bits):
        v |= (b & 1) << i
    return v

def bytes_to_bits_lsb(data: bytes):
    out = []
    for b in data:
        for i in range(8):
            out.append((b >> i) & 1)
    return out

def bits_to_bytes_lsb(bits) -> bytes:
    out = bytearray(len(bits) // 8)
    for i in range(len(out)):
        v = 0
        for j in range(8):
            v |= (bits[8*i + j] & 1) << j
        out[i] = v
    return bytes(out)

def pack_batch(vectors, n_in):
    """Pack list of bit-vectors (length n_in) into n_in ints of K bits."""
    lanes = [0] * n_in
    for k, vec in enumerate(vectors):
        bit = 1 << k
        for i, v in enumerate(vec):
            if v:
                lanes[i] |= bit
    return lanes, (1 << len(vectors)) - 1

def unpack_batch(out_lanes, k_count):
    res = [[0] * len(out_lanes) for _ in range(k_count)]
    for oi, lane in enumerate(out_lanes):
        for k in range(k_count):
            res[k][oi] = (lane >> k) & 1
    return res

# ---------------------------------------------------------------------------
# Primary-Source Mathematical Specifications for Independent Reference Checks
# ---------------------------------------------------------------------------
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

K256 = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,
]
H256_IV = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]
K512 = [
    0x428a2f98d728ae22,0x7137449123ef65cd,0xb5c0fbcfec4d3b2f,0xe9b5dba58189dbbc,
    0x3956c25bf348b538,0x59f111f1b605d019,0x923f82a4af194f9b,0xab1c5ed5da6d8118,
    0xd807aa98a3030242,0x12835b0145706fbe,0x243185be4ee4b28c,0x550c7dc3d5ffb4e2,
    0x72be5d74f27b896f,0x80deb1fe3b1696b1,0x9bdc06a725c71235,0xc19bf174cf692694,
    0xe49b69c19ef14ad2,0xefbe4786384f25e3,0x0fc19dc68b8cd5b5,0x240ca1cc77ac9c65,
    0x2de92c6f592b0275,0x4a7484aa6ea6e483,0x5cb0a9dcbd41fbd4,0x76f988da831153b5,
    0x983e5152ee66dfab,0xa831c66d2db43210,0xb00327c898fb213f,0xbf597fc7beef0ee4,
    0xc6e00bf33da88fc2,0xd5a79147930aa725,0x06ca6351e003826f,0x142929670a0e6e70,
    0x27b70a8546d22ffc,0x2e1b21385c26c926,0x4d2c6dfc5ac42aed,0x53380d139d95b3df,
    0x650a73548baf63de,0x766a0abb3c77b2a8,0x81c2c92e47edaee6,0x92722c851482353b,
    0xa2bfe8a14cf10364,0xa81a664bbc423001,0xc24b8b70d0f89791,0xc76c51a30654be30,
    0xd192e819d6ef5218,0xd69906245565a910,0xf40e35855771202a,0x106aa07032bbd1b8,
    0x19a4c116b8d2d0c8,0x1e376c085141ab53,0x2748774cdf8eeb99,0x34b0bcb5e19b48a8,
    0x391c0cb3c5c95a63,0x4ed8aa4ae3418acb,0x5b9cca4f7763e373,0x682e6ff3d6b2b8a3,
    0x748f82ee5defb2fc,0x78a5636f43172f60,0x84c87814a1f0ab72,0x8cc702081a6439ec,
    0x90befffa23631e28,0xa4506cebde82bde9,0xbef9a3f7b2c67915,0xc67178f2e372532b,
    0xca273eceea26619c,0xd186b8c721c0c207,0xeada7dd6cde0eb1e,0xf57d4f7fee6ed178,
    0x06f067aa72176fba,0x0a637dc5a2c898a6,0x113f9804bef90dae,0x1b710b35131c471b,
    0x28db77f523047d84,0x32caab7b40c72493,0x3c9ebe0a15c9bebc,0x431d67c49c100d4c,
    0x4cc5d4becb3e42b6,0x597f299cfc657e2a,0x5fcb6fab3ad6faec,0x6c44198c4a475817,
]
H512_IV = [
    0x6a09e667f3bcc908,0xbb67ae8584caa73b,0x3c6ef372fe94f82b,0xa54ff53a5f1d36f1,
    0x510e527fade682d1,0x9b05688c2b3e6c1f,0x1f83d9abfb41bd6b,0x5be0cd19137e2179,
]
LESAMNTA_C = [
    0xa432337f,0x945e1f8f,0x92539a11,0x24b90062,0x6971c64c,0xd6e3f449,0x2c2f0da9,0x33769295,
    0xeb506df2,0x708cebfe,0xb83ab7bf,0x97df0f17,0x9223b802,0x7fa29140,0x0ff45228,0x01fe8a45,
    0xed016ee8,0x1da02ddd,0xee8aba1b,0x46c4c223,0x53cd0d24,0xd1b46d24,0xc1fb4124,0xc3f2a4a4,
    0xc3b39814,0xc3bbbf82,0x759191b0,0x0eb23236,0xb7fd6c86,0xa0d48750,0x141a90ea,0x6f65b45d,
    0xe0d2092b,0x470fd445,0xe5df4528,0x1cbbe8a5,0xeea9c2b4,0xc618f4d6,0xaee8345a,0x783be0cb,
    0x5412e979,0x3c712e0f,0x87567c21,0x2619bca4,0xdf0efb14,0xc02c13e2,0x75e3643c,0xd571a007,
    0x9a766de0,0x134ecdbc,0xd9a41537,0x9becdb46,0xa556b1a8,0x14aad635,0xefabe566,0xabde566c,
    0xceb6064d,0xf4e87f69,0x286e7ccd,0xe8337039,0x2bf51d27,0x85a6fa44,0xcb7913c8,0x196f2279,
]

def ror(x, n, W):
    m = (1 << W) - 1
    return ((x >> n) | (x << (W - n))) & m

def rol(x, n, W):
    m = (1 << W) - 1
    return ((x << n) | (x >> (W - n))) & m

def xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if (a & 0x80) else (a << 1) & 0xff

def aes_round_ref(x: bytes, rk: bytes = bytes(16)) -> bytes:
    s = [AES_SBOX[b] for b in x]
    sr = [s[0],s[5],s[10],s[15], s[4],s[9],s[14],s[3], s[8],s[13],s[2],s[7], s[12],s[1],s[6],s[11]]
    out = bytearray(16)
    for c in range(4):
        a0, a1, a2, a3 = sr[4*c], sr[4*c+1], sr[4*c+2], sr[4*c+3]
        t = a0 ^ a1 ^ a2 ^ a3
        out[4*c+0] = a0 ^ t ^ xtime(a0 ^ a1) ^ rk[4*c+0]
        out[4*c+1] = a1 ^ t ^ xtime(a1 ^ a2) ^ rk[4*c+1]
        out[4*c+2] = a2 ^ t ^ xtime(a2 ^ a3) ^ rk[4*c+2]
        out[4*c+3] = a3 ^ t ^ xtime(a3 ^ a0) ^ rk[4*c+3]
    return bytes(out)

def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))

def sha_compress_ref(H, M, variant):
    W, R, K = (32, 64, K256) if variant == "sha256" else (64, 80, K512)
    mask = (1 << W) - 1
    Wm = list(M)
    for t in range(16, R):
        if variant == "sha256":
            s0 = ror(Wm[t-15],7,32) ^ ror(Wm[t-15],18,32) ^ (Wm[t-15] >> 3)
            s1 = ror(Wm[t-2],17,32) ^ ror(Wm[t-2],19,32) ^ (Wm[t-2] >> 10)
        else:
            s0 = ror(Wm[t-15],1,64) ^ ror(Wm[t-15],8,64) ^ (Wm[t-15] >> 7)
            s1 = ror(Wm[t-2],19,64) ^ ror(Wm[t-2],61,64) ^ (Wm[t-2] >> 6)
        Wm.append((s1 + Wm[t-7] + s0 + Wm[t-16]) & mask)
    a,b,c,d,e,f,g,h = H
    for t in range(R):
        if variant == "sha256":
            S1 = ror(e,6,32) ^ ror(e,11,32) ^ ror(e,25,32)
            S0 = ror(a,2,32) ^ ror(a,13,32) ^ ror(a,22,32)
        else:
            S1 = ror(e,14,64) ^ ror(e,18,64) ^ ror(e,41,64)
            S0 = ror(a,28,64) ^ ror(a,34,64) ^ ror(a,39,64)
        ch = (e & f) ^ ((~e & mask) & g)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t1 = (h + S1 + ch + K[t] + Wm[t]) & mask
        t2 = (S0 + maj) & mask
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & mask, c, b, a, (t1 + t2) & mask
    return [(H[i] + v) & mask for i, v in enumerate([a,b,c,d,e,f,g,h])]

# Reference dispatch for random-vector verification of every circuit
RTAPS_STR = "101111001001100100111100100100000000110011001100010101010101101111100011000000111100001111110111100"
COMP0_STR = "00011000101111010010101010101101001000000010101010000101001111001010111111111010111111010100000011"
COMP1_STR = "10110010111100101000110101110111100011010111000010001011100011111101011101111000100001110001001100"
FB0_STR   = "1111010111111110010111111111100110000001110010010101001011110101010000000001101000110111001110011000"
FB1_STR   = "1110111000011101001100010011001011000110000011011000100010010010110101001010001111011111000000100001"
R_MASK = [1] + [int(RTAPS_STR[j-1]) for j in range(1, 100)]
COMP0  = [0] + [int(COMP0_STR[j-1]) for j in range(1, 99)] + [0]
COMP1  = [0] + [int(COMP1_STR[j-1]) for j in range(1, 99)] + [0]
FB0    = [int(FB0_STR[j]) for j in range(100)]
FB1    = [int(FB1_STR[j]) for j in range(100)]

QUARK_PARAMS = {
    "uquark_step8": dict(
        n_len=68, l_len=10, steps=8,
        x_lin=(0,9,14,21,28,33,37,45,52,55,50), x_nl=(9,15,21,28,33,37,45,52,55,59),
        y_lin=(0,7,16,20,30,35,37,42,51,54,49), y_nl=(7,15,20,30,35,37,42,51,54,58),
        l_taps=(0,3),
        h_nl_taps=(('Y',3),('X',25),('X',46),('X',55),('Y',59)),
        h_lin_taps=(('X',25),('Y',59),('X',1),('Y',2),('X',4),('Y',10),('X',31),('Y',43),('X',56)),
    ),
    "dquark_step8": dict(
        n_len=88, l_len=10, steps=8,
        x_lin=(0,11,18,27,36,42,47,58,67,71,64), x_nl=(11,19,27,36,42,47,58,67,71,79),
        y_lin=(0,9,20,25,38,44,47,54,67,69,63), y_nl=(9,19,25,38,44,47,54,67,69,78),
        l_taps=(0,3),
        h_nl_taps=(('Y',4),('X',35),('X',57),('X',68),('Y',79)),
        h_lin_taps=(('X',35),('Y',79),('X',1),('Y',2),('X',5),('Y',12),('X',40),('Y',55),('X',72),('Y',24),('X',48),('Y',61)),
    ),
    "squark_step16": dict(
        n_len=128, l_len=10, steps=16,
        x_lin=(0,16,26,39,52,61,69,84,97,103,94), x_nl=(16,28,39,52,61,69,84,97,103,111),
        y_lin=(0,13,30,37,56,65,69,79,96,101,92), y_nl=(13,28,37,56,65,69,79,96,101,109),
        l_taps=(0,3),
        h_nl_taps=(('Y',8),('X',47),('X',72),('X',100),('Y',111)),
        h_lin_taps=(('X',47),('Y',111),('X',1),('Y',3),('X',7),('Y',18),('X',58),('Y',80),('X',105),('Y',34),('Y',71),('X',90),('Y',91)),
    ),
    "cquark_step16": dict(
        n_len=192, l_len=16, steps=16,
        x_lin=(0,13,34,65,77,94,109,127,145,157,140), x_nl=(13,47,65,77,94,109,127,145,157,159),
        y_lin=(0,21,57,60,94,112,125,133,152,157,146), y_nl=(21,36,60,94,112,125,133,152,157,159),
        l_taps=(0,2,3,5),
        h_nl_taps=(('Y',3),('X',25),('X',46),('X',55),('Y',59)),
        h_lin_taps=(('X',25),('Y',59),('X',4),('X',28),('X',40),('X',85),('X',112),('X',141),('X',146),('X',152),
                    ('Y',2),('Y',33),('Y',60),('Y',62),('Y',87),('Y',99),('Y',138),('Y',148)),
    ),
}

def quark_fg_ref(xs):
    x0,x1,x2,x3,x4,x5,x6,x7,x8,x9 = xs
    return ((x9&x8)^(x5&x4)^(x1&x0)^(x8&x7&x6)^(x4&x3&x2)^
            (x9&x6&x3&x0)^(x8&x7&x5&x4)^(x9&x8&x2&x1)^
            (x9&x8&x7&x6&x5)^(x4&x3&x2&x1&x0)^(x7&x6&x5&x4&x3&x2))

def quark_h_ref(a,b,c,d,e,l):
    return (a&d)^(c&d)^(d&e)^(a&b&c)^(a&c&d)^(a&c&e)^(b&c&e&l)^(b&l)

def ref_eval(name: str, bits):
    if name == "aes_sbox_bp":
        return int_to_bits(AES_SBOX[bits_to_int(bits)], 8)
    if name == "aes_enc_round":
        b = bits_to_bytes_lsb(bits)
        return bytes_to_bits_lsb(aes_round_ref(b[:16], b[16:]))
    if name == "sha256_ch_maj":
        w = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(6)]
        e,f,g,a,b,c = w
        ch = (e & f) ^ ((~e & 0xffffffff) & g)
        maj = (a & b) ^ (a & c) ^ (b & c)
        return int_to_bits(ch, 32) + int_to_bits(maj, 32)
    if name in ("sha256_round_minand", "sha256_round_minad"):
        a,b,c,d,e,f,g,h,wt,kt = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(10)]
        S1 = ror(e,6,32)^ror(e,11,32)^ror(e,25,32)
        S0 = ror(a,2,32)^ror(a,13,32)^ror(a,22,32)
        ch = (e & f) ^ ((~e & 0xffffffff) & g)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t1 = (h + S1 + ch + kt + wt) & 0xffffffff
        t2 = (S0 + maj) & 0xffffffff
        out = [(t1+t2)&0xffffffff, a, b, c, (d+t1)&0xffffffff, e, f, g]
        return [bt for w in out for bt in int_to_bits(w, 32)]
    if name in ("sha256_compress_minand", "sha256_compress_minad"):
        ws = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(24)]
        out = sha_compress_ref(ws[:8], ws[8:], "sha256")
        return [bt for w in out for bt in int_to_bits(w, 32)]
    if name == "sha256_fixediv_minand":
        M = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(16)]
        out = sha_compress_ref(H256_IV, M, "sha256")
        return [bt for w in out for bt in int_to_bits(w, 32)]
    if name in ("sha512_compress_minand", "sha512_compress_minad"):
        ws = [bits_to_int(bits[64*i:64*(i+1)]) for i in range(24)]
        out = sha_compress_ref(ws[:8], ws[8:], "sha512")
        return [bt for w in out for bt in int_to_bits(w, 64)]
    if name == "snowv_lfsr_step8":
        A = [bits_to_int(bits[16*i:16*(i+1)]) for i in range(16)]
        B = [bits_to_int(bits[256+16*i:256+16*(i+1)]) for i in range(16)]
        mx = lambda v, c: (((v<<1)&0xffff)^c) if (v&0x8000) else ((v<<1)&0xffff)
        mxi = lambda v, c: ((v>>1)^c) if (v&1) else (v>>1)
        for _ in range(8):
            na = mx(A[0],0x990f) ^ A[1] ^ mxi(A[8],0xcc87) ^ B[0]
            nb = mx(B[0],0xc963) ^ B[3] ^ mxi(B[8],0xe4b1) ^ A[0]
            A = A[1:] + [na]; B = B[1:] + [nb]
        return [bt for w in A+B for bt in int_to_bits(w, 16)]
    if name in ("snowv_fsm_step_minand", "snowv_fsm_step_minad"):
        ws = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(20)]
        T1, T2, R1, R2, R3 = ws[0:4], ws[4:8], ws[8:12], ws[12:16], ws[16:20]
        Z = [((T2[i] + R1[i]) & 0xffffffff) ^ R2[i] for i in range(4)]
        R1p = [((T1[i] ^ R3[i]) + R2[i]) & 0xffffffff for i in range(4)]
        b = b"".join(w.to_bytes(4, "little") for w in R1p)
        R1n = bytes(b[(o%4)*4 + (o//4)] for o in range(16))
        R2b = b"".join(w.to_bytes(4, "little") for w in R2)
        R1b = b"".join(w.to_bytes(4, "little") for w in R1)
        R3n = aes_round_ref(R2b, bytes(16))
        R2n = aes_round_ref(R1b, bytes(16))
        Zb = b"".join(w.to_bytes(4, "little") for w in Z)
        return bytes_to_bits_lsb(Zb + R1n + R2n + R3n)
    if name == "rocca_s_round":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(7)]
        X0, X1 = b[112:128], b[128:144]
        Sn = [xor_bytes(S[6],S[1]), aes_round_ref(S[0],X0), aes_round_ref(S[1],S[0]),
              aes_round_ref(S[2],S[6]), aes_round_ref(S[3],X1), aes_round_ref(S[4],S[3]), aes_round_ref(S[5],S[4])]
        return bytes_to_bits_lsb(b"".join(Sn))
    if name == "rocca_s_keystream":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(7)]
        return bytes_to_bits_lsb(aes_round_ref(xor_bytes(S[3],S[5]),S[0]) + aes_round_ref(xor_bytes(S[4],S[6]),S[2]))
    if name == "aegis128l_state_update":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(8)]
        M0, M1 = b[128:144], b[144:160]
        Sn = [aes_round_ref(S[7],xor_bytes(S[0],M0)), aes_round_ref(S[0],S[1]), aes_round_ref(S[1],S[2]),
              aes_round_ref(S[2],S[3]), aes_round_ref(S[3],xor_bytes(S[4],M1)), aes_round_ref(S[4],S[5]),
              aes_round_ref(S[5],S[6]), aes_round_ref(S[6],S[7])]
        return bytes_to_bits_lsb(b"".join(Sn))
    if name == "aegis128l_keystream":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(8)]
        z0 = bytes(S[1][i]^S[6][i]^(S[2][i]&S[3][i]) for i in range(16))
        z1 = bytes(S[2][i]^S[5][i]^(S[6][i]&S[7][i]) for i in range(16))
        return bytes_to_bits_lsb(z0 + z1)
    if name == "aegis256_state_update":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(6)]
        M = b[96:112]
        Sn = [aes_round_ref(S[5],xor_bytes(S[0],M)), aes_round_ref(S[0],S[1]), aes_round_ref(S[1],S[2]),
              aes_round_ref(S[2],S[3]), aes_round_ref(S[3],S[4]), aes_round_ref(S[4],S[5])]
        return bytes_to_bits_lsb(b"".join(Sn))
    if name == "aegis256_keystream":
        b = bits_to_bytes_lsb(bits)
        S = [b[16*i:16*(i+1)] for i in range(6)]
        z = bytes(S[1][i]^S[4][i]^S[5][i]^(S[2][i]&S[3][i]) for i in range(16))
        return bytes_to_bits_lsb(z)
    if name in ("mickey2_clock_kg", "mickey2_clock_mix"):
        mixing = 1 if name == "mickey2_clock_mix" else 0
        R, S = list(bits[:100]), list(bits[100:200])
        inp = bits[200] if mixing else 0
        cbr = S[34] ^ R[67]; cbs = S[67] ^ R[33]; z = R[0] ^ S[0]
        fb_r = inp ^ (S[50] & mixing) ^ R[99]
        Rn = [fb_r ^ (cbr & R[0])] + [R[j-1] ^ (fb_r if R_MASK[j] else 0) ^ (cbr & R[j]) for j in range(1,100)]
        fb_s = inp ^ S[99]
        Sn = [(FB1[0] if cbs else FB0[0]) & fb_s]
        for j in range(1,99):
            Sn.append(S[j-1] ^ ((S[j]^COMP0[j]) & (S[j+1]^COMP1[j])) ^ ((FB1[j] if cbs else FB0[j]) & fb_s))
        Sn.append(S[98] ^ ((FB1[99] if cbs else FB0[99]) & fb_s))
        return (Rn + Sn) if mixing else (Rn + Sn + [z])
    if name in ("hc128_g1_minand", "hc128_g1_minad"):
        x,y,z = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(3)]
        return int_to_bits(((ror(x,10,32)^ror(z,23,32)) + ror(y,8,32)) & 0xffffffff, 32)
    if name in ("hc128_p_update_minand", "hc128_p_update_minad"):
        p,x,y,z = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(4)]
        return int_to_bits((p + ((ror(x,10,32)^ror(z,23,32)) + ror(y,8,32))) & 0xffffffff, 32)
    if name == "hc128_q_update_minad":
        q,x,y,z = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(4)]
        return int_to_bits((q + ((rol(x,10,32)^rol(z,23,32)) + rol(y,8,32))) & 0xffffffff, 32)
    if name == "hc128_w_step_minand":
        w2,w7,w15,w16 = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(4)]
        f1 = ror(w15,7,32)^ror(w15,18,32)^(w15>>3)
        f2 = ror(w2,17,32)^ror(w2,19,32)^(w2>>10)
        return int_to_bits((f2 + w7 + f1 + w16) & 0xffffffff, 32)
    if name == "lesamnta_lw_q":
        w = bits_to_int(bits)
        s = [AES_SBOX[(w>>24)&0xff], AES_SBOX[(w>>16)&0xff], AES_SBOX[(w>>8)&0xff], AES_SBOX[w&0xff]]
        t = s[0]^s[1]^s[2]^s[3]
        o = [s[0]^t^xtime(s[0]^s[1]), s[1]^t^xtime(s[1]^s[2]), s[2]^t^xtime(s[2]^s[3]), s[3]^t^xtime(s[3]^s[0])]
        return int_to_bits((o[0]<<24)|(o[1]<<16)|(o[2]<<8)|o[3], 32)
    if name == "lesamnta_lw_round":
        ws = [bits_to_int(bits[32*i:32*(i+1)]) for i in range(13)]
        blk, kv, rc = ws[:8], ws[8:12], ws[12]
        def qf(w):
            s = [AES_SBOX[(w>>24)&0xff], AES_SBOX[(w>>16)&0xff], AES_SBOX[(w>>8)&0xff], AES_SBOX[w&0xff]]
            t = s[0]^s[1]^s[2]^s[3]
            o = [s[0]^t^xtime(s[0]^s[1]), s[1]^t^xtime(s[1]^s[2]), s[2]^t^xtime(s[2]^s[3]), s[3]^t^xtime(s[3]^s[0])]
            return (o[0]<<24)|(o[1]<<16)|(o[2]<<8)|o[3]
        b0 = qf(blk[4] ^ kv[0]); b1 = qf(blk[5])
        r0 = (b1 & 0xffff0000) | (b0 & 0x0000ffff)
        r1 = (b0 & 0xffff0000) | (b1 & 0x0000ffff)
        nblk = [r0^blk[6], r1^blk[7], blk[0], blk[1], blk[2], blk[3], blk[4], blk[5]]
        nk = [qf(rc ^ kv[2]) ^ kv[3], kv[0], kv[1], kv[2]]
        return [bt for w in nblk + nk for bt in int_to_bits(w, 32)]
    if name == "quark_fg":
        return [quark_fg_ref(bits)]
    if name == "quark_h":
        return [quark_h_ref(*bits)]
    if name in QUARK_PARAMS:
        qp = QUARK_PARAMS[name]
        N, LL, ST = qp["n_len"], qp["l_len"], qp["steps"]
        X, Y, L = list(bits[:N]), list(bits[N:2*N]), list(bits[2*N:])
        for i in range(ST):
            fx = Y[i]
            for t in qp["x_lin"]: fx ^= X[i+t]
            fx ^= quark_fg_ref([X[i+t] for t in qp["x_nl"]])
            fy = 0
            for t in qp["y_lin"]: fy ^= Y[i+t]
            fy ^= quark_fg_ref([Y[i+t] for t in qp["y_nl"]])
            tap = lambda r, o: X[i+o] if r == 'X' else Y[i+o]
            h = quark_h_ref(*([tap(r,o) for r,o in qp["h_nl_taps"]] + [L[i]])) ^ L[i]
            for r, o in qp["h_lin_taps"]: h ^= tap(r, o)
            X.append(fx ^ h); Y.append(fy ^ h)
            ln = 0
            for t in qp["l_taps"]: ln ^= L[i+t]
            L.append(ln)
        return X[ST:] + Y[ST:] + L[ST:]
    raise ValueError(name)

# ---------------------------------------------------------------------------
# End-to-End Official Primary-Source KAT Execution Directly Through .slp
# ---------------------------------------------------------------------------
def run_official_kats(circs):
    # 1. FIPS 180-4 SHA-256 KATs directly through minand, minad, and fixediv_minand!
    def pad_sha256(msg: bytes):
        bl = len(msg) * 8
        p = msg + b"\x80"
        while (len(p) + 8) % 64 != 0: p += b"\x00"
        return p + bl.to_bytes(8, "big")
    for msg in [b"", b"abc", b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"]:
        exp = hashlib.sha256(msg).digest()
        p = pad_sha256(msg)
        for cname in ("sha256_compress_minand", "sha256_compress_minad"):
            H = list(H256_IV)
            for off in range(0, len(p), 64):
                M = [int.from_bytes(p[off+4*i:off+4*i+4], "big") for i in range(16)]
                inp = [bt for w in H + M for bt in int_to_bits(w, 32)]
                out = circs[cname].eval_single(inp)
                H = [bits_to_int(out[32*i:32*(i+1)]) for i in range(8)]
            got = b"".join(w.to_bytes(4, "big") for w in H)
            assert got == exp, f"SHA-256 KAT fail on {cname} msg={msg!r}"
        if len(p) == 64:
            M = [int.from_bytes(p[4*i:4*i+4], "big") for i in range(16)]
            out = circs["sha256_fixediv_minand"].eval_single([bt for w in M for bt in int_to_bits(w, 32)])
            got = b"".join(bits_to_int(out[32*i:32*(i+1)]).to_bytes(4, "big") for i in range(8))
            assert got == exp, f"SHA-256 fixediv KAT fail msg={msg!r}"
    print("[OK] FIPS 180-4 SHA-256 KATs (3 vectors via compress_minand, compress_minad, fixediv_minand)")

    # 2. FIPS 180-4 SHA-512 KATs directly through compress_minand & compress_minad!
    def pad_sha512(msg: bytes):
        bl = len(msg) * 8
        p = msg + b"\x80"
        while (len(p) + 16) % 128 != 0: p += b"\x00"
        return p + bl.to_bytes(16, "big")
    for msg in [b"", b"abc", b"abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu"]:
        exp = hashlib.sha512(msg).digest()
        p = pad_sha512(msg)
        for cname in ("sha512_compress_minand", "sha512_compress_minad"):
            H = list(H512_IV)
            for off in range(0, len(p), 128):
                M = [int.from_bytes(p[off+8*i:off+8*i+8], "big") for i in range(16)]
                inp = [bt for w in H + M for bt in int_to_bits(w, 64)]
                out = circs[cname].eval_single(inp)
                H = [bits_to_int(out[64*i:64*(i+1)]) for i in range(8)]
            got = b"".join(w.to_bytes(8, "big") for w in H)
            assert got == exp, f"SHA-512 KAT fail on {cname}"
    print("[OK] FIPS 180-4 SHA-512 KATs (3 vectors incl. 2-block via compress_minand & compress_minad)")

    # 3. SNOW-V ToSC 2019 / secworks KATs directly through snowv_fsm_step_{minand,minad} + snowv_lfsr_step8!
    snowv_kats = [
        (bytes(32), bytes(16), False, "69ca6daf9ae3b72db134a85a837e419d"),
        (bytes.fromhex("505152535455565758595a5b5c5d5e5f0a1a2a3a4a5a6a7a8a9aaabacadaeafa"),
         bytes.fromhex("0123456789abcdeffedcba9876543210"), False, "aa81eafb8b8616ce3e5ce2222461c50a"),
        (bytes([0xff]*32), bytes([0xff]*16), True, "71f1b11bfd253fa0e4afc85462bfaa99"),
    ]
    aead_c = [0x6c41,0x7865,0x6b45,0x2064,0x694a,0x676e,0x6854,0x6d6f]
    for fsm_name in ("snowv_fsm_step_minand", "snowv_fsm_step_minad"):
        for key, iv, aead, exp_hex in snowv_kats:
            A = bytes_to_bits_lsb(iv + key[:16])
            B = ([bt for w in aead_c for bt in int_to_bits(w, 16)] if aead else [0]*128) + bytes_to_bits_lsb(key[16:])
            R1, R2, R3 = [0]*128, [0]*128, [0]*128
            for r in range(17):
                out = circs[fsm_name].eval_single(A[:128] + B[128:] + R1 + R2 + R3)
                Z, R1, R2, R3 = out[:128], out[128:256], out[256:384], out[384:512]
                ab_n = circs["snowv_lfsr_step8"].eval_single(A + B)
                A, B = ab_n[:256], ab_n[256:]
                if r < 16:
                    A = A[:128] + [A[128+i] ^ Z[i] for i in range(128)]
                    if r in (14, 15):
                        kb = bytes_to_bits_lsb(key[:16] if r == 14 else key[16:])
                        R1 = [R1[i] ^ kb[i] for i in range(128)]
                else:
                    assert bits_to_bytes_lsb(Z).hex() == exp_hex
    print("[OK] SNOW-V ToSC 2019 official KATs (3 vectors via snowv_fsm_step_{minand,minad} & lfsr_step8)")

    # 4. Rocca-S IETF draft-nakano-rocca-s-05 KAT #1 directly through rocca_s_round & rocca_s_keystream!
    Z0 = bytes_to_bits_lsb(bytes.fromhex("cd65ef239144377122ae28d7982f8a42"))
    Z1 = bytes_to_bits_lsb(bytes.fromhex("bcdb8981a5dbb5e92f3b4deccffbc0b5"))
    K0 = K1 = N = [0]*128
    S = K1 + N + Z0 + K0 + Z1 + N + [0]*128
    for _ in range(16): S = circs["rocca_s_round"].eval_single(S + Z0 + Z1)
    # AD = 32 zero bytes
    S = circs["rocca_s_round"].eval_single(S + [0]*256)
    C = bytearray()
    for _ in range(2):
        ks = circs["rocca_s_keystream"].eval_single(S)
        C.extend(bits_to_bytes_lsb(ks))
        S = circs["rocca_s_round"].eval_single(S + [0]*256)
    ad_len = bytes_to_bits_lsb((32*8).to_bytes(16, "little"))
    m_len  = bytes_to_bits_lsb((64*8).to_bytes(16, "little"))
    for _ in range(16): S = circs["rocca_s_round"].eval_single(S + ad_len + m_len)
    sb = bits_to_bytes_lsb(S)
    Sb = [sb[16*i:16*(i+1)] for i in range(7)]
    T = xor_bytes(xor_bytes(Sb[0],Sb[1]), xor_bytes(Sb[2],Sb[3])) + xor_bytes(xor_bytes(Sb[4],Sb[5]), Sb[6])
    assert C.hex() == "9ac3326495a8d414fe407f47b54410502481cf79cab8c0a669323e07711e46170de5b2fbba0fae8de7c1fccaeefc362624fcfdc15f8bb3e64457e8b7e37557bb"
    assert T.hex() == "8df934d1483710c9410f6a089c4ced9791901b7e2e661206202db2cc7a24a386"
    print("[OK] Rocca-S IETF draft-nakano-rocca-s-05 KAT #1 (init+AD+CT+tag via .slp)")

    # 5. AEGIS-128L & AEGIS-256 IETF CFRG official Update KATs directly through .slp!
    s128 = "".join([
        "9b7e60b24cc873ea894ecc07911049a3","330be08f35300faa2ebf9a7b0d274658",
        "7bbd5bd2b049f7b9b515cf26fbe7756c","c35a00f55ea86c3886ec5e928f87db18",
        "9ebccafce87cab446396c4334592c91f","58d83e31f256371e60fc6bb257114601",
        "1639b56ea322c88568a176585bc915de","640818ffb57dc0fbc2e72ae93457e39a",
        "033e6975b94816879e42917650955aa0","fcc1968a46b7e97861bd6e89af6aa55f",
    ])
    exp128 = "".join([
        "596ab773e4433ca0127c73f60536769d","790394041a3d26ab697bde865014652d",
        "38cf49e4b65248acd533041b64dd0611","16d8e58748f437bfff1797f780337cee",
        "9689ecdf08228c74d7e3360cca53d0a5","a21746bb193a569e331e1aa985d0d729",
        "09d714e6fcf9177a8ed1cde7e3d259a6","61279ba73167f0ab76f0a11bf203bdff",
    ])
    out128 = circs["aegis128l_state_update"].eval_single(bytes_to_bits_lsb(bytes.fromhex(s128)))
    assert bits_to_bytes_lsb(out128).hex() == exp128
    s256 = "".join([
        "1fa1207ed76c86f2c4bb40e8b395b43e","b44c375e6c1e1978db64bcd12e9e332f",
        "0dab84bfa9f0226432ff630f233d4e5b","d7ef65c9b93e8ee60c75161407b066e7",
        "a760bb3da073fbd92bdc24734b1f56fb","a828a18d6a964497ac6e7e53c5f55c73",
        "b165617ed04ab738afb2612c6d18a1ec",
    ])
    exp256 = "".join([
        "e6bc643bae82dfa3d991b1b323839dcd","648578232ba0f2f0a3677f617dc052c3",
        "ea788e0e572044a46059212dd007a789","2f1498ae19b80da13fba698f088a8590",
        "a54c2ee95e8c2a2c3dae2ec743ae6b86","a3240fceb68e32d5d114df1b5363ab67",
    ])
    out256 = circs["aegis256_state_update"].eval_single(bytes_to_bits_lsb(bytes.fromhex(s256)))
    assert bits_to_bytes_lsb(out256).hex() == exp256
    print("[OK] AEGIS-128L & AEGIS-256 IETF CFRG official Update KATs via .slp")

    # 6. MICKEY 2.0 official eSTREAM KAT directly through mickey2_clock_mix & mickey2_clock_kg!
    st = [0] * 200
    km = int("f11a5627ce43b61f8912", 16)
    im = int("9c532f8ac3ea4b2ea0f5", 16)
    for i in range(80): st = circs["mickey2_clock_mix"].eval_single(st + [(im >> (79-i)) & 1])
    for i in range(80): st = circs["mickey2_clock_mix"].eval_single(st + [(km >> (79-i)) & 1])
    for i in range(100): st = circs["mickey2_clock_mix"].eval_single(st + [0])
    ks = 0
    for i in range(128):
        o = circs["mickey2_clock_kg"].eval_single(st)
        st, z = o[:200], o[200]
        ks = (ks << 1) | z
    assert f"{ks:032x}" == "21a0436619cb9f3f6f1fb303f56a09a9"
    print("[OK] MICKEY 2.0 official eSTREAM KAT (388 clocks via mickey2_clock_mix/kg.slp)")

    # 7. HC-128 official eSTREAM Set 2 Vector 0 KAT directly through hc128 .slp circuits!
    W = [0] * 1280
    for i in range(16, 1280):
        inp = int_to_bits(W[i-2],32)+int_to_bits(W[i-7],32)+int_to_bits(W[i-15],32)+int_to_bits(W[i-16],32)
        base_w = bits_to_int(circs["hc128_w_step_minand"].eval_single(inp))
        W[i] = (base_w + i) & 0xffffffff
    P, Q = W[256:768], W[768:1280]
    def hc_step(cnt, p_circ):
        j = cnt & 511
        if cnt < 512:
            inp = int_to_bits(P[j],32)+int_to_bits(P[(j-3)&511],32)+int_to_bits(P[(j-10)&511],32)+int_to_bits(P[(j-511)&511],32)
            P[j] = bits_to_int(circs[p_circ].eval_single(inp))
            x = P[(j-12)&511]
            return ((Q[x&0xff] + Q[((x>>16)&0xff)+256]) & 0xffffffff) ^ P[j]
        else:
            inp = int_to_bits(Q[j],32)+int_to_bits(Q[(j-3)&511],32)+int_to_bits(Q[(j-10)&511],32)+int_to_bits(Q[(j-511)&511],32)
            Q[j] = bits_to_int(circs["hc128_q_update_minad"].eval_single(inp))
            x = Q[(j-12)&511]
            return ((P[x&0xff] + P[((x>>16)&0xff)+256]) & 0xffffffff) ^ Q[j]
    for i in range(512): P[i] = hc_step(i, "hc128_p_update_minad")
    for i in range(512): Q[i] = hc_step(512+i, "hc128_p_update_minad")
    hc_out = bytearray()
    for i in range(16):
        hc_out.extend(hc_step(i, "hc128_p_update_minand" if i % 2 == 0 else "hc128_p_update_minad").to_bytes(4, "little"))
    assert hc_out.hex() == "82001573a003fd3b7fd72ffb0eaf63aac62f12deb629dca72785a66268ec758b1edb36900560898178e0ad009abf1f491330dc1c246e3d6cb264f6900271d59c"
    print("[OK] HC-128 official eSTREAM Set 2 Vector 0 KAT (64 bytes via .slp)")

    # 8. Lesamnta-LW ISO/IEC 29192-5 official "abc" KAT directly through lesamnta_lw_round.slp!
    H = [0x00000256] * 8
    for blk_m in ([0x61626380, 0, 0, 0], [0, 0, 0, 24]):
        st = [bt for w in blk_m + H[4:] + H[:4] for bt in int_to_bits(w, 32)]
        for r in range(64):
            st = circs["lesamnta_lw_round"].eval_single(st + int_to_bits(LESAMNTA_C[r], 32))
        H = [bits_to_int(st[32*i:32*(i+1)]) for i in range(8)]
    assert b"".join(w.to_bytes(4, "big") for w in H).hex() == "ab32ca451748255e3bf0e34a5ad600f0ce7660ecea2fe083ba54139b770766d0"
    print("[OK] Lesamnta-LW ISO/IEC 29192-5 official 'abc' KAT (128 rounds via lesamnta_lw_round.slp)")

    # 9. Quark (U/D/S/C-Quark) ALL FOUR official empty-message KATs directly through .slp!
    quark_kats = [
        ("uquark_step8", 17, 1, 544//8, 10,
         bytes([0xd8,0xda,0xca,0x44,0x41,0x4a,0x09,0x97,0x19,0xc8,0x0a,0xa3,0xaf,0x06,0x56,0x44,0xdb]),
         "126b75bcab23144750d08ba313bbd800a4"),
        ("dquark_step8", 22, 2, 704//8, 10,
         bytes([0xcc,0x6c,0x4a,0xb7,0xd1,0x1f,0xa9,0xbd,0xf6,0xee,0xde,0x03,0xd8,0x7b,0x68,0xf9,0x1b,0xaa,0x70,0x6c,0x20,0xe9]),
         "82c7f380e231578e2ff4c2a402e18bf37aea8477298d"),
        ("squark_step16", 32, 4, 1024//16, 10,
         bytes([0x39,0x72,0x51,0xce,0xe1,0xde,0x8a,0xa7,0x3e,0xa2,0x62,0x50,0xc6,0xd7,0xbe,0x12,
                0x8c,0xd3,0xe7,0x9d,0xd7,0x18,0xc2,0x4b,0x8a,0x19,0xd0,0x9c,0x24,0x92,0xda,0x5d]),
         "03256214b92e811c321ae86bab4b0e7ae9c22c42882fccde8c22bff6a0a1d6f1"),
        ("cquark_step16", 48, 8, 768//16, 16,
         bytes([0x3b,0x45,0x03,0xec,0x76,0x62,0xc3,0xcb,0x30,0xe0,0x08,0x37,0xec,0x8d,0x38,0xbb,
                0xe5,0xff,0x5a,0xcd,0x69,0x01,0xa2,0x49,0x57,0x50,0xf9,0x19,0x8e,0x2e,0x3b,0x58,
                0x52,0xdc,0xaa,0x16,0x62,0xb7,0xda,0xd6,0x5f,0xcb,0x5a,0x8a,0x1f,0x0d,0x5f,0xcc]),
         "1cb9770ee7c25fa9dce2c9464578337c69c7e26cb4f1bdf44869f1a93639f1f360b888975ff9ffee880d2c499108a27a"),
    ]
    for cname, width, rate, n_calls, l_len, iv, exp_hex in quark_kats:
        st = [(iv[i//8] >> (7 - (i % 8))) & 1 for i in range(8*width)]
        st[8*(width - rate)] ^= 1
        def permute(s):
            full = s + [1]*l_len
            for _ in range(n_calls):
                full = circs[cname].eval_single(full)
            return full[:8*width]
        st = permute(st)
        out = bytearray()
        ob = 0
        while ob < width:
            b = 0
            for j in range(8):
                b ^= st[8*(width - rate) + j + 8*(ob % rate)] << (7 - j)
            out.append(b)
            ob += 1
            if ob < width and ob % rate == 0:
                st = permute(st)
        assert out.hex() == exp_hex, f"{cname} empty KAT fail: {out.hex()}"
    print("[OK] Quark official empty-message KATs (U/D/S/C-Quark 4/4 via .slp)")

# ---------------------------------------------------------------------------
# Main Verification Entry Point
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    idx = json.loads((CIRC_DIR / "index.json").read_text())
    entries = idx["circuits"]
    assert len(entries) == idx["count"] == 35

    rng = random.Random(20261214)
    circs = {}
    for e in entries:
        p = BASE / e["file"]
        c = SLPCircuit(p)
        circs[c.name] = c
        for k, v in c.metrics.items():
            assert e[k] == v, f"{c.name}: index.json mismatch on {k}: {e[k]} != {v}"

        # Exhaustive check for <= 10 inputs, else 256 bit-sliced random vectors
        if c.n_in <= 10:
            vecs = [[(m >> i) & 1 for i in range(c.n_in)] for m in range(1 << c.n_in)]
        else:
            vecs = [[rng.getrandbits(1) for _ in range(c.n_in)] for _ in range(256)]

        lanes, mask = pack_batch(vecs, c.n_in)
        got_lanes = c.eval_bitsliced(lanes, mask, mutate_last=False)
        got_vecs = unpack_batch(got_lanes, len(vecs))
        for vi, (xv, gv) in enumerate(zip(vecs, got_vecs)):
            ev = ref_eval(c.name, xv)
            assert gv == ev, f"{c.name}: mismatch on vector {vi}"

        # Fail-closed last-gate mutation control (must fail!)
        mut_lanes = c.eval_bitsliced(lanes, mask, mutate_last=True)
        assert mut_lanes != got_lanes, f"{c.name}: last-gate mutation failed to alter output!"

    print(f"[OK] All {len(circs)}/35 circuits passed syntax, 0-NOT, 0-dead, metric, exhaustive/256-random, and fail-closed mutation checks!")
    run_official_kats(circs)
    dt = time.time() - t0
    print(f"\nALL CHECKS PASSED (35/35 circuits, 0 NOT, 0 dead, 11 official KAT suites) in {dt:.2f}s!")

if __name__ == "__main__":
    main()
