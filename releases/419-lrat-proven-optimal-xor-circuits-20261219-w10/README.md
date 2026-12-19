# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 10 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25428258.svg)](https://doi.org/10.5281/zenodo.25428258)

## Summary

This release provides **10 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_satoh_delta_inv_unbounded` | ASIACRYPT 2001 Satoh et al. AES inverse tower-field isomorphism delta^-1 (256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (127,082 LRAT steps) | `circuits/aes_satoh_delta_inv_unbounded_opt11.slp` |
| `aes_satoh_delta_inv_d3` | ASIACRYPT 2001 Satoh et al. AES inverse tower-field isomorphism delta^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (107,533 LRAT steps) | `circuits/aes_satoh_delta_inv_d3_opt13.slp` |
| `aes_satoh_delta_unbounded` | ASIACRYPT 2001 Satoh et al. AES tower-field isomorphism delta (GF(2^8)/(0x11B) -> GF(((2^2)^2)^2), 256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (81,216 LRAT steps) | `circuits/aes_satoh_delta_unbounded_opt11.slp` |
| `aes_satoh_delta_d3` | ASIACRYPT 2001 Satoh et al. AES tower-field isomorphism delta (GF(2^8)/(0x11B) -> GF(((2^2)^2)^2), 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (155,944 LRAT steps) | `circuits/aes_satoh_delta_d3_opt13.slp` |
| `aes_satoh_m_out_inv_d3` | ASIACRYPT 2001 Satoh et al. AES fused inverse input delta o A_AES^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (170,479 LRAT steps) | `circuits/aes_satoh_m_out_inv_d3_opt13.slp` |
| `aes_satoh_m_out_d3` | ASIACRYPT 2001 Satoh et al. AES fused output affine A_AES o delta^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (206,906 LRAT steps) | `circuits/aes_satoh_m_out_d3_opt13.slp` |
| `aria_sb2_aff_inv_unbounded` | RFC 5794 / KS X 1213 ARIA S-box SB2 inverse affine matrix (unbounded depth) | **12 XOR** | unbounded depth (realized `7`) | `11` UNSAT (355,126 LRAT steps) | `circuits/aria_sb2_aff_inv_unbounded_opt12.slp` |
| `aria_sb2_aff_unbounded` | RFC 5794 / KS X 1213 ARIA S-box SB2 affine matrix (unbounded depth) | **12 XOR** | unbounded depth (realized `8`) | `11` UNSAT (255,926 LRAT steps) | `circuits/aria_sb2_aff_unbounded_opt12.slp` |
| `sm4ni_m1_inv_d3` | SM4-via-AES-NI (sm4ni) inverse input affine isomorphism M1^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (499,258 LRAT steps) | `circuits/sm4ni_m1_inv_d3_opt14.slp` |
| `sm4ni_m1_d3` | SM4-via-AES-NI (sm4ni) input affine isomorphism M1 (GB/T 32907 SM4 -> FIPS 197 AES, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (304,165 LRAT steps) | `circuits/sm4ni_m1_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
