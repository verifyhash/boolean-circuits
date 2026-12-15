#!/usr/bin/env python3
"""Standalone zero-dependency verifier for the 24 straight-line Boolean circuits in circuits/.

Checks for every circuit listed in circuits/index.json:
  1. SHA-256 digest and exact structural metrics (inputs, outputs, gates, AND, XOR, XNOR,
     NOT=0, AD, GD, basis, DAG acyclicity, 0 dead gates, 0 unused inputs).
  2. Functional correctness against independent algebraic reference implementations:
       - Binius Wiedemann binary tower T_3..T_7 (GF(2^8)..GF(2^128)) multiplication,
         inversion (0 -> 0), Frobenius squaring, and AES <-> T_3 field isomorphisms.
       - Grøstl-256 MixBytes 8x8 circulant MDS matrix circ(2,2,3,4,5,3,5,7) and full
         512-bit round core MixBytes o SubBytes, plus end-to-end official SHA-3
         Grøstl-256("") and Grøstl-256("abc") hash KATs executed through the SLP circuit.
       - LatticeFold / Goldilocks (p = 2^64 - 2^32 + 1) modular addition and 128-to-64 reduction.
       - LaBRADOR (q = 2^32 - 5) modular addition and 64-to-32 reduction.
       - TUOV 2x2 matrix inversion over GF(16) and GF(256) (singular matrices map to 0).
  3. Fail-closed last-gate mutation control: perturbing the final gate operator must trigger
     a functional mismatch on every circuit.
"""

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"

# ============================================================
# 1. Independent SLP Parser, Structural Checker, and Bit-Sliced Evaluator
# ============================================================

def parse_slp(path: Path):
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8")
    n_in = None
    outs = None
    gates = []
    defined = set()

    def parse_wire(tok: str) -> int:
        if tok.startswith("x"):
            idx = int(tok[1:])
            if idx < 0 or idx >= n_in:
                raise ValueError(f"Input wire out of range: {tok}")
            return idx
        if tok.startswith("w"):
            idx = int(tok[1:])
            if idx < n_in:
                raise ValueError(f"Gate wire id < n_in: {tok}")
            return idx
        raise ValueError(f"Invalid wire token: {tok}")

    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if toks[0] == "inputs":
            n_in = int(toks[1])
            defined = set(range(n_in))
        elif toks[0] == "outputs":
            outs = [parse_wire(t) for t in toks[1:]]
        else:
            if len(toks) != 5 or toks[1] != "=":
                raise ValueError(f"{path.name}:{lineno}: malformed gate line: {s}")
            dst = parse_wire(toks[0])
            expected_dst = n_in + len(gates)
            if dst != expected_dst:
                raise ValueError(f"{path.name}:{lineno}: expected w{expected_dst}, got {toks[0]}")
            op = toks[2]
            if op not in ("AND", "XOR", "XNOR"):
                raise ValueError(f"{path.name}:{lineno}: disallowed gate op {op}")
            a = parse_wire(toks[3])
            b = parse_wire(toks[4])
            if a not in defined or b not in defined:
                raise ValueError(f"{path.name}:{lineno}: non-DAG reference ({a}, {b}) at w{dst}")
            gates.append((op, a, b))
            defined.add(dst)

    if n_in is None or outs is None:
        raise ValueError(f"{path.name}: missing inputs/outputs header")
    for o in outs:
        if o not in defined:
            raise ValueError(f"{path.name}: undefined output wire w{o}")

    # Check dead gates and unused inputs
    used = [False] * (n_in + len(gates))
    stack = list(outs)
    for o in stack:
        used[o] = True
    while stack:
        w = stack.pop()
        if w >= n_in:
            _, a, b = gates[w - n_in]
            if not used[a]:
                used[a] = True
                stack.append(a)
            if not used[b]:
                used[b] = True
                stack.append(b)

    dead_gates = sum(1 for i in range(n_in, n_in + len(gates)) if not used[i])
    unused_inputs = sum(1 for i in range(n_in) if not used[i])
    if dead_gates != 0:
        raise ValueError(f"{path.name}: found {dead_gates} dead gates")
    if unused_inputs != 0:
        raise ValueError(f"{path.name}: found {unused_inputs} unused inputs")

    ad = [0] * (n_in + len(gates))
    gd = [0] * (n_in + len(gates))
    n_and = n_xor = n_xnor = 0
    for idx, (op, a, b) in enumerate(gates):
        wid = n_in + idx
        if op == "AND":
            n_and += 1
            ad[wid] = max(ad[a], ad[b]) + 1
        elif op == "XOR":
            n_xor += 1
            ad[wid] = max(ad[a], ad[b])
        elif op == "XNOR":
            n_xnor += 1
            ad[wid] = max(ad[a], ad[b])
        gd[wid] = max(gd[a], gd[b]) + 1

    basis = "{XOR}" if (n_and == 0 and n_xnor == 0) else ("{AND, XOR}" if n_xnor == 0 else "{AND, XOR, XNOR}")
    metrics = {
        "inputs": n_in,
        "outputs": len(outs),
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "xnor": n_xnor,
        "not": 0,
        "ad": max(ad[o] for o in outs),
        "gd": max(gd[o] for o in outs),
        "basis": basis,
        "sha256": sha,
    }
    return n_in, gates, outs, metrics

def eval_batch(n_in, gates, outs, inputs_list):
    nb = len(inputs_list)
    full_mask = (1 << nb) - 1
    wires = [0] * (n_in + len(gates))
    for i in range(n_in):
        acc = 0
        for k, x in enumerate(inputs_list):
            if (x >> i) & 1:
                acc |= (1 << k)
        wires[i] = acc
    for idx, (op, a, b) in enumerate(gates):
        va, vb = wires[a], wires[b]
        if op == "AND":
            wires[n_in + idx] = va & vb
        elif op == "XOR":
            wires[n_in + idx] = va ^ vb
        elif op == "XNOR":
            wires[n_in + idx] = (va ^ vb) ^ full_mask
    res = [0] * nb
    for oi, wid in enumerate(outs):
        v = wires[wid]
        for k in range(nb):
            if (v >> k) & 1:
                res[k] |= (1 << oi)
    return res

# ============================================================
# 2. Independent Algebraic Reference Implementations
# ============================================================

# --- Binius Wiedemann Binary Tower T_0 .. T_7 ---
def tower_mul_xprev(a: int, k: int) -> int:
    half = 1 << (k - 1)
    mask = (1 << half) - 1
    a0, a1 = a & mask, a >> half
    if k == 1:
        return a1 | ((a0 ^ a1) << 1)
    return a1 | ((a0 ^ tower_mul_xprev(a1, k - 1)) << half)

def tower_mul(a: int, b: int, k: int) -> int:
    if k == 0:
        return a & b
    half = 1 << (k - 1)
    mask = (1 << half) - 1
    a0, a1 = a & mask, a >> half
    b0, b1 = b & mask, b >> half
    p0 = tower_mul(a0, b0, k - 1)
    p1 = tower_mul(a1, b1, k - 1)
    p2 = tower_mul(a0 ^ a1, b0 ^ b1, k - 1)
    p1x = p1 if k == 1 else tower_mul_xprev(p1, k - 1)
    return (p0 ^ p1) | ((p2 ^ p0 ^ p1 ^ p1x) << half)

def tower_sq(a: int, k: int) -> int:
    return tower_mul(a, a, k)

def tower_inv(a: int, k: int) -> int:
    if a == 0:
        return 0
    if k == 0:
        return 1
    if k == 1:
        return tower_sq(a, 1)
    half = 1 << (k - 1)
    mask = (1 << half) - 1
    a0, a1 = a & mask, a >> half
    ab = tower_mul(a0, a1, k - 1)
    x_ab = ab if k == 1 else tower_mul_xprev(ab, k - 1)
    norm = tower_sq(a0, k - 1) ^ x_ab ^ tower_sq(a1, k - 1)
    ninv = tower_inv(norm, k - 1)
    a1x = a1 if k == 1 else tower_mul_xprev(a1, k - 1)
    return tower_mul(a0 ^ a1x, ninv, k - 1) | (tower_mul(a1, ninv, k - 1) << half)

# --- AES GF(2^8), GF(16), and Grøstl-256 ---
def gf16_mul(a: int, b: int) -> int:
    p = 0
    for _ in range(4):
        if b & 1: p ^= a
        hi = a & 8
        a = (a << 1) & 15
        if hi: a ^= 0x3
        b >>= 1
    return p

def aes_mul(a: int, b: int) -> int:
    p = 0
    for _ in range(8):
        if b & 1: p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xff
        if hi: a ^= 0x1b
        b >>= 1
    return p

def aes_sbox(x: int) -> int:
    if x == 0:
        inv = 0
    else:
        inv, b, e = 1, x, 254
        while e:
            if e & 1: inv = aes_mul(inv, b)
            b = aes_mul(b, b)
            e >>= 1
    out = 0x63
    for i in range(8):
        bit = ((inv >> i) ^ (inv >> ((i+4)%8)) ^ (inv >> ((i+5)%8)) ^ (inv >> ((i+6)%8)) ^ (inv >> ((i+7)%8))) & 1
        out ^= (bit << i)
    return out

AES_SBOX = [aes_sbox(i) for i in range(256)]
GROSTL_B = [2, 2, 3, 4, 5, 3, 5, 7]

def grostl_mixbytes_col(x64: int) -> int:
    col = [(x64 >> (8 * r)) & 0xff for r in range(8)]
    out = 0
    for r in range(8):
        v = 0
        for c in range(8):
            v ^= aes_mul(GROSTL_B[(c - r) % 8], col[c])
        out |= (v << (8 * r))
    return out

def grostl_round_ref(x512: int) -> int:
    out = 0
    for c in range(8):
        col = (x512 >> (64 * c)) & ((1 << 64) - 1)
        sb = 0
        for r in range(8):
            sb |= AES_SBOX[(col >> (8 * r)) & 0xff] << (8 * r)
        out |= grostl_mixbytes_col(sb) << (64 * c)
    return out

def grostl256_hash_via_slp(msg: bytes, gates, outs) -> str:
    rem = len(msg) % 64
    pad_len = (64 - (rem + 9) % 64) % 64
    padded = msg + b"\x80" + b"\x00" * pad_len
    nblocks = (len(padded) + 8) // 64
    padded += nblocks.to_bytes(8, "big")
    h = (256).to_bytes(64, "big")

    def run_perm(state_bytes: bytes, is_q: bool) -> bytes:
        shifts = [1, 3, 5, 7, 0, 2, 4, 6] if is_q else [0, 1, 2, 3, 4, 5, 6, 7]
        st = [[state_bytes[8 * c + r] for c in range(8)] for r in range(8)]
        for rnd in range(10):
            if not is_q:
                for c in range(8): st[0][c] ^= ((c << 4) ^ rnd)
            else:
                for r in range(7):
                    for c in range(8): st[r][c] ^= 0xff
                for c in range(8): st[7][c] ^= ((c << 4) ^ rnd) ^ 0xff
            for r in range(8):
                s = shifts[r]
                st[r] = [st[r][(c + s) % 8] for c in range(8)]
            x512 = 0
            for c in range(8):
                for r in range(8):
                    x512 |= st[r][c] << (64 * c + 8 * r)
            y512 = eval_batch(512, gates, outs, [x512])[0]
            for c in range(8):
                for r in range(8):
                    st[r][c] = (y512 >> (64 * c + 8 * r)) & 0xff
        out = bytearray(64)
        for c in range(8):
            for r in range(8):
                out[8 * c + r] = st[r][c]
        return bytes(out)

    for i in range(0, len(padded), 64):
        m = padded[i:i + 64]
        hm = bytes(a ^ b for a, b in zip(h, m))
        p_hm = run_perm(hm, False)
        q_m = run_perm(m, True)
        h = bytes(a ^ b ^ c for a, b, c in zip(p_hm, q_m, h))
    p_h = run_perm(h, False)
    return bytes(a ^ b for a, b in zip(p_h, h))[32:].hex()

# --- TUOV 2x2 Matrix Inversion ---
def mat2x2_inv_ref(x: int, bits: int, mul_fn) -> int:
    mask = (1 << bits) - 1
    a = x & mask
    b = (x >> bits) & mask
    c = (x >> (2 * bits)) & mask
    d = (x >> (3 * bits)) & mask
    det = mul_fn(a, d) ^ mul_fn(b, c)
    if det == 0:
        return 0
    inv, base, e = 1, det, (1 << bits) - 2
    while e:
        if e & 1: inv = mul_fn(inv, base)
        base = mul_fn(base, base)
        e >>= 1
    return (mul_fn(d, inv) |
            (mul_fn(b, inv) << bits) |
            (mul_fn(c, inv) << (2 * bits)) |
            (mul_fn(a, inv) << (3 * bits)))

# ============================================================
# 3. Main Verification Routine
# ============================================================

def main():
    index_path = CIRCUITS_DIR / "index.json"
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    circuits = idx["circuits"]
    assert idx["count"] == len(circuits), "index.json count mismatch"

    rng = random.Random(20261215)
    P_GOLD = (1 << 64) - (1 << 32) + 1
    Q_LABR = (1 << 32) - 5

    # Cache iso tables to verify mutual inverse & ring homomorphism
    iso_tables = {}

    for rec in circuits:
        name = rec["name"]
        fpath = CIRCUITS_DIR / rec["file"]
        n_in, gates, outs, metrics = parse_slp(fpath)
        for key in ("inputs", "outputs", "gates", "and", "xor", "xnor", "not", "ad", "gd", "basis", "sha256"):
            if metrics[key] != rec[key]:
                raise AssertionError(f"{name}: metric mismatch on {key}: parsed={metrics[key]} index={rec[key]}")

        # Select reference and test vectors
        note = ""
        if name.startswith("binius_t") and name.endswith("_mul"):
            k = int(name.split("_t")[1].split("_")[0])
            bits = 1 << k
            mask = (1 << bits) - 1
            vecs = [0, 1 | (1 << bits), (1 << (bits // 2)) | (1 << (bits + bits // 2)), mask | (mask << bits)]
            vecs += [rng.randrange(1 << (2 * bits)) for _ in range(256)]
            ref = lambda x, kk=k, bb=bits, mm=mask: tower_mul(x & mm, x >> bb, kk)
            note = f"{len(vecs)} vecs"
        elif name.startswith("binius_t") and name.endswith("_inv"):
            k = int(name.split("_t")[1].split("_")[0])
            bits = 1 << k
            mask = (1 << bits) - 1
            if k == 3:
                vecs = list(range(256))
                note = "exhaustive 256"
            else:
                vecs = [0, 1, 2, 1 << (bits // 2), mask, mask - 1] + [rng.randrange(1 << bits) for _ in range(256)]
                note = f"{len(vecs)} vecs"
            ref = lambda x, kk=k: tower_inv(x, kk)
        elif name in ("binius_aes_to_t3_iso", "binius_t3_to_aes_iso"):
            vecs = list(range(256))
            got = eval_batch(n_in, gates, outs, vecs)
            iso_tables[name] = got
            # Check F_2 linearity & bijection
            assert len(set(got)) == 256, f"{name}: not bijective"
            assert got[0] == 0 and got[1] == 1, f"{name}: does not preserve 0 and 1"
            for _ in range(512):
                a, b = rng.randrange(256), rng.randrange(256)
                assert got[a ^ b] == (got[a] ^ got[b]), f"{name}: not F_2-linear"
                if name == "binius_aes_to_t3_iso":
                    assert got[aes_mul(a, b)] == tower_mul(got[a], got[b], 3), f"{name}: not field iso"
                else:
                    assert got[tower_mul(a, b, 3)] == aes_mul(got[a], got[b]), f"{name}: not field iso"
            ref = lambda x, tbl=got: tbl[x]
            note = "exhaustive 256 + homomorphism"
        elif name == "binius_t7_square":
            vecs = [1 << i for i in range(128)] + [0, (1 << 128) - 1] + [rng.randrange(1 << 128) for _ in range(256)]
            ref = lambda x: tower_sq(x, 7)
            note = "128 basis + 258 vecs"
        elif name in ("grostl_mixbytes_col_minxor", "grostl_mixbytes_col_d5"):
            vecs = [1 << i for i in range(64)] + [0, (1 << 64) - 1] + [rng.randrange(1 << 64) for _ in range(256)]
            ref = grostl_mixbytes_col
            note = "64 basis + 258 vecs"
        elif name == "grostl256_round_512":
            vecs = [0, (1 << 512) - 1] + [rng.randrange(1 << 512) for _ in range(128)]
            ref = grostl_round_ref
            # Official SHA-3 Grøstl-256 KATs executed directly through the SLP circuit!
            d0 = grostl256_hash_via_slp(b"", gates, outs)
            assert d0 == "1a52d11d550039be16107f9c58db9ebcc417f16f736adb2502567119f0083467", f"Grøstl-256('') KAT fail: {d0}"
            d_abc = grostl256_hash_via_slp(b"abc", gates, outs)
            assert d_abc == "f3c1bb19c048801326a7efbcf16e3d7887446249829c379e1840d1a3a1e7d4d2", f"Grøstl-256('abc') KAT fail: {d_abc}"
            note = "KATs('','abc') + 130 vecs"
        elif name in ("goldilocks_add_minand", "goldilocks_add_lowad"):
            vecs = [
                0,
                (P_GOLD - 1) | ((P_GOLD - 1) << 64),
                (P_GOLD - 1) | (1 << 64),
                ((1 << 64) - (1 << 32)) | (1 << 64),
                ((1 << 32)) | ((P_GOLD - (1 << 32)) << 64),
            ] + [rng.randrange(P_GOLD) | (rng.randrange(P_GOLD) << 64) for _ in range(512)]
            ref = lambda x: ((x & ((1 << 64) - 1)) + (x >> 64)) % P_GOLD
            note = f"{len(vecs)} vecs"
        elif name == "goldilocks_reduce128":
            vecs = [
                0, 1, P_GOLD - 1, P_GOLD, P_GOLD + 1,
                (1 << 64) - 1, 1 << 64, (1 << 96) - 1, 1 << 96,
                (1 << 128) - 1, (P_GOLD - 1) * (P_GOLD - 1),
            ] + [rng.randrange(1 << 128) for _ in range(512)]
            ref = lambda x: x % P_GOLD
            note = f"{len(vecs)} vecs"
        elif name in ("labrador_q32m5_add_minand", "labrador_q32m5_add_lowad"):
            vecs = [
                0,
                (Q_LABR - 1) | ((Q_LABR - 1) << 32),
                (Q_LABR - 1) | (1 << 32),
                (Q_LABR - 5) | (5 << 32),
            ] + [rng.randrange(Q_LABR) | (rng.randrange(Q_LABR) << 32) for _ in range(512)]
            ref = lambda x: ((x & 0xffffffff) + (x >> 32)) % Q_LABR
            note = f"{len(vecs)} vecs"
        elif name == "labrador_q32m5_reduce64":
            vecs = [
                0, 1, Q_LABR - 1, Q_LABR, Q_LABR + 1,
                0xffffffff, 1 << 32, (1 << 64) - 1, (Q_LABR - 1) * (Q_LABR - 1),
            ] + [rng.randrange(1 << 64) for _ in range(512)]
            ref = lambda x: x % Q_LABR
            note = f"{len(vecs)} vecs"
        elif name == "tuov_gf16_mat2x2_inv":
            vecs = [0, 0x1001, 0x1111, 0xffff, 0x2345] + [rng.randrange(1 << 16) for _ in range(1024)]
            ref = lambda x: mat2x2_inv_ref(x, 4, gf16_mul)
            note = f"{len(vecs)} vecs"
        elif name == "tuov_gf256_mat2x2_inv":
            vecs = [0, 0x01000001, 0x01010101, 0xffffffff] + [rng.randrange(1 << 32) for _ in range(512)]
            ref = lambda x: mat2x2_inv_ref(x, 8, aes_mul)
            note = f"{len(vecs)} vecs"
        else:
            raise ValueError(f"Unknown circuit name: {name}")

        got = eval_batch(n_in, gates, outs, vecs)
        for x, y in zip(vecs, got):
            ry = ref(x)
            if y != ry:
                raise AssertionError(f"{name}: functional mismatch at x={x:#x}: got={y:#x} ref={ry:#x}")

        # Fail-closed last-gate mutation control
        mut_gates = list(gates)
        lop, la, lb = mut_gates[-1]
        mut_gates[-1] = ("XOR" if lop != "XOR" else "AND", la, lb)
        mut_vecs = vecs[-min(64, len(vecs)):]
        mut_got = eval_batch(n_in, mut_gates, outs, mut_vecs)
        ref_slice = got[-len(mut_vecs):]
        if not any(mg != rg for mg, rg in zip(mut_got, ref_slice)):
            raise AssertionError(f"{name}: mutation control failed (no mismatch on flipped last gate)")

        print(f"  [OK] {rec['file']:34s} G={metrics['gates']:6d} "
              f"(AND={metrics['and']:4d} XOR={metrics['xor']:5d} XNOR={metrics['xnor']:3d} NOT=0) "
              f"AD={metrics['ad']:2d} GD={metrics['gd']:3d} [{note} + mutation OK]")

    # Verify AES <-> T_3 mutual inverse property
    a2t = iso_tables["binius_aes_to_t3_iso"]
    t2a = iso_tables["binius_t3_to_aes_iso"]
    for x in range(256):
        assert t2a[a2t[x]] == x and a2t[t2a[x]] == x, "AES <-> T_3 mutual inverse mismatch"
    print(f"\n[VERIFY PASS] All {len(circuits)}/{len(circuits)} circuits verified "
          f"(0 NOT, 0 dead gates, 0 unused inputs, KATs + algebraic + mutation PASS).")

if __name__ == "__main__":
    main()
