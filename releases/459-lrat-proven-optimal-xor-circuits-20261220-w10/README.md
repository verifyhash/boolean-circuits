# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 10 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25444115.svg)](https://doi.org/10.5281/zenodo.25444115)


## Summary

This release provides **10 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `camellia_nb_l_in_unbounded` | RFC 3713 / ISO Camellia SBOX1 normal-basis GF(((2^2)^2)^2) (0x169) nu=1 omega=0x2 root=0x1E T o ISO o f (256/256 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (203,724 LRAT steps) | `circuits/camellia_nb_l_in_unbounded_opt11.slp` |
| `camellia_nb_l_in_d3` | RFC 3713 / ISO Camellia SBOX1 normal-basis GF(((2^2)^2)^2) (0x169) nu=1 omega=0x2 root=0x1E T o ISO o f (256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (371,213 LRAT steps) | `circuits/camellia_nb_l_in_d3_opt13.slp` |
| `camellia_nb_t_inv_d3` | RFC 3713 / ISO Camellia SBOX1 normal-basis GF(((2^2)^2)^2) (0x169) nu=1 omega=0x2 root=0x1E T^-1 (65,536/65,536 + 256/256 verified) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (99,400 LRAT steps) | `circuits/camellia_nb_t_inv_d3_opt13.slp` |
| `camellia_nb_t_unbounded` | RFC 3713 / ISO Camellia SBOX1 normal-basis GF(((2^2)^2)^2) (0x169) nu=1 omega=0x2 root=0x1E T (65,536/65,536 + 256/256 verified) | **12 XOR** | unbounded depth (realized `6`) | `11` UNSAT (541,023 LRAT steps) | `circuits/camellia_nb_t_unbounded_opt12.slp` |
| `camellia_nb_t_d3` | RFC 3713 / ISO Camellia SBOX1 normal-basis GF(((2^2)^2)^2) (0x169) nu=1 omega=0x2 root=0x1E T (65,536/65,536 + 256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (245,742 LRAT steps) | `circuits/camellia_nb_t_d3_opt14.slp` |
| `clefia_nb_l_in_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 normal-basis GF(((2^2)^2)^2) (0x11D) nu=1 omega=0xB root=0x48 T o f (256/256 verified) | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (524,523 LRAT steps) | `circuits/clefia_nb_l_in_d3_opt15.slp` |
| `clefia_nb_l_out_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 normal-basis GF(((2^2)^2)^2) (0x11D) nu=1 omega=0xB root=0x48 g o T^-1 (256/256 verified) | **12 XOR** | unbounded depth (realized `6`) | `11` UNSAT (719,007 LRAT steps) | `circuits/clefia_nb_l_out_unbounded_opt12.slp` |
| `clefia_nb_t_inv_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 normal-basis GF(((2^2)^2)^2) (0x11D) nu=1 omega=0xB root=0x48 T^-1 (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (107,754 LRAT steps) | `circuits/clefia_nb_t_inv_unbounded_opt11.slp` |
| `clefia_nb_t_unbounded` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 normal-basis GF(((2^2)^2)^2) (0x11D) nu=1 omega=0xB root=0x48 T (65,536/65,536 + 256/256 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (375,048 LRAT steps) | `circuits/clefia_nb_t_unbounded_opt11.slp` |
| `clefia_nb_t_d3` | ISO/IEC 29192-2 / RFC 6114 CLEFIA S1 normal-basis GF(((2^2)^2)^2) (0x11D) nu=1 omega=0xB root=0x48 T (65,536/65,536 + 256/256 verified) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (29,002 LRAT steps) | `circuits/clefia_nb_t_d3_opt12.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
