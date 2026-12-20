# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 4 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25437787.svg)](https://doi.org/10.5281/zenodo.25437787)

## Summary

This release provides **4 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aes_gf222_l_out_d3` | FIPS 197 AES GF(((2^2)^2)^2) fused output affine A_AES o T^-1 (phi=2, lam=0x9, 256/256 verified) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (838,585 LRAT steps) | `circuits/aes_gf222_l_out_d3_opt14.slp` |
| `seed_gf242_t_inv_unbounded` | RFC 4269 / ISO Korean SEED GF((2^4)^2) inverse tower-field isomorphism T^-1 (65,536/65,536 verified) | **11 XOR** | unbounded depth (realized `4`) | `10` UNSAT (614,014 LRAT steps) | `circuits/seed_gf242_t_inv_unbounded_opt11.slp` |
| `seed_gf242_t_unbounded` | RFC 4269 / ISO Korean SEED GF((2^4)^2) polynomial tower-field isomorphism T (65,536/65,536 verified) | **11 XOR** | unbounded depth (realized `5`) | `10` UNSAT (488,615 LRAT steps) | `circuits/seed_gf242_t_unbounded_opt11.slp` |
| `snow3g_frob3_d3` | 3GPP TS 35.216 SNOW 3G GF(2^8)/(0x1A9) Itoh-Tsujii Frobenius x -> x^8 (completes 7/7 SNOW 3G Frobenius d<=3!) | **14 XOR** | depth <= 3 (realized `3`) | `13` UNSAT (570,291 LRAT steps) | `circuits/snow3g_frob3_d3_opt14.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
