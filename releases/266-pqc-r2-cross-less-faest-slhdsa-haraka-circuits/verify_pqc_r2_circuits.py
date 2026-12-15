#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for NIST PQC Round-2 Signatures
(CROSS, LESS, FAEST v2) & FIPS 205 SLH-DSA / SPHINCS+ Haraka Boolean Circuits.

Checks every circuit in circuits/index.json for:
  1. Strict structural validity (2-input {AND, XOR} or 0-NOT {AND, XOR, XNOR},
     valid topological order, 0 dead gates, 0 unused inputs, exact filename &
     index.json metric match).
  2. Exhaustive functional equivalence for all small/medium gadgets (up to
     509^2 = 259,081 input pairs), official KATs (FAEST Rijndael-192/256,
     Haraka-256/512 v2), and >= 10,000 random/boundary vectors for wide circuits.
  3. Fail-closed last-gate mutation control on every circuit.
"""
import json
import pathlib
import random
import re
import sys
import time

BASE_DIR = pathlib.Path(__file__).resolve().parent
CIRC_DIR = BASE_DIR / "circuits"


# ==============================================================================
# Reference Specifications (Pure Python stdlib)
# ==============================================================================

def _gf256_mul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = ((a << 1) & 0xFF) ^ (0x1B if hi else 0)
        b >>= 1
    return p


def _gf256_inv(a):
    if a == 0:
        return 0
    r, x, e = 1, a, 254
    while e:
        if e & 1:
            r = _gf256_mul(r, x)
        x = _gf256_mul(x, x)
        e >>= 1
    return r


def _aes_sbox_val(x):
    s = _gf256_inv(x)
    r = s
    for k in range(1, 5):
        r ^= ((s << k) | (s >> (8 - k))) & 0xFF
    return r ^ 0x63


AES_SBOX = [_aes_sbox_val(i) for i in range(256)]
RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB, 0x4D]


def _xtime(v):
    return ((v << 1) & 0xFF) ^ (0x1B if (v & 0x80) else 0)


def _mix_column(col):
    a, b, c, d = col
    return [
        _xtime(a) ^ _xtime(b) ^ b ^ c ^ d,
        a ^ _xtime(b) ^ _xtime(c) ^ c ^ d,
        a ^ b ^ _xtime(c) ^ _xtime(d) ^ d,
        _xtime(a) ^ a ^ b ^ c ^ _xtime(d),
    ]


def rijndael_keyexp_ref(key_bytes, nk, nb, nr):
    total_words = nb * (nr + 1)
    words = [list(key_bytes[4 * w : 4 * w + 4]) for w in range(nk)]
    for k in range(nk, total_words):
        tmp = list(words[k - 1])
        if k % nk == 0:
            tmp = [AES_SBOX[tmp[1]], AES_SBOX[tmp[2]], AES_SBOX[tmp[3]], AES_SBOX[tmp[0]]]
            tmp[0] ^= RCON[(k // nk) - 1]
        elif nk > 6 and (k % nk) == 4:
            tmp = [AES_SBOX[b] for b in tmp]
        prev = words[k - nk]
        words.append([prev[j] ^ tmp[j] for j in range(4)])
    rks = []
    for r in range(nr + 1):
        rk = []
        for c in range(nb):
            rk.extend(words[r * nb + c])
        rks.append(bytes(rk))
    return rks


def rijndael_round_ref(state_bytes, rk_bytes, nb, final=False):
    shifts = (0, 1, 3, 4) if nb == 8 else (0, 1, 2, 3)
    sb = [AES_SBOX[b] for b in state_bytes]
    sr = [0] * (4 * nb)
    for c in range(nb):
        for r in range(4):
            sr[4 * c + r] = sb[4 * ((c + shifts[r]) % nb) + r]
    if not final:
        mc = []
        for c in range(nb):
            mc.extend(_mix_column(sr[4 * c : 4 * c + 4]))
        sr = mc
    return bytes(sr[i] ^ rk_bytes[i] for i in range(4 * nb))


def rijndael_encrypt_ref(pt_bytes, key_bytes, nk, nb, nr):
    rks = rijndael_keyexp_ref(key_bytes, nk, nb, nr)
    st = bytes(pt_bytes[i] ^ rks[0][i] for i in range(4 * nb))
    for r in range(1, nr):
        st = rijndael_round_ref(st, rks[r], nb, final=False)
    return rijndael_round_ref(st, rks[nr], nb, final=True)


HARAKA_RC_HEX = [
    (0x0684704c,0xe620c00a,0xb2c5fef0,0x75817b9d),
    (0x8b66b4e1,0x88f3a06b,0x640f6ba4,0x2f08f717),
    (0x3402de2d,0x53f28498,0xcf029d60,0x9f029114),
    (0x0ed6eae6,0x2e7b4f08,0xbbf3bcaf,0xfd5b4f79),
    (0xcbcfb0cb,0x4872448b,0x79eecd1c,0xbe397044),
    (0x7eeacdee,0x6e9032b7,0x8d5335ed,0x2b8a057b),
    (0x67c28f43,0x5e2e7cd0,0xe2412761,0xda4fef1b),
    (0x2924d9b0,0xafcacc07,0x675ffde2,0x1fc70b3b),
    (0xab4d63f1,0xe6867fe9,0xecdb8fca,0xb9d465ee),
    (0x1c30bf84,0xd4b7cd64,0x5b2a404f,0xad037e33),
    (0xb2cc0bb9,0x941723bf,0x69028b2e,0x8df69800),
    (0xfa0478a6,0xde6f5572,0x4aaa9ec8,0x5c9d2d8a),
    (0xdfb49f2b,0x6b772a12,0x0efa4f2e,0x29129fd4),
    (0x1ea10344,0xf449a236,0x32d611ae,0xbb6a12ee),
    (0xaf044988,0x4b050084,0x5f9600c9,0x9ca8eca6),
    (0x21025ed8,0x9d199c4f,0x78a2c7e3,0x27e593ec),
    (0xbf3aaaf8,0xa759c9b7,0xb9282ecd,0x82d40173),
    (0x6260700d,0x6186b017,0x37f2efd9,0x10307d6b),
    (0x5aca45c2,0x21300443,0x81c29153,0xf6fc9ac6),
    (0x9223973c,0x226b68bb,0x2caf92e8,0x36d1943a),
    (0xd3bf9238,0x225886eb,0x6cbab958,0xe51071b4),
    (0xdb863ce5,0xaef0c677,0x933dfddd,0x24e1128d),
    (0xbb606268,0xffeba09c,0x83e48de3,0xcb2212b1),
    (0x734bd3dc,0xe2e4d19c,0x2db91a4e,0xc72bf77d),
    (0x43bb47c3,0x61301b43,0x4b1415c4,0x2cb3924e),
    (0xdba775a8,0xe707eff6,0x03b231dd,0x16eb6899),
    (0x6df3614b,0x3c755977,0x8e5e2302,0x7eca472c),
    (0xcda75a17,0xd6de7d77,0x6d1be5b9,0xb88617f9),
    (0xec6b43f0,0x6ba8e9aa,0x9d6c069d,0xa946ee5d),
    (0xcb1e6950,0xf957332b,0xa2531159,0x3bf327c1),
    (0x2cee0c75,0x00da619c,0xe4ed0353,0x600ed0d9),
    (0xf0b1a5a1,0x96e90cab,0x80bbbabc,0x63a4a350),
    (0xae3db102,0x5e962988,0xab0dde30,0x938dca39),
    (0x17bb8f38,0xd554a40b,0x8814f3a8,0x2e75b442),
    (0x34bb8a5b,0x5f427fd7,0xaeb6b779,0x360a16f6),
    (0x26f65241,0xcbe55438,0x43ce5918,0xffbaafde),
    (0x4ce99a54,0xb9f3026a,0xa2ca9cf7,0x839ec978),
    (0xae51a51a,0x1bdff7be,0x40c06e28,0x22901235),
    (0xa0c1613c,0xba7ed22b,0xc173bc0f,0x48a659cf),
    (0x756acc03,0x02288288,0x4ad6bdfd,0xe9c59da1),
]
HARAKA_RC = [
    b"".join(w.to_bytes(4, "little") for w in (e0, e1, e2, e3))
    for (e3, e2, e1, e0) in HARAKA_RC_HEX
]


def _unpacklo32(a, b):
    return a[0:4] + b[0:4] + a[4:8] + b[4:8]


def _unpackhi32(a, b):
    return a[8:12] + b[8:12] + a[12:16] + b[12:16]


def haraka256_round0_ref(msg):
    s0, s1 = msg[0:16], msg[16:32]
    for j in range(2):
        s0 = rijndael_round_ref(s0, HARAKA_RC[2 * j], 4, final=False)
        s1 = rijndael_round_ref(s1, HARAKA_RC[2 * j + 1], 4, final=False)
    return _unpacklo32(s0, s1) + _unpackhi32(s0, s1)


def haraka256_ref(msg):
    s0, s1 = msg[0:16], msg[16:32]
    for r in range(5):
        for j in range(2):
            s0 = rijndael_round_ref(s0, HARAKA_RC[4 * r + 2 * j], 4, final=False)
            s1 = rijndael_round_ref(s1, HARAKA_RC[4 * r + 2 * j + 1], 4, final=False)
        s0, s1 = _unpacklo32(s0, s1), _unpackhi32(s0, s1)
    return bytes(x ^ y for x, y in zip(s0 + s1, msg))


def haraka512_ref(msg):
    s = [msg[16 * i : 16 * (i + 1)] for i in range(4)]
    for r in range(5):
        for j in range(2):
            for b in range(4):
                s[b] = rijndael_round_ref(s[b], HARAKA_RC[8 * r + 4 * j + b], 4, final=False)
        tmp = _unpacklo32(s[0], s[1])
        s[0] = _unpackhi32(s[0], s[1])
        s[1] = _unpacklo32(s[2], s[3])
        s[2] = _unpackhi32(s[2], s[3])
        s[3] = _unpacklo32(s[0], s[2])
        s[0] = _unpackhi32(s[0], s[2])
        s[2] = _unpackhi32(s[1], tmp)
        s[1] = _unpacklo32(s[1], tmp)
    ff = [bytes(x ^ y for x, y in zip(s[b], msg[16 * b : 16 * b + 16])) for b in range(4)]
    return ff[0][8:16] + ff[1][8:16] + ff[2][0:8] + ff[3][0:8]


# ==============================================================================
# SLP Parser, Structural Linter, and Fast Bitsliced Evaluator
# ==============================================================================

GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(AND|XOR|XNOR)\(([A-Za-z0-9_]+),\s*([A-Za-z0-9_]+)\)$")
IN_RE = re.compile(r"^#\s*Inputs\s*\((\d+)\):\s*(.+)$")
OUT_RE = re.compile(r"^#\s*Outputs\s*\((\d+)\):\s*(.+)$")


def parse_and_lint_slp(path, meta):
    txt = path.read_text()
    inputs = outputs = None
    gates = []
    for raw in txt.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            m = IN_RE.match(s)
            if m:
                inputs = [x.strip() for x in m.group(2).split(",")]
                assert len(inputs) == int(m.group(1))
            m = OUT_RE.match(s)
            if m:
                outputs = [x.strip() for x in m.group(2).split(",")]
                assert len(outputs) == int(m.group(1))
            continue
        m = GATE_RE.match(s)
        assert m, f"Invalid gate syntax in {path.name}: {s}"
        dst, op, a, b = m.groups()
        gates.append((dst, op, a, b))

    assert inputs is not None and outputs is not None
    # Index wires and check strict topological order
    widx = {name: i for i, name in enumerate(inputs)}
    n_in = len(inputs)
    compiled = []
    gd = [0] * (n_in + len(gates))
    ad = [0] * (n_in + len(gates))
    n_and = n_xor = n_xnor = 0

    for gi, (dst, op, a, b) in enumerate(gates):
        assert dst not in widx, f"Duplicate wire {dst} in {path.name}"
        assert a in widx and b in widx, f"Undefined wire in {path.name}: {dst} = {op}({a}, {b})"
        ia, ib = widx[a], widx[b]
        u = n_in + gi
        widx[dst] = u
        compiled.append((op, ia, ib))
        gd[u] = max(gd[ia], gd[ib]) + 1
        if op == "AND":
            n_and += 1
            ad[u] = max(ad[ia], ad[ib]) + 1
        elif op == "XOR":
            n_xor += 1
            ad[u] = max(ad[ia], ad[ib])
        elif op == "XNOR":
            n_xnor += 1
            ad[u] = max(ad[ia], ad[ib])

    out_idx = [widx[o] for o in outputs]

    # Dead gate & unused input check
    used = set()
    stack = list(out_idx)
    while stack:
        u = stack.pop()
        if u in used:
            continue
        used.add(u)
        if u >= n_in:
            _, ia, ib = compiled[u - n_in]
            stack.append(ia)
            stack.append(ib)
    dead_gates = [i for i in range(n_in, n_in + len(gates)) if i not in used]
    unused_in = [inputs[i] for i in range(n_in) if i not in used]
    assert not dead_gates, f"{path.name}: {len(dead_gates)} dead gates"
    assert not unused_in, f"{path.name}: unused inputs {unused_in}"

    max_ad = max(ad[o] for o in out_idx)
    max_gd = max(gd[o] for o in out_idx)
    n_gates = len(gates)

    # Check exact agreement with index.json & filename
    assert meta["inputs"] == n_in
    assert meta["outputs"] == len(out_idx)
    assert meta["gates"] == n_gates
    assert meta["and"] == n_and
    assert meta["xor"] == n_xor
    assert meta["xnor"] == n_xnor
    assert meta["not"] == 0
    assert meta["and_depth"] == max_ad
    assert meta["gate_depth"] == max_gd
    expected_file = f"{meta['name']}_a{n_and}_ad{max_ad}_g{n_gates}_gd{max_gd}.slp"
    assert path.name == expected_file and meta["file"] == expected_file
    if meta["basis"] == "{AND, XOR}":
        assert n_xnor == 0

    return n_in, out_idx, compiled


def eval_bitsliced(n_in, out_idx, compiled, in_words, mask, mutate_last=False):
    vals = list(in_words) + [0] * len(compiled)
    last_i = len(compiled) - 1
    for i, (op, a, b) in enumerate(compiled):
        va, vb = vals[a], vals[b]
        if mutate_last and i == last_i:
            op = "XOR" if op in ("AND", "XNOR") else "AND"
        if op == "AND":
            vals[n_in + i] = va & vb
        elif op == "XOR":
            vals[n_in + i] = va ^ vb
        elif op == "XNOR":
            vals[n_in + i] = (va ^ vb) ^ mask
    return [vals[o] for o in out_idx]


def pack_vectors(in_vecs, n_in):
    """Pack list of bit-lists (or ints) into n_in big-integer bitplanes."""
    words = [0] * n_in
    for k, v in enumerate(in_vecs):
        bit = 1 << k
        for i in range(n_in):
            if (v >> i) & 1:
                words[i] |= bit
    return words, (1 << len(in_vecs)) - 1


def check_batch(n_in, out_idx, compiled, in_ints, exp_ints, chunk=2048):
    n = len(in_ints)
    n_out = len(out_idx)
    for start in range(0, n, chunk):
        end = min(n, start + chunk)
        in_sl = in_ints[start:end]
        ex_sl = exp_ints[start:end]
        words, mask = pack_vectors(in_sl, n_in)
        out_w = eval_bitsliced(n_in, out_idx, compiled, words, mask, mutate_last=False)
        exp_w, _ = pack_vectors(ex_sl, n_out)
        if out_w != exp_w:
            for j in range(end - start):
                got = sum(((out_w[b] >> j) & 1) << b for b in range(n_out))
                if got != ex_sl[j]:
                    raise AssertionError(f"Mismatch at vec {start+j}: in={hex(in_sl[j])} got={hex(got)} exp={hex(ex_sl[j])}")
    # Fail-closed last-gate mutation control on a strided sample covering the full domain
    step = max(1, n // 256)
    mut_in = in_ints[::step][:256]
    mut_ex = exp_ints[::step][:256]
    words, mask = pack_vectors(mut_in, n_in)
    mut_w = eval_bitsliced(n_in, out_idx, compiled, words, mask, mutate_last=True)
    exp_w, _ = pack_vectors(mut_ex, n_out)
    assert mut_w != exp_w, "FAIL-CLOSED MUTATION CONTROL FAILED: mutating last gate was undetected!"


def bytes_to_int(b):
    return int.from_bytes(b, "little")


# ==============================================================================
# Per-Circuit Test Vector Suites
# ==============================================================================

def verify_circuit(meta):
    path = CIRC_DIR / meta["file"]
    n_in, out_idx, compiled = parse_and_lint_slp(path, meta)
    name = meta["name"]
    rng = random.Random(20261214 ^ hash(name) & 0xFFFFFFFF)

    # Pure {AND, XOR} f(0) == 0 check
    if meta["basis"] == "{AND, XOR}":
        z_out = eval_bitsliced(n_in, out_idx, compiled, [0] * n_in, 1)
        assert all(v == 0 for v in z_out), f"{name}: f(0) != 0"

    if name == "cross_z7_add_minand":
        ins = [a | (b << 3) for a in range(7) for b in range(7)]
        exps = [(a + b) % 7 for a in range(7) for b in range(7)]
        mode = "exhaustive (49)"
    elif name == "cross_z7_sub_minand":
        ins = [a | (b << 3) for a in range(7) for b in range(7)]
        exps = [(a - b) % 7 for a in range(7) for b in range(7)]
        mode = "exhaustive (49)"
    elif name == "cross_rsdp_restr_to_val":
        ins = list(range(7))
        exps = [pow(2, x, 127) for x in range(7)]
        mode = "exhaustive (7)"
    elif name.startswith("cross_f127_add_"):
        ins = [a | (b << 7) for a in range(127) for b in range(127)]
        exps = [(a + b) % 127 for a in range(127) for b in range(127)]
        mode = "exhaustive (16,129)"
    elif name.startswith("cross_f127_sub_"):
        ins = [a | (b << 7) for a in range(127) for b in range(127)]
        exps = [(a - b) % 127 for a in range(127) for b in range(127)]
        mode = "exhaustive (16,129)"
    elif name == "cross_f127_neg":
        ins = list(range(127))
        exps = [(-x) % 127 for x in range(127)]
        mode = "exhaustive (127)"
    elif name.startswith("cross_f127_sq_"):
        ins = list(range(127))
        exps = [(x * x) % 127 for x in range(127)]
        mode = "exhaustive (127)"
    elif name.startswith("cross_f127_mul_"):
        ins = [a | (b << 7) for a in range(127) for b in range(127)]
        exps = [(a * b) % 127 for a in range(127) for b in range(127)]
        mode = "exhaustive (16,129)"
    elif name.startswith("cross_f509_add_"):
        ins = [a | (b << 9) for a in range(509) for b in range(509)]
        exps = [(a + b) % 509 for a in range(509) for b in range(509)]
        mode = "exhaustive (259,081)"
    elif name.startswith("cross_f509_sub_"):
        ins = [a | (b << 9) for a in range(509) for b in range(509)]
        exps = [(a - b) % 509 for a in range(509) for b in range(509)]
        mode = "exhaustive (259,081)"
    elif name == "cross_f509_neg":
        ins = list(range(509))
        exps = [(-x) % 509 for x in range(509)]
        mode = "exhaustive (509)"
    elif name == "cross_f509_sq":
        ins = list(range(509))
        exps = [(x * x) % 509 for x in range(509)]
        mode = "exhaustive (509)"
    elif name == "cross_f509_mul":
        ins = [a | (b << 9) for a in range(509) for b in range(509)]
        exps = [(a * b) % 509 for a in range(509) for b in range(509)]
        mode = "exhaustive (259,081)"
    elif name == "cross_f509_mac":
        triples = [(0, 0, 0), (508, 508, 508), (1, 508, 508), (508, 1, 1), (0, 255, 2)]
        triples += [(rng.randrange(509), rng.randrange(509), rng.randrange(509)) for _ in range(16384)]
        ins = [c | (a << 9) | (b << 18) for c, a, b in triples]
        exps = [(c + a * b) % 509 for c, a, b in triples]
        mode = f"corner + random ({len(ins)})"
    elif name == "cross_f509_is_nonzero":
        ins = list(range(509))
        exps = [1 if x != 0 else 0 for x in range(509)]
        mode = "exhaustive (509)"
    elif name.startswith("cross_rsdpg_restr_to_val_"):
        ins = list(range(127))
        exps = [pow(16, x, 509) for x in range(127)]
        mode = "exhaustive (127)"
    elif name == "less_gf127_inv":
        ins = list(range(127))
        exps = [0] + [pow(x, 125, 127) for x in range(1, 127)]
        mode = "exhaustive (127)"
    elif name == "less_gf127_is_nonzero":
        ins = list(range(127))
        exps = [1 if x != 0 else 0 for x in range(127)]
        mode = "exhaustive (127)"
    elif name == "less_gf127_cmov":
        ins = [s | (a << 1) | (b << 8) for s in (0, 1) for a in range(127) for b in range(127)]
        exps = [a if s else b for s in (0, 1) for a in range(127) for b in range(127)]
        mode = "exhaustive (32,258)"
    elif name == "less_gf127_cswap":
        ins = [s | (a << 1) | (b << 8) for s in (0, 1) for a in range(127) for b in range(127)]
        exps = [(b | (a << 7)) if s else (a | (b << 7)) for s in (0, 1) for a in range(127) for b in range(127)]
        mode = "exhaustive (32,258)"
    elif name == "less_gf127_mac":
        triples = [(0, 0, 0), (126, 126, 126), (1, 126, 126), (126, 1, 1), (0, 64, 2)]
        triples += [(rng.randrange(127), rng.randrange(127), rng.randrange(127)) for _ in range(16384)]
        ins = [c | (a << 7) | (b << 14) for c, a, b in triples]
        exps = [(c + a * b) % 127 for c, a, b in triples]
        mode = f"corner + random ({len(ins)})"
    elif name == "less_gf127_rref_scale":
        inv127 = [0] + [pow(x, 125, 127) for x in range(1, 127)]
        ins = [p | (a << 7) for p in range(127) for a in range(127)]
        exps = [(a * inv127[p]) % 127 for p in range(127) for a in range(127)]
        mode = "exhaustive (16,129)"
    elif name.startswith("faest_rijndael192_round_"):
        ins, exps = [], []
        for k in range(10000):
            sb = bytes(rng.getrandbits(8) for _ in range(24)) if k > 0 else bytes(24)
            rk = bytes(rng.getrandbits(8) for _ in range(24)) if k > 0 else bytes(24)
            ins.append(bytes_to_int(sb + rk))
            exps.append(bytes_to_int(rijndael_round_ref(sb, rk, 6, final=False)))
        mode = "10,000 random"
    elif name.startswith("faest_rijndael256_round_"):
        ins, exps = [], []
        for k in range(10000):
            sb = bytes(rng.getrandbits(8) for _ in range(32)) if k > 0 else bytes(32)
            rk = bytes(rng.getrandbits(8) for _ in range(32)) if k > 0 else bytes(32)
            ins.append(bytes_to_int(sb + rk))
            exps.append(bytes_to_int(rijndael_round_ref(sb, rk, 8, final=False)))
        mode = "10,000 random"
    elif name == "faest_rijndael192_keyexp":
        kat_key = bytes([0x80] + [0] * 23)
        keys = [kat_key, bytes(24)] + [bytes(rng.getrandbits(8) for _ in range(24)) for _ in range(2048)]
        ins = [bytes_to_int(k) for k in keys]
        exps = [bytes_to_int(b"".join(rijndael_keyexp_ref(k, 6, 6, 12)[1:])) for k in keys]
        mode = f"FAEST KAT + {len(ins)-1} random"
    elif name == "faest_rijndael256_keyexp":
        kat_key = bytes([0x80] + [0] * 31)
        keys = [kat_key, bytes(32)] + [bytes(rng.getrandbits(8) for _ in range(32)) for _ in range(2048)]
        ins = [bytes_to_int(k) for k in keys]
        exps = [bytes_to_int(b"".join(rijndael_keyexp_ref(k, 8, 8, 14)[1:])) for k in keys]
        mode = f"FAEST KAT + {len(ins)-1} random"
    elif name == "faest_em192_owf":
        # Official FAEST Rijndael-192 KAT: pt=0, key=0x80 0x00.. -> ct=564d36... (EM feed-forward ^ pt = ct since pt=0!)
        kat_pt = bytes(24)
        kat_key = bytes([0x80] + [0] * 23)
        kat_ct = bytes.fromhex("564d36fdeb8bf7e275f010b2f5ee69cfeae67ea0e37e3209")
        assert rijndael_encrypt_ref(kat_pt, kat_key, 6, 6, 12) == kat_ct
        pairs = [(kat_pt, kat_key)]
        pairs += [(bytes(rng.getrandbits(8) for _ in range(24)), bytes(rng.getrandbits(8) for _ in range(24))) for _ in range(2048)]
        ins = [bytes_to_int(pt + k) for pt, k in pairs]
        exps = [bytes_to_int(bytes(a ^ b for a, b in zip(rijndael_encrypt_ref(pt, k, 6, 6, 12), pt))) for pt, k in pairs]
        mode = f"Official FAEST Rijndael-192 KAT + {len(ins)-1} random"
    elif name == "faest_em256_owf":
        kat_pt = bytes(32)
        kat_key = bytes([0x80] + [0] * 31)
        kat_ct = bytes.fromhex("e62abce069837b65309be4eda2c0e149fe56c07b7082d3287f592c4a4927a277")
        assert rijndael_encrypt_ref(kat_pt, kat_key, 8, 8, 14) == kat_ct
        pairs = [(kat_pt, kat_key)]
        pairs += [(bytes(rng.getrandbits(8) for _ in range(32)), bytes(rng.getrandbits(8) for _ in range(32))) for _ in range(2048)]
        ins = [bytes_to_int(pt + k) for pt, k in pairs]
        exps = [bytes_to_int(bytes(a ^ b for a, b in zip(rijndael_encrypt_ref(pt, k, 8, 8, 14), pt))) for pt, k in pairs]
        mode = f"Official FAEST Rijndael-256 KAT + {len(ins)-1} random"
    elif name.startswith("slhdsa_wots_"):
        is_csum = "_csum_" in name
        sec = int(name.split("_")[-1])
        L = {128: 32, 192: 48, 256: 64}[sec]
        ins, exps = [], []
        # Corners: all 0, all 15, single nibbles, + 10,000 random
        nib_vecs = [[0] * L, [15] * L, [1] + [0] * (L - 1), [15] + [0] * (L - 1)]
        nib_vecs += [[rng.randrange(16) for _ in range(L)] for _ in range(10000)]
        for nv in nib_vecs:
            val = 0
            for i, d in enumerate(nv):
                val |= d << (4 * i)
            ins.append(val)
            exps.append(sum((15 - d) if is_csum else d for d in nv))
        mode = f"corners + 10,000 random"
    elif name == "haraka256_round0":
        msgs = [bytes(range(32)), bytes(32)] + [bytes(rng.getrandbits(8) for _ in range(32)) for _ in range(2048)]
        ins = [bytes_to_int(m) for m in msgs]
        exps = [bytes_to_int(haraka256_round0_ref(m)) for m in msgs]
        mode = f"KAT input + {len(ins)-1} random"
    elif name == "haraka256_full":
        kat_in = bytes(range(32))
        kat_out = bytes.fromhex("8027ccb87949774b78d0545fb72bf70c695c2a0923cbd47bba1159efbf2b2c1c")
        assert haraka256_ref(kat_in) == kat_out
        msgs = [kat_in, bytes(32)] + [bytes(rng.getrandbits(8) for _ in range(32)) for _ in range(2048)]
        ins = [bytes_to_int(m) for m in msgs]
        exps = [bytes_to_int(haraka256_ref(m)) for m in msgs]
        mode = f"Official Haraka-256 v2 KAT + {len(ins)-1} random"
    elif name == "haraka512_full":
        kat_in = bytes(range(64))
        kat_out = bytes.fromhex("be7f723b4e80a99813b292287f306f625a6d57331cae5f34dd9277b0945be2aa")
        assert haraka512_ref(kat_in) == kat_out
        msgs = [kat_in, bytes(64)] + [bytes(rng.getrandbits(8) for _ in range(64)) for _ in range(2048)]
        ins = [bytes_to_int(m) for m in msgs]
        exps = [bytes_to_int(haraka512_ref(m)) for m in msgs]
        mode = f"Official Haraka-512 v2 KAT + {len(ins)-1} random"
    else:
        raise ValueError(f"Unknown circuit {name}")

    check_batch(n_in, out_idx, compiled, ins, exps)
    return mode


def main():
    t0 = time.time()
    idx = json.loads((CIRC_DIR / "index.json").read_text())
    circuits = idx["circuits"]
    assert idx["total_circuits"] == len(circuits)
    print(f"Verifying {len(circuits)} circuits in {CIRC_DIR} ...")
    for c in circuits:
        mode = verify_circuit(c)
        print(
            f"  [PASS] {c['file']:54s} | A={c['and']:5d} AD={c['and_depth']:3d} "
            f"G={c['gates']:6d} GD={c['gate_depth']:3d} XNOR={c['xnor']:5d} | {mode} + mut-fail"
        )
    dt = time.time() - t0
    print(f"\nALL {len(circuits)} CIRCUITS VERIFIED 100% PASS (0 NOT, 0 dead gates, 0 unused inputs, all mutation controls caught) in {dt:.2f}s.")


if __name__ == "__main__":
    main()
