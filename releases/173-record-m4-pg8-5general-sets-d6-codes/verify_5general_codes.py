#!/usr/bin/env python3
"""Independent zero-dependency verifier for Release 173:
Explicit 5-General Sets in PG(8, 7), PG(8, 8), and PG(8, 9):
New Distance-6 Linear Codes and Strength-5 Orthogonal Arrays.

Verifies from scratch (using only the Python 3 standard library):
  1. Exhaustive finite-field axioms for F_7, F_8 = F_2[a]/(a^3 + a + 1), and
     F_9 = F_3[w]/(w^2 + 2w + 2).
  2. Canonical projective normalization (first nonzero entry = 1) and
     distinctness of all n columns of each 9 x n parity-check matrix H.
  3. Full spanning rank rank(H) = 9 over F_q (for full codes and all shortened
     prefixes).
  4. Exact 5-generality certification (no 5 points linearly dependent,
     equivalently d(C) >= 6 and dual linear OA(q^9, n, q, 5)):
       (a) Exact disjointness of all C(n, 2)*(q - 1) secant-line points from S
           and from one another (certifying d(C) >= 5).
       (b) Exact disjointness of all C(n, 3)*(q - 1)^2 non-degenerate 3-point
           plane combinations p_i + c_1*p_j + c_2*p_k (i < j < k; c_1, c_2 in F_q*)
           from all nonzero scalar multiples of S union SEC(S). Since d(C) >= 5,
           zero collisions is mathematically equivalent to every one of the
           C(n, 5) quintuples of columns having rank 5 over F_q.
  5. Explicit weight-6 codeword in ker(H) supported strictly within the shortest
     improved prefix [0, n_min), proving d(C) = 6 tightly for every full and
     shortened code across all 19 improved codetables.de entries.
  6. Systematic generator matrix G satisfying rank(G) = k and G * H^T = 0.
  7. Three fail-closed mutation controls:
       (A) dependent 5-tuple injection (must pass 4-generality? rejected by 5-generality),
       (B) coplanar 4-tuple injection (rejected by 4-generality),
       (C) duplicate-point injection (rejected by distinctness check).
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def build_and_verify_gf(q):
    add = [[0] * q for _ in range(q)]
    sub = [[0] * q for _ in range(q)]
    mul = [[0] * q for _ in range(q)]
    if q == 7:
        for a in range(7):
            for b in range(7):
                add[a][b] = (a + b) % 7
                sub[a][b] = (a - b) % 7
                mul[a][b] = (a * b) % 7
    elif q == 8:
        # F_2[a]/(a^3 + a + 1), integer v = v_0 + 2*v_1 + 4*v_2
        for a in range(8):
            for b in range(8):
                add[a][b] = a ^ b
                sub[a][b] = a ^ b
                r = 0
                for i in range(3):
                    if (a >> i) & 1:
                        for j in range(3):
                            if (b >> j) & 1:
                                r ^= 1 << (i + j)
                for k in range(4, 2, -1):
                    if r & (1 << k):
                        r ^= 0b1011 << (k - 3)
                mul[a][b] = r
    elif q == 9:
        # F_3[w]/(w^2 + 2w + 2), i.e., w^2 = w + 1; integer v = v_0 + 3*v_1
        for a in range(9):
            a0, a1 = a % 3, a // 3
            for b in range(9):
                b0, b1 = b % 3, b // 3
                add[a][b] = ((a0 + b0) % 3) + 3 * ((a1 + b1) % 3)
                sub[a][b] = ((a0 - b0 + 3) % 3) + 3 * ((a1 - b1 + 3) % 3)
                c0 = (a0 * b0 + a1 * b1) % 3
                c1 = (a0 * b1 + a1 * b0 + a1 * b1) % 3
                mul[a][b] = c0 + 3 * c1
    else:
        raise ValueError(f"Unsupported field order q={q}")

    inv = [0] * q
    for a in range(1, q):
        invs = [b for b in range(1, q) if mul[a][b] == 1]
        assert len(invs) == 1, f"Missing/non-unique inverse for {a} in F_{q}"
        inv[a] = invs[0]

    for a in range(q):
        assert add[a][0] == a and mul[a][1] == a and mul[a][0] == 0
        for b in range(q):
            assert add[a][b] == add[b][a]
            assert mul[a][b] == mul[b][a]
            assert add[sub[a][b]][b] == a
            for c in range(q):
                assert add[add[a][b]][c] == add[a][add[b][c]]
                assert mul[mul[a][b]][c] == mul[a][mul[b][c]]
                assert mul[a][add[b][c]] == add[mul[a][b]][mul[a][c]]
    return add, sub, mul, inv


def norm_vec(v, mul, inv):
    for x in v:
        if x != 0:
            iv = inv[x]
            if iv == 1:
                return tuple(v)
            mrow = mul[iv]
            return tuple(mrow[c] for c in v)
    return None


def rank_gf(rows, sub, mul, inv):
    M = [list(r) for r in rows]
    nr, nc = len(M), len(M[0])
    rk = 0
    for col in range(nc):
        piv = -1
        for r in range(rk, nr):
            if M[r][col] != 0:
                piv = r
                break
        if piv < 0:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        iv = inv[M[rk][col]]
        M[rk] = [mul[x][iv] for x in M[rk]]
        for r in range(rk + 1, nr):
            f = M[r][col]
            if f:
                M[r] = [sub[M[r][c]][mul[f][M[rk][c]]] for c in range(nc)]
        rk += 1
    return rk


def compute_nullspace_basis(H, sub, mul, inv):
    """Return a (n - r) x n generator matrix G with G * H^T = 0 and rank(G) = n - r."""
    r = len(H)
    n = len(H[0])
    M = [list(row) for row in H]
    piv_cols = []
    rk = 0
    for col in range(n):
        piv = -1
        for row in range(rk, r):
            if M[row][col] != 0:
                piv = row
                break
        if piv < 0:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        iv = inv[M[rk][col]]
        M[rk] = [mul[x][iv] for x in M[rk]]
        for row in range(r):
            if row != rk and M[row][col] != 0:
                f = M[row][col]
                M[row] = [sub[M[row][c]][mul[f][M[rk][c]]] for c in range(n)]
        piv_cols.append(col)
        rk += 1
    free_cols = [c for c in range(n) if c not in piv_cols]
    G = []
    for fc in free_cols:
        cw = [0] * n
        cw[fc] = 1
        for i, pc in enumerate(piv_cols):
            cw[pc] = sub[0][M[i][fc]]
        G.append(cw)
    return G


def build_add3_table(q, add):
    """Precompute 3-coordinate vector addition table over F_q^3 (for q=7, 9)."""
    q2 = q * q
    q3 = q2 * q
    add2 = [[0] * q2 for _ in range(q2)]
    for a in range(q2):
        a0, a1 = divmod(a, q)
        for b in range(q2):
            b0, b1 = divmod(b, q)
            add2[a][b] = add[a0][b0] * q + add[a1][b1]
    add3 = [[0] * q3 for _ in range(q3)]
    for a in range(q3):
        a0, r0 = divmod(a, q2)
        for b in range(q3):
            b0, r1 = divmod(b, q2)
            add3[a][b] = add[a0][b0] * q2 + add2[r0][r1]
    return add3


def check_5general(pts, q, add, mul, inv, add3_cache):
    """Exact 5-generality certification (d(C) >= 6) in PG(8, q).

    Returns (ok, secant_count, plane_combo_count, witness_or_none).
    Step 1: Verify canonical normalization, distinctness, and exact disjointness
            of all C(n, 2)*(q - 1) normalized secant points from S and each other
            (certifying d(C) >= 5).
    Step 2: Build the set of all nonzero scalar multiples of S union SEC(S) and
            verify that every one of the C(n, 3)*(q - 1)^2 non-degenerate
            3-point plane combinations p_i + c_1*p_j + c_2*p_k (i < j < k) is
            nonzero and disjoint from that set (certifying d(C) >= 6).
    """
    r = len(pts[0])
    assert r == 9
    n = len(pts)

    # Step 1: Canonical normalization, distinctness, and secant disjointness (d >= 5)
    seen = {}
    for idx, p in enumerate(pts):
        nz = [x for x in p if x != 0]
        if not nz or nz[0] != 1:
            return False, 0, 0, ("NON_CANONICAL", idx, p)
        t = tuple(p)
        if t in seen:
            return False, 0, 0, ("DUPLICATE", idx, seen[t])
        seen[t] = ("POINT", idx)

    sec_pts = []
    for i in range(n):
        pi = pts[i]
        for j in range(i + 1, n):
            pj = pts[j]
            for c in range(1, q):
                mc = mul[c]
                v = [add[pi[t]][mc[pj[t]]] for t in range(r)]
                vn = norm_vec(v, mul, inv)
                if vn is None:
                    return False, len(sec_pts), 0, ("COLLINEAR_ZERO", i, j, c)
                if vn in seen:
                    return False, len(sec_pts), 0, ("SECANT_COLLISION", (i, j, c), seen[vn])
                seen[vn] = ("SECANT", i, j, c)
                sec_pts.append(vn)

    sec_cnt = len(sec_pts)

    # Step 2: Exact 5-generality check over all C(n, 3)*(q - 1)^2 plane combinations
    if q == 8:
        # Characteristic 2: pack 9 F_8 coordinates into a 27-bit integer; addition is XOR
        def pack8(v):
            return (
                (((((((v[0] << 3) | v[1]) << 3 | v[2]) << 3 | v[3]) << 3 | v[4]) << 3 | v[5]) << 3 | v[6]) << 3 | v[7]
            ) << 3 | v[8]

        sec_all = {0}
        for v in pts:
            for s in range(1, 8):
                ms = mul[s]
                sec_all.add(pack8([ms[x] for x in v]))
        for v in sec_pts:
            for s in range(1, 8):
                ms = mul[s]
                sec_all.add(pack8([ms[x] for x in v]))

        scaled = [[pack8([mul[c][x] for x in p]) for c in range(1, 8)] for p in pts]
        p_raw = [pack8(p) for p in pts]
        plane_cnt = 0
        for i in range(n):
            pi = p_raw[i]
            for j in range(i + 1, n):
                ab_list = [pi ^ x for x in scaled[j]]
                for k in range(j + 1, n):
                    sk = scaled[k]
                    for ab in ab_list:
                        for bk in sk:
                            if (ab ^ bk) in sec_all:
                                return False, sec_cnt, plane_cnt, ("FIVE_TUPLE_DEP", i, j, k)
                            plane_cnt += 1
        return True, sec_cnt, plane_cnt, None

    # Odd characteristic (q = 7, 9): pack into three 3-coord limbs (10 bits each)
    if q not in add3_cache:
        add3_cache[q] = build_add3_table(q, add)
    add3 = add3_cache[q]

    def pack_limbs(v):
        h = (v[0] * q + v[1]) * q + v[2]
        m = (v[3] * q + v[4]) * q + v[5]
        l = (v[6] * q + v[7]) * q + v[8]
        return h, m, l

    sec_all = {0}
    for v in pts:
        for s in range(1, q):
            ms = mul[s]
            h, m, l = pack_limbs([ms[x] for x in v])
            sec_all.add((h << 20) | (m << 10) | l)
    for v in sec_pts:
        for s in range(1, q):
            ms = mul[s]
            h, m, l = pack_limbs([ms[x] for x in v])
            sec_all.add((h << 20) | (m << 10) | l)

    p_limbs = [pack_limbs(p) for p in pts]
    scaled = [[pack_limbs([mul[c][x] for x in p]) for c in range(1, q)] for p in pts]
    plane_cnt = 0
    for i in range(n):
        ih, im, il = p_limbs[i]
        a3_ih = add3[ih]
        a3_im = add3[im]
        a3_il = add3[il]
        for j in range(i + 1, n):
            ab_rows = [
                (add3[a3_ih[jh]], add3[a3_im[jm]], add3[a3_il[jl]])
                for (jh, jm, jl) in scaled[j]
            ]
            for k in range(j + 1, n):
                sk = scaled[k]
                for r_h, r_m, r_l in ab_rows:
                    for kh, km, kl in sk:
                        if ((r_h[kh] << 20) | (r_m[km] << 10) | r_l[kl]) in sec_all:
                            return False, sec_cnt, plane_cnt, ("FIVE_TUPLE_DEP", i, j, k)
                        plane_cnt += 1
    return True, sec_cnt, plane_cnt, None


def main():
    idx = json.loads((ROOT / "codes" / "index.json").read_text())
    gf_cache = {}
    add3_cache = {}
    total_improved = 0

    print("=== Independent Verification of Release 173: PG(8, 7), PG(8, 8), PG(8, 9) 5-General Sets ===")
    for entry in idx["constructions"]:
        data = json.loads((ROOT / entry["file"]).read_text())
        N, q, n, k, r = data["N"], data["q"], data["n"], data["k"], data["r"]
        assert N == 8 and r == 9 and k == n - r and data["d"] == 6
        assert entry["n"] == n and entry["k"] == k and entry["r"] == r

        if q not in gf_cache:
            gf_cache[q] = build_and_verify_gf(q)
        add, sub, mul, inv = gf_cache[q]

        pts = data["points"]
        H = data["parity_check_matrix_H"]
        assert len(pts) == n
        assert len(H) == r and all(len(row) == n for row in H)
        for j in range(n):
            assert [H[row][j] for row in range(r)] == pts[j], "H columns must match points"

        # 1. Full spanning rank
        rk = rank_gf(pts, sub, mul, inv)
        assert rk == r == data["full_rank"]

        # 2. Exact 5-generality certification (all C(n, 5) quintuples have rank 5)
        ok5, sec_cnt, plane_cnt, bad5 = check_5general(pts, q, add, mul, inv, add3_cache)
        assert ok5, f"5-general check FAILED on {entry['key']}: {bad5}"
        expected_sec = math.comb(n, 2) * (q - 1)
        expected_planes = math.comb(n, 3) * (q - 1) ** 2
        expected_quints = math.comb(n, 5)
        assert sec_cnt == expected_sec == data["secant_points_distinct"] == entry["secant_points_distinct"]
        assert plane_cnt == expected_planes == data["plane_combinations_verified"] == entry["plane_combinations_verified"]
        assert expected_quints == data["quintuples_certified"] == entry["quintuples_certified"]

        # 3. Verify explicit weight-6 codeword in ker(H) (proving d == 6 tightly)
        w6 = data["explicit_weight6_codeword"]
        supp = w6["support_0based"]
        coeffs = w6["coefficients"]
        assert len(supp) == 6 and len(set(supp)) == 6
        assert all(0 <= idx_c < n for idx_c in supp)
        assert all(1 <= cf < q for cf in coeffs)
        for row in range(r):
            acc = 0
            for idx_col, cf in zip(supp, coeffs):
                acc = add[acc][mul[cf][H[row][idx_col]]]
            assert acc == 0, f"Weight-6 codeword syndrome nonzero at row {row}"

        # 4. Verify generator matrix G satisfies G * H^T = 0 and rank(G) = k
        G = compute_nullspace_basis(H, sub, mul, inv)
        assert len(G) == k and rank_gf(G, sub, mul, inv) == k
        for cw in G:
            for row in range(r):
                acc = 0
                for j in range(n):
                    acc = add[acc][mul[cw[j]][H[row][j]]]
                assert acc == 0, "G * H^T != 0"

        # 5. Verify all listed shortened codes have full rank r, d >= 6 (subset of 5-general set), and d <= 6
        for sh in data["shortened_codes"]:
            sn = sh["n"]
            assert sh["k"] == sn - r and sh["d"] == 6
            assert rank_gf(pts[:sn], sub, mul, inv) == r
            assert max(supp) < sn, f"Weight-6 codeword not contained in shortened prefix [0,{sn})"

        total_improved += 1 + len(data["shortened_codes"])

        # 6. Fail-closed mutation controls (ALL 3 MUST FAIL)
        # Mutation A: replace last point with canonical(pts[0]+pts[1]+pts[2]+pts[3]) -> forced dependent 5-tuple
        mut_dep5 = [list(p) for p in pts]
        comb5 = [add[add[pts[0][c]][pts[1][c]]][add[pts[2][c]][pts[3][c]]] for c in range(r)]
        mut_dep5[-1] = list(norm_vec(comb5, mul, inv))
        ok_mut_a, _, _, wit_a = check_5general(mut_dep5, q, add, mul, inv, add3_cache)
        assert not ok_mut_a and wit_a[0] == "FIVE_TUPLE_DEP", f"Mutation A unexpected result: {ok_mut_a}, {wit_a}"

        # Mutation B: replace last point with canonical(pts[0]+pts[1]+pts[2]) -> forced coplanar 4-tuple
        mut_dep4 = [list(p) for p in pts]
        comb4 = [add[add[pts[0][c]][pts[1][c]]][pts[2][c]] for c in range(r)]
        mut_dep4[-1] = list(norm_vec(comb4, mul, inv))
        ok_mut_b, _, _, wit_b = check_5general(mut_dep4, q, add, mul, inv, add3_cache)
        assert not ok_mut_b and wit_b[0] == "SECANT_COLLISION", f"Mutation B unexpected result: {ok_mut_b}, {wit_b}"

        # Mutation C: duplicate first point onto last slot -> forced duplicate rejection
        mut_dup = [list(p) for p in pts]
        mut_dup[-1] = list(pts[0])
        ok_mut_c, _, _, wit_c = check_5general(mut_dup, q, add, mul, inv, add3_cache)
        assert not ok_mut_c and wit_c[0] == "DUPLICATE", f"Mutation C unexpected result: {ok_mut_c}, {wit_c}"

        print(
            f"[PASS] {entry['space']} -> {entry['code_parameters']} ({entry['oa_parameters']}): "
            f"rank={rk}, {sec_cnt:,} disjoint secants, {plane_cnt:,} plane combos verified "
            f"(== {expected_quints:,} rank-5 quintuples), explicit w=6 in [0,{max(supp)}], "
            f"{len(data['shortened_codes'])} shortened d=6 codes, 3/3 mutation controls rejected"
        )

    assert total_improved == idx["total_codetables_entries_improved"]
    print(f"ALL VERIFICATIONS PASSED ({total_improved} improved codetables.de entries verified).")


if __name__ == "__main__":
    main()
