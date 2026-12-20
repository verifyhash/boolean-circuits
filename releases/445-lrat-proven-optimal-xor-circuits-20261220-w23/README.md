# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 23 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25440523.svg)](https://doi.org/10.5281/zenodo.25440523)

## Summary

This release provides **23 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf222_p2_l8_l_out_inv_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T o A_AES^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (197,431 LRAT steps) | `circuits/aes_gf222_p2_l8_l_out_inv_unbounded_opt11.slp` |
| `aes_gf222_p2_l8_l_out_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (60,020 LRAT steps) | `circuits/aes_gf222_p2_l8_l_out_inv_d3_opt12.slp` |
| `aes_gf222_p2_l8_l_out_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A A_AES o T^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (134,449 LRAT steps) | `circuits/aes_gf222_p2_l8_l_out_unbounded_opt11.slp` |
| `aes_gf222_p2_l8_l_out_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A A_AES o T^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (104,885 LRAT steps) | `circuits/aes_gf222_p2_l8_l_out_d3_opt12.slp` |
| `aes_gf222_p2_l8_t_inv_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (139,613 LRAT steps) | `circuits/aes_gf222_p2_l8_t_inv_unbounded_opt11.slp` |
| `aes_gf222_p2_l8_t_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (28,342 LRAT steps) | `circuits/aes_gf222_p2_l8_t_inv_d3_opt12.slp` |
| `aes_gf222_p2_l8_t_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (18,553 LRAT steps) | `circuits/aes_gf222_p2_l8_t_d3_opt11.slp` |
| `aes_gf222_p2_l8_t_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=2 lam=0x8 root=0x7A T (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `3`) | `10` UNSAT (484,791 LRAT steps) | `circuits/aes_gf222_p2_l8_t_unbounded_opt11.slp` |
| `aes_gf222_p3_l9_l_out_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 T o A_AES^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (228,233 LRAT steps) | `circuits/aes_gf222_p3_l9_l_out_inv_d3_opt13.slp` |
| `aes_gf222_p3_l9_l_out_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 A_AES o T^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (292,890 LRAT steps) | `circuits/aes_gf222_p3_l9_l_out_unbounded_opt11.slp` |
| `aes_gf222_p3_l9_l_out_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 A_AES o T^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (123,752 LRAT steps) | `circuits/aes_gf222_p3_l9_l_out_d3_opt12.slp` |
| `aes_gf222_p3_l9_t_inv_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 T^-1 (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `5`) | `9` UNSAT (42,869 LRAT steps) | `circuits/aes_gf222_p3_l9_t_inv_unbounded_opt10.slp` |
| `aes_gf222_p3_l9_t_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (40,556 LRAT steps) | `circuits/aes_gf222_p3_l9_t_inv_d3_opt11.slp` |
| `aes_gf222_p3_l9_t_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 T (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `6`) | `9` UNSAT (40,579 LRAT steps) | `circuits/aes_gf222_p3_l9_t_unbounded_opt10.slp` |
| `aes_gf222_p3_l9_t_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0x9 root=0x50 T (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (27,577 LRAT steps) | `circuits/aes_gf222_p3_l9_t_d3_opt12.slp` |
| `aes_gf222_p3_lb_l_out_inv_d2` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T o A_AES^-1 (256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (52 LRAT steps) | `circuits/aes_gf222_p3_lb_l_out_inv_d2_opt11.slp` |
| `aes_gf222_p3_lb_l_out_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T o A_AES^-1 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (33,108 LRAT steps) | `circuits/aes_gf222_p3_lb_l_out_inv_d3_opt11.slp` |
| `aes_gf222_p3_lb_l_out_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 A_AES o T^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (167,848 LRAT steps) | `circuits/aes_gf222_p3_lb_l_out_unbounded_opt11.slp` |
| `aes_gf222_p3_lb_l_out_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 A_AES o T^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (129,597 LRAT steps) | `circuits/aes_gf222_p3_lb_l_out_d3_opt13.slp` |
| `aes_gf222_p3_lb_t_inv_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T^-1 (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `6`) | `9` UNSAT (112,124 LRAT steps) | `circuits/aes_gf222_p3_lb_t_inv_unbounded_opt10.slp` |
| `aes_gf222_p3_lb_t_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (35,615 LRAT steps) | `circuits/aes_gf222_p3_lb_t_inv_d3_opt11.slp` |
| `aes_gf222_p3_lb_t_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `6`) | `9` UNSAT (79,845 LRAT steps) | `circuits/aes_gf222_p3_lb_t_unbounded_opt10.slp` |
| `aes_gf222_p3_lb_t_d3` | FIPS 197 AES GF(((2^2)^2)^2) phi=3 lam=0xB root=0x59 T (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (30,157 LRAT steps) | `circuits/aes_gf222_p3_lb_t_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
