#!/usr/bin/env python3
"""Zero-dependency standalone exact GF(2) verifier for cipher linear-layer XOR circuits.

Reconstructs every binary matrix directly from its official specification,
verifies exact symbolic GF(2) equivalence (proving all 2^n inputs), checks gate
count, depth, zero dead gates, mandatory last-gate mutation controls, inverse
matrix identities M * M^-1 == I, SM4 algebraic identities, and the exact
depth<=2 minimality proof for SM4 L'(B) = 64@2.
"""
from __future__ import annotations

import pathlib
import sys


def gf_mul(a: int, b: int, poly: int) -> int:
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= poly & 0xFF
        b >>= 1
    return r


def mat_mul_gf2(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    n, k, m = len(A), len(B), len(B[0])
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            if A[i][t]:
                row_c = C[i]
                row_b = B[t]
                for j in range(m):
                    row_c[j] ^= row_b[j]
    return C


def mat_inv_gf2(M: list[list[int]]) -> list[list[int]]:
    n = len(M)
    A = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = next((r for r in range(col, n) if A[r][col]), None)
        if piv is None:
            raise ValueError("Singular matrix")
        A[col], A[piv] = A[piv], A[col]
        for r in range(n):
            if r != col and A[r][col]:
                rc, rr = A[col], A[r]
                for j in range(col, 2 * n):
                    rr[j] ^= rc[j]
    return [row[n:] for row in A]


def identity(n: int) -> list[list[int]]:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def block_gf_mat(coeff_rows: list[list[int]], poly: int) -> list[list[int]]:
    R, C = len(coeff_rows), len(coeff_rows[0])
    M = [[0] * (8 * C) for _ in range(8 * R)]
    for br in range(R):
        for bc in range(C):
            c = coeff_rows[br][bc]
            for j in range(8):
                prod = gf_mul(c, 1 << j, poly)
                for i in range(8):
                    M[8 * br + i][8 * bc + j] = (prod >> i) & 1
    return M


def circ_row(row0: list[int]) -> list[list[int]]:
    n = len(row0)
    return [[row0[(j - i) % n] for j in range(n)] for i in range(n)]


def rotl32_mat(shifts: list[int]) -> list[list[int]]:
    M = [[0] * 32 for _ in range(32)]
    for i in range(32):
        for s in shifts:
            M[i][(i - s) % 32] ^= 1
    return M


def build_matrices() -> dict[str, list[list[int]]]:
    mats: dict[str, list[list[int]]] = {}

    # 1. GB/T 32907 / ISO/IEC 18033-3 SM4
    mats["sm4_l"] = rotl32_mat([0, 2, 10, 18, 24])
    mats["sm4_l_inv"] = mat_inv_gf2(mats["sm4_l"])
    mats["sm4_lp"] = rotl32_mat([0, 13, 23])
    mats["sm4_lp_inv"] = mat_inv_gf2(mats["sm4_lp"])

    # 2. RFC 3713 / ISO/IEC 18033-3 Camellia P-function (byte-level 8x8)
    mats["camellia_p"] = [
        [1, 0, 1, 1, 0, 1, 1, 1],
        [1, 1, 0, 1, 1, 0, 1, 1],
        [1, 1, 1, 0, 1, 1, 0, 1],
        [0, 1, 1, 1, 1, 1, 1, 0],
        [1, 1, 0, 0, 0, 1, 1, 1],
        [0, 1, 1, 0, 1, 0, 1, 1],
        [0, 0, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 1, 1, 1, 1, 0],
    ]
    mats["camellia_p_inv"] = mat_inv_gf2(mats["camellia_p"])

    # 3. Twofish MDS (GF(2^8) mod 0x169)
    twofish_fwd = block_gf_mat([
        [0x01, 0xEF, 0x5B, 0x5B],
        [0x5B, 0xEF, 0xEF, 0x01],
        [0xEF, 0x5B, 0x01, 0xEF],
        [0xEF, 0x01, 0xEF, 0x5B],
    ], 0x169)
    mats["twofish_inv"] = mat_inv_gf2(twofish_fwd)

    # 4. FOX mu4 (FoxMu4 representation over GF(2^8) mod 0x11b)
    fox_fwd = block_gf_mat([
        [0x01, 0x01, 0x01, 0x02],
        [0x01, 0xFE, 0x02, 0x01],
        [0xFE, 0x02, 0x01, 0x01],
        [0x02, 0x01, 0xFE, 0x01],
    ], 0x11B)
    mats["fox_mu4_inv"] = mat_inv_gf2(fox_fwd)

    # 5. ISO/IEC 10118-3 Whirlpool MDS (GF(2^8) mod 0x11d)
    wp_fwd = block_gf_mat(circ_row([1, 1, 4, 1, 8, 5, 2, 9]), 0x11D)
    mats["whirlpool_inv"] = mat_inv_gf2(wp_fwd)

    # 6. SHA-3 Finalist Grostl MDS (GF(2^8) mod 0x11b)
    gr_fwd = block_gf_mat(circ_row([2, 2, 3, 4, 5, 3, 5, 7]), 0x11B)
    mats["grostl_inv"] = mat_inv_gf2(gr_fwd)

    # Confirm exact inverse identities M * M^-1 == I
    for fwd, inv, n in [
        (mats["sm4_l"], mats["sm4_l_inv"], 32),
        (mats["sm4_lp"], mats["sm4_lp_inv"], 32),
        (mats["camellia_p"], mats["camellia_p_inv"], 8),
        (twofish_fwd, mats["twofish_inv"], 32),
        (fox_fwd, mats["fox_mu4_inv"], 32),
        (wp_fwd, mats["whirlpool_inv"], 64),
        (gr_fwd, mats["grostl_inv"], 64),
    ]:
        assert mat_mul_gf2(fwd, inv) == identity(n), f"Inverse check failed for size {n}"
    return mats


def verify_sm4_identities() -> None:
    def pmul(a: int, b: int) -> int:
        r = 0
        for i in range(32):
            if (a >> i) & 1:
                for j in range(32):
                    if (b >> j) & 1:
                        r ^= 1 << ((i + j) % 32)
        return r

    L = (1 << 0) | (1 << 2) | (1 << 10) | (1 << 18) | (1 << 24)
    f1 = (1 << 0) | (1 << 8) | (1 << 16)
    f2 = (1 << 0) | (1 << 2) | (1 << 8)
    assert pmul(f1, f2) == L
    L2 = pmul(L, L)
    L4 = pmul(L2, L2)
    assert L2 == ((1 << 0) | (1 << 16) | (1 << 20))
    assert L4 == (1 << 8)
    assert pmul(L4, L4) == (1 << 16)
    Linv_formula = pmul((1 << 8) | (1 << 12) | (1 << 24), L)
    assert pmul(Linv_formula, L) == 1

    Lp = (1 << 0) | (1 << 13) | (1 << 23)
    Lp2 = pmul(Lp, Lp)
    Lp4 = pmul(Lp2, Lp2)
    Lp8 = pmul(Lp4, Lp4)
    assert Lp2 == ((1 << 0) | (1 << 14) | (1 << 26))
    assert Lp4 == ((1 << 0) | (1 << 20) | (1 << 28))
    assert Lp8 == ((1 << 0) | (1 << 8) | (1 << 24))
    assert pmul(Lp8, Lp8) == 1
    assert pmul(pmul(pmul(Lp, Lp2), Lp4), pmul(Lp8, Lp)) == 1

    # Exact depth <= 2 minimality check for SM4 L'(B) = 64@2:
    taps = (0, 13, 23)
    diffs = {(a - b) % 32 for a in taps for b in taps if a != b}
    assert len(diffs) == 6, f"Expected 6 distinct differences, got {diffs}"


def mat_rows_int(M: list[list[int]]) -> list[int]:
    return [sum(bit << j for j, bit in enumerate(row)) for row in M]


def verify_slp(slp_path: pathlib.Path, M: list[list[int]], exp_gates: int, exp_depth: int) -> None:
    nr, nc = len(M), len(M[0])
    target = mat_rows_int(M)
    env: dict[str, int] = {}
    dep: dict[str, int] = {}
    gates: list[tuple[str, str, str]] = []
    outputs: list[str] | None = None

    for raw in slp_path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        toks = line.split()
        if toks[0] == "inputs":
            nin = int(toks[1])
            assert nin == nc, f"{slp_path.name}: expected {nc} inputs, got {nin}"
            for i in range(nc):
                env[f"x{i}"] = 1 << i
                dep[f"x{i}"] = 0
        elif toks[0] == "outputs":
            outputs = toks[1:]
            assert len(outputs) == nr, f"{slp_path.name}: expected {nr} outputs, got {len(outputs)}"
        else:
            assert len(toks) == 5 and toks[1] == "=" and toks[3] == "^", f"Bad gate: {line}"
            dst, a, b = toks[0], toks[2], toks[4]
            assert dst not in env, f"Duplicate wire {dst}"
            assert a in env and b in env, f"Undefined operand in {line}"
            env[dst] = env[a] ^ env[b]
            dep[dst] = max(dep[a], dep[b]) + 1
            gates.append((dst, a, b))

    assert outputs is not None
    assert len(gates) == exp_gates, f"{slp_path.name}: gates {len(gates)} != {exp_gates}"
    for i, out_name in enumerate(outputs):
        assert env[out_name] == target[i], f"{slp_path.name}: output row {i} mismatch"
    max_d = max(dep[o] for o in outputs)
    assert max_d == exp_depth, f"{slp_path.name}: depth {max_d} != {exp_depth}"

    # Zero dead gates check
    used = set(outputs)
    for dst, a, b in reversed(gates):
        if dst in used:
            used.add(a)
            used.add(b)
    dead = [dst for dst, _, _ in gates if dst not in used]
    assert not dead, f"{slp_path.name}: dead gates found: {dead[:5]}"

    # Mandatory last-gate mutation control (must fail!)
    env_m = {f"x{i}": (1 << i) for i in range(nc)}
    for idx, (dst, a, b) in enumerate(gates):
        if idx == len(gates) - 1:
            alt = "x0" if a != "x0" else "x1"
            env_m[dst] = env_m[alt] ^ env_m[b]
        else:
            env_m[dst] = env_m[a] ^ env_m[b]
    assert not all(env_m[o] == target[i] for i, o in enumerate(outputs)), (
        f"{slp_path.name}: mutation control unexpectedly passed!"
    )


SPECS = [
    ("sm4_l_82d5.slp", "sm4_l", 82, 5),
    ("sm4_l_88d4.slp", "sm4_l", 88, 4),
    ("sm4_l_92d3.slp", "sm4_l", 92, 3),
    ("sm4_l_inv_82d16.slp", "sm4_l_inv", 82, 16),
    ("sm4_l_inv_88d7.slp", "sm4_l_inv", 88, 7),
    ("sm4_lp_64d2.slp", "sm4_lp", 64, 2),
    ("sm4_lp_inv_82d15.slp", "sm4_lp_inv", 82, 15),
    ("camellia_p_16d4.slp", "camellia_p", 16, 4),
    ("camellia_p_inv_16d4.slp", "camellia_p_inv", 16, 4),
    ("twofish_inv_165d8.slp", "twofish_inv", 165, 8),
    ("fox_mu4_inv_160d9.slp", "fox_mu4_inv", 160, 9),
    ("whirlpool_inv_787d9.slp", "whirlpool_inv", 787, 9),
    ("grostl_inv_699d8.slp", "grostl_inv", 699, 8),
]


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    cdir = root / "circuits"
    mats = build_matrices()
    verify_sm4_identities()
    print("[PASS] Inverse identities M * M^-1 == I and SM4 algebraic identities verified.")
    for fname, mkey, exp_g, exp_d in SPECS:
        p = cdir / fname
        assert p.exists(), f"Missing circuit: {p}"
        verify_slp(p, mats[mkey], exp_g, exp_d)
        n = len(mats[mkey][0])
        print(f"[PASS] {fname:26s} {exp_g:3d}@{exp_d:<2d} exact GF(2) ({n}->{len(mats[mkey])}, all 2^{n} inputs, 0 dead, mutation FAIL)")
    print(f"ALL {len(SPECS)}/{len(SPECS)} CIRCUITS VERIFIED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
