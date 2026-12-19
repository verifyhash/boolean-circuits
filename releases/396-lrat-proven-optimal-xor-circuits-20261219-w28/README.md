# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 28 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415245.svg)](https://doi.org/10.5281/zenodo.25415245)

## Summary

This release provides **28 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ccsds_x03_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x03 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (2 LRAT steps) | `circuits/ccsds_x03_d2_opt8.slp` |
| `ccsds_x05_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x05 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (21 LRAT steps) | `circuits/ccsds_x05_d2_opt10.slp` |
| `ccsds_x06_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x06 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (14 LRAT steps) | `circuits/ccsds_x06_d2_opt8.slp` |
| `ccsds_x09_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x09 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (41 LRAT steps) | `circuits/ccsds_x09_d2_opt11.slp` |
| `ccsds_x0a_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x0a | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (30 LRAT steps) | `circuits/ccsds_x0a_d2_opt11.slp` |
| `ccsds_x0b_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x0b | **15 XOR** | depth <= 2 (realized `2`) | `14` UNSAT (55 LRAT steps) | `circuits/ccsds_x0b_d2_opt15.slp` |
| `ccsds_x0c_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x0c | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (19 LRAT steps) | `circuits/ccsds_x0c_d2_opt9.slp` |
| `hierocrypt_x05_unbounded` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x05 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (189,634 LRAT steps) | `circuits/hierocrypt_x05_unbounded_opt10.slp` |
| `hierocrypt_x08_d3` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x08 | **7 XOR** | depth <= 3 (realized `3`) | `6` UNSAT (696 LRAT steps) | `circuits/hierocrypt_x08_d3_opt7.slp` |
| `hierocrypt_x0b_d3` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x0b | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (125,854 LRAT steps) | `circuits/hierocrypt_x0b_d3_opt10.slp` |
| `hierocrypt_x0b_unbounded` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x0b | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (145,757 LRAT steps) | `circuits/hierocrypt_x0b_unbounded_opt10.slp` |
| `shark_x03_unbounded` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x03 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (131,470 LRAT steps) | `circuits/shark_x03_unbounded_opt10.slp` |
| `shark_x04_d3` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x04 | **7 XOR** | depth <= 3 (realized `2`) | `6` UNSAT (1,610 LRAT steps) | `circuits/shark_x04_d3_opt7.slp` |
| `shark_x05_d3` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (65,250 LRAT steps) | `circuits/shark_x05_d3_opt10.slp` |
| `shark_x08_d3` | Daemen-Rijmen SHARK MDS GF(2^8)/(0x1f5) mul-by-0x08 | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (23,631 LRAT steps) | `circuits/shark_x08_d3_opt9.slp` |
| `snow3g_x03_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x03 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (12 LRAT steps) | `circuits/snow3g_x03_d2_opt9.slp` |
| `snow3g_x03_d3` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x03 | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (46,533 LRAT steps) | `circuits/snow3g_x03_d3_opt9.slp` |
| `snow3g_x03_unbounded` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x03 | **9 XOR** | unbounded depth (realized `2`) | `8` UNSAT (45,019 LRAT steps) | `circuits/snow3g_x03_unbounded_opt9.slp` |
| `snow3g_x04_d3` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `2`) | `5` UNSAT (294 LRAT steps) | `circuits/snow3g_x04_d3_opt6.slp` |
| `snow3g_x04_unbounded` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x04 | **6 XOR** | unbounded depth (realized `2`) | `5` UNSAT (294 LRAT steps) | `circuits/snow3g_x04_unbounded_opt6.slp` |
| `snow3g_x05_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x05 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (45 LRAT steps) | `circuits/snow3g_x05_d2_opt12.slp` |
| `snow3g_x06_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x06 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (23 LRAT steps) | `circuits/snow3g_x06_d2_opt10.slp` |
| `snow3g_x06_unbounded` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x06 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (219,326 LRAT steps) | `circuits/snow3g_x06_unbounded_opt10.slp` |
| `snow3g_x07_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x07 | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (42 LRAT steps) | `circuits/snow3g_x07_d2_opt14.slp` |
| `snow3g_x08_d3` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (4,328 LRAT steps) | `circuits/snow3g_x08_d3_opt8.slp` |
| `snow3g_x08_unbounded` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x08 | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (3,964 LRAT steps) | `circuits/snow3g_x08_unbounded_opt8.slp` |
| `snow3g_x08_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x08 | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (18 LRAT steps) | `circuits/snow3g_x08_d2_opt9.slp` |
| `snow3g_x0c_d2` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x0c | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (44 LRAT steps) | `circuits/snow3g_x0c_d2_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
