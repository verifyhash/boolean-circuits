# Pure-{AND, XOR} Masked Boolean Circuits for Korean PQC National Standards (KpqC Finalists: AIMer, HAETAE, NTRU+, SMAUG-T)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25195688.svg)](https://doi.org/10.5281/zenodo.25195688)

This release provides **49** verified pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs) plus a machine-verified optimal addition-chain table covering all **4** finalized Korean Post-Quantum Cryptography (KpqC) national standards selected in January 2025 (**AIMer**, **HAETAE**, **NTRU+**, and **SMAUG-T**). None of these four standards appear in `usnistgov/Circuits` (`master/data/slp`) or the Bristol Fashion MPC Circuit repository (`nigelsmart.github.io/MPC-Circuits/`).

1. **AIMer (AIM3 over $\mathbb{F}_{2^{128}}$, $\mathbb{F}_{2^{192}}$, $\mathbb{F}_{2^{256}}$)**: Explicit AD=1 bilinear field multipliers via subfield-tower Lagrange interpolation (**744 AND** for $\mathbb{F}_{2^{128}}$, **945 AND** for $\mathbb{F}_{2^{192}}$, **1,512 AND** for $\mathbb{F}_{2^{256}}$ — 66.0% to 78.4% fewer AND gates than recursive Karatsuba and 95.5% to 97.7% fewer than schoolbook multiplication), plus full 128-bit AIM3-128 S-box circuits $y = x^{2^e - 1} + x^{-1}$ ($e \in \{3, 7, 11\}$) achieving **7,440 AND** at **AD=10** via 10-multiplication Itoh–Tsujii addition chains passing directly through $e$ (saving 1 full field multiplication over optimal Itoh–Tsujii + 1 and 118 multiplications over `aim3.c`'s 128-multiplication reference loop).
2. **HAETAE ($q = 64513 = 2^{16} - 2^{10} + 1$, $2q = 129026$)**: Masked `DecomposeZ1`, `DecomposeHint` ($\alpha_h \in \{512, 256\}$ with zero-AND edge-case wraparound), `DecomposeVK`, `caddq`, `AddModq`, `SubModq` (SecB2A core), and Solinas-folded `MulModq` exploiting $2^{16} \equiv 2^{10} - 1 \pmod{64513}$.
3. **NTRU+ ($q = 3457 = 27 \cdot 2^7 + 1$)**: Masked `AddMod3457`, `SubMod3457` (SecB2A core), canonical 16-bit signed `CenteredMod3457`, `MulMod3457` (all three binary mod-3457 families verified 100% exhaustively across all $3457^2 = 11{,}950{,}849$ input pairs), and the constant-time `SOTP` single-coefficient decryption/failure-detection gadget (`18 AND` at `AD=5`).
4. **SMAUG-T ($q \in \{1024, 2048\}$, $p \in \{256, 512\}$, $p' \in \{8, 16, 32, 128\}$)**: Discrete Gaussian sampler `d_gaussian_poly` magnitude core cut from **57 nonlinear gates** in official `SMAUG-T/dg.c` (Karmakar et al., IEEE TC 2018) down to **14 AND** at **AD=4** (**-75.4%**), full signed discrete Gaussian sampler (`16 AND` @ `AD=5` / `23 AND` @ `AD=4`), `spCBD1`/`spCBD2` ternary samplers, `Round1`/`Round2` ciphertext compressors, and TiMER `D2` lattice decoding collapsed to a single 10-bit carry-out (`19 AND` @ `AD=10` / `31 AND` @ `AD=6`, verified exhaustively across all $2^{20} = 1{,}048{,}576$ inputs).

Every circuit satisfies $f(0) = 0$ identically and uses strictly `{AND, XOR}` gates so every linear gate executes share-by-share with zero fresh randomness under higher-order Boolean masking (ISW/PINI/HPC) and MPC.

---

## Prior-Art Context & Summary Tables

### 1. AIMer (AIM3 Binary-Field Arithmetic & S-Boxes)

Official AIMer (`samsungsds-opensource/AIMer`, `aim3.c`, `field128.c`, `field192.c`, `field256.c`, `field_common.c`) evaluates each AIM3 S-box $y = x^{-1}(x^{2^e} + 1) = x^{2^e - 1} + x^{-1}$ via a sequential `gf_inv` loop ($n - 1$ field multiplications) plus one final multiplication ($128, 192, 256$ field multiplications for AIM3-128, AIM3-192, AIM3-256). For the earlier AIM2 inverse-Mersenne S-boxes on ARM Cortex-M4, Kim, Han, Han, and Seo (ePrint 2026/2779 [5]) apply Frobenius-shifted addition chains (reducing 24/23 field multiplications to 9/10) and 1-PINI masking, without publishing standalone pure-`{AND, XOR}` `.slp` Boolean netlists for AIM3 or binary-field multipliers over $\mathbb{F}_{2^{128}}, \mathbb{F}_{2^{192}}, \mathbb{F}_{2^{256}}$. Neither `usnistgov/Circuits` (`data/slp/gf` covers only $\mathbb{F}_{2^6}, \mathbb{F}_{2^7}, \mathbb{F}_{2^8}$; `polymult` covers degrees $\le 20$) nor `nigelsmart.github.io/MPC-Circuits/` contains AIMer circuits.

| Gadget | Field / Function | Standard Reference / Algebraic Baseline | This Work (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- | :--- |
| `aimer_gf128_mul` | $\mathbb{F}_{2^{128}} = \mathbb{F}_2[x]/(x^{128}+x^7+x^2+x+1)$ | Schoolbook: 16,384 AND; 2-way Karatsuba ($3^7$): 2,187 AND (AD=1) | **744 AND**, **AD=1** (24,594g, GD=24) | **-66.0% AND** vs Karatsuba; **-95.5%** vs schoolbook; $31 \times 24$ via $\mathbb{F}_{2^8}$ tower; proven over all $2^{256}$ inputs |
| `aimer_gf192_mul` | $\mathbb{F}_{2^{192}} = \mathbb{F}_2[x]/(x^{192}+x^7+x^2+x+1)$ | Schoolbook: 36,864 AND; 3-way $\times 3^6$ Karatsuba: 4,374 AND (AD=1) | **945 AND**, **AD=1** (46,057g, GD=23) | **-78.4% AND** vs 3-way+Karatsuba; **-97.4%** vs schoolbook; $63 \times 15$ via $\mathbb{F}_{2^6}$ tower; proven over all $2^{384}$ inputs |
| `aimer_gf256_mul` | $\mathbb{F}_{2^{256}} = \mathbb{F}_2[x]/(x^{256}+x^{10}+x^5+x^2+1)$ | Schoolbook: 65,536 AND; 2-way Karatsuba ($3^8$): 6,561 AND (AD=1) | **1,512 AND**, **AD=1** (81,464g, GD=26) | **-77.0% AND** vs Karatsuba; **-97.7%** vs schoolbook; $63 \times 24$ via $\mathbb{F}_{2^8}$ tower; proven over all $2^{512}$ inputs |
| `aimer_aim3_128_sbox_e3` | $y = x^{2^3-1} + x^{-1}$ over $\mathbb{F}_{2^{128}}$ | `aim3.c` reference: 128 field muls; Itoh–Tsujii + 1: 11 muls | **7,440 AND**, **AD=10** (10 muls, 233,694g) | **-92.2%** field muls vs `aim3.c`; matches unconstrained $\ell(127)=10$ |
| `aimer_aim3_128_sbox_e7` | $y = x^{2^7-1} + x^{-1}$ over $\mathbb{F}_{2^{128}}$ | `aim3.c` reference: 128 field muls; Itoh–Tsujii + 1: 11 muls | **7,440 AND**, **AD=10** (10 muls, 231,527g) | **-92.2%** field muls vs `aim3.c`; matches unconstrained $\ell(127)=10$ |
| `aimer_aim3_128_sbox_e11` | $y = x^{2^{11}-1} + x^{-1}$ over $\mathbb{F}_{2^{128}}$ | `aim3.c` reference: 128 field muls; Itoh–Tsujii + 1: 11 muls | **7,440 AND**, **AD=10** (10 muls, 231,362g) | **-92.2%** field muls vs `aim3.c`; matches unconstrained $\ell(127)=10$ |

#### Verified Optimal Addition Chains for All 10 AIM3 S-Boxes (`circuits/aimer_aim3_chains.json`)

| Parameter Set | Exponent $e$ | `aim3.c` Ref Muls | This Work Field Muls | Implied ANDs (with Tower Mul) | Addition Chain for $n - 1$ Containing $e$ |
| :--- | ---: | ---: | ---: | ---: | :--- |
| AIM3-128 | $e=3$ | 128 | **10** | **7,440** (AD=10) | `[1, 2, 3, 6, 12, 24, 48, 96, 120, 126, 127]` |
| AIM3-128 | $e=7$ | 128 | **10** | **7,440** (AD=10) | `[1, 2, 4, 6, 7, 14, 28, 56, 112, 126, 127]` |
| AIM3-128 | $e=11$ | 128 | **10** | **7,440** (AD=10) | `[1, 2, 4, 8, 10, 11, 21, 42, 84, 126, 127]` |
| AIM3-192 | $e=11$ | 192 | **11** | **10,395** (AD=11) | `[1, 2, 4, 8, 10, 11, 22, 44, 88, 176, 187, 191]` |
| AIM3-192 | $e=23$ | 192 | **11** | **10,395** (AD=11) | `[1, 2, 4, 8, 16, 20, 22, 23, 42, 84, 168, 191]` |
| AIM3-192 | $e=47$ | 192 | **11** | **10,395** (AD=11) | `[1, 2, 4, 8, 10, 18, 36, 46, 47, 72, 144, 191]` |
| AIM3-256 | $e=3$ | 256 | **10** | **15,120** (AD=10) | `[1, 2, 3, 6, 12, 24, 48, 51, 102, 204, 255]` |
| AIM3-256 | $e=7$ | 256 | **11** | **16,632** (AD=11) | `[1, 2, 4, 6, 7, 14, 28, 56, 84, 85, 170, 255]` |
| AIM3-256 | $e=11$ | 256 | **11** | **16,632** (AD=11) | `[1, 2, 4, 8, 10, 11, 21, 42, 84, 85, 170, 255]` |
| AIM3-256 | $e=19$ | 256 | **11** | **16,632** (AD=11) | `[1, 2, 4, 8, 16, 18, 19, 35, 51, 102, 204, 255]` |

### 2. HAETAE ($q = 64513 = 2^{16} - 2^{10} + 1$, $2q = 129026$)

Prior implementation literature on HAETAE covers the specification and side-channel-oriented bimodal hyperball design (Cheon et al., TCHES 2024, ePrint 2023/624 [2]) and constant-time memory-efficient Cortex-M4 implementations (Hyoung et al., ePrint 2026/442 [6]). Neither those works nor `usnistgov/Circuits` / Bristol Fashion publish standalone pure-`{AND, XOR}` `.slp` gate-level circuits or `(AND, AD)` counts for HAETAE's modular arithmetic and decomposition gadgets.

| Gadget | Domain / Function (`CryptoLabInc/HAETAE`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Notes |
| :--- | :--- | :--- | :--- |
| `haetae_decompose_z1` | 16b signed $r \mapsto (9\text{b } hb, 8\text{b } lb)$ ($\alpha = 256$) | **8 AND** (AD=8, 17g) / 13 AND (**AD=4**, 22g) | `lb = r[0..7]` pass-through; `hb = sign_ext(r[8..15]) + r[7]` |
| `haetae_decompose_hint_512` | HAETAE-120/180: $r[8..16] \mapsto hb \in [0, 251]$ | **12 AND** (AD=8, 26g) / 17 AND (**AD=6**, 31g) | Zero-AND wraparound at $hb = 252 = \texttt{0b11111100}$ |
| `haetae_decompose_hint_256` | HAETAE-260: $r[7..16] \mapsto hb \in [0, 503]$ | **13 AND** (AD=9, 28g) / 18 AND (**AD=6**, 33g) | Zero-AND wraparound at $hb = 504 = \texttt{0b111111000}$ |
| `haetae_decompose_vk` | $a \in [0, 64512] \mapsto (15\text{b } a_1, 2\text{b } a_0 \in \{-1,0,1\})$ | **15 AND** (AD=15, 30g) / 29 AND (**AD=5**, 44g) | $a_1 = (a \gg 1) + (a[0] \land a[1])$ |
| `haetae_caddq` | 17b signed $a \in [-64512, 64512] \mapsto a + [a<0]q$ | **15 AND** (AD=15, 37g) / 24 AND (**AD=7**, 50g) | Solinas $q = 2^{16} - 2^{10} + 1$ split increment/decrement |
| `haetae_addmodq` | $(a, b) \in [0, 64512]^2 \mapsto (a + b) \bmod 64513$ | **46 AND** (AD=32, 153g) / 134 AND (**AD=6**, 341g) | Speculative dual-adder hits **AD=6** |
| `haetae_submodq` | $(a, b) \in [0, 64512]^2 \mapsto (a - b) \bmod 64513$ | **31 AND** (AD=31, 130g) / 131 AND (**AD=6**, 444g) | Core SecB2A mod-64513 subtraction; **AD=6** |
| `haetae_mulmodq` | $(a, b) \in [0, 64512]^2 \mapsto (a \cdot b) \bmod 64513$ | **723 AND** (AD=58, 2364g) / 843 AND (**AD=29**, 2707g) | Compress-then-Solinas-fold ($2^{16} \equiv 2^{10} - 1$) |

### 3. NTRU+ ($q = 3457 = 27 \cdot 2^7 + 1$)

Official NTRU+ (`ntruplus/ntruplus`, Kim and Park, IEEE TIFS 2023, ePrint 2022/1695 [3]) defines arithmetic over $q = 3457$ and the semi-generalized one-time pad (`SOTP`) encoding/decoding mechanism. Standalone pure-`{AND, XOR}` `.slp` circuits for NTRU+ modular arithmetic and `SOTP` decoding are absent from `usnistgov/Circuits` and Bristol Fashion.

| Gadget | Domain / Function (`ntruplus/ntruplus`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Notes |
| :--- | :--- | :--- | :--- |
| `ntruplus_addmod3457` | $(a, b) \in [0, 3456]^2 \mapsto (a + b) \bmod 3457$ | **34 AND** (AD=23, 117g) / 85 AND (**AD=6**, 229g) | Exhaustively certified on all $3457^2 = 11.95\text{M}$ pairs |
| `ntruplus_submod3457` | $(a, b) \in [0, 3456]^2 \mapsto (a - b) \bmod 3457$ | **23 AND** (AD=23, 102g) / 82 AND (**AD=6**, 276g) | Core SecB2A mod-3457 subtraction; all $11.95\text{M}$ pairs |
| `ntruplus_mod3457_centered16` | 16b signed $a \mapsto a \bmod^{\pm} 3457 \in [-1728, 1728]$ | **69 AND** (AD=36, 287g) / 134 AND (**AD=23**, 402g) | Matches `barrett_reduce` across full NTT domain $[-20000, 20000]$ |
| `ntruplus_mulmod3457` | $(a, b) \in [0, 3456]^2 \mapsto (a \cdot b) \bmod 3457$ | **485 AND** (AD=56, 1744g) / 591 AND (**AD=31**, 1986g) | NAF modular folding; all $3457^2 = 11.95\text{M}$ pairs |
| `ntruplus_sotp_decode_coeff` | $(12\text{b signed } a, b_0, b_1) \mapsto (\text{msg\_bit}, \text{fail})$ | **18 AND**, **AD=5** (44g, GD=11) | Exact `poly_sotp_decode` masked FO-transform gadget |

### 4. SMAUG-T ($q \in \{1024, 2048\}$, $p \in \{256, 512\}$, $p' \in \{8, 16, 32, 128\}$)

Official SMAUG-T (`CryptoLabInc/SMAUG-T` [4]; constant-time Cortex-M4 optimization in Hyoung et al., ePrint 2026/442 [6]) implements its constant-time discrete Gaussian noise sampler (`dg.c:d_gaussian_poly`) using the 57-nonlinear-gate Boolean DNF of Karmakar, Roy, Reparaz, Vercauteren, and Verbauwhede (IEEE TC 2018 [7]: 44 AND/OR gates for `s[0]` + 13 AND/OR gates for `s[1]`, plus NOT gates and signed negation). Standalone pure-`{AND, XOR}` `.slp` circuits for SMAUG-T are absent from `usnistgov/Circuits` and Bristol Fashion.

| Gadget | Published Prior Art / Official Reference (`SMAUG-T`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- |
| `smaugt_dg_mag` | Official `SMAUG-T/dg.c` (Karmakar et al., IEEE TC 2018 [7]): **57 nonlinear (AND/OR) gates** | **14 AND**, **AD=4** (29g, GD=8) | **-75.4% nonlinear gates** vs official `dg.c`; exact CDT $\{191, 438, 505\}$ |
| `smaugt_dg_signed` | Official `SMAUG-T/dg.c` (57 nonlinear gates + signed negate) | **16 AND** (AD=5, 33g) / 23 AND (**AD=4**, 45g) | Full signed sample $\in [-3, +3]$; `o0 = s0`, `o1 = s1 ^ (sign & s0)`, `o2 = sign & t1` |
| `smaugt_sp_cbd1` | Official `SMAUG-T/cbd.c` (`sp_cbd1`, Mode 1/T) | **2 AND**, **AD=2** (2g, GD=2) | Exact ternary $p(0)=3/4, p(\pm 1)=1/8$ |
| `smaugt_sp_cbd2` | Official `SMAUG-T/cbd.c` (`sp_cbd2`, Mode 5) | **3 AND** (AD=3, 5g) / 4 AND (**AD=2**, 6g) | Exact ternary $p(0)=5/8, p(\pm 1)=3/16$ |
| `smaugt_round_q10_p8` | Official `SMAUG-T/ciphertext.c` (`round1`, Mode 1/T) | **7 AND** (AD=7, 15g) / 12 AND (**AD=3**, 20g) | $q=1024 \to p=256$ rounding on `a[1..9]` |
| `smaugt_round_q11_p9` | Official `SMAUG-T/ciphertext.c` (`round1`, Mode 3/5) | **8 AND** (AD=8, 17g) / 13 AND (**AD=4**, 22g) | $q=2048 \to p=512$ rounding on `a[1..10]` |
| `smaugt_round_q10_pprime5` | Official `SMAUG-T/ciphertext.c` (`round2`, Mode 1) | **4 AND** (AD=4, 9g) / 5 AND (**AD=3**, 10g) | $q=1024 \to p'=32$ rounding on `a[4..9]` |
| `smaugt_round_q11_pprime4` | Official `SMAUG-T/ciphertext.c` (`round2`, Mode 3) | **3 AND** (AD=3, 7g) / 4 AND (**AD=2**, 8g) | $q=2048 \to p'=16$ rounding on `a[6..10]` |
| `smaugt_round_q11_pprime7` | Official `SMAUG-T/ciphertext.c` (`round2`, Mode 5) | **6 AND** (AD=6, 13g) / 9 AND (**AD=3**, 16g) | $q=2048 \to p'=128$ rounding on `a[3..10]` |
| `smaugt_d2_dcd_bit` | Official `SMAUG-T/poly.c` (`d2_dcd`, TiMER Mode T: 2 `flipabs` + add + sub) | **19 AND** (AD=10, 124g) / 31 AND (**AD=6**, 143g) | Single-adder theorem $(a \oplus p) + (b \oplus q) + p + q \ge 513$; all $2^{20}$ inputs verified |

---

## Algebraic Structure & Invariants

- **AIMer Subfield-Tower Bilinear Multipliers & Shared-Intermediate AIM3 S-Boxes**: Because $8 \mid 128$, $6 \mid 192$, and $8 \mid 256$, the official AIMer polynomial-basis fields admit explicit $\mathbb{F}_2$-linear isomorphisms $\mathbb{F}_{2^{128}} \cong \mathbb{F}_{2^8}[Y]/(Q_{16}(Y))$, $\mathbb{F}_{2^{192}} \cong \mathbb{F}_{2^6}[Y]/(Q_{32}(Y))$, and $\mathbb{F}_{2^{256}} \cong \mathbb{F}_{2^8}[Y]/(Q_{32}(Y))$. Evaluating degree-$(d-1)$ polynomials over $2d-1$ distinct points of the base subfield ($31 \le 256$, $63 \le 64$, $63 \le 256$) and multiplying pointwise using the exact rank-24 $\mathbb{F}_{2^8}$ and rank-15 $\mathbb{F}_{2^6}$ multipliers of Barbulescu et al. [8] yields explicit AD=1 pure-`{AND, XOR}` circuits with $31 \times 24 = 744$, $63 \times 15 = 945$, and $63 \times 24 = 1{,}512$ AND gates, respectively, with Four-Russians linear compression on the evaluation and Lagrange interpolation layers. For every AIM3 S-box $y = x^{2^e - 1} + x^{-1} = x^{2^e - 1} + (x^{2^{n-1}-1})^2$ ($0 \mapsto 0$), selecting a shortest Itoh–Tsujii addition chain for $n - 1$ that passes directly through $e$ yields $x^{2^e - 1}$ as a free intermediate value, eliminating the extra field multiplication in `aim3.c` completely.
- **HAETAE Solinas Modular Arithmetic & Zero-AND Hint Wraparound**: Because $q = 64513 = 2^{16} - 2^{10} + 1$, adding or subtracting $s \cdot q \pmod{2^{16}}$ splits into a 10-bit single-bit increment/decrement followed by a 6-bit complementary decrement/increment, and $2^{16} \equiv 2^{10} - 1 \pmod{64513}$ folds 32-bit compressed products without Barrett multiplication. In `DecomposeHint`, the edge threshold $(2q-2)/\alpha_h \in \{252, 504\}$ equals $63 \cdot 2^2$ (for $\alpha_h = 512$) and $63 \cdot 2^3$ (for $\alpha_h = 256$); on the valid domain $r \in [0, 2q-1]$, wraparound occurs if and only if the top 6 bits of `hb_raw` are all 1, and clearing `hb` to `0` requires only XORing those 6 bits with the edge flag (`0` extra AND gates).
- **NTRU+ Modular Arithmetic & SOTP Decoding**: Modular addition/subtraction mod $q = 3457 = 27 \cdot 2^7 + 1$ uses speculative dual-adders (`AD=6`) and low-weight NAF folding ($2^{12} \equiv 2^9 + 2^7 - 1 \pmod{3457}$). `ntruplus_mod3457_centered16` implements exact canonical centered reduction $a \bmod^{\pm} 3457 \in [-1728, 1728]$ over all 16-bit signed inputs, agreeing identically with `NTRUplus/poly.c`'s `barrett_reduce` across the full NTT operating domain $[-20000, 20000]$ (and 65,530 of 65,536 `int16_t` inputs, canonically wrapping the 6 extreme points $|a| \ge 22471$ into $[-1728, 1728]$ rather than $\pm 1729$). `ntruplus_sotp_decode_coeff` evaluates the exact failure indicator and zero-masked message bit via two disjoint balanced AND trees (`18 AND`, `AD=5`).
- **SMAUG-T Discrete Gaussian CDT & TiMER `D2` Single-Adder Collapse**: The 9-bit Boolean DNF in `SMAUG-T/dg.c` is monotone in $u = \sum_{i=0}^8 x_i 2^i$ with exact CDT thresholds $\{191, 438, 505\}$; factoring the shared prefixes $x_4 x_5$, $x_3 x_4 x_5$, $x_1 x_2$, $x_6 x_7$, and $x_7 x_8$ with disjoint XOR recombination yields **14 AND gates at AD=4** (vs 57 nonlinear gates in `dg.c`), and the signed coefficient reuses the non-zero indicator $t_1 = x_8 \oplus t_{1,\neg 8}$ for the sign bit. For TiMER Mode-T `D2` lattice decoding, writing $u_0 = 512 p + a$ and $u_1 = 512 q + b$ ($a, b \in [0, 511]$) gives the exact identity $|u_0 - 512| + |u_1 - 512| < 512 \iff (a \oplus p) + (b \oplus q) + p + q \ge 513$, collapsing two `flipabs` units, an addition, and a subtraction into a single 10-bit carry-out (`19 AND` @ `AD=10` / `31 AND` @ `AD=6`, satisfying $f(0, 0) = 0$ identically without the `uint16_t` overflow edge case at $(0, 0)$ in the unmasked C code).

---

## Complete Circuit Inventory

| Circuit ID | Family | In | Out | AND | XOR | Total | AD | GD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `aimer_aim3_128_sbox_e11_a7440_ad10_g231362_gd285` | AIMer | 128 | 128 | **7,440** | 223,922 | 231,362 | **10** | 285 |
| `aimer_aim3_128_sbox_e3_a7440_ad10_g233694_gd290` | AIMer | 128 | 128 | **7,440** | 226,254 | 233,694 | **10** | 290 |
| `aimer_aim3_128_sbox_e7_a7440_ad10_g231527_gd286` | AIMer | 128 | 128 | **7,440** | 224,087 | 231,527 | **10** | 286 |
| `aimer_gf128_mul_a744_ad1_g24594_gd24` | AIMer | 256 | 128 | **744** | 23,850 | 24,594 | **1** | 24 |
| `aimer_gf192_mul_a945_ad1_g46057_gd23` | AIMer | 384 | 192 | **945** | 45,112 | 46,057 | **1** | 23 |
| `aimer_gf256_mul_a1512_ad1_g81464_gd26` | AIMer | 512 | 256 | **1,512** | 79,952 | 81,464 | **1** | 26 |
| `haetae_addmodq_a46_ad32_g153_gd75` | HAETAE | 32 | 16 | **46** | 107 | 153 | **32** | 75 |
| `haetae_addmodq_a134_ad6_g341_gd19` | HAETAE | 32 | 16 | **134** | 207 | 341 | **6** | 19 |
| `haetae_caddq_a15_ad15_g37_gd22` | HAETAE | 17 | 16 | **15** | 22 | 37 | **15** | 22 |
| `haetae_caddq_a24_ad7_g50_gd12` | HAETAE | 17 | 16 | **24** | 26 | 50 | **7** | 12 |
| `haetae_decompose_hint_256_a13_ad9_g28_gd11` | HAETAE | 10 | 9 | **13** | 15 | 28 | **9** | 11 |
| `haetae_decompose_hint_256_a18_ad6_g33_gd8` | HAETAE | 10 | 9 | **18** | 15 | 33 | **6** | 8 |
| `haetae_decompose_hint_512_a12_ad8_g26_gd10` | HAETAE | 9 | 8 | **12** | 14 | 26 | **8** | 10 |
| `haetae_decompose_hint_512_a17_ad6_g31_gd8` | HAETAE | 9 | 8 | **17** | 14 | 31 | **6** | 8 |
| `haetae_decompose_vk_a15_ad15_g30_gd16` | HAETAE | 16 | 17 | **15** | 15 | 30 | **15** | 16 |
| `haetae_decompose_vk_a29_ad5_g44_gd6` | HAETAE | 16 | 17 | **29** | 15 | 44 | **5** | 6 |
| `haetae_decompose_z1_a8_ad8_g17_gd9` | HAETAE | 16 | 17 | **8** | 9 | 17 | **8** | 9 |
| `haetae_decompose_z1_a13_ad4_g22_gd5` | HAETAE | 16 | 17 | **13** | 9 | 22 | **4** | 5 |
| `haetae_mulmodq_a723_ad58_g2364_gd190` | HAETAE | 32 | 16 | **723** | 1,641 | 2,364 | **58** | 190 |
| `haetae_mulmodq_a843_ad29_g2707_gd86` | HAETAE | 32 | 16 | **843** | 1,864 | 2,707 | **29** | 86 |
| `haetae_submodq_a31_ad31_g130_gd84` | HAETAE | 32 | 16 | **31** | 99 | 130 | **31** | 84 |
| `haetae_submodq_a131_ad6_g444_gd20` | HAETAE | 32 | 16 | **131** | 313 | 444 | **6** | 20 |
| `ntruplus_addmod3457_a34_ad23_g117_gd57` | NTRUplus | 24 | 12 | **34** | 83 | 117 | **23** | 57 |
| `ntruplus_addmod3457_a85_ad6_g229_gd17` | NTRUplus | 24 | 12 | **85** | 144 | 229 | **6** | 17 |
| `ntruplus_mod3457_centered16_a69_ad36_g287_gd117` | NTRUplus | 16 | 13 | **69** | 218 | 287 | **36** | 117 |
| `ntruplus_mod3457_centered16_a134_ad23_g402_gd58` | NTRUplus | 16 | 13 | **134** | 268 | 402 | **23** | 58 |
| `ntruplus_mulmod3457_a485_ad56_g1744_gd193` | NTRUplus | 24 | 12 | **485** | 1,259 | 1,744 | **56** | 193 |
| `ntruplus_mulmod3457_a591_ad31_g1986_gd100` | NTRUplus | 24 | 12 | **591** | 1,395 | 1,986 | **31** | 100 |
| `ntruplus_sotp_decode_coeff_a18_ad5_g44_gd11` | NTRUplus | 14 | 2 | **18** | 26 | 44 | **5** | 11 |
| `ntruplus_submod3457_a23_ad23_g102_gd65` | NTRUplus | 24 | 12 | **23** | 79 | 102 | **23** | 65 |
| `ntruplus_submod3457_a82_ad6_g276_gd20` | NTRUplus | 24 | 12 | **82** | 194 | 276 | **6** | 20 |
| `smaugt_d2_dcd_bit_a19_ad10_g124_gd38` | SMAUG-T | 20 | 1 | **19** | 105 | 124 | **10** | 38 |
| `smaugt_d2_dcd_bit_a31_ad6_g143_gd18` | SMAUG-T | 20 | 1 | **31** | 112 | 143 | **6** | 18 |
| `smaugt_dg_mag_a14_ad4_g29_gd8` | SMAUG-T | 9 | 2 | **14** | 15 | 29 | **4** | 8 |
| `smaugt_dg_signed_a16_ad5_g33_gd10` | SMAUG-T | 10 | 3 | **16** | 17 | 33 | **5** | 10 |
| `smaugt_dg_signed_a23_ad4_g45_gd10` | SMAUG-T | 10 | 3 | **23** | 22 | 45 | **4** | 10 |
| `smaugt_round_q10_p8_a7_ad7_g15_gd8` | SMAUG-T | 9 | 8 | **7** | 8 | 15 | **7** | 8 |
| `smaugt_round_q10_p8_a12_ad3_g20_gd4` | SMAUG-T | 9 | 8 | **12** | 8 | 20 | **3** | 4 |
| `smaugt_round_q10_pprime5_a4_ad4_g9_gd5` | SMAUG-T | 6 | 5 | **4** | 5 | 9 | **4** | 5 |
| `smaugt_round_q10_pprime5_a5_ad3_g10_gd4` | SMAUG-T | 6 | 5 | **5** | 5 | 10 | **3** | 4 |
| `smaugt_round_q11_p9_a8_ad8_g17_gd9` | SMAUG-T | 10 | 9 | **8** | 9 | 17 | **8** | 9 |
| `smaugt_round_q11_p9_a13_ad4_g22_gd5` | SMAUG-T | 10 | 9 | **13** | 9 | 22 | **4** | 5 |
| `smaugt_round_q11_pprime4_a3_ad3_g7_gd4` | SMAUG-T | 5 | 4 | **3** | 4 | 7 | **3** | 4 |
| `smaugt_round_q11_pprime4_a4_ad2_g8_gd3` | SMAUG-T | 5 | 4 | **4** | 4 | 8 | **2** | 3 |
| `smaugt_round_q11_pprime7_a6_ad6_g13_gd7` | SMAUG-T | 8 | 7 | **6** | 7 | 13 | **6** | 7 |
| `smaugt_round_q11_pprime7_a9_ad3_g16_gd4` | SMAUG-T | 8 | 7 | **9** | 7 | 16 | **3** | 4 |
| `smaugt_sp_cbd1_a2_ad2_g2_gd2` | SMAUG-T | 3 | 2 | **2** | 0 | 2 | **2** | 2 |
| `smaugt_sp_cbd2_a3_ad3_g5_gd4` | SMAUG-T | 4 | 2 | **3** | 2 | 5 | **3** | 4 |
| `smaugt_sp_cbd2_a4_ad2_g6_gd3` | SMAUG-T | 4 | 2 | **4** | 2 | 6 | **2** | 3 |

---

## Verification

Run the standalone zero-dependency Python verifier:

```bash
python3 verify_kpqc_standards.py
```

The verifier independently checks all 49 `.slp` files and `circuits/aimer_aim3_chains.json` for:
- Strict `{AND, XOR}` basis (`0 NOT`, `0 XNOR`, `0` constants, `0` dead gates, `0` unused inputs), topological SSA order, and exact metric agreement with `.slp` headers and `circuits/index.json`.
- **Complete weight-$\le 2$ degree-2 algebraic proofs** proving exactness over all $2^{256}$, $2^{384}$, and $2^{512}$ inputs for `aimer_gf128_mul` (32,897 vectors), `aimer_gf192_mul` (73,921 vectors), and `aimer_gf256_mul` (131,329 vectors), plus 256 random full-width tests each.
- **Algebraic KATs + 1,024 random 128-bit vectors** for all three full AIM3-128 S-boxes (`e = 3, 7, 11`), plus verification of all 10 chains in `circuits/aimer_aim3_chains.json`.
- **100% exhaustive evaluation** on all HAETAE unary/decomposition circuits (`decompose_z1`, `decompose_hint_512/256`, `decompose_vk`, `caddq`), NTRU+ `mod3457_centered16` and `sotp_decode_coeff`, and all SMAUG-T circuits including all $2^{20} = 1{,}048{,}576$ inputs of `smaugt_d2_dcd_bit`.
- **Boundary KAT grids + 4,096 random vectors** in stdlib Python for binary mod-$q$ circuits (`haetae_addmodq/submodq/mulmodq`, `ntruplus_addmod3457/submod3457/mulmod3457`); in addition, all six NTRU+ binary mod-3457 circuits were independently verified exhaustively across all $3457^2 = 11{,}950{,}849$ input pairs.
- **Fail-closed last-gate mutation control** on every circuit (inverting the last gate `AND <-> XOR` must trigger verification failure).

---

## References

1. Korean Post-Quantum Cryptography Competition (KpqC), *Final National Standard Selections: AIMer, HAETAE, NTRU+, SMAUG-T* (January 2025), https://www.kpqc.or.kr/; and official AIMer (AIM3) reference implementation, https://github.com/samsungsds-opensource/AIMer.
2. J. H. Cheon, H. Choe, J. Devevey, T. Güneysu, D. Hong, M. Krausz, G. Land, M. Möller, D. Stehlé, and M. Yi, *HAETAE: Shorter Fiat-Shamir Lattice Signatures*, IACR TCHES 2024(4), ePrint 2023/624 (https://eprint.iacr.org/2023/624); reference implementation https://github.com/CryptoLabInc/HAETAE.
3. J. Kim and J. H. Park, *NTRU+: Compact Construction of NTRU Using Simple Encoding Method*, IEEE Transactions on Information Forensics and Security 18 (2023), ePrint 2022/1695 (https://eprint.iacr.org/2022/1695); reference implementation https://github.com/ntruplus/ntruplus.
4. J. H. Cheon, H. Choe, D. Hong, and M. Yi, *SMAUG-T: Practical Lattice-Based KEM* (KpqC Finalist); reference implementation https://github.com/CryptoLabInc/SMAUG-T.
5. D. Kim, J. Han, D.-G. Han, and S. C. Seo, *Optimizations and First-Order Masking of AIMer on Cortex-M4*, IACR Cryptology ePrint Archive, Paper 2026/2779 (https://eprint.iacr.org/2026/2779).
6. Y. Hyoung, S. Cho, U. Kim, M. Lee, H. Seo, and M. Sim, *Memory-Efficient Implementation of SMAUG-T and HAETAE*, IACR Cryptology ePrint Archive, Paper 2026/442 (https://eprint.iacr.org/2026/442).
7. A. Karmakar, S. S. Roy, O. Reparaz, F. Vercauteren, and I. Verbauwhede, *Constant-Time Discrete Gaussian Sampling*, IEEE Transactions on Computers 67(11):1561–1571 (2018).
8. R. Barbulescu, J. Detrey, N. Estibals, and P. Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, ePrint 2012/110 (rank-15 $\mathbb{F}_{2^6}$ and rank-24 $\mathbb{F}_{2^8}$ bilinear multipliers).
9. T. Itoh and S. Tsujii, *A Fast Algorithm for Computing Multiplicative Inverses in $GF(2^m)$ Using Normal Bases*, Information and Computation 78(3):171–177 (1988).
10. NIST Circuit Complexity Project (`usnistgov/Circuits`, `master/data/slp`) and Bristol Fashion MPC Circuits (`https://nigelsmart.github.io/MPC-Circuits/`), both verified 2026-12-14 absent for AIMer, HAETAE, NTRU+, SMAUG-T, and $\mathbb{F}_{2^{128}}/\mathbb{F}_{2^{192}}/\mathbb{F}_{2^{256}}$ multipliers.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T13:51:54Z`
- **Strongest Prior Published Record Checked:** No published gate-level {AND,XOR} netlists or exact (AND, AND-depth) counts for any AIMer/AIM3, HAETAE, NTRU+ or SMAUG-T gadget were found. Closest: Kim–Han–Han–Seo, ePrint 2026/2779 (https://eprint.iacr.org/2026/2779): AIM2 (not AIM3) S-boxes via Frobenius-shifted addition chains, 9/10 field muls, 1st-order masked Cortex-M4 software, no Boolean netlists. For F_{2^128} bilinear multiplication, the general tensor-rank literature (Barbulescu et al. ePrint 2012/110 for rank-24 F_{2^8}/rank-15 F_{2^6}; Ballet–Pieltant / Randriambololona Chudnovsky bounds) gives no explicit F_{2^128}/F_{2^192}/F_{2^256} bound below 744/945/1512 that I could locate; the tower bound mu_2(8)*mu_256(16)=24*31=744 is what the artifact realizes.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/2779 (Kim, Han, Han, Seo – Optimizations and First-Order Masking of AIMer on Cortex-M4; AIM2 addition chains 24/23 -> 9/10 muls, no .slp netlists) – exists, correctly cited
  - https://eprint.iacr.org/2026/442 (Hyoung et al. – Memory-Efficient Implementation of SMAUG-T and HAETAE) – exists, correctly cited
  - https://eprint.iacr.org/2026/2169 (SIMD AIMer v3 / AIM3 implementation, no masking/netlists)
  - https://aimer-signature.org/docs/AIMer-specification-v3 (Eng).pdf (AIM3 enhanced Mersenne S-box x^(2^e-1)+x^(-1))
  - https://eprint.iacr.org/2023/624 (HAETAE, TCHES 2024)
  - https://eprint.iacr.org/2022/1695 (NTRU+)
  - https://hmchoe0528.github.io/assets/manuscripts/SMAUG_T_spec_Oct24_v4.0.pdf (SMAUG-T spec)
  - https://www.cse.iitk.ac.in/users/angshuman/assets/pdf/GAUSSIAN_TC_2018.pdf (Karmakar et al., IEEE TC 2018)
<!-- VERIFYHASH_PRIOR_ART_END -->
