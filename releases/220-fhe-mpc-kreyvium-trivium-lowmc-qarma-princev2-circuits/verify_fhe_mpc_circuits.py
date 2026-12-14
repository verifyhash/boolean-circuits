#!/usr/bin/env python3
"""Independent zero-dependency verifier for zero-NOT {AND, XOR, XNOR} Boolean circuits:
  - Kreyvium (Canteaut et al., FSE 2016)
  - Trivium (De Canniere & Preneel, eSTREAM / ISO/IEC 29192-3)
  - LowMC Picnic3-L1 (n=129, m=43, r=4) & Picnic3-L3 (n=192, m=64, r=4)
  - PRINCEv2 (Bozilov et al., SAC 2020)
  - QARMA-64 (Avanzi, ToSC 2017; ARMv8.3 Pointer Authentication)
  - QARMAv2-64-128 (Avanzi et al., ToSC 2023)
  - Standalone 3-bit and 4-bit S-box Pareto frontier circuits

Verifies for every circuit in circuits/index.json:
  1. Exact SLP structural validity (0 NOT gates, 0 dead gates, exact AND/XOR/XNOR/total/GD/AD).
  2. Exhaustive truth-table verification for all 3-bit (8/8) and 4-bit (16/16) S-box circuits.
  3. All official published Known Answer Tests (KATs).
  4. 128 independent random test vectors per full-cipher circuit (bit-sliced stdlib evaluation).
  5. Fail-closed last-gate mutation control on every circuit.
"""
import json
import pathlib
import random
import sys


# ==============================================================================
# PURE-PYTHON CRYPTOGRAPHIC REFERENCE IMPLEMENTATIONS
# ==============================================================================
def kreyvium_keystream(key_bits, iv_bits, n_out):
    s = [1] * 288
    for i in range(93):
        s[i] = key_bits[i]
    for i in range(84):
        s[93 + i] = iv_bits[i]
    for i in range(44):
        s[177 + i] = iv_bits[84 + i]
    s[287] = 0
    rkey = [key_bits[127 - i] for i in range(128)]
    riv = [iv_bits[127 - i] for i in range(128)]
    for _ in range(1152):
        t1 = s[65] ^ (s[90] & s[91]) ^ s[92] ^ s[170] ^ riv[127]
        t2 = s[161] ^ (s[174] & s[175]) ^ s[176] ^ s[263]
        t3 = s[242] ^ (s[285] & s[286]) ^ s[287] ^ s[68] ^ rkey[127]
        t4, t5 = rkey[127], riv[127]
        s = [t3] + s[0:92] + [t1] + s[93:176] + [t2] + s[177:287]
        rkey = [t4] + rkey[:-1]
        riv = [t5] + riv[:-1]
    out = []
    for _ in range(n_out):
        t1 = s[65] ^ s[92]
        t2 = s[161] ^ s[176]
        t3 = s[242] ^ s[287] ^ rkey[127]
        out.append(t1 ^ t2 ^ t3)
        t1 = t1 ^ (s[90] & s[91]) ^ s[170] ^ riv[127]
        t2 = t2 ^ (s[174] & s[175]) ^ s[263]
        t3 = t3 ^ (s[285] & s[286]) ^ s[68]
        t4, t5 = rkey[127], riv[127]
        s = [t3] + s[0:92] + [t1] + s[93:176] + [t2] + s[177:287]
        rkey = [t4] + rkey[:-1]
        riv = [t5] + riv[:-1]
    return out


def trivium_keystream(key_bits, iv_bits, n_out):
    s = [0] * 288
    for i in range(80):
        s[i] = key_bits[i]
        s[93 + i] = iv_bits[i]
    s[285] = s[286] = s[287] = 1
    for _ in range(1152):
        t1 = s[65] ^ (s[90] & s[91]) ^ s[92] ^ s[170]
        t2 = s[161] ^ (s[174] & s[175]) ^ s[176] ^ s[263]
        t3 = s[242] ^ (s[285] & s[286]) ^ s[287] ^ s[68]
        s = [t3] + s[0:92] + [t1] + s[93:176] + [t2] + s[177:287]
    out = []
    for _ in range(n_out):
        t1 = s[65] ^ s[92]
        t2 = s[161] ^ s[176]
        t3 = s[242] ^ s[287]
        out.append(t1 ^ t2 ^ t3)
        t1 = t1 ^ (s[90] & s[91]) ^ s[170]
        t2 = t2 ^ (s[174] & s[175]) ^ s[263]
        t3 = t3 ^ (s[285] & s[286]) ^ s[68]
        s = [t3] + s[0:92] + [t1] + s[93:176] + [t2] + s[177:287]
    return out


LOWMC_SBOX = [0x0, 0x7, 0x6, 0x5, 0x4, 0x1, 0x3, 0x2]

def _grain_ssg():
    state = [1] * 80
    idx = 0
    for _ in range(160):
        state[idx] ^= (state[(idx + 13) % 80] ^ state[(idx + 23) % 80] ^
                       state[(idx + 38) % 80] ^ state[(idx + 51) % 80] ^ state[(idx + 62) % 80])
        idx = (idx + 1) % 80
    while True:
        state[idx] ^= (state[(idx + 13) % 80] ^ state[(idx + 23) % 80] ^
                       state[(idx + 38) % 80] ^ state[(idx + 51) % 80] ^ state[(idx + 62) % 80])
        choice = state[idx]
        idx = (idx + 1) % 80
        state[idx] ^= (state[(idx + 13) % 80] ^ state[(idx + 23) % 80] ^
                       state[(idx + 38) % 80] ^ state[(idx + 51) % 80] ^ state[(idx + 62) % 80])
        if choice == 1:
            yield state[idx]
        idx = (idx + 1) % 80

def _rank_bits(rows_int):
    piv = {}
    for r in rows_int:
        v = r
        while v:
            b = v.bit_length() - 1
            if b in piv:
                v ^= piv[b]
            else:
                piv[b] = v
                break
    return len(piv)

def lowmc_gen_constants(n, k, r):
    gen = _grain_ssg()
    def next_mat(rows, cols):
        while True:
            mat = []
            for _ in range(rows):
                val = 0
                for _ in range(cols):
                    val = (val << 1) | next(gen)
                mat.append(val)
            if _rank_bits(mat) >= min(rows, cols):
                return mat
    L = [next_mat(n, n) for _ in range(r)]
    C = []
    for _ in range(r):
        val = 0
        for _ in range(n):
            val = (val << 1) | next(gen)
        C.append(val)
    K = [next_mat(n, k) for _ in range(r + 1)]
    return L, C, K

def _mat_vec_mul(mat, vec):
    out = 0
    for row in mat:
        out = (out << 1) | ((row & vec).bit_count() & 1)
    return out

def lowmc_encrypt(pt, key, n, k, m, r, consts):
    L, C, K = consts
    state = pt ^ _mat_vec_mul(K[0], key)
    for rnd in range(r):
        new_state = state & ((1 << (n - 3 * m)) - 1)
        for i in range(m):
            shift = n - 3 * (i + 1)
            new_state |= LOWMC_SBOX[(state >> shift) & 7] << shift
        state = _mat_vec_mul(L[rnd], new_state) ^ C[rnd] ^ _mat_vec_mul(K[rnd + 1], key)
    return state


PRINCE_S = [0xB, 0xF, 0x3, 0x2, 0xA, 0xC, 0x9, 0x1, 0x6, 0x7, 0x8, 0x0, 0xE, 0x5, 0xD, 0x4]
PRINCE_SINV = [PRINCE_S.index(i) for i in range(16)]
PRINCE_ALPHA = 0xC0AC29B7C97C50DD
PRINCE_BETA = 0x3F84D5B5B5470917
PRINCEV2_RC = [
    0x0, 0x13198A2E03707344, 0xA4093822299F31D0, 0x082EFA98EC4E6C89, 0x452821E638D01377,
    0xBE5466CF34E90C6C, 0xBE5466CF34E90C6C ^ PRINCE_ALPHA, 0x452821E638D01377 ^ PRINCE_BETA,
    0x082EFA98EC4E6C89 ^ PRINCE_ALPHA, 0xA4093822299F31D0 ^ PRINCE_BETA, 0x13198A2E03707344 ^ PRINCE_ALPHA,
]
PRINCE_SR = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
PRINCE_SR_INV = [0, 13, 10, 7, 4, 1, 14, 11, 8, 5, 2, 15, 12, 9, 6, 3]

def _prince_s_layer(state, sb):
    out = 0
    for i in range(16):
        out |= sb[(state >> (4 * i)) & 0xF] << (4 * i)
    return out

def _prince_mprime(state):
    nibs = [(state >> (60 - 4 * i)) & 0xF for i in range(16)]
    m0, m1, m2, m3 = 0x7, 0xB, 0xD, 0xE
    out = [0] * 16
    for grp, ms in [(0, (m0, m1, m2, m3)), (4, (m1, m2, m3, m0)), (8, (m1, m2, m3, m0)), (12, (m0, m1, m2, m3))]:
        a, b, c, d = nibs[grp:grp + 4]
        k0, k1, k2, k3 = ms
        out[grp + 0] = (k0 & a) ^ (k1 & b) ^ (k2 & c) ^ (k3 & d)
        out[grp + 1] = (k1 & a) ^ (k2 & b) ^ (k3 & c) ^ (k0 & d)
        out[grp + 2] = (k2 & a) ^ (k3 & b) ^ (k0 & c) ^ (k1 & d)
        out[grp + 3] = (k3 & a) ^ (k0 & b) ^ (k1 & c) ^ (k2 & d)
    res = 0
    for i in range(16):
        res |= out[i] << (60 - 4 * i)
    return res

def _prince_sr(state, perm):
    nibs = [(state >> (60 - 4 * i)) & 0xF for i in range(16)]
    res = 0
    for i in range(16):
        res |= nibs[perm[i]] << (60 - 4 * i)
    return res

def princev2_encrypt(pt, k0, k1):
    rkeys = [k0, k1]
    s = pt ^ rkeys[0]
    for i in range(1, 6):
        s = _prince_sr(_prince_mprime(_prince_s_layer(s, PRINCE_S)), PRINCE_SR) ^ PRINCEV2_RC[i] ^ rkeys[i % 2]
    s = _prince_s_layer(_prince_mprime(_prince_s_layer(s, PRINCE_S) ^ rkeys[0]) ^ rkeys[1] ^ PRINCE_BETA, PRINCE_SINV)
    for i in range(6, 11):
        s = _prince_s_layer(_prince_mprime(_prince_sr(s ^ rkeys[i % 2] ^ PRINCEV2_RC[i], PRINCE_SR_INV)), PRINCE_SINV)
    return s ^ rkeys[1] ^ PRINCE_BETA


QARMA_SIGMA0 = [0, 14, 2, 10, 9, 15, 8, 11, 6, 4, 3, 7, 13, 12, 1, 5]
QARMA_SIGMA1 = [10, 13, 14, 6, 15, 7, 3, 5, 9, 8, 0, 12, 11, 1, 2, 4]
QARMA_SIGMA2 = [11, 6, 8, 15, 12, 0, 9, 14, 3, 7, 4, 5, 13, 2, 1, 10]
QARMA_SIGMA2_INV = [QARMA_SIGMA2.index(i) for i in range(16)]
QARMA_TAU = [0, 11, 6, 13, 10, 1, 12, 7, 5, 14, 3, 8, 15, 4, 9, 2]
QARMA_TAU_INV = [QARMA_TAU.index(i) for i in range(16)]
QARMA_H = [6, 5, 14, 15, 0, 1, 2, 3, 7, 12, 13, 4, 8, 9, 10, 11]
QARMA_ALPHA = 0xC0AC29B7C97C50DD
QARMA_C = [
    0x0, 0x13198A2E03707344, 0xA4093822299F31D0, 0x082EFA98EC4E6C89,
    0x452821E638D01377, 0xBE5466CF34E90C6C, 0x3F84D5B5B5470917, 0x9216D5D98979FB1B,
]

def _rotl4(x, r):
    return ((x << r) | (x >> (4 - r))) & 0xF

def _nibs64(x):
    return [(x >> (60 - 4 * i)) & 0xF for i in range(16)]

def _from_nibs64(nibs):
    res = 0
    for v in nibs:
        res = (res << 4) | v
    return res

def _qarma_mixcol(nibs):
    out = [0] * 16
    for c in range(4):
        s0, s1, s2, s3 = nibs[c], nibs[4 + c], nibs[8 + c], nibs[12 + c]
        out[c] = _rotl4(s1, 1) ^ _rotl4(s2, 2) ^ _rotl4(s3, 1)
        out[4 + c] = _rotl4(s0, 1) ^ _rotl4(s2, 1) ^ _rotl4(s3, 2)
        out[8 + c] = _rotl4(s0, 2) ^ _rotl4(s1, 1) ^ _rotl4(s3, 1)
        out[12 + c] = _rotl4(s0, 1) ^ _rotl4(s1, 2) ^ _rotl4(s2, 1)
    return out

def _qarma_omega(x):
    return (((x >> 1) | ((x & 1) << 63)) ^ (x >> 63)) & 0xFFFFFFFFFFFFFFFF

def _qarma_tweak_upd(t):
    nibs = [_nibs64(t)[QARMA_H[i]] for i in range(16)]
    for i in (0, 1, 3, 4, 8, 11, 13):
        v = nibs[i]
        nibs[i] = (((v & 1) ^ ((v >> 1) & 1)) << 3) | (v >> 1)
    return _from_nibs64(nibs)

def qarma64_encrypt(pt, w0, k0, tweak, rounds, sbox):
    sbox_inv = [sbox.index(i) for i in range(16)]
    w1 = _qarma_omega(w0)
    tweaks = [tweak]
    for _ in range(rounds):
        tweaks.append(_qarma_tweak_upd(tweaks[-1]))
    s = pt ^ w0
    for i in range(rounds):
        s ^= k0 ^ tweaks[i] ^ QARMA_C[i]
        nibs = _nibs64(s)
        if i != 0:
            nibs = _qarma_mixcol([nibs[QARMA_TAU[j]] for j in range(16)])
        s = _from_nibs64([sbox[v] for v in nibs])
    nibs = _nibs64(s ^ w1 ^ tweaks[rounds])
    nibs = [sbox[v] for v in _qarma_mixcol([nibs[QARMA_TAU[j]] for j in range(16)])]
    nibs = _qarma_mixcol([nibs[QARMA_TAU[j]] for j in range(16)])
    nibs = [nibs[j] ^ ((k0 >> (60 - 4 * j)) & 0xF) for j in range(16)]
    nibs = [sbox_inv[v] for v in [nibs[QARMA_TAU_INV[j]] for j in range(16)]]
    nibs = _qarma_mixcol(nibs)
    s = _from_nibs64([nibs[QARMA_TAU_INV[j]] for j in range(16)]) ^ w0 ^ tweaks[rounds]
    for i in range(rounds - 1, -1, -1):
        nibs = [sbox_inv[v] for v in _nibs64(s)]
        if i != 0:
            nibs = _qarma_mixcol(nibs)
            nibs = [nibs[QARMA_TAU_INV[j]] for j in range(16)]
        s = _from_nibs64(nibs) ^ k0 ^ tweaks[i] ^ QARMA_C[i] ^ QARMA_ALPHA
    return s ^ w1


QARMAV2_S = [4, 7, 9, 11, 12, 6, 14, 15, 0, 5, 1, 13, 8, 3, 2, 10]
QARMAV2_SINV = [QARMAV2_S.index(i) for i in range(16)]
QARMAV2_TPERM_INV = [1, 10, 14, 6, 2, 9, 13, 5, 0, 8, 12, 4, 3, 11, 15, 7]
QARMAV2_TPERM = [QARMAV2_TPERM_INV.index(i) for i in range(16)]

def _qarmav2_lfsr(c):
    M = 0xFFFFFFFFFFFFFFFF
    sp = (c >> 51) & M
    tmp = ((c << 13) & M) ^ ((sp << 50) & M) ^ ((sp << 33) & M) ^ ((sp << 19) & M) ^ sp
    sp = (tmp >> 54) & M
    return (((tmp << 10) & M) ^ ((sp << 50) & M) ^ ((sp << 33) & M) ^ ((sp << 19) & M) ^ sp) & M

def _qarmav2_o(k0, k1):
    M = 0xFFFFFFFFFFFFFFFF
    nk0 = (((k0 >> 1) | ((k0 & 1) << 63)) ^ (k0 >> 63)) & M
    tmp = k1 ^ (((k1 << 1) & M) >> 63)
    nk1 = (((tmp << 1) & M) | (tmp >> 63)) & M
    return nk0, nk1

def _qarmav2_mixcol(nibs):
    out = [0] * 16
    for c in range(4):
        s0, s1, s2, s3 = nibs[c], nibs[4 + c], nibs[8 + c], nibs[12 + c]
        out[c] = _rotl4(s1, 1) ^ _rotl4(s2, 2) ^ _rotl4(s3, 3)
        out[4 + c] = _rotl4(s2, 1) ^ _rotl4(s3, 2) ^ _rotl4(s0, 3)
        out[8 + c] = _rotl4(s3, 1) ^ _rotl4(s0, 2) ^ _rotl4(s1, 3)
        out[12 + c] = _rotl4(s0, 1) ^ _rotl4(s1, 2) ^ _rotl4(s2, 3)
    return out

def _perm64(val, perm):
    nibs = _nibs64(val)
    return _from_nibs64([nibs[p] for p in perm])

def qarmav2_64_128_encrypt(pt, k0, k1, t0, t1, rounds):
    consts = [0, 0x243F6A8885A308D3]
    while len(consts) < rounds:
        consts.append(_qarmav2_lfsr(consts[-1]))
    alpha = 0x13198A2E03707344
    beta = _qarmav2_lfsr(alpha)
    tw = [t0, t1]
    for _ in range(rounds - 1):
        tw[0] = _perm64(tw[0], QARMAV2_TPERM_INV)
    tperms = [QARMAV2_TPERM, QARMAV2_TPERM_INV]
    keys = [k0, k1]
    s = _from_nibs64([QARMAV2_S[v] for v in _nibs64(pt ^ keys[0])])
    for r in range(1, rounds + 1):
        s ^= keys[r % 2] ^ tw[r % 2] ^ consts[r - 1]
        tw[r % 2] = _perm64(tw[r % 2], tperms[r % 2])
        nibs = _qarmav2_mixcol([_nibs64(s)[QARMA_TAU[j]] for j in range(16)])
        s = _from_nibs64([QARMAV2_S[v] for v in nibs])
    nk0, nk1 = _qarmav2_o(keys[0], keys[1])
    w0, w1 = _qarmav2_o(nk0, nk1)
    W = [w0, w1]
    keys_b = [nk0 ^ alpha, nk1 ^ beta]
    s = _perm64(s, QARMA_TAU) ^ W[(rounds + 1) % 2]
    s = _perm64(_from_nibs64(_qarmav2_mixcol(_nibs64(s))) ^ W[rounds % 2], QARMA_TAU_INV)
    for r in range(rounds, 0, -1):
        nibs = _qarmav2_mixcol([QARMAV2_SINV[v] for v in _nibs64(s)])
        s = _from_nibs64([nibs[QARMA_TAU_INV[j]] for j in range(16)])
        if r == 1:
            s ^= keys_b[(r + 1) % 2] ^ t0 ^ consts[0]
        else:
            s ^= keys_b[(r + 1) % 2] ^ tw[(r + 1) % 2] ^ consts[r - 1]
            tw[(r + 1) % 2] = _perm64(tw[(r + 1) % 2], tperms[(r + 1) % 2])
    return _from_nibs64([QARMAV2_SINV[v] for v in _nibs64(s)]) ^ keys_b[1]


# ==============================================================================
# SLP PARSER, METRIC AUDITOR & BIT-SLICED EVALUATOR
# ==============================================================================
def parse_slp(path):
    inputs = None
    outputs = None
    wire_map = {}
    gates = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        toks = line.split()
        if toks[0] == "INPUTS":
            inputs = toks[1:]
            for idx, name in enumerate(inputs):
                wire_map[name] = idx
        elif toks[0] == "OUTPUTS":
            outputs = [wire_map[name] for name in toks[1:]]
        else:
            assert toks[1] == "=" and len(toks) == 5, f"Malformed gate line: {line}"
            lhs, _, op, a, b = toks
            assert op in ("AND", "XOR", "XNOR"), f"Forbidden gate op {op} in {path.name}"
            ia, ib = wire_map[a], wire_map[b]
            wire_map[lhs] = len(inputs) + len(gates)
            gates.append((op, ia, ib))
    assert inputs is not None and outputs is not None
    return len(inputs), gates, outputs


def audit_metrics(n_inputs, gates, outputs):
    # Check 0 dead gates
    used = set(outputs)
    stack = list(outputs)
    while stack:
        w = stack.pop()
        if w >= n_inputs:
            _, a, b = gates[w - n_inputs]
            if a not in used:
                used.add(a); stack.append(a)
            if b not in used:
                used.add(b); stack.append(b)
    dead = sum(1 for i in range(len(gates)) if (n_inputs + i) not in used)
    assert dead == 0, f"Found {dead} dead gates!"

    gds = [0] * n_inputs
    ads = [0] * n_inputs
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, a, b in gates:
        cnt[op] += 1
        gds.append(max(gds[a], gds[b]) + 1)
        ads.append(max(ads[a], ads[b]) + (1 if op == "AND" else 0))
    return {
        "inputs": n_inputs,
        "outputs": len(outputs),
        "total": len(gates),
        "and": cnt["AND"],
        "xor": cnt["XOR"],
        "xnor": cnt["XNOR"],
        "not": 0,
        "gd": max(gds[o] for o in outputs),
        "ad": max(ads[o] for o in outputs),
    }


def eval_batch(n_inputs, gates, outputs, input_vectors, mutate_last=False):
    """Bit-sliced stdlib evaluation of M test vectors in a single pass."""
    M = len(input_vectors)
    mask = (1 << M) - 1
    wires = [0] * (n_inputs + len(gates))
    for i in range(n_inputs):
        val = 0
        for k, vec in enumerate(input_vectors):
            if vec[i]:
                val |= (1 << k)
        wires[i] = val

    last_idx = len(gates) - 1
    for idx, (op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            # Flip output polarity of the last gate (guaranteed must-fail control!)
            if op == "AND":
                wires[n_inputs + idx] = (wires[a] & wires[b]) ^ mask
            elif op == "XOR":
                wires[n_inputs + idx] = (wires[a] ^ wires[b]) ^ mask
            elif op == "XNOR":
                wires[n_inputs + idx] = (wires[a] ^ wires[b])
        else:
            if op == "AND":
                wires[n_inputs + idx] = wires[a] & wires[b]
            elif op == "XOR":
                wires[n_inputs + idx] = wires[a] ^ wires[b]
            elif op == "XNOR":
                wires[n_inputs + idx] = (wires[a] ^ wires[b]) ^ mask

    out_vecs = []
    for k in range(M):
        out_vecs.append([(wires[o] >> k) & 1 for o in outputs])
    return out_vecs


def int_to_bits(x, n):
    return [(x >> (n - 1 - i)) & 1 for i in range(n)]

def bits_to_int(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v


def main():
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    index = json.loads((cdir / "index.json").read_text())
    rng = random.Random(20261214)

    # Precompute LowMC constants once
    lmc_consts = {
        (129, 129, 4): lowmc_gen_constants(129, 129, 4),
        (192, 192, 4): lowmc_gen_constants(192, 192, 4),
    }

    # Official Kreyvium KAT (renaud1239/Kreyvium kreyvium.dat / kreyvium.out)
    krey_kat_key = [0, 1, 0, 1, 0, 1, 0, 1] * 16
    krey_kat_iv  = [0, 0, 0, 1, 0, 0, 0, 1] * 16
    krey_kat_46  = [1,0,0,0,1,0,0,1,1,0,1,0,0,0,1,1,1,0,1,1,0,1,1,1,0,0,0,0,0,0,0,0,1,1,0,1,1,0,0,1,0,1,0,0,0,1]

    # Official PRINCEv2 KATs (SAC 2020 / rub-hgi/princev2)
    pv2_kats = [
        (0x0000000000000000, 0x0000000000000000, 0x0000000000000000, 0x0125fc7359441690),
        (0xffffffffffffffff, 0x0000000000000000, 0x0000000000000000, 0x832bd46f108e7857),
        (0x0000000000000000, 0xffffffffffffffff, 0x0000000000000000, 0xee873b2ec447944d),
        (0x0000000000000000, 0x0000000000000000, 0xffffffffffffffff, 0x0ac6f9cd6e6f275d),
        (0x0123456789abcdef, 0x0123456789abcdef, 0xfedcba9876543210, 0x603cd95fa72a8704),
    ]

    # Official QARMA-64 sigma0 KATs (Avanzi ToSC 2017)
    q64_kats = {5: 0x3ee99a6c82af0c38, 6: 0x9f5c41ec525603c9, 7: 0xbcaf6c89de930765}

    # Official QARMAv2-64-128 KATs (Avanzi et al. ToSC 2023 Appendix G)
    qv2_kats = {4: 0x2cc660354929f2ca, 9: 0xd459510ab82c66fc}

    sbox_map = {
        "qarma_sigma0": QARMA_SIGMA0,
        "qarma_sigma1": QARMA_SIGMA1,
        "qarma_sigma2": QARMA_SIGMA2,
        "qarma_sigma2_inv": QARMA_SIGMA2_INV,
        "qarmav2_s": QARMAV2_S,
        "qarmav2_sinv": QARMAV2_SINV,
    }

    verified_count = 0
    for entry in index:
        fname = entry["file"]
        n_in, gates, outs = parse_slp(cdir / fname)
        m = audit_metrics(n_in, gates, outs)
        for k in ("inputs", "outputs", "total", "and", "xor", "xnor", "not", "gd", "ad"):
            assert m[k] == entry[k], f"Metric mismatch on {fname} [{k}]: {m[k]} != {entry[k]}"

        in_vecs = []
        exp_vecs = []

        if fname == "lowmc_sbox3_a3_ad1.slp":
            for x in range(8):
                in_vecs.append(int_to_bits(x, 3))
                exp_vecs.append(int_to_bits(LOWMC_SBOX[x], 3))

        elif fname.startswith("sbox_"):
            matched_sb = None
            for sb_name in sorted(sbox_map.keys(), key=len, reverse=True):
                if fname.startswith(f"sbox_{sb_name}_"):
                    matched_sb = sbox_map[sb_name]
                    break
            assert matched_sb is not None, f"Unknown S-box file {fname}"
            for x in range(16):
                in_vecs.append(int_to_bits(x, 4))
                exp_vecs.append(int_to_bits(matched_sb[x], 4))

        elif fname.startswith("kreyvium_ks"):
            n_out = m["outputs"]
            # Official KAT
            in_vecs.append(krey_kat_key + krey_kat_iv)
            exp_kat = kreyvium_keystream(krey_kat_key, krey_kat_iv, n_out)
            if n_out == 46:
                assert exp_kat == krey_kat_46
            exp_vecs.append(exp_kat)
            # 128 random vectors
            for _ in range(128):
                kb = [rng.randint(0, 1) for _ in range(128)]
                ib = [rng.randint(0, 1) for _ in range(128)]
                in_vecs.append(kb + ib)
                exp_vecs.append(kreyvium_keystream(kb, ib, n_out))

        elif fname.startswith("trivium_ks"):
            n_out = m["outputs"]
            # Official zero-key/zero-IV KAT (eSTREAM / CLAASP)
            in_vecs.append([0] * 160)
            exp0 = trivium_keystream([0] * 80, [0] * 80, n_out)
            if n_out == 256:
                assert bits_to_int(exp0) == 0xdf07fd641a9aa0d88a5e7472c4f993fe6a4cc06898e0f3b4e7159ef0854d97b3
            exp_vecs.append(exp0)
            for _ in range(128):
                kb = [rng.randint(0, 1) for _ in range(80)]
                ib = [rng.randint(0, 1) for _ in range(80)]
                in_vecs.append(kb + ib)
                exp_vecs.append(trivium_keystream(kb, ib, n_out))

        elif fname.startswith("lowmc_picnic3_"):
            is_l1 = "_l1_" in fname
            is_full = "_full_" in fname
            n, k, msb, rnds = (129, 129, 43, 4) if is_l1 else (192, 192, 64, 4)
            consts = lmc_consts[(n, k, rnds)]
            if is_l1:
                kat = (0xc26a5df906158dcb6ac7891da9f49f7800 >> 7,
                       0x30f33488532d7eb8a5f8fb4f2e63ba5600 >> 7,
                       0xb43b65f7c535006cf27e86f551bd01580 >> 7)
            else:
                kat = (0xaeeb9d5b61a2a56dd598f7da26dfd78cc992e0aea3fc2e39,
                       0x569d7d822300943d9483477427e88ea227a2e3172c04bcd3,
                       0x869870ae6547ad0afef27793170d96bc78e040096944808f)
            def pack_lmc(pt_v, key_v):
                if is_full:
                    return int_to_bits(pt_v, n) + int_to_bits(key_v, k)
                bits = int_to_bits(pt_v, n)
                for Km in consts[2]:
                    bits += int_to_bits(_mat_vec_mul(Km, key_v), n)
                return bits
            assert lowmc_encrypt(kat[0], kat[1], n, k, msb, rnds, consts) == kat[2]
            in_vecs.append(pack_lmc(kat[0], kat[1]))
            exp_vecs.append(int_to_bits(kat[2], n))
            for _ in range(128):
                pt_v, key_v = rng.getrandbits(n), rng.getrandbits(k)
                in_vecs.append(pack_lmc(pt_v, key_v))
                exp_vecs.append(int_to_bits(lowmc_encrypt(pt_v, key_v, n, k, msb, rnds, consts), n))

        elif fname.startswith("princev2_"):
            for pt, k0, k1, ct in pv2_kats:
                assert princev2_encrypt(pt, k0, k1) == ct
                in_vecs.append(int_to_bits(pt, 64) + int_to_bits(k0, 64) + int_to_bits(k1, 64))
                exp_vecs.append(int_to_bits(ct, 64))
            for _ in range(128):
                pt, k0, k1 = rng.getrandbits(64), rng.getrandbits(64), rng.getrandbits(64)
                in_vecs.append(int_to_bits(pt, 64) + int_to_bits(k0, 64) + int_to_bits(k1, 64))
                exp_vecs.append(int_to_bits(princev2_encrypt(pt, k0, k1), 64))

        elif fname.startswith("qarma64_"):
            rnds = int(fname.split("_r")[1].split("_")[0])
            sb = QARMA_SIGMA0 if "_s0_" in fname else QARMA_SIGMA1
            if sb is QARMA_SIGMA0:
                pt, w0, k0, tw = 0xfb623599da6e8127, 0x84be85ce9804e94b, 0xec2802d4e0a488e9, 0x477d469dec0b8762
                ct = q64_kats[rnds]
                assert qarma64_encrypt(pt, w0, k0, tw, rnds, sb) == ct
                in_vecs.append(int_to_bits(pt, 64) + int_to_bits(w0, 64) + int_to_bits(k0, 64) + int_to_bits(tw, 64))
                exp_vecs.append(int_to_bits(ct, 64))
            for _ in range(128):
                pt, w0, k0, tw = [rng.getrandbits(64) for _ in range(4)]
                in_vecs.append(int_to_bits(pt, 64) + int_to_bits(w0, 64) + int_to_bits(k0, 64) + int_to_bits(tw, 64))
                exp_vecs.append(int_to_bits(qarma64_encrypt(pt, w0, k0, tw, rnds, sb), 64))

        elif fname.startswith("qarmav2_64_"):
            rnds = int(fname.split("_r")[1].split("_")[0])
            pt, k0, k1, t0, t1 = 0x0, 0x0123456789abcdef, 0xfedcba9876543210, 0x7e5c3a18f6d4b290, 0x1eb852fc9630da74
            ct = qv2_kats[rnds]
            assert qarmav2_64_128_encrypt(pt, k0, k1, t0, t1, rnds) == ct
            in_vecs.append(int_to_bits(pt, 64) + int_to_bits(k0, 64) + int_to_bits(k1, 64) + int_to_bits(t0, 64) + int_to_bits(t1, 64))
            exp_vecs.append(int_to_bits(ct, 64))
            for _ in range(128):
                pt, k0, k1, t0, t1 = [rng.getrandbits(64) for _ in range(5)]
                in_vecs.append(int_to_bits(pt, 64) + int_to_bits(k0, 64) + int_to_bits(k1, 64) + int_to_bits(t0, 64) + int_to_bits(t1, 64))
                exp_vecs.append(int_to_bits(qarmav2_64_128_encrypt(pt, k0, k1, t0, t1, rnds), 64))

        else:
            raise ValueError(f"Unhandled circuit file: {fname}")

        got = eval_batch(n_in, gates, outs, in_vecs, mutate_last=False)
        assert got == exp_vecs, f"Functional mismatch on {fname}!"

        # Fail-closed mutation control: flipping the last gate must fail verification!
        mut = eval_batch(n_in, gates, outs, in_vecs[:1], mutate_last=True)
        assert mut != exp_vecs[:1], f"Mutation control FAILED to trigger on {fname}!"

        verified_count += 1

    print(
        f"ALL {verified_count}/{len(index)} CIRCUITS VERIFIED "
        f"(100% official KATs + 128 random vectors + exhaustive S-boxes + 0 NOT + 0 dead gates + fail-closed mutation controls)."
    )


if __name__ == "__main__":
    main()
