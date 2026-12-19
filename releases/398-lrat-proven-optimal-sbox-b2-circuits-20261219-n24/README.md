# LRAT-Proven Exact Optimal B2 Boolean Circuits for 24 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415632.svg)](https://doi.org/10.5281/zenodo.25415632)

## Summary

This release provides **24 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gift_inv_s4_unbounded` | CHES 2017 GIFT-64/128 4-bit S-box inverse | `4x4` | **`10`** (depth `6`) | unbounded depth | `313,986` steps |
| `lblock_s0_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S0 inverse | `4x4` | **`10`** (depth `10`) | unbounded depth | `597,827` steps |
| `lblock_s0_unbounded` | ACNS 2011 LBlock 4-bit S-box S0 E9F0D4AB128376C5 | `4x4` | **`10`** (depth `8`) | unbounded depth | `250,406` steps |
| `lblock_s1_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S1 inverse | `4x4` | **`10`** (depth `8`) | unbounded depth | `580,957` steps |
| `lblock_s1_unbounded` | ACNS 2011 LBlock 4-bit S-box S1 | `4x4` | **`10`** (depth `7`) | unbounded depth | `370,911` steps |
| `lblock_s2_unbounded` | ACNS 2011 LBlock 4-bit S-box S2 | `4x4` | **`10`** (depth `7`) | unbounded depth | `409,571` steps |
| `lblock_s3_unbounded` | ACNS 2011 LBlock 4-bit S-box S3 | `4x4` | **`10`** (depth `7`) | unbounded depth | `252,785` steps |
| `lblock_s4_unbounded` | ACNS 2011 LBlock 4-bit S-box S4 | `4x4` | **`10`** (depth `7`) | unbounded depth | `243,189` steps |
| `lblock_s5_unbounded` | ACNS 2011 LBlock 4-bit S-box S5 | `4x4` | **`10`** (depth `7`) | unbounded depth | `420,287` steps |
| `lblock_s6_unbounded` | ACNS 2011 LBlock 4-bit S-box S6 | `4x4` | **`10`** (depth `8`) | unbounded depth | `269,993` steps |
| `lblock_s7_unbounded` | ACNS 2011 LBlock 4-bit S-box S7 | `4x4` | **`10`** (depth `6`) | unbounded depth | `240,077` steps |
| `piccolo_inv_s4_unbounded` | CHES 2011 Piccolo 4-bit S-box inverse | `4x4` | **`8`** (depth `8`) | unbounded depth | `12,819` steps |
| `piccolo_s4_d4` | CHES 2011 Piccolo 4-bit S-box E4B238091A7F6C5D | `4x4` | **`8`** (depth `4`) | depth <= 4 | `12,372` steps |
| `piccolo_s4_unbounded` | CHES 2011 Piccolo 4-bit S-box E4B238091A7F6C5D | `4x4` | **`8`** (depth `4`) | unbounded depth | `13,898` steps |
| `pride_prost_s4_unbounded` | CRYPTO 2014 PRIDE / CAESAR Prost involutory 4-bit S-box 048F15E927ACBD63 | `4x4` | **`8`** (depth `6`) | unbounded depth | `19,947` steps |
| `pride_prost_s4_d4` | CRYPTO 2014 PRIDE / CAESAR Prost involutory 4-bit S-box 048F15E927ACBD63 | `4x4` | **`9`** (depth `4`) | depth <= 4 | `108,308` steps |
| `printcipher_inv_s3_d2` | CHES 2010 PRINTcipher 3-bit S-box inverse | `3x3` | **`6`** (depth `2`) | depth <= 2 | `656` steps |
| `printcipher_inv_s3_unbounded` | CHES 2010 PRINTcipher 3-bit S-box inverse | `3x3` | **`6`** (depth `4`) | unbounded depth | `1,372` steps |
| `pyjamask96_inv_s3_d2` | NIST LWC Round 2 Pyjamask-96 S3 inverse | `3x3` | **`6`** (depth `2`) | depth <= 2 | `816` steps |
| `pyjamask96_inv_s3_unbounded` | NIST LWC Round 2 Pyjamask-96 S3 inverse | `3x3` | **`6`** (depth `6`) | unbounded depth | `1,902` steps |
| `sea_inv_s3_unbounded` | SEA 3-bit S-box inverse | `3x3` | **`6`** (depth `4`) | unbounded depth | `1,228` steps |
| `sea_inv_s3_d2` | SEA 3-bit S-box inverse | `3x3` | **`7`** (depth `2`) | depth <= 2 | `1,684` steps |
| `skinny4_inv_s4_unbounded` | CRYPTO 2016 SKINNY-64 / CRAFT 4-bit S-box inverse | `4x4` | **`8`** (depth `8`) | unbounded depth | `15,713` steps |
| `skinny4_s4_d4` | CRYPTO 2016 SKINNY-64 / ToSC 2019 CRAFT 4-bit S-box C6901A2B385D4E7F | `4x4` | **`8`** (depth `4`) | depth <= 4 | `17,277` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
