# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 22 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25427688.svg)](https://doi.org/10.5281/zenodo.25427688)

## Summary

This release provides **22 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_canright_a2x_d3` | CHES 2005 Canright AES compact S-box isomorphism A2X (poly basis -> normal tower basis X) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (364,512 LRAT steps) | `circuits/aes_canright_a2x_d3_opt13.slp` |
| `aes_canright_s2x_d3` | CHES 2005 Canright AES compact S-box fused inverse input S2X = A2X o A_AES^-1 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (30,044 LRAT steps) | `circuits/aes_canright_s2x_d3_opt11.slp` |
| `aes_canright_s2x_unbounded` | CHES 2005 Canright AES compact S-box fused inverse input S2X = A2X o A_AES^-1 | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (265,683 LRAT steps) | `circuits/aes_canright_s2x_unbounded_opt11.slp` |
| `aes_canright_x2a_d3` | CHES 2005 Canright AES compact S-box isomorphism X2A (normal tower basis X -> poly basis) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (79,054 LRAT steps) | `circuits/aes_canright_x2a_d3_opt13.slp` |
| `aes_canright_x2s_d3` | CHES 2005 Canright AES compact S-box fused output X2S = A_AES o X2A (verified X2S*A2X==A_AES) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (21,777 LRAT steps) | `circuits/aes_canright_x2s_d3_opt11.slp` |
| `aes_canright_x2s_unbounded` | CHES 2005 Canright AES compact S-box fused output X2S = A_AES o X2A (verified X2S*A2X==A_AES) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (885,248 LRAT steps) | `circuits/aes_canright_x2s_unbounded_opt11.slp` |
| `clefia_s1_f_inv_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 inverse input affine f^-1 (256/256 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (30,609 LRAT steps) | `circuits/clefia_s1_f_inv_unbounded_opt10.slp` |
| `clefia_s1_f_inv_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 inverse input affine f^-1 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (36,005 LRAT steps) | `circuits/clefia_s1_f_inv_d3_opt11.slp` |
| `clefia_s1_f_d2` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 input affine f (linear part, c=0x1E, 256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (33 LRAT steps) | `circuits/clefia_s1_f_d2_opt10.slp` |
| `clefia_s1_f_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 input affine f (linear part, c=0x1E, 256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (8,460 LRAT steps) | `circuits/clefia_s1_f_d3_opt10.slp` |
| `clefia_s1_f_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 input affine f (linear part, c=0x1E, 256/256 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (567,386 LRAT steps) | `circuits/clefia_s1_f_unbounded_opt10.slp` |
| `clefia_s1_g_inv_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 inverse output affine g^-1 (256/256 verified) | **7 XOR** | unbounded depth (realized `4`) | `6` UNSAT (1,542 LRAT steps) | `circuits/clefia_s1_g_inv_unbounded_opt7.slp` |
| `clefia_s1_g_inv_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 inverse output affine g^-1 (256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (3,093 LRAT steps) | `circuits/clefia_s1_g_inv_d3_opt9.slp` |
| `clefia_s1_g_d2` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 output affine g (linear part, c=0x69, 256/256 verified) | **7 XOR** | depth <= 2 (realized `2`) | `6` UNSAT (1 LRAT steps) | `circuits/clefia_s1_g_d2_opt7.slp` |
| `clefia_s1_g_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 output affine g (linear part, c=0x69, 256/256 verified) | **7 XOR** | depth <= 3 (realized `2`) | `6` UNSAT (796 LRAT steps) | `circuits/clefia_s1_g_d3_opt7.slp` |
| `clefia_s1_g_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 output affine g (linear part, c=0x69, 256/256 verified) | **7 XOR** | unbounded depth (realized `2`) | `6` UNSAT (2,561 LRAT steps) | `circuits/clefia_s1_g_unbounded_opt7.slp` |
| `seed_s0_aff_inv_unbounded` | RFC 4269 / ISO/IEC 18033-3 SEED S-box inverse affine (seed_s0_aff^-1, 256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (58,198 LRAT steps) | `circuits/seed_s0_aff_inv_unbounded_opt11.slp` |
| `seed_s0_aff_inv_d3` | RFC 4269 / ISO/IEC 18033-3 SEED S-box inverse affine (seed_s0_aff^-1, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (169,712 LRAT steps) | `circuits/seed_s0_aff_inv_d3_opt13.slp` |
| `seed_s0_aff_d3` | RFC 4269 / ISO/IEC 18033-3 SEED S-box (seed_s0_aff, x^247 mod 0x163 ^ 0xA9, 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (7,414 LRAT steps) | `circuits/seed_s0_aff_d3_opt11.slp` |
| `seed_s1_aff_inv_unbounded` | RFC 4269 / ISO/IEC 18033-3 SEED S-box inverse affine (seed_s1_aff^-1, 256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (58,156 LRAT steps) | `circuits/seed_s1_aff_inv_unbounded_opt11.slp` |
| `seed_s1_aff_inv_d3` | RFC 4269 / ISO/IEC 18033-3 SEED S-box inverse affine (seed_s1_aff^-1, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (168,247 LRAT steps) | `circuits/seed_s1_aff_inv_d3_opt13.slp` |
| `seed_s1_aff_d3` | RFC 4269 / ISO/IEC 18033-3 SEED S-box (seed_s1_aff, x^251 mod 0x163 ^ 0x38, 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (7,563 LRAT steps) | `circuits/seed_s1_aff_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
