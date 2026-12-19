# LRAT-Proven Exact Optimal B2 Boolean Circuits for 2 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25425117.svg)](https://doi.org/10.5281/zenodo.25425117)

## Summary

This release provides **2 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `lblock_s0_inv_d4` | LBlock (Wu-Zhang, ACNS 2011) inverse 4-bit S-box S0^-1 | `4x4` | **`11`** (depth `4`) | depth <= 4 | `1,904,098` steps |
| `lblock_s7_inv_d4` | LBlock (Wu-Zhang, ACNS 2011) inverse 4-bit S-box S7^-1 | `4x4` | **`11`** (depth `4`) | depth <= 4 | `1,990,610` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
