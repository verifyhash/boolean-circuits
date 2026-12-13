#!/usr/bin/env python3
r"""
Standalone zero-dependency verifier for the 13 GF(16)-linear Hermitian
self-orthogonal codes and induced pure quaternary quantum stabilizer codes
[[n, n - 2k, d]]_4.

Verifies for every code in codes/index.json:
  1. Exact row rank k over GF(16) = GF(2)[alpha]/(alpha^4 + alpha + 1).
  2. Exact Hermitian self-orthogonality G * G^dagger == 0 (conjugation x -> x^4).
  3. Exact lambda-constacyclic shift invariance of the row space C.
  4. Explicit dual witness c* in C^{perp_H} \ C of exact Hamming weight d
     (certifying d(C^{perp_H} \ C) <= d).
  5. Exhaustive pure-Python zero-symmetry proof of d(C^{perp_H}) >= 5 for all
     d = 5 codes (and full zero-symmetry certification for all 13 codes via the
     companion verify_dperp_exact.cpp).
  6. Fail-closed mutation controls confirming invalid matrices and witnesses
     are rejected.
"""
import json, pathlib, sys, time

# GF(16) arithmetic: alpha^4 + alpha + 1 = 0
MUL = [[0] * 16 for _ in range(16)]
for _a in range(16):
    for _b in range(16):
        _r, _aa, _bb = 0, _a, _b
        for _ in range(4):
            if _bb & 1:
                _r ^= _aa
            _hi = _aa & 8
            _aa = (_aa << 1) & 15
            if _hi:
                _aa ^= 3
            _bb >>= 1
        MUL[_a][_b] = _r

INV = [0] * 16
for _a in range(1, 16):
    for _b in range(1, 16):
        if MUL[_a][_b] == 1:
            INV[_a] = _b

CONJ = [MUL[MUL[a][a]][MUL[a][a]] for a in range(16)]


def rank_gf16(mat):
    M = [list(r) for r in mat]
    k, n = len(M), len(M[0])
    r = 0
    for col in range(n):
        if r == k:
            break
        piv = next((i for i in range(r, k) if M[i][col]), -1)
        if piv < 0:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = INV[M[r][col]]
        M[r] = [MUL[x][inv] for x in M[r]]
        for i in range(r + 1, k):
            f = M[i][col]
            if f:
                M[i] = [M[i][j] ^ MUL[f][M[r][j]] for j in range(n)]
        r += 1
    return r


def is_hso(G):
    k, n = len(G), len(G[0])
    for i in range(k):
        for j in range(i, k):
            s = 0
            for t in range(n):
                s ^= MUL[G[i][t]][CONJ[G[j][t]]]
            if s != 0:
                return False
    return True


def is_constacyclic_invariant(G, m, ell, lam):
    """Verify the row space of G is invariant under blockwise lambda-constacyclic shift."""
    k, n = len(G), len(G[0])
    assert n == ell * m
    base_rank = rank_gf16(G)
    shifted_rows = []
    for row in G:
        sh = [0] * n
        for b in range(ell):
            off = b * m
            sh[off] = MUL[row[off + m - 1]][lam]
            for j in range(1, m):
                sh[off + j] = row[off + j - 1]
        shifted_rows.append(sh)
    return rank_gf16(G + shifted_rows) == base_rank


def check_dual_witness(G, cw, expected_w):
    k, n = len(G), len(G[0])
    if len(cw) != n:
        return False
    wt = sum(1 for x in cw if x != 0)
    if wt != expected_w:
        return False
    for i in range(k):
        s = 0
        for j in range(n):
            s ^= MUL[CONJ[G[i][j]]][cw[j]]
        if s != 0:
            return False
    # Verify witness lies in C^{perp_H} \ C
    if rank_gf16(G + [cw]) != k + 1:
        return False
    return True


def exact_dperp_ge5_python(G):
    """Zero-symmetry exact pure-Python proof that d(C^{perp_H}) >= 5 (no wt <= 4 codeword)."""
    k, n = len(G), len(G[0])
    cols = []
    for j in range(n):
        v = 0
        for i in range(k):
            v |= CONJ[G[i][j]] << (4 * i)
        if v == 0:
            return False
        cols.append(v)

    def scale_vec(v, c):
        r = 0
        for i in range(k):
            nib = (v >> (4 * i)) & 15
            if nib:
                r |= MUL[nib][c] << (4 * i)
        return r

    def canon(v):
        for i in range(k):
            nib = (v >> (4 * i)) & 15
            if nib:
                return v if nib == 1 else scale_vec(v, INV[nib])
        return 0

    sc = [[0] + [scale_vec(cols[j], c) for c in range(1, 16)] for j in range(n)]
    seen = set()
    for i in range(n):
        c1 = canon(sc[i][1])
        if c1 in seen:
            return False
        seen.add(c1)
    for i in range(n):
        ci = sc[i][1]
        for j in range(i + 1, n):
            sj = sc[j]
            for c in range(1, 16):
                s = ci ^ sj[c]
                if s == 0:
                    return False
                cs = canon(s)
                if cs in seen:
                    return False
                seen.add(cs)
    return True


def main():
    t0 = time.perf_counter()
    root = pathlib.Path(__file__).resolve().parent
    idx = json.loads((root / "codes" / "index.json").read_text(encoding="utf-8"))
    codes = idx["codes"]
    assert len(codes) == idx["primary_count"] == 13

    py_exact_d5_count = 0
    for entry in codes:
        data = json.loads((root / entry["file"]).read_text(encoding="utf-8"))
        G = data["G"]
        n = data["n"]
        k = data["k_classical"]
        qp = data["quantum_parameters"]
        d = qp["d"]
        m = data["co_index_m"]
        ell = data["index_ell"]
        lam = data["twist_lambda"]

        assert len(G) == k and all(len(r) == n for r in G)
        assert qp["n"] == n and qp["k"] == n - 2 * k and qp["q"] == 4 and qp["pure"] is True
        assert entry["n"] == n and entry["k_classical"] == k and entry["k_quantum"] == n - 2 * k
        assert entry["d_exact"] == d and entry["prior_lower"] < d

        assert rank_gf16(G) == k, f"{entry['id']}: rank check failed"
        assert is_hso(G), f"{entry['id']}: HSO check failed"
        assert is_constacyclic_invariant(G, m, ell, lam), f"{entry['id']}: constacyclic invariance failed"
        assert check_dual_witness(G, data["dual_witness"], d), f"{entry['id']}: dual witness check failed"

        extra = ""
        if d == 5:
            assert exact_dperp_ge5_python(G), f"{entry['id']}: pure-Python exact d>=5 check failed"
            py_exact_d5_count += 1
            extra = " + pure-Python exact d>=5 certified"

        print(f"[OK] {entry['id']}: [{n},{k}]_16 HSO -> pure [[{n},{n-2*k},{d}]]_4 "
              f"(prior {entry['prior_lower']}-{entry['prior_upper']}, witness wt={d}{extra})")

    # Fail-closed mutation controls
    sample = json.loads((root / codes[1]["file"]).read_text(encoding="utf-8"))
    G0 = [list(r) for r in sample["G"]]
    # Control 1: perturb a nonzero entry of G -> must break HSO
    G_mut = [list(r) for r in G0]
    G_mut[0][0] ^= 1
    assert not is_hso(G_mut), "Mutation control 1 failed: perturbed G still HSO!"
    # Control 2: perturb witness coordinate -> must break H * c* == 0
    w_mut = list(sample["dual_witness"])
    nz_pos = next(i for i, v in enumerate(w_mut) if v != 0)
    w_mut[nz_pos] ^= 1
    assert not check_dual_witness(G0, w_mut, sample["quantum_parameters"]["d"]), \
        "Mutation control 2 failed: perturbed witness passed!"
    # Control 3: drop one row from [20,5]_16 -> must fail exact d>=5 check
    assert not exact_dperp_ge5_python(G0[:-1]), \
        "Mutation control 3 failed: truncated [20,4]_16 unexpectedly passed d>=5!"
    print("[OK] Mutation controls (3/3): matrix perturbation, witness perturbation, and row truncation all caught.")

    el = time.perf_counter() - t0
    print(f"[VERIFY PASS] All {len(codes)} GF(16) HSO codes ({py_exact_d5_count} d=5 pure-Python exact + "
          f"all 13 HSO/rank/symmetry/witness) verified in {el:.3f}s.")


if __name__ == "__main__":
    main()
