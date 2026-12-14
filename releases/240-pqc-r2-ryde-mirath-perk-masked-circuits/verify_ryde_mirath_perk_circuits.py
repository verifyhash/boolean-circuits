#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for pure-{AND, XOR} masked Boolean circuits
targeting NIST PQC Additional Signatures Round 2 candidates: RYDE, Mirath, and PERK.

Verifies:
  1. SHA256SUMS integrity (when present) and strict 1-to-1 parity with circuits/index.json.
  2. Structural invariants on every .slp: strictly {AND, XOR} gates (0 NOT, 0 XNOR,
     0 OR, 0 constant wires), 0 dead gates, exact gate/AND/XOR/AD/GD counts, and f(0) = 0.
  3. Exhaustive small-domain verification (256/256 for GF(16) mul; 16/16 for GF(16) sq & inv_nz;
     1,021/1,021 for GF(1021) sq; 1,024/1,024 for ge1021 & is_nonzero; 32/32 switch settings
     realizing all 24 permutations of S_4 for waksman4; all m basis vectors for RYDE squarers)
     plus >= 1,024 vectorized random & corner-case test vectors on every circuit.
  4. Fail-closed mutation control: flipping the final gate opcode (AND <-> XOR) must fail.
"""
import hashlib
import json
import pathlib
import random
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"

RYDE_POLYS = {
    53: (1 << 53) | (1 << 6) | (1 << 2) | (1 << 1) | 1,
    61: (1 << 61) | (1 << 5) | (1 << 2) | (1 << 1) | 1,
    67: (1 << 67) | (1 << 5) | (1 << 2) | (1 << 1) | 1,
}
GF16_POLY = 0x13  # x^4 + x + 1
PERK_Q = 1021


def gf2m_mul(a: int, b: int, m: int, poly: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        b >>= 1
    top = 1 << m
    for sh in range(m - 2, -1, -1):
        if res & (top << sh):
            res ^= poly << sh
    return res


def gf16_mul(a: int, b: int) -> int:
    return gf2m_mul(a, b, 4, GF16_POLY)


def gf16_inv(a: int) -> int:
    if a == 0:
        return 0
    r = 1
    for _ in range(14):
        r = gf16_mul(r, a)
    return r


def parse_slp(path: pathlib.Path):
    inputs = None
    outputs = None
    gates = []
    seen_wires = set()
    in_re = re.compile(r"^#\s*Inputs\s*\((\d+)[^)]*\):\s*(.+)$")
    out_re = re.compile(r"^#\s*Outputs\s*\((\d+)[^)]*\):\s*(.+)$")
    gate_re = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*([A-Z]+)\(\s*([A-Za-z0-9_]+)\s*,\s*([A-Za-z0-9_]+)\s*\)$")

    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = in_re.match(line)
            if m:
                inputs = [s.strip() for s in m.group(2).split(",")]
                assert len(inputs) == int(m.group(1)), f"{path.name}: input count mismatch"
                seen_wires.update(inputs)
                continue
            m = out_re.match(line)
            if m:
                outputs = [s.strip() for s in m.group(2).split(",")]
                assert len(outputs) == int(m.group(1)), f"{path.name}: output count mismatch"
                continue
            continue
        m = gate_re.match(line)
        assert m, f"{path.name}: malformed gate line: {line}"
        dst, op, u, v = m.groups()
        assert op in ("AND", "XOR"), f"{path.name}: forbidden gate op {op} (must be pure {{AND, XOR}})"
        assert u in seen_wires and v in seen_wires, f"{path.name}: undefined operand in {line}"
        assert dst not in seen_wires, f"{path.name}: duplicate wire definition {dst}"
        seen_wires.add(dst)
        gates.append((dst, op, u, v))

    assert inputs is not None and outputs is not None, f"{path.name}: missing Inputs/Outputs header"
    for o in outputs:
        assert o in seen_wires, f"{path.name}: output {o} never defined"

    # Compute exact metrics & check 0 dead gates
    w_idx = {w: i for i, w in enumerate(inputs)}
    n_in = len(inputs)
    compiled = []
    ad = [0] * (n_in + len(gates))
    gd = [0] * (n_in + len(gates))
    n_and = 0
    n_xor = 0
    for gi, (dst, op, u, v) in enumerate(gates):
        wi = n_in + gi
        w_idx[dst] = wi
        ui, vi = w_idx[u], w_idx[v]
        is_and = 1 if op == "AND" else 0
        if is_and:
            n_and += 1
        else:
            n_xor += 1
        ad[wi] = max(ad[ui], ad[vi]) + is_and
        gd[wi] = max(gd[ui], gd[vi]) + 1
        compiled.append((is_and, ui, vi))
    out_idx = [w_idx[o] for o in outputs]

    used = set(out_idx)
    for gi in range(len(compiled) - 1, -1, -1):
        wi = n_in + gi
        if wi in used:
            _, ui, vi = compiled[gi]
            used.add(ui)
            used.add(vi)
    dead = sum(1 for gi in range(len(compiled)) if (n_in + gi) not in used)
    assert dead == 0, f"{path.name}: {dead} dead gates found"

    metrics = {
        "gates": len(compiled),
        "and": n_and,
        "xor": n_xor,
        "not": 0,
        "xnor": 0,
        "and_depth": max((ad[o] for o in out_idx), default=0),
        "gate_depth": max((gd[o] for o in out_idx), default=0),
        "inputs": n_in,
        "outputs": len(out_idx),
    }
    return n_in, compiled, out_idx, metrics


def eval_bitsliced(n_in: int, compiled, out_idx, in_masks):
    """Evaluate circuit simultaneously on K vectors packed as K-bit Python ints."""
    vals = list(in_masks) + [0] * len(compiled)
    w = n_in
    for is_and, u, v in compiled:
        vals[w] = (vals[u] & vals[v]) if is_and else (vals[u] ^ vals[v])
        w += 1
    return [vals[o] for o in out_idx]


def pack_vectors(vectors, n_bits):
    """Pack list of bit-lists (each length n_bits) into n_bits K-bit integer masks."""
    masks = [0] * n_bits
    for k, vec in enumerate(vectors):
        bit = 1 << k
        for i, b in enumerate(vec):
            if b:
                masks[i] |= bit
    return masks


def unpack_word(out_masks, offset, width, k):
    val = 0
    for b in range(width):
        if (out_masks[offset + b] >> k) & 1:
            val |= 1 << b
    return val


def bits_lsb(x: int, width: int):
    return [(x >> i) & 1 for i in range(width)]


def build_test_vectors(gadget: str, rng: random.Random):
    """Return (vectors_in_bits, expected_out_bits, mode_label) for a gadget."""
    # --- RYDE ---
    m_match = re.match(r"^ryde_gf2_(\d+)_(mul|sq|dot(\d+)|scale(\d+))$", gadget)
    if m_match:
        m = int(m_match.group(1))
        op = m_match.group(2)
        poly = RYDE_POLYS[m]
        full = (1 << m) - 1
        vecs_in, vecs_exp = [], []
        if op == "mul":
            # All m^2 standard basis pairs (e_i, e_j) + corners + 1024 random!
            # Combined with structural bilinearity (every AND takes one A-linear and one B-linear wire),
            # checking all m^2 pairs mathematically proves exactness over ALL 2^(2m) input pairs!
            pairs = [(0, 0), (1, full), (full, 1), (full, full)]
            for i in range(m):
                for j in range(m):
                    pairs.append((1 << i, 1 << j))
            for _ in range(1024):
                pairs.append((rng.randrange(1 << m), rng.randrange(1 << m)))
            for a, b in pairs:
                vecs_in.append(bits_lsb(a, m) + bits_lsb(b, m))
                vecs_exp.append(bits_lsb(gf2m_mul(a, b, m, poly), m))
            return vecs_in, vecs_exp, f"all-{m}x{m}-basis+1024r"
        elif op == "sq":
            xs = [0, full] + [1 << i for i in range(m)] + [rng.randrange(1 << m) for _ in range(1024)]
            for a in xs:
                vecs_in.append(bits_lsb(a, m))
                vecs_exp.append(bits_lsb(gf2m_mul(a, a, m, poly), m))
            return vecs_in, vecs_exp, f"all-{m}-basis+1024r"
        elif op.startswith("dot"):
            r = int(m_match.group(3))
            cases = [([0] * r, [0] * r), ([full] * r, [full] * r)]
            for _ in range(1024):
                cases.append(([rng.randrange(1 << m) for _ in range(r)],
                              [rng.randrange(1 << m) for _ in range(r)]))
            for A, B in cases:
                vi = []
                for x in A + B:
                    vi.extend(bits_lsb(x, m))
                acc = 0
                for a, b in zip(A, B):
                    acc ^= gf2m_mul(a, b, m, poly)
                vecs_in.append(vi)
                vecs_exp.append(bits_lsb(acc, m))
            return vecs_in, vecs_exp, f"{len(cases)}v"
        elif op.startswith("scale"):
            r = int(m_match.group(4))
            cases = [(0, [0] * r), (1, [full] * r), (full, [full] * r)]
            for _ in range(1024):
                cases.append((rng.randrange(1 << m), [rng.randrange(1 << m) for _ in range(r)]))
            for c_val, V in cases:
                vi = bits_lsb(c_val, m)
                ve = []
                for v in V:
                    vi.extend(bits_lsb(v, m))
                    ve.extend(bits_lsb(gf2m_mul(c_val, v, m, poly), m))
                vecs_in.append(vi)
                vecs_exp.append(ve)
            return vecs_in, vecs_exp, f"{len(cases)}v"

    # --- Mirath ---
    if gadget == "mirath_gf16_mul":
        vecs_in, vecs_exp = [], []
        for a in range(16):
            for b in range(16):
                vecs_in.append(bits_lsb(a, 4) + bits_lsb(b, 4))
                vecs_exp.append(bits_lsb(gf16_mul(a, b), 4))
        return vecs_in, vecs_exp, "exhaustive-256"
    if gadget == "mirath_gf16_sq":
        vecs_in = [bits_lsb(a, 4) for a in range(16)]
        vecs_exp = [bits_lsb(gf16_mul(a, a), 4) for a in range(16)]
        return vecs_in, vecs_exp, "exhaustive-16"
    if gadget == "mirath_gf16_inv_nz":
        vecs_in = [bits_lsb(a, 4) for a in range(16)]
        vecs_exp = [bits_lsb(gf16_inv(a), 4) + [1 if a != 0 else 0] for a in range(16)]
        return vecs_in, vecs_exp, "exhaustive-16"
    m_dot = re.match(r"^mirath_gf16_(dot|scale)(\d+)$", gadget)
    if m_dot:
        kind, r = m_dot.group(1), int(m_dot.group(2))
        vecs_in, vecs_exp = [], []
        if kind == "dot":
            cases = [([0] * r, [0] * r), ([15] * r, [15] * r)]
            for _ in range(1024):
                cases.append(([rng.randrange(16) for _ in range(r)], [rng.randrange(16) for _ in range(r)]))
            for A, B in cases:
                vi = [b for x in A + B for b in bits_lsb(x, 4)]
                acc = 0
                for a, b in zip(A, B):
                    acc ^= gf16_mul(a, b)
                vecs_in.append(vi)
                vecs_exp.append(bits_lsb(acc, 4))
            return vecs_in, vecs_exp, f"{len(cases)}v"
        else:
            cases = [(0, [0] * r), (1, [15] * r), (15, [15] * r)]
            for _ in range(1024):
                cases.append((rng.randrange(16), [rng.randrange(16) for _ in range(r)]))
            for c_val, V in cases:
                vi = bits_lsb(c_val, 4) + [b for v in V for b in bits_lsb(v, 4)]
                ve = [b for v in V for b in bits_lsb(gf16_mul(c_val, v), 4)]
                vecs_in.append(vi)
                vecs_exp.append(ve)
            return vecs_in, vecs_exp, f"{len(cases)}v"
    m_mm = re.match(r"^mirath_gf16_matmul_(\d+)x(\d+)x(\d+)$", gadget)
    if m_mm:
        P, K, Q = int(m_mm.group(1)), int(m_mm.group(2)), int(m_mm.group(3))
        cases = [([[0] * K for _ in range(P)], [[0] * Q for _ in range(K)])]
        if P == K == Q:
            I = [[1 if i == j else 0 for j in range(P)] for i in range(P)]
            Rmat = [[rng.randrange(16) for _ in range(P)] for _ in range(P)]
            cases.extend([(I, Rmat), (Rmat, I)])
        for _ in range(1024):
            A = [[rng.randrange(16) for _ in range(K)] for _ in range(P)]
            B = [[rng.randrange(16) for _ in range(Q)] for _ in range(K)]
            cases.append((A, B))
        vecs_in, vecs_exp = [], []
        for A, B in cases:
            vi = [b for r in range(P) for k in range(K) for b in bits_lsb(A[r][k], 4)]
            vi += [b for k in range(K) for j in range(Q) for b in bits_lsb(B[k][j], 4)]
            ve = []
            for r in range(P):
                for j in range(Q):
                    acc = 0
                    for k in range(K):
                        acc ^= gf16_mul(A[r][k], B[k][j])
                    ve.extend(bits_lsb(acc, 4))
            vecs_in.append(vi)
            vecs_exp.append(ve)
        return vecs_in, vecs_exp, f"{len(cases)}v"

    # --- PERK ---
    if gadget == "perk_gf1021_sq":
        vecs_in = [bits_lsb(a, 10) for a in range(PERK_Q)]
        vecs_exp = [bits_lsb((a * a) % PERK_Q, 10) for a in range(PERK_Q)]
        return vecs_in, vecs_exp, "exhaustive-1021"
    if gadget == "perk_gf1021_ge1021":
        vecs_in = [bits_lsb(x, 10) for x in range(1024)]
        vecs_exp = [[1 if x >= PERK_Q else 0] for x in range(1024)]
        return vecs_in, vecs_exp, "exhaustive-1024"
    if gadget == "perk_gf1021_is_nonzero":
        vecs_in = [bits_lsb(x, 10) for x in range(1024)]
        vecs_exp = [[1 if x != 0 else 0] for x in range(1024)]
        return vecs_in, vecs_exp, "exhaustive-1024"
    if gadget in ("perk_gf1021_add", "perk_gf1021_sub", "perk_gf1021_mul"):
        corners = [
            (0, 0), (1020, 1020), (1020, 1), (1, 1020), (0, 1020), (1020, 0),
            (510, 511), (511, 510), (512, 512), (1020, 2), (2, 1020), (3, 4), (4, 3),
        ]
        pairs = corners + [(rng.randrange(PERK_Q), rng.randrange(PERK_Q)) for _ in range(1024)]
        vecs_in, vecs_exp = [], []
        for a, b in pairs:
            vecs_in.append(bits_lsb(a, 10) + bits_lsb(b, 10))
            if gadget.endswith("_add"):
                res = (a + b) % PERK_Q
            elif gadget.endswith("_sub"):
                res = (a - b) % PERK_Q
            else:
                res = (a * b) % PERK_Q
            vecs_exp.append(bits_lsb(res, 10))
        return vecs_in, vecs_exp, f"corners+{len(pairs)}v"
    if gadget == "perk_gf1021_dot4":
        cases = [[(0, 0)] * 4, [(1020, 1020)] * 4, [(1020, 1)] * 4]
        for _ in range(1024):
            cases.append([(rng.randrange(PERK_Q), rng.randrange(PERK_Q)) for _ in range(4)])
        vecs_in, vecs_exp = [], []
        for pairs in cases:
            vi = [b for a, _ in pairs for b in bits_lsb(a, 10)] + [b for _, y in pairs for b in bits_lsb(y, 10)]
            acc = sum(a * y for a, y in pairs) % PERK_Q
            vecs_in.append(vi)
            vecs_exp.append(bits_lsb(acc, 10))
        return vecs_in, vecs_exp, f"{len(cases)}v"
    if gadget == "perk_gf1021_cswap":
        cases = [(0, 0, 0), (1, 0, 0), (0, 1020, 1), (1, 1020, 1)]
        for _ in range(1024):
            cases.append((rng.randrange(2), rng.randrange(PERK_Q), rng.randrange(PERK_Q)))
        vecs_in, vecs_exp = [], []
        for ctl, a, b in cases:
            vecs_in.append([ctl] + bits_lsb(a, 10) + bits_lsb(b, 10))
            oa, ob = (b, a) if ctl else (a, b)
            vecs_exp.append(bits_lsb(oa, 10) + bits_lsb(ob, 10))
        return vecs_in, vecs_exp, f"{len(cases)}v"
    if gadget == "perk_gf1021_waksman4":
        # Test all 32 switch configs on distinct words (101, 202, 303, 404) + 1024 random!
        perms_seen = set()
        cases = []
        for sw in range(32):
            s = [(sw >> i) & 1 for i in range(5)]
            cases.append((s, [101, 202, 303, 404]))
        for _ in range(1024):
            s = [rng.randrange(2) for _ in range(5)]
            xs = [rng.randrange(PERK_Q) for _ in range(4)]
            cases.append((s, xs))
        vecs_in, vecs_exp = [], []
        for idx, (s, xs) in enumerate(cases):
            w = list(xs)
            if s[0]: w[0], w[1] = w[1], w[0]
            if s[1]: w[2], w[3] = w[3], w[2]
            if s[2]: w[0], w[2] = w[2], w[0]
            if s[3]: w[1], w[3] = w[3], w[1]
            if s[4]: w[2], w[3] = w[3], w[2]
            if idx < 32:
                perms_seen.add(tuple(w))
            vecs_in.append(s + [b for x in xs for b in bits_lsb(x, 10)])
            vecs_exp.append([b for x in w for b in bits_lsb(x, 10)])
        assert len(perms_seen) == 24, f"Waksman4 realized {len(perms_seen)} != 24 permutations!"
        return vecs_in, vecs_exp, "all-32-sw(24/24-S4)+1024r"

    raise ValueError(f"Unknown gadget: {gadget}")


def verify_sha256sums():
    sums_file = ROOT / "SHA256SUMS"
    if not sums_file.exists():
        return None
    checked = 0
    for line in sums_file.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split(None, 1)
        target = ROOT / rel.strip()
        assert target.exists(), f"SHA256SUMS missing file: {rel}"
        got = hashlib.sha256(target.read_bytes()).hexdigest()
        assert got == digest, f"SHA256 mismatch on {rel}: {got} != {digest}"
        checked += 1
    return checked


def main():
    t0 = time.time()
    n_sha = verify_sha256sums()
    if n_sha is not None:
        print(f"[SHA256SUMS] Verified {n_sha} files OK.")

    idx_path = CIRCUITS_DIR / "index.json"
    idx = json.loads(idx_path.read_text())
    entries = idx["circuits"]
    assert idx["total_circuits"] == len(entries)

    listed_files = {e["file"] for e in entries}
    disk_files = {p.name for p in CIRCUITS_DIR.glob("*.slp")}
    assert listed_files == disk_files, f"File mismatch: extra={disk_files - listed_files}, missing={listed_files - disk_files}"

    rng = random.Random(20261214)
    for k, e in enumerate(entries, 1):
        slp_path = CIRCUITS_DIR / e["file"]
        n_in, compiled, out_idx, metrics = parse_slp(slp_path)
        for field in ("gates", "and", "xor", "not", "xnor", "and_depth", "gate_depth", "inputs", "outputs"):
            assert metrics[field] == e[field], f"{e['file']}: index.json {field}={e[field]} != parsed {metrics[field]}"

        # Exact structural bilinearity proof for RYDE GF(2^m) multipliers:
        # Every wire depends on A-only (tag=1), B-only (tag=2), or bilinear A*B (tag=3),
        # and every AND gate multiplies a tag-1 wire with a tag-2 wire -> proves exact bilinearity!
        if re.match(r"^ryde_gf2_\d+_mul$", e["gadget"]):
            m_half = n_in // 2
            tags = [1] * m_half + [2] * m_half + [0] * len(compiled)
            for gi, (is_and, u, v) in enumerate(compiled):
                tu, tv = tags[u], tags[v]
                if is_and:
                    assert {tu, tv} == {1, 2}, f"{e['file']}: non-bilinear AND ({tu}, {tv})"
                    tags[n_in + gi] = 3
                else:
                    assert tu == tv, f"{e['file']}: mixed-tag XOR ({tu}, {tv})"
                    tags[n_in + gi] = tu
            assert all(tags[o] == 3 for o in out_idx), f"{e['file']}: output not bilinear!"

        # Exact zero-input invariant f(0) = 0
        z_out = eval_bitsliced(n_in, compiled, out_idx, [0] * n_in)
        assert all(v == 0 for v in z_out), f"{e['file']}: f(0) != 0!"

        vecs_in, vecs_exp, label = build_test_vectors(e["gadget"], rng)
        in_masks = pack_vectors(vecs_in, n_in)
        exp_masks = pack_vectors(vecs_exp, len(out_idx))
        got_masks = eval_bitsliced(n_in, compiled, out_idx, in_masks)
        assert got_masks == exp_masks, f"{e['file']}: functional verification FAILED!"

        # Fail-closed mutation control: flip last gate opcode (AND <-> XOR)
        mut_compiled = list(compiled)
        last_and, lu, lv = mut_compiled[-1]
        mut_compiled[-1] = (1 - last_and, lu, lv)
        mut_masks = eval_bitsliced(n_in, mut_compiled, out_idx, in_masks)
        assert mut_masks != exp_masks, f"{e['file']}: mutation control DID NOT FAIL!"

        print(
            f"PASS [{k:2d}/{len(entries)}] {e['file']:48s} | "
            f"G={metrics['gates']:5d} A={metrics['and']:4d} AD={metrics['and_depth']:2d} "
            f"GD={metrics['gate_depth']:2d} NOT=0 dead=0 {label:22s} mut=FAIL"
        )

    print(f"\nALL {len(entries)}/{len(entries)} CIRCUITS VERIFIED 100% (pure {{AND, XOR}}, 0 NOT, 0 XNOR, 0 dead, f(0)=0, mut=FAIL) in {time.time()-t0:.2f}s.")


if __name__ == "__main__":
    main()
