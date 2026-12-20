# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 7 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25441929.svg)](https://doi.org/10.5281/zenodo.25441929)

## Summary

This release provides **7 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_canright_nb_o7_l_out_inv_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D T o A_AES^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (519,687 LRAT steps) | `circuits/aes_canright_nb_o7_l_out_inv_unbounded_opt11.slp` |
| `aes_canright_nb_o7_l_out_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D T o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (172,079 LRAT steps) | `circuits/aes_canright_nb_o7_l_out_inv_d3_opt12.slp` |
| `aes_canright_nb_o7_l_out_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D A_AES o T^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `8`) | `10` UNSAT (224,487 LRAT steps) | `circuits/aes_canright_nb_o7_l_out_unbounded_opt11.slp` |
| `aes_canright_nb_o7_l_out_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D A_AES o T^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (121,260 LRAT steps) | `circuits/aes_canright_nb_o7_l_out_d3_opt13.slp` |
| `aes_canright_nb_o7_t_inv_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (22,050 LRAT steps) | `circuits/aes_canright_nb_o7_t_inv_d3_opt12.slp` |
| `aes_canright_nb_o7_t_unbounded` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `8`) | `11` UNSAT (166,011 LRAT steps) | `circuits/aes_canright_nb_o7_t_unbounded_opt12.slp` |
| `aes_canright_nb_o7_t_d3` | Canright (CHES 2005) AES normal-basis GF(((2^2)^2)^2) nu=1 omega=0x7 root=0x1D T (65,536/65,536 + 256/256 verified) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (535,503 LRAT steps) | `circuits/aes_canright_nb_o7_t_d3_opt15.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
