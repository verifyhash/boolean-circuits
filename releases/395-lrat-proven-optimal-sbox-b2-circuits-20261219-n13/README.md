# LRAT-Proven Exact Optimal B2 Boolean Circuits for 13 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415009.svg)](https://doi.org/10.5281/zenodo.25415009)

## Summary

This release provides **13 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gift_s4_unbounded` | CHES 2017 GIFT-64/128 4-bit S-box 1A4C6F392DB7508E | `4x4` | **`10`** (depth `8`) | unbounded depth | `426,252` steps |
| `keccak_chi5_d2` | FIPS 202 SHA-3 / Keccak 5-bit chi_5: y_i = x_i ^ ((~x_{i+1}) & x_{i+2}) | `5x5` | **`10`** (depth `2`) | depth <= 2 | `25,428` steps |
| `keccak_chi5_unbounded` | FIPS 202 SHA-3 / Keccak 5-bit chi_5: y_i = x_i ^ ((~x_{i+1}) & x_{i+2}) | `5x5` | **`10`** (depth `4`) | unbounded depth | `209,601` steps |
| `noekeon_s4_unbounded` | NESSIE NOEKEON 4-bit S-box 7A2C48F0591E3DB6 | `4x4` | **`10`** (depth `7`) | unbounded depth | `348,565` steps |
| `printcipher_s3_d2` | CHES 2010 PRINTcipher 3-bit S-box [0,1,3,6,7,4,5,2] | `3x3` | **`6`** (depth `2`) | depth <= 2 | `1,121` steps |
| `printcipher_s3_unbounded` | CHES 2010 PRINTcipher 3-bit S-box [0,1,3,6,7,4,5,2] | `3x3` | **`6`** (depth `4`) | unbounded depth | `4,902` steps |
| `pyjamask96_s3_d2` | NIST LWC Round 2 Pyjamask-96 S3 [1,3,6,5,2,4,7,0] | `3x3` | **`6`** (depth `2`) | depth <= 2 | `1,856` steps |
| `pyjamask96_s3_unbounded` | NIST LWC Round 2 Pyjamask-96 S3 [1,3,6,5,2,4,7,0] | `3x3` | **`6`** (depth `6`) | unbounded depth | `4,462` steps |
| `sea_s3_unbounded` | SEA (Scalable Encryption Algorithm) 3-bit S-box [0,5,6,7,4,3,1,2] | `3x3` | **`6`** (depth `6`) | unbounded depth | `2,479` steps |
| `sea_s3_d2` | SEA (Scalable Encryption Algorithm) 3-bit S-box [0,5,6,7,4,3,1,2] | `3x3` | **`7`** (depth `2`) | depth <= 2 | `2,989` steps |
| `skinny4_s4_unbounded` | CRYPTO 2016 SKINNY-64 / ToSC 2019 CRAFT 4-bit S-box C6901A2B385D4E7F | `4x4` | **`8`** (depth `4`) | unbounded depth | `15,134` steps |
| `xoodyak_chi3_d2` | NIST LWC Finalist Xoodyak 3-bit nonlinear layer chi_3: y_i = x_i ^ ((~x_{i+1}) & x_{i+2}) | `3x3` | **`6`** (depth `2`) | depth <= 2 | `1,474` steps |
| `xoodyak_chi3_unbounded` | NIST LWC Finalist Xoodyak 3-bit nonlinear layer chi_3: y_i = x_i ^ ((~x_{i+1}) & x_{i+2}) | `3x3` | **`6`** (depth `6`) | unbounded depth | `3,903` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
