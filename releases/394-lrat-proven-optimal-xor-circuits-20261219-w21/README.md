# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 21 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25414812.svg)](https://doi.org/10.5281/zenodo.25414812)

## Summary

This release provides **21 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_aff_fwd_d3` | FIPS 197 §5.1.1 AES Forward S-box 8x8 binary affine matrix (linear part, verified vs S[0..7]) | **16 XOR** | depth <= 3 (realized `3`) | `15` UNSAT (374,068 LRAT steps) | `circuits/aes_aff_fwd_d3_opt16.slp` |
| `hierocrypt_x03_d2` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (2 LRAT steps) | `circuits/hierocrypt_x03_d2_opt9.slp` |
| `hierocrypt_x03_unbounded` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (50,941 LRAT steps) | `circuits/hierocrypt_x03_unbounded_opt9.slp` |
| `hierocrypt_x04_unbounded` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x04 | **5 XOR** | unbounded depth (realized `2`) | `4` UNSAT (3,570 LRAT steps) | `circuits/hierocrypt_x04_unbounded_opt5.slp` |
| `hierocrypt_x05_d2` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (46 LRAT steps) | `circuits/hierocrypt_x05_d2_opt10.slp` |
| `hierocrypt_x06_d2` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x06 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (29 LRAT steps) | `circuits/hierocrypt_x06_d2_opt11.slp` |
| `hierocrypt_x08_unbounded` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x08 | **7 XOR** | unbounded depth (realized `3`) | `6` UNSAT (7,238 LRAT steps) | `circuits/hierocrypt_x08_unbounded_opt7.slp` |
| `hierocrypt_x0a_d2` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x0a | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (80 LRAT steps) | `circuits/hierocrypt_x0a_d2_opt11.slp` |
| `hierocrypt_x0b_d2` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x0b | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (79 LRAT steps) | `circuits/hierocrypt_x0b_d2_opt10.slp` |
| `kuznyechik_x10_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0x10 over GF(2^8)/(0x1c3) | **7 XOR** | depth <= 3 (realized `3`) | `6` UNSAT (510 LRAT steps) | `circuits/kuznyechik_x10_d3_opt7.slp` |
| `kuznyechik_x20_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0x20 over GF(2^8)/(0x1c3) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (4,654 LRAT steps) | `circuits/kuznyechik_x20_d3_opt9.slp` |
| `kuznyechik_xfb_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0xfb over GF(2^8)/(0x1c3) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (528,150 LRAT steps) | `circuits/kuznyechik_xfb_d3_opt15.slp` |
| `shark_x03_d2` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (32 LRAT steps) | `circuits/shark_x03_d2_opt10.slp` |
| `shark_x03_d3` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x03 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (258,661 LRAT steps) | `circuits/shark_x03_d3_opt10.slp` |
| `shark_x04_unbounded` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x04 | **7 XOR** | unbounded depth (realized `2`) | `6` UNSAT (7,698 LRAT steps) | `circuits/shark_x04_unbounded_opt7.slp` |
| `shark_x05_unbounded` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x05 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (150,075 LRAT steps) | `circuits/shark_x05_unbounded_opt10.slp` |
| `shark_x05_d2` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x05 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (101 LRAT steps) | `circuits/shark_x05_d2_opt11.slp` |
| `shark_x06_d2` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x06 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (113 LRAT steps) | `circuits/shark_x06_d2_opt12.slp` |
| `shark_x08_d2` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x08 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (35 LRAT steps) | `circuits/shark_x08_d2_opt10.slp` |
| `shark_x08_unbounded` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x08 | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (38,791 LRAT steps) | `circuits/shark_x08_unbounded_opt9.slp` |
| `whirlpool_x07_d3` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x07 over GF(2^8)/(0x11d) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (470,837 LRAT steps) | `circuits/whirlpool_x07_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
