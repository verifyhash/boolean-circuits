# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 10 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25428882.svg)](https://doi.org/10.5281/zenodo.25428882)

## Summary

This release provides **10 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_aff_inv_d3` | FIPS 197 sec 5.1.1/5.3.2 AES Inverse S-box affine matrix (depth<=3) | **12 XOR** | depth <= 3 (realized `2`) | `11` UNSAT (271,605 LRAT steps) | `circuits/aes_aff_inv_d3_opt12.slp` |
| `clefia_aesni_m1_inv_d3` | RFC 6114 / ISO CLEFIA S1-via-AES-NI inverse input bridge M1^-1 (256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (6,326 LRAT steps) | `circuits/clefia_aesni_m1_inv_d3_opt10.slp` |
| `clefia_aesni_m1_inv_unbounded` | RFC 6114 / ISO CLEFIA S1-via-AES-NI inverse input bridge M1^-1 (256/256 verified) | **9 XOR** | unbounded depth (realized `6`) | `8` UNSAT (13,575 LRAT steps) | `circuits/clefia_aesni_m1_inv_unbounded_opt9.slp` |
| `clefia_aesni_m1_d3` | RFC 6114 / ISO CLEFIA S1-via-AES-NI input bridge M1 = Phi o f (root=0xfb, 0x11D->0x11B, 256/256 verified) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (4,152 LRAT steps) | `circuits/clefia_aesni_m1_d3_opt9.slp` |
| `clefia_aesni_m1_unbounded` | RFC 6114 / ISO CLEFIA S1-via-AES-NI input bridge M1 = Phi o f (root=0xfb, 0x11D->0x11B, 256/256 verified) | **9 XOR** | unbounded depth (realized `4`) | `8` UNSAT (28,672 LRAT steps) | `circuits/clefia_aesni_m1_unbounded_opt9.slp` |
| `clefia_aesni_m2_inv_d3` | RFC 6114 / ISO CLEFIA S1-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (247,680 LRAT steps) | `circuits/clefia_aesni_m2_inv_d3_opt13.slp` |
| `clefia_aesni_m2_d3` | RFC 6114 / ISO CLEFIA S1-via-AES-NI output bridge M2 = g o Phi^-1 o A_AES^-1 (root=0xfb, 256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (1,065,192 LRAT steps) | `circuits/clefia_aesni_m2_d3_opt14.slp` |
| `grostl_x04_d2` | SHA-3 Finalist Grostl MDS GF(2^8) mul x0x04 mod 0x11B (completes Grostl MDS) | **5 XOR** | depth <= 2 (realized `2`) | `4` UNSAT (193 LRAT steps) | `circuits/grostl_x04_d2_opt5.slp` |
| `grostl_x04_d3` | SHA-3 Finalist Grostl MDS GF(2^8) mul x0x04 mod 0x11B (completes Grostl MDS) | **5 XOR** | depth <= 3 (realized `2`) | `4` UNSAT (193 LRAT steps) | `circuits/grostl_x04_d3_opt5.slp` |
| `grostl_x04_unbounded` | SHA-3 Finalist Grostl MDS GF(2^8) mul x0x04 mod 0x11B (completes Grostl MDS) | **5 XOR** | unbounded depth (realized `2`) | `4` UNSAT (193 LRAT steps) | `circuits/grostl_x04_unbounded_opt5.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
