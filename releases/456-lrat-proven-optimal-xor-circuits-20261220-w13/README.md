# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 13 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25442677.svg)](https://doi.org/10.5281/zenodo.25442677)

## Summary

This release provides **13 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_canright_nb_ob_l_out_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0xB root=0xAC T o A_AES^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (375,430 LRAT steps) | `circuits/aes_canright_nb_ob_l_out_inv_d3_opt14.slp` |
| `aes_canright_nb_ob_t_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0xB root=0xAC T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (46,670 LRAT steps) | `circuits/aes_canright_nb_ob_t_inv_d3_opt13.slp` |
| `aes_canright_nb_ob_t_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0xB root=0xAC T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `9`) | `11` UNSAT (51,094 LRAT steps) | `circuits/aes_canright_nb_ob_t_unbounded_opt12.slp` |
| `seed_nb_s0_l_out_d3` | RFC 4269 / ISO SEED normal-basis GF(((2^2)^2)^2) (0x163) nu=1 omega=0xB root=0x05 A_S0 o T^-1 (256/256 verified) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (241,225 LRAT steps) | `circuits/seed_nb_s0_l_out_d3_opt15.slp` |
| `seed_nb_s1_l_out_d3` | RFC 4269 / ISO SEED normal-basis GF(((2^2)^2)^2) (0x163) nu=1 omega=0xB root=0x05 A_S1 o T^-1 (256/256 verified) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (265,971 LRAT steps) | `circuits/seed_nb_s1_l_out_d3_opt15.slp` |
| `seed_nb_t_inv_d3` | RFC 4269 / ISO SEED normal-basis GF(((2^2)^2)^2) (0x163) nu=1 omega=0xB root=0x05 T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (175,411 LRAT steps) | `circuits/seed_nb_t_inv_d3_opt13.slp` |
| `seed_nb_t_unbounded` | RFC 4269 / ISO SEED normal-basis GF(((2^2)^2)^2) (0x163) nu=1 omega=0xB root=0x05 T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `7`) | `11` UNSAT (624,856 LRAT steps) | `circuits/seed_nb_t_unbounded_opt12.slp` |
| `sm4_nb_t_inv_d3` | GB/T 32907 SM4 normal-basis GF(((2^2)^2)^2) (0x1F5) nu=1 omega=0xB root=0x01 T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (33,044 LRAT steps) | `circuits/sm4_nb_t_inv_d3_opt12.slp` |
| `sm4_nb_t_unbounded` | GB/T 32907 SM4 normal-basis GF(((2^2)^2)^2) (0x1F5) nu=1 omega=0xB root=0x01 T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `5`) | `11` UNSAT (273,399 LRAT steps) | `circuits/sm4_nb_t_unbounded_opt12.slp` |
| `zuc_nb_t_inv_unbounded` | 3GPP TS 35.221 ZUC S1 normal-basis GF(((2^2)^2)^2) (0x18B) nu=1 omega=0x7 root=0x04 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (270,069 LRAT steps) | `circuits/zuc_nb_t_inv_unbounded_opt11.slp` |
| `zuc_nb_t_inv_d3` | 3GPP TS 35.221 ZUC S1 normal-basis GF(((2^2)^2)^2) (0x18B) nu=1 omega=0x7 root=0x04 T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (97,065 LRAT steps) | `circuits/zuc_nb_t_inv_d3_opt12.slp` |
| `zuc_nb_t_inv_d2` | 3GPP TS 35.221 ZUC S1 normal-basis GF(((2^2)^2)^2) (0x18B) nu=1 omega=0x7 root=0x04 T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (61 LRAT steps) | `circuits/zuc_nb_t_inv_d2_opt13.slp` |
| `zuc_nb_t_unbounded` | 3GPP TS 35.221 ZUC S1 normal-basis GF(((2^2)^2)^2) (0x18B) nu=1 omega=0x7 root=0x04 T (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (36,400 LRAT steps) | `circuits/zuc_nb_t_unbounded_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
