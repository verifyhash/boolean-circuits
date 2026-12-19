# LRAT-Proven Exact Optimal B2 Boolean Circuits for 11 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25422376.svg)](https://doi.org/10.5281/zenodo.25422376)

## Summary

This release provides **11 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `baksheesh_s4_inv_d3` | BAKSHEESH (IEEE / IACR, 2023) inverse 4-bit S-box | `4x4` | **`10`** (depth `3`) | depth <= 3 | `105,278` steps |
| `baksheesh_s4_inv_d4` | BAKSHEESH (IEEE / IACR, 2023) inverse 4-bit S-box | `4x4` | **`10`** (depth `3`) | depth <= 4 | `259,733` steps |
| `baksheesh_s4_d3` | BAKSHEESH (IEEE / IACR, 2023) 4-bit S-box | `4x4` | **`10`** (depth `3`) | depth <= 3 | `94,162` steps |
| `baksheesh_s4_d4` | BAKSHEESH (IEEE / IACR, 2023) 4-bit S-box | `4x4` | **`10`** (depth `3`) | depth <= 4 | `324,975` steps |
| `clyde128_s4_inv_unbounded` | NIST LWC Round-2 Spook / Clyde-128 inverse 4-bit S-box | `4x4` | **`8`** (depth `8`) | unbounded depth | `20,677` steps |
| `clyde128_s4_d4` | NIST LWC Round-2 Spook / Clyde-128 4-bit S-box | `4x4` | **`8`** (depth `4`) | depth <= 4 | `21,580` steps |
| `clyde128_s4_unbounded` | NIST LWC Round-2 Spook / Clyde-128 4-bit S-box | `4x4` | **`8`** (depth `4`) | unbounded depth | `24,769` steps |
| `roadrunner_s4_inv_d4` | RoadRunneR (Baysal-Sahin, LightSec 2015) inverse 4-bit S-box | `4x4` | **`8`** (depth `4`) | depth <= 4 | `15,918` steps |
| `roadrunner_s4_inv_unbounded` | RoadRunneR (Baysal-Sahin, LightSec 2015) inverse 4-bit S-box | `4x4` | **`8`** (depth `8`) | unbounded depth | `18,663` steps |
| `roadrunner_s4_d4` | RoadRunneR (Baysal-Sahin, LightSec 2015) 4-bit S-box | `4x4` | **`8`** (depth `4`) | depth <= 4 | `21,660` steps |
| `roadrunner_s4_unbounded` | RoadRunneR (Baysal-Sahin, LightSec 2015) 4-bit S-box | `4x4` | **`8`** (depth `6`) | unbounded depth | `22,333` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
