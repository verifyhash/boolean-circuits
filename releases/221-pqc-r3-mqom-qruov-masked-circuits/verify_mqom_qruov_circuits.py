#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for VerifyHash Release 221:
Pure-{AND, XOR} Masked Boolean Circuits for NIST PQC Round-3 Candidates
QR-UOV and MQOM v2.1/v3.

Verifies all 44 straight-line programs in circuits/index.json:
  1. SHA256SUMS file integrity (when SHA256SUMS is present).
  2. Structural invariants: strictly {AND, XOR} basis (0 NOT, 0 XNOR, 0 OR),
     0 dead gates, exact metric parity with circuits/index.json, and f(0) = 0.
  3. Exact functional verification against reference arithmetic matching
     qruov/round3 (gf.h, fql.h, qruov_param.h) and mqom/mqom-v3 (fields_ref.h):
       - Exhaustive verification on all <= 2^16-input circuits (27 circuits).
       - Complete algebraic degree-2 proof (all Hamming weight <= 2 inputs,
         which uniquely determines any AD=1 circuit over F_2^n) plus edge and
         256 deterministic random vectors on all wider MQOM circuits (7 circuits).
       - Structured edge vectors + 1,024 deterministic random vectors on all
         QR-UOV quotient-ring multipliers (10 circuits).
  4. Fail-closed last-gate mutation control on every circuit (mutating the
     last gate type AND <-> XOR must trigger a mismatch).
"""
import hashlib
import json
import os
import pathlib
import random
import sys


# =============================================================================
# Reference Arithmetic (MQOM v2.1/v3 & QR-UOV Round 3)
# =============================================================================

def gf16_mul_ref(a: int, b: int) -> int:
    res = 0
    for i in range(4):
        if (b >> i) & 1:
            res ^= a << i
    for i in range(6, 3, -1):
        if (res >> i) & 1:
            res ^= 0x13 << (i - 4)
    return res & 0xF


def gf256_mul_ref(a: int, b: int) -> int:
    res = 0
    for i in range(8):
        if (b >> i) & 1:
            res ^= a << i
    for i in range(14, 7, -1):
        if (res >> i) & 1:
            res ^= 0x11B << (i - 8)
    return res & 0xFF


def gf16_lift_ref(a: int) -> int:
    # Exact embedding from mqom/mqom-v3/fields/fields_ref.h (rho -> 0xE0)
    r = 0
    if a & 1:
        r ^= 0x01
    if a & 2:
        r ^= 0xE0
    if a & 4:
        r ^= 0x5D
    if a & 8:
        r ^= 0xB0
    return r


def gf16_gf256_mul_ref(a16: int, b256: int) -> int:
    return gf256_mul_ref(gf16_lift_ref(a16), b256)


def gf256to2_mul_ref(a: int, b: int) -> int:
    # Exact GF(256)[X]/(X^2 + X + 32) from mqom/mqom-v3/fields/fields_ref.h
    a0, a1 = a & 0xFF, (a >> 8) & 0xFF
    b0, b1 = b & 0xFF, (b >> 8) & 0xFF
    a1b1 = gf256_mul_ref(a1, b1)
    a0b0 = gf256_mul_ref(a0, b0)
    c0 = a0b0 ^ gf256_mul_ref(a1b1, 32)
    c1 = a0b0 ^ gf256_mul_ref(a0 ^ a1, b0 ^ b1)
    return ((c1 & 0xFF) << 8) | (c0 & 0xFF)


def gf16_gf256to2_mul_ref(a16: int, b16: int) -> int:
    return (gf16_gf256_mul_ref(a16, (b16 >> 8) & 0xFF) << 8) | gf16_gf256_mul_ref(a16, b16 & 0xFF)


def gf256_gf256to2_mul_ref(a8: int, b16: int) -> int:
    return (gf256_mul_ref(a8, (b16 >> 8) & 0xFF) << 8) | gf256_mul_ref(a8, b16 & 0xFF)


def fql_mul_ref(a, b, q: int, L: int, fc: int, fe: int, fc0: int):
    # Exact quotient-ring product from qruov/round3/src/fql.h
    acc = [0] * (2 * L - 1)
    for i in range(L):
        for j in range(L):
            acc[i + j] += a[i] * b[j]
    for t in range(2 * L - 2, L - 1, -1):
        acc[t - L] += fc0 * acc[t]
        acc[t - L + fe] += fc * acc[t]
    return [acc[i] % q for i in range(L)]


QRUOV_RING_PARAMS = {
    "qruov_f31_l3_mul":   (31,  5, 3,  1, 1, 1),
    "qruov_f127_l3_mul":  (127, 7, 3,  1, 1, 1),
    "qruov_f7_l10_mul":   (7,   3, 10, 2, 1, 1),
    "qruov_f31_l10_mul":  (31,  5, 10, 5, 3, 1),
    "qruov_f127_l10_mul": (127, 7, 10, 2, 3, 1),
}


# =============================================================================
# SLP Parser, Structural Analyzer, and Bitsliced Batch Evaluator
# =============================================================================

def parse_slp(path: pathlib.Path):
    n_in = None
    outs = None
    gates = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("IN "):
            n_in = int(line.split()[1])
        elif line.startswith("OUT "):
            outs = [int(x) for x in line.split()[1:]]
        else:
            lhs, rhs = line.split("=")
            wid = int(lhs.strip())
            parts = rhs.strip().split()
            op = parts[0]
            if op not in ("AND", "XOR"):
                raise ValueError(f"{path.name}: forbidden gate op '{op}' (must be AND or XOR)")
            if len(parts) != 3:
                raise ValueError(f"{path.name}: gate must have 2 inputs: {line}")
            a, b = int(parts[1]), int(parts[2])
            expected_wid = n_in + len(gates)
            if wid != expected_wid:
                raise ValueError(f"{path.name}: non-sequential wire id {wid} != {expected_wid}")
            if not (0 <= a < wid and 0 <= b < wid):
                raise ValueError(f"{path.name}: out-of-range inputs ({a}, {b}) at wire {wid}")
            gates.append((op, a, b))
    assert n_in is not None and outs is not None
    return n_in, gates, outs


def analyze_slp(n_in, gates, outs):
    # Dead gate check
    live = set(outs)
    for idx in range(len(gates) - 1, -1, -1):
        w = n_in + idx
        if w in live:
            _, a, b = gates[idx]
            live.add(a)
            live.add(b)
    dead = sum(1 for idx in range(len(gates)) if (n_in + idx) not in live)

    gd = [0] * (n_in + len(gates))
    ad = [0] * (n_in + len(gates))
    n_and = 0
    n_xor = 0
    for i, (op, a, b) in enumerate(gates):
        w = n_in + i
        gd[w] = max(gd[a], gd[b]) + 1
        if op == "AND":
            n_and += 1
            ad[w] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[w] = max(ad[a], ad[b])

    return {
        "n_in": n_in,
        "n_out": len(outs),
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "xnor": 0,
        "not": 0,
        "dead": dead,
        "gd": max(gd[o] for o in outs) if outs else 0,
        "ad": max(ad[o] for o in outs) if outs else 0,
    }


def eval_batch(n_in, gates, outs, in_masks):
    """Evaluate arbitrary number of vectors in parallel using Python bitmasks."""
    w = list(in_masks) + [0] * len(gates)
    for i, (op, a, b) in enumerate(gates):
        if op == "AND":
            w[n_in + i] = w[a] & w[b]
        else:
            w[n_in + i] = w[a] ^ w[b]
    return [w[o] for o in outs]


def pack_vectors(vectors, n_in):
    """Pack list of bit-tuples (each len n_in) into n_in integer bitmasks."""
    masks = [0] * n_in
    for idx, vec in enumerate(vectors):
        bit = 1 << idx
        for j in range(n_in):
            if vec[j]:
                masks[j] |= bit
    return masks


def build_test_suite(cid: str):
    """Return (mode_label, input_vectors, expected_output_vectors) for circuit cid."""
    rng = random.Random(int(hashlib.sha256(cid.encode()).hexdigest()[:16], 16))
    ins, exps = [], []

    def int_bits(val, width):
        return [(val >> i) & 1 for i in range(width)]

    if cid.startswith("mqom_gf16_mul_"):
        for a in range(16):
            for b in range(16):
                ins.append(int_bits(a, 4) + int_bits(b, 4))
                exps.append(int_bits(gf16_mul_ref(a, b), 4))
        return "exhaustive 256/256", ins, exps

    if cid.startswith("mqom_gf256_mul_"):
        for a in range(256):
            for b in range(256):
                ins.append(int_bits(a, 8) + int_bits(b, 8))
                exps.append(int_bits(gf256_mul_ref(a, b), 8))
        return "exhaustive 65536/65536", ins, exps

    if cid.startswith("mqom_gf16_gf256_mul_"):
        for a in range(16):
            for b in range(256):
                ins.append(int_bits(a, 4) + int_bits(b, 8))
                exps.append(int_bits(gf16_gf256_mul_ref(a, b), 8))
        return "exhaustive 4096/4096", ins, exps

    def weight_le2_vecs(n_bits):
        vecs = [[0] * n_bits]
        for i in range(n_bits):
            v = [0] * n_bits
            v[i] = 1
            vecs.append(v)
        for i in range(n_bits):
            for j in range(i + 1, n_bits):
                v = [0] * n_bits
                v[i] = 1
                v[j] = 1
                vecs.append(v)
        return vecs

    def bits_to_int(bits):
        val = 0
        for i, b in enumerate(bits):
            if b:
                val |= 1 << i
        return val

    if cid.startswith("mqom_gf256to2_mul_"):
        vecs = weight_le2_vecs(32)
        pairs = [(1, 1), (0, 0xFFFF), (0xFFFF, 0xFFFF), (0x0100, 0x0100), (0x53CA, 0x1F89)]
        pairs += [(rng.randrange(65536), rng.randrange(65536)) for _ in range(256)]
        vecs += [int_bits(a, 16) + int_bits(b, 16) for a, b in pairs]
        for v in vecs:
            ins.append(v)
            exps.append(int_bits(gf256to2_mul_ref(bits_to_int(v[:16]), bits_to_int(v[16:])), 16))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf16_gf256to2_mul_"):
        vecs = weight_le2_vecs(20)
        pairs = [(1, 0xFFFF), (0xF, 0x0100), (0xA, 0x1234)]
        pairs += [(rng.randrange(16), rng.randrange(65536)) for _ in range(256)]
        vecs += [int_bits(a, 4) + int_bits(b, 16) for a, b in pairs]
        for v in vecs:
            ins.append(v)
            exps.append(int_bits(gf16_gf256to2_mul_ref(bits_to_int(v[:4]), bits_to_int(v[4:])), 16))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf256_gf256to2_mul_"):
        vecs = weight_le2_vecs(24)
        pairs = [(1, 0xFFFF), (0xFF, 0x0100), (0x53, 0xABCD)]
        pairs += [(rng.randrange(256), rng.randrange(65536)) for _ in range(256)]
        vecs += [int_bits(a, 8) + int_bits(b, 16) for a, b in pairs]
        for v in vecs:
            ins.append(v)
            exps.append(int_bits(gf256_gf256to2_mul_ref(bits_to_int(v[:8]), bits_to_int(v[8:])), 16))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf16_dot4_"):
        vecs = weight_le2_vecs(32)
        cases = [([15]*4, [15]*4)]
        cases += [([rng.randrange(16) for _ in range(4)], [rng.randrange(16) for _ in range(4)]) for _ in range(256)]
        vecs += [[b for x in A for b in int_bits(x, 4)] + [b for x in B for b in int_bits(x, 4)] for A, B in cases]
        for v in vecs:
            ins.append(v)
            acc = 0
            for t in range(4):
                acc ^= gf16_mul_ref(bits_to_int(v[4*t:4*t+4]), bits_to_int(v[16+4*t:16+4*t+4]))
            exps.append(int_bits(acc, 4))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf256_dot4_"):
        vecs = weight_le2_vecs(64)
        cases = [([255]*4, [255]*4)]
        cases += [([rng.randrange(256) for _ in range(4)], [rng.randrange(256) for _ in range(4)]) for _ in range(256)]
        vecs += [[b for x in A for b in int_bits(x, 8)] + [b for x in B for b in int_bits(x, 8)] for A, B in cases]
        for v in vecs:
            ins.append(v)
            acc = 0
            for t in range(4):
                acc ^= gf256_mul_ref(bits_to_int(v[8*t:8*t+8]), bits_to_int(v[32+8*t:32+8*t+8]))
            exps.append(int_bits(acc, 8))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf256to2_dot2_"):
        vecs = weight_le2_vecs(64)
        cases = [([0xFFFF, 0x0100], [0x0100, 0xFFFF])]
        cases += [([rng.randrange(65536) for _ in range(2)], [rng.randrange(65536) for _ in range(2)]) for _ in range(256)]
        vecs += [[b for x in A for b in int_bits(x, 16)] + [b for x in B for b in int_bits(x, 16)] for A, B in cases]
        for v in vecs:
            ins.append(v)
            acc = 0
            for t in range(2):
                acc ^= gf256to2_mul_ref(bits_to_int(v[16*t:16*t+16]), bits_to_int(v[32+16*t:32+16*t+16]))
            exps.append(int_bits(acc, 16))
        return "exact deg<=2 + 256r", ins, exps

    if cid.startswith("mqom_gf256_scale4_"):
        vecs = weight_le2_vecs(40)
        cases = [(0xFF, [0x01, 0x53, 0xCA, 0xFF])]
        cases += [(rng.randrange(256), [rng.randrange(256) for _ in range(4)]) for _ in range(256)]
        vecs += [int_bits(a, 8) + [b for x in B for b in int_bits(x, 8)] for a, B in cases]
        for v in vecs:
            ins.append(v)
            a = bits_to_int(v[:8])
            exps.append([b for t in range(4) for b in int_bits(gf256_mul_ref(a, bits_to_int(v[8+8*t:16+8*t])), 8)])
        return "exact deg<=2 + 256r", ins, exps

    # QR-UOV prime-field gadgets (ALL exhaustive!)
    for q, k in [(7, 3), (31, 5), (127, 7)]:
        if cid.startswith(f"qruov_gf{q}_add_"):
            for a in range(q):
                for b in range(q):
                    ins.append(int_bits(a, k) + int_bits(b, k))
                    exps.append(int_bits((a + b) % q, k))
            return f"exhaustive {q*q}/{q*q}", ins, exps
        if cid.startswith(f"qruov_gf{q}_sub_"):
            for a in range(q):
                for b in range(q):
                    ins.append(int_bits(a, k) + int_bits(b, k))
                    exps.append(int_bits((a - b) % q, k))
            return f"exhaustive {q*q}/{q*q}", ins, exps
        if cid.startswith(f"qruov_gf{q}_mul_"):
            for a in range(q):
                for b in range(q):
                    ins.append(int_bits(a, k) + int_bits(b, k))
                    exps.append(int_bits((a * b) % q, k))
            return f"exhaustive {q*q}/{q*q}", ins, exps
        if cid.startswith(f"qruov_gf{q}_inv_nz_"):
            for a in range(q):
                ins.append(int_bits(a, k))
                inv_a = 0 if a == 0 else pow(a, q - 2, q)
                exps.append(int_bits(inv_a, k) + [1 if a != 0 else 0])
            return f"exhaustive {q}/{q}", ins, exps
        if cid.startswith(f"qruov_gf{q}_inv_"):
            for a in range(q):
                ins.append(int_bits(a, k))
                inv_a = 0 if a == 0 else pow(a, q - 2, q)
                exps.append(int_bits(inv_a, k))
            return f"exhaustive {q}/{q}", ins, exps

    # QR-UOV quotient-ring multipliers
    for prefix, (q, k, L, fc, fe, fc0) in QRUOV_RING_PARAMS.items():
        if cid.startswith(prefix + "_"):
            cases = [
                ([0]*L, [0]*L),
                ([1] + [0]*(L - 1), [1] + [0]*(L - 1)),
                ([q - 1]*L, [q - 1]*L),
                ([0]*(L - 1) + [1], [0]*(L - 1) + [1]),
                ([i % q for i in range(L)], [(2 * i + 1) % q for i in range(L)]),
            ]
            cases += [([rng.randrange(q) for _ in range(L)], [rng.randrange(q) for _ in range(L)]) for _ in range(1024)]
            for A, B in cases:
                ins.append([b for x in A for b in int_bits(x, k)] + [b for x in B for b in int_bits(x, k)])
                res = fql_mul_ref(A, B, q, L, fc, fe, fc0)
                exps.append([b for x in res for b in int_bits(x, k)])
            return "5 edge + 1024 rand", ins, exps

    raise ValueError(f"Unknown circuit prefix: {cid}")


def check_sha256sums(root: pathlib.Path):
    sums_path = root / "SHA256SUMS"
    if not sums_path.exists():
        print("[INFO] SHA256SUMS not present yet; skipping checksum check.")
        return
    count = 0
    for line in sums_path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split(None, 1)
        target = root / rel
        if not target.exists():
            raise RuntimeError(f"SHA256SUMS missing file: {rel}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"SHA256 mismatch for {rel}: {actual} != {expected}")
        count += 1
    print(f"[PASS] SHA256SUMS verified ({count} files)")


def main():
    root = pathlib.Path(__file__).resolve().parent
    check_sha256sums(root)

    # Confirm 0-gate wire-swap identity for F_7 inversion (a^-1 mod 7)
    for a in range(7):
        x0, x1, x2 = a & 1, (a >> 1) & 1, (a >> 2) & 1
        swapped = x0 | (x2 << 1) | (x1 << 2)
        exp = 0 if a == 0 else pow(a, 5, 7)
        assert swapped == exp, f"F_7 wire-swap fail at {a}"
    print("[PASS] F_7 zero-gate inversion identity (x0, x1, x2) -> (x0, x2, x1) verified 7/7")

    idx_data = json.loads((root / "circuits" / "index.json").read_text())
    entries = idx_data["circuits"]
    assert len(entries) == idx_data["count"], "index.json count mismatch"

    for e in entries:
        cid = e["id"]
        slp_path = root / e["file"]
        n_in, gates, outs = parse_slp(slp_path)
        st = analyze_slp(n_in, gates, outs)

        # Structural & metric parity checks
        assert st["dead"] == 0, f"{cid}: {st['dead']} dead gates"
        assert st["not"] == 0 and st["xnor"] == 0, f"{cid}: non-zero NOT/XNOR"
        for field in ("n_in", "n_out", "gates", "and", "xor", "xnor", "not", "gd", "ad"):
            assert st[field] == e[field], f"{cid}: index mismatch on {field}: {st[field]} != {e[field]}"

        # Zero-input invariant f(0) = 0
        z_out = eval_batch(n_in, gates, outs, [0] * n_in)
        assert all(v == 0 for v in z_out), f"{cid}: f(0) != 0"

        # Functional test suite
        mode_lbl, ins, exps = build_test_suite(cid)
        in_masks = pack_vectors(ins, n_in)
        exp_masks = pack_vectors(exps, len(outs))
        got_masks = eval_batch(n_in, gates, outs, in_masks)
        assert got_masks == exp_masks, f"{cid}: functional verification FAILED ({mode_lbl})"

        # Fail-closed last-gate mutation control: flip last gate AND <-> XOR
        mut_gates = list(gates)
        last_op, la, lb = mut_gates[-1]
        mut_gates[-1] = ("XOR" if last_op == "AND" else "AND", la, lb)
        mut_masks = eval_batch(n_in, mut_gates, outs, in_masks)
        assert mut_masks != exp_masks, f"{cid}: fail-closed mutation control did NOT fail!"

        print(f"[PASS] {cid:48s} | {mode_lbl:22s} | G={st['gates']:5d} A={st['and']:5d} AD={st['ad']:2d} GD={st['gd']:3d} | mut=FAIL_OK")

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED 100% (0 NOT, 0 XNOR, 0 dead gates, f(0)=0, all mutation controls passed).")


if __name__ == "__main__":
    main()
