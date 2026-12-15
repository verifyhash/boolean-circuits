# Zero-NOT Boolean Circuits for FIPS 180-4 (SHA-256/512), 5G/6G Telecom (SNOW-V, Rocca-S), IETF CFRG (AEGIS-128L/256), eSTREAM (MICKEY 2.0, HC-128), ISO/IEC 29192-5 (Lesamnta-LW) & Quark

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25218605.svg)](https://doi.org/10.5281/zenodo.25218605)

Machine-verified, zero-`NOT` (`0 NOT`, `0` dead gates, zero constant-1 input wires) straight-line program (`.slp`) Boolean circuits across **35 circuits** covering five international cryptographic standards and eight symmetric primitives:

- **FIPS 180-4 SHA-256 & SHA-512** — full 64-round and 80-round compression functions in both low-AND (`minand`) and low-AND-depth (`minad`) variants, plus fixed-IV SHA-256 (`512 -> 256`)
- **5G/6G Telecom: SNOW-V** (Ekdahl, Johansson, Maximov, Yang, IACR ToSC 2019) & **Rocca-S** (Nakano, Iwata, Sasaki, Minematsu, IETF `draft-nakano-rocca-s-05` / IACR ePrint 2022/116)
- **IETF CFRG / CAESAR: AEGIS-128L & AEGIS-256** (Wu & Preneel, SAC 2013; `draft-irtf-cfrg-aegis-aead`)
- **eSTREAM Portfolio: MICKEY 2.0** (Profile 2, Babbage & Dodd) & **HC-128** (Profile 1, Wu)
- **ISO/IEC 29192-5 & Lightweight Hash: Lesamnta-LW** (Hirose, Ideguchi, Kuwakado, Owada, Preneel, Yoshida, SAC 2010 / IEICE 2012) & **Quark** (`U-Quark`, `D-Quark`, `S-Quark`, `C-Quark`, Aumasson, Henzen, Meier, Naya-Plasencia, CHES 2010)

Across all **35 circuits**, **18** zero-preserving (`f(0) = 0`) circuits are strictly in the pure `{AND, XOR}` (or `{XOR}`) basis (`0 NOT`, `0 XNOR`), and **17** affine-constant circuits are in the zero-`NOT` `{AND, XOR, XNOR}` basis (`0 NOT`).

Every circuit is independently verified by [`verify_telecom_estream_iso_sha_circuits.py`](verify_telecom_estream_iso_sha_circuits.py) (zero external dependencies, Python stdlib only): exhaustive truth-table verification on `aes_sbox_bp` (`256/256`), `quark_fg` (`1024/1024`), and `quark_h` (`64/64`), `256` random test vectors on every multi-bit circuit (`35/35`), **end-to-end execution of 11 official primary-source KAT suites directly through the `.slp` netlists**, and a fail-closed last-gate mutation control on all `35/35` circuits.

---

## Headline Comparison Against Live Published Baselines (FIPS 180-4 SHA-256 & SHA-512)

Live audit of the NIST Circuit Complexity Repository (`https://github.com/usnistgov/Circuits/tree/master/data/slp/sha`) and Bristol Fashion MPC-Circuits (`https://nigelsmart.github.io/MPC-Circuits/`, incorporating the Goldfeder / Campanelli et al., CCS 2017 `(n-1)`-AND adder optimization), checked 2026-12-14:

| Target Function | Source / Artifact | Basis / `NOT` | AND | XOR | XNOR | AD | GD | Improvement vs Strongest Published |
|---|---|---|---:|---:|---:|---:|---:|---|
| **SHA-256 (`768 -> 256`)** | NIST `usnistgov/Circuits` (`sha256-iv256+input512.slp`) | `13 NOT` | 22,632 | 92,802 | 2,840 | 1,607 | 5,458 | Baseline |
| **SHA-256 (`768 -> 256`)** | Bristol Fashion (`sha256.txt`) | `1,856 NOT` | 22,573 | 110,644 | 0 | 1,607 | — | Strongest published AND baseline |
| **SHA-256 (`768 -> 256`)** | **This release: `sha256_compress_minand`** | **`0 NOT`** | **22,266** | 109,527 | 130 | 1,607 | 7,154 | **`-307` AND** vs Bristol (`-366` vs NIST), `0 NOT` |
| **SHA-256 (`768 -> 256`)** | **This release: `sha256_compress_minad`** | **`0 NOT`** | 61,583 | 150,987 | 130 | **507** | **1,652** | **`3.17x` lower AD** (`-1,100` levels), `3.30x` lower GD |
| **SHA-256 Fixed-IV (`512 -> 256`)** | NIST `usnistgov/Circuits` (`sha256-input512.slp`) | `355 NOT` | 22,385 | 89,248 | 3,894 | 1,604 | 5,403 | Published baseline |
| **SHA-256 Fixed-IV (`512 -> 256`)** | **This release: `sha256_fixediv_minand`** | **`0 NOT`** | **21,884** | 106,453 | 138 | 1,604 | 7,058 | **`-501` AND** vs NIST, `0 NOT` (vs `355 NOT`) |
| **SHA-512 (`1536 -> 512`)** | Bristol Fashion (`sha512.txt`) | `4,946 NOT` | 57,947 | 286,724 | 0 | 3,303 | — | Published baseline |
| **SHA-512 (`1536 -> 512`)** | **This release: `sha512_compress_minand`** | **`0 NOT`** | **57,566** | 283,013 | 269 | 3,303 | 14,320 | **`-381` AND**, `-3,711` XOR vs Bristol, `0 NOT` |
| **SHA-512 (`1536 -> 512`)** | **This release: `sha512_compress_minad`** | **`0 NOT`** | 184,383 | 408,360 | 269 | **720** | **2,307** | **`4.59x` lower AD** (`-2,583` levels) |

---

## Prior-Art Context & Explicit Attribution

A live audit of public Boolean circuit repositories (`usnistgov/Circuits`, Bristol Fashion `MPC-Circuits`, and IACR/IETF/eSTREAM specifications, checked 2026-12-14) establishes the exact boundary between published prior art and the circuits in this release:

1. **SHA-256 & SHA-512 (`usnistgov/Circuits`, Bristol Fashion `MPC-Circuits`):**
   - Both NIST (`sha256-iv256+input512.slp`, `sha256-input512.slp`, compiled 2020) and Bristol Fashion (`sha256.txt`, `sha512.txt`, using Goldfeder's `(n-1)`-AND adders, Campanelli et al., CCS 2017) publish full SHA-256/512 netlists. Our `minand` circuits strictly reduce the AND-gate count below both repositories while eliminating every `NOT` gate, and our `minad` circuits reduce AND-depth by `3.17x` (SHA-256) and `4.59x` (SHA-512).
2. **AES S-Box Attribution (Credited Prior Art):**
   - All AES-based primitives in this release (`aes_sbox_bp`, `aes_enc_round`, SNOW-V, Rocca-S, AEGIS-128L, AEGIS-256, Lesamnta-LW) instantiate the published **Boyar–Peralta (SEA 2010)** `GF(((2^2)^2)^2)` tower-field 32-AND (`AD = 6`, `115` gates total) AES S-box with zero `NOT` gates (absorbing the `0x63` affine constant into 4 `XNOR` gates). We explicitly note that smaller-AND (`28 AND`, `AD = 4`, Maximov & Ekdahl, IACR TCHES 2019) and shallower (`35 AND`, `AD = 3`) standalone AES S-boxes exist in `usnistgov/Circuits`; `aes_sbox_bp` and `aes_enc_round` are provided as credited, self-contained building blocks for the full telecom/AEAD/hash round netlists.
3. **Greenfield Full-Round Zero-NOT `.slp` Netlists:**
   - Neither `usnistgov/Circuits` nor Bristol Fashion hosts `.slp` Boolean netlists for **SNOW-V**, **Rocca-S**, **AEGIS-128L**, **AEGIS-256**, **MICKEY 2.0**, **HC-128**, **Lesamnta-LW**, or **Quark (U/D/S/C-Quark)**. For MICKEY 2.0, unrolled VHDL hardware descriptions exist (e.g., `uclcrypto/randomness_for_hardware_masking`, CHES 2018), which evaluate the `CLOCK_S` feedback muxes per register bit; our `mickey2_clock_kg` and `mickey2_clock_mix` `.slp` circuits exhibit an algebraic collapse of all 100 `CLOCK_S` feedback muxes into a single shared AND gate (`199 AND`, `AD = 1`, `0 NOT`).

---

## Intrinsic Algebraic Structures & Exact Circuit Tables

### 1. FIPS 180-4 SHA-256 & SHA-512

1. **Exact Constant-Bit Parity Identity in Multi-Operand Bit-Heaps (`minand`):**
   - For a column of `v` variable bits plus a compile-time constant bit `k_j = 1` from `K_t`:
     - If `v = 2m + 1` is **odd**, the identity `a + 1 = (~a) + 2a` eliminates the constant bit with **`0` AND gates** (flipping one bit's polarity and placing `a` into column `j+1`), leaving `m` Full Adders (`m` ANDs, `m + 1` carries).
     - If `v = 2m >= 2` is **even**, a constant-1 Full Adder `FA(a, b, 1)` (`sum = ~(a ^ b)`, `carry = a | b`) uses `1` AND gate and reduces the column to `2m - 1` bits, requiring `m - 1` further Full Adders (`m` ANDs total, and only `m` carries to column `j+1` rather than `m + 1`).
   - Combined with 1-AND/bit `Ch(e, f, g) = g ^ (e & (f ^ g))` and `Maj(a, b, c) = a ^ ((a ^ b) & (a ^ c))`, `92`-AND 4-word message-schedule bit-heaps (188 ANDs for 64-bit SHA-512), terminal fusion of the unused final two message-schedule words (`W_62, W_63` in SHA-256; `W_78, W_79` in SHA-512) directly into `T_1`, terminal feed-forward fusion of `H_0` and `H_4` in the final round, and exact constant propagation across early fixed-IV rounds (`sha256_fixediv_minand`), every `minand` circuit beats both NIST and Bristol Fashion with `0 NOT`.
2. **Early-Operand Pre-Addition + Parallel 3:2 CSA + Sklansky Prefix Tree (`minad`):**
   - In round `t`, every operand except `a` and `e` (`h`, `d`, `W_t`, `K_t`, `b`, `c`, `f`, `g`) is available prior to round `t`. Pre-accumulating `P_t = h + W_t + K_t` and `Q_t = P_t + d` off the critical path, executing `CSA(P_t, Sigma_1(e), Sigma_0(a))` concurrently with `Ch` and `Maj`, and terminating each round with a Sklansky parallel-prefix adder (`AD = 6` for 32-bit, `AD = 7` for 64-bit) collapses full 64-round SHA-256 to **`AD = 507`** (`3.17x` below `1,607`) and full 80-round SHA-512 to **`AD = 720`** (`4.59x` below `3,303`).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `sha256_ch_maj` | 192 | 64 | **64** | **1** | 160 | 0 | 224 | 3 | `{AND, XOR}` |
| `sha256_round_minand` | 320 | 256 | **277** | **32** | 1145 | 0 | 1422 | 131 | `{AND, XOR}` |
| `sha256_round_minad` | 320 | 256 | **812** | **17** | 1453 | 0 | 2265 | 37 | `{AND, XOR}` |
| `sha256_compress_minand` | 768 | 256 | **22266** | **1607** | 109527 | 130 | 131923 | 7154 | `{AND, XOR, XNOR}` |
| `sha256_compress_minad` | 768 | 256 | **61583** | **507** | 150987 | 130 | 212700 | 1652 | `{AND, XOR, XNOR}` |
| `sha256_fixediv_minand` | 512 | 256 | **21884** | **1604** | 106453 | 138 | 128475 | 7058 | `{AND, XOR, XNOR}` |
| `sha512_compress_minand` | 1536 | 512 | **57566** | **3303** | 283013 | 269 | 340848 | 14320 | `{AND, XOR, XNOR}` |
| `sha512_compress_minad` | 1536 | 512 | **184383** | **720** | 408360 | 269 | 593012 | 2307 | `{AND, XOR, XNOR}` |

---

### 2. Shared AES Core & 5G/6G Telecom (SNOW-V, Rocca-S)

- **SNOW-V (Ekdahl et al., IACR ToSC 2019):** `snowv_lfsr_step8` unrolls 8 dual `GF(2^16)` `mul_x` / `mul_x_inv` clocks in pure `{XOR}` (`0 AND`, `GD = 3`). In `snowv_fsm_step_minad`, replacing the eight parallel 32-bit modular adders (`Z` and `R1_new`) with Sklansky adders (`AD = 6`) balances the arithmetic path exactly with the Boyar–Peralta `aes_enc_round` path (`AD = 6`), cutting step AND-depth from `31` to **`6`** (`5.17x` reduction) with `0 NOT`.
- **Rocca-S (Nakano et al., IETF `draft-nakano-rocca-s-05`):** `rocca_s_round` evaluates all 6 parallel AES rounds + 1 XOR lane in `3,072 AND` (`AD = 6`, `0 NOT`); `rocca_s_keystream` evaluates the dual 128-bit output AES rounds in `1,024 AND` (`AD = 6`, `0 NOT`).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `aes_sbox_bp` | 8 | 8 | **32** | **6** | 79 | 4 | 115 | 28 | `{AND, XOR, XNOR}` |
| `aes_enc_round` | 256 | 128 | **512** | **6** | 1856 | 64 | 2432 | 33 | `{AND, XOR, XNOR}` |
| `snowv_lfsr_step8` | 512 | 512 | **0** | **0** | 992 | 0 | 992 | 3 | `{XOR}` |
| `snowv_fsm_step_minand` | 640 | 512 | **1272** | **31** | 4696 | 128 | 6096 | 93 | `{AND, XOR, XNOR}` |
| `snowv_fsm_step_minad` | 640 | 512 | **2232** | **6** | 4816 | 128 | 7176 | 32 | `{AND, XOR, XNOR}` |
| `rocca_s_round` | 1152 | 896 | **3072** | **6** | 11264 | 384 | 14720 | 33 | `{AND, XOR, XNOR}` |
| `rocca_s_keystream` | 896 | 256 | **1024** | **6** | 3968 | 128 | 5120 | 34 | `{AND, XOR, XNOR}` |

---

### 3. IETF CFRG / CAESAR (AEGIS-128L, AEGIS-256)

- `aegis128l_state_update` (`8x AESRound`) and `aegis256_state_update` (`6x AESRound`) execute in `AD = 6` (`0 NOT`), while the nonlinear output filters `aegis128l_keystream` (`256 AND`) and `aegis256_keystream` (`128 AND`) execute at exact minimum **`AD = 1`** in pure `{AND, XOR}`.

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `aegis128l_state_update` | 1280 | 1024 | **4096** | **6** | 15104 | 512 | 19712 | 33 | `{AND, XOR, XNOR}` |
| `aegis128l_keystream` | 1024 | 256 | **256** | **1** | 512 | 0 | 768 | 2 | `{AND, XOR}` |
| `aegis256_state_update` | 896 | 768 | **3072** | **6** | 11264 | 384 | 14720 | 33 | `{AND, XOR, XNOR}` |
| `aegis256_keystream` | 768 | 128 | **128** | **1** | 384 | 0 | 512 | 3 | `{AND, XOR}` |

---

### 4. eSTREAM Portfolio (MICKEY 2.0, HC-128)

1. **MICKEY 2.0 Shared-Mux Collapse (`199 AND`, `AD = 1`, `0 NOT`):**
   - In `CLOCK_S`, every state position `j in {0..99}` adds `((CBS & FB1[j]) | ((~CBS) & FB0[j])) & fb_s`. Because `FB0[j]` and `FB1[j]` are fixed specification constants, all 100 muxes factor through **one single shared AND gate** `t_mux = CBS & fb_s` (and `t_inv_mux = fb_s ^ t_mux`), while the 98 `COMP0/COMP1` quadratic products expand without `NOT` gates. Both `mickey2_clock_kg` and `mickey2_clock_mix` execute in **`199 AND` at exact `AD = 1`** (`100` ANDs in `R` + `98` quadratic + `1` shared mux in `S`).
2. **HC-128 Fused Bit-Heap State Updates (Pure `{AND, XOR}`):**
   - Fusing `p_j + g_1(x, y, z)` and `q_j + g_2(x, y, z)` into a single 3-word bit-heap reduces the 2-adder chain from `62 AND / AD = 62` to **`61 AND` (`AD = 31`)** in `minand` and **`AD = 6`** (`10.3x` depth collapse) in `minad`. The 4-word key-expansion recurrence `hc128_w_step_minand` requires **`92 AND`** in pure `{AND, XOR}`.

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `mickey2_clock_kg` | 200 | 201 | **199** | **1** | 404 | 24 | 627 | 4 | `{AND, XOR, XNOR}` |
| `mickey2_clock_mix` | 201 | 200 | **199** | **1** | 406 | 24 | 629 | 4 | `{AND, XOR, XNOR}` |
| `hc128_g1_minand` | 96 | 32 | **31** | **31** | 155 | 0 | 186 | 93 | `{AND, XOR}` |
| `hc128_g1_minad` | 96 | 32 | **151** | **6** | 170 | 0 | 321 | 13 | `{AND, XOR}` |
| `hc128_p_update_minand` | 128 | 32 | **61** | **31** | 277 | 0 | 338 | 93 | `{AND, XOR}` |
| `hc128_p_update_minad` | 128 | 32 | **180** | **6** | 293 | 0 | 473 | 15 | `{AND, XOR}` |
| `hc128_q_update_minad` | 128 | 32 | **180** | **6** | 293 | 0 | 473 | 15 | `{AND, XOR}` |
| `hc128_w_step_minand` | 128 | 32 | **92** | **31** | 483 | 0 | 575 | 98 | `{AND, XOR}` |

---

### 5. ISO/IEC 29192-5 (Lesamnta-LW) & Quark (`U/D/S/C-Quark`)

1. **Lesamnta-LW:** `lesamnta_lw_q` implements the 32-bit `Q` function (`4x` AES S-box + MixColumns, `128 AND`, `AD = 6`, `0 NOT`), and `lesamnta_lw_round` evaluates the full joint data + key-schedule round (`3x Q`, `384 AND`, `AD = 6`, `0 NOT`).
2. **Quark Algebraic NFSR & Filter Factorization (`exact AD = 3` and `AD = 2`, Pure `{AND, XOR}`):**
   - **Degree-6 NFSR kernel `quark_fg` (10 variables, 11 nonlinear monomials):** Direct ANF evaluation takes `29 AND` gates. Shared sub-product factorization (`t432 = x4 & x3 & x2` reused across degrees 3, 5, and 6; `(x8 & x7) & (x6 ^ (x5 & x4))`; `(x7 & x6 & x5) & ((x9 & x8) ^ t432)`) realizes `quark_fg` in **`16 AND` at exact algebraic-degree minimum `AD = ceil(log2(6)) = 3`** (`44.8%` AND reduction, exhaustively verified `1024/1024`).
   - **Degree-4 filter kernel `quark_h` (6 variables, 8 nonlinear monomials):** Direct ANF evaluation takes `13 AND` gates. Algebraic factorization `d & (a^c^e) ^ (a&c) & (b^d^e) ^ (b&L) ^ ((b&L) & (c&e))` realizes `quark_h` in **`6 AND` at exact algebraic-degree minimum `AD = ceil(log2(4)) = 2`** (`53.8%` AND reduction, exhaustively verified `64/64`).
   - Instantiated in parallel unrolled blocks (`uquark_step8`, `dquark_step8`, `squark_step16`, `cquark_step16`), all four Quark permutations execute at exact **`AD = 3`** in pure `{AND, XOR}`.

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `lesamnta_lw_q` | 32 | 32 | **128** | **6** | 432 | 16 | 576 | 32 | `{AND, XOR, XNOR}` |
| `lesamnta_lw_round` | 416 | 384 | **384** | **6** | 1456 | 48 | 1888 | 34 | `{AND, XOR, XNOR}` |
| `quark_fg` | 10 | 1 | **16** | **3** | 10 | 0 | 26 | 8 | `{AND, XOR}` |
| `quark_h` | 6 | 1 | **6** | **2** | 7 | 0 | 13 | 5 | `{AND, XOR}` |
| `uquark_step8` | 146 | 146 | **302** | **3** | 503 | 0 | 805 | 12 | `{AND, XOR}` |
| `dquark_step8` | 186 | 186 | **304** | **3** | 528 | 0 | 832 | 12 | `{AND, XOR}` |
| `squark_step16` | 266 | 266 | **608** | **3** | 1072 | 0 | 1680 | 12 | `{AND, XOR}` |
| `cquark_step16` | 400 | 400 | **608** | **3** | 1171 | 0 | 1779 | 12 | `{AND, XOR}` |

---

## Independent Verification

```bash
sha256sum -c SHA256SUMS
python3 verify_telecom_estream_iso_sha_circuits.py
```

The standalone zero-dependency verifier checks:
1. Strict `.slp` syntax (`AND`/`XOR`/`XNOR` only, `0 NOT`, topological wire order, `0 dead` gates) and exact metric agreement with `circuits/index.json` across all `35/35` circuits.
2. Exhaustive truth-table verification on `aes_sbox_bp` (`256/256`), `quark_fg` (`1024/1024`), and `quark_h` (`64/64`), plus `256` random test vectors on every multi-bit circuit.
3. End-to-end execution of **11 official primary-source KAT suites** directly through the `.slp` circuits: FIPS 180-4 SHA-256 (`minand`, `minad`, `fixediv_minand`), FIPS 180-4 SHA-512 (`minand`, `minad`), SNOW-V (3 ToSC 2019 vectors via `minand` & `minad`), Rocca-S (IETF `draft-nakano-rocca-s-05` TV #1), AEGIS-128L & AEGIS-256 (IETF CFRG Update TVs), MICKEY 2.0 (eSTREAM KAT, 388 clocks), HC-128 (eSTREAM Set 2 Vector 0, 64 bytes), Lesamnta-LW (ISO/IEC 29192-5 `"abc"`, 128 rounds), and Quark (`U/D/S/C-Quark` 4/4 official empty-message KATs).
4. Fail-closed last-gate mutation control on all `35/35` circuits.

---

## References

- NIST FIPS 180-4: *Secure Hash Standard (SHS)*, August 2015 (`https://doi.org/10.6028/NIST.FIPS.180-4`).
- NIST Circuit Complexity Repository (`usnistgov/Circuits`): `https://github.com/usnistgov/Circuits` (`data/slp/sha/sha256-iv256+input512.slp`, `sha256-input512.slp`, `data/slp/aes/`).
- N. Smart et al. (Bristol Fashion `MPC-Circuits`): `https://nigelsmart.github.io/MPC-Circuits/` (`sha256.txt`, `sha512.txt`); M. Campanelli, R. Gennaro, S. Goldfeder, L. Nizzardo, *Zero-Knowledge Contingent Payments Revisited: Attacks and Payments for Services*, ACM CCS 2017.
- J. Boyar, R. Peralta: *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010 (`https://eprint.iacr.org/2009/191`); *A Small Depth-16 Circuit for the AES S-Box*, IFIP SEC 2012.
- A. Maximov, P. Ekdahl: *New Circuit Minimization Techniques for Smaller and Faster AES SBoxes*, IACR TCHES 2019, Issue 4, pp. 91–125.
- P. Ekdahl, T. Johansson, A. Maximov, J. Yang: *A New SNOW Stream Cipher Called SNOW-V*, IACR ToSC 2019, Issue 3, pp. 1–42 (`https://doi.org/10.13154/tosc.v2019.i3.1-42`); reference model `https://github.com/secworks/snow5`.
- Y. Nakano, K. Minematsu, T. Iwata, Y. Sasaki: *Rocca-S* (`https://eprint.iacr.org/2022/116`, IETF Internet-Draft `https://datatracker.ietf.org/doc/draft-nakano-rocca-s/`).
- H. Wu, B. Preneel: *AEGIS: A Fast Authenticated Encryption Algorithm*, SAC 2013; F. Denis, S. Galbraith, *The AEGIS Family of Authenticated Encryption Algorithms*, IETF CFRG `https://datatracker.ietf.org/doc/draft-irtf-cfrg-aegis-aead/` (`https://github.com/cfrg/draft-irtf-cfrg-aegis-aead`).
- S. Babbage, M. Dodd: *The MICKEY Stream Ciphers*, eSTREAM Portfolio Profile 2 (`https://www.ecrypt.eu.org/stream/`); hardware testbench `https://github.com/uclcrypto/randomness_for_hardware_masking`.
- H. Wu: *The Stream Cipher HC-128*, eSTREAM Portfolio Profile 1 (`https://www.ecrypt.eu.org/stream/p3ciphers/hc/hc128_p3.pdf`).
- S. Hirose, K. Ideguchi, H. Kuwakado, T. Owada, B. Preneel, H. Yoshida: *An AES Based 256-Bit Hash Function for Lightweight Applications: Lesamnta-LW*, SAC 2010 / IEICE Trans. Fundamentals Vol. E95-A No. 1 (2012) / ISO/IEC 29192-5; reference `https://github.com/kuwakado/Lesamnta-LW`.
- J.-P. Aumasson, L. Henzen, W. Meier, M. Naya-Plasencia: *Quark: A Lightweight Hash*, CHES 2010 / J. Cryptology 26 (2013); reference `https://github.com/veorq/quark`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T01:49:44Z`
- **Strongest Prior Published Record Checked:** SHA-256 (768->256): Bristol Fashion MPC-Circuits sha256.txt, 22,573 AND / AD 1,607, with 1,856 NOT (Goldfeder adders, Campanelli et al. CCS 2017). NIST usnistgov/Circuits sha256-iv256+input512.slp has 22,632 AND / AD 1,607. Fixed-IV SHA-256: NIST sha256-input512.slp, 22,385 AND / AD 1,604. SHA-512: Bristol sha512.txt, 57,947 AND / AD 3,303. I found no published gate-level SHA-256 or SHA-512 netlist with fewer AND gates or lower AND-depth. Rosenbaum, ePrint 2026/3158, gives the exact AND cost of each SHA-256 addition taken in isolation but, from what I could read, no full compression-function netlist. I found no published .slp/gate-level netlists for SNOW-V, Rocca-S, AEGIS, MICKEY 2.0, HC-128, Lesamnta-LW or Quark (greenfield). The AES S-box is credited to Boyar–Peralta, and the smaller Maximov–Ekdahl S-box (TCHES 2019) is acknowledged.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits (data/slp/sha/sha256-iv256+input512.slp, sha256-input512.slp; cited baseline)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion sha256.txt 22,573 AND / sha512.txt 57,947 AND)
  - https://www.github.com/matteocam/sha256-circuit (Campanelli et al. CCS 2017 AND-optimized SHA-256 circuits)
  - https://eprint.iacr.org/2026/3158 (I. Rosenbaum, Exact multiplicative complexity of multi-operand addition and bit heaps, Dec 2026; PDF fetch returned 403, so only the abstract and search snippets were read)
  - https://arxiv.org/pdf/2310.09621 (Prime Match: cites SHA-256 as ~22K AND, depth 1607)
  - https://www.usenix.net/system/files/conference/usenixsecurity16/sec16_paper_giacomelli.pdf (ZKBoo SHA-256 circuit)
  - https://github.com/icedmoca/qSHA256 (22,696 AND figure for 64-round compression)
  - https://csrc.nist.gov/projects/circuit-complexity
<!-- VERIFYHASH_PRIOR_ART_END -->
