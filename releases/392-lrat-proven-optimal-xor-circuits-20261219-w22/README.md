# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 22 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25414411.svg)](https://doi.org/10.5281/zenodo.25414411)

## Summary

This release provides **22 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf256_x09_d3` | FIPS 197 §5.3.3 InvMixColumns mul-by-0x09 over GF(2^8)/(0x11b) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (70,041 LRAT steps) | `circuits/aes_gf256_x09_d3_opt11.slp` |
| `aes_gf256_x09_unbounded` | FIPS 197 §5.3.3 InvMixColumns mul-by-0x09 over GF(2^8)/(0x11b) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (376,373 LRAT steps) | `circuits/aes_gf256_x09_unbounded_opt11.slp` |
| `clefia_x0a_d3` | ISO/IEC 29192-2 CLEFIA M1 MDS mul-by-0x0a over GF(2^8)/(0x11d) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (33,496 LRAT steps) | `circuits/clefia_x0a_d3_opt11.slp` |
| `grostl_x06_d3` | SHA-3 finalist Grostl MDS mul-by-0x06 over GF(2^8)/(0x11b) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (38,326 LRAT steps) | `circuits/grostl_x06_d3_opt11.slp` |
| `kuznyechik_x06_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x06 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (58,153 LRAT steps) | `circuits/kuznyechik_x06_unbounded_opt9.slp` |
| `kuznyechik_x07_d2` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x07 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (57 LRAT steps) | `circuits/kuznyechik_x07_d2_opt10.slp` |
| `kuznyechik_x07_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x07 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (221,656 LRAT steps) | `circuits/kuznyechik_x07_unbounded_opt10.slp` |
| `kuznyechik_x85_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0x85 over GF(2^8)/(0x1c3) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (181,491 LRAT steps) | `circuits/kuznyechik_x85_d3_opt12.slp` |
| `kuznyechik_xfc_d3` | GOST R 34.12-2015 Kuznyechik L-function mul-by-0xfc over GF(2^8)/(0x1c3) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (536,767 LRAT steps) | `circuits/kuznyechik_xfc_d3_opt14.slp` |
| `twofish_x03_d2` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (38 LRAT steps) | `circuits/twofish_x03_d2_opt10.slp` |
| `twofish_x03_unbounded` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x03 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (337,302 LRAT steps) | `circuits/twofish_x03_unbounded_opt10.slp` |
| `twofish_x06_d2` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x06 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (24 LRAT steps) | `circuits/twofish_x06_d2_opt11.slp` |
| `twofish_x06_d3` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x06 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (49,870 LRAT steps) | `circuits/twofish_x06_d3_opt11.slp` |
| `twofish_x07_d3` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x07 | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (316,694 LRAT steps) | `circuits/twofish_x07_d3_opt13.slp` |
| `twofish_x08_d2` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (47 LRAT steps) | `circuits/twofish_x08_d2_opt8.slp` |
| `twofish_x08_unbounded` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x08 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (24,968 LRAT steps) | `circuits/twofish_x08_unbounded_opt8.slp` |
| `twofish_x5b_unbounded` | AES finalist Twofish MDS mul-by-0x5b over GF(2^8)/(0x169) | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (132,189 LRAT steps) | `circuits/twofish_x5b_unbounded_opt10.slp` |
| `whirlpool_x03_d2` | ISO/IEC 10118-3 Whirlpool GF(2^8)/(0x11d) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (45 LRAT steps) | `circuits/whirlpool_x03_d2_opt10.slp` |
| `whirlpool_x03_unbounded` | ISO/IEC 10118-3 Whirlpool GF(2^8)/(0x11d) mul-by-0x03 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (246,040 LRAT steps) | `circuits/whirlpool_x03_unbounded_opt10.slp` |
| `whirlpool_x05_unbounded` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x05 over GF(2^8)/(0x11d) | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (210,375 LRAT steps) | `circuits/whirlpool_x05_unbounded_opt10.slp` |
| `whirlpool_x06_d3` | ISO/IEC 10118-3 / CLEFIA MDS mul-by-0x06 over GF(2^8)/(0x11d) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (39,351 LRAT steps) | `circuits/whirlpool_x06_d3_opt11.slp` |
| `whirlpool_x09_d3` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x09 over GF(2^8)/(0x11d) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (52,315 LRAT steps) | `circuits/whirlpool_x09_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
