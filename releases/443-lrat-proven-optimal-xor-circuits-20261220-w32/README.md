# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 32 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25439852.svg)](https://doi.org/10.5281/zenodo.25439852)


## Summary

This release provides **32 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf242_lc_l_out_d3` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 A_AES o T^-1 (256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (284,968 LRAT steps) | `circuits/aes_gf242_lc_l_out_d3_opt14.slp` |
| `aes_gf242_lc_t_inv_d2` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (24 LRAT steps) | `circuits/aes_gf242_lc_t_inv_d2_opt11.slp` |
| `aes_gf242_lc_t_inv_d3` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (47,964 LRAT steps) | `circuits/aes_gf242_lc_t_inv_d3_opt11.slp` |
| `aes_gf242_lc_t_inv_unbounded` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (780,172 LRAT steps) | `circuits/aes_gf242_lc_t_inv_unbounded_opt11.slp` |
| `aes_gf242_lc_t_unbounded` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 T (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `7`) | `10` UNSAT (212,580 LRAT steps) | `circuits/aes_gf242_lc_t_unbounded_opt11.slp` |
| `aes_gf242_lc_t_d3` | FIPS 197 AES GF((2^4)^2) p4=0x13 lam=0xC root=0x40 T (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (42,657 LRAT steps) | `circuits/aes_gf242_lc_t_d3_opt12.slp` |
| `aes_mentens_l_out_inv_d3` | Mentens et al. (CT-RSA 2005) AES GF((2^4)^2) p4=0x13 lam=0xD root=0x4B T o A_AES^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (160,285 LRAT steps) | `circuits/aes_mentens_l_out_inv_d3_opt12.slp` |
| `aes_mentens_l_out_d3` | Mentens et al. (CT-RSA 2005) AES GF((2^4)^2) p4=0x13 lam=0xD root=0x4B A_AES o T^-1 (256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (142,629 LRAT steps) | `circuits/aes_mentens_l_out_d3_opt12.slp` |
| `aes_mentens_t_inv_d3` | Mentens et al. (CT-RSA 2005) AES GF((2^4)^2) p4=0x13 lam=0xD root=0x4B T^-1 (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (79,011 LRAT steps) | `circuits/aes_mentens_t_inv_d3_opt12.slp` |
| `aes_mentens_t_unbounded` | Mentens et al. (CT-RSA 2005) AES GF((2^4)^2) p4=0x13 lam=0xD root=0x4B T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `4`) | `11` UNSAT (478,567 LRAT steps) | `circuits/aes_mentens_t_unbounded_opt12.slp` |
| `aes_mentens_t_d3` | Mentens et al. (CT-RSA 2005) AES GF((2^4)^2) p4=0x13 lam=0xD root=0x4B T (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (236,524 LRAT steps) | `circuits/aes_mentens_t_d3_opt13.slp` |
| `aes_wolkerstorfer_t_inv_unbounded` | Wolkerstorfer-Oswald-Lamberger (CT-RSA 2002) AES GF((2^4)^2) p4=0x13 lam=0xE root=0x26 T^-1 (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `7`) | `9` UNSAT (20,851 LRAT steps) | `circuits/aes_wolkerstorfer_t_inv_unbounded_opt10.slp` |
| `aes_wolkerstorfer_t_inv_d3` | Wolkerstorfer-Oswald-Lamberger (CT-RSA 2002) AES GF((2^4)^2) p4=0x13 lam=0xE root=0x26 T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (218,427 LRAT steps) | `circuits/aes_wolkerstorfer_t_inv_d3_opt13.slp` |
| `aes_wolkerstorfer_t_d3` | Wolkerstorfer-Oswald-Lamberger (CT-RSA 2002) AES GF((2^4)^2) p4=0x13 lam=0xE root=0x26 T (65,536/65,536 + 256/256 verified) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (4,002 LRAT steps) | `circuits/aes_wolkerstorfer_t_d3_opt10.slp` |
| `aes_wolkerstorfer_t_unbounded` | Wolkerstorfer-Oswald-Lamberger (CT-RSA 2002) AES GF((2^4)^2) p4=0x13 lam=0xE root=0x26 T (65,536/65,536 + 256/256 verified) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (101,247 LRAT steps) | `circuits/aes_wolkerstorfer_t_unbounded_opt10.slp` |
| `aes_wolkerstorfer_t_d2` | Wolkerstorfer-Oswald-Lamberger (CT-RSA 2002) AES GF((2^4)^2) p4=0x13 lam=0xE root=0x26 T (65,536/65,536 + 256/256 verified) | **11 XOR** | depth <= 2 (realized `2`) | `10` UNSAT (19 LRAT steps) | `circuits/aes_wolkerstorfer_t_d2_opt11.slp` |
| `fugue_x05_d2` | NIST SHA-3 Finalist Fugue Super-Mix x0x05 mod 0x11B | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (27 LRAT steps) | `circuits/fugue_x05_d2_opt10.slp` |
| `fugue_x05_d3` | NIST SHA-3 Finalist Fugue Super-Mix x0x05 mod 0x11B | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (8,153 LRAT steps) | `circuits/fugue_x05_d3_opt10.slp` |
| `hierocrypt_x03_d3` | CRYPTREC Hierocrypt-3 MDS x0x03 mod 0x163 | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (889 LRAT steps) | `circuits/hierocrypt_x03_d3_opt9.slp` |
| `hierocrypt_x04_d2` | CRYPTREC Hierocrypt-3 MDS x0x04 mod 0x163 | **5 XOR** | depth <= 2 (realized `2`) | `4` UNSAT (193 LRAT steps) | `circuits/hierocrypt_x04_d2_opt5.slp` |
| `hierocrypt_x04_d3` | CRYPTREC Hierocrypt-3 MDS x0x04 mod 0x163 | **5 XOR** | depth <= 3 (realized `2`) | `4` UNSAT (193 LRAT steps) | `circuits/hierocrypt_x04_d3_opt5.slp` |
| `hierocrypt_x05_d3` | CRYPTREC Hierocrypt-3 MDS x0x05 mod 0x163 | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (9,507 LRAT steps) | `circuits/hierocrypt_x05_d3_opt10.slp` |
| `hierocrypt_x08_d2` | CRYPTREC Hierocrypt-3 MDS x0x08 mod 0x163 | **8 XOR** | depth <= 2 (realized `2`) | `7` UNSAT (4 LRAT steps) | `circuits/hierocrypt_x08_d2_opt8.slp` |
| `hierocrypt_x0a_d3` | CRYPTREC Hierocrypt-3 MDS x0x0A mod 0x163 | **11 XOR** | depth <= 3 (realized `2`) | `10` UNSAT (60,335 LRAT steps) | `circuits/hierocrypt_x0a_d3_opt11.slp` |
| `khazad_x03_d3` | ISO/NESSIE KHAZAD/ANUBIS H-matrix x0x03 mod 0x11D | **10 XOR** | depth <= 3 (realized `2`) | `9` UNSAT (2,675 LRAT steps) | `circuits/khazad_x03_d3_opt10.slp` |
| `khazad_x04_d2` | ISO/NESSIE KHAZAD/ANUBIS H-matrix x0x04 mod 0x11D | **5 XOR** | depth <= 2 (realized `2`) | `4` UNSAT (1 LRAT steps) | `circuits/khazad_x04_d2_opt5.slp` |
| `khazad_x04_d3` | ISO/NESSIE KHAZAD/ANUBIS H-matrix x0x04 mod 0x11D | **5 XOR** | depth <= 3 (realized `2`) | `4` UNSAT (228 LRAT steps) | `circuits/khazad_x04_d3_opt5.slp` |
| `khazad_x05_d3` | ISO/NESSIE KHAZAD/ANUBIS H-matrix x0x05 mod 0x11D | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (6,750 LRAT steps) | `circuits/khazad_x05_d3_opt10.slp` |
| `khazad_x08_d3` | ISO/NESSIE KHAZAD/ANUBIS H-matrix x0x08 mod 0x11D | **8 XOR** | depth <= 3 (realized `3`) | `7` UNSAT (4,273 LRAT steps) | `circuits/khazad_x08_d3_opt8.slp` |
| `shark_x04_d2` | IACR SHARK MDS x0x04 mod 0x1F5 | **7 XOR** | depth <= 2 (realized `2`) | `6` UNSAT (1,338 LRAT steps) | `circuits/shark_x04_d2_opt7.slp` |
| `shark_x06_d3` | IACR SHARK MDS x0x06 mod 0x1F5 | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (47,131 LRAT steps) | `circuits/shark_x06_d3_opt11.slp` |
| `shark_x07_d3` | IACR SHARK MDS x0x07 mod 0x1F5 | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (579,649 LRAT steps) | `circuits/shark_x07_d3_opt13.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
