# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 17 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25412762.svg)](https://doi.org/10.5281/zenodo.25412762)

## Summary

This release provides **17 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_aff_inv_d2` | FIPS 197 §5.3.2 AES Inverse S-box 8x8 binary affine matrix (linear part) | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (13 LRAT steps) | `circuits/aes_aff_inv_d2_opt12.slp` |
| `grostl_x06_d2` | SHA-3 finalist Grostl MDS mul-by-0x06 over GF(2^8)/(0x11b) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (4 LRAT steps) | `circuits/grostl_x06_d2_opt11.slp` |
| `kuznyechik_x03_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x03 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (3,134 LRAT steps) | `circuits/kuznyechik_x03_unbounded_opt8.slp` |
| `kuznyechik_x05_d2` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (3 LRAT steps) | `circuits/kuznyechik_x05_d2_opt10.slp` |
| `kuznyechik_x05_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x05 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (47,649 LRAT steps) | `circuits/kuznyechik_x05_unbounded_opt10.slp` |
| `kuznyechik_x06_d2` | GOST R 34.12-2015 / RFC 7801 Kuznyechik GF(2^8)/(0x1c3) mul-by-0x06 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (3 LRAT steps) | `circuits/kuznyechik_x06_d2_opt9.slp` |
| `kuznyechik_x10_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik L-function mul-by-0x10 over GF(2^8)/(0x1c3) | **7 XOR** | unbounded depth (realized `4`) | `6` UNSAT (535 LRAT steps) | `circuits/kuznyechik_x10_unbounded_opt7.slp` |
| `kuznyechik_x10_d2` | GOST R 34.12-2015 / RFC 7801 Kuznyechik L-function mul-by-0x10 over GF(2^8)/(0x1c3) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (6 LRAT steps) | `circuits/kuznyechik_x10_d2_opt9.slp` |
| `kuznyechik_x20_unbounded` | GOST R 34.12-2015 / RFC 7801 Kuznyechik L-function mul-by-0x20 over GF(2^8)/(0x1c3) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (12,622 LRAT steps) | `circuits/kuznyechik_x20_unbounded_opt9.slp` |
| `sm4_aff_inv_gbt_d2` | GB/T 32907 / ISO/IEC 18033-3 SM4 Inverse S-box 8x8 binary affine matrix (row0=0xD3^-1, verified vs S[0..7]) | **16 XOR** | depth <= 2 (realized `2`) | `15` UNSAT (107 LRAT steps) | `circuits/sm4_aff_inv_gbt_d2_opt16.slp` |
| `twofish_x04_unbounded` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (224 LRAT steps) | `circuits/twofish_x04_unbounded_opt6.slp` |
| `twofish_x05_d2` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x05 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (1 LRAT steps) | `circuits/twofish_x05_d2_opt8.slp` |
| `twofish_x05_unbounded` | AES finalist Twofish GF(2^8)/(0x169) mul-by-0x05 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (2,964 LRAT steps) | `circuits/twofish_x05_unbounded_opt8.slp` |
| `whirlpool_x04_unbounded` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x04 over GF(2^8)/(0x11d) | **5 XOR** | unbounded depth (realized `2`) | `4` UNSAT (32 LRAT steps) | `circuits/whirlpool_x04_unbounded_opt5.slp` |
| `whirlpool_x06_d2` | ISO/IEC 10118-3 / CLEFIA MDS mul-by-0x06 over GF(2^8)/(0x11d) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (7 LRAT steps) | `circuits/whirlpool_x06_d2_opt11.slp` |
| `whirlpool_x08_d2` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x08 over GF(2^8)/(0x11d) | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (6 LRAT steps) | `circuits/whirlpool_x08_d2_opt8.slp` |
| `whirlpool_x08_unbounded` | ISO/IEC 10118-3 Whirlpool MDS mul-by-0x08 over GF(2^8)/(0x11d) | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (8,724 LRAT steps) | `circuits/whirlpool_x08_unbounded_opt8.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
