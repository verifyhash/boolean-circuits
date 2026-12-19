# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 32 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415756.svg)](https://doi.org/10.5281/zenodo.25415756)

## Summary

This release provides **32 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `gf256_0x12b_x03_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x03 | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (12 LRAT steps) | `circuits/gf256_0x12b_x03_d2_opt10.slp` |
| `gf256_0x12b_x03_d3` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x03 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (89,321 LRAT steps) | `circuits/gf256_0x12b_x03_d3_opt10.slp` |
| `gf256_0x12b_x03_unbounded` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x03 | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (152,625 LRAT steps) | `circuits/gf256_0x12b_x03_unbounded_opt10.slp` |
| `gf256_0x12b_x04_d3` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x04 | **6 XOR** | depth <= 3 (realized `1`) | `5` UNSAT (703 LRAT steps) | `circuits/gf256_0x12b_x04_d3_opt6.slp` |
| `gf256_0x12b_x04_unbounded` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x04 | **6 XOR** | unbounded depth (realized `1`) | `5` UNSAT (703 LRAT steps) | `circuits/gf256_0x12b_x04_unbounded_opt6.slp` |
| `gf256_0x12b_x05_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x05 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (30 LRAT steps) | `circuits/gf256_0x12b_x05_d2_opt11.slp` |
| `gf256_0x12b_x06_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x06 | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (30 LRAT steps) | `circuits/gf256_0x12b_x06_d2_opt13.slp` |
| `gf256_0x12b_x08_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (1 LRAT steps) | `circuits/gf256_0x12b_x08_d2_opt8.slp` |
| `gf256_0x12b_x08_d3` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x08 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (8,010 LRAT steps) | `circuits/gf256_0x12b_x08_d3_opt8.slp` |
| `gf256_0x12b_x08_unbounded` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x08 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (7,771 LRAT steps) | `circuits/gf256_0x12b_x08_unbounded_opt8.slp` |
| `gf256_0x12b_x09_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x09 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (30 LRAT steps) | `circuits/gf256_0x12b_x09_d2_opt8.slp` |
| `gf256_0x12b_x09_d3` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x09 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (6,572 LRAT steps) | `circuits/gf256_0x12b_x09_d3_opt8.slp` |
| `gf256_0x12b_x09_unbounded` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x09 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (6,428 LRAT steps) | `circuits/gf256_0x12b_x09_unbounded_opt8.slp` |
| `gf256_0x12b_x0a_d2` | IEEE 802.11 / Classic McEliece / Goppa GF(2^8)/(0x12b) mul-by-0x0a | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (39 LRAT steps) | `circuits/gf256_0x12b_x0a_d2_opt12.slp` |
| `gf256_0x18d_x03_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x03 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (1 LRAT steps) | `circuits/gf256_0x18d_x03_d2_opt8.slp` |
| `gf256_0x18d_x03_d3` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x03 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (8,670 LRAT steps) | `circuits/gf256_0x18d_x03_d3_opt8.slp` |
| `gf256_0x18d_x03_unbounded` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x03 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (7,263 LRAT steps) | `circuits/gf256_0x18d_x03_unbounded_opt8.slp` |
| `gf256_0x18d_x04_d3` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x04 | **5 XOR** | depth <= 3 (realized `2`) | `4` UNSAT (123 LRAT steps) | `circuits/gf256_0x18d_x04_d3_opt5.slp` |
| `gf256_0x18d_x04_unbounded` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x04 | **5 XOR** | unbounded depth (realized `2`) | `4` UNSAT (123 LRAT steps) | `circuits/gf256_0x18d_x04_unbounded_opt5.slp` |
| `gf256_0x18d_x05_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x05 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (41 LRAT steps) | `circuits/gf256_0x18d_x05_d2_opt11.slp` |
| `gf256_0x18d_x06_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x06 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (26 LRAT steps) | `circuits/gf256_0x18d_x06_d2_opt8.slp` |
| `gf256_0x18d_x06_d3` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x06 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (8,548 LRAT steps) | `circuits/gf256_0x18d_x06_d3_opt8.slp` |
| `gf256_0x18d_x06_unbounded` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x06 | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (7,591 LRAT steps) | `circuits/gf256_0x18d_x06_unbounded_opt8.slp` |
| `gf256_0x18d_x08_d3` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x08 | **7 XOR** | depth <= 3 (realized `3`) | `6` UNSAT (1,520 LRAT steps) | `circuits/gf256_0x18d_x08_d3_opt7.slp` |
| `gf256_0x18d_x08_unbounded` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x08 | **7 XOR** | unbounded depth (realized `3`) | `6` UNSAT (1,540 LRAT steps) | `circuits/gf256_0x18d_x08_unbounded_opt7.slp` |
| `gf256_0x18d_x08_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x08 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (4 LRAT steps) | `circuits/gf256_0x18d_x08_d2_opt8.slp` |
| `gf256_0x18d_x09_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x09 | **12 XOR** | depth <= 2 (realized `2`) | `11` UNSAT (50 LRAT steps) | `circuits/gf256_0x18d_x09_d2_opt12.slp` |
| `gf256_0x18d_x0a_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x0a | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (55 LRAT steps) | `circuits/gf256_0x18d_x0a_d2_opt13.slp` |
| `gf256_0x18d_x0c_d2` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x0c | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (36 LRAT steps) | `circuits/gf256_0x18d_x0c_d2_opt8.slp` |
| `gf256_0x18d_x0c_d3` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x0c | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (9,553 LRAT steps) | `circuits/gf256_0x18d_x0c_d3_opt8.slp` |
| `gf256_0x18d_x0c_unbounded` | ISO/IEC / Blu-ray / RAID / RS GF(2^8)/(0x18d) mul-by-0x0c | **8 XOR** | unbounded depth (realized `2`) | `7` UNSAT (6,823 LRAT steps) | `circuits/gf256_0x18d_x0c_unbounded_opt8.slp` |
| `hierocrypt_x06_d3` | CRYPTREC/NESSIE Hierocrypt-3 MDS GF(2^8)/(0x163) mul-by-0x06 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (240,399 LRAT steps) | `circuits/hierocrypt_x06_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
