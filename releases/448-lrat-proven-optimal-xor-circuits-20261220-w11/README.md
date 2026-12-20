# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 11 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25441365.svg)](https://doi.org/10.5281/zenodo.25441365)

## Summary

This release provides **11 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_canright_nb_o1_l_out_inv_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D T o A_AES^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `7`) | `10` UNSAT (403,160 LRAT steps) | `circuits/aes_canright_nb_o1_l_out_inv_unbounded_opt11.slp` |
| `aes_canright_nb_o1_l_out_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D T o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (90,196 LRAT steps) | `circuits/aes_canright_nb_o1_l_out_inv_d3_opt12.slp` |
| `aes_canright_nb_o1_l_out_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D A_AES o T^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (131,212 LRAT steps) | `circuits/aes_canright_nb_o1_l_out_d3_opt12.slp` |
| `aes_canright_nb_o1_t_inv_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `8`) | `11` UNSAT (517,924 LRAT steps) | `circuits/aes_canright_nb_o1_t_inv_unbounded_opt12.slp` |
| `aes_canright_nb_o1_t_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D T^-1 (65,536/65,536 + 256/256 verified) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (278,648 LRAT steps) | `circuits/aes_canright_nb_o1_t_inv_d3_opt15.slp` |
| `aes_canright_nb_o1_t_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x1 root=0x4D T (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (106,066 LRAT steps) | `circuits/aes_canright_nb_o1_t_d3_opt13.slp` |
| `aes_canright_nb_o2_l_out_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x2 root=0x56 T o A_AES^-1 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (34,294 LRAT steps) | `circuits/aes_canright_nb_o2_l_out_inv_d3_opt11.slp` |
| `aes_canright_nb_o2_l_out_inv_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x2 root=0x56 T o A_AES^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (230,794 LRAT steps) | `circuits/aes_canright_nb_o2_l_out_inv_unbounded_opt11.slp` |
| `aes_canright_nb_o2_l_out_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x2 root=0x56 A_AES o T^-1 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (20,601 LRAT steps) | `circuits/aes_canright_nb_o2_l_out_d3_opt11.slp` |
| `aes_canright_nb_o2_t_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x2 root=0x56 T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (87,147 LRAT steps) | `circuits/aes_canright_nb_o2_t_inv_d3_opt13.slp` |
| `aes_canright_nb_o2_t_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x2 root=0x56 T (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (317,066 LRAT steps) | `circuits/aes_canright_nb_o2_t_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
