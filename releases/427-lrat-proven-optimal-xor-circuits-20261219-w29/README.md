# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 29 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25430674.svg)](https://doi.org/10.5281/zenodo.25430674)

## Summary

This release provides **29 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_frob1_d2` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (14 LRAT steps) | `circuits/aes_frob1_d2_opt10.slp` |
| `aes_frob1_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (4,410 LRAT steps) | `circuits/aes_frob1_d3_opt10.slp` |
| `aes_frob1_unbounded` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (162,939 LRAT steps) | `circuits/aes_frob1_unbounded_opt10.slp` |
| `aes_frob2_unbounded` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **11 XOR** | unbounded depth (realized `7`) | `10` UNSAT (206,970 LRAT steps) | `circuits/aes_frob2_unbounded_opt11.slp` |
| `aes_frob2_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (154,628 LRAT steps) | `circuits/aes_frob2_d3_opt13.slp` |
| `aes_frob3_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (213,602 LRAT steps) | `circuits/aes_frob3_d3_opt12.slp` |
| `aes_frob3_d2` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (51 LRAT steps) | `circuits/aes_frob3_d2_opt14.slp` |
| `aes_frob4_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (354,344 LRAT steps) | `circuits/aes_frob4_d3_opt13.slp` |
| `aes_frob5_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (410,363 LRAT steps) | `circuits/aes_frob5_d3_opt13.slp` |
| `aes_frob5_d2` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (71 LRAT steps) | `circuits/aes_frob5_d2_opt14.slp` |
| `aes_frob6_unbounded` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (116,333 LRAT steps) | `circuits/aes_frob6_unbounded_opt11.slp` |
| `aes_frob6_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (292,128 LRAT steps) | `circuits/aes_frob6_d3_opt13.slp` |
| `aes_frob7_d2` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (21 LRAT steps) | `circuits/aes_frob7_d2_opt10.slp` |
| `aes_frob7_d3` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (11,560 LRAT steps) | `circuits/aes_frob7_d3_opt10.slp` |
| `aes_frob7_unbounded` | FIPS 197 AES GF(2^8)/(0x11B) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (89,008 LRAT steps) | `circuits/aes_frob7_unbounded_opt10.slp` |
| `aria_s2_aesni_m2_inv_d3` | RFC 5794 / KS X 1213 ARIA S2-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (110,722 LRAT steps) | `circuits/aria_s2_aesni_m2_inv_d3_opt13.slp` |
| `aria_s2_aesni_m2_d3` | RFC 5794 / KS X 1213 ARIA S2-via-AES-NI output bridge M2 = A_ARIA2 o Frob^3 o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (68,907 LRAT steps) | `circuits/aria_s2_aesni_m2_d3_opt12.slp` |
| `camellia_frob1_d2` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (40 LRAT steps) | `circuits/camellia_frob1_d2_opt11.slp` |
| `camellia_frob1_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (4,644 LRAT steps) | `circuits/camellia_frob1_d3_opt9.slp` |
| `camellia_frob1_unbounded` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (15,949 LRAT steps) | `circuits/camellia_frob1_unbounded_opt9.slp` |
| `camellia_frob2_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (69,612 LRAT steps) | `circuits/camellia_frob2_d3_opt11.slp` |
| `camellia_frob3_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (258,079 LRAT steps) | `circuits/camellia_frob3_d3_opt12.slp` |
| `camellia_frob4_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (44,787 LRAT steps) | `circuits/camellia_frob4_d3_opt12.slp` |
| `camellia_frob5_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (118,409 LRAT steps) | `circuits/camellia_frob5_d3_opt11.slp` |
| `camellia_frob6_d2` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (21 LRAT steps) | `circuits/camellia_frob6_d2_opt11.slp` |
| `camellia_frob6_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (106,147 LRAT steps) | `circuits/camellia_frob6_d3_opt11.slp` |
| `camellia_frob7_d2` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (43 LRAT steps) | `circuits/camellia_frob7_d2_opt10.slp` |
| `camellia_frob7_d3` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (3,261 LRAT steps) | `circuits/camellia_frob7_d3_opt9.slp` |
| `camellia_frob7_unbounded` | RFC 3713 / ISO Camellia GF(2^8)/(0x169) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (26,307 LRAT steps) | `circuits/camellia_frob7_unbounded_opt9.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
