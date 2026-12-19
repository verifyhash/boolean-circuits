# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 40 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25432621.svg)](https://doi.org/10.5281/zenodo.25432621)

## Summary

This release provides **40 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kuznyechik_frob1_d2` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (21 LRAT steps) | `circuits/kuznyechik_frob1_d2_opt10.slp` |
| `kuznyechik_frob1_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (1,373 LRAT steps) | `circuits/kuznyechik_frob1_d3_opt9.slp` |
| `kuznyechik_frob1_unbounded` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (19,599 LRAT steps) | `circuits/kuznyechik_frob1_unbounded_opt9.slp` |
| `kuznyechik_frob2_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (35,767 LRAT steps) | `circuits/kuznyechik_frob2_d3_opt12.slp` |
| `kuznyechik_frob3_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (161,058 LRAT steps) | `circuits/kuznyechik_frob3_d3_opt12.slp` |
| `kuznyechik_frob4_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (362,117 LRAT steps) | `circuits/kuznyechik_frob4_d3_opt13.slp` |
| `kuznyechik_frob5_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (207,993 LRAT steps) | `circuits/kuznyechik_frob5_d3_opt13.slp` |
| `kuznyechik_frob6_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (212,358 LRAT steps) | `circuits/kuznyechik_frob6_d3_opt12.slp` |
| `kuznyechik_frob6_d2` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (67 LRAT steps) | `circuits/kuznyechik_frob6_d2_opt14.slp` |
| `kuznyechik_frob7_d2` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (34 LRAT steps) | `circuits/kuznyechik_frob7_d2_opt10.slp` |
| `kuznyechik_frob7_d3` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (1,785 LRAT steps) | `circuits/kuznyechik_frob7_d3_opt9.slp` |
| `kuznyechik_frob7_unbounded` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (9,690 LRAT steps) | `circuits/kuznyechik_frob7_unbounded_opt9.slp` |
| `kuznyechik_tower_t_inv_unbounded` | GOST R 34.12-2015 Kuznyechik inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (363,375 LRAT steps) | `circuits/kuznyechik_tower_t_inv_unbounded_opt11.slp` |
| `kuznyechik_tower_t_inv_d3` | GOST R 34.12-2015 Kuznyechik inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (83,772 LRAT steps) | `circuits/kuznyechik_tower_t_inv_d3_opt12.slp` |
| `kuznyechik_tower_t_unbounded` | GOST R 34.12-2015 Kuznyechik GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xa, root=0xb3, 65,536/65,536 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (166,944 LRAT steps) | `circuits/kuznyechik_tower_t_unbounded_opt11.slp` |
| `kuznyechik_tower_t_d3` | GOST R 34.12-2015 Kuznyechik GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xa, root=0xb3, 65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (53,711 LRAT steps) | `circuits/kuznyechik_tower_t_d3_opt12.slp` |
| `snow3g_frob1_d2` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (18 LRAT steps) | `circuits/snow3g_frob1_d2_opt10.slp` |
| `snow3g_frob1_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (15,455 LRAT steps) | `circuits/snow3g_frob1_d3_opt10.slp` |
| `snow3g_frob1_unbounded` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (225,424 LRAT steps) | `circuits/snow3g_frob1_unbounded_opt10.slp` |
| `snow3g_frob2_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (7,975 LRAT steps) | `circuits/snow3g_frob2_d3_opt10.slp` |
| `snow3g_frob2_unbounded` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (124,923 LRAT steps) | `circuits/snow3g_frob2_unbounded_opt10.slp` |
| `snow3g_frob4_unbounded` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (82,509 LRAT steps) | `circuits/snow3g_frob4_unbounded_opt11.slp` |
| `snow3g_frob4_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (174,935 LRAT steps) | `circuits/snow3g_frob4_d3_opt13.slp` |
| `snow3g_frob5_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (150,064 LRAT steps) | `circuits/snow3g_frob5_d3_opt12.slp` |
| `snow3g_frob6_d2` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (35 LRAT steps) | `circuits/snow3g_frob6_d2_opt10.slp` |
| `snow3g_frob6_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (25,987 LRAT steps) | `circuits/snow3g_frob6_d3_opt10.slp` |
| `snow3g_frob6_unbounded` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (267,747 LRAT steps) | `circuits/snow3g_frob6_unbounded_opt10.slp` |
| `snow3g_frob7_d2` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (24 LRAT steps) | `circuits/snow3g_frob7_d2_opt10.slp` |
| `snow3g_frob7_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (27,875 LRAT steps) | `circuits/snow3g_frob7_d3_opt10.slp` |
| `snow3g_frob7_unbounded` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (179,290 LRAT steps) | `circuits/snow3g_frob7_unbounded_opt10.slp` |
| `snow3g_inv02_d2` | 3GPP TS 35.216 SNOW 3G LFSR DIV_alpha (x0xD4 mod 0x1A9) | **3 XOR** | depth <= 2 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_inv02_d2_opt3.slp` |
| `snow3g_inv02_d3` | 3GPP TS 35.216 SNOW 3G LFSR DIV_alpha (x0xD4 mod 0x1A9) | **3 XOR** | depth <= 3 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_inv02_d3_opt3.slp` |
| `snow3g_inv02_unbounded` | 3GPP TS 35.216 SNOW 3G LFSR DIV_alpha (x0xD4 mod 0x1A9) | **3 XOR** | unbounded depth (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_inv02_unbounded_opt3.slp` |
| `snow3g_tower_t_inv_unbounded` | 3GPP TS 35.216 SNOW 3G inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `5`) | `9` UNSAT (64,365 LRAT steps) | `circuits/snow3g_tower_t_inv_unbounded_opt10.slp` |
| `snow3g_tower_t_inv_d3` | 3GPP TS 35.216 SNOW 3G inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (21,967 LRAT steps) | `circuits/snow3g_tower_t_inv_d3_opt12.slp` |
| `snow3g_tower_t_unbounded` | 3GPP TS 35.216 SNOW 3G GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xc, root=0xef, 65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `5`) | `9` UNSAT (29,050 LRAT steps) | `circuits/snow3g_tower_t_unbounded_opt10.slp` |
| `snow3g_tower_t_d3` | 3GPP TS 35.216 SNOW 3G GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xc, root=0xef, 65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (96,595 LRAT steps) | `circuits/snow3g_tower_t_d3_opt12.slp` |
| `snow3g_x02_d2` | 3GPP TS 35.216 SNOW 3G LFSR MUL_alpha (x0x02 mod 0x1A9) | **3 XOR** | depth <= 2 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_x02_d2_opt3.slp` |
| `snow3g_x02_d3` | 3GPP TS 35.216 SNOW 3G LFSR MUL_alpha (x0x02 mod 0x1A9) | **3 XOR** | depth <= 3 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_x02_d3_opt3.slp` |
| `snow3g_x02_unbounded` | 3GPP TS 35.216 SNOW 3G LFSR MUL_alpha (x0x02 mod 0x1A9) | **3 XOR** | unbounded depth (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/snow3g_x02_unbounded_opt3.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
