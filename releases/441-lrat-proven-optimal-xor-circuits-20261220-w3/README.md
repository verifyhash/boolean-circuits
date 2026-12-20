# LRAT-Proven Exact Optimal 2-Input XOR Circuits for 3 Cryptographic 8x8 Binary Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25438564.svg)](https://doi.org/10.5281/zenodo.25438564)

## Summary

This release provides **3 provably optimal 2-input XOR (`s-XOR`) circuits** for cryptographic `8 x 8` binary linear layers (including `GF(2^8)` constant multiplications and binary affine S-box linear layers). Every entry includes:
1. An explicit straight-line program (`.slp`) verified exhaustively over all `256` inputs against its exact `8 x 8` binary matrix in `circuits/index.json` (with mandatory last-gate mutation control), and
2. A standalone machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) formally proving that no `(k - 1)`-gate circuit exists within the stated depth scope.

| Identifier | Linear Layer | Optimal XOR Count | Scope | Impossibility Proof (`k - 1`) | Circuit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fox_frob6_unbounded` | IACR FOX / IDEA-NXT GF(2^8)/(0x1E7) Itoh-Tsujii Frobenius x -> x^64 (256/256 verified) | **11 XOR** | unbounded depth (realized `3`) | `10` UNSAT (718,882 LRAT steps) | `circuits/fox_frob6_unbounded_opt11.slp` |
| `kalyna_inv_x49_d3` | DSTU 7624:2014 Kalyna MDS^-1 GF(2^8) mul x0x49 mod 0x11D | **15 XOR** | depth <= 3 (realized `3`) | `14` UNSAT (932,508 LRAT steps) | `circuits/kalyna_inv_x49_d3_opt15.slp` |
| `kuznyechik_frob5_unbounded` | GOST R 34.12-2015 Kuznyechik GF(2^8)/(0x1C3) Itoh-Tsujii Frobenius x -> x^32 (256/256 verified) | **12 XOR** | unbounded depth (realized `5`) | `11` UNSAT (704,869 LRAT steps) | `circuits/kuznyechik_frob5_unbounded_opt12.slp` |

## Independent Verification

```bash
python3 verify_xor_lrat_opt.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
