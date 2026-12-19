# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 17 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25431018.svg)](https://doi.org/10.5281/zenodo.25431018)

## Summary

This release provides **17 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `sm4_frob1_d2` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (24 LRAT steps) | `circuits/sm4_frob1_d2_opt10.slp` |
| `sm4_frob1_d3` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (1,508 LRAT steps) | `circuits/sm4_frob1_d3_opt9.slp` |
| `sm4_frob1_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (17,690 LRAT steps) | `circuits/sm4_frob1_unbounded_opt9.slp` |
| `sm4_frob2_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (245,292 LRAT steps) | `circuits/sm4_frob2_unbounded_opt11.slp` |
| `sm4_frob3_d3` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (232,777 LRAT steps) | `circuits/sm4_frob3_d3_opt13.slp` |
| `sm4_frob4_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (157,241 LRAT steps) | `circuits/sm4_frob4_unbounded_opt11.slp` |
| `sm4_frob4_d3` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (229,537 LRAT steps) | `circuits/sm4_frob4_d3_opt12.slp` |
| `sm4_frob5_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **12 XOR** | unbounded depth (realized `6`) | `11` UNSAT (358,933 LRAT steps) | `circuits/sm4_frob5_unbounded_opt12.slp` |
| `sm4_frob6_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (262,006 LRAT steps) | `circuits/sm4_frob6_unbounded_opt11.slp` |
| `sm4_frob6_d3` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (193,448 LRAT steps) | `circuits/sm4_frob6_d3_opt12.slp` |
| `sm4_frob7_d2` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (14 LRAT steps) | `circuits/sm4_frob7_d2_opt10.slp` |
| `sm4_frob7_d3` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (1,588 LRAT steps) | `circuits/sm4_frob7_d3_opt9.slp` |
| `sm4_frob7_unbounded` | GB/T 32907 SM4 GF(2^8)/(0x1F5) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (13,463 LRAT steps) | `circuits/sm4_frob7_unbounded_opt9.slp` |
| `sm4_tower_t_inv_d3` | GB/T 32907 SM4 inverse tower-field isomorphism T^-1: GF((2^4)^2) -> GF(2^8)/(0x1F5) (65,536/65,536 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (5,390 LRAT steps) | `circuits/sm4_tower_t_inv_d3_opt9.slp` |
| `sm4_tower_t_inv_unbounded` | GB/T 32907 SM4 inverse tower-field isomorphism T^-1: GF((2^4)^2) -> GF(2^8)/(0x1F5) (65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (58,362 LRAT steps) | `circuits/sm4_tower_t_inv_unbounded_opt9.slp` |
| `sm4_tower_t_d3` | GB/T 32907 SM4 tower-field isomorphism T: GF(2^8)/(0x1F5) -> GF((2^4)^2) (p4=0x13, lam=0xb, root=0x89, 65,536/65,536 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (19,540 LRAT steps) | `circuits/sm4_tower_t_d3_opt10.slp` |
| `sm4_tower_t_unbounded` | GB/T 32907 SM4 tower-field isomorphism T: GF(2^8)/(0x1F5) -> GF((2^4)^2) (p4=0x13, lam=0xb, root=0x89, 65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `5`) | `8` UNSAT (24,075 LRAT steps) | `circuits/sm4_tower_t_unbounded_opt9.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
