# Low-XOR Straight-Line Programs for SM4, Camellia, Twofish, FOX, Whirlpool, and Grostl Linear Layers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25418539.svg)](https://doi.org/10.5281/zenodo.25418539)

**Published by [VerifyHash](https://verifyhash.com)**

Constructive, machine-verified two-input `XOR` (`g-XOR`) straight-line programs (SLPs) for 13 standardized symmetric-cipher linear layers covering the complete **GB/T 32907 / ISO/IEC 18033-3 SM4** linear suite (`L`, `L^{-1}`, `L'`, `L'^{-1}`), **RFC 3713 / ISO/IEC 18033-3 Camellia** (`P`, `P^{-1}`), and four non-involutory inverse MDS layers (**Twofish** `MDS^{-1}`, **FOX** `mu4^{-1}`, **Whirlpool** `MDS^{-1}`, and **Grostl** `MDS^{-1}`).

Each circuit is written **`G@D`**: `G` fan-in-2 `XOR` gates with zero dead gates and maximum combinational depth `D` (inputs at depth `0`).

> **Scope & Claims:** These are constructive low-XOR circuit benchmarks for layers that do not currently appear in standard public SLP collections (such as `usnistgov/Circuits` and other public December 2026 archives). No global minimality claim is made except for **`SM4 L'(B) = 64@2` at depth `<= 2`**, which is exact by the elementary difference argument below.

## Verified Circuits

| Standard | Layer | Dim | Naive XOR | **Verified `G@D`** | Saving vs Naive | File |
| :--- | :--- | ---: | ---: | :---: | :--- | :--- |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L(B)` forward | `32x32` | 128 | **`82@5`** | `-46` (`-35.9%`) | [`circuits/sm4_l_82d5.slp`](circuits/sm4_l_82d5.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L(B)` forward (`d<=4`) | `32x32` | 128 | **`88@4`** | `-40` (`-31.2%`) | [`circuits/sm4_l_88d4.slp`](circuits/sm4_l_88d4.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L(B)` forward (`d<=3`) | `32x32` | 128 | **`92@3`** | `-36` (`-28.1%`) | [`circuits/sm4_l_92d3.slp`](circuits/sm4_l_92d3.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L^{-1}(B)` inverse | `32x32` | 320 | **`82@16`** | `-238` (`-74.4%`) | [`circuits/sm4_l_inv_82d16.slp`](circuits/sm4_l_inv_82d16.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L^{-1}(B)` inverse (`d<=7`) | `32x32` | 320 | **`88@7`** | `-232` (`-72.5%`) | [`circuits/sm4_l_inv_88d7.slp`](circuits/sm4_l_inv_88d7.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L'(B)` key schedule (exact minimum at `d<=2`) | `32x32` | 64 | **`64@2`** | exact min at `d<=2` | [`circuits/sm4_lp_64d2.slp`](circuits/sm4_lp_64d2.slp) |
| **GB/T 32907 / ISO/IEC 18033-3 SM4** | `L'^{-1}(B)` key-schedule inverse | `32x32` | 384 | **`82@15`** | `-302` (`-78.6%`) | [`circuits/sm4_lp_inv_82d15.slp`](circuits/sm4_lp_inv_82d15.slp) |
| **RFC 3713 / ISO/IEC 18033-3 Camellia** | `P` byte diffusion | `8x8` | 36 | **`16@4`** | `-20` (`-55.6%`) | [`circuits/camellia_p_16d4.slp`](circuits/camellia_p_16d4.slp) |
| **RFC 3713 / ISO/IEC 18033-3 Camellia** | `P^{-1}` inverse byte diffusion | `8x8` | 36 | **`16@4`** | `-20` (`-55.6%`) | [`circuits/camellia_p_inv_16d4.slp`](circuits/camellia_p_inv_16d4.slp) |
| **Twofish (Schneier et al. 1998)** | `MDS^{-1}` over `GF(2^8)/(0x169)` | `32x32` | 543 | **`165@8`** | `-378` (`-69.6%`) | [`circuits/twofish_inv_165d8.slp`](circuits/twofish_inv_165d8.slp) |
| **IDEA NXT / FOX (`FoxMu4` convention)** | `mu4^{-1}` over `GF(2^8)/(0x11b)` | `32x32` | 592 | **`160@9`** | `-432` (`-73.0%`) | [`circuits/fox_mu4_inv_160d9.slp`](circuits/fox_mu4_inv_160d9.slp) |
| **ISO/IEC 10118-3 Whirlpool** | `MDS^{-1}` over `GF(2^8)/(0x11d)` | `64x64` | 1,792 | **`787@9`** | `-1005` (`-56.1%`) | [`circuits/whirlpool_inv_787d9.slp`](circuits/whirlpool_inv_787d9.slp) |
| **SHA-3 Finalist Grostl** | `MDS^{-1}` over `GF(2^8)/(0x11b)` | `64x64` | 2,096 | **`699@8`** | `-1397` (`-66.7%`) | [`circuits/grostl_inv_699d8.slp`](circuits/grostl_inv_699d8.slp) |

### Bit and Matrix Conventions

- **SM4 (`32x32`, GB/T 32907 / ISO/IEC 18033-3):** Input bits `x0..x31` represent a 32-bit word `B` (bit `0` = LSB). `L(B) = B ^ (B <<< 2) ^ (B <<< 10) ^ (B <<< 18) ^ (B <<< 24)` and `L'(B) = B ^ (B <<< 13) ^ (B <<< 23)`.
- **Camellia (`8x8`, RFC 3713 / ISO/IEC 18033-3):** Byte-level linear diffusion matrix `P` and its exact inverse `P^{-1}` over `GF(2)`.
- **Twofish (`32x32`), FOX (`32x32`), Whirlpool (`64x64`), Grostl (`64x64`):** LSB-first per byte (`x_{8j+k} = (b_j >> k) & 1`), applying the inverse of the published `GF(2^8)` MDS matrix (`0x169`, `0x11b`, `0x11d`, and `0x11b` respectively).
- **FOX `mu4` convention:** Uses the `FoxMu4` `4x4` matrix `[[1,1,1,2],[1,0xfe,2,1],[0xfe,2,1,1],[2,1,0xfe,1]]` over `GF(2^8)/(0x11b)` matching `usnistgov/Circuits` and `Joe-b-20/xor-circuit-research`.

## Exact Algebraic Identities (SM4)

Verified over `GF(2)[x]/(x^{32} - 1)` by the standalone verifier:

- **`L(B)` factorization:** `L(x) = (1 + x^8 + x^{16})(1 + x^2 + x^8)` and splits into two independent even/odd `16x16` circulants (`C_16 kron I_2`).
- **Order of `L`:** `L^2(x) = 1 + x^{16} + x^{20}`, `L^4(B) = B <<< 8`, and `L^{16} = I`.
- **6-word-XOR inverse formula:** `L^{-1}(C) = (L(C) <<< 8) ^ (L(C) <<< 12) ^ (L(C) <<< 24)` (6 32-bit word XORs vs 10 naive).
- **Order of `L'`:** `L'^2(x) = 1 + x^{14} + x^{26}`, `L'^4(x) = 1 + x^{20} + x^{28}`, `L'^8(x) = 1 + x^8 + x^{24}`, and `L'^{16} = I`.
- **8-word-XOR key-schedule inverse:** `L'^{-1} = L' * L'^2 * L'^4 * L'^8` (8 32-bit word XORs vs 12 naive).
- **Exact depth-`<= 2` bound for `SM4 L'(B) = 64@2`:** Every output row sums three bits `(i, i - 13, i - 23) mod 32`. The six directed differences `{+-13, +-9, +-10} mod 32` are pairwise distinct, so no depth-1 `XOR` pair can appear in more than one output row; hence at depth `<= 2`, `32` depth-1 gates plus `32` distinct depth-2 output gates (`64` total) are required.

## Standalone Verification

Requires Python 3.9+ (standard library only):

```bash
python3 verify_cipher_linear_layers.py
sha256sum -c SHA256SUMS
```

Because each circuit is purely linear over `GF(2)`, symbolic matrix equivalence over unit basis vectors is both necessary and sufficient to prove correctness on all `2^n` inputs (`2^8`, `2^{32}`, or `2^{64}`). The verifier reconstructs every matrix directly from its specification, checks `M * M^{-1} = I`, enforces exact gate count, exact depth, and zero dead gates, and runs a mandatory last-gate mutation control that must fail on every circuit.

## References

1. GB/T 32907-2016 / ISO/IEC 18033-3, *SM4 Block Cipher Algorithm*.
2. K. Aoki et al., *Camellia: A 128-Bit Block Cipher Suitable for Multiple Platforms*, IETF RFC 3713 / ISO/IEC 18033-3.
3. B. Schneier et al., *Twofish: A 128-Bit Block Cipher*, AES Submission (1998).
4. P. Junod and S. Vaudenay, *FOX: A New Family of Block Ciphers*, SAC 2004 (and `FoxMu4` matrix convention in `usnistgov/Circuits`).
5. P. S. L. M. Barreto and V. Rijmen, *The Whirlpool Hashing Function*, ISO/IEC 10118-3.
6. P. Gauravaram et al., *Grostl -- a SHA-3 Candidate*, NIST SHA-3 Finalist Specification.
7. NIST Circuit Complexity Project, `usnistgov/Circuits` (accessed December 2026).

## License

MIT -- Copyright (c) 2026 VerifyHash (`https://verifyhash.com`).
