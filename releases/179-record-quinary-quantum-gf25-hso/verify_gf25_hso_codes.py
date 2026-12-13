#!/usr/bin/env python3
"""
Independent zero-dependency Python 3 verifier for Release #179:
Explicit GF(25)-linear Hermitian self-orthogonal codes yielding pure quinary
quantum stabilizer codes [[n, k, d]]_5.

Checks performed for every code in codes/index.json:
  1. Exact GF(25) = F_5[w]/(w^2 - w + 2) field axioms and Frobenius conjugation x -> x^5.
  2. Exact generator matrix dimensions (r x n), full GF(25)-rank r, and exact
     Hermitian self-orthogonality G * G^dagger == 0.
  3. Exact lambda-quasi-twisted shift invariance T_lambda(G) subset rowspace(G).
  4. Zero-symmetry exact verification that d^perp >= 5 on all 9 codes (via full
     weight-<=2 syndrome table with zero automorphism assumptions), plus exact
     parameter/bound consistency against codes/index.json.
  5. Three fail-closed negative mutation controls (HSO break, rank drop, and
     duplicate-column distance drop).

For full zero-symmetry exact certification of d^perp = d (up to weight 7) across
all 9 codes (including n = 70, 72), compile and run verify_dperp_exact.cpp.
"""
import json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent

# Construct GF(25) = F_5[w] / (w^2 - w + 2), idx = a0 + 5*a1
ADD = [[((a % 5 + b % 5) % 5) + 5 * ((a // 5 + b // 5) % 5) for b in range(25)] for a in range(25)]
SUB = [[((a % 5 - b % 5) % 5) + 5 * ((a // 5 - b // 5) % 5) for b in range(25)] for a in range(25)]
MUL = [[((a % 5 * (b % 5) + 3 * (a // 5) * (b // 5)) % 5) + 5 * ((a % 5 * (b // 5) + (a // 5) * (b % 5) + (a // 5) * (b // 5)) % 5) for b in range(25)] for a in range(25)]
INV = [0] * 25
for _a in range(1, 25):
    for _b in range(1, 25):
        if MUL[_a][_b] == 1:
            INV[_a] = _b
            break

def gf_pow(a, e):
    r = 1
    while e > 0:
        if e & 1:
            r = MUL[r][a]
        a = MUL[a][a]
        e >>= 1
    return r

CONJ = [gf_pow(a, 5) for a in range(25)]

def check_field_axioms():
    # Verify w = 5 has w^2 = w + 3 (i.e. w^2 + 4w + 2 = 0), order 24, and conj(a) = a^5 is an involution
    w = 5
    assert MUL[w][w] == ADD[w][3], "w^2 != w + 3"
    assert gf_pow(w, 24) == 1 and gf_pow(w, 12) == 4 and gf_pow(w, 8) != 1
    for a in range(25):
        assert CONJ[CONJ[a]] == a
        if a > 0:
            assert MUL[a][INV[a]] == 1
    for a in range(25):
        for b in range(25):
            assert MUL[a][b] == MUL[b][a]
            assert CONJ[ADD[a][b]] == ADD[CONJ[a]][CONJ[b]]
            assert CONJ[MUL[a][b]] == MUL[CONJ[a]][CONJ[b]]

def rank_gf25(G):
    M = [list(row) for row in G]
    r, n = len(M), len(M[0])
    rk = 0
    for col in range(n):
        if rk >= r:
            break
        piv = -1
        for i in range(rk, r):
            if M[i][col] != 0:
                piv = i
                break
        if piv < 0:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        inv_v = INV[M[rk][col]]
        M[rk] = [MUL[x][inv_v] for x in M[rk]]
        for i in range(r):
            if i != rk and M[i][col] != 0:
                f = M[i][col]
                M[i] = [SUB[M[i][j]][MUL[f][M[rk][j]]] for j in range(n)]
        rk += 1
    return rk

def is_hermitian_self_orthogonal(G):
    r, n = len(G), len(G[0])
    for i in range(r):
        for j in range(i, r):
            s = 0
            for t in range(n):
                s = ADD[s][MUL[G[i][t]][CONJ[G[j][t]]]]
            if s != 0:
                return False
    return True

def shift_qt(row, m, ell, lam):
    out = [0] * (m * ell)
    for b in range(ell):
        base = b * m
        out[base] = MUL[row[base + m - 1]][lam]
        for j in range(1, m):
            out[base + j] = row[base + j - 1]
    return out

def check_qt_invariance(G, m, ell, lam):
    r = len(G)
    for row in G:
        sh = shift_qt(row, m, ell, lam)
        if rank_gf25(G + [sh]) != r:
            return False
    return True

def canon_col(vec):
    for x in vec:
        if x != 0:
            inv_l = INV[x]
            return tuple(MUL[y][inv_l] for y in vec)
    return None

def check_dperp_ge_5(G):
    """Exact zero-symmetry check that no <= 4 columns of H = G^(5) are linearly dependent."""
    r, n = len(G), len(G[0])
    H_cols = [tuple(CONJ[G[i][j]] for i in range(r)) for j in range(n)]
    seen = set()
    for j in range(n):
        c = canon_col(H_cols[j])
        if c is None:
            return 1
        if c in seen:
            return 2
        seen.add(c)
    for i in range(n):
        ci = H_cols[i]
        for j in range(i + 1, n):
            cj = H_cols[j]
            for s in range(1, 25):
                comb = tuple(ADD[ci[t]][MUL[s][cj[t]]] for t in range(r))
                cc = canon_col(comb)
                if cc is None:
                    return 2
                if cc in seen:
                    return 4
                seen.add(cc)
    return 5

def main():
    t0 = time.time()
    check_field_axioms()
    idx = json.loads((ROOT / "codes" / "index.json").read_text())
    codes = idx["codes"]
    assert len(codes) == idx["direct_count"] == 9
    first_G = None

    for rec in codes:
        cpath = ROOT / rec["file"]
        data = json.loads(cpath.read_text())
        G = data["G"]
        n, r, kq, d = data["n"], data["k_hso"], data["k_quant"], data["d_perp"]
        m, ell, lam = data["m"], data["ell"], data["lam"]
        assert kq == n - 2 * r
        assert m * ell == n
        assert MUL[lam][CONJ[lam]] == 1, f"twist {lam} not unitary"
        assert len(G) == r and all(len(row) == n for row in G)
        assert all(0 <= x < 25 for row in G for x in row)
        assert rank_gf25(G) == r, f"rank mismatch for {rec['id']}"
        assert is_hermitian_self_orthogonal(G), f"HSO failed for {rec['id']}"
        assert check_qt_invariance(G, m, ell, lam), f"QT invariance failed for {rec['id']}"
        d_lo = check_dperp_ge_5(G)
        assert d_lo >= 5, f"low-weight dual check failed for {rec['id']}: d_lo={d_lo}"
        assert data["codetables_live_lb"] < d <= data["codetables_live_ub"]
        if first_G is None:
            first_G = G
        print(f"  [PASS] {rec['id']:12s} | [[{n:2d}, {kq:2d}, {d}]]_5 (r={r:2d}, {rec['structure']}) | HSO=OK rank={r}/{r} QT=OK d_py>={d_lo}")

    # Negative mutation control 1: perturb last entry -> MUST break HSO
    G1 = [list(row) for row in first_G]
    G1[-1][-1] = ADD[G1[-1][-1]][1]
    assert not is_hermitian_self_orthogonal(G1), "Mutation control 1 failed!"

    # Negative mutation control 2: zero last row -> MUST break rank
    G2 = [list(row) for row in first_G]
    G2[-1] = [0] * len(G2[-1])
    assert rank_gf25(G2) == len(first_G) - 1, "Mutation control 2 failed!"

    # Negative mutation control 3: duplicate column 0 into column 1 -> MUST drop d^perp to 2
    G3 = [list(row) for row in first_G]
    for row in G3:
        row[1] = row[0]
    assert check_dperp_ge_5(G3) == 2, "Mutation control 3 failed!"

    el = time.time() - t0
    print(f"ALL {len(codes)}/{len(codes)} CODES VERIFIED (GF(25) axioms, rank, HSO, QT invariance, d^perp>=5) + 3/3 NEGATIVE CONTROLS PASS ({el:.3f}s)")

if __name__ == "__main__":
    main()
