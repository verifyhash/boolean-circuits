# Zero-NOT Low-AND & Low-Depth Boolean Circuits for Kreyvium, Trivium, LowMC (Picnic3), PRINCEv2, QARMA-64, and QARMAv2-64

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25178400.svg)](https://doi.org/10.5281/zenodo.25178400)

This release provides **35 independently verified Boolean circuits** over the pure 2-input basis `{AND, XOR, XNOR}` (**0 NOT gates**, **0 dead gates**) for six FHE/MPC transciphering and low-latency tweakable/reflection symmetric primitives that are absent from both the [NIST Circuit Complexity repository](https://github.com/usnistgov/Circuits) (`master`, checked 2026-12-14) and the [Bristol Fashion MPC Circuits catalog](https://nigelsmart.github.io/MPC-Circuits/) (checked 2026-12-14):

1. **Kreyvium** (Canteaut et al., FSE 2016) — universal secret-`(key, IV)` 46-bit and 128-bit keystream expansion circuits.
2. **Trivium** (De Cannière & Preneel, eSTREAM / ISO/IEC 29192-3) — universal secret-`(key, IV)` 64-bit, 128-bit, and 256-bit keystream expansion circuits.
3. **LowMC (NIST PQC Round 3 Picnic3-L1 & Picnic3-L3)** (Albrecht et al., EUROCRYPT 2015) — full-key and precomputed-round-key circuits for `Picnic3-L1` (`n=129, m=43, r=4`) and `Picnic3-L3` (`n=192, m=64, r=4`), plus the 3-bit LowMC S-box.
4. **PRINCEv2** (Božilov et al., SAC 2020) — full 12-round encryption circuits at both minimum-AND (`960 AND @ AD=36`) and minimum-AND-depth (`1,152 AND @ AD=24`).
5. **QARMA-64** (Avanzi, IACR ToSC 2017) — ARMv8.3-A Pointer Authentication (`r=5`, $\sigma_0$), `r=6` ($\sigma_0$), and full 128-bit security `r=7` ($\sigma_0$ and $\sigma_1$) tweakable block cipher circuits.
6. **QARMAv2-64-128** (Avanzi et al., IACR ToSC 2023) — `r=4` and full-security `r=9` tweakable block cipher circuits at both minimum-AND and minimum-AND-depth.
7. **Standalone 4-bit S-box Pareto Circuits** — 13 zero-NOT circuits covering QARMA-64 ($\sigma_0, \sigma_1, \sigma_2, \sigma_2^{-1}$) and QARMAv2 ($S, S^{-1}$).

---

## Intrinsic Algebraic Properties & Exact Lower Bounds

### 1. Exact Multiplicative Complexity & Depth-2 Bounds for QARMA-64 and QARMAv2 4-bit S-Boxes
Let $Y = (y_0, y_1, y_2, y_3)$ be the four Boolean coordinate functions of a 4-bit bijection $S: \mathbb{F}_2^4 \to \mathbb{F}_2^4$, and let $V = \mathrm{span}_{\mathbb{F}_2}(1, x_0, x_1, x_2, x_3, y_0, y_1, y_2, y_3)$. These exact AND-count and AND-depth bounds align with the systematic classification of low-AND and low-AND-depth realizations for 4-bit S-boxes and their inverses in Bilgin et al. (ToSC 2020), building on Stoffelen (FSE 2016) and Goudarzi–Rivain (ePrint 2016/557):

- **Property 1 ($\sigma_1, \sigma_2, \sigma_2^{-1}, S_{\text{QARMAv2}}, S_{\text{QARMAv2}}^{-1}$):** For all five bijections, $\dim(V) = 9$ (non-affine dimension 4) and every nonzero linear combination in $\mathrm{span}(Y)$ has algebraic degree 3 (0 degree-$\le 2$ combinations).
  - **Exact multiplicative complexity lower bound (`MC = 5` for these 4-bit S-boxes):** Any 4-AND circuit produces at most 4 nonlinear wires $t_1, \dots, t_4$, forcing $t_1 \in V$; since the first AND gate multiplies two affine forms, $\deg(t_1) = 2$, contradicting the absence of quadratic elements in $\mathrm{span}(Y)$. Hence $\mathrm{MC}(S) \ge 5$, which is **tightly achieved** by the released `5 AND @ AD=3` circuits.
  - **Exact `AD = 2` AND-count lower bound (`6 AND` for these 4-bit S-boxes):** At `AD = 2`, a circuit with $k_1$ depth-1 ANDs and $k_2$ depth-2 ANDs can span at most $\min(k_2, 4)$ linearly independent cubic forms; with $k_1 + k_2 = 5$, $k_2 \le 3$ cannot reach cubic dimension 4, and for $(k_1, k_2) = (1, 4)$ the single depth-1 quadratic $q = L_1 L_2$ satisfies $q \cdot L_1 = q \cdot L_2 = q$ (degree 2), so multiplying $q$ by arbitrary affine forms modulo degree-$\le 2$ spans a cubic subspace of dimension at most $4 - 2 = 2 < 4$. Hence every `AD = 2` realization of these five S-boxes requires at least **6 AND gates**, which is **tightly achieved** by the released `6 AND @ AD=2` circuits.
- **Property 2 (QARMA-64 $\sigma_0$ — ARMv8.3 PAC):** $\sigma_0$ has non-affine dimension 4, cubic dimension 3, and a unique quadratic coordinate: in the `.slp` file's MSB-first bit ordering $(x_0=\text{MSB},\dots,x_3=\text{LSB})$, this coordinate is $y_1 = x_3 \oplus (x_3 \oplus x_0)(x_2 \oplus x_0)$ (equivalently $y_2 = x_0 \oplus (x_0 \oplus x_3)(x_1 \oplus x_3)$ in LSB-first indexing).
  - As established in the 4-bit S-box multiplicative-complexity classification (Bilgin et al., ToSC 2020), $\mathrm{MC}(\sigma_0) = 5$ (no 4-AND realization exists).
  - Because cubic dimension is 3, any `AD = 2` circuit requires at least 5 ANDs: $k_2 \le 2$ cannot span 3 cubics, and $(k_1, k_2) = (1, 3)$ yields cubic dimension at most 2 by the annihilation argument above. The released `sbox_qarma_sigma0_a5_ad2_g19_gd7.slp` and `sbox_qarma_sigma0_a5_ad2_g21_gd6.slp` circuits **simultaneously attain both exact minima (`5 AND` and `AD = 2`)**, yielding `960 AND @ AD = 24` for full ARMv8.3 PAC `QARMA-64-r5`.

### 2. Depth-2, 24-XOR Algebraic Factorings of QARMA-64 and QARMAv2 MixColumns
In the spirit of low-XOR linear straight-line programs for cryptographic diffusion matrices (Kranz et al., ToSC 2017), direct evaluation of a $4\times 4$ nibble column in QARMA-64 $M_{4,2} = \mathrm{circ}(0, \rho^1, \rho^2, \rho^1)$ or QARMAv2 $M = \mathrm{circ}(0, \rho^1, \rho^2, \rho^3)$ uses 32 XOR gates per 16-bit column (2 XORs per output bit, depth 2). Both admit exact **24-XOR, depth-2** factorings (**25% XOR reduction** at zero depth overhead):
- **QARMA-64 $M_{4,2}$:** Let $u = x_1 \oplus x_3$ and $v = x_0 \oplus x_2$ (8 XORs, depth 1). Then $y_0 = \rho^1(u) \oplus \rho^2(x_2)$, $y_2 = \rho^1(u) \oplus \rho^2(x_0)$, $y_1 = \rho^1(v) \oplus \rho^2(x_3)$, $y_3 = \rho^1(v) \oplus \rho^2(x_1)$ (16 XORs, depth 2).
- **QARMAv2 $M$:** Output bit $(r, b)$ depends only on input bits $((r+k)\bmod 4,\, (b+k)\bmod 4)$ for $k \in \{1,2,3\}$, leaving the diagonal index $d = (r - b) \bmod 4$ invariant. Thus each 16-bit column decomposes into four disjoint 4-bit $(J_4 - I_4)$ blocks, each realized in **6 XORs at depth 2** ($4 \times 6 = 24$ XORs, depth 2).
- **PRINCEv2 $M'$:** Similarly decomposes into four $(J_4 - I_4)$ blocks per 16-bit group (**24 XORs, depth 2**).

### 3. Constant-Folded NFSR Expansion (Kreyvium & Trivium) & Joint Key-Matrix Compression (LowMC)
- **Kreyvium & Trivium:** Exact constant folding of fixed initialization register bits (67 fixed bits in Kreyvium; 128 fixed bits in Trivium) combined with elimination of unused tail feedback wires reduces AND gate counts by **267–272 ANDs (-7.0% to -7.6%)** in Kreyvium and **393 ANDs (-9.3% to -10.8%)** in Trivium relative to direct `3*(1152+N)` unrolling, with **0 NOT gates**. Note that in universal secret-`(key, IV)` Boolean circuits (where `IV` is a wire input rather than a public FHE constant), `s[174] & s[175]` during initialization is a secret-input AND gate, giving `AD = 13` for 46-bit Kreyvium (compared to `AD = 12` under Canteaut et al.'s public-IV FHE transciphering model; consequently, these universal secret-IV netlists are designed for MPC/garbled-circuit/secret-IV settings rather than competing on public-IV FHE multiplicative depth).
- **LowMC (`Picnic3-L1` & `Picnic3-L3`):** Complementing algebraic linear-layer optimizations for LowMC/Picnic (Kales et al., ePrint 2017/1148; Dinur et al., EUROCRYPT 2019), stacking the five standardized Grain-LFSR round-key matrices $[K_0; K_1; K_2; K_3; K_4]$ into a single binary linear map over the master key together with compact depth-7/8 straight-line programs for $L_0, \dots, L_3$ and XNOR round-constant absorption reduces linear-layer gate counts by **2.55x–2.99x** (`2.55x` / `2.82x` for `Picnic3-L1` rk/full; `2.77x` / `2.99x` for `Picnic3-L3` rk/full) relative to the direct matrix-vector baseline while keeping total circuit gate depth at **46–57** and exact multiplicative depth **AD = 4**. Here the direct baseline in `circuits/index.json` (`naive_xor_est`) counts $\sum (\mathrm{wt}(\text{row}) - 1)$ across the four $L_i$ matrices (plus the five $K_i$ matrices for full-key variants), $(r+1)n$ round-key XORs, and $4rm$ S-box linear gates (a conservative lower estimate than the $5rm$ XORs of the 5-XOR 3-bit S-box).

---

## Verified Circuit Metrics (Programmatically Generated from `circuits/index.json`)

### Family 1: FHE / MPC Stream Ciphers (Kreyvium & Trivium — Zero-NOT, Universal Secret Key+IV)

| Circuit File | Cipher | Inputs | Outputs | AND (vs. Direct `3*(1152+N)`) | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `kreyvium_ks46_a3322_ad13.slp` | Kreyvium (FSE 2016) | 256 | 46 | **3,322** (vs. 3,594 direct, -7.6%) | 12,390 | 66 | 15,778 | 49 | 13 |
| `kreyvium_ks128_a3573_ad14.slp` | Kreyvium (FSE 2016) | 256 | 128 | **3,573** (vs. 3,840 direct, -7.0%) | 13,559 | 66 | 17,198 | 53 | 14 |
| `trivium_ks64_a3255_ad13.slp` | Trivium (eSTREAM / ISO 29192-3) | 160 | 64 | **3,255** (vs. 3,648 direct, -10.8%) | 10,213 | 7 | 13,475 | 47 | 13 |
| `trivium_ks128_a3447_ad13.slp` | Trivium (eSTREAM / ISO 29192-3) | 160 | 128 | **3,447** (vs. 3,840 direct, -10.2%) | 10,926 | 7 | 14,380 | 49 | 13 |
| `trivium_ks256_a3831_ad15.slp` | Trivium (eSTREAM / ISO 29192-3) | 160 | 256 | **3,831** (vs. 4,224 direct, -9.3%) | 12,334 | 7 | 16,172 | 55 | 15 |

### Family 2: LowMC (NIST PQC Round 3 Picnic3-L1 & Picnic3-L3 — Zero-NOT, Exact AD=4)

| Circuit File | Variant | Inputs | Outputs | AND | Linear (XOR+XNOR vs. Direct) | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `lowmc_sbox3_a3_ad1.slp` | LowMC 3-bit S-box (3A @ AD=1) | 3 | 3 | **3** | 5 | 8 | 3 | **1** |
| `lowmc_picnic3_l1_r4_full_a516_ad4.slp` | LowMC Picnic3-L1 (full key schedule) | 258 | 129 | **516** | **26,733** (vs. 75,295 direct, 2.82x smaller) | 27,249 | 53 | **4** |
| `lowmc_picnic3_l1_r4_rk_a516_ad4.slp` | LowMC Picnic3-L1 (precomputed round keys) | 774 | 129 | **516** | **13,387** (vs. 34,094 direct, 2.55x smaller) | 13,903 | 46 | **4** |
| `lowmc_picnic3_l3_r4_full_a768_ad4.slp` | LowMC Picnic3-L3 (full key schedule) | 384 | 192 | **768** | **55,726** (vs. 166,592 direct, 2.99x smaller) | 56,494 | 57 | **4** |
| `lowmc_picnic3_l3_r4_rk_a768_ad4.slp` | LowMC Picnic3-L3 (precomputed round keys) | 1152 | 192 | **768** | **27,046** (vs. 75,040 direct, 2.77x smaller) | 27,814 | 49 | **4** |

### Family 3: Low-Latency Tweakable & Reflection Block Ciphers (PRINCEv2, QARMA-64, QARMAv2-64-128 — Zero-NOT)

| Circuit File | Variant | Inputs | Outputs | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `princev2_enc_min_and_a960_ad36.slp` | PRINCEv2-128 full encryption (min_and) | 192 | 64 | **960** | 4,172 | 948 | 6,080 | 126 | **36** |
| `princev2_enc_min_ad_a1152_ad24.slp` | PRINCEv2-128 full encryption (min_ad) | 192 | 64 | **1,152** | 4,364 | 852 | 6,368 | 102 | **24** |
| `qarma64_r5_s0_compact_a960_ad24.slp` | QARMA-64-r5 sigma0 (ARMv8.3 PAC standard) (compact) | 256 | 64 | **960** | 4,938 | 250 | 6,148 | 121 | **24** |
| `qarma64_r5_s0_min_gd_a960_ad24.slp` | QARMA-64-r5 sigma0 (ARMv8.3 PAC standard) (min_gd) | 256 | 64 | **960** | 5,322 | 250 | 6,532 | 109 | **24** |
| `qarma64_r6_s0_compact_a1120_ad28.slp` | QARMA-64-r6 sigma0 (compact) | 256 | 64 | **1,120** | 5,705 | 322 | 7,147 | 141 | **28** |
| `qarma64_r7_s0_compact_a1280_ad32.slp` | QARMA-64-r7 sigma0 (compact) | 256 | 64 | **1,280** | 6,476 | 390 | 8,146 | 161 | **32** |
| `qarma64_r7_s1_min_and_a1280_ad48.slp` | QARMA-64-r7 sigma1 (min_and) | 256 | 64 | **1,280** | 5,964 | 902 | 8,146 | 161 | **48** |
| `qarma64_r7_s1_min_ad_a1536_ad32.slp` | QARMA-64-r7 sigma1 (min_ad) | 256 | 64 | **1,536** | 5,708 | 902 | 8,146 | 145 | **32** |
| `qarmav2_64_r4_min_and_a800_ad30.slp` | QARMAv2-64-128 r=4 (min_and) | 320 | 64 | **800** | 3,993 | 395 | 5,188 | 110 | **30** |
| `qarmav2_64_r4_min_ad_a960_ad20.slp` | QARMAv2-64-128 r=4 (min_ad) | 320 | 64 | **960** | 4,153 | 395 | 5,508 | 90 | **20** |
| `qarmav2_64_r9_min_and_a1600_ad60.slp` | QARMAv2-64-128 r=9 (min_and) | 320 | 64 | **1,600** | 8,006 | 862 | 10,468 | 218 | **60** |
| `qarmav2_64_r9_min_ad_a1920_ad40.slp` | QARMAv2-64-128 r=9 (min_ad) | 320 | 64 | **1,920** | 8,326 | 862 | 11,108 | 180 | **40** |

### Family 4: Standalone 4-bit S-Box Pareto Frontier Circuits (QARMA-64 & QARMAv2 — Zero-NOT)

| Circuit File | S-Box | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `sbox_qarma_sigma0_a5_ad2_g19_gd7.slp` | QARMA-64 sigma0 | **5** | 14 | 0 | 19 | 7 | **2** |
| `sbox_qarma_sigma0_a5_ad2_g21_gd6.slp` | QARMA-64 sigma0 | **5** | 16 | 0 | 21 | 6 | **2** |
| `sbox_qarma_sigma0_a5_ad3_g18_gd9.slp` | QARMA-64 sigma0 | **5** | 13 | 0 | 18 | 9 | **3** |
| `sbox_qarma_sigma1_a5_ad3_g19_gd7.slp` | QARMA-64 sigma1 | **5** | 12 | 2 | 19 | 7 | **3** |
| `sbox_qarma_sigma1_a6_ad2_g19_gd6.slp` | QARMA-64 sigma1 | **6** | 11 | 2 | 19 | 6 | **2** |
| `sbox_qarma_sigma2_a5_ad3_g19_gd8.slp` | QARMA-64 sigma2 | **5** | 11 | 3 | 19 | 8 | **3** |
| `sbox_qarma_sigma2_a6_ad2_g23_gd6.slp` | QARMA-64 sigma2 | **6** | 14 | 3 | 23 | 6 | **2** |
| `sbox_qarma_sigma2_inv_a5_ad3_g22_gd8.slp` | QARMA-64 sigma2^-1 | **5** | 15 | 2 | 22 | 8 | **3** |
| `sbox_qarma_sigma2_inv_a6_ad2_g25_gd6.slp` | QARMA-64 sigma2^-1 | **6** | 17 | 2 | 25 | 6 | **2** |
| `sbox_qarmav2_s_a5_ad3_g19_gd9.slp` | QARMAv2 S-box | **5** | 13 | 1 | 19 | 9 | **3** |
| `sbox_qarmav2_s_a6_ad2_g21_gd6.slp` | QARMAv2 S-box | **6** | 14 | 1 | 21 | 6 | **2** |
| `sbox_qarmav2_sinv_a5_ad3_g19_gd7.slp` | QARMAv2 S-box^-1 | **5** | 13 | 1 | 19 | 7 | **3** |
| `sbox_qarmav2_sinv_a6_ad2_g21_gd6.slp` | QARMAv2 S-box^-1 | **6** | 14 | 1 | 21 | 6 | **2** |

---

## Prior-Art Context & Catalog Gap Verification

- **Public Boolean Circuit Repositories (checked 2026-12-14):** Neither `usnistgov/Circuits` (`master`) nor `nigelsmart.github.io/MPC-Circuits` (Bristol Fashion) contains Boolean circuits for Kreyvium, Trivium, LowMC, PRINCEv2, QARMA-64, or QARMAv2-64.
- **4-Bit S-Box Multiplicative Complexity & AND-Depth Literature:**
  - B. Bilgin, L. De Meyer, S. Duval, I. Levi, F.-X. Standaert, *"Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking"*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2020, Issue 1, pp. 144–184 (`https://doi.org/10.46586/TOSC.V2020.I1.144-184`).
  - K. Stoffelen, *"Optimizing S-Box Implementations for Several Criteria using SAT Solvers"*, FSE 2016 (LNCS 9783, pp. 140–160).
  - D. Goudarzi, M. Rivain, *"On the Multiplicative Complexity of Boolean Functions and Bitsliced Higher-Order Masking"*, CHES 2016 / IACR ePrint `2016/557` (`https://eprint.iacr.org/2016/557`).
- **Low-XOR Linear Straight-Line Programs & LowMC Linear-Layer Optimization:**
  - T. Kranz, G. Leander, K. Stoffelen, F. Wiemer, *"Shorter Linear Straight-Line Programs for MDS Matrices"*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2017, Issue 4 / IACR ePrint `2017/1151` (`https://eprint.iacr.org/2017/1151`).
  - D. Kales, L. Perrin, A. Promitzer, S. Ramacher, C. Rechberger, *"Improvements to the Linear Operations of LowMC: A Faster Picnic"*, IACR ePrint `2017/1148` (`https://eprint.iacr.org/2017/1148`).
  - I. Dinur, D. Kales, A. Promitzer, S. Ramacher, C. Rechberger, *"Linear Equivalence of Block Ciphers with Partial Non-Linear Layers: Application to LowMC"*, EUROCRYPT 2019 / IACR ePrint `2018/772` (`https://eprint.iacr.org/2018/772`).
- **FHE / TFHE Boolean-Circuit Transciphering for Trivium & Kreyvium:**
  - T. Balenbois, J.-B. Orfila, N. P. Smart, *"Trivial Transciphering With Trivium and TFHE"*, WAHC 2023 / IACR ePrint `2023/980` (`https://eprint.iacr.org/2023/980`).
  - S. Carpov, *"A Fast Heuristic for Mapping Boolean Circuits to Functional Bootstrapping"*, IACR ePrint `2024/1204` (`https://eprint.iacr.org/2024/1204`).
- **Cipher Specifications & Official KAT Sources:**
  - **Kreyvium:** A. Canteaut, S. Carpov, C. Fontaine, T. Lepoint, M. Naya-Plasencia, P. Paillier, R. Sirdey, *"Stream Ciphers: A Practical Solution for Efficient Homomorphic-Ciphertext Compression"*, FSE 2016 (LNCS 9783, pp. 313–333); official reference implementation `renaud1239/Kreyvium` (46-bit KAT verified).
  - **Trivium:** C. De Cannière, B. Preneel, *"Trivium"*, New Stream Cipher Designs: The eSTREAM Finalists (LNCS 4986, 2008) / ISO/IEC 29192-3 (256-bit zero-key/zero-IV KAT verified against eSTREAM / CLAASP).
  - **LowMC / Picnic3:** M. R. Albrecht, C. Rechberger, T. Schneider, T. Tiessen, M. Zohner, *"Ciphers for MPC and FHE"*, EUROCRYPT 2015 (LNCS 9056, pp. 430–454); NIST PQC Round 3 Picnic3 specification (`Picnic3-L1` `n=129, m=43, r=4` and `Picnic3-L3` `n=192, m=64, r=4` KATs verified).
  - **PRINCEv2:** D. Božilov, M. Eichlseder, M. Knežević, B. Lambić, G. Leander, T. Moos, V. Nikolić, S. Rasoolzadeh, A. R. Shahmirzadi, A. Udovenko, *"PRINCEv2 — More Security for (Almost) No Overhead"*, SAC 2020 (LNCS 12804, pp. 483–511); all 5 official `rub-hgi/princev2` KATs verified.
  - **QARMA-64:** R. Avanzi, *"The QARMA Block Cipher Family"*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2017, Issue 1, pp. 4–44 (ARMv8.3-A Pointer Authentication; official $\sigma_0$ `r=5, 6, 7` KATs verified).
  - **QARMAv2-64-128:** R. Avanzi, S. Banik, O. Dunkelman, M. Eichlseder, S. Ghosh, M. Nageler, F. Regazzoni, *"The QARMAv2 Family of Tweakable Block Ciphers"*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2023, Issue 3, pp. 25–73 (official Appendix G `r=4` and `r=9` KATs verified).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (no third-party packages required):

```bash
sha256sum -c SHA256SUMS
python3 verify_fhe_mpc_circuits.py
```

The verifier independently checks for all 35 `.slp` circuits:
1. Exact `{"AND", "XOR", "XNOR"}` basis compliance (**0 NOT gates**, **0 dead gates**) and exact match with `circuits/index.json` metrics (`inputs`, `outputs`, `total`, `and`, `xor`, `xnor`, `not`, `gd`, `ad`).
2. Exhaustive truth-table verification (`8/8` for LowMC 3-bit S-box; `16/16` for all 13 4-bit S-box circuits).
3. All official published Known Answer Tests (KATs) across all six cipher families.
4. **128 independent random test vectors** per full-cipher circuit via bit-sliced standard-library evaluation.
5. **Fail-closed last-gate mutation control** on every circuit (confirming that flipping the final gate triggers a verification failure).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T05:58:45Z`
- **Strongest Prior Published Record Checked:** There are no published gate-level {AND,XOR,XNOR} netlists with exact metrics for Kreyvium, Trivium, LowMC Picnic3, PRINCEv2, QARMA-64 or QARMAv2-64. They are not in usnistgov/Circuits or the Bristol Fashion catalog, and my searches did not find them on ePrint or in ToSC/TCHES. The closest prior work is not a netlist. (1) Bilgin et al., ToSC 2020 (doi 10.46586/TOSC.V2020.I1.144-184), together with Stoffelen (FSE 2016) and Goudarzi–Rivain (ePrint 2016/557), classify the multiplicative complexity and AND-depth of 4-bit S-boxes. They are consistent with MC=5 and with the 5/6-AND S-box results here, and the README cites them; the released S-box circuits attain those minima rather than beating them. (2) Canteaut et al. (FSE 2016) give Kreyvium's public-IV multiplicative depth as 12, and the README explicitly distinguishes its secret-IV AD=13 from that. (3) Kales et al. (ePrint 2017/1148) and Dinur et al. (EUROCRYPT 2019) optimize LowMC's linear layer at the algorithm level but give no comparable gate-level netlist counts; both are cited.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits (NIST Circuit Complexity repo; https://csrc.nist.gov/projects/circuit-complexity)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion catalog)
  - https://doi.org/10.46586/TOSC.V2020.I1.144-184 (Bilgin et al., Low AND Depth and Efficient Inverses, ToSC 2020)
  - https://eprint.iacr.org/2016/557 (Goudarzi-Rivain, multiplicative complexity of S-boxes)
  - https://eprint.iacr.org/2017/1148 (Kales et al., Improvements to the Linear Operations of LowMC)
  - https://eprint.iacr.org/2018/772 (Dinur et al., Linear Equivalence ... LowMC)
  - https://eprint.iacr.org/2023/980 (Balenbois-Orfila-Smart, Trivial Transciphering with Trivium and TFHE)
  - https://iacr.org/archive/fse2016/97830297/97830297.pdf (Canteaut et al., Kreyvium FSE 2016)
<!-- VERIFYHASH_PRIOR_ART_END -->
