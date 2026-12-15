#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Pure-{AND, XOR} Boolean SLP Circuits
of NIST PQC Additional Signatures (FuLeeca, EagleSign, DME-Sign, PROV, MIRA,
PREON, Picnic3) and K-PQC (REDOG, ENHANCED-pqsigRM).

Checks for every circuit in circuits/index.json:
  1. Structural DAG validity: 0 NOT, 0 XNOR, 0 dead gates, 0 unused inputs,
     exact gate/AND/XOR/AD/GD counts matching circuits/index.json and headers.
  2. Functional equivalence: exhaustive over the complete field/ring domain for
     all single-input circuits (up to 65,521 values) and boundary + >=256..2048
     deterministic random vectors for multi-input / wide-field circuits.
  3. Fail-closed mutation control: toggling the final gate op (XOR <-> AND)
     MUST trigger a verification mismatch on every circuit.
"""
import json
import pathlib
import random
import re
import sys
import time

BASE_DIR = pathlib.Path(__file__).resolve().parent
CIRCUITS_DIR = BASE_DIR / "circuits"

# Official field/ring constants
P_FULEECA = 65521
Q_EAGLESIGN = 12289
POLY_MIRA_GF16 = (1 << 4) | (1 << 1) | 1
POLY_PROV_GF256 = (1 << 8) | (1 << 4) | (1 << 3) | (1 << 1) | 1
POLY_DME_GF24 = (1 << 24) | (1 << 4) | (1 << 3) | (1 << 1) | 1
POLY_DME_GF48 = (1 << 48) | (1 << 17) | (1 << 2) | (1 << 1) | 1
POLY_REDOG_GF59 = (1 << 59) | (1 << 7) | (1 << 4) | (1 << 2) | 1
POLY_PREON_GF32 = (1 << 32) | (1 << 7) | (1 << 3) | (1 << 2) | 1
POLY_PREON_GF64 = (1 << 64) | (1 << 4) | (1 << 3) | (1 << 1) | 1
LOWMC_SBOX = [0, 1, 3, 6, 7, 4, 5, 2]
LOWMC_INVSBOX = [0, 1, 7, 2, 5, 6, 3, 4]


# ---------- Pure-Python GF(2^m) reference arithmetic ----------

def gf_mul(a, b, mod):
    dm = mod.bit_length() - 1
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        if (a >> dm) & 1:
            a ^= mod
        b >>= 1
    return res

def gf_pow(a, e, mod):
    res = 1
    b = a
    while e:
        if e & 1:
            res = gf_mul(res, b, mod)
        b = gf_mul(b, b, mod)
        e >>= 1
    return res

def gf_inv(a, mod):
    if a == 0:
        return 0
    dm = mod.bit_length() - 1
    return gf_pow(a, (1 << dm) - 2, mod)

def gf_embed(val, beta, mod):
    """Evaluate polynomial val(beta) in F_2[t]/(mod)."""
    res = 0
    pw = 1
    while val:
        if val & 1:
            res ^= pw
        pw = gf_mul(pw, beta, mod)
        val >>= 1
    return res


# ---------- SLP Parser & Static Structural Auditor ----------

GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(AND|XOR|XNOR|NOT)\(([^)]+)\)$")

def parse_slp(path: pathlib.Path):
    inputs = None
    outputs = None
    gates = []
    seen_wires = set()
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if line.startswith("# Inputs ("):
                inputs = [s.strip() for s in line.split(":", 1)[1].split(",")]
                seen_wires.update(inputs)
            elif line.startswith("# Outputs ("):
                outputs = [s.strip() for s in line.split(":", 1)[1].split(",")]
            continue
        m = GATE_RE.match(line)
        assert m is not None, f"Unparseable line in {path.name}: {line}"
        lhs, op, arg_str = m.groups()
        args = [s.strip() for s in arg_str.split(",")]
        assert lhs not in seen_wires, f"Duplicate wire {lhs} in {path.name}"
        for a in args:
            assert a in seen_wires, f"Undeclared wire {a} before {lhs} in {path.name}"
        assert op in ("AND", "XOR"), f"Non-pure op {op} in {path.name}"
        assert len(args) == 2
        gates.append((lhs, op, args[0], args[1]))
        seen_wires.add(lhs)

    assert inputs is not None and outputs is not None, f"Missing header I/O in {path.name}"
    # Static metrics & liveness
    gd = {w: 0 for w in inputs}
    ad = {w: 0 for w in inputs}
    consumers = {w: 0 for w in inputs}
    n_and = 0
    n_xor = 0
    for lhs, op, a, b in gates:
        consumers[a] = consumers.get(a, 0) + 1
        consumers[b] = consumers.get(b, 0) + 1
        consumers[lhs] = 0
        gd[lhs] = max(gd[a], gd[b]) + 1
        if op == "AND":
            ad[lhs] = max(ad[a], ad[b]) + 1
            n_and += 1
        else:
            ad[lhs] = max(ad[a], ad[b])
            n_xor += 1
    out_set = set(outputs)
    dead = [lhs for lhs, _, _, _ in gates if lhs not in out_set and consumers[lhs] == 0]
    unused_in = [w for w in inputs if consumers[w] == 0]
    assert not dead, f"Dead gates in {path.name}: {dead[:5]}"
    assert not unused_in, f"Unused inputs in {path.name}: {unused_in[:5]}"
    stats = {
        "inputs": len(inputs),
        "outputs": len(outputs),
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "xnor": 0,
        "not": 0,
        "and_depth": max(ad[o] for o in outputs),
        "gate_depth": max(gd[o] for o in outputs),
    }
    return inputs, outputs, gates, stats


def eval_bitsliced(inputs, outputs, gates, input_bitvecs):
    """Evaluate SLP in parallel over arbitrary-size Python int bit-vectors."""
    env = dict(zip(inputs, input_bitvecs))
    for lhs, op, a, b in gates:
        if op == "XOR":
            env[lhs] = env[a] ^ env[b]
        else:
            env[lhs] = env[a] & env[b]
    return [env[o] for o in outputs]


def pack_vectors(vectors, widths):
    """
    Pack a list of input tuples (v0, v1, ...) with bit-widths `widths`
    into a list of bit-sliced Python ints (bit t = vector t).
    """
    n_bits = sum(widths)
    res = [0] * n_bits
    # Precompute bit masks cleanly
    for idx, vec in enumerate(vectors):
        bit_pos = 1 << idx
        col = 0
        for val, w in zip(vec, widths):
            v = val
            for j in range(w):
                if v & 1:
                    res[col + j] |= bit_pos
                v >>= 1
            col += w
    return res


def unpack_outputs(out_bitvecs, n_vecs, widths):
    """Unpack bit-sliced output ints back into list of output tuples."""
    # Faster: extract per-output-field integer list
    n_fields = len(widths)
    results = [[0] * n_fields for _ in range(n_vecs)]
    col = 0
    for f_idx, w in enumerate(widths):
        for j in range(w):
            bv = out_bitvecs[col + j]
            bit_val = 1 << j
            while bv:
                lsb = bv & -bv
                t = lsb.bit_length() - 1
                results[t][f_idx] |= bit_val
                bv ^= lsb
        col += w
    return [tuple(r) for r in results]


# ---------- Per-Circuit Reference Test Generators ----------

def get_test_suite(entry):
    name = entry["name"]
    rng = random.Random(20261215 ^ hash(name) & 0xFFFFFFFF)

    # --- FuLeeca ---
    if name in ("fuleeca_lee_weight_minand", "fuleeca_lee_weight_minad"):
        vecs = [(x,) for x in range(P_FULEECA)]
        exp = [(min(x, P_FULEECA - x),) for x in range(P_FULEECA)]
        return [16], [15], vecs, exp

    if name == "fuleeca_centered_sign_minand":
        vecs = [(x,) for x in range(P_FULEECA)]
        exp = [(min(x, P_FULEECA - x), 1 if x > 32760 else 0) for x in range(P_FULEECA)]
        return [16], [15, 1], vecs, exp

    if name == "fuleeca_fp_neg":
        vecs = [(x,) for x in range(P_FULEECA)]
        exp = [((P_FULEECA - x) % P_FULEECA,) for x in range(P_FULEECA)]
        return [16], [16], vecs, exp

    if name.startswith("fuleeca_fp_sub_") or name.startswith("fuleeca_fp_add_") or name == "fuleeca_fp_mul":
        edge = [0, 1, 2, 15, 16, 32759, 32760, 32761, 32767, 32768, 65504, 65519, 65520]
        vecs = [(a, b) for a in edge for b in edge]
        while len(vecs) < 2048:
            vecs.append((rng.randrange(P_FULEECA), rng.randrange(P_FULEECA)))
        if "sub" in name:
            exp = [((a - b) % P_FULEECA,) for a, b in vecs]
        elif "add" in name:
            exp = [((a + b) % P_FULEECA,) for a, b in vecs]
        else:
            exp = [((a * b) % P_FULEECA,) for a, b in vecs]
        return [16, 16], [16], vecs, exp

    if name == "fuleeca_fp_sq":
        vecs = [(x,) for x in range(P_FULEECA)]
        exp = [((x * x) % P_FULEECA,) for x in range(P_FULEECA)]
        return [16], [16], vecs, exp

    # --- EagleSign ---
    if name in ("eaglesign_q12289_centered_abs_minand", "eaglesign_q12289_centered_abs_minad"):
        vecs = [(x,) for x in range(Q_EAGLESIGN)]
        exp = [(min(x, Q_EAGLESIGN - x),) for x in range(Q_EAGLESIGN)]
        return [14], [13], vecs, exp

    if name == "eaglesign_q12289_neg":
        vecs = [(x,) for x in range(Q_EAGLESIGN)]
        exp = [((Q_EAGLESIGN - x) % Q_EAGLESIGN,) for x in range(Q_EAGLESIGN)]
        return [14], [14], vecs, exp

    if name.startswith("eaglesign_q12289_sub_") or name.startswith("eaglesign_q12289_add_") or name == "eaglesign_q12289_mul":
        edge = [0, 1, 2, 4095, 4096, 6143, 6144, 6145, 8191, 8192, 12287, 12288]
        vecs = [(a, b) for a in edge for b in edge]
        while len(vecs) < 2048:
            vecs.append((rng.randrange(Q_EAGLESIGN), rng.randrange(Q_EAGLESIGN)))
        if "sub" in name:
            exp = [((a - b) % Q_EAGLESIGN,) for a, b in vecs]
        elif "add" in name:
            exp = [((a + b) % Q_EAGLESIGN,) for a, b in vecs]
        else:
            exp = [((a * b) % Q_EAGLESIGN,) for a, b in vecs]
        return [14, 14], [14], vecs, exp

    if name == "eaglesign_q12289_sq":
        vecs = [(x,) for x in range(Q_EAGLESIGN)]
        exp = [((x * x) % Q_EAGLESIGN,) for x in range(Q_EAGLESIGN)]
        return [14], [14], vecs, exp

    if name == "eaglesign_q12289_ct_butterfly":
        vecs = [(0, 0, 0), (1, 1, 1), (12288, 12288, 12288), (6144, 6145, 4096), (0, 12288, 12288)]
        while len(vecs) < 2048:
            vecs.append((rng.randrange(Q_EAGLESIGN), rng.randrange(Q_EAGLESIGN), rng.randrange(Q_EAGLESIGN)))
        exp = [(((u + w * v) % Q_EAGLESIGN), ((u - w * v) % Q_EAGLESIGN)) for u, v, w in vecs]
        return [14, 14, 14], [14, 14], vecs, exp

    # --- DME-Sign ---
    if name == "dme_gf48_mul":
        vecs = [(0, 0), (1, 1), (2, 1 << 47), ((1 << 48) - 1, (1 << 48) - 1)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(48), rng.getrandbits(48)))
        exp = [(gf_mul(a, b, POLY_DME_GF48),) for a, b in vecs]
        return [48, 48], [48], vecs, exp

    if name == "dme_gf48_norm24":
        beta = int(entry["subfield_embedding_hex"], 16)
        assert gf_embed(POLY_DME_GF24, beta, POLY_DME_GF48) == 0, "Invalid GF(2^24) embedding root!"
        vecs = [(0,), (1,), (2,), (1 << 47,), ((1 << 48) - 1,)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(48),))
        # Special verifier mode: we check gf_embed(y, beta, P48) == x^(1+2^24) mod P48
        return [48], [24], vecs, ("norm_check", beta, POLY_DME_GF48, 24)

    if name == "dme_gf48_inv":
        vecs = [(0,), (1,), (2,), (1 << 47,), ((1 << 48) - 1,)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(48),))
        exp = [(gf_inv(x, POLY_DME_GF48),) for (x,) in vecs]
        return [48], [48], vecs, exp

    if name == "dme_gf48_ext2_mul":
        vecs = [(0, 0, 0, 0), (1, 0, 1, 0), (0, 1, 0, 1), (1, 1, 1, 1),
                ((1 << 48) - 1, (1 << 48) - 1, (1 << 48) - 1, (1 << 48) - 1)]
        while len(vecs) < 256:
            vecs.append(tuple(rng.getrandbits(48) for _ in range(4)))
        exp = []
        for a0, a1, b0, b1 in vecs:
            # (a0 + a1*u)*(b0 + b1*u) mod (u^2 + t*u + 1): u^2 = t*u + 1 (t = 2)
            a0b0 = gf_mul(a0, b0, POLY_DME_GF48)
            a1b1 = gf_mul(a1, b1, POLY_DME_GF48)
            a0b1 = gf_mul(a0, b1, POLY_DME_GF48)
            a1b0 = gf_mul(a1, b0, POLY_DME_GF48)
            c0 = a0b0 ^ a1b1
            c1 = a0b1 ^ a1b0 ^ gf_mul(2, a1b1, POLY_DME_GF48)
            exp.append((c0, c1))
        return [48, 48, 48, 48], [48, 48], vecs, exp

    # --- PROV & MIRA ---
    if name == "prov_gf256_cube":
        vecs = [(x,) for x in range(256)]
        exp = [(gf_pow(x, 3, POLY_PROV_GF256),) for x in range(256)]
        return [8], [8], vecs, exp

    if name == "prov_gf256_norm16":
        beta = int(entry["subfield_embedding_hex"], 16)
        assert gf_embed(POLY_MIRA_GF16, beta, POLY_PROV_GF256) == 0, "Invalid GF(16) embedding root!"
        vecs = [(x,) for x in range(256)]
        return [8], [4], vecs, ("norm_check", beta, POLY_PROV_GF256, 4)

    if name == "prov_gf256_mat2x2_mul":
        vecs = [(0,) * 8, (1, 0, 0, 1, 1, 0, 0, 1)]
        while len(vecs) < 256:
            vecs.append(tuple(rng.randrange(256) for _ in range(8)))
        exp = []
        for v in vecs:
            A, B = v[:4], v[4:]
            C = [
                gf_mul(A[0], B[0], POLY_PROV_GF256) ^ gf_mul(A[1], B[2], POLY_PROV_GF256),
                gf_mul(A[0], B[1], POLY_PROV_GF256) ^ gf_mul(A[1], B[3], POLY_PROV_GF256),
                gf_mul(A[2], B[0], POLY_PROV_GF256) ^ gf_mul(A[3], B[2], POLY_PROV_GF256),
                gf_mul(A[2], B[1], POLY_PROV_GF256) ^ gf_mul(A[3], B[3], POLY_PROV_GF256),
            ]
            exp.append(tuple(C))
        return [8] * 8, [8] * 4, vecs, exp

    if name == "mira_gf16_cube":
        vecs = [(x,) for x in range(16)]
        exp = [(gf_pow(x, 3, POLY_MIRA_GF16),) for x in range(16)]
        return [4], [4], vecs, exp

    if name == "mira_gf16_mat2x2_mul":
        vecs = [(0,) * 8, (1, 0, 0, 1, 1, 0, 0, 1)]
        while len(vecs) < 256:
            vecs.append(tuple(rng.randrange(16) for _ in range(8)))
        exp = []
        for v in vecs:
            A, B = v[:4], v[4:]
            C = [
                gf_mul(A[0], B[0], POLY_MIRA_GF16) ^ gf_mul(A[1], B[2], POLY_MIRA_GF16),
                gf_mul(A[0], B[1], POLY_MIRA_GF16) ^ gf_mul(A[1], B[3], POLY_MIRA_GF16),
                gf_mul(A[2], B[0], POLY_MIRA_GF16) ^ gf_mul(A[3], B[2], POLY_MIRA_GF16),
                gf_mul(A[2], B[1], POLY_MIRA_GF16) ^ gf_mul(A[3], B[3], POLY_MIRA_GF16),
            ]
            exp.append(tuple(C))
        return [4] * 8, [4] * 4, vecs, exp

    if name == "mira_gf16_mat3x3_mul":
        vecs = [(0,) * 18, (1, 0, 0, 0, 1, 0, 0, 0, 1) * 2]
        while len(vecs) < 256:
            vecs.append(tuple(rng.randrange(16) for _ in range(18)))
        exp = []
        for v in vecs:
            A, B = v[:9], v[9:]
            C = []
            for i in range(3):
                for j in range(3):
                    s = 0
                    for k in range(3):
                        s ^= gf_mul(A[3 * i + k], B[3 * k + j], POLY_MIRA_GF16)
                    C.append(s)
            exp.append(tuple(C))
        return [4] * 18, [4] * 9, vecs, exp

    # --- PREON & Picnic3 ---
    if name == "preon_gf64_mul":
        vecs = [(0, 0), (1, 1), (2, 1 << 63), ((1 << 64) - 1, (1 << 64) - 1)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(64), rng.getrandbits(64)))
        exp = [(gf_mul(a, b, POLY_PREON_GF64),) for a, b in vecs]
        return [64, 64], [64], vecs, exp

    if name == "preon_gf64_norm32":
        beta = int(entry["subfield_embedding_hex"], 16)
        assert gf_embed(POLY_PREON_GF32, beta, POLY_PREON_GF64) == 0, "Invalid GF(2^32) embedding root!"
        vecs = [(0,), (1,), (2,), (1 << 63,), ((1 << 64) - 1,)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(64),))
        return [64], [32], vecs, ("norm_check", beta, POLY_PREON_GF64, 32)

    if name == "preon_gf64_inv":
        vecs = [(0,), (1,), (2,), (1 << 63,), ((1 << 64) - 1,)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(64),))
        exp = [(gf_inv(x, POLY_PREON_GF64),) for (x,) in vecs]
        return [64], [64], vecs, exp

    if name in ("picnic3_lowmc_sbox_layer_l1", "picnic3_lowmc_invsbox_layer_l1"):
        lut = LOWMC_SBOX if "invsbox" not in name else LOWMC_INVSBOX
        vecs = []
        # All 8 single-S-box values replicated across all 43 slices + 256 random vectors
        for d in range(8):
            vecs.append(tuple([d] * 43))
        for _ in range(256):
            vecs.append(tuple(rng.randrange(8) for _ in range(43)))
        exp = [tuple(lut[v] for v in vec) for vec in vecs]
        return [3] * 43, [3] * 43, vecs, exp

    # --- REDOG & ENHANCED-pqsigRM ---
    if name == "redog_gf59_mul":
        vecs = [(0, 0), (1, 1), (2, 1 << 58), ((1 << 59) - 1, (1 << 59) - 1)]
        while len(vecs) < 256:
            vecs.append((rng.getrandbits(59), rng.getrandbits(59)))
        exp = [(gf_mul(a, b, POLY_REDOG_GF59),) for a, b in vecs]
        return [59, 59], [59], vecs, exp

    if name == "pqsigrm_rm_maj15":
        vecs = [(x,) for x in range(1 << 15)]
        exp = [(1 if x.bit_count() >= 8 else 0,) for x in range(1 << 15)]
        return [15], [1], vecs, exp

    if name == "pqsigrm_rm_maj31":
        vecs = [(0,), ((1 << 15) - 1,), ((1 << 16) - 1,), ((1 << 31) - 1,)]
        while len(vecs) < 2048:
            vecs.append((rng.getrandbits(31),))
        exp = [(1 if x.bit_count() >= 16 else 0,) for (x,) in vecs]
        return [31], [1], vecs, exp

    raise ValueError(f"Unknown circuit name: {name}")


def check_outputs(actual, exp_spec, vecs):
    if isinstance(exp_spec, tuple) and exp_spec[0] == "norm_check":
        _, beta, mod, k = exp_spec
        exp_pow = (1 << k) + 1
        for (x,), (y,) in zip(vecs, actual):
            if gf_embed(y, beta, mod) != gf_pow(x, exp_pow, mod):
                return False
        return True
    return actual == exp_spec


def main():
    t0 = time.time()
    idx_path = CIRCUITS_DIR / "index.json"
    index = json.loads(idx_path.read_text())
    entries = index["circuits"]
    slp_files = sorted(p.name for p in CIRCUITS_DIR.glob("*.slp"))
    expected_files = sorted(e["file"] for e in entries)
    assert slp_files == expected_files, "Mismatch between circuits/index.json and .slp files!"

    total_passed = 0
    total_mut_caught = 0
    for entry in entries:
        slp_path = CIRCUITS_DIR / entry["file"]
        inputs, outputs, gates, stats = parse_slp(slp_path)
        for k, v in stats.items():
            assert entry[k] == v, f"Metric mismatch in {entry['name']} field {k}: index={entry[k]} vs slp={v}"

        in_w, out_w, vecs, exp_spec = get_test_suite(entry)
        assert sum(in_w) == len(inputs) and sum(out_w) == len(outputs)

        # Evaluate in chunks of 8192 for speed and low memory
        chunk = 8192
        all_ok = True
        for start in range(0, len(vecs), chunk):
            sub_vecs = vecs[start : start + chunk]
            bv_in = pack_vectors(sub_vecs, in_w)
            bv_out = eval_bitsliced(inputs, outputs, gates, bv_in)
            actual = unpack_outputs(bv_out, len(sub_vecs), out_w)
            sub_exp = exp_spec if (isinstance(exp_spec, tuple) and exp_spec[0] == "norm_check") else exp_spec[start : start + chunk]
            if not check_outputs(actual, sub_exp, sub_vecs):
                all_ok = False
                break
        if not all_ok:
            print(f"[VERIFY FAIL] {entry['name']} functional check failed!")
            sys.exit(1)

        # Fail-closed mutation control: toggle the final gate XOR <-> AND
        mut_gates = list(gates)
        lhs, op, a, b = mut_gates[-1]
        mut_gates[-1] = (lhs, "AND" if op == "XOR" else "XOR", a, b)
        # Test across the full domain (strided sample up to 512 vectors) so MSB outputs are active
        step = max(1, len(vecs) // 512)
        idxs = list(range(0, len(vecs), step))[:512]
        sub_vecs = [vecs[i] for i in idxs]
        bv_in = pack_vectors(sub_vecs, in_w)
        bv_out = eval_bitsliced(inputs, outputs, mut_gates, bv_in)
        mut_actual = unpack_outputs(bv_out, len(sub_vecs), out_w)
        sub_exp = exp_spec if (isinstance(exp_spec, tuple) and exp_spec[0] == "norm_check") else [exp_spec[i] for i in idxs]
        mut_caught = not check_outputs(mut_actual, sub_exp, sub_vecs)
        if not mut_caught:
            print(f"[MUTATION FAIL] {entry['name']} last-gate mutation was NOT detected!")
            sys.exit(1)

        total_passed += 1
        total_mut_caught += 1
        print(f"  [PASS] {entry['name']:34s} | AND={stats['and']:4d} AD={stats['and_depth']:2d} G={stats['gates']:5d} GD={stats['gate_depth']:3d} | vecs={len(vecs):6d} | mut=FAIL_CAUGHT")

    print(f"\nALL {total_passed}/{len(entries)} CIRCUITS VERIFIED PASS | {total_mut_caught}/{len(entries)} LAST-GATE MUTATIONS CAUGHT | 0 NOT, 0 XNOR, 0 DEAD | {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
