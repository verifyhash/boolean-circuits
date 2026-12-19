# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 40 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25433045.svg)](https://doi.org/10.5281/zenodo.25433045)

## Summary

This release provides **40 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `twofish_rs_frob1_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (47,480 LRAT steps) | `circuits/twofish_rs_frob1_d3_opt10.slp` |
| `twofish_rs_frob1_unbounded` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (196,577 LRAT steps) | `circuits/twofish_rs_frob1_unbounded_opt10.slp` |
| `twofish_rs_frob1_d2` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (29 LRAT steps) | `circuits/twofish_rs_frob1_d2_opt11.slp` |
| `twofish_rs_frob2_d2` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (42 LRAT steps) | `circuits/twofish_rs_frob2_d2_opt11.slp` |
| `twofish_rs_frob2_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (105,312 LRAT steps) | `circuits/twofish_rs_frob2_d3_opt11.slp` |
| `twofish_rs_frob3_d2` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified) | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (49 LRAT steps) | `circuits/twofish_rs_frob3_d2_opt13.slp` |
| `twofish_rs_frob4_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (359,040 LRAT steps) | `circuits/twofish_rs_frob4_d3_opt14.slp` |
| `twofish_rs_frob6_unbounded` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (321,737 LRAT steps) | `circuits/twofish_rs_frob6_unbounded_opt11.slp` |
| `twofish_rs_frob6_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (80,691 LRAT steps) | `circuits/twofish_rs_frob6_d3_opt12.slp` |
| `twofish_rs_frob7_d2` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (32 LRAT steps) | `circuits/twofish_rs_frob7_d2_opt10.slp` |
| `twofish_rs_frob7_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (45,986 LRAT steps) | `circuits/twofish_rs_frob7_d3_opt10.slp` |
| `twofish_rs_frob7_unbounded` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (377,091 LRAT steps) | `circuits/twofish_rs_frob7_unbounded_opt10.slp` |
| `twofish_rs_tower_t_inv_unbounded` | NIST AES Finalist Twofish RS inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `4`) | `9` UNSAT (35,501 LRAT steps) | `circuits/twofish_rs_tower_t_inv_unbounded_opt10.slp` |
| `twofish_rs_tower_t_inv_d3` | NIST AES Finalist Twofish RS inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (33,389 LRAT steps) | `circuits/twofish_rs_tower_t_inv_d3_opt11.slp` |
| `twofish_rs_tower_t_d3` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) -> GF((2^4)^2) tower-field isomorphism T (65,536/65,536 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (5,887 LRAT steps) | `circuits/twofish_rs_tower_t_d3_opt10.slp` |
| `twofish_rs_tower_t_unbounded` | NIST AES Finalist Twofish RS GF(2^8)/(0x14D) -> GF((2^4)^2) tower-field isomorphism T (65,536/65,536 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (130,946 LRAT steps) | `circuits/twofish_rs_tower_t_unbounded_opt10.slp` |
| `twofish_rs_x02_d2` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x02 mod 0x14D | **3 XOR** | depth <= 2 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/twofish_rs_x02_d2_opt3.slp` |
| `twofish_rs_x02_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x02 mod 0x14D | **3 XOR** | depth <= 3 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/twofish_rs_x02_d3_opt3.slp` |
| `twofish_rs_x02_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x02 mod 0x14D | **3 XOR** | unbounded depth (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/twofish_rs_x02_unbounded_opt3.slp` |
| `twofish_rs_x47_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x47 mod 0x14D | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (23,570 LRAT steps) | `circuits/twofish_rs_x47_d3_opt11.slp` |
| `twofish_rs_x47_d2` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x47 mod 0x14D | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (55 LRAT steps) | `circuits/twofish_rs_x47_d2_opt12.slp` |
| `twofish_rs_x55_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x55 mod 0x14D | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (188,622 LRAT steps) | `circuits/twofish_rs_x55_d3_opt13.slp` |
| `twofish_rs_x56_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x56 mod 0x14D | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (3,782 LRAT steps) | `circuits/twofish_rs_x56_d3_opt10.slp` |
| `twofish_rs_x56_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x56 mod 0x14D | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (37,976 LRAT steps) | `circuits/twofish_rs_x56_unbounded_opt10.slp` |
| `twofish_rs_x58_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x58 mod 0x14D | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (38,636 LRAT steps) | `circuits/twofish_rs_x58_d3_opt11.slp` |
| `twofish_rs_x58_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x58 mod 0x14D | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (429,324 LRAT steps) | `circuits/twofish_rs_x58_unbounded_opt11.slp` |
| `twofish_rs_x5a_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x5A mod 0x14D | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (52,123 LRAT steps) | `circuits/twofish_rs_x5a_unbounded_opt11.slp` |
| `twofish_rs_x5a_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x5A mod 0x14D | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (153,933 LRAT steps) | `circuits/twofish_rs_x5a_d3_opt12.slp` |
| `twofish_rs_x82_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x82 mod 0x14D | **10 XOR** | unbounded depth (realized `8`) | `9` UNSAT (13,352 LRAT steps) | `circuits/twofish_rs_x82_unbounded_opt10.slp` |
| `twofish_rs_x82_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x82 mod 0x14D | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (246,959 LRAT steps) | `circuits/twofish_rs_x82_d3_opt13.slp` |
| `twofish_rs_x87_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x87 mod 0x14D | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (1,467 LRAT steps) | `circuits/twofish_rs_x87_d3_opt8.slp` |
| `twofish_rs_x87_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0x87 mod 0x14D | **8 XOR** | unbounded depth (realized `4`) | `7` UNSAT (5,397 LRAT steps) | `circuits/twofish_rs_x87_unbounded_opt8.slp` |
| `twofish_rs_xa3_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xA3 mod 0x14D | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (245,214 LRAT steps) | `circuits/twofish_rs_xa3_d3_opt13.slp` |
| `twofish_rs_xa4_d2` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xA4 mod 0x14D | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (19 LRAT steps) | `circuits/twofish_rs_xa4_d2_opt8.slp` |
| `twofish_rs_xa4_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xA4 mod 0x14D | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (2,226 LRAT steps) | `circuits/twofish_rs_xa4_d3_opt8.slp` |
| `twofish_rs_xa4_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xA4 mod 0x14D | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (9,028 LRAT steps) | `circuits/twofish_rs_xa4_unbounded_opt8.slp` |
| `twofish_rs_xae_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xAE mod 0x14D | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (13,667 LRAT steps) | `circuits/twofish_rs_xae_d3_opt10.slp` |
| `twofish_rs_xae_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xAE mod 0x14D | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (29,221 LRAT steps) | `circuits/twofish_rs_xae_unbounded_opt10.slp` |
| `twofish_rs_xe5_d3` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xE5 mod 0x14D | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (27,273 LRAT steps) | `circuits/twofish_rs_xe5_d3_opt10.slp` |
| `twofish_rs_xe5_unbounded` | NIST AES Finalist Twofish RS matrix GF(2^8) mul x0xE5 mod 0x14D | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (29,785 LRAT steps) | `circuits/twofish_rs_xe5_unbounded_opt9.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
