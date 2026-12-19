# LRAT-Proven Exact Optimal B2 Boolean Circuits for 8 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25421341.svg)](https://doi.org/10.5281/zenodo.25421341)

## Summary

This release provides **8 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `default_core_inv_d4` | ASIACRYPT 2021 DEFAULT-CORE inverse 4-bit S-box | `4x4` | **`11`** (depth `4`) | depth <= 4 | `789,804` steps |
| `default_layer_inv_d4` | ASIACRYPT 2021 DEFAULT-LAYER inverse 4-bit S-box | `4x4` | **`8`** (depth `4`) | depth <= 4 | `27,046` steps |
| `default_layer_inv_unbounded` | ASIACRYPT 2021 DEFAULT-LAYER inverse 4-bit S-box | `4x4` | **`8`** (depth `7`) | unbounded depth | `30,120` steps |
| `default_layer_inv_d3` | ASIACRYPT 2021 DEFAULT-LAYER inverse 4-bit S-box | `4x4` | **`9`** (depth `3`) | depth <= 3 | `65,397` steps |
| `default_layer_d4` | ASIACRYPT 2021 DEFAULT-LAYER 4-bit S-box (DFA-resistant linear-structure layer) | `4x4` | **`8`** (depth `4`) | depth <= 4 | `28,430` steps |
| `default_layer_unbounded` | ASIACRYPT 2021 DEFAULT-LAYER 4-bit S-box (DFA-resistant linear-structure layer) | `4x4` | **`8`** (depth `6`) | unbounded depth | `26,952` steps |
| `default_layer_d3` | ASIACRYPT 2021 DEFAULT-LAYER 4-bit S-box (DFA-resistant linear-structure layer) | `4x4` | **`9`** (depth `3`) | depth <= 3 | `62,717` steps |
| `rectangle_s4_d4` | RECTANGLE (Zhang et al., ePrint 2014/084) 4-bit S-box | `4x4` | **`11`** (depth `4`) | depth <= 4 | `1,186,193` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
