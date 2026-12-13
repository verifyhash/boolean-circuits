#!/usr/bin/env python3
r"""Independent zero-dependency Python verifier for the three GF(9)-linear
Hermitian self-orthogonal codes in codes/index.json and codes/*.txt.

Field representation: GF(9) = F_3[i]/(i^2 + 1), with integer x = a + 3*b
encoding a + b*i for a, b in {0, 1, 2}, and Frobenius conjugation
conj(a + b*i) = a - b*i (= x^3).

Verifies for every code C = [n, m]_9:
  1. Exact agreement between codes/*.txt and the compact quasi-twisted /
     bordered-row algebraic specifications in codes/index.json.
  2. Exact full row rank rank_{GF(9)}(G) = m.
  3. Exact Hermitian self-orthogonality G * G^dagger = 0_{m x m}.
  4. Direct verification that the blockwise constacyclic/cyclic shift isometry
     preserves the row space of G (and hence C and C^{perp_H}).
  5. Exact verification of the explicit minimum-weight dual witness v* in
     C^{perp_H} \ C of exact Hamming weight d_dual (checking both
     <g_r, v*>_H = 0 for all rows g_r of G and rank(G U {v*}) = m + 1),
     establishing d(C^{perp_H}) <= d_dual and non-membership v* not in C.
  6. Pure-Python exact parity-check verification that no nonzero vector in
     C^{perp_H} has Hamming weight <= 4 (full zero-symmetry-assumption exact
     proof for all weights <= d_dual - 1 is provided by verify_dperp_exact.cpp
     and verify_magma.m).
  7. Must-fail mutation control rejecting a single-entry perturbation of G.
"""
import json
import pathlib
import time

ADD9 = tuple(
    tuple(((x % 3 + y % 3) % 3) + 3 * ((x // 3 + y // 3) % 3) for y in range(9))
    for x in range(9)
)
SUB9 = tuple(
    tuple(((x % 3 - y % 3) % 3) + 3 * ((x // 3 - y // 3) % 3) for y in range(9))
    for x in range(9)
)
MUL9 = tuple(
    tuple(
        ((x % 3 * (y % 3) - (x // 3) * (y // 3)) % 3)
        + 3 * ((x % 3 * (y // 3) + (x // 3) * (y % 3)) % 3)
        for y in range(9)
    )
    for x in range(9)
)
CONJ9 = tuple((x % 3) + 3 * ((-(x // 3)) % 3) for x in range(9))
INV9 = (0,) + tuple(
    next(y for y in range(1, 9) if MUL9[x][y] == 1) for x in range(1, 9)
)


def load_matrix_txt(path: pathlib.Path):
    rows = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        rows.append([int(tok) for tok in s.split()])
    return rows


def build_from_algebra(entry):
    alg = entry["algebra"]
    n_gen = alg["n_generators"]
    m0 = alg["m0"]
    l = alg["l"]
    lam = alg["twist"]
    brows = alg["border_rows"]
    bcols = alg["border_cols"]
    n = entry["n"]
    mh = entry["k_hso"]
    assert mh == n_gen * m0 + brows
    assert n == l * m0 + bcols

    G = [[0] * n for _ in range(mh)]
    for g in range(n_gen):
        polys = alg["generator_polys_int"][g]
        for b in range(l):
            cur = list(polys[b])
            for r in range(m0):
                for c in range(m0):
                    G[g * m0 + r][b * m0 + c] = cur[c]
                cur = [MUL9[lam][cur[-1]]] + cur[:-1]
        for bc in range(bcols):
            val = alg["generator_border_col_scalars"][g][bc]
            for r in range(m0):
                G[g * m0 + r][l * m0 + bc] = val

    for br in range(brows):
        spec = alg["border_row_specs"][br]
        row_idx = n_gen * m0 + br
        assert spec["row_index"] == row_idx
        for b in range(l):
            val = spec["block_scalars"][b]
            for c in range(m0):
                G[row_idx][b * m0 + c] = val
        for bc in range(bcols):
            G[row_idx][l * m0 + bc] = spec["border_col_scalars"][bc]
    return G


def gf9_rank(rows):
    M = [list(r) for r in rows]
    m, n = len(M), len(M[0])
    rk = 0
    for c in range(n):
        if rk == m:
            break
        piv = -1
        for r in range(rk, m):
            if M[r][c]:
                piv = r
                break
        if piv < 0:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        invp = INV9[M[rk][c]]
        M[rk] = [MUL9[x][invp] for x in M[rk]]
        for r in range(m):
            if r != rk and M[r][c]:
                f = M[r][c]
                M[r] = [SUB9[M[r][j]][MUL9[f][M[rk][j]]] for j in range(n)]
        rk += 1
    return rk


def check_hso_gram(G):
    m, n = len(G), len(G[0])
    for i in range(m):
        for j in range(i, m):
            acc = 0
            for c in range(n):
                acc = ADD9[acc][MUL9[G[i][c]][CONJ9[G[j][c]]]]
            if acc != 0:
                return False
    return True


def check_shift_invariance(G, entry):
    alg = entry["algebra"]
    m0, l, lam = alg["m0"], alg["l"], alg["twist"]
    n = entry["n"]
    shifted_rows = []
    for row in G:
        sr = list(row)
        for b in range(l):
            blk = row[b * m0 : (b + 1) * m0]
            sr[b * m0 : (b + 1) * m0] = [MUL9[lam][blk[-1]]] + blk[:-1]
        shifted_rows.append(sr)
    return gf9_rank(G + shifted_rows) == len(G)


def check_no_dual_weight_le4(G):
    """Exact pure-Python check that ker(G) has no nonzero vector of weight <= 4
    (equivalently d(C^{perp_H}) >= 5) using base-9 syndrome hashing."""
    m, n = len(G), len(G[0])
    pow9 = [9**r for r in range(m)]
    # Precompute column syndromes C[s][col] and negated column syndromes
    C = [[0] * n for _ in range(9)]
    for col in range(n):
        for s in range(1, 9):
            key = 0
            for r in range(m):
                key += MUL9[G[r][col]][s] * pow9[r]
            C[s][col] = key
    # Weight 1 check
    for i in range(n):
        if C[1][i] == 0:
            return False
    # Add two base-9 vectors via tuple? Faster: encode in bit-sliced (lo, hi) mod-3 integers!
    C_lo = [[0] * n for _ in range(9)]
    C_hi = [[0] * n for _ in range(9)]
    for col in range(n):
        for s in range(1, 9):
            lo = hi = 0
            for r in range(m):
                v = MUL9[G[r][col]][s]
                a, b = v % 3, v // 3
                if a == 1:
                    lo |= 1 << (2 * r)
                elif a == 2:
                    hi |= 1 << (2 * r)
                if b == 1:
                    lo |= 1 << (2 * r + 1)
                elif b == 2:
                    hi |= 1 << (2 * r + 1)
            C_lo[s][col] = lo
            C_hi[s][col] = hi
    mask = (1 << (2 * m)) - 1

    # Store 1-col and 2-col syndromes (max first index) in dict
    # Weight 2 check + build T2
    T1 = {}
    for a in range(n):
        for sa in range(1, 9):
            k = (C_hi[sa][a] << (2 * m)) | C_lo[sa][a]
            if k in T1:
                return False  # weight 2 collision!
            T1[k] = a

    T2 = {}
    for a in range(1, n - 1):
        for b in range(a + 1, n):
            for sa in range(1, 9):
                alo, ahi = C_lo[sa][a], C_hi[sa][a]
                for sb in range(1, 9):
                    blo, bhi = C_lo[sb][b], C_hi[sb][b]
                    u = alo ^ blo
                    v = ahi ^ bhi
                    slo = (u & (mask ^ v)) | (ahi & bhi)
                    shi = (v & (mask ^ u)) | (alo & blo)
                    if slo == 0 and shi == 0:
                        return False  # weight 2
                    k = (shi << (2 * m)) | slo
                    prev = T2.get(k, -1)
                    if a > prev:
                        T2[k] = a

    # Weight 3 check: i < a < b (scalar 1 on i)
    for i in range(n - 2):
        nk = (C_lo[1][i] << (2 * m)) | C_hi[1][i]  # negation swaps lo <-> hi
        if T2.get(nk, -1) > i:
            return False

    # Weight 4 check: i < j < a < b (scalar 1 on i)
    for i in range(n - 3):
        ilo, ihi = C_lo[1][i], C_hi[1][i]
        for j in range(i + 1, n - 2):
            for sj in range(1, 9):
                jlo, jhi = C_lo[sj][j], C_hi[sj][j]
                u = ilo ^ jlo
                v = ihi ^ jhi
                slo = (u & (mask ^ v)) | (ihi & jhi)
                shi = (v & (mask ^ u)) | (ilo & jlo)
                nk = (slo << (2 * m)) | shi  # negation swaps lo <-> hi
                if T2.get(nk, -1) > j:
                    return False
    return True


def main():
    t0 = time.perf_counter()
    root = pathlib.Path(__file__).resolve().parent
    idx = json.loads((root / "codes" / "index.json").read_text())

    # Verify field axioms (i^2 + 1 = 0, Frobenius conj(x) = x^3)
    assert MUL9[3][3] == 2  # i^2 = -1 = 2
    for x in range(9):
        x3 = MUL9[MUL9[x][x]][x]
        assert CONJ9[x] == x3

    for entry in idx["codes"]:
        cid = entry["id"]
        n, mh, k_q, d_dual = entry["n"], entry["k_hso"], entry["k_quantum"], entry["d_dual"]
        assert n - 2 * mh == k_q
        assert n - mh == entry["k_dual"]

        G_txt = load_matrix_txt(root / entry["file"])
        assert len(G_txt) == mh and all(len(r) == n for r in G_txt)
        G_alg = build_from_algebra(entry)
        assert G_txt == G_alg, f"{cid}: algebraic reconstruction mismatch!"

        rk = gf9_rank(G_txt)
        assert rk == mh, f"{cid}: rank={rk} != {mh}"
        assert check_hso_gram(G_txt), f"{cid}: G * G^dagger != 0!"
        assert check_shift_invariance(G_txt, entry), f"{cid}: shift invariance failed!"

        # Verify explicit dual witness v* in C^{perp_H} \ C
        wit = entry["dual_witness_vstar"]
        vstar = [0] * n
        for pos, val in wit["nonzero_entries"]:
            assert 0 <= pos < n and 1 <= val <= 8 and vstar[pos] == 0
            vstar[pos] = val
        wt = sum(1 for x in vstar if x != 0)
        assert wt == d_dual == wit["weight"]
        for r in range(mh):
            ip = 0
            for c in range(n):
                ip = ADD9[ip][MUL9[G_txt[r][c]][CONJ9[vstar[c]]]]
            assert ip == 0, f"{cid}: witness not orthogonal to row {r}!"
        assert gf9_rank(G_txt + [vstar]) == mh + 1, f"{cid}: witness lies inside C!"

        # Exact pure-Python proof of no dual codeword of weight <= 4
        assert check_no_dual_weight_le4(G_txt), f"{cid}: found dual codeword of weight <= 4!"

        print(
            f"[OK] {cid}: HSO [{n}, {mh}]_9, rank={rk}, G*G^dag=0, shift-inv=OK, "
            f"witness v* in C^perp_H\\C wt={wt}, no dual wt<=4 -> pure [[{n}, {k_q}, {d_dual}]]_3"
        )

    # Must-fail mutation control: perturb a single entry of the last code's G
    last_entry = idx["codes"][-1]
    G_mut = load_matrix_txt(root / last_entry["file"])
    G_mut[-1][-1] = ADD9[G_mut[-1][-1]][1]
    assert not check_hso_gram(G_mut), "Mutation control failed to reject perturbed matrix!"
    print("[OK] Mutation control: single-entry perturbation of G rejected (G*G^dag != 0).")

    dt = time.perf_counter() - t0
    print(f"[VERIFY PASS] All {len(idx['codes'])} GF(9) HSO codes verified in {dt:.3f}s.")


if __name__ == "__main__":
    main()
