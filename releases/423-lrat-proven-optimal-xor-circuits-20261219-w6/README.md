# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 6 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429730.svg)](https://doi.org/10.5281/zenodo.25429730)

## Summary

This release provides **6 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `camellia_aesni_m1_inv_d3` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI inverse input bridge M1^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (344,662 LRAT steps) | `circuits/camellia_aesni_m1_inv_d3_opt14.slp` |
| `camellia_aesni_m1_d3` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI input bridge M1 = Phi o iso o f (root=0x1f, 0x169->0x11B, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (437,476 LRAT steps) | `circuits/camellia_aesni_m1_d3_opt13.slp` |
| `camellia_aesni_m2_inv_unbounded` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **12 XOR** | unbounded depth (realized `7`) | `11` UNSAT (779,256 LRAT steps) | `circuits/camellia_aesni_m2_inv_unbounded_opt12.slp` |
| `camellia_aesni_m2_inv_d3` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (134,003 LRAT steps) | `circuits/camellia_aesni_m2_inv_d3_opt14.slp` |
| `camellia_aesni_m2_unbounded` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI output bridge M2 = h o iso^-1 o Phi^-1 o A_AES^-1 (root=0x1f, 256/256 verified) | **12 XOR** | unbounded depth (realized `7`) | `11` UNSAT (586,907 LRAT steps) | `circuits/camellia_aesni_m2_unbounded_opt12.slp` |
| `camellia_aesni_m2_d3` | RFC 3713 / ISO Camellia SBOX1-via-AES-NI output bridge M2 = h o iso^-1 o Phi^-1 o A_AES^-1 (root=0x1f, 256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (348,600 LRAT steps) | `circuits/camellia_aesni_m2_d3_opt14.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
