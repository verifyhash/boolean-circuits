# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 23 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25436316.svg)](https://doi.org/10.5281/zenodo.25436316)

## Summary

This release provides **23 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf222_l_out_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) inverse fused output affine T o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (20,229 LRAT steps) | `circuits/aes_gf222_l_out_inv_d3_opt12.slp` |
| `aes_gf222_l_out_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) fused output affine A_AES o T^-1 (phi=2, lam=0x9, 256/256 verified) | **12 XOR** | unbounded depth (realized `6`) | `11` UNSAT (439,619 LRAT steps) | `circuits/aes_gf222_l_out_unbounded_opt12.slp` |
| `aes_gf222_t_inv_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `6`) | `9` UNSAT (16,926 LRAT steps) | `circuits/aes_gf222_t_inv_unbounded_opt10.slp` |
| `aes_gf222_t_inv_d3` | FIPS 197 AES GF(((2^2)^2)^2) inverse polynomial tower-field isomorphism T^-1 (65,536/65,536 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (182,671 LRAT steps) | `circuits/aes_gf222_t_inv_d3_opt13.slp` |
| `aes_gf222_t_unbounded` | FIPS 197 AES GF(((2^2)^2)^2) polynomial tower-field isomorphism T (phi=2, lam=0x9, root=0x73, 65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (60,680 LRAT steps) | `circuits/aes_gf222_t_unbounded_opt10.slp` |
| `aes_gf222_t_d3` | FIPS 197 AES GF(((2^2)^2)^2) polynomial tower-field isomorphism T (phi=2, lam=0x9, root=0x73, 65,536/65,536 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (7,646 LRAT steps) | `circuits/aes_gf222_t_d3_opt11.slp` |
| `fox_frob1_d2` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (27 LRAT steps) | `circuits/fox_frob1_d2_opt11.slp` |
| `fox_frob1_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (10,410 LRAT steps) | `circuits/fox_frob1_d3_opt9.slp` |
| `fox_frob1_unbounded` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (17,683 LRAT steps) | `circuits/fox_frob1_unbounded_opt9.slp` |
| `fox_frob2_unbounded` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **11 XOR** | unbounded depth (realized `8`) | `10` UNSAT (83,279 LRAT steps) | `circuits/fox_frob2_unbounded_opt11.slp` |
| `fox_frob2_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (168,361 LRAT steps) | `circuits/fox_frob2_d3_opt12.slp` |
| `fox_frob5_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (479,268 LRAT steps) | `circuits/fox_frob5_d3_opt14.slp` |
| `fox_frob6_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (23,487 LRAT steps) | `circuits/fox_frob6_d3_opt11.slp` |
| `fox_frob6_d2` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (50 LRAT steps) | `circuits/fox_frob6_d2_opt12.slp` |
| `fox_frob7_d2` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (20 LRAT steps) | `circuits/fox_frob7_d2_opt9.slp` |
| `fox_frob7_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (2,036 LRAT steps) | `circuits/fox_frob7_d3_opt9.slp` |
| `fox_frob7_unbounded` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (59,870 LRAT steps) | `circuits/fox_frob7_unbounded_opt9.slp` |
| `fox_tower_t_inv_d3` | IACR FOX / IDEA-NXT inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (9,160 LRAT steps) | `circuits/fox_tower_t_inv_d3_opt10.slp` |
| `fox_tower_t_inv_unbounded` | IACR FOX / IDEA-NXT inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (15,276 LRAT steps) | `circuits/fox_tower_t_inv_unbounded_opt9.slp` |
| `fox_tower_t_d3` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) -> GF((2^4)^2) tower-field isomorphism T (65,536/65,536 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (23,256 LRAT steps) | `circuits/fox_tower_t_d3_opt11.slp` |
| `fox_tower_t_unbounded` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) -> GF((2^4)^2) tower-field isomorphism T (65,536/65,536 verified) | **9 XOR** | unbounded depth (realized `5`) | `8` UNSAT (7,221 LRAT steps) | `circuits/fox_tower_t_unbounded_opt9.slp` |
| `whirlpool_inv_xaf_d2` | ISO/IEC 10118-3 NESSIE Whirlpool MDS^-1 GF(2^8) mul x0xAF mod 0x11D | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (59 LRAT steps) | `circuits/whirlpool_inv_xaf_d2_opt12.slp` |
| `whirlpool_inv_xaf_d3` | ISO/IEC 10118-3 NESSIE Whirlpool MDS^-1 GF(2^8) mul x0xAF mod 0x11D | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (178,586 LRAT steps) | `circuits/whirlpool_inv_xaf_d3_opt12.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
