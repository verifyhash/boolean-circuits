# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 18 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25425509.svg)](https://doi.org/10.5281/zenodo.25425509)

## Summary

This release provides **18 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `camellia_s1_f_inv_d3` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse input linear map f^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (107,547 LRAT steps) | `circuits/camellia_s1_f_inv_d3_opt14.slp` |
| `camellia_s1_f_inv_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse input linear map f^-1 (256/256 verified) | **8 XOR** | unbounded depth (realized `8`) | `7` UNSAT (1,348 LRAT steps) | `circuits/camellia_s1_f_inv_unbounded_opt8.slp` |
| `camellia_s1_f_d2` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 input linear map f (256/256 verified) | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (1,716 LRAT steps) | `circuits/camellia_s1_f_d2_opt8.slp` |
| `camellia_s1_f_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 input linear map f (256/256 verified) | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (1,716 LRAT steps) | `circuits/camellia_s1_f_unbounded_opt8.slp` |
| `camellia_s1_h_inv_d3` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse output linear map h^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (28,098 LRAT steps) | `circuits/camellia_s1_h_inv_d3_opt12.slp` |
| `camellia_s1_h_inv_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse output linear map h^-1 (256/256 verified) | **8 XOR** | unbounded depth (realized `8`) | `7` UNSAT (1,555 LRAT steps) | `circuits/camellia_s1_h_inv_unbounded_opt8.slp` |
| `camellia_s1_h_d2` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 output linear map h (256/256 verified) | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (3,043 LRAT steps) | `circuits/camellia_s1_h_d2_opt8.slp` |
| `camellia_s1_h_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 output linear map h (256/256 verified) | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (3,043 LRAT steps) | `circuits/camellia_s1_h_unbounded_opt8.slp` |
| `camellia_s1_iso_inv_d3` | RFC 3713 / NTT Camellia SBOX1 inverse tower-field basis isomorphism GF(2^8)/(0x169) -> GF(2^4)[a] | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (2,585 LRAT steps) | `circuits/camellia_s1_iso_inv_d3_opt9.slp` |
| `camellia_s1_iso_inv_unbounded` | RFC 3713 / NTT Camellia SBOX1 inverse tower-field basis isomorphism GF(2^8)/(0x169) -> GF(2^4)[a] | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (18,793 LRAT steps) | `circuits/camellia_s1_iso_inv_unbounded_opt9.slp` |
| `camellia_s1_iso_d2` | RFC 3713 / NTT Camellia SBOX1 tower-field basis isomorphism GF(2^4)[a] -> GF(2^8)/(0x169) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (25 LRAT steps) | `circuits/camellia_s1_iso_d2_opt9.slp` |
| `camellia_s1_iso_d3` | RFC 3713 / NTT Camellia SBOX1 tower-field basis isomorphism GF(2^4)[a] -> GF(2^8)/(0x169) | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (2,443 LRAT steps) | `circuits/camellia_s1_iso_d3_opt9.slp` |
| `camellia_s1_iso_unbounded` | RFC 3713 / NTT Camellia SBOX1 tower-field basis isomorphism GF(2^4)[a] -> GF(2^8)/(0x169) | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (38,692 LRAT steps) | `circuits/camellia_s1_iso_unbounded_opt9.slp` |
| `camellia_s1_lin_in_d3` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 composite input map L_in = iso o f (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (196,384 LRAT steps) | `circuits/camellia_s1_lin_in_d3_opt13.slp` |
| `camellia_s1_lin_out_inv_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse composite output map L_out^-1 (256/256 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (211,353 LRAT steps) | `circuits/camellia_s1_lin_out_inv_unbounded_opt10.slp` |
| `camellia_s1_lin_out_inv_d3` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 inverse composite output map L_out^-1 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (72,803 LRAT steps) | `circuits/camellia_s1_lin_out_inv_d3_opt11.slp` |
| `camellia_s1_lin_out_d3` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 composite output map L_out = h o iso^-1 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (41,440 LRAT steps) | `circuits/camellia_s1_lin_out_d3_opt10.slp` |
| `camellia_s1_lin_out_unbounded` | RFC 3713 / ISO/IEC 18033-3 Camellia SBOX1 composite output map L_out = h o iso^-1 (256/256 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (406,580 LRAT steps) | `circuits/camellia_s1_lin_out_unbounded_opt10.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
