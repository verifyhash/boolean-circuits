# LRAT-Proven Exact Optimal B2 Boolean Circuits for 5 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25422156.svg)](https://doi.org/10.5281/zenodo.25422156)

## Summary

This release provides **5 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `default_core_inv_d3` | ASIACRYPT 2021 DEFAULT-CORE inverse 4-bit S-box (Baksi et al.) | `4x4` | **`12`** (depth `3`) | depth <= 3 | `647,895` steps |
| `default_core_d4` | ASIACRYPT 2021 DEFAULT-CORE 4-bit S-box (Baksi et al.) | `4x4` | **`11`** (depth `4`) | depth <= 4 | `1,498,843` steps |
| `default_core_d3` | ASIACRYPT 2021 DEFAULT-CORE 4-bit S-box (Baksi et al.) | `4x4` | **`12`** (depth `3`) | depth <= 3 | `1,105,804` steps |
| `knot_s4_d4` | NIST LWC Round-2 KNOT 4-bit S-box | `4x4` | **`11`** (depth `4`) | depth <= 4 | `1,382,392` steps |
| `pyjamask128_s4_inv_unbounded` | NIST LWC Round-2 Pyjamask-128 inverse 4-bit S-box | `4x4` | **`10`** (depth `8`) | unbounded depth | `276,179` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
