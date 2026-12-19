# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 62 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25416913.svg)](https://doi.org/10.5281/zenodo.25416913)

## Summary

This release provides **62 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf256_x0d_d3` | FIPS 197 §5.3.3 InvMixColumns mul-by-0x0d over GF(2^8)/(0x11b) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,069,232 LRAT steps) | `circuits/aes_gf256_x0d_d3_opt14.slp` |
| `gf256_0x12d_x03_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (20 LRAT steps) | `circuits/gf256_0x12d_x03_d2_opt10.slp` |
| `gf256_0x12d_x03_d3` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x03 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (122,300 LRAT steps) | `circuits/gf256_0x12d_x03_d3_opt10.slp` |
| `gf256_0x12d_x03_unbounded` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x03 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (101,411 LRAT steps) | `circuits/gf256_0x12d_x03_unbounded_opt10.slp` |
| `gf256_0x12d_x04_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 2 (realized `2`) | `5` UNSAT (1 LRAT steps) | `circuits/gf256_0x12d_x04_d2_opt6.slp` |
| `gf256_0x12d_x04_d3` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (914 LRAT steps) | `circuits/gf256_0x12d_x04_d3_opt6.slp` |
| `gf256_0x12d_x04_unbounded` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (960 LRAT steps) | `circuits/gf256_0x12d_x04_unbounded_opt6.slp` |
| `gf256_0x12d_x05_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (21 LRAT steps) | `circuits/gf256_0x12d_x05_d2_opt10.slp` |
| `gf256_0x12d_x05_d3` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (79,019 LRAT steps) | `circuits/gf256_0x12d_x05_d3_opt10.slp` |
| `gf256_0x12d_x06_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x06 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (37 LRAT steps) | `circuits/gf256_0x12d_x06_d2_opt12.slp` |
| `gf256_0x12d_x08_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (27 LRAT steps) | `circuits/gf256_0x12d_x08_d2_opt8.slp` |
| `gf256_0x12d_x08_d3` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (12,348 LRAT steps) | `circuits/gf256_0x12d_x08_d3_opt8.slp` |
| `gf256_0x12d_x08_unbounded` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x08 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (10,434 LRAT steps) | `circuits/gf256_0x12d_x08_unbounded_opt8.slp` |
| `gf256_0x12d_x09_d2` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x09 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (26 LRAT steps) | `circuits/gf256_0x12d_x09_d2_opt8.slp` |
| `gf256_0x12d_x09_d3` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x09 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (8,596 LRAT steps) | `circuits/gf256_0x12d_x09_d3_opt8.slp` |
| `gf256_0x12d_x09_unbounded` | Primitive GF(2^8)/(0x12d = x^8+x^5+x^3+x^2+1) mul-by-0x09 | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (7,305 LRAT steps) | `circuits/gf256_0x12d_x09_unbounded_opt8.slp` |
| `gf256_0x15f_x03_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (19 LRAT steps) | `circuits/gf256_0x15f_x03_d2_opt10.slp` |
| `gf256_0x15f_x03_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x03 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (78,765 LRAT steps) | `circuits/gf256_0x15f_x03_d3_opt10.slp` |
| `gf256_0x15f_x04_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x04 | **7 XOR** | depth <= 3 (realized `2`) | `6` UNSAT (1,265 LRAT steps) | `circuits/gf256_0x15f_x04_d3_opt7.slp` |
| `gf256_0x15f_x04_unbounded` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x04 | **7 XOR** | unbounded depth (realized `2`) | `6` UNSAT (1,831 LRAT steps) | `circuits/gf256_0x15f_x04_unbounded_opt7.slp` |
| `gf256_0x15f_x05_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (22 LRAT steps) | `circuits/gf256_0x15f_x05_d2_opt10.slp` |
| `gf256_0x15f_x05_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x05 | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (25,785 LRAT steps) | `circuits/gf256_0x15f_x05_d3_opt9.slp` |
| `gf256_0x15f_x05_unbounded` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x05 | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (19,869 LRAT steps) | `circuits/gf256_0x15f_x05_unbounded_opt9.slp` |
| `gf256_0x15f_x06_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x06 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (61,405 LRAT steps) | `circuits/gf256_0x15f_x06_d3_opt10.slp` |
| `gf256_0x15f_x06_unbounded` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x06 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (53,599 LRAT steps) | `circuits/gf256_0x15f_x06_unbounded_opt10.slp` |
| `gf256_0x15f_x06_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x06 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (14 LRAT steps) | `circuits/gf256_0x15f_x06_d2_opt11.slp` |
| `gf256_0x15f_x07_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x07 | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (61 LRAT steps) | `circuits/gf256_0x15f_x07_d2_opt14.slp` |
| `gf256_0x15f_x08_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x08 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (1 LRAT steps) | `circuits/gf256_0x15f_x08_d2_opt9.slp` |
| `gf256_0x15f_x08_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x08 | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (29,000 LRAT steps) | `circuits/gf256_0x15f_x08_d3_opt9.slp` |
| `gf256_0x15f_x08_unbounded` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x08 | **9 XOR** | unbounded depth (realized `5`) | `8` UNSAT (18,511 LRAT steps) | `circuits/gf256_0x15f_x08_unbounded_opt9.slp` |
| `gf256_0x15f_x09_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x09 | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (40 LRAT steps) | `circuits/gf256_0x15f_x09_d2_opt14.slp` |
| `gf256_0x15f_x0a_d3` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x0a | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (57,334 LRAT steps) | `circuits/gf256_0x15f_x0a_d3_opt10.slp` |
| `gf256_0x15f_x0a_unbounded` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x0a | **10 XOR** | unbounded depth (realized `6`) | `9` UNSAT (68,100 LRAT steps) | `circuits/gf256_0x15f_x0a_unbounded_opt10.slp` |
| `gf256_0x15f_x0c_d2` | Primitive GF(2^8)/(0x15f = x^8+x^6+x^4+x^3+x^2+x+1) mul-by-0x0c | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (52 LRAT steps) | `circuits/gf256_0x15f_x0c_d2_opt13.slp` |
| `gf256_0x1cf_x03_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (21 LRAT steps) | `circuits/gf256_0x1cf_x03_d2_opt9.slp` |
| `gf256_0x1cf_x03_d3` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x03 | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (28,816 LRAT steps) | `circuits/gf256_0x1cf_x03_d3_opt9.slp` |
| `gf256_0x1cf_x03_unbounded` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (28,005 LRAT steps) | `circuits/gf256_0x1cf_x03_unbounded_opt9.slp` |
| `gf256_0x1cf_x04_d3` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (667 LRAT steps) | `circuits/gf256_0x1cf_x04_d3_opt6.slp` |
| `gf256_0x1cf_x04_unbounded` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (667 LRAT steps) | `circuits/gf256_0x1cf_x04_unbounded_opt6.slp` |
| `gf256_0x1cf_x05_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (25 LRAT steps) | `circuits/gf256_0x1cf_x05_d2_opt10.slp` |
| `gf256_0x1cf_x05_d3` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (121,137 LRAT steps) | `circuits/gf256_0x1cf_x05_d3_opt10.slp` |
| `gf256_0x1cf_x06_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x06 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (38 LRAT steps) | `circuits/gf256_0x1cf_x06_d2_opt11.slp` |
| `gf256_0x1cf_x08_d3` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x08 | **7 XOR** | depth <= 3 (realized `2`) | `6` UNSAT (1,320 LRAT steps) | `circuits/gf256_0x1cf_x08_d3_opt7.slp` |
| `gf256_0x1cf_x08_unbounded` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x08 | **7 XOR** | unbounded depth (realized `2`) | `6` UNSAT (2,401 LRAT steps) | `circuits/gf256_0x1cf_x08_unbounded_opt7.slp` |
| `gf256_0x1cf_x09_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x09 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (43 LRAT steps) | `circuits/gf256_0x1cf_x09_d2_opt11.slp` |
| `gf256_0x1cf_x0a_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x0a | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (43 LRAT steps) | `circuits/gf256_0x1cf_x0a_d2_opt12.slp` |
| `gf256_0x1cf_x0c_d2` | Primitive GF(2^8)/(0x1cf = x^8+x^7+x^6+x^3+x^2+x+1) mul-by-0x0c | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (41 LRAT steps) | `circuits/gf256_0x1cf_x0c_d2_opt13.slp` |
| `gf256_0x1e7_x03_d2` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (17 LRAT steps) | `circuits/gf256_0x1e7_x03_d2_opt9.slp` |
| `gf256_0x1e7_x03_d3` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x03 | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (27,023 LRAT steps) | `circuits/gf256_0x1e7_x03_d3_opt9.slp` |
| `gf256_0x1e7_x03_unbounded` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (31,076 LRAT steps) | `circuits/gf256_0x1e7_x03_unbounded_opt9.slp` |
| `gf256_0x1e7_x04_d3` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (592 LRAT steps) | `circuits/gf256_0x1e7_x04_d3_opt6.slp` |
| `gf256_0x1e7_x04_unbounded` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (592 LRAT steps) | `circuits/gf256_0x1e7_x04_unbounded_opt6.slp` |
| `gf256_0x1e7_x05_d2` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (26 LRAT steps) | `circuits/gf256_0x1e7_x05_d2_opt10.slp` |
| `gf256_0x1e7_x05_d3` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (126,033 LRAT steps) | `circuits/gf256_0x1e7_x05_d3_opt10.slp` |
| `gf256_0x1e7_x06_d2` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x06 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (33 LRAT steps) | `circuits/gf256_0x1e7_x06_d2_opt10.slp` |
| `gf256_0x1e7_x06_d3` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x06 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (69,442 LRAT steps) | `circuits/gf256_0x1e7_x06_d3_opt10.slp` |
| `gf256_0x1e7_x06_unbounded` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x06 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (101,914 LRAT steps) | `circuits/gf256_0x1e7_x06_unbounded_opt10.slp` |
| `gf256_0x1e7_x08_d3` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x08 | **7 XOR** | depth <= 3 (realized `2`) | `6` UNSAT (1,495 LRAT steps) | `circuits/gf256_0x1e7_x08_d3_opt7.slp` |
| `gf256_0x1e7_x08_unbounded` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x08 | **7 XOR** | unbounded depth (realized `2`) | `6` UNSAT (1,627 LRAT steps) | `circuits/gf256_0x1e7_x08_unbounded_opt7.slp` |
| `gf256_0x1e7_x09_d2` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x09 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (38 LRAT steps) | `circuits/gf256_0x1e7_x09_d2_opt12.slp` |
| `gf256_0x1e7_x0b_d2` | Primitive GF(2^8)/(0x1e7 = x^8+x^7+x^6+x^5+x^2+x+1) mul-by-0x0b | **16 XOR** | depth <= 2 (realized `2`) | `15` UNSAT (99 LRAT steps) | `circuits/gf256_0x1e7_x0b_d2_opt16.slp` |
| `twofish_xef_d3` | AES finalist Twofish MDS mul-by-0xef over GF(2^8)/(0x169) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,105,192 LRAT steps) | `circuits/twofish_xef_d3_opt14.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
