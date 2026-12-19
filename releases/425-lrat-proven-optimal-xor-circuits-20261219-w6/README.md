# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 6 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25430325.svg)](https://doi.org/10.5281/zenodo.25430325)

## Summary

This release provides **6 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `seed_s0_aesni_m1_unbounded` | RFC 4269 / ISO SEED S0-via-AES-NI input bridge M1 = Phi o Frob^3 (root=0x49, 0x163->0x11B, 256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (392,593 LRAT steps) | `circuits/seed_s0_aesni_m1_unbounded_opt11.slp` |
| `seed_s0_aesni_m1_d3` | RFC 4269 / ISO SEED S0-via-AES-NI input bridge M1 = Phi o Frob^3 (root=0x49, 0x163->0x11B, 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (51,534 LRAT steps) | `circuits/seed_s0_aesni_m1_d3_opt12.slp` |
| `seed_s0_aesni_m2_d3` | RFC 4269 / ISO SEED S0-via-AES-NI output bridge M2 = A_S0 o Phi^-1 o A_AES^-1 (root=0x49, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (239,622 LRAT steps) | `circuits/seed_s0_aesni_m2_d3_opt13.slp` |
| `seed_s1_aesni_m1_d3` | RFC 4269 / ISO SEED S1-via-AES-NI input bridge M1 = Phi o Frob^2 (root=0x56, 0x163->0x11B, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (202,402 LRAT steps) | `circuits/seed_s1_aesni_m1_d3_opt13.slp` |
| `seed_s1_aesni_m2_unbounded` | RFC 4269 / ISO SEED S1-via-AES-NI output bridge M2 = A_S1 o Phi^-1 o A_AES^-1 (root=0x56, 256/256 verified) | **12 XOR** | unbounded depth (realized `4`) | `11` UNSAT (779,547 LRAT steps) | `circuits/seed_s1_aesni_m2_unbounded_opt12.slp` |
| `seed_s1_aesni_m2_d3` | RFC 4269 / ISO SEED S1-via-AES-NI output bridge M2 = A_S1 o Phi^-1 o A_AES^-1 (root=0x56, 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (466,014 LRAT steps) | `circuits/seed_s1_aesni_m2_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
