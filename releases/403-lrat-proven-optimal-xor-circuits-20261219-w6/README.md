# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 6 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25418791.svg)](https://doi.org/10.5281/zenodo.25418791)

## Summary

This release provides **6 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf256_x0b_d3` | FIPS 197 §5.3.3 InvMixColumns mul-by-0x0b over GF(2^8)/(0x11b) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (2,447,432 LRAT steps) | `circuits/aes_gf256_x0b_d3_opt15.slp` |
| `aes_gf256_x0e_d3` | FIPS 197 §5.3.3 InvMixColumns mul-by-0x0e over GF(2^8)/(0x11b) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,231,648 LRAT steps) | `circuits/aes_gf256_x0e_d3_opt14.slp` |
| `aria_sb2_aff_inv_d3` | RFC 5794 / KS X 1213 ARIA SB2 inverse 8x8 affine matrix (exact inverse of A2, 256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (299,910 LRAT steps) | `circuits/aria_sb2_aff_inv_d3_opt14.slp` |
| `aria_sb2_aff_d3` | RFC 5794 / KS X 1213 ARIA SB2 forward 8x8 affine matrix (256/256 verified vs official SB2 LUT, c=0xe2, exp=247 mod 0x11b) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (207,394 LRAT steps) | `circuits/aria_sb2_aff_d3_opt14.slp` |
| `grostl_x07_d3` | SHA-3 finalist Grostl MDS mul-by-0x07 over GF(2^8)/(0x11b) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,606,473 LRAT steps) | `circuits/grostl_x07_d3_opt14.slp` |
| `kuznyechik_x94_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0x94 over GF(2^8)/(0x1c3) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,896,255 LRAT steps) | `circuits/kuznyechik_x94_d3_opt14.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
