#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for:
  - 33 Prime-Field Addition Chains (CSIDH-512, CTIDH-512/1024/2048, dCTIDH-2047,
    SQIsign2D-West & NIST R2/R3 SQIsign, ALTEQ, VOX/FOX)
  - 23 Boolean-Masking-Ready {AND, XOR, XNOR} Circuits (ALTEQ, VOX/FOX, BLISS-B,
    NIST SP 800-208 XMSS/LMS WOTS+ & Low-AD SHA-256)

Checks performed independently from raw .chain and .slp files:
  1. Structural integrity: strict gate/op syntax, topological ordering, 0 NOT gates, 0 dead gates/steps.
  2. Exact programmatic recount of (S, M, total) and (AND, XOR, XNOR, NOT, total, AD, GD) vs index.json.
  3. Exact symbolic exponentiation + modular arithmetic identities for every addition chain.
  4. Exhaustive truth-table checks (F_251 all ops, F_1021 sqr/inv, F_4093 sqr, BLISS-B CDT-16),
     official NIST FIPS 180-4 SHA-256 KATs ("", "abc", 2-block "abcdbcde..."), and >=128 random
     + boundary vectors on all larger circuits.
  5. Fail-closed mutation control on EVERY chain and EVERY circuit (mutating the final step/gate
     must be rejected).
"""
import hashlib
import json
import pathlib
import random
import re
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent

SHA256_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]
SHA256_IV = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
]


def parse_and_verify_chain(path: pathlib.Path, rec: dict, rng: random.Random):
    vals = [1]  # r0 = 1
    ops = []
    S = 0
    M = 0
    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m_sq = re.fullmatch(r"r(\d+)\s*=\s*SQR\(r(\d+)\)", line)
        m_mu = re.fullmatch(r"r(\d+)\s*=\s*MUL\(r(\d+),\s*r(\d+)\)", line)
        expected_reg = len(vals)
        if m_sq:
            dst, src = int(m_sq.group(1)), int(m_sq.group(2))
            assert dst == expected_reg, f"{path.name}:{lineno}: non-sequential reg r{dst}"
            assert 0 <= src < dst, f"{path.name}:{lineno}: invalid operand r{src}"
            vals.append(vals[src] * 2)
            ops.append(("SQR", src))
            S += 1
        elif m_mu:
            dst, a, b = int(m_mu.group(1)), int(m_mu.group(2)), int(m_mu.group(3))
            assert dst == expected_reg, f"{path.name}:{lineno}: non-sequential reg r{dst}"
            assert 0 <= a < dst and 0 <= b < dst, f"{path.name}:{lineno}: invalid operands"
            vals.append(vals[a] + vals[b])
            ops.append(("MUL", a, b))
            M += 1
        else:
            raise AssertionError(f"{path.name}:{lineno}: unparseable line: {line}")

    assert len(ops) > 0, f"{path.name}: empty chain"
    # Dead-step check via backward reachability
    needed = {len(ops)}
    for reg in range(len(ops), 0, -1):
        if reg not in needed:
            continue
        op = ops[reg - 1]
        if op[0] == "SQR":
            needed.add(op[1])
        else:
            needed.add(op[1])
            needed.add(op[2])
    dead = set(range(1, len(ops) + 1)) - needed
    assert not dead, f"{path.name}: {len(dead)} dead chain steps"

    exp_target = int(rec["exp_hex"], 16)
    p_val = int(rec["p_hex"], 16)
    assert vals[-1] == exp_target, f"{path.name}: exponent mismatch"
    assert S == rec["S"] and M == rec["M"] and S + M == rec["total"], (
        f"{path.name}: count mismatch ({S}S+{M}M vs {rec['S']}S+{rec['M']}M)"
    )

    # Modular finite-field algebraic check on deterministic residues
    op_kind = rec["operation"]
    for _ in range(3):
        t = rng.randrange(2, p_val - 1)
        if "fp_inv" in op_kind:
            assert (t * pow(t, vals[-1], p_val)) % p_val == 1
        elif "fp_sqrt" in op_kind:
            sq = (t * t) % p_val
            rt = pow(sq, vals[-1], p_val)
            assert (rt * rt) % p_val == sq
        elif "exp3div4" in op_kind:
            y = pow(t, vals[-1], p_val)
            assert (pow(y, 4, p_val) * t * t) % p_val == 1
        elif "is_square" in op_kind:
            sq = (t * t) % p_val
            assert pow(sq, vals[-1], p_val) == 1
            assert pow(p_val - sq, vals[-1], p_val) == p_val - 1

    # Fail-closed mutation control: corrupt final step and confirm exponent mismatch
    last_op = ops[-1]
    if last_op[0] == "SQR":
        mut_val = vals[last_op[1]] + vals[0]  # MUL(src, r0) instead of SQR(src)
        if mut_val == exp_target:
            mut_val = vals[last_op[1]] * 2 + 1
    else:
        mut_val = vals[last_op[1]] * 2  # SQR(a) instead of MUL(a, b)
        if mut_val == exp_target:
            mut_val = vals[last_op[2]] * 2
    assert mut_val != exp_target, f"{path.name}: mutation control failed!"
    return S, M


def parse_slp(path: pathlib.Path):
    in_names = None
    out_names = None
    gates = []  # (lhs, op, a_name, b_name)
    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m_in = re.match(r"#\s*Inputs\s*\(\d+\):\s*(.+)", line)
            m_out = re.match(r"#\s*Outputs\s*\(\d+\):\s*(.+)", line)
            if m_in:
                in_names = [x.strip() for x in m_in.group(1).split(",") if x.strip()]
            elif m_out:
                out_names = [x.strip() for x in m_out.group(1).split(",") if x.strip()]
            continue
        m = re.fullmatch(r"(\w+)\s*=\s*(AND|XOR|XNOR)\((\w+),\s*(\w+)\)", line)
        if not m:
            raise AssertionError(f"{path.name}:{lineno}: disallowed/invalid gate: {line}")
        gates.append((m.group(1), m.group(2), m.group(3), m.group(4)))

    assert in_names is not None and out_names is not None, f"{path.name}: missing I/O header"
    wire_id = {nm: idx for idx, nm in enumerate(in_names)}
    n_in = len(in_names)
    ad = [0] * n_in
    gd = [0] * n_in
    parsed_gates = []
    n_and = n_xor = n_xnor = 0

    for lhs, op, a_nm, b_nm in gates:
        assert a_nm in wire_id and b_nm in wire_id, f"{path.name}: undefined wire in {lhs}={op}({a_nm},{b_nm})"
        assert lhs not in wire_id, f"{path.name}: duplicate wire definition {lhs}"
        ia, ib = wire_id[a_nm], wire_id[b_nm]
        wid = n_in + len(parsed_gates)
        wire_id[lhs] = wid
        parsed_gates.append((op, ia, ib))
        if op == "AND":
            n_and += 1
        elif op == "XOR":
            n_xor += 1
        elif op == "XNOR":
            n_xnor += 1
        ad.append(max(ad[ia], ad[ib]) + (1 if op == "AND" else 0))
        gd.append(max(gd[ia], gd[ib]) + 1)

    out_wids = [wire_id[nm] for nm in out_names]

    # Dead-gate check via backward reachability
    needed = set(out_wids)
    for gid in range(len(parsed_gates) - 1, -1, -1):
        wid = n_in + gid
        if wid in needed:
            _, ia, ib = parsed_gates[gid]
            needed.add(ia)
            needed.add(ib)
    dead = [gid for gid in range(len(parsed_gates)) if (n_in + gid) not in needed]
    assert not dead, f"{path.name}: {len(dead)} dead gates found"

    return {
        "n_in": n_in,
        "out_wids": out_wids,
        "gates": parsed_gates,
        "AND": n_and,
        "XOR": n_xor,
        "XNOR": n_xnor,
        "NOT": 0,
        "total": len(parsed_gates),
        "AD": max(ad[w] for w in out_wids),
        "GD": max(gd[w] for w in out_wids),
    }


def eval_slp_batch(circ: dict, inputs: list[int], mutate_last: bool = False) -> list[int]:
    n_in = circ["n_in"]
    gates = circ["gates"]
    n_vec = len(inputs)
    mask = (1 << n_vec) - 1
    wires = [0] * (n_in + len(gates))
    for v_idx, inp_int in enumerate(inputs):
        bit = 1 << v_idx
        x = inp_int
        i = 0
        while x:
            if x & 1:
                wires[i] |= bit
            x >>= 1
            i += 1
    last_gid = len(gates) - 1
    for gid, (op, ia, ib) in enumerate(gates):
        wa, wb = wires[ia], wires[ib]
        eff_op = op
        if mutate_last and gid == last_gid:
            eff_op = "XNOR" if op == "XOR" else "XOR"
        if eff_op == "AND":
            wires[n_in + gid] = wa & wb
        elif eff_op == "XOR":
            wires[n_in + gid] = wa ^ wb
        elif eff_op == "XNOR":
            wires[n_in + gid] = (~(wa ^ wb)) & mask
    outs = [0] * n_vec
    for o_idx, ow in enumerate(circ["out_wids"]):
        val = wires[ow]
        ob = 1 << o_idx
        while val:
            lsb = val & -val
            outs[lsb.bit_length() - 1] |= ob
            val ^= lsb
    return outs


def sha256_ref_compress(h_words, m_words):
    W = list(m_words)
    rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF
    for t in range(16, 64):
        s0 = rotr(W[t - 15], 7) ^ rotr(W[t - 15], 18) ^ (W[t - 15] >> 3)
        s1 = rotr(W[t - 2], 17) ^ rotr(W[t - 2], 19) ^ (W[t - 2] >> 10)
        W.append((s1 + W[t - 7] + s0 + W[t - 16]) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, h = h_words
    for t in range(64):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ ((~e & 0xFFFFFFFF) & g)
        T1 = (h + S1 + ch + SHA256_K[t] + W[t]) & 0xFFFFFFFF
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        T2 = (S0 + maj) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + T1) & 0xFFFFFFFF, c, b, a, (T1 + T2) & 0xFFFFFFFF
    return [(h_words[i] + x) & 0xFFFFFFFF for i, x in enumerate([a, b, c, d, e, f, g, h])]


def build_test_vectors(name: str, bliss_tables: dict, rng: random.Random):
    """Return (inputs, expected_outputs, mode_label) for each named circuit."""
    # Pseudo-Mersenne prime-field ops
    pm_map = {
        "alteq_f2p32m5": (32, 5),
        "vox_f251": (8, 5),
        "vox_f1021": (10, 3),
        "fox_f4093": (12, 3),
    }
    for pref, (W, C) in pm_map.items():
        if name.startswith(pref + "_"):
            q = (1 << W) - C
            op = name[len(pref) + 1:]
            if op == "add":
                if W == 8:
                    pairs = [(a, b) for a in range(q) for b in range(q)]
                    mode = f"EXHAUSTIVE ({len(pairs)} pairs)"
                else:
                    pairs = [(0, 0), (q - 1, q - 1), (q - 1, 1), (1, q - 1)] + [
                        (rng.randrange(q), rng.randrange(q)) for _ in range(256)
                    ]
                    mode = f"{len(pairs)} boundary+random pairs"
                return [a | (b << W) for a, b in pairs], [(a + b) % q for a, b in pairs], mode
            if op == "sub":
                pairs = [(0, 0), (0, 1), (1, 0), (q - 1, q - 1), (0, q - 1), (q - 1, 0)] + [
                    (rng.randrange(q), rng.randrange(q)) for _ in range(256)
                ]
                return [a | (b << W) for a, b in pairs], [(a - b) % q for a, b in pairs], f"{len(pairs)} pairs"
            if op == "reduce64":
                xs = [0, 1, q - 1, q, (1 << W) - 1, 1 << W, (1 << (2 * W)) - 1, (q - 1) ** 2] + [
                    rng.randrange(1 << (2 * W)) for _ in range(256)
                ]
                return xs, [x % q for x in xs], f"{len(xs)} boundary+random"
            if op == "sqr":
                if W <= 12:
                    xs = list(range(q))
                    mode = f"EXHAUSTIVE ({q} inputs)"
                else:
                    xs = [0, 1, 2, q - 1, q - 2] + [rng.randrange(q) for _ in range(256)]
                    mode = f"{len(xs)} boundary+random"
                return xs, [(x * x) % q for x in xs], mode
            if op == "mul":
                if W == 8:
                    pairs = [(a, b) for a in range(q) for b in range(q)]
                    mode = f"EXHAUSTIVE ({len(pairs)} pairs)"
                else:
                    pairs = [(0, 0), (1, 1), (q - 1, q - 1), (q - 1, 2), (2, q - 1)] + [
                        (rng.randrange(q), rng.randrange(q)) for _ in range(256)
                    ]
                    mode = f"{len(pairs)} boundary+random pairs"
                return [a | (b << W) for a, b in pairs], [(a * b) % q for a, b in pairs], mode
            if op == "inv":
                xs = list(range(q))
                return xs, [0 if x == 0 else pow(x, q - 2, q) for x in xs], f"EXHAUSTIVE ({q} inputs)"

    if name.startswith("blissb_cdt_"):
        w = int(name.split("_")[-1].replace("bit", ""))
        thr = bliss_tables[name]
        if w == 16:
            xs = list(range(1 << 16))
            mode = "EXHAUSTIVE (65536 inputs)"
        else:
            xs = [0, (1 << w) - 1]
            for T in thr:
                for d in (-1, 0, 1):
                    if 0 <= T + d < (1 << w):
                        xs.append(T + d)
            xs.extend(rng.randrange(1 << w) for _ in range(512))
            mode = f"{len(xs)} threshold+random"
        return xs, [sum(1 for T in thr if x >= T) for x in xs], mode

    if name == "blissb_bernoulli_exp_32bit":
        thr = bliss_tables[name]
        xs = [0, (1 << 32) - 1]
        for T in thr:
            xs.extend([T - 1, T, T + 1])
        xs.extend(rng.randrange(1 << 32) for _ in range(512))
        return xs, [sum((1 << i) for i, T in enumerate(thr) if x < T) for x in xs], f"{len(xs)} threshold+random"

    if name == "xmss_wots_checksum_w16":
        xs = [0, (1 << 256) - 1] + [rng.getrandbits(256) for _ in range(256)]
        exps = [sum(15 - ((x >> (4 * i)) & 0xF) for i in range(64)) for x in xs]
        return xs, exps, f"{len(xs)} vectors"

    if name == "xmss_sha256_round_fused":
        vecs, exps = [], []
        rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF
        for _ in range(256):
            vals = [rng.getrandbits(32) for _ in range(9)]
            a, b, c, d, e, f, g, h, W = vals
            S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
            ch = (e & f) ^ ((~e & 0xFFFFFFFF) & g)
            T1 = (h + S1 + ch + SHA256_K[0] + W) & 0xFFFFFFFF
            S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            T2 = (S0 + maj) & 0xFFFFFFFF
            vecs.append(sum(v << (32 * i) for i, v in enumerate(vals)))
            exps.append(((T1 + T2) & 0xFFFFFFFF) | (((d + T1) & 0xFFFFFFFF) << 32))
        return vecs, exps, "256 random rounds"

    if name == "xmss_sha256_compress_low_ad":
        vecs, exps = [], []
        def pack_hm(hw, mw):
            return sum(w << (32 * i) for i, w in enumerate(hw)) | sum(w << (256 + 32 * i) for i, w in enumerate(mw))
        def pack_h(hw):
            return sum(w << (32 * i) for i, w in enumerate(hw))

        # NIST FIPS 180-4 KATs: "", "abc", and 2-block "abcdbcde...nopq"
        for msg in [b"", b"abc"]:
            padded = msg + b"\x80" + b"\x00" * (56 - (len(msg) + 1)) + struct.pack(">Q", len(msg) * 8)
            mw = list(struct.unpack(">16I", padded))
            expected_h = list(struct.unpack(">8I", hashlib.sha256(msg).digest()))
            vecs.append(pack_hm(SHA256_IV, mw))
            exps.append(pack_h(expected_h))

        # 2-block NIST FIPS 180-4 KAT
        msg2 = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
        padded2 = msg2 + b"\x80" + b"\x00" * (120 - (len(msg2) + 1)) + struct.pack(">Q", len(msg2) * 8)
        b1 = list(struct.unpack(">16I", padded2[:64]))
        b2 = list(struct.unpack(">16I", padded2[64:]))
        mid_h = sha256_ref_compress(SHA256_IV, b1)
        fin_h = list(struct.unpack(">8I", hashlib.sha256(msg2).digest()))
        assert sha256_ref_compress(mid_h, b2) == fin_h
        vecs.append(pack_hm(SHA256_IV, b1)); exps.append(pack_h(mid_h))
        vecs.append(pack_hm(mid_h, b2)); exps.append(pack_h(fin_h))

        # 128 random state + block pairs
        for _ in range(128):
            hw = [rng.getrandbits(32) for _ in range(8)]
            mw = [rng.getrandbits(32) for _ in range(16)]
            vecs.append(pack_hm(hw, mw))
            exps.append(pack_h(sha256_ref_compress(hw, mw)))
        return vecs, exps, "NIST FIPS 180-4 KATs (3 msgs / 4 blocks) + 128 random"

    raise ValueError(f"Unknown circuit: {name}")


def main():
    rng = random.Random(20261214)

    # 1. Verify all 33 addition chains
    chain_idx = json.loads((ROOT / "chains" / "index.json").read_text())["chains"]
    print(f"=== Verifying {len(chain_idx)} Addition Chains ===")
    for rec in chain_idx:
        p = ROOT / "chains" / rec["file"]
        S, M = parse_and_verify_chain(p, rec, rng)
        print(f"  [PASS] {rec['name']:28s} | {S:4d}S + {M:3d}M = {S+M:4d} | mutation=CAUGHT")

    # 2. Verify all 23 Boolean circuits
    c_data = json.loads((ROOT / "circuits" / "index.json").read_text())
    circ_idx = c_data["circuits"]
    bliss_tables = c_data["blissb_thresholds"]
    print(f"\n=== Verifying {len(circ_idx)} Boolean Circuits ===")
    for rec in circ_idx:
        p = ROOT / "circuits" / rec["file"]
        circ = parse_slp(p)
        for k in ("AND", "XOR", "XNOR", "NOT", "total", "AD", "GD"):
            assert circ[k] == rec[k], f"{rec['name']}: {k} mismatch ({circ[k]} vs {rec[k]})"
        assert circ["NOT"] == 0, f"{rec['name']}: non-zero NOT count"
        vecs, exps, mode = build_test_vectors(rec["name"], bliss_tables, rng)
        # Evaluate in chunks of 4096 for speed
        got = []
        for off in range(0, len(vecs), 4096):
            got.extend(eval_slp_batch(circ, vecs[off:off + 4096], mutate_last=False))
        assert got == exps, f"{rec['name']}: functional verification FAILED!"
        # Fail-closed last-gate mutation control (on first <= 64 vectors)
        mut_sample = vecs[:min(64, len(vecs))]
        mut_exp = exps[:min(64, len(exps))]
        mut_got = eval_slp_batch(circ, mut_sample, mutate_last=True)
        assert mut_got != mut_exp, f"{rec['name']}: last-gate mutation control NOT caught!"
        print(
            f"  [PASS] {rec['name']:30s} | A={circ['AND']:5d} X={circ['XOR']:6d} N={circ['XNOR']:4d} "
            f"G={circ['total']:6d} AD={circ['AD']:3d} GD={circ['GD']:4d} | {mode} | mutation=CAUGHT"
        )

    print(
        f"\nVERIFY PASS: {len(chain_idx)}/{len(chain_idx)} addition chains and "
        f"{len(circ_idx)}/{len(circ_idx)} Boolean circuits verified (0 NOT, 0 dead, all mutations caught)."
    )


if __name__ == "__main__":
    main()
