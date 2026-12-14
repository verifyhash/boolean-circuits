#!/usr/bin/env python3
"""
Standalone Zero-Dependency Verifier for FAEST v2 (Rijndael-192/256 & FAEST-EM-128/192/256)
and SPHINCS+ Haraka-256/512 Low-AND, Zero-NOT Boolean Circuits.

Independently verifies every circuit in circuits/index.json:
  1. Algebraic derivation of the FIPS-197 AES S-box over GF(2^8) = GF(2)[x]/(x^8+x^4+x^3+x+1).
  2. Exact structural parsing of every .slp file: inputs, outputs, total gates, AND/XOR/XNOR/NOT
     counts, gate depth (GD), AND depth (AD), 0 NOT gates, and 0 dead gates vs circuits/index.json.
  3. Exact functional equivalence on official FAEST v2 (faest-sign/faest-ref) and Haraka v2
     (Koelbl et al., ToSC 2016) Known-Answer Tests (KATs) plus 128 deterministic random vectors
     (plus all 32 unit basis vectors + 128 random vectors for the 2-row Half-MixColumns block).
  4. Fail-closed mutation control: mutating the final gate of every circuit must trigger mismatch.
"""

import json
import pathlib
import random
import sys
import time

BASE_DIR = pathlib.Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Independent algebraic reference implementations
# ---------------------------------------------------------------------------
def gf256_mul(a: int, b: int) -> int:
    res = 0
    for _ in range(8):
        if b & 1:
            res ^= a
        hi = a & 0x80
        a = (a << 1) & 0xff
        if hi:
            a ^= 0x1b
        b >>= 1
    return res


def gf256_inv(a: int) -> int:
    if a == 0:
        return 0
    # a^254 in GF(2^8)
    res = 1
    base = a
    exp = 254
    while exp:
        if exp & 1:
            res = gf256_mul(res, base)
        base = gf256_mul(base, base)
        exp >>= 1
    return res


def derive_fips_sbox() -> list[int]:
    sbox = []
    for x in range(256):
        inv = gf256_inv(x)
        if x != 0:
            assert gf256_mul(x, inv) == 1
        y = inv
        for r in (1, 2, 3, 4):
            y ^= ((inv << r) | (inv >> (8 - r))) & 0xff
        sbox.append(y ^ 0x63)
    assert len(set(sbox)) == 256
    assert sbox[0x00] == 0x63 and sbox[0x01] == 0x7c and sbox[0x53] == 0xed and sbox[0xff] == 0x16
    return sbox


FIPS_SBOX = derive_fips_sbox()
RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36, 0x6c, 0xd8, 0xab, 0x4d]

HARAKA_RC = [
    0x0684704ce620c00ab2c5fef075817b9d, 0x8b66b4e188f3a06b640f6ba42f08f717,
    0x3402de2d53f28498cf029d609f029114, 0x0ed6eae62e7b4f08bbf3bcaffd5b4f79,
    0xcbcfb0cb4872448b79eecd1cbe397044, 0x7eeacdee6e9032b78d5335ed2b8a057b,
    0x67c28f435e2e7cd0e2412761da4fef1b, 0x2924d9b0afcacc07675ffde21fc70b3b,
    0xab4d63f1e6867fe9ecdb8fcab9d465ee, 0x1c30bf84d4b7cd645b2a404fad037e33,
    0xb2cc0bb9941723bf69028b2e8df69800, 0xfa0478a6de6f55724aaa9ec85c9d2d8a,
    0xdfb49f2b6b772a120efa4f2e29129fd4, 0x1ea10344f449a23632d611aebb6a12ee,
    0xaf0449884b0500845f9600c99ca8eca6, 0x21025ed89d199c4f78a2c7e327e593ec,
    0xbf3aaaf8a759c9b7b9282ecd82d40173, 0x6260700d6186b01737f2efd910307d6b,
    0x5aca45c22130044381c29153f6fc9ac6, 0x9223973c226b68bb2caf92e836d1943a,
    0xd3bf9238225886eb6cbab958e51071b4, 0xdb863ce5aef0c677933dfddd24e1128d,
    0xbb606268ffeba09c83e48de3cb2212b1, 0x734bd3dce2e4d19c2db91a4ec72bf77d,
    0x43bb47c361301b434b1415c42cb3924e, 0xdba775a8e707eff603b231dd16eb6899,
    0x6df3614b3c7559778e5e23027eca472c, 0xcda75a17d6de7d776d1be5b9b88617f9,
    0xec6b43f06ba8e9aa9d6c069da946ee5d, 0xcb1e6950f957332ba25311593bf327c1,
    0x2cee0c7500da619ce4ed0353600ed0d9, 0xf0b1a5a196e90cab80bbbabc63a4a350,
    0xae3db1025e962988ab0dde30938dca39, 0x17bb8f38d554a40b8814f3a82e75b442,
    0x34bb8a5b5f427fd7aeb6b779360a16f6, 0x26f65241cbe5543843ce5918ffbaafde,
    0x4ce99a54b9f3026aa2ca9cf7839ec978, 0xae51a51a1bdff7be40c06e2822901235,
    0xa0c1613cba7ed22bc173bc0f48a659cf, 0x756acc03022882884ad6bdfde9c59da1,
]
HARAKA_RC_BYTES = [rc.to_bytes(16, "little") for rc in HARAKA_RC]


def xtime(x: int) -> int:
    return ((x << 1) ^ (0x1b if x & 0x80 else 0)) & 0xff


def ref_shift_rows(st: list[int], nb: int) -> list[int]:
    shifts = (0, 1, 3, 4) if nb == 8 else (0, 1, 2, 3)
    out = [0] * (4 * nb)
    for c in range(nb):
        for r in range(4):
            out[4 * c + r] = st[4 * ((c + shifts[r]) % nb) + r]
    return out


def ref_mix_cols(st: list[int], nb: int) -> list[int]:
    out = [0] * (4 * nb)
    for c in range(nb):
        a, b, cc, d = st[4 * c : 4 * c + 4]
        s = a ^ b ^ cc ^ d
        out[4 * c]     = a ^ s ^ xtime(a ^ b)
        out[4 * c + 1] = b ^ s ^ xtime(b ^ cc)
        out[4 * c + 2] = cc ^ s ^ xtime(cc ^ d)
        out[4 * c + 3] = d ^ s ^ xtime(d ^ a)
    return out


def ref_expand_key(key: bytes, nb: int, nr: int) -> list[bytes]:
    nk = len(key) // 4
    w = [list(key[4 * i : 4 * i + 4]) for i in range(nk)]
    for k in range(nk, nb * (nr + 1)):
        tmp = list(w[k - 1])
        if k % nk == 0:
            tmp = [FIPS_SBOX[tmp[1]] ^ RCON[k // nk - 1], FIPS_SBOX[tmp[2]], FIPS_SBOX[tmp[3]], FIPS_SBOX[tmp[0]]]
        elif nk > 6 and k % nk == 4:
            tmp = [FIPS_SBOX[b] for b in tmp]
        w.append([w[k - nk][i] ^ tmp[i] for i in range(4)])
    rks = []
    for r in range(nr + 1):
        rk = []
        for c in range(nb):
            rk.extend(w[r * nb + c])
        rks.append(bytes(rk))
    return rks


def ref_rijndael_with_rks(pt: bytes, rks: list[bytes], nb: int, nr: int) -> bytes:
    st = [pt[i] ^ rks[0][i] for i in range(4 * nb)]
    for r in range(1, nr):
        st = [FIPS_SBOX[b] for b in st]
        st = ref_shift_rows(st, nb)
        st = ref_mix_cols(st, nb)
        st = [st[i] ^ rks[r][i] for i in range(4 * nb)]
    st = [FIPS_SBOX[b] for b in st]
    st = ref_shift_rows(st, nb)
    st = [st[i] ^ rks[nr][i] for i in range(4 * nb)]
    return bytes(st)


def ref_rijndael_enc(key: bytes, pt: bytes, nb: int, nr: int) -> bytes:
    return ref_rijndael_with_rks(pt, ref_expand_key(key, nb, nr), nb, nr)


def ref_faest_em(k: bytes, rks: list[bytes], nb: int, nr: int) -> bytes:
    c = ref_rijndael_with_rks(k, rks, nb, nr)
    return bytes(c[i] ^ k[i] for i in range(4 * nb))


def ref_haraka256(msg: bytes) -> bytes:
    s = [list(msg[0:16]), list(msg[16:32])]
    for t in range(5):
        for m in range(2):
            for i in range(2):
                st = [FIPS_SBOX[b] for b in s[i]]
                st = ref_shift_rows(st, 4)
                st = ref_mix_cols(st, 4)
                rc = HARAKA_RC_BYTES[4 * t + 2 * m + i]
                s[i] = [st[j] ^ rc[j] for j in range(16)]
        s = [
            s[0][0:4] + s[1][0:4] + s[0][4:8] + s[1][4:8],
            s[0][8:12] + s[1][8:12] + s[0][12:16] + s[1][12:16],
        ]
    return bytes([s[0][i] ^ msg[i] for i in range(16)] + [s[1][i] ^ msg[16 + i] for i in range(16)])


def ref_haraka512(msg: bytes) -> bytes:
    s = [list(msg[16 * i : 16 * (i + 1)]) for i in range(4)]
    for t in range(5):
        for m in range(2):
            for i in range(4):
                st = [FIPS_SBOX[b] for b in s[i]]
                st = ref_shift_rows(st, 4)
                st = ref_mix_cols(st, 4)
                rc = HARAKA_RC_BYTES[8 * t + 4 * m + i]
                s[i] = [st[j] ^ rc[j] for j in range(16)]
        s = [
            s[0][12:16] + s[2][12:16] + s[1][12:16] + s[3][12:16],
            s[2][0:4]   + s[0][0:4]   + s[3][0:4]   + s[1][0:4],
            s[2][4:8]   + s[0][4:8]   + s[3][4:8]   + s[1][4:8],
            s[0][8:12]  + s[2][8:12]  + s[1][8:12]  + s[3][8:12],
        ]
    s = [[s[i][j] ^ msg[16 * i + j] for j in range(16)] for i in range(4)]
    return bytes(s[0][8:16] + s[1][8:16] + s[2][0:8] + s[3][0:8])


# ---------------------------------------------------------------------------
# Independent SLP Parser, Structural Analyzer, and Bit-Sliced Evaluator
# ---------------------------------------------------------------------------
def parse_slp(path: pathlib.Path):
    n_in = None
    n_out = None
    declared_gates = None
    wire_id = {}
    gates = []  # (op, a_id, b_id)

    for raw in path.read_text().splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        head = toks[0]
        if head == "INPUTS":
            n_in = int(toks[1])
            for i in range(n_in):
                wire_id[f"x{i}"] = i
        elif head == "OUTPUTS":
            n_out = int(toks[1])
        elif head == "GATES":
            declared_gates = int(toks[1])
        elif head in ("AND", "XOR", "XNOR", "NOT"):
            assert n_in is not None, f"Gate before INPUTS in {path.name}"
            if head == "NOT":
                _, out_name, a_name = toks
                assert out_name not in wire_id, f"Duplicate wire {out_name}"
                wid = n_in + len(gates)
                wire_id[out_name] = wid
                gates.append(("NOT", wire_id[a_name], -1))
            else:
                _, out_name, a_name, b_name = toks
                assert out_name not in wire_id, f"Duplicate wire {out_name}"
                wid = n_in + len(gates)
                wire_id[out_name] = wid
                gates.append((head, wire_id[a_name], wire_id[b_name]))
        else:
            raise ValueError(f"Unknown line in {path.name}: {s}")

    assert n_in is not None and n_out is not None and declared_gates is not None
    assert len(gates) == declared_gates, f"Gate count mismatch in {path.name}"
    out_wires = [wire_id[f"y{i}"] for i in range(n_out)]

    # Structural metrics & dead-gate analysis
    n_g = len(gates)
    live = [False] * (n_in + n_g)
    for w in out_wires:
        live[w] = True
    for idx in range(n_g - 1, -1, -1):
        w = n_in + idx
        if live[w]:
            op, a, b = gates[idx]
            live[a] = True
            if b >= 0:
                live[b] = True
    dead = sum(1 for idx in range(n_g) if not live[n_in + idx])

    gd = [0] * (n_in + n_g)
    ad = [0] * (n_in + n_g)
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0, "NOT": 0}
    for idx, (op, a, b) in enumerate(gates):
        w = n_in + idx
        cnt[op] += 1
        if op == "NOT":
            gd[w] = gd[a] + 1
            ad[w] = ad[a]
        else:
            gd[w] = (gd[a] if gd[a] >= gd[b] else gd[b]) + 1
            ad[w] = (ad[a] if ad[a] >= ad[b] else ad[b]) + (1 if op == "AND" else 0)

    metrics = {
        "inputs": n_in,
        "outputs": n_out,
        "total_gates": n_g,
        "and": cnt["AND"],
        "xor": cnt["XOR"],
        "xnor": cnt["XNOR"],
        "not": cnt["NOT"],
        "gate_depth": max(gd[w] for w in out_wires),
        "and_depth": max(ad[w] for w in out_wires),
        "dead_gates": dead,
    }
    return n_in, gates, out_wires, metrics


def eval_bitsliced(n_in: int, gates, out_wires: list[int], in_vecs: list[list[int]], mutate_last: bool = False):
    n_vec = len(in_vecs)
    all_ones = (1 << n_vec) - 1
    wires = [0] * (n_in + len(gates))
    for i in range(n_in):
        acc = 0
        for v in range(n_vec):
            if in_vecs[v][i]:
                acc |= (1 << v)
        wires[i] = acc

    last_idx = len(gates) - 1
    for idx, (op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        va = wires[a]
        vb = wires[b] if b >= 0 else 0
        if op == "XOR":
            wires[n_in + idx] = va ^ vb
        elif op == "XNOR":
            wires[n_in + idx] = (va ^ vb) ^ all_ones
        elif op == "AND":
            wires[n_in + idx] = va & vb
        elif op == "NOT":
            wires[n_in + idx] = va ^ all_ones
        else:
            raise ValueError(op)

    return [[(wires[w] >> v) & 1 for w in out_wires] for v in range(n_vec)]


def bytes_to_bits(bs: bytes) -> list[int]:
    out = []
    for b in bs:
        for i in range(8):
            out.append((b >> i) & 1)
    return out


def build_test_suites():
    rng = random.Random(0x5EED2026)

    def em_suite(nb, nr, kat_list):
        suite = []
        for pk_in_hex, k_hex, y_hex in kat_list:
            pk_in, k, y_exp = bytes.fromhex(pk_in_hex), bytes.fromhex(k_hex), bytes.fromhex(y_hex)
            rks = ref_expand_key(pk_in, nb, nr)
            assert ref_faest_em(k, rks, nb, nr) == y_exp
            suite.append((bytes_to_bits(k + b"".join(rks)), bytes_to_bits(y_exp)))
        for _ in range(128):
            k = rng.randbytes(4 * nb)
            rks = [rng.randbytes(4 * nb) for _ in range(nr + 1)]
            suite.append((bytes_to_bits(k + b"".join(rks)), bytes_to_bits(ref_faest_em(k, rks, nb, nr))))
        return suite

    def rijndael_suite(nb, nr, kat_list):
        suite = []
        for key_hex, pt_hex, ct_hex in kat_list:
            key, pt, ct_exp = bytes.fromhex(key_hex), bytes.fromhex(pt_hex), bytes.fromhex(ct_hex)
            assert ref_rijndael_enc(key, pt, nb, nr) == ct_exp
            suite.append((bytes_to_bits(key + pt), bytes_to_bits(ct_exp)))
        for _ in range(128):
            key = rng.randbytes(4 * nb)
            pt = rng.randbytes(4 * nb)
            suite.append((bytes_to_bits(key + pt), bytes_to_bits(ref_rijndael_enc(key, pt, nb, nr))))
        return suite

    hmc_suite = []
    for i in range(32):
        col = [(1 << (i % 8)) if (i // 8) == b else 0 for b in range(4)]
        hmc_suite.append((bytes_to_bits(bytes(col)), bytes_to_bits(bytes(ref_mix_cols(col, 1)[:2]))))
    for _ in range(128):
        col = list(rng.randbytes(4))
        hmc_suite.append((bytes_to_bits(bytes(col)), bytes_to_bits(bytes(ref_mix_cols(col, 1)[:2]))))

    h256_kat = bytes.fromhex("8027ccb87949774b78d0545fb72bf70c695c2a0923cbd47bba1159efbf2b2c1c")
    assert ref_haraka256(bytes(range(32))) == h256_kat
    h256_suite = [(bytes_to_bits(bytes(range(32))), bytes_to_bits(h256_kat))]
    for _ in range(128):
        m = rng.randbytes(32)
        h256_suite.append((bytes_to_bits(m), bytes_to_bits(ref_haraka256(m))))

    h512_kat = bytes.fromhex("be7f723b4e80a99813b292287f306f625a6d57331cae5f34dd9277b0945be2aa")
    assert ref_haraka512(bytes(range(64))) == h512_kat
    h512_suite = [(bytes_to_bits(bytes(range(64))), bytes_to_bits(h512_kat))]
    for _ in range(128):
        m = rng.randbytes(64)
        h512_suite.append((bytes_to_bits(m), bytes_to_bits(ref_haraka512(m))))

    return {
        "haraka512_half_mixcols": hmc_suite,
        "faest_em_128": em_suite(4, 10, [
            ("263e276e9d619c4fe6b9b40d1f5ae81b", "78ffd6d19573db9fa408e8cb29f82e27", "0b460570718d159b087aa011269ea15a"),
        ]),
        "faest_em_192": em_suite(6, 12, [
            ("f17959de6a99bbdc75b204636f1dd25f270d3294a2a45d1d", "cc86c5fe76b41e56b3aa6455426c8f62c47bd85c3a96afa1", "c96c12dc5b576e01ab4a4313535a483a80852f1056485ce6"),
        ]),
        "faest_em_256": em_suite(8, 14, [
            ("f733d0ca3cc2b5d07f64a46bbd02672ced19fb735bf046af236e3879851379d3",
             "ba1b1949cb0f46e355f7c6a42f54f70060c0cad1bc892089b485debca7fe73a4",
             "ca832776d02d6b43985c37fe479f69b870cc2395939dd3f1c9aabe8b822c97ad"),
        ]),
        "rijndael192_enc": rijndael_suite(6, 12, [
            ("80" + "00" * 23, "00" * 24, "564d36fdeb8bf7e275f010b2f5ee69cfeae67ea0e37e3209"),
        ]),
        "rijndael256_enc": rijndael_suite(8, 14, [
            ("80" + "00" * 31, "00" * 32, "e62abce069837b65309be4eda2c0e149fe56c07b7082d3287f592c4a4927a277"),
        ]),
        "haraka256_v2": h256_suite,
        "haraka512_v2": h512_suite,
    }


def main():
    t0 = time.time()
    idx_path = BASE_DIR / "circuits" / "index.json"
    entries = json.loads(idx_path.read_text())
    suites = build_test_suites()

    # Check that every .slp file in circuits/ is listed in index.json
    slp_files = sorted(p.name for p in (BASE_DIR / "circuits").glob("*.slp"))
    indexed_files = sorted(pathlib.Path(e["slp"]).name for e in entries)
    if slp_files != indexed_files:
        print("VERIFY FAIL: circuits/*.slp does not match circuits/index.json")
        sys.exit(1)

    print(f"Reference AES S-box derived algebraically over GF(2^8): 256/256 bijective OK")
    print(f"Verifying {len(entries)} circuits from circuits/index.json...\n")

    for e in entries:
        slp_path = BASE_DIR / e["slp"]
        n_in, gates, out_wires, metrics = parse_slp(slp_path)

        # 1. Exact metric consistency with index.json + strict 0-NOT & 0-dead-gate invariant
        for k, v in metrics.items():
            if e.get(k) != v:
                print(f"VERIFY FAIL: metric '{k}' mismatch in {e['name']}: index={e.get(k)} parsed={v}")
                sys.exit(1)
        if metrics["not"] != 0 or metrics["dead_gates"] != 0:
            print(f"VERIFY FAIL: forbidden NOT ({metrics['not']}) or dead gates ({metrics['dead_gates']}) in {e['name']}")
            sys.exit(1)

        # 2. Functional equivalence on official KATs + >=128 random vectors
        suite = suites[e["primitive"]]
        in_vecs = [t[0] for t in suite]
        exp_vecs = [t[1] for t in suite]
        got = eval_bitsliced(n_in, gates, out_wires, in_vecs, mutate_last=False)
        if got != exp_vecs:
            print(f"VERIFY FAIL: output mismatch on {e['name']}")
            sys.exit(1)

        # 3. Fail-closed mutation control (mutated last gate MUST fail)
        got_mut = eval_bitsliced(n_in, gates, out_wires, in_vecs[:4], mutate_last=True)
        if got_mut == exp_vecs[:4]:
            print(f"VERIFY FAIL: mutation control did NOT trigger failure on {e['name']}")
            sys.exit(1)

        print(
            f"[PASS] {e['name']:58s} | A={metrics['and']:6d} AD={metrics['and_depth']:3d} "
            f"G={metrics['total_gates']:6d} GD={metrics['gate_depth']:3d} "
            f"NOT=0 DEAD=0 | {len(suite)} vecs + mutation-fail OK"
        )

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED EXACTLY (0 NOT, 0 dead gates, KATs + >=128 random + mutation controls) in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
