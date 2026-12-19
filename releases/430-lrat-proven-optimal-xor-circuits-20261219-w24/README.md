# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 24 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25431613.svg)](https://doi.org/10.5281/zenodo.25431613)

## Summary

This release provides **24 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `clefia_whirlpool_frob1_d2` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (24 LRAT steps) | `circuits/clefia_whirlpool_frob1_d2_opt10.slp` |
| `clefia_whirlpool_frob1_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (23,962 LRAT steps) | `circuits/clefia_whirlpool_frob1_d3_opt9.slp` |
| `clefia_whirlpool_frob1_unbounded` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (126,099 LRAT steps) | `circuits/clefia_whirlpool_frob1_unbounded_opt9.slp` |
| `clefia_whirlpool_frob2_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **11 XOR** | depth <= 3 (realized `3`) | `10` UNSAT (55,524 LRAT steps) | `circuits/clefia_whirlpool_frob2_d3_opt11.slp` |
| `clefia_whirlpool_frob3_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (294,120 LRAT steps) | `circuits/clefia_whirlpool_frob3_d3_opt13.slp` |
| `clefia_whirlpool_frob4_unbounded` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **11 XOR** | unbounded depth (realized `6`) | `10` UNSAT (146,651 LRAT steps) | `circuits/clefia_whirlpool_frob4_unbounded_opt11.slp` |
| `clefia_whirlpool_frob4_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (105,746 LRAT steps) | `circuits/clefia_whirlpool_frob4_d3_opt13.slp` |
| `clefia_whirlpool_frob5_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (266,390 LRAT steps) | `circuits/clefia_whirlpool_frob5_d3_opt12.slp` |
| `clefia_whirlpool_frob6_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (315,920 LRAT steps) | `circuits/clefia_whirlpool_frob6_d3_opt12.slp` |
| `clefia_whirlpool_frob7_d3` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (17,122 LRAT steps) | `circuits/clefia_whirlpool_frob7_d3_opt9.slp` |
| `clefia_whirlpool_frob7_unbounded` | ISO CLEFIA / Whirlpool GF(2^8)/(0x11D) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (142,972 LRAT steps) | `circuits/clefia_whirlpool_frob7_unbounded_opt9.slp` |
| `seed_frob1_d2` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **10 XOR** | depth <= 2 (realized `2`) | `9` UNSAT (22 LRAT steps) | `circuits/seed_frob1_d2_opt10.slp` |
| `seed_frob1_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (3,832 LRAT steps) | `circuits/seed_frob1_d3_opt9.slp` |
| `seed_frob1_unbounded` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^2 (256/256 verified, M_1*M_7=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (29,882 LRAT steps) | `circuits/seed_frob1_unbounded_opt9.slp` |
| `seed_frob2_unbounded` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **10 XOR** | unbounded depth (realized `5`) | `9` UNSAT (54,774 LRAT steps) | `circuits/seed_frob2_unbounded_opt10.slp` |
| `seed_frob2_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^4 (256/256 verified, M_2*M_6=I) | **12 XOR** | depth <= 3 (realized `3`) | `11` UNSAT (157,986 LRAT steps) | `circuits/seed_frob2_d3_opt12.slp` |
| `seed_frob3_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^8 (256/256 verified, M_3*M_5=I) | **13 XOR** | depth <= 3 (realized `3`) | `12` UNSAT (57,357 LRAT steps) | `circuits/seed_frob3_d3_opt13.slp` |
| `seed_frob4_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^16 (256/256 verified, M_4*M_4=I) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (516,671 LRAT steps) | `circuits/seed_frob4_d3_opt14.slp` |
| `seed_frob5_unbounded` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^32 (256/256 verified, M_5*M_3=I) | **12 XOR** | unbounded depth (realized `6`) | `11` UNSAT (517,599 LRAT steps) | `circuits/seed_frob5_unbounded_opt12.slp` |
| `seed_frob6_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **10 XOR** | depth <= 3 (realized `3`) | `9` UNSAT (5,434 LRAT steps) | `circuits/seed_frob6_d3_opt10.slp` |
| `seed_frob6_unbounded` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^64 (256/256 verified, M_6*M_2=I) | **10 XOR** | unbounded depth (realized `3`) | `9` UNSAT (368,946 LRAT steps) | `circuits/seed_frob6_unbounded_opt10.slp` |
| `seed_frob7_d2` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | depth <= 2 (realized `2`) | `8` UNSAT (14 LRAT steps) | `circuits/seed_frob7_d2_opt9.slp` |
| `seed_frob7_d3` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | depth <= 3 (realized `3`) | `8` UNSAT (2,714 LRAT steps) | `circuits/seed_frob7_d3_opt9.slp` |
| `seed_frob7_unbounded` | RFC 4269 / ISO Korean SEED GF(2^8)/(0x163) Itoh-Tsujii Frobenius map x -> x^128 (256/256 verified, M_7*M_1=I) | **9 XOR** | unbounded depth (realized `3`) | `8` UNSAT (32,935 LRAT steps) | `circuits/seed_frob7_unbounded_opt9.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
