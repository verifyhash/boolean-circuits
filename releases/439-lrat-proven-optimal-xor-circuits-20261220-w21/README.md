# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 21 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25436965.svg)](https://doi.org/10.5281/zenodo.25436965)

## Summary

This release provides **21 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aria_x2_aesni_m2_inv_unbounded` | RFC 5794 / KS X 1213 ARIA X2-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **12 XOR** | unbounded depth (realized `4`) | `11` UNSAT (535,451 LRAT steps) | `circuits/aria_x2_aesni_m2_inv_unbounded_opt12.slp` |
| `aria_x2_aesni_m2_inv_d3` | RFC 5794 / KS X 1213 ARIA X2-via-AES-NI inverse output bridge M2^-1 (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (493,654 LRAT steps) | `circuits/aria_x2_aesni_m2_inv_d3_opt13.slp` |
| `hierocrypt_x02_d2` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x02 mod 0x163 | **3 XOR** | depth <= 2 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/hierocrypt_x02_d2_opt3.slp` |
| `hierocrypt_x02_d3` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x02 mod 0x163 | **3 XOR** | depth <= 3 (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/hierocrypt_x02_d3_opt3.slp` |
| `hierocrypt_x02_unbounded` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x02 mod 0x163 | **3 XOR** | unbounded depth (realized `1`) | `2` UNSAT (34 LRAT steps) | `circuits/hierocrypt_x02_unbounded_opt3.slp` |
| `hierocrypt_x07_d3` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x07 mod 0x163 | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (287,578 LRAT steps) | `circuits/hierocrypt_x07_d3_opt13.slp` |
| `hierocrypt_x09_d2` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x09 mod 0x163 | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (30 LRAT steps) | `circuits/hierocrypt_x09_d2_opt11.slp` |
| `hierocrypt_x09_d3` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x09 mod 0x163 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (25,371 LRAT steps) | `circuits/hierocrypt_x09_d3_opt11.slp` |
| `hierocrypt_x0d_d2` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x0D mod 0x163 | **16 XOR** | depth <= 2 (realized `2`) | `15` UNSAT (93 LRAT steps) | `circuits/hierocrypt_x0d_d2_opt16.slp` |
| `hierocrypt_x0e_d3` | CRYPTREC Hierocrypt-3 GF(2^8) mul x0x0E mod 0x163 | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (259,312 LRAT steps) | `circuits/hierocrypt_x0e_d3_opt13.slp` |
| `shark_x02_d2` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x02 mod 0x1F5 | **5 XOR** | depth <= 2 (realized `1`) | `4` UNSAT (88 LRAT steps) | `circuits/shark_x02_d2_opt5.slp` |
| `shark_x02_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x02 mod 0x1F5 | **5 XOR** | depth <= 3 (realized `1`) | `4` UNSAT (88 LRAT steps) | `circuits/shark_x02_d3_opt5.slp` |
| `shark_x02_unbounded` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x02 mod 0x1F5 | **5 XOR** | unbounded depth (realized `1`) | `4` UNSAT (88 LRAT steps) | `circuits/shark_x02_unbounded_opt5.slp` |
| `shark_x09_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x09 mod 0x1F5 | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (179,211 LRAT steps) | `circuits/shark_x09_d3_opt12.slp` |
| `shark_x0a_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0A mod 0x1F5 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (43,963 LRAT steps) | `circuits/shark_x0a_d3_opt11.slp` |
| `shark_x0a_unbounded` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0A mod 0x1F5 | **11 XOR** | unbounded depth (realized `3`) | `10` UNSAT (241,291 LRAT steps) | `circuits/shark_x0a_unbounded_opt11.slp` |
| `shark_x0a_d2` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0A mod 0x1F5 | **13 XOR** | depth <= 2 (realized `2`) | `12` UNSAT (21 LRAT steps) | `circuits/shark_x0a_d2_opt13.slp` |
| `shark_x0b_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0B mod 0x1F5 | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (507,296 LRAT steps) | `circuits/shark_x0b_d3_opt14.slp` |
| `shark_x0c_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0C mod 0x1F5 | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (116,881 LRAT steps) | `circuits/shark_x0c_d3_opt12.slp` |
| `shark_x0d_d2` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0D mod 0x1F5 | **14 XOR** | depth <= 2 (realized `2`) | `13` UNSAT (59 LRAT steps) | `circuits/shark_x0d_d2_opt14.slp` |
| `shark_x0e_d3` | IACR SHARK (Daemen-Rijmen-Preneel 1996) GF(2^8) mul x0x0E mod 0x1F5 | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (239,215 LRAT steps) | `circuits/shark_x0e_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
