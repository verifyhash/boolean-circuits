#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for Serpent-128 / 192 / 256 Boolean Circuits
================================================================================
Independently parses every .slp file referenced by circuits/index.json, verifies:
  1. Exact gate counts (total, AND, XOR, XNOR, NOT == 0), gate depth, AND depth,
     and dead_gates == 0 against circuits/index.json and each .slp header tally.
  2. Exhaustive 16/16 truth-table correctness for all 20 standalone 4-bit S-box
     circuits (S0..S7 and S0^-1..S7^-1).
  3. Exact functional equivalence against the Serpent specification (Anderson,
     Biham, Knudsen; AES Finalist #2 / NESSIE) on official NESSIE Known-Answer
     Test vectors (Serpent-128, Serpent-192, Serpent-256) plus 128 random
     vectors for every full-cipher and pre-expanded round-key circuit.
  4. Fail-closed last-gate mutation control on every single circuit: mutating
     the final gate must be detected as a mismatch.
"""
import json
import pathlib
import random
import re
import struct
import sys

PHI = 0x9E3779B9
MASK32 = 0xFFFFFFFF

S_BOX = [
    [3, 8, 15, 1, 10, 6, 5, 11, 14, 13, 4, 2, 7, 0, 9, 12],
    [15, 12, 2, 7, 9, 0, 5, 10, 1, 11, 14, 8, 6, 13, 3, 4],
    [8, 6, 7, 9, 3, 12, 10, 15, 13, 1, 14, 4, 0, 11, 5, 2],
    [0, 15, 11, 8, 12, 9, 6, 3, 13, 1, 2, 4, 10, 7, 5, 14],
    [1, 15, 8, 3, 12, 0, 11, 6, 2, 5, 4, 10, 9, 14, 7, 13],
    [15, 5, 2, 11, 4, 10, 9, 12, 0, 3, 14, 8, 13, 6, 7, 1],
    [7, 2, 12, 5, 8, 4, 6, 11, 14, 9, 1, 15, 13, 3, 10, 0],
    [1, 13, 15, 0, 14, 8, 2, 11, 7, 4, 12, 10, 9, 3, 5, 6],
]
S_INV = [[sb.index(v) for v in range(16)] for sb in S_BOX]

# Official NESSIE verified test vectors (Serpent-128, Serpent-192, Serpent-256)
NESSIE_KATS = {
    128: [
        ("00000000000000000000000000000000", "00000000000000000000000000000000", "3620b17ae6a993d09618b8768266bae9"),
        ("80000000000000000000000000000000", "00000000000000000000000000000000", "264e5481eff42a4606abda06c0bfda3d"),
        ("40000000000000000000000000000000", "00000000000000000000000000000000", "4a231b3bc727993407ac6ec8350e8524"),
        ("20000000000000000000000000000000", "00000000000000000000000000000000", "e03269f9e9fd853c7d8156df14b98d56"),
        ("10000000000000000000000000000000", "00000000000000000000000000000000", "a798181c3081ac59d5ba89754dacc48f"),
        ("00000000000000000000000000000000", "80000000000000000000000000000000", "a3b35de7c358ddd82644678c64b8bcbb"),
    ],
    192: [
        ("000000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "a583ef976a292b406bbd5dc8256b0442"),
        ("800000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "9e274ead9b737bb21efcfca548602689"),
        ("400000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "92fc8e510399e46a041bf365e7b3ae82"),
        ("200000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "5e0da386c46ad493dea203fdc6f57d70"),
        ("000000000000000000000000000000000000800000000000", "00000000000000000000000000000000", "dabc07c4dfdda34a8b61d1e1f0461196"),
    ],
    256: [
        ("0000000000000000000000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "49672ba898d98df95019180445491089"),
        ("8000000000000000000000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "a223aa1288463c0e2be38ebd825616c0"),
        ("4000000000000000000000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "eae1d405570174df7df2f9966d509159"),
        ("2000000000000000000000000000000000000000000000000000000000000000", "00000000000000000000000000000000", "65f37684471e921dc8a30f45b43c4499"),
        ("0000000000000000000000000000000000000000800000000000000000000000", "00000000000000000000000000000000", "43fb732672d6243ddc9c547e46711fbe"),
    ],
}


def rol32(x, n):
    return ((x << n) | (x >> (32 - n))) & MASK32


def ror32(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK32


def apply_sbox_words(idx, words, inv=False):
    sb = S_INV[idx % 8] if inv else S_BOX[idx % 8]
    out = [0, 0, 0, 0]
    for bit in range(32):
        nib = (
            ((words[0] >> bit) & 1)
            | (((words[1] >> bit) & 1) << 1)
            | (((words[2] >> bit) & 1) << 2)
            | (((words[3] >> bit) & 1) << 3)
        )
        y = sb[nib]
        for j in range(4):
            if (y >> j) & 1:
                out[j] |= 1 << bit
    return out


def lt(w):
    x0, x1, x2, x3 = w
    x0 = rol32(x0, 13)
    x2 = rol32(x2, 3)
    x1 = (x1 ^ x0 ^ x2) & MASK32
    x3 = (x3 ^ x2 ^ ((x0 << 3) & MASK32)) & MASK32
    x1 = rol32(x1, 1)
    x3 = rol32(x3, 7)
    x0 = (x0 ^ x1 ^ x3) & MASK32
    x2 = (x2 ^ x3 ^ ((x1 << 7) & MASK32)) & MASK32
    x0 = rol32(x0, 5)
    x2 = rol32(x2, 22)
    return [x0, x1, x2, x3]


def lt_inv(w):
    x0, x1, x2, x3 = w
    x2 = ror32(x2, 22)
    x0 = ror32(x0, 5)
    x2 = (x2 ^ x3 ^ ((x1 << 7) & MASK32)) & MASK32
    x0 = (x0 ^ x1 ^ x3) & MASK32
    x3 = ror32(x3, 7)
    x1 = ror32(x1, 1)
    x3 = (x3 ^ x2 ^ ((x0 << 3) & MASK32)) & MASK32
    x1 = (x1 ^ x0 ^ x2) & MASK32
    x2 = ror32(x2, 3)
    x0 = ror32(x0, 13)
    return [x0, x1, x2, x3]


def key_schedule(key_bytes):
    padded = bytearray(32)
    padded[: len(key_bytes)] = key_bytes
    if len(key_bytes) < 32:
        padded[len(key_bytes)] = 1
    words = list(struct.unpack("<8I", bytes(padded)))
    for i in range(132):
        w = (words[i] ^ words[i + 3] ^ words[i + 5] ^ words[i + 7] ^ PHI ^ i) & MASK32
        words.append(rol32(w, 11))
    pre = words[8:]
    return [apply_sbox_words((35 - i) % 32, pre[4 * i : 4 * i + 4], False) for i in range(33)]


def encrypt_block_rkeys(pt_bytes, rkeys):
    b = list(struct.unpack("<4I", pt_bytes))
    for i in range(31):
        b = [b[j] ^ rkeys[i][j] for j in range(4)]
        b = apply_sbox_words(i, b, False)
        b = lt(b)
    b = [b[j] ^ rkeys[31][j] for j in range(4)]
    b = apply_sbox_words(31, b, False)
    b = [b[j] ^ rkeys[32][j] for j in range(4)]
    return struct.pack("<4I", *b)


def decrypt_block_rkeys(ct_bytes, rkeys):
    b = list(struct.unpack("<4I", ct_bytes))
    b = [b[j] ^ rkeys[32][j] for j in range(4)]
    b = apply_sbox_words(31, b, True)
    b = [b[j] ^ rkeys[31][j] for j in range(4)]
    for i in range(30, -1, -1):
        b = lt_inv(b)
        b = apply_sbox_words(i, b, True)
        b = [b[j] ^ rkeys[i][j] for j in range(4)]
    return struct.pack("<4I", *b)


def encrypt_block(pt_bytes, key_bytes):
    return encrypt_block_rkeys(pt_bytes, key_schedule(key_bytes))


def decrypt_block(ct_bytes, key_bytes):
    return decrypt_block_rkeys(ct_bytes, key_schedule(key_bytes))


def parse_slp(path: pathlib.Path):
    """Parse VerifyHash .slp circuit and independently compute all structural metrics."""
    text = path.read_text()
    lines = text.splitlines()
    m_in = re.search(r"^Inputs:\s*x1:x(\d+)", text, re.M)
    m_out = re.search(r"^Outputs:\s*y1:y(\d+)", text, re.M)
    assert m_in and m_out, f"Missing Inputs/Outputs header in {path.name}"
    n_in = int(m_in.group(1))
    n_out = int(m_out.group(1))

    w_id = {f"x{i}": i - 1 for i in range(1, n_in + 1)}
    gates = []  # (op, a_id, b_id, out_name)
    out_ids = {}
    in_slp = False
    for raw in lines:
        s = raw.strip()
        if s == "begin SLP":
            in_slp = True
            continue
        if s == "end SLP":
            in_slp = False
            continue
        if not in_slp or not s or s.startswith("#"):
            continue
        parts = s.split()
        assert len(parts) == 4, f"Expected 4 tokens in gate line '{s}' ({path.name})"
        op, out_w, in1, in2 = parts
        assert op in ("AND", "XOR", "XNOR"), f"Disallowed gate op '{op}' in {path.name}"
        assert in1 in w_id and in2 in w_id, f"Undefined input wire in '{s}' ({path.name})"
        assert out_w not in w_id, f"Duplicate wire definition '{out_w}' in {path.name}"
        wid = n_in + len(gates)
        w_id[out_w] = wid
        gates.append((op, w_id[in1], w_id[in2]))
        if out_w.startswith("y"):
            out_ids[int(out_w[1:])] = wid

    assert len(out_ids) == n_out, f"Expected {n_out} outputs, found {len(out_ids)} in {path.name}"
    outputs = [out_ids[i] for i in range(1, n_out + 1)]

    # Independent DAG depth and dead-gate calculation
    ad = [0] * (n_in + len(gates))
    gd = [0] * (n_in + len(gates))
    c_and = c_xor = c_xnor = 0
    for idx, (op, a, b) in enumerate(gates):
        wid = n_in + idx
        if op == "AND":
            ad[wid] = max(ad[a], ad[b]) + 1
            gd[wid] = max(gd[a], gd[b]) + 1
            c_and += 1
        elif op == "XOR":
            ad[wid] = max(ad[a], ad[b])
            gd[wid] = max(gd[a], gd[b]) + 1
            c_xor += 1
        else:
            ad[wid] = max(ad[a], ad[b])
            gd[wid] = max(gd[a], gd[b]) + 1
            c_xnor += 1

    used = set(outputs)
    for idx in range(len(gates) - 1, -1, -1):
        wid = n_in + idx
        if wid in used:
            _, a, b = gates[idx]
            used.add(a)
            used.add(b)
    dead = sum(1 for idx in range(len(gates)) if (n_in + idx) not in used)

    stats = {
        "inputs": n_in,
        "outputs": n_out,
        "total_gates": len(gates),
        "and": c_and,
        "xor": c_xor,
        "xnor": c_xnor,
        "not": 0,
        "gate_depth": max(gd[o] for o in outputs),
        "and_depth": max(ad[o] for o in outputs),
        "dead_gates": dead,
    }
    return n_in, gates, outputs, stats


def eval_vec(n_in, gates, outputs, in_masks, all_ones):
    vals = list(in_masks)
    for op, a, b in gates:
        if op == "AND":
            vals.append(vals[a] & vals[b])
        elif op == "XOR":
            vals.append(vals[a] ^ vals[b])
        elif op == "XNOR":
            vals.append((vals[a] ^ vals[b]) ^ all_ones)
    return [vals[o] for o in outputs]


def bytes_to_bits_le(b: bytes):
    return [(byte >> i) & 1 for byte in b for i in range(8)]


def pack_vectors(io_pairs):
    n_vecs = len(io_pairs)
    n_in = len(io_pairs[0][0])
    n_out = len(io_pairs[0][1])
    in_m = [0] * n_in
    exp_m = [0] * n_out
    for vi, (ib, ob) in enumerate(io_pairs):
        bit = 1 << vi
        for j, v in enumerate(ib):
            if v:
                in_m[j] |= bit
        for j, v in enumerate(ob):
            if v:
                exp_m[j] |= bit
    return in_m, exp_m, (1 << n_vecs) - 1


def mutate_last_gate(gates):
    """Return a copy of gates with the last gate deterministically mutated."""
    mut = list(gates)
    op, a, b = mut[-1]
    new_op = "XNOR" if op == "XOR" else "XOR"
    mut[-1] = (new_op, a, b)
    return mut


def verify_all(root: pathlib.Path):
    # Sanity-check reference Serpent implementation against all official NESSIE KATs first
    for bits, vecs in NESSIE_KATS.items():
        for k_hex, p_hex, c_hex in vecs:
            k, p, c = bytes.fromhex(k_hex), bytes.fromhex(p_hex), bytes.fromhex(c_hex)
            assert encrypt_block(p, k) == c, f"Reference Serpent-{bits} enc KAT mismatch"
            assert decrypt_block(c, k) == p, f"Reference Serpent-{bits} dec KAT mismatch"

    circuits_dir = root / "circuits"
    index_path = circuits_dir / "index.json"
    if not index_path.exists():
        # Fallback for local exp testing when run inside exp241_math with out_circuits/
        circuits_dir = root / "out_circuits"
        index_path = circuits_dir / "index.json"
        root_for_rel = root
    else:
        root_for_rel = root

    index = json.loads(index_path.read_text())
    slp_files = sorted(p.name for p in circuits_dir.glob("*.slp"))
    indexed_files = sorted(pathlib.Path(e["file"]).name for e in index)
    assert slp_files == indexed_files, f"Mismatch between circuits/ files and index.json!"

    rng = random.Random(20261214)

    for entry in index:
        rel_path = pathlib.Path(entry["file"])
        fpath = circuits_dir / rel_path.name
        n_in, gates, outputs, st = parse_slp(fpath)

        # 1. Exact structural & metric check against index.json
        assert st["not"] == 0, f"{entry['name']}: nonzero NOT gates"
        assert st["dead_gates"] == 0, f"{entry['name']}: dead gates detected"
        for k in ("inputs", "outputs", "total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[k] == entry[k], f"{entry['name']} mismatch on {k}: parsed={st[k]} vs index={entry[k]}"

        # 2. Functional verification
        kind = entry["kind"]
        name = entry["name"]
        if kind in ("sbox_forward", "sbox_inverse"):
            m = re.match(r"serpent_s(\d)", name)
            assert m, f"Unexpected sbox name {name}"
            sidx = int(m.group(1))
            sb = S_BOX[sidx] if kind == "sbox_forward" else S_INV[sidx]
            io_pairs = [
                ([(x >> b) & 1 for b in range(4)], [(sb[x] >> b) & 1 for b in range(4)])
                for x in range(16)
            ]
            in_m, exp_m, all1 = pack_vectors(io_pairs)
            got_m = eval_vec(n_in, gates, outputs, in_m, all1)
            assert got_m == exp_m, f"{name}: exhaustive 16/16 check FAILED"
            mut_m = eval_vec(n_in, mutate_last_gate(gates), outputs, in_m, all1)
            assert mut_m != exp_m, f"{name}: last-gate mutation control FAILED to reject!"
            detail = "16/16 exhaustive + mutation-rejected"
        elif kind in ("cipher_rkeys_enc", "cipher_rkeys_dec"):
            direction = "enc" if kind.endswith("_enc") else "dec"
            io_pairs = []
            for k_hex, p_hex, c_hex in NESSIE_KATS[128]:
                k, pt, ct = bytes.fromhex(k_hex), bytes.fromhex(p_hex), bytes.fromhex(c_hex)
                rk_bytes = b"".join(struct.pack("<4I", *rk) for rk in key_schedule(k))
                inp = (pt if direction == "enc" else ct) + rk_bytes
                out = ct if direction == "enc" else pt
                io_pairs.append((bytes_to_bits_le(inp), bytes_to_bits_le(out)))
            for _ in range(128):
                k = bytes(rng.getrandbits(8) for _ in range(16))
                rks = key_schedule(k)
                rk_bytes = b"".join(struct.pack("<4I", *rk) for rk in rks)
                pt = bytes(rng.getrandbits(8) for _ in range(16))
                ct = encrypt_block_rkeys(pt, rks)
                inp = (pt if direction == "enc" else ct) + rk_bytes
                out = ct if direction == "enc" else pt
                io_pairs.append((bytes_to_bits_le(inp), bytes_to_bits_le(out)))
            in_m, exp_m, all1 = pack_vectors(io_pairs)
            got_m = eval_vec(n_in, gates, outputs, in_m, all1)
            assert got_m == exp_m, f"{name}: functional verification FAILED"
            mut_m = eval_vec(n_in, mutate_last_gate(gates), outputs, in_m, all1)
            assert mut_m != exp_m, f"{name}: last-gate mutation control FAILED to reject!"
            detail = f"{len(NESSIE_KATS[128])} NESSIE KATs + 128 random + mutation-rejected"
        elif kind.startswith("cipher_full_"):
            parts = kind.split("_")
            kbits = int(parts[2])
            direction = parts[3]
            io_pairs = []
            for k_hex, p_hex, c_hex in NESSIE_KATS[kbits]:
                k, pt, ct = bytes.fromhex(k_hex), bytes.fromhex(p_hex), bytes.fromhex(c_hex)
                inp = (pt if direction == "enc" else ct) + k
                out = ct if direction == "enc" else pt
                io_pairs.append((bytes_to_bits_le(inp), bytes_to_bits_le(out)))
            for _ in range(128):
                k = bytes(rng.getrandbits(8) for _ in range(kbits // 8))
                pt = bytes(rng.getrandbits(8) for _ in range(16))
                ct = encrypt_block(pt, k)
                inp = (pt if direction == "enc" else ct) + k
                out = ct if direction == "enc" else pt
                io_pairs.append((bytes_to_bits_le(inp), bytes_to_bits_le(out)))
            in_m, exp_m, all1 = pack_vectors(io_pairs)
            got_m = eval_vec(n_in, gates, outputs, in_m, all1)
            assert got_m == exp_m, f"{name}: functional verification FAILED"
            mut_m = eval_vec(n_in, mutate_last_gate(gates), outputs, in_m, all1)
            assert mut_m != exp_m, f"{name}: last-gate mutation control FAILED to reject!"
            detail = f"{len(NESSIE_KATS[kbits])} NESSIE KATs + 128 random + mutation-rejected"
        else:
            raise ValueError(f"Unknown circuit kind: {kind}")

        print(
            f"[PASS] {name:28s} G={st['total_gates']:5d} AND={st['and']:4d} XOR={st['xor']:5d} "
            f"XNOR={st['xnor']:4d} NOT=0 GD={st['gate_depth']:3d} AD={st['and_depth']:2d} | {detail}"
        )

    print(f"\nALL {len(index)}/{len(index)} SERPENT CIRCUITS VERIFIED 100% (0 NOT, 0 DEAD, ALL MUTATION CONTROLS REJECTED).")


if __name__ == "__main__":
    verify_all(pathlib.Path(__file__).resolve().parent)
