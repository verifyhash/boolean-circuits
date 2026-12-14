#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the Low-AND, Low-AND-Depth, Zero-NOT
Boolean circuits over {AND, XOR, XNOR} for:
  - Pyjamask-96 & Pyjamask-128 (NIST LWC Round 2)
  - PIPO-64/128 & PIPO-64/256 (ICISC 2020)
  - SPEEDY-6-192 (TCHES 2021)
  - WARP-128 (SAC 2020)
  - Orthros-128 PRF (ToSC 2021)
  - Deoxys-BC-256 & Deoxys-BC-384 (CAESAR Defense-in-Depth Winner)
plus all 7 standalone S-box subcircuits and the exact MC(S_Orthros) = 5 proof.
"""

import json
import pathlib
import random
import time

BASE_DIR = pathlib.Path(__file__).resolve().parent
CIRC_DIR = BASE_DIR / "circuits"


# ==============================================================================
# Independent SLP Parser, Structural Auditor & Batched Bit-Parallel Evaluator
# ==============================================================================

def parse_and_audit_slp(path: pathlib.Path, expected: dict) -> dict:
    lines = path.read_text().splitlines()
    n_in = n_out = n_gates_decl = None
    gates = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if parts[0] == "INPUTS":
            n_in = int(parts[1])
        elif parts[0] == "OUTPUTS":
            n_out = int(parts[1])
        elif parts[0] == "GATES":
            n_gates_decl = int(parts[1])
        else:
            if len(parts) != 4:
                raise ValueError(f"{path.name}: malformed gate line: {s}")
            op, out_w, a_w, b_w = parts
            if op not in ("AND", "XOR", "XNOR"):
                raise ValueError(f"{path.name}: forbidden gate op {op}")
            gates.append((op, out_w, a_w, b_w))

    assert n_in is not None and n_out is not None and n_gates_decl is not None
    assert len(gates) == n_gates_decl, f"{path.name}: gate count mismatch"

    defined = {f"x{i}": i for i in range(n_in)}
    gd = {f"x{i}": 0 for i in range(n_in)}
    ad = {f"x{i}": 0 for i in range(n_in)}
    compiled = []  # (op_code, out_idx, a_idx, b_idx)
    n_and = n_xor = n_xnor = 0

    for idx, (op, out_w, a_w, b_w) in enumerate(gates):
        if a_w not in defined or b_w not in defined:
            raise ValueError(f"{path.name}: use before definition at gate {idx}: {out_w} = {op}({a_w}, {b_w})")
        if out_w in defined:
            raise ValueError(f"{path.name}: wire redefinition {out_w}")
        w_idx = n_in + idx
        defined[out_w] = w_idx
        gd[out_w] = max(gd[a_w], gd[b_w]) + 1
        ad[out_w] = max(ad[a_w], ad[b_w]) + (1 if op == "AND" else 0)
        if op == "AND":
            n_and += 1
            oc = 0
        elif op == "XOR":
            n_xor += 1
            oc = 1
        else:
            n_xnor += 1
            oc = 2
        compiled.append((oc, w_idx, defined[a_w], defined[b_w]))

    out_indices = []
    for k in range(n_out):
        yn = f"y{k}"
        if yn not in defined:
            raise ValueError(f"{path.name}: missing output wire {yn}")
        out_indices.append(defined[yn])

    # Exact dead-gate and unused-input check
    live = set(out_indices)
    for oc, w_idx, a_idx, b_idx in reversed(compiled):
        if w_idx in live:
            live.add(a_idx)
            live.add(b_idx)
    dead_gates = sum(1 for _, w_idx, _, _ in compiled if w_idx not in live)
    unused_inputs = sum(1 for i in range(n_in) if i not in live)
    assert dead_gates == 0, f"{path.name}: {dead_gates} dead gates"
    assert unused_inputs == 0, f"{path.name}: {unused_inputs} unused inputs"

    max_gd = max(gd[f"y{k}"] for k in range(n_out))
    max_ad = max(ad[f"y{k}"] for k in range(n_out))

    assert n_in == expected["inputs"], f"{path.name}: inputs mismatch"
    assert n_out == expected["outputs"], f"{path.name}: outputs mismatch"
    assert len(gates) == expected["gates"], f"{path.name}: gates mismatch"
    assert n_and == expected["and"], f"{path.name}: AND mismatch"
    assert n_xor == expected["xor"], f"{path.name}: XOR mismatch"
    assert n_xnor == expected["xnor"], f"{path.name}: XNOR mismatch"
    assert expected["not"] == 0, f"{path.name}: NOT must be 0"
    assert expected["dead_gates"] == 0, f"{path.name}: dead_gates must be 0"
    assert max_gd == expected["gate_depth"], f"{path.name}: GD mismatch ({max_gd} vs {expected['gate_depth']})"
    assert max_ad == expected["and_depth"], f"{path.name}: AD mismatch ({max_ad} vs {expected['and_depth']})"

    return {
        "n_in": n_in,
        "n_out": n_out,
        "compiled": compiled,
        "out_indices": out_indices,
    }


def eval_batch(circ: dict, in_vectors: list[list[int]], mutate_last: bool = False) -> list[list[int]]:
    """Bit-parallel evaluation of `in_vectors` (each a list of n_in 0/1 ints) using Python bigints."""
    B = len(in_vectors)
    all_ones = (1 << B) - 1
    n_in = circ["n_in"]
    compiled = circ["compiled"]
    wires = [0] * (n_in + len(compiled))
    for i in range(n_in):
        acc = 0
        for v_idx, vec in enumerate(in_vectors):
            if vec[i]:
                acc |= 1 << v_idx
        wires[i] = acc

    last_idx = len(compiled) - 1
    for idx, (oc, w_idx, a_idx, b_idx) in enumerate(compiled):
        if mutate_last and idx == last_idx:
            # Flip gate semantics: XOR <-> XNOR, AND -> XOR
            oc = 2 if oc == 1 else (1 if oc == 2 else 1)
        if oc == 0:
            wires[w_idx] = wires[a_idx] & wires[b_idx]
        elif oc == 1:
            wires[w_idx] = wires[a_idx] ^ wires[b_idx]
        else:
            wires[w_idx] = wires[a_idx] ^ wires[b_idx] ^ all_ones

    out_indices = circ["out_indices"]
    out_vals = [wires[oi] for oi in out_indices]
    res = []
    for v_idx in range(B):
        res.append([(ov >> v_idx) & 1 for ov in out_vals])
    return res


def bytes_to_lsb_bits(data: bytes) -> list[int]:
    return [(b >> i) & 1 for b in data for i in range(8)]


def lsb_bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray(len(bits) // 8)
    for idx, bit in enumerate(bits):
        if bit:
            out[idx // 8] |= 1 << (idx % 8)
    return bytes(out)


# ==============================================================================
# Independent Specification Reference Implementations
# ==============================================================================

# --- 1. Pyjamask-96 & Pyjamask-128 ---
PYJ_S3_LUT = [1, 3, 6, 5, 2, 4, 7, 0]
PYJ_S4_LUT = [0x2, 0xD, 0x3, 0x9, 0x7, 0xB, 0xA, 0x6, 0xE, 0x0, 0xF, 0x4, 0x8, 0x5, 0x1, 0xC]


def _ror32(x: int, n: int) -> int:
    return ((x >> n) | ((x << (32 - n)) & 0xFFFFFFFF)) & 0xFFFFFFFF


def _pyj_mat_mult(col: int, vec: int) -> int:
    res = 0
    for i in range(31, -1, -1):
        if (vec >> i) & 1:
            res ^= col
        col = _ror32(col, 1)
    return res


def _pyj_ks(key: bytes) -> list[list[int]]:
    st = [int.from_bytes(key[4 * i : 4 * i + 4], "big") for i in range(4)]
    rks = [list(st)]
    for r in range(14):
        tmp = st[0] ^ st[1] ^ st[2] ^ st[3]
        nxt = [st[0] ^ tmp, st[1] ^ tmp, st[2] ^ tmp, st[3] ^ tmp]
        nxt[0] = _pyj_mat_mult(0xB881B9CA, nxt[0])
        nxt[1] = _ror32(nxt[1], 8)
        nxt[2] = _ror32(nxt[2], 15)
        nxt[3] = _ror32(nxt[3], 18)
        nxt[0] ^= 0x00000080 ^ r
        nxt[1] ^= 0x00006A00
        nxt[2] ^= 0x003F0000
        nxt[3] ^= 0x24000000
        st = nxt
        rks.append(list(st))
    return rks


def ref_pyjamask96(pt: bytes, key: bytes) -> bytes:
    rks = _pyj_ks(key)
    s = [int.from_bytes(pt[4 * i : 4 * i + 4], "big") for i in range(3)]
    cols = [0xA3861085, 0x63417021, 0x692CF280]
    for r in range(14):
        for i in range(3):
            s[i] ^= rks[r][i]
        # Apply S3 LUT per column
        ns = [0, 0, 0]
        for b in range(32):
            v = (((s[0] >> b) & 1) << 2) | (((s[1] >> b) & 1) << 1) | ((s[2] >> b) & 1)
            o = PYJ_S3_LUT[v]
            ns[0] |= ((o >> 2) & 1) << b
            ns[1] |= ((o >> 1) & 1) << b
            ns[2] |= (o & 1) << b
        s = [_pyj_mat_mult(cols[i], ns[i]) for i in range(3)]
    for i in range(3):
        s[i] ^= rks[14][i]
    return b"".join(w.to_bytes(4, "big") for w in s)


def ref_pyjamask128(pt: bytes, key: bytes) -> bytes:
    rks = _pyj_ks(key)
    s = [int.from_bytes(pt[4 * i : 4 * i + 4], "big") for i in range(4)]
    cols = [0xA3861085, 0x63417021, 0x692CF280, 0x48A54813]
    for r in range(14):
        for i in range(4):
            s[i] ^= rks[r][i]
        ns = [0, 0, 0, 0]
        for b in range(32):
            v = (((s[0] >> b) & 1) << 3) | (((s[1] >> b) & 1) << 2) | (((s[2] >> b) & 1) << 1) | ((s[3] >> b) & 1)
            o = PYJ_S4_LUT[v]
            for j in range(4):
                ns[j] |= ((o >> (3 - j)) & 1) << b
        s = [_pyj_mat_mult(cols[i], ns[i]) for i in range(4)]
    for i in range(4):
        s[i] ^= rks[14][i]
    return b"".join(w.to_bytes(4, "big") for w in s)


# --- 2. PIPO-64/128 & PIPO-64/256 ---
def _pipo_sbox_spec(x: int) -> int:
    X = [(x >> i) & 1 for i in range(8)]
    X[5] ^= X[7] & X[6]
    X[4] ^= X[3] & X[5]
    X[7] ^= X[4]
    X[6] ^= X[3]
    X[3] ^= X[4] | X[5]
    X[5] ^= X[7]
    X[4] ^= X[5] & X[6]
    X[2] ^= X[1] & X[0]
    X[0] ^= X[2] | X[1]
    X[1] ^= X[2] | X[0]
    X[2] ^= 1
    X[7] ^= X[1]
    X[3] ^= X[2]
    X[4] ^= X[0]
    T0, T1, T2 = X[7], X[3], X[4]
    X[6] ^= T0 & X[5]
    T0 ^= X[6]
    X[6] ^= T2 | T1
    T1 ^= X[5]
    X[5] ^= X[6] | T2
    T2 ^= T1 & T0
    X[2] ^= T0
    T0 = X[1] ^ T2
    X[1] = X[0] ^ T1
    X[0] = X[7]
    X[7] = T0
    X[3], X[6] = X[6], X[3]
    X[4], X[5] = X[5], X[4]
    return sum(X[i] << i for i in range(8))


PIPO_S8_LUT = [_pipo_sbox_spec(x) for x in range(256)]


def _rol8(v: int, n: int) -> int:
    return ((v << n) | (v >> (8 - n))) & 0xFF


def ref_pipo(pt_le: bytes, key_le: bytes) -> bytes:
    n_keys = len(key_le) // 8
    rounds = 13 if n_keys == 2 else 17
    mk = [list(key_le[8 * i : 8 * i + 8]) for i in range(n_keys)]
    X = [pt_le[j] ^ mk[0][j] for j in range(8)]
    rots = [0, 7, 4, 3, 6, 5, 1, 2]
    for r in range(1, rounds + 1):
        nX = [0] * 8
        for b in range(8):
            col = sum(((X[j] >> b) & 1) << j for j in range(8))
            o = PIPO_S8_LUT[col]
            for j in range(8):
                nX[j] |= ((o >> j) & 1) << b
        X = [_rol8(nX[j], rots[j]) for j in range(8)]
        rk = list(mk[r % n_keys])
        rk[0] ^= r
        X = [X[j] ^ rk[j] for j in range(8)]
    return bytes(X)


# --- 3. SPEEDY-6-192 ---
SPEEDY_S6_LUT = [
    0x08, 0x00, 0x09, 0x03, 0x38, 0x10, 0x29, 0x13, 0x0C, 0x0D, 0x04, 0x07, 0x30, 0x01, 0x20, 0x23,
    0x1A, 0x12, 0x18, 0x32, 0x3E, 0x16, 0x2C, 0x36, 0x1C, 0x1D, 0x14, 0x37, 0x34, 0x05, 0x24, 0x27,
    0x02, 0x06, 0x0B, 0x0F, 0x33, 0x17, 0x21, 0x15, 0x0A, 0x1B, 0x0E, 0x1F, 0x31, 0x11, 0x25, 0x35,
    0x22, 0x26, 0x2A, 0x2E, 0x3A, 0x1E, 0x28, 0x3C, 0x2B, 0x3B, 0x2F, 0x3F, 0x39, 0x19, 0x2D, 0x3D,
]
SPEEDY_RC = [
    bytes([0x24, 0x3F, 0x6A, 0x88, 0x85, 0xA3, 0x08, 0xD3, 0x13, 0x19, 0x8A, 0x2E, 0x03, 0x70, 0x73, 0x44, 0xA4, 0x09, 0x38, 0x22, 0x29, 0x9F, 0x31, 0xD0]),
    bytes([0x08, 0x2E, 0xFA, 0x98, 0xEC, 0x4E, 0x6C, 0x89, 0x45, 0x28, 0x21, 0xE6, 0x38, 0xD0, 0x13, 0x77, 0xBE, 0x54, 0x66, 0xCF, 0x34, 0xE9, 0x0C, 0x6C]),
    bytes([0xC0, 0xAC, 0x29, 0xB7, 0xC9, 0x7C, 0x50, 0xDD, 0x3F, 0x84, 0xD5, 0xB5, 0xB5, 0x47, 0x09, 0x17, 0x92, 0x16, 0xD5, 0xD9, 0x89, 0x79, 0xFB, 0x1B]),
    bytes([0xD1, 0x31, 0x0B, 0xA6, 0x98, 0xDF, 0xB5, 0xAC, 0x2F, 0xFD, 0x72, 0xDB, 0xD0, 0x1A, 0xDF, 0xB7, 0xB8, 0xE1, 0xAF, 0xED, 0x6A, 0x26, 0x7E, 0x96]),
    bytes([0xBA, 0x7C, 0x90, 0x45, 0xF1, 0x2C, 0x7F, 0x99, 0x24, 0xA1, 0x99, 0x47, 0xB3, 0x91, 0x6C, 0xF7, 0x08, 0x01, 0xF2, 0xE2, 0x85, 0x8E, 0xFC, 0x16]),
]


def _bytes_to_bits_be(b: bytes) -> list[int]:
    return [(b[i // 8] >> (7 - (i % 8))) & 1 for i in range(len(b) * 8)]


def _bits_to_bytes_be(bits: list[int]) -> bytes:
    out = bytearray(len(bits) // 8)
    for i, v in enumerate(bits):
        if v:
            out[i // 8] |= 1 << (7 - (i % 8))
    return bytes(out)


def ref_speedy_6_192(pt: bytes, key: bytes) -> bytes:
    rk = _bytes_to_bits_be(key)
    rks = [list(rk)]
    for r in range(5):
        rk = [rk[(7 * idx + 1) % 192] for idx in range(192)]
        rcb = _bytes_to_bits_be(SPEEDY_RC[r])
        rks.append([rk[i] ^ rcb[i] for i in range(192)])
    rk = [rk[(7 * idx + 1) % 192] for idx in range(192)]
    rks.append(list(rk))

    st = [a ^ b for a, b in zip(_bytes_to_bits_be(pt), rks[0])]

    def sb(s):
        out = [0] * 192
        for i in range(32):
            v = sum(s[i * 6 + j] << (5 - j) for j in range(6))
            o = SPEEDY_S6_LUT[v]
            for j in range(6):
                out[i * 6 + j] = (o >> (5 - j)) & 1
        return out

    def sc(s):
        return [s[(i * 6 + j * 7) % 192] for i in range(32) for j in range(6)]

    alphas = (0, 1, 5, 9, 15, 21, 26)

    def mc(s):
        out = [0] * 192
        for i in range(32):
            for j in range(6):
                acc = 0
                for a in alphas:
                    acc ^= s[((i + a) % 32) * 6 + j]
                out[i * 6 + j] = acc
        return out

    for r in range(1, 6):
        st = mc(sc(sb(sc(sb(st)))))
        st = [a ^ b for a, b in zip(st, rks[r])]
    st = sb(sc(sb(st)))
    st = [a ^ b for a, b in zip(st, rks[6])]
    return _bits_to_bytes_be(st)


# --- 4. WARP-128 ---
WARP_S4_LUT = [0xC, 0xA, 0xD, 0x3, 0xE, 0xB, 0xF, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6]
WARP_PERM = [31, 6, 29, 14, 1, 12, 21, 8, 27, 2, 3, 0, 25, 4, 23, 10, 15, 22, 13, 30, 17, 28, 5, 24, 11, 18, 19, 16, 9, 20, 7, 26]
WARP_RC0 = [0x0, 0x0, 0x1, 0x3, 0x7, 0xF, 0xF, 0xF, 0xE, 0xD, 0xA, 0x5, 0xA, 0x5, 0xB, 0x6, 0xC, 0x9, 0x3, 0x6, 0xD, 0xB, 0x7, 0xE, 0xD, 0xB, 0x6, 0xD, 0xA, 0x4, 0x9, 0x2, 0x4, 0x9, 0x3, 0x7, 0xE, 0xC, 0x8, 0x1, 0x2]
WARP_RC1 = [0x4, 0xC, 0xC, 0xC, 0xC, 0xC, 0x8, 0x4, 0x8, 0x4, 0x8, 0x4, 0xC, 0x8, 0x0, 0x4, 0xC, 0x8, 0x4, 0xC, 0xC, 0x8, 0x4, 0xC, 0x8, 0x4, 0x8, 0x0, 0x4, 0x8, 0x0, 0x4, 0xC, 0xC, 0x8, 0x0, 0x0, 0x4, 0x8, 0x4, 0xC]


def ref_warp128(pt: bytes, key: bytes) -> bytes:
    s = [n for b in pt for n in (b >> 4, b & 0xF)]
    k = [n for b in key for n in (b >> 4, b & 0xF)]
    for r in range(41):
        for j in range(16):
            s[2 * j + 1] ^= WARP_S4_LUT[s[2 * j]] ^ k[(r % 2) * 16 + j]
        s[1] ^= WARP_RC0[r]
        s[3] ^= WARP_RC1[r]
        if r < 40:
            ns = [0] * 32
            for j in range(32):
                ns[WARP_PERM[j]] = s[j]
            s = ns
    return bytes((s[2 * i] << 4) | s[2 * i + 1] for i in range(16))


# --- 5. Orthros-128 PRF ---
ORTHROS_S4_LUT = [1, 0, 2, 4, 3, 8, 6, 13, 9, 10, 11, 14, 15, 12, 7, 5]
ORTHROS_KSCHL = [
    0, 53, 87, 73, 22, 95, 99, 48, 61, 36, 108, 1, 24, 67, 119, 93,
    54, 103, 69, 112, 16, 111, 94, 122, 31, 66, 33, 83, 47, 3, 65, 62,
    123, 9, 101, 19, 5, 58, 89, 37, 38, 51, 28, 106, 82, 76, 121, 4,
    70, 7, 42, 92, 104, 80, 45, 75, 114, 17, 2, 97, 46, 107, 63, 18,
    109, 15, 127, 43, 13, 59, 29, 125, 77, 11, 50, 30, 12, 90, 118, 64,
    20, 35, 57, 10, 124, 56, 68, 91, 116, 21, 84, 98, 52, 81, 126, 34,
    105, 27, 120, 74, 6, 85, 40, 72, 113, 41, 23, 49, 79, 55, 102, 8,
    117, 39, 88, 26, 25, 110, 14, 32, 115, 100, 86, 71, 78, 44, 96, 60,
]
ORTHROS_KSCHR = [
    76, 30, 53, 35, 31, 46, 2, 79, 11, 125, 110, 87, 39, 91, 14, 101,
    97, 118, 36, 48, 29, 80, 57, 115, 49, 18, 74, 85, 61, 82, 105, 126,
    70, 12, 47, 111, 51, 17, 66, 1, 60, 96, 116, 71, 81, 114, 104, 15,
    42, 124, 100, 4, 113, 44, 75, 89, 23, 0, 84, 107, 32, 26, 88, 8,
    69, 121, 38, 94, 37, 86, 54, 21, 62, 123, 41, 10, 16, 95, 117, 65,
    45, 50, 72, 20, 109, 58, 7, 67, 108, 28, 3, 55, 92, 103, 24, 5,
    77, 9, 27, 102, 122, 6, 106, 22, 99, 34, 90, 56, 43, 83, 120, 64,
    78, 59, 119, 93, 40, 98, 52, 68, 112, 33, 63, 25, 19, 73, 127, 13,
]
ORTHROS_PBL = [
    6, 46, 62, 126, 70, 52, 28, 14, 36, 125, 72, 83, 106, 95, 4, 35,
    25, 41, 10, 76, 87, 74, 120, 42, 88, 21, 11, 67, 64, 38, 112, 50,
    85, 109, 24, 65, 99, 0, 49, 37, 8, 66, 114, 47, 127, 100, 56, 40,
    13, 117, 78, 86, 92, 58, 124, 101, 55, 89, 97, 9, 18, 116, 59, 15,
    20, 45, 75, 2, 77, 27, 1, 60, 115, 107, 26, 69, 119, 3, 84, 51,
    123, 110, 31, 82, 113, 53, 81, 102, 63, 118, 93, 12, 30, 94, 108, 32,
    5, 111, 29, 43, 91, 19, 79, 33, 73, 44, 98, 48, 22, 61, 68, 105,
    34, 71, 54, 104, 17, 57, 80, 103, 96, 121, 23, 39, 122, 90, 7, 16,
]
ORTHROS_PBR = [
    20, 122, 74, 62, 119, 35, 15, 66, 9, 85, 32, 117, 21, 83, 127, 106,
    11, 98, 115, 59, 71, 90, 56, 26, 2, 44, 103, 121, 114, 107, 68, 16,
    84, 1, 102, 33, 80, 52, 76, 36, 27, 94, 37, 55, 82, 12, 112, 64,
    105, 14, 91, 17, 108, 124, 6, 93, 29, 86, 123, 79, 72, 53, 19, 99,
    50, 18, 81, 73, 67, 88, 4, 61, 111, 49, 24, 45, 57, 78, 100, 22,
    110, 47, 116, 54, 60, 70, 97, 39, 3, 41, 48, 96, 23, 42, 113, 87,
    126, 13, 31, 40, 51, 25, 65, 125, 8, 101, 118, 28, 38, 89, 5, 104,
    109, 120, 69, 43, 7, 77, 58, 34, 10, 63, 30, 95, 75, 46, 0, 92,
]
ORTHROS_PN1 = [10, 27, 5, 1, 30, 23, 16, 13, 21, 31, 6, 14, 0, 25, 11, 18, 15, 28, 19, 24, 7, 8, 22, 3, 4, 29, 9, 2, 26, 20, 12, 17]
ORTHROS_PN2 = [26, 13, 7, 11, 29, 0, 17, 21, 23, 5, 18, 25, 12, 10, 28, 2, 14, 19, 24, 22, 1, 8, 4, 31, 15, 6, 27, 9, 16, 30, 20, 3]
ORTHROS_RCL = [bytes.fromhex(h) for h in [
    "a0ac9329ac4bc991c2313219c193ca81", "4420cb8b49cc9ba882c104ba4a22c918",
    "3c0b2031431044cc31401a4129a108b8", "33cc10a4043289941183323849c22304",
    "aa82c1118b929aca0409424088ba2814", "2081380c9c290882aacb223114a44aa4",
    "981c0cb22144084bab32c99a2309423a", "b24119bc33c18b2938900c848a2b242b",
    "3491a301a430822a1933241099c9b039", "301248a0939b922c380330318aac40ba",
    "440a904904b141492a048b8a9b21b3c4", "92c81b00089982982a44102332909c20",
]]
ORTHROS_RCR = [bytes.fromhex(h) for h in [
    "a34a8ca0a88b04a1982b9381b2bacac8", "ca98490c308b9c0c99308bc988288c2a",
    "403a2311bccb13a4ab39a8c42ba93924", "48913c9c0c1808ca4894c19b399b1220",
    "32b3218430109ca4a31ca91239b8c838", "10bcc304a1b813b829c90b8bb1498bb3",
    "a91c233a40c233b34a028990002b4093", "8a2931ab0413bc2bb89a13abbc4b048b",
    "9b1b8bc390a342204809124a9a180a32", "a4ac29b88283c913cb4492c491aa100c",
    "cab089094810cb043201a20c0acc09b1", "4bba3b8984cb028c3839089a4cccccc1",
]]


def ref_orthros128(pt: bytes, key: bytes) -> bytes:
    def pbits(b, P):
        o = [0] * 128
        for i in range(128):
            o[P[i]] = b[i]
        return o

    def pnibs(b, P):
        o = [0] * 128
        for i in range(32):
            for k in range(4):
                o[4 * P[i] + k] = b[4 * i + k]
        return o

    def slayer(b):
        o = [0] * 128
        for i in range(32):
            v = (b[4 * i] << 3) | (b[4 * i + 1] << 2) | (b[4 * i + 2] << 1) | b[4 * i + 3]
            s = ORTHROS_S4_LUT[v]
            o[4 * i : 4 * i + 4] = [(s >> 3) & 1, (s >> 2) & 1, (s >> 1) & 1, s & 1]
        return o

    def mm(b):
        o = [0] * 128
        for c in range(8):
            x = [b[16 * c + 4 * j : 16 * c + 4 * j + 4] for j in range(4)]
            for k in range(4):
                o[16 * c + 0 + k] = x[1][k] ^ x[2][k] ^ x[3][k]
                o[16 * c + 4 + k] = x[0][k] ^ x[2][k] ^ x[3][k]
                o[16 * c + 8 + k] = x[0][k] ^ x[1][k] ^ x[3][k]
                o[16 * c + 12 + k] = x[0][k] ^ x[1][k] ^ x[2][k]
        return o

    pt_b = _bytes_to_bits_be(pt)
    k_b = _bytes_to_bits_be(key)
    bkl, bkr = [k_b], [k_b]
    for _ in range(13):
        bkl.append(pbits(bkl[-1], ORTHROS_KSCHL))
        bkr.append(pbits(bkr[-1], ORTHROS_KSCHR))
    bl = [a ^ b for a, b in zip(pt_b, bkl[1])]
    br = [a ^ b for a, b in zip(pt_b, bkr[1])]
    for i in range(1, 12):
        bl = mm(pbits(slayer(bl), ORTHROS_PBL) if i <= 4 else pnibs(slayer(bl), ORTHROS_PN1))
        bl = [a ^ b ^ c for a, b, c in zip(bl, bkl[i + 1], _bytes_to_bits_be(ORTHROS_RCL[i - 1]))]
        br = mm(pbits(slayer(br), ORTHROS_PBR) if i <= 4 else pnibs(slayer(br), ORTHROS_PN2))
        br = [a ^ b ^ c for a, b, c in zip(br, bkr[i + 1], _bytes_to_bits_be(ORTHROS_RCR[i - 1]))]
    bl = [a ^ b ^ c for a, b, c in zip(slayer(bl), bkl[13], _bytes_to_bits_be(ORTHROS_RCL[11]))]
    br = [a ^ b ^ c for a, b, c in zip(slayer(br), bkr[13], _bytes_to_bits_be(ORTHROS_RCR[11]))]
    return _bits_to_bytes_be([a ^ b for a, b in zip(bl, br)])


# --- 6. Deoxys-BC-256 & Deoxys-BC-384 (AES S-box derived algebraically over GF(2^8)) ---
def _gf_mul(a: int, b: int) -> int:
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p


def _gf_inv(a: int) -> int:
    if a == 0:
        return 0
    r = 1
    for _ in range(254):
        r = _gf_mul(r, a)
    return r


AES_SBOX = [
    _gf_inv(x) ^ _rol8(_gf_inv(x), 1) ^ _rol8(_gf_inv(x), 2) ^ _rol8(_gf_inv(x), 3) ^ _rol8(_gf_inv(x), 4) ^ 0x63
    for x in range(256)
]
DEOXYS_H = [1, 6, 11, 12, 5, 10, 15, 0, 9, 14, 3, 4, 13, 2, 7, 8]
DEOXYS_RCONS = [0x2F, 0x5E, 0xBC, 0x63, 0xC6, 0x97, 0x35, 0x6A, 0xD4, 0xB3, 0x7D, 0xFA, 0xEF, 0xC5, 0x91, 0x39, 0x72]


def ref_deoxys_bc(pt: bytes, tk1: bytes, tk2: bytes, tk3: bytes | None = None) -> bytes:
    rounds = 14 if tk3 is None else 16
    t1, t2 = list(tk1), list(tk2)
    t3 = list(tk3) if tk3 is not None else None

    def get_stk(r):
        rc = [1, 2, 4, 8, DEOXYS_RCONS[r], DEOXYS_RCONS[r], DEOXYS_RCONS[r], DEOXYS_RCONS[r], 0, 0, 0, 0, 0, 0, 0, 0]
        if t3 is None:
            return [t1[i] ^ t2[i] ^ rc[i] for i in range(16)]
        return [t1[i] ^ t2[i] ^ t3[i] ^ rc[i] for i in range(16)]

    st = [pt[i] ^ get_stk(0)[i] for i in range(16)]
    for r in range(1, rounds + 1):
        t1 = [t1[i] for i in DEOXYS_H]
        t2 = [((x << 1) & 0xFF) | (((x >> 7) ^ (x >> 5)) & 1) for x in t2]
        t2 = [t2[i] for i in DEOXYS_H]
        if t3 is not None:
            t3 = [(x >> 1) | ((((x & 1) ^ ((x >> 6) & 1)) << 7)) for x in t3]
            t3 = [t3[i] for i in DEOXYS_H]
        s = [AES_SBOX[b] for b in st]
        sr = [s[4 * ((c + row) % 4) + row] for c in range(4) for row in range(4)]
        mc = [0] * 16
        for c in range(4):
            a0, a1, a2, a3 = sr[4 * c : 4 * c + 4]
            mc[4 * c + 0] = _gf_mul(2, a0) ^ _gf_mul(3, a1) ^ a2 ^ a3
            mc[4 * c + 1] = a0 ^ _gf_mul(2, a1) ^ _gf_mul(3, a2) ^ a3
            mc[4 * c + 2] = a0 ^ a1 ^ _gf_mul(2, a2) ^ _gf_mul(3, a3)
            mc[4 * c + 3] = _gf_mul(3, a0) ^ a1 ^ a2 ^ _gf_mul(2, a3)
        stk = get_stk(r)
        st = [mc[i] ^ stk[i] for i in range(16)]
    return bytes(st)


# ==============================================================================
# Independent Proof Verification: Exact MC(S_Orthros) = 5
# ==============================================================================

def verify_orthros_mc5_proof():
    X = [sum(((x >> b) & 1) << x for x in range(16)) for b in range(4)]
    ONE = 0xFFFF
    MASK_NL = 0xFEE8

    def nl(v):
        a = v
        a ^= (a & 0x5555) << 1
        a ^= (a & 0x3333) << 2
        a ^= (a & 0x0F0F) << 4
        a ^= (a & 0x00FF) << 8
        return a & MASK_NL

    def ortho(vecs):
        b = []
        for v in vecs:
            r = v
            for g in b:
                if r & (g & -g):
                    r ^= g
            if r:
                b.append(r)
        return b

    def red(v, basis):
        for g in basis:
            if v & (g & -g):
                v ^= g
        return v

    Y = [sum(((ORTHROS_S4_LUT[x] >> b) & 1) << x for x in range(16)) for b in range(4)]
    Y_nl = [nl(y) for y in Y]
    assert len(ortho(Y_nl)) == 4

    # Count quadratic elements in span(Y_nl)
    quad_hits = []
    for m in range(1, 16):
        c = 0
        for b in range(4):
            if (m >> b) & 1:
                c ^= Y_nl[b]
        # degree <= 2 iff no bit with popcount >= 3 (mask 0xfe80 -> bits 7,11,13,14,15 = 0xe880)
        if (c & 0xE880) == 0:
            quad_hits.append((m, c))
    assert len(quad_hits) == 1 and quad_hits[0][0] == 0b1110
    p0_val = (X[0] ^ X[2]) & X[3]
    p0_nl = nl(p0_val)
    assert p0_nl == quad_hits[0][1]

    V1 = [0]
    for g in [X[0], X[1], X[2], X[3], p0_val]:
        V1 += [v ^ g for v in V1]
    V1_aff = V1 + [v ^ ONE for v in V1]
    T3_basis = ortho([red(y, [p0_nl]) for y in Y_nl])
    T3_set = {0}
    for g in T3_basis:
        T3_set |= {t ^ g for t in T3_set}
    T3_set.discard(0)
    p1_cands = {}
    for i in range(len(V1_aff)):
        for j in range(i + 1, len(V1_aff)):
            pr = V1_aff[i] & V1_aff[j]
            r = red(nl(pr), [p0_nl])
            if r in T3_set and r not in p1_cands:
                p1_cands[r] = pr
    assert len(p1_cands) == 1
    p1_val = next(iter(p1_cands.values()))
    V2 = V1 + [v ^ p1_val for v in V1]
    V2_aff = V2 + [v ^ ONE for v in V2]
    b12 = ortho([p0_nl, nl(p1_val)])
    T2_basis = ortho([red(y, b12) for y in Y_nl])
    T2_set = {0}
    for g in T2_basis:
        T2_set |= {t ^ g for t in T2_set}
    T2_set.discard(0)
    for i in range(len(V2_aff)):
        for j in range(i + 1, len(V2_aff)):
            assert red(nl(V2_aff[i] & V2_aff[j]), b12) not in T2_set
    print("[PROOF PASS] Exact lower bound MC(S_Orthros) = 5 verified exhaustively.")


# ==============================================================================
# Main Verification Suite
# ==============================================================================

def main():
    t0 = time.time()
    verify_orthros_mc5_proof()

    idx_data = json.loads((CIRC_DIR / "index.json").read_text())["circuits"]
    rng = random.Random(20261214)

    # Verify official KATs on reference implementations first!
    assert ref_pyjamask96(bytes.fromhex("50796a616d61736b39363a29"), bytes.fromhex("00112233445566778899aabbccddeeff")).hex() == "ca9c6e1abbde4edc27073da6"
    assert ref_pyjamask128(bytes.fromhex("50796a616d61736b2d3132383a293a29"), bytes.fromhex("00112233445566778899aabbccddeeff")).hex() == "48f139a109bdd9c0726e8261f8d68e7d"
    assert ref_pipo(bytes.fromhex("098552F61E270026")[::-1], bytes.fromhex("6DC416DD779428D27E1D20AD2E152297")[::-1])[::-1].hex().upper() == "6B6B2981AD5D0327"
    assert ref_pipo(bytes.fromhex("098552F61E270026")[::-1], bytes.fromhex("009A3AA476A96DB554A7120626D156336DC416DD779428D27E1D20AD2E152297")[::-1])[::-1].hex().upper() == "816DAE6FB6523889"
    assert ref_warp128(bytes.fromhex("0123456789abcdeffedcba9876543210"), bytes.fromhex("0123456789abcdeffedcba9876543210")).hex() == "24ce0a8efd9f32de529d5fdf45703a8d"
    assert ref_orthros128(bytes(16), bytes(16)).hex() == "6060acb118f411e434ba4e01984de0de"
    assert ref_orthros128(bytes.fromhex("a947436710924ccd47f2d571deea8f05"), bytes.fromhex("4a2be60e3db6abe0c03eaec66fd05d0c")).hex() == "e4cec0d077a3401d8c4d07b6d5196e5f"
    # Official Oasis/CAESAR Deoxys-II-256-128 KAT0 empty-AD/empty-msg tag via Deoxys-BC-384
    deoxys384_kat_key = bytes.fromhex("7b3af9b87736f5b47332f1b06f2eedac6b2ae9a86726e5a46322e1a05f1edd9c")
    deoxys384_kat_tweak = bytes([0x10]) + bytes.fromhex("7b30e59a4f04b96e23d88d42f7ac61")
    assert ref_deoxys_bc(bytes(16), deoxys384_kat_tweak, deoxys384_kat_key[16:32], deoxys384_kat_key[0:16]).hex() == "9f1b3c417b5e0787ec5a4c7b5e254499"

    sbox_tables = {
        "pyjamask96_sbox": (3, PYJ_S3_LUT),
        "pyjamask128_sbox": (4, PYJ_S4_LUT),
        "pipo_sbox": (8, PIPO_S8_LUT),
        "speedy_sbox": (6, SPEEDY_S6_LUT),
        "warp_sbox": (4, WARP_S4_LUT),
        "orthros_sbox": (4, ORTHROS_S4_LUT),
    }

    for entry in idx_data:
        name = entry["name"]
        circ = parse_and_audit_slp(CIRC_DIR / entry["file"], entry)

        # Standalone S-boxes: exhaustive verification over all 2^n inputs!
        matched_sb = None
        for prefix, (nb, lut) in sbox_tables.items():
            if name.startswith(prefix):
                matched_sb = (nb, lut)
                break
        if matched_sb is not None:
            nb, lut = matched_sb
            N = 1 << nb
            in_vecs = [[(x >> b) & 1 for b in range(nb)] for x in range(N)]
            exp_vecs = [[(lut[x] >> b) & 1 for b in range(nb)] for x in range(N)]
            got_vecs = eval_batch(circ, in_vecs, mutate_last=False)
            assert got_vecs == exp_vecs, f"{name}: exhaustive S-box mismatch"
            mut_vecs = eval_batch(circ, in_vecs, mutate_last=True)
            assert mut_vecs != exp_vecs, f"{name}: mutation control failed to fail!"
            print(
                f"[PASS] {name:58s} | A={entry['and']:5d} AD={entry['and_depth']:3d} "
                f"G={entry['gates']:6d} GD={entry['gate_depth']:3d} NOT=0 DEAD=0 | exhaustive {N}/{N} + mutation-fail OK"
            )
            continue

        # Full ciphers/PRFs: official KAT(s) + 128 deterministic random test vectors
        kats = []
        if name.startswith("pyjamask96_enc"):
            kats.append((bytes.fromhex("50796a616d61736b39363a29"), bytes.fromhex("00112233445566778899aabbccddeeff")))
            vecs = kats + [(rng.randbytes(12), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_pyjamask96(p, k)) for p, k in vecs]
        elif name.startswith("pyjamask128_enc"):
            kats.append((bytes.fromhex("50796a616d61736b2d3132383a293a29"), bytes.fromhex("00112233445566778899aabbccddeeff")))
            vecs = kats + [(rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_pyjamask128(p, k)) for p, k in vecs]
        elif name.startswith("pipo64_128_enc"):
            kats.append((bytes.fromhex("098552F61E270026")[::-1], bytes.fromhex("6DC416DD779428D27E1D20AD2E152297")[::-1]))
            vecs = kats + [(rng.randbytes(8), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_pipo(p, k)) for p, k in vecs]
        elif name.startswith("pipo64_256_enc"):
            kats.append((bytes.fromhex("098552F61E270026")[::-1], bytes.fromhex("009A3AA476A96DB554A7120626D156336DC416DD779428D27E1D20AD2E152297")[::-1]))
            vecs = kats + [(rng.randbytes(8), rng.randbytes(32)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_pipo(p, k)) for p, k in vecs]
        elif name.startswith("speedy_6_192_enc"):
            kats.append((bytes(24), bytes(24)))
            kats.append((
                bytes([0xA1, 0x3A, 0x63, 0x24, 0x51, 0x07, 0x0E, 0x43, 0x82, 0xA2, 0x7F, 0x26, 0xA4, 0x06, 0x82, 0xF3, 0xFE, 0x9F, 0xF6, 0x80, 0x28, 0xD2, 0x4F, 0xDB]),
                bytes([0x76, 0x4C, 0x4F, 0x62, 0x54, 0xE1, 0xBF, 0xF2, 0x08, 0xE9, 0x58, 0x62, 0x42, 0x8F, 0xAE, 0xD0, 0x15, 0x84, 0xF4, 0x20, 0x7A, 0x7E, 0x84, 0x77]),
            ))
            vecs = kats + [(rng.randbytes(24), rng.randbytes(24)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_speedy_6_192(p, k)) for p, k in vecs]
        elif name.startswith("warp128_enc"):
            kats.append((bytes.fromhex("0123456789abcdeffedcba9876543210"), bytes.fromhex("0123456789abcdeffedcba9876543210")))
            kats.append((bytes.fromhex("af6cdd90fc5a6eaa897bcd1208d391e1"), bytes.fromhex("0acd022f680a547fee03c0867b09e3d7")))
            vecs = kats + [(rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_warp128(p, k)) for p, k in vecs]
        elif name.startswith("orthros128_prf"):
            kats.append((bytes(16), bytes(16)))
            kats.append((bytes.fromhex("a947436710924ccd47f2d571deea8f05"), bytes.fromhex("4a2be60e3db6abe0c03eaec66fd05d0c")))
            vecs = kats + [(rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + k) for p, k in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_orthros128(p, k)) for p, k in vecs]
        elif name.startswith("deoxys_bc_256_enc"):
            kats.append((bytes(16), bytes(16), bytes.fromhex("000102030405060708090a0b0c0d0e0f")))
            vecs = kats + [(rng.randbytes(16), rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + t1 + t2) for p, t1, t2 in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_deoxys_bc(p, t1, t2, None)) for p, t1, t2 in vecs]
        elif name.startswith("deoxys_bc_384_enc"):
            kats.append((bytes(16), deoxys384_kat_tweak, deoxys384_kat_key[16:32], deoxys384_kat_key[0:16]))
            vecs = kats + [(rng.randbytes(16), rng.randbytes(16), rng.randbytes(16), rng.randbytes(16)) for _ in range(128)]
            in_bits = [bytes_to_lsb_bits(p + t1 + t2 + t3) for p, t1, t2, t3 in vecs]
            exp_bits = [bytes_to_lsb_bits(ref_deoxys_bc(p, t1, t2, t3)) for p, t1, t2, t3 in vecs]
        else:
            raise ValueError(f"Unknown circuit family: {name}")

        got_bits = eval_batch(circ, in_bits, mutate_last=False)
        assert got_bits == exp_bits, f"{name}: functional verification failed!"
        mut_bits = eval_batch(circ, in_bits[:4], mutate_last=True)
        assert mut_bits != exp_bits[:4], f"{name}: fail-closed last-gate mutation control failed!"
        print(
            f"[PASS] {name:58s} | A={entry['and']:5d} AD={entry['and_depth']:3d} "
            f"G={entry['gates']:6d} GD={entry['gate_depth']:3d} NOT=0 DEAD=0 | {len(vecs)} vecs + mutation-fail OK"
        )

    dt = time.time() - t0
    print(f"\nALL {len(idx_data)} CIRCUITS VERIFIED EXACTLY (0 NOT, 0 dead gates, exhaustive S-boxes + KATs + >=128 random + mutation controls) in {dt:.2f}s.")


if __name__ == "__main__":
    main()
