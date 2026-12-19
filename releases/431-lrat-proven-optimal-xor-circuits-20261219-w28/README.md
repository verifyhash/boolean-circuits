# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 28 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25431925.svg)](https://doi.org/10.5281/zenodo.25431925)

## Summary

This release provides **28 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf242_t_inv_unbounded` | FIPS 197 AES (GF((2^4)^2) poly) GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (35,674 LRAT steps) | `circuits/aes_gf242_t_inv_unbounded_opt10.slp` |
| `aes_gf242_t_inv_d3` | FIPS 197 AES (GF((2^4)^2) poly) GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (33,841 LRAT steps) | `circuits/aes_gf242_t_inv_d3_opt11.slp` |
| `aes_gf242_t_unbounded` | FIPS 197 AES (GF((2^4)^2) poly) GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0x8, root=0x22, 65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (35,348 LRAT steps) | `circuits/aes_gf242_t_unbounded_opt10.slp` |
| `aes_gf242_t_d3` | FIPS 197 AES (GF((2^4)^2) poly) GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0x8, root=0x22, 65,536/65,536 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (35,929 LRAT steps) | `circuits/aes_gf242_t_d3_opt11.slp` |
| `aria_x2_aesni_m2_d3` | RFC 5794 / KS X 1213 ARIA X2-via-AES-NI output bridge M2 = Frob^5 o A_AES^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (128,265 LRAT steps) | `circuits/aria_x2_aesni_m2_d3_opt13.slp` |
| `clefia_whirlpool_gf242_t_inv_d2` | ISO CLEFIA / Whirlpool GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (30 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_inv_d2_opt9.slp` |
| `clefia_whirlpool_gf242_t_inv_d3` | ISO CLEFIA / Whirlpool GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (3,494 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_inv_d3_opt9.slp` |
| `clefia_whirlpool_gf242_t_inv_unbounded` | ISO CLEFIA / Whirlpool GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (27,736 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_inv_unbounded_opt9.slp` |
| `clefia_whirlpool_gf242_t_d2` | ISO CLEFIA / Whirlpool GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0x9, root=0x2f, 65,536/65,536 verified) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (30 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_d2_opt9.slp` |
| `clefia_whirlpool_gf242_t_d3` | ISO CLEFIA / Whirlpool GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0x9, root=0x2f, 65,536/65,536 verified) | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (4,866 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_d3_opt9.slp` |
| `clefia_whirlpool_gf242_t_unbounded` | ISO CLEFIA / Whirlpool GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0x9, root=0x2f, 65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (17,802 LRAT steps) | `circuits/clefia_whirlpool_gf242_t_unbounded_opt9.slp` |
| `seed_gf242_t_inv_d3` | RFC 4269 / ISO Korean SEED GF((2^4)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (44,871 LRAT steps) | `circuits/seed_gf242_t_inv_d3_opt12.slp` |
| `seed_gf242_t_d3` | RFC 4269 / ISO Korean SEED GF((2^4)^2) polynomial tower-field isomorphism T (p4=0x13, lam=0xf, root=0x65, 65,536/65,536 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (306,253 LRAT steps) | `circuits/seed_gf242_t_d3_opt12.slp` |
| `zuc_aesni_m2_inv_d3` | 3GPP TS 35.221 ZUC S1-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (208,348 LRAT steps) | `circuits/zuc_aesni_m2_inv_d3_opt13.slp` |
| `zuc_aesni_m2_d3` | 3GPP TS 35.221 ZUC S1-via-AES-NI output bridge M2 = A_ZUC o Phi^-1 o A_AES^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (176,763 LRAT steps) | `circuits/zuc_aesni_m2_d3_opt13.slp` |
| `zuc_aesni_phi_d3` | 3GPP TS 35.221 ZUC S1-via-AES-NI input isomorphism Phi (root=0xd9, 0x18B->0x11B, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (426,201 LRAT steps) | `circuits/zuc_aesni_phi_d3_opt13.slp` |
| `zuc_frob1_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (27,182 LRAT steps) | `circuits/zuc_frob1_d3_opt11.slp` |
| `zuc_frob2_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (387,478 LRAT steps) | `circuits/zuc_frob2_d3_opt12.slp` |
| `zuc_frob3_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (363,331 LRAT steps) | `circuits/zuc_frob3_d3_opt14.slp` |
| `zuc_frob4_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (155,359 LRAT steps) | `circuits/zuc_frob4_d3_opt12.slp` |
| `zuc_frob5_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (242,433 LRAT steps) | `circuits/zuc_frob5_d3_opt13.slp` |
| `zuc_frob6_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (274,721 LRAT steps) | `circuits/zuc_frob6_d3_opt12.slp` |
| `zuc_frob7_d3` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (28,425 LRAT steps) | `circuits/zuc_frob7_d3_opt11.slp` |
| `zuc_frob7_d2` | 3GPP TS 35.221 ZUC GF(2^8)/(0x18B) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (30 LRAT steps) | `circuits/zuc_frob7_d2_opt12.slp` |
| `zuc_tower_t_inv_d3` | 3GPP TS 35.221 ZUC inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (6,522 LRAT steps) | `circuits/zuc_tower_t_inv_d3_opt10.slp` |
| `zuc_tower_t_inv_unbounded` | 3GPP TS 35.221 ZUC inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (22,842 LRAT steps) | `circuits/zuc_tower_t_inv_unbounded_opt9.slp` |
| `zuc_tower_t_d3` | 3GPP TS 35.221 ZUC GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xd, root=0x85, 65,536/65,536 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (19,869 LRAT steps) | `circuits/zuc_tower_t_d3_opt10.slp` |
| `zuc_tower_t_unbounded` | 3GPP TS 35.221 ZUC GF((2^4)^2) tower-field isomorphism T (p4=0x13, lam=0xd, root=0x85, 65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `5`) | `8` UNSAT (7,747 LRAT steps) | `circuits/zuc_tower_t_unbounded_opt9.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
