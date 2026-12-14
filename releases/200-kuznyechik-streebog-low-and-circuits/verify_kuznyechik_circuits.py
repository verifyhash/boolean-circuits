#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the Kuznyechik / Streebog (GOST R 34.12-2015,
GOST R 34.11-2012, RFC 7801, RFC 6986) Boolean circuit suite.

Checks performed for every circuit in circuits/index.json:
  1. Syntactic validity, 0 NOT gates, 0 dead gates, and exact match of total_gates,
     and, xor, xnor, gate_depth, and and_depth against circuits/index.json.
  2. Exhaustive 256/256 verification for all 8-bit forward Pi and inverse Pi^-1 S-box circuits.
  3. Official RFC 7801 Section 5.4/5.5/5.6 KATs plus 128 independent random vectors
     for all full 10-round Kuznyechik-128 encryption and decryption circuits.
  4. Fail-closed last-gate mutation control (mutating the final gate MUST fail verification).
"""
import json
import random
import re
import sys
from pathlib import Path

# Official GOST R 34.12-2015 / GOST R 34.11-2012 / RFC 7801 Section 4.1 S-box Pi
PI_TABLE = [
    252, 238, 221,  17, 207, 110,  49,  22, 251, 196, 250, 218,  35, 197,   4,  77,
    233, 119, 240, 219, 147,  46, 153, 186,  23,  54, 241, 187,  20, 205,  95, 193,
    249,  24, 101,  90, 226,  92, 239,  33, 129,  28,  60,  66, 139,   1, 142,  79,
      5, 132,   2, 174, 227, 106, 143, 160,   6,  11, 237, 152, 127, 212, 211,  31,
    235,  52,  44,  81, 234, 200,  72, 171, 242,  42, 104, 162, 253,  58, 206, 204,
    181, 112,  14,  86,   8,  12, 118,  18, 191, 114,  19,  71, 156, 183,  93, 135,
     21, 161, 150,  41,  16, 123, 154, 199, 243, 145, 120, 111, 157, 158, 178, 177,
     50, 117,  25,  61, 255,  53, 138, 126, 109,  84, 198, 128, 195, 189,  13,  87,
    223, 245,  36, 169,  62, 168,  67, 201, 215, 121, 214, 246, 124,  34, 185,   3,
    224,  15, 236, 222, 122, 148, 176, 188, 220, 232,  40,  80,  78,  51,  10,  74,
    167, 151,  96, 115,  30,   0,  98,  68,  26, 184,  56, 130, 100, 159,  38,  65,
    173,  69,  70, 146,  39,  94,  85,  47, 140, 163, 165, 125, 105, 213, 149,  59,
      7,  88, 179,  64, 134, 172,  29, 247,  48,  55, 107, 228, 136, 217, 231, 137,
    225,  27, 131,  73,  76,  63, 248, 254, 141,  83, 170, 144, 202, 216, 133,  97,
     32, 113, 103, 164,  45,  43,   9,  91, 203, 155,  37, 208, 190, 229, 108,  82,
     89, 166, 116, 210, 230, 244, 180, 192, 209, 102, 175, 194,  57,  75,  99, 182,
]
PI_INV_TABLE = [0] * 256
for _i, _v in enumerate(PI_TABLE):
    PI_INV_TABLE[_v] = _i

L_COEFFS = [148, 32, 133, 16, 194, 192, 1, 251, 1, 192, 194, 16, 133, 32, 148, 1]


def gf256_mul(a: int, b: int) -> int:
    """Multiply in GF(2)[x] / (x^8 + x^7 + x^6 + x + 1) (RFC 7801 Section 4.1)."""
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0xC3
        b >>= 1
    return r


def l_func(st):
    acc = 0
    for c, b in zip(L_COEFFS, st):
        acc ^= gf256_mul(c, b)
    return acc


def L_func(st):
    s = list(st)
    for _ in range(16):
        s = [l_func(s)] + s[:15]
    return s


def L_inv_func(st):
    s = list(st)
    for _ in range(16):
        rot = s[1:] + [s[0]]
        s = s[1:] + [l_func(rot)]
    return s


def kuz_key_schedule(master_key: bytes):
    K = [list(master_key[:16]), list(master_key[16:])]
    for i in range(4):
        k1, k2 = K[-2], K[-1]
        for j in range(1, 9):
            C = L_func([0] * 15 + [8 * i + j])
            t = L_func([PI_TABLE[a ^ b] for a, b in zip(k1, C)])
            k1, k2 = [a ^ b for a, b in zip(t, k2)], k1
        K.append(k1)
        K.append(k2)
    return K


def kuz_encrypt(pt, rkeys):
    s = list(pt)
    for r in range(9):
        s = L_func([PI_TABLE[a ^ b] for a, b in zip(s, rkeys[r])])
    return [a ^ b for a, b in zip(s, rkeys[9])]


def kuz_decrypt(ct, rkeys):
    s = [a ^ b for a, b in zip(ct, rkeys[9])]
    for r in range(8, -1, -1):
        s = L_inv_func(s)
        s = [PI_INV_TABLE[b] for b in s]
        s = [a ^ b for a, b in zip(s, rkeys[r])]
    return s


def parse_slp(path: Path):
    lines = path.read_text().splitlines()
    n_in = n_out = None
    in_slp = False
    gates = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("Inputs:"):
            m = re.match(r"Inputs:\s*x1:x(\d+)$", line)
            assert m, f"Bad Inputs line: {line}"
            n_in = int(m.group(1))
        elif line.startswith("Outputs:"):
            m = re.match(r"Outputs:\s*y1:y(\d+)$", line)
            assert m, f"Bad Outputs line: {line}"
            n_out = int(m.group(1))
        elif line == "begin SLP":
            in_slp = True
        elif line == "end SLP":
            in_slp = False
        elif in_slp:
            parts = line.split()
            assert len(parts) == 4, f"Malformed gate line: {line}"
            op, out_w, in1, in2 = parts
            assert op in ("AND", "XOR", "XNOR"), f"Disallowed gate op {op} in {path.name}"
            gates.append((op, out_w, in1, in2))

    assert n_in is not None and n_out is not None and gates, f"Empty/invalid SLP: {path}"

    # Build topological wire table, depths, and dead-gate check
    defined = {f"x{i}": i - 1 for i in range(1, n_in + 1)}
    gd = {f"x{i}": 0 for i in range(1, n_in + 1)}
    ad = {f"x{i}": 0 for i in range(1, n_in + 1)}
    ref = {f"x{i}": 0 for i in range(1, n_in + 1)}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0, "NOT": 0}
    compiled = []

    for idx, (op, out_w, in1, in2) in enumerate(gates):
        assert in1 in defined and in2 in defined, f"Undefined input in {path.name}: {in1}, {in2}"
        assert out_w not in defined, f"Duplicate wire definition {out_w} in {path.name}"
        wid = n_in + idx
        defined[out_w] = wid
        ref[in1] = ref.get(in1, 0) + 1
        ref[in2] = ref.get(in2, 0) + 1
        ref[out_w] = 0
        gd[out_w] = max(gd[in1], gd[in2]) + 1
        ad[out_w] = max(ad[in1], ad[in2]) + (1 if op == "AND" else 0)
        counts[op] += 1
        compiled.append((op, wid, defined[in1], defined[in2]))

    out_names = [f"y{i}" for i in range(1, n_out + 1)]
    for yn in out_names:
        assert yn in defined, f"Missing output wire {yn} in {path.name}"
        ref[yn] += 1

    dead = sum(1 for w, c in ref.items() if not w.startswith("x") and c == 0)
    out_ids = [defined[yn] for yn in out_names]
    metrics = {
        "inputs": n_in,
        "outputs": n_out,
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": counts["NOT"],
        "gate_depth": max(gd[yn] for yn in out_names),
        "and_depth": max(ad[yn] for yn in out_names),
        "dead_gates": dead,
    }
    return n_in, out_ids, compiled, metrics


def eval_slp_bitsliced(n_in, out_ids, compiled, in_vecs, n_vec):
    mask_all = (1 << n_vec) - 1
    w = [0] * (n_in + len(compiled))
    for i in range(n_in):
        w[i] = in_vecs[i]
    for op, wid, a, b in compiled:
        if op == "AND":
            w[wid] = w[a] & w[b]
        elif op == "XOR":
            w[wid] = w[a] ^ w[b]
        elif op == "XNOR":
            w[wid] = (w[a] ^ w[b]) ^ mask_all
    return [w[oid] for oid in out_ids]


def verify_sbox(n_in, out_ids, compiled, expected_table):
    in_vecs = [sum(((x >> i) & 1) << x for x in range(256)) for i in range(8)]
    out_vecs = eval_slp_bitsliced(n_in, out_ids, compiled, in_vecs, 256)
    for x in range(256):
        y = 0
        for b in range(8):
            if (out_vecs[b] >> x) & 1:
                y |= 1 << b
        if y != expected_table[x]:
            return False, f"Mismatch at x=0x{x:02x}: got 0x{y:02x}, expected 0x{expected_table[x]:02x}"
    return True, "256/256 exact"


def verify_cipher(n_in, out_ids, compiled, mode, test_cases):
    n_vec = len(test_cases)
    in_vecs = [0] * n_in
    for vi, (blk, rks, _) in enumerate(test_cases):
        bit_v = 1 << vi
        for bi in range(16):
            bv = blk[bi]
            for b in range(8):
                if (bv >> b) & 1:
                    in_vecs[bi * 8 + b] |= bit_v
        for r in range(10):
            base = 128 * (r + 1)
            for bi in range(16):
                kv = rks[r][bi]
                for b in range(8):
                    if (kv >> b) & 1:
                        in_vecs[base + bi * 8 + b] |= bit_v

    out_vecs = eval_slp_bitsliced(n_in, out_ids, compiled, in_vecs, n_vec)
    for vi, (_, _, exp_out) in enumerate(test_cases):
        got = []
        for bi in range(16):
            bv = 0
            for b in range(8):
                if (out_vecs[bi * 8 + b] >> vi) & 1:
                    bv |= 1 << b
            got.append(bv)
        if got != exp_out:
            return False, f"Mismatch on vector #{vi}: got {bytes(got).hex()}, expected {bytes(exp_out).hex()}"
    return True, f"RFC 7801 KAT + {n_vec - 1} random vectors exact"


def mutate_last_gate(compiled):
    mut = list(compiled)
    op, wid, a, b = mut[-1]
    new_op = "XNOR" if op == "XOR" else "XOR"
    mut[-1] = (new_op, wid, a, b)
    return mut


def main():
    root = Path(__file__).resolve().parent
    index = json.loads((root / "circuits" / "index.json").read_text())

    # Verify RFC 7801 official key schedule and encryption/decryption KATs first
    master_key = bytes.fromhex("8899aabbccddeeff0011223344556677fedcba98765432100123456789abcdef")
    rkeys_kat = kuz_key_schedule(master_key)
    assert bytes(rkeys_kat[9]).hex() == "72e9dd7416bcf45b755dbaa88e4a4043"
    pt_kat = list(bytes.fromhex("1122334455667700ffeeddccbbaa9988"))
    ct_kat = list(bytes.fromhex("7f679d90bebc24305a468d42b9d4edcd"))
    assert kuz_encrypt(pt_kat, rkeys_kat) == ct_kat
    assert kuz_decrypt(ct_kat, rkeys_kat) == pt_kat

    rng = random.Random(20261214)
    enc_cases = [(pt_kat, rkeys_kat, ct_kat)]
    dec_cases = [(ct_kat, rkeys_kat, pt_kat)]
    for _ in range(128):
        p = [rng.randrange(256) for _ in range(16)]
        rks = [[rng.randrange(256) for _ in range(16)] for _ in range(10)]
        c = kuz_encrypt(p, rks)
        enc_cases.append((p, rks, c))
        dec_cases.append((c, rks, p))

    print(f"Verifying {len(index)} circuits from circuits/index.json...")
    for entry in index:
        slp_path = root / entry["file"]
        n_in, out_ids, compiled, metrics = parse_slp(slp_path)
        for k in ("inputs", "outputs", "total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert metrics[k] == entry[k], f"{entry['name']}: {k} mismatch ({metrics[k]} != {entry[k]})"
        assert metrics["not"] == 0, f"{entry['name']}: non-zero NOT count"
        assert metrics["dead_gates"] == 0, f"{entry['name']}: non-zero dead gates"

        kind = entry["kind"]
        if kind == "sbox_forward":
            ok, msg = verify_sbox(n_in, out_ids, compiled, PI_TABLE)
            assert ok, f"{entry['name']}: {msg}"
            ok_mut, _ = verify_sbox(n_in, out_ids, mutate_last_gate(compiled), PI_TABLE)
            assert not ok_mut, f"{entry['name']}: mutation control unexpectedly passed!"
        elif kind == "sbox_inverse":
            ok, msg = verify_sbox(n_in, out_ids, compiled, PI_INV_TABLE)
            assert ok, f"{entry['name']}: {msg}"
            ok_mut, _ = verify_sbox(n_in, out_ids, mutate_last_gate(compiled), PI_INV_TABLE)
            assert not ok_mut, f"{entry['name']}: mutation control unexpectedly passed!"
        elif kind == "cipher_enc":
            ok, msg = verify_cipher(n_in, out_ids, compiled, "enc", enc_cases)
            assert ok, f"{entry['name']}: {msg}"
            ok_mut, _ = verify_cipher(n_in, out_ids, mutate_last_gate(compiled), "enc", enc_cases[:2])
            assert not ok_mut, f"{entry['name']}: mutation control unexpectedly passed!"
        elif kind == "cipher_dec":
            ok, msg = verify_cipher(n_in, out_ids, compiled, "dec", dec_cases)
            assert ok, f"{entry['name']}: {msg}"
            ok_mut, _ = verify_cipher(n_in, out_ids, mutate_last_gate(compiled), "dec", dec_cases[:2])
            assert not ok_mut, f"{entry['name']}: mutation control unexpectedly passed!"
        else:
            raise ValueError(f"Unknown circuit kind: {kind}")

        print(
            f"  [PASS] {entry['name']:28s} | Total={metrics['total_gates']:5d} "
            f"| AND={metrics['and']:4d} | XOR={metrics['xor']:5d} | XNOR={metrics['xnor']:4d} "
            f"| NOT=0 | GD={metrics['gate_depth']:4d} | AD={metrics['and_depth']:2d} | {msg} | mut=FAIL_OK"
        )

    print(f"ALL {len(index)} CIRCUITS VERIFIED 100% (EXACT + 0 NOT + 0 DEAD + MUTATION CONTROL PASSED).")


if __name__ == "__main__":
    main()
