# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 11 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25433356.svg)](https://doi.org/10.5281/zenodo.25433356)

## Summary

This release provides **11 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `clefia_x02_d2` | ISO/IEC 29192-2 / RFC 6114 CLEFIA M0/M1 (and DSTU 7624 Kalyna / Whirlpool) GF(2^8) mul x0x02 mod 0x11D | **3 XOR** | depth <= 2 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/clefia_x02_d2_opt3.slp` |
| `clefia_x02_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA M0/M1 (and DSTU 7624 Kalyna / Whirlpool) GF(2^8) mul x0x02 mod 0x11D | **3 XOR** | depth <= 3 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/clefia_x02_d3_opt3.slp` |
| `clefia_x02_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA M0/M1 (and DSTU 7624 Kalyna / Whirlpool) GF(2^8) mul x0x02 mod 0x11D | **3 XOR** | unbounded depth (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/clefia_x02_unbounded_opt3.slp` |
| `grostl_inv_x53_d3` | SHA-3 Finalist Grostl MDS^-1 GF(2^8) mul x0x53 mod 0x11B | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (44,897 LRAT steps) | `circuits/grostl_inv_x53_d3_opt12.slp` |
| `grostl_inv_x53_unbounded` | SHA-3 Finalist Grostl MDS^-1 GF(2^8) mul x0x53 mod 0x11B | **9 XOR** | unbounded depth (realized `5`) | `8` UNSAT (7,286 LRAT steps) | `circuits/grostl_inv_x53_unbounded_opt9.slp` |
| `grostl_inv_x5a_unbounded` | SHA-3 Finalist Grostl MDS^-1 GF(2^8) mul x0x5A mod 0x11B | **12 XOR** | unbounded depth (realized `7`) | `11` UNSAT (315,439 LRAT steps) | `circuits/grostl_inv_x5a_unbounded_opt12.slp` |
| `kalyna_inv_x76_unbounded` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0x76 mod 0x11D | **12 XOR** | unbounded depth (realized `5`) | `11` UNSAT (532,053 LRAT steps) | `circuits/kalyna_inv_x76_unbounded_opt12.slp` |
| `kalyna_inv_x76_d3` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0x76 mod 0x11D | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (441,558 LRAT steps) | `circuits/kalyna_inv_x76_d3_opt14.slp` |
| `kalyna_inv_xad_d2` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0xAD mod 0x11D | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (30 LRAT steps) | `circuits/kalyna_inv_xad_d2_opt8.slp` |
| `kalyna_inv_xad_d3` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0xAD mod 0x11D | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (7,201 LRAT steps) | `circuits/kalyna_inv_xad_d3_opt8.slp` |
| `kalyna_inv_xad_unbounded` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0xAD mod 0x11D | **8 XOR** | unbounded depth (realized `3`) | `7` UNSAT (17,555 LRAT steps) | `circuits/kalyna_inv_xad_unbounded_opt8.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
