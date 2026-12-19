# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 15 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415435.svg)](https://doi.org/10.5281/zenodo.25415435)

## Summary

This release provides **15 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ccsds_x03_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x03 | **8 XOR** | depth <= 3 (realized `2`) | `7` UNSAT (7,028 LRAT steps) | `circuits/ccsds_x03_d3_opt8.slp` |
| `ccsds_x03_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x03 | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (7,618 LRAT steps) | `circuits/ccsds_x03_unbounded_opt8.slp` |
| `ccsds_x04_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x04 | **4 XOR** | depth <= 3 (realized `2`) | `3` UNSAT (112 LRAT steps) | `circuits/ccsds_x04_d3_opt4.slp` |
| `ccsds_x04_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x04 | **4 XOR** | unbounded depth (realized `2`) | `3` UNSAT (112 LRAT steps) | `circuits/ccsds_x04_unbounded_opt4.slp` |
| `ccsds_x05_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x05 | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (111,354 LRAT steps) | `circuits/ccsds_x05_d3_opt10.slp` |
| `ccsds_x05_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x05 | **10 XOR** | unbounded depth (realized `2`) | `9` UNSAT (137,747 LRAT steps) | `circuits/ccsds_x05_unbounded_opt10.slp` |
| `ccsds_x06_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x06 | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (8,663 LRAT steps) | `circuits/ccsds_x06_d3_opt8.slp` |
| `ccsds_x06_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x06 | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (6,387 LRAT steps) | `circuits/ccsds_x06_unbounded_opt8.slp` |
| `ccsds_x08_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x08 | **5 XOR** | depth <= 3 (realized `3`) | `4` UNSAT (98 LRAT steps) | `circuits/ccsds_x08_d3_opt5.slp` |
| `ccsds_x08_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x08 | **5 XOR** | unbounded depth (realized `3`) | `4` UNSAT (98 LRAT steps) | `circuits/ccsds_x08_unbounded_opt5.slp` |
| `ccsds_x08_d2` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x08 | **6 XOR** | depth <= 2 (realized `2`) | `5` UNSAT (8 LRAT steps) | `circuits/ccsds_x08_d2_opt6.slp` |
| `ccsds_x0c_d3` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x0c | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (27,375 LRAT steps) | `circuits/ccsds_x0c_d3_opt9.slp` |
| `ccsds_x0c_unbounded` | NASA/ESA CCSDS 131.0-B Deep-Space RS GF(2^8)/(0x187) mul-by-0x0c | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (36,982 LRAT steps) | `circuits/ccsds_x0c_unbounded_opt9.slp` |
| `snow3g_x06_d3` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x06 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (153,243 LRAT steps) | `circuits/snow3g_x06_d3_opt10.slp` |
| `snow3g_x09_d3` | 3GPP/ETSI LTE/5G SNOW 3G GF(2^8)/(0x1a9) mul-by-0x09 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (170,802 LRAT steps) | `circuits/snow3g_x09_d3_opt11.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
