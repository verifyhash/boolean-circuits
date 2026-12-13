#!/usr/bin/env python3
r"""Standalone zero-dependency verifier for the 10 record binary GF(2) linear codes.

Checks performed:
  1. Reconstructs the doubly-even [240, 21, 104]_2 binary Goppa parent code
     Gamma(L, g) over GF(2^8) with primitive polynomial x^8 + x^4 + x^3 + x^2 + 1,
     g(x) = (x^16 + x)^6 = x^96 + x^66 + x^36 + x^6, and L = GF(2^8) \ GF(16),
     and exhaustively verifies d = 104, A_104 = 143640, and 4-divisibility over
     all 2^21 - 1 nonzero codewords.
  2. Loads each of the 10 explicit generator matrices in codes/index.json, checks
     dimensions, full F_2 rank, exact row-space equivalence to the specified
     puncturing/extension/shortening of Gamma(L, g), and runs an exhaustive
     Gray-code weight enumeration over all 2^k - 1 nonzero codewords to confirm
     exact d_min, A_{d_min}, max_weight, and even-weight parity.
  3. Runs a negative mutation control by flipping the last bit of the last
     generator row of the final code and verifying that exact provenance/weight
     checks reject the mutated matrix.
"""
import json
import pathlib
import sys
import time

PRIM = 0x11D  # x^8 + x^4 + x^3 + x^2 + 1
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = EXP[_i + 255] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= PRIM


def gmul(a: int, b: int) -> int:
    return 0 if (a == 0 or b == 0) else EXP[LOG[a] + LOG[b]]


def gpow(a: int, e: int) -> int:
    return (1 if e == 0 else 0) if a == 0 else EXP[(LOG[a] * e) % 255]


def ginv(a: int) -> int:
    return EXP[255 - LOG[a]]


def eval_g(a: int) -> int:
    return gpow(a, 96) ^ gpow(a, 66) ^ gpow(a, 36) ^ gpow(a, 6)


def rref_gf2(rows, n):
    mat = list(rows)
    k = len(mat)
    r = 0
    for col in range(n):
        if r == k:
            break
        found = -1
        for i in range(r, k):
            if (mat[i] >> col) & 1:
                found = i
                break
        if found == -1:
            continue
        mat[r], mat[found] = mat[found], mat[r]
        for i in range(k):
            if i != r and ((mat[i] >> col) & 1):
                mat[i] ^= mat[r]
        r += 1
    return [row for row in mat if row != 0]


def build_goppa_parent():
    L = [a for a in range(256) if eval_g(a) != 0]
    assert len(L) == 240
    basis = {}
    for j in range(96):
        vals = [gmul(gpow(a, j), ginv(eval_g(a))) for a in L]
        for bit in range(8):
            row = 0
            for i, v in enumerate(vals):
                if (v >> bit) & 1:
                    row |= 1 << i
            while row:
                p = row.bit_length() - 1
                if p in basis:
                    row ^= basis[p]
                else:
                    basis[p] = row
                    break
    pivots = sorted(basis.keys())
    for i in range(len(pivots)):
        pi = pivots[i]
        for j in range(i + 1, len(pivots)):
            pj = pivots[j]
            if (basis[pj] >> pi) & 1:
                basis[pj] ^= basis[pi]
    piv_set = set(pivots)
    free_cols = [c for c in range(240) if c not in piv_set]
    G0 = []
    for fc in free_cols:
        vec = 1 << fc
        for p in pivots:
            if (basis[p] >> fc) & 1:
                vec |= 1 << p
        G0.append(vec)
    return G0, L


def puncture_rows(rows, n, del_set):
    keep = [c for c in range(n) if c not in del_set]
    out = []
    for r in rows:
        nr = 0
        for j, c in enumerate(keep):
            if (r >> c) & 1:
                nr |= 1 << j
        out.append(nr)
    return out, len(keep)


def extend_parity(rows, n):
    return [(r | (1 << n)) if (r.bit_count() & 1) else r for r in rows], n + 1


def shorten_one(rows, n, col=0):
    mat = list(rows)
    piv = next(i for i, r in enumerate(mat) if (r >> col) & 1)
    sub = [
        (r ^ mat[piv]) if ((r >> col) & 1) else r
        for i, r in enumerate(mat)
        if i != piv
    ]
    return puncture_rows(sub, n, {col})


def load_ascii_matrix(path: pathlib.Path, n: int, k: int):
    lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    if len(lines) != k:
        raise AssertionError(f"{path.name}: expected {k} rows, got {len(lines)}")
    rows = []
    for ln in lines:
        if len(ln) != n or any(ch not in "01" for ch in ln):
            raise AssertionError(f"{path.name}: malformed row of len {len(ln)}")
        v = 0
        for c, ch in enumerate(ln):
            if ch == "1":
                v |= 1 << c
        rows.append(v)
    return rows


def exhaustive_stats(rows, n):
    k = len(rows)
    c = 0
    dmin = n + 1
    dmax = 0
    Ad = 0
    all_even = True
    all_mod4 = True
    for step in range(1, 1 << k):
        bit = (step & -step).bit_length() - 1
        c ^= rows[bit]
        w = c.bit_count()
        if w < dmin:
            dmin = w
            Ad = 1
        elif w == dmin:
            Ad += 1
        if w > dmax:
            dmax = w
        if w & 1:
            all_even = False
        if w & 3:
            all_mod4 = False
    return dmin, Ad, dmax, all_even, all_mod4


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    idx = json.loads((root / "codes" / "index.json").read_text())
    t_start = time.time()

    # 1. Verify doubly-even [240, 21, 104]_2 parent Goppa code
    G0, L = build_goppa_parent()
    assert L == idx["parent_code"]["support_L"], "Parent support L mismatch"
    d0, A0, max0, ev0, m40 = exhaustive_stats(G0, 240)
    assert d0 == idx["parent_code"]["d"] == 104
    assert A0 == idx["parent_code"]["A_104"] == 143640
    assert max0 == idx["parent_code"]["max_weight"] == 240
    assert ev0 and m40, "Parent Goppa code must be strictly doubly-even (4-divisible)"
    print(f"[PASS] Parent Goppa [240, 21, {d0}]_2: A_104={A0}, max_w={max0}, 4-divisible=True")

    # 2. Exhaustively verify all 10 record codes
    last_rows = None
    last_entry = None
    for entry in idx["codes"]:
        n, k, d_exp = entry["n"], entry["k"], entry["d"]
        fpath = root / entry["file"]
        rows = load_ascii_matrix(fpath, n, k)
        rref_loaded = rref_gf2(rows, n)
        assert len(rref_loaded) == k, f"[{n},{k}]: rank deficit {len(rref_loaded)}"

        # Reconstruct from parent Goppa code and verify identical canonical RREF
        G_der, n_der = puncture_rows(G0, 240, set(entry["deleted_coords"]))
        if entry["is_ext"]:
            G_der, n_der = extend_parity(G_der, n_der)
        if entry["shorten_col"] is not None:
            G_der, n_der = shorten_one(G_der, n_der, col=entry["shorten_col"])
        assert n_der == n
        assert rref_gf2(G_der, n) == rref_loaded, f"[{n},{k}]: generator matrix != Goppa derivation"

        dmin, Ad, dmax, all_even, _ = exhaustive_stats(rows, n)
        assert dmin == d_exp, f"[{n},{k}]: expected d={d_exp}, got {dmin}"
        assert Ad == entry["A_d"], f"[{n},{k}]: expected A_d={entry['A_d']}, got {Ad}"
        assert dmax == entry["max_weight"], f"[{n},{k}]: max_weight mismatch"
        assert all_even == entry["all_even"], f"[{n},{k}]: parity mismatch"
        assert dmin > entry["prev_lb"] and dmin <= entry["prev_ub"]
        print(
            f"[PASS] [{n:3d}, {k:2d}, {dmin:2d}]_2 | prev {entry['prev_lb']}-{entry['prev_ub']} (+{entry['gain']}) "
            f"| A_d={Ad:4d} | max_w={dmax:3d} | even={str(all_even):5s} | {entry['role']}"
        )
        last_rows = rows
        last_entry = entry

    # 3. Negative mutation control: flip last bit of last generator row of last code
    mut_rows = list(last_rows)
    mut_rows[-1] ^= 1 << (last_entry["n"] - 1)
    mut_rref = rref_gf2(mut_rows, last_entry["n"])
    mut_d, mut_Ad, mut_max, mut_ev, _ = exhaustive_stats(mut_rows, last_entry["n"])
    mut_matches_all = (
        mut_rref == rref_gf2(last_rows, last_entry["n"])
        and mut_d == last_entry["d"]
        and mut_Ad == last_entry["A_d"]
        and mut_max == last_entry["max_weight"]
        and mut_ev == last_entry["all_even"]
    )
    assert not mut_matches_all, "Mutation control failed to detect last-bit corruption!"
    print(
        f"[PASS] Negative mutation control on [{last_entry['n']},{last_entry['k']},{last_entry['d']}]_2: "
        f"corrupted last bit -> d={mut_d}, A_d={mut_Ad}, even={mut_ev} (strictly rejected)"
    )

    print(
        f"\nALL {len(idx['codes'])} RECORD BINARY CODES + PARENT + MUTATION CONTROL "
        f"EXHAUSTIVELY VERIFIED in {time.time() - t_start:.2f}s."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
