# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 57 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25416291.svg)](https://doi.org/10.5281/zenodo.25416291)

## Summary

This release provides **57 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gf256_0x14d_x03_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (1 LRAT steps) | `circuits/gf256_0x14d_x03_d2_opt9.slp` |
| `gf256_0x14d_x03_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x03 | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (23,971 LRAT steps) | `circuits/gf256_0x14d_x03_d3_opt9.slp` |
| `gf256_0x14d_x03_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (22,318 LRAT steps) | `circuits/gf256_0x14d_x03_unbounded_opt9.slp` |
| `gf256_0x14d_x04_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 2 (realized `2`) | `5` UNSAT (1 LRAT steps) | `circuits/gf256_0x14d_x04_d2_opt6.slp` |
| `gf256_0x14d_x04_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (904 LRAT steps) | `circuits/gf256_0x14d_x04_d3_opt6.slp` |
| `gf256_0x14d_x04_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (951 LRAT steps) | `circuits/gf256_0x14d_x04_unbounded_opt6.slp` |
| `gf256_0x14d_x05_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x05 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (24 LRAT steps) | `circuits/gf256_0x14d_x05_d2_opt8.slp` |
| `gf256_0x14d_x05_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x05 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (10,491 LRAT steps) | `circuits/gf256_0x14d_x05_d3_opt8.slp` |
| `gf256_0x14d_x05_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x05 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (7,128 LRAT steps) | `circuits/gf256_0x14d_x05_unbounded_opt8.slp` |
| `gf256_0x14d_x06_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x06 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (98,245 LRAT steps) | `circuits/gf256_0x14d_x06_d3_opt10.slp` |
| `gf256_0x14d_x06_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x06 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (58,612 LRAT steps) | `circuits/gf256_0x14d_x06_unbounded_opt10.slp` |
| `gf256_0x14d_x06_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x06 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (13 LRAT steps) | `circuits/gf256_0x14d_x06_d2_opt11.slp` |
| `gf256_0x14d_x08_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (14 LRAT steps) | `circuits/gf256_0x14d_x08_d2_opt8.slp` |
| `gf256_0x14d_x08_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (11,509 LRAT steps) | `circuits/gf256_0x14d_x08_d3_opt8.slp` |
| `gf256_0x14d_x08_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x08 | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (8,700 LRAT steps) | `circuits/gf256_0x14d_x08_unbounded_opt8.slp` |
| `gf256_0x14d_x0a_d2` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x0a | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (24 LRAT steps) | `circuits/gf256_0x14d_x0a_d2_opt9.slp` |
| `gf256_0x14d_x0a_d3` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x0a | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (38,500 LRAT steps) | `circuits/gf256_0x14d_x0a_d3_opt9.slp` |
| `gf256_0x14d_x0a_unbounded` | Primitive GF(2^8)/(0x14d = x^8+x^6+x^3+x^2+1) mul-by-0x0a | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (45,101 LRAT steps) | `circuits/gf256_0x14d_x0a_unbounded_opt9.slp` |
| `gf256_0x165_x03_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (17 LRAT steps) | `circuits/gf256_0x165_x03_d2_opt10.slp` |
| `gf256_0x165_x03_d3` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x03 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (164,191 LRAT steps) | `circuits/gf256_0x165_x03_d3_opt10.slp` |
| `gf256_0x165_x03_unbounded` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x03 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (174,787 LRAT steps) | `circuits/gf256_0x165_x03_unbounded_opt10.slp` |
| `gf256_0x165_x04_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 2 (realized `2`) | `5` UNSAT (1 LRAT steps) | `circuits/gf256_0x165_x04_d2_opt6.slp` |
| `gf256_0x165_x04_d3` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (1,276 LRAT steps) | `circuits/gf256_0x165_x04_d3_opt6.slp` |
| `gf256_0x165_x04_unbounded` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (1,273 LRAT steps) | `circuits/gf256_0x165_x04_unbounded_opt6.slp` |
| `gf256_0x165_x05_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x05 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (1 LRAT steps) | `circuits/gf256_0x165_x05_d2_opt8.slp` |
| `gf256_0x165_x05_d3` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x05 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (7,693 LRAT steps) | `circuits/gf256_0x165_x05_d3_opt8.slp` |
| `gf256_0x165_x05_unbounded` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x05 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (7,244 LRAT steps) | `circuits/gf256_0x165_x05_unbounded_opt8.slp` |
| `gf256_0x165_x06_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x06 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (15 LRAT steps) | `circuits/gf256_0x165_x06_d2_opt12.slp` |
| `gf256_0x165_x08_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (11 LRAT steps) | `circuits/gf256_0x165_x08_d2_opt8.slp` |
| `gf256_0x165_x08_d3` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (12,105 LRAT steps) | `circuits/gf256_0x165_x08_d3_opt8.slp` |
| `gf256_0x165_x08_unbounded` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x08 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (8,852 LRAT steps) | `circuits/gf256_0x165_x08_unbounded_opt8.slp` |
| `gf256_0x165_x09_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x09 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (38 LRAT steps) | `circuits/gf256_0x165_x09_d2_opt11.slp` |
| `gf256_0x165_x0a_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x0a | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (16 LRAT steps) | `circuits/gf256_0x165_x0a_d2_opt9.slp` |
| `gf256_0x165_x0a_d3` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x0a | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (27,647 LRAT steps) | `circuits/gf256_0x165_x0a_d3_opt9.slp` |
| `gf256_0x165_x0a_unbounded` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x0a | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (27,140 LRAT steps) | `circuits/gf256_0x165_x0a_unbounded_opt9.slp` |
| `gf256_0x165_x0b_d2` | Primitive GF(2^8)/(0x165 = x^8+x^6+x^5+x^2+1) mul-by-0x0b | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (38 LRAT steps) | `circuits/gf256_0x165_x0b_d2_opt11.slp` |
| `gf256_0x171_x03_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (1 LRAT steps) | `circuits/gf256_0x171_x03_d2_opt9.slp` |
| `gf256_0x171_x03_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x03 | **9 XOR** | depth <= 3 (realized `2`) | `8` UNSAT (23,788 LRAT steps) | `circuits/gf256_0x171_x03_d3_opt9.slp` |
| `gf256_0x171_x03_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (24,633 LRAT steps) | `circuits/gf256_0x171_x03_unbounded_opt9.slp` |
| `gf256_0x171_x04_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x04 | **5 XOR** | depth <= 2 (realized `2`) | `4` UNSAT (1 LRAT steps) | `circuits/gf256_0x171_x04_d2_opt5.slp` |
| `gf256_0x171_x04_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x04 | **5 XOR** | depth <= 3 (realized `2`) | `4` UNSAT (405 LRAT steps) | `circuits/gf256_0x171_x04_d3_opt5.slp` |
| `gf256_0x171_x04_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x04 | **5 XOR** | unbounded depth (realized `2`) | `4` UNSAT (405 LRAT steps) | `circuits/gf256_0x171_x04_unbounded_opt5.slp` |
| `gf256_0x171_x05_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (23 LRAT steps) | `circuits/gf256_0x171_x05_d2_opt10.slp` |
| `gf256_0x171_x05_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (165,340 LRAT steps) | `circuits/gf256_0x171_x05_d3_opt10.slp` |
| `gf256_0x171_x05_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x05 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (217,855 LRAT steps) | `circuits/gf256_0x171_x05_unbounded_opt10.slp` |
| `gf256_0x171_x06_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x06 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (12 LRAT steps) | `circuits/gf256_0x171_x06_d2_opt10.slp` |
| `gf256_0x171_x06_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x06 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (102,258 LRAT steps) | `circuits/gf256_0x171_x06_d3_opt10.slp` |
| `gf256_0x171_x06_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x06 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (80,463 LRAT steps) | `circuits/gf256_0x171_x06_unbounded_opt10.slp` |
| `gf256_0x171_x08_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (12 LRAT steps) | `circuits/gf256_0x171_x08_d2_opt8.slp` |
| `gf256_0x171_x08_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (12,072 LRAT steps) | `circuits/gf256_0x171_x08_d3_opt8.slp` |
| `gf256_0x171_x08_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x08 | **8 XOR** | unbounded depth (realized `5`) | `7` UNSAT (13,097 LRAT steps) | `circuits/gf256_0x171_x08_unbounded_opt8.slp` |
| `gf256_0x171_x09_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x09 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (28 LRAT steps) | `circuits/gf256_0x171_x09_d2_opt10.slp` |
| `gf256_0x171_x09_d3` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x09 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (118,543 LRAT steps) | `circuits/gf256_0x171_x09_d3_opt10.slp` |
| `gf256_0x171_x09_unbounded` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x09 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (120,544 LRAT steps) | `circuits/gf256_0x171_x09_unbounded_opt10.slp` |
| `gf256_0x171_x0a_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x0a | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (22 LRAT steps) | `circuits/gf256_0x171_x0a_d2_opt11.slp` |
| `gf256_0x171_x0b_d2` | Primitive GF(2^8)/(0x171 = x^8+x^6+x^5+x^4+1) mul-by-0x0b | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (47 LRAT steps) | `circuits/gf256_0x171_x0b_d2_opt13.slp` |
| `hierocrypt_x0c_d3` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x0c | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (322,770 LRAT steps) | `circuits/hierocrypt_x0c_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
