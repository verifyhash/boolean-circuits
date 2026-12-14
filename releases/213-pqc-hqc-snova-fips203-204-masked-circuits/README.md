# Pure-{AND, XOR} Masked Boolean Circuits for NIST-Selected KEM HQC, NIST Round-2 SNOVA, and FIPS 203/204 Gadgets

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25193973.svg)](https://doi.org/10.5281/zenodo.25193973)

This release provides **53** verified pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates) targeting side-channel masked implementations (ISW/HPC/PINI/MPC) across three post-quantum cryptographic families whose standalone gadgets are absent from `usnistgov/Circuits` (`master/data/slp`, noting that `usnistgov/Circuits` holds affine-equivalent `0x11B` AES S-box circuits at 28 AND / AD=4 and 35 AND / AD=3, cited below):

1. **NIST-Selected KEM HQC** (NIST IR 8545, selected March 2025; HQC-128 / HQC-192 / HQC-256): outer Reed-Solomon $\mathbb{F}_{2^8} = \mathbb{F}_2[x]/(x^8+x^4+x^3+x^2+1)$ (`0x11D`) inversion (**28 AND at AD=4** and **35 AND at AD=3**, matching the `(AND, AD)` metrics of the affine-equivalent `0x11B` AES S-box circuits in `usnistgov/Circuits` under linear field isomorphism) and multiplication (24 AND at AD=1), inner $\mathrm{RM}(1,7)$ soft-decision Fast Hadamard Transform signed-magnitude (`abs`) and `find_peaks` compare-and-select tournament nodes, and constant-time threshold comparators ($x \ge n$).
2. **NIST PQC Additional Signatures Round-2 SNOVA** ($\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4+x+1)$): joint masked Gaussian-elimination pivot inversion + nonzero indicator $x \mapsto (x^{-1}, [x \ne 0])$ (6 AND at AD=3 and 7 AND at AD=2), explicit AD=1 matrix-ring multiplications $M_{\ell \times \ell}(\mathbb{F}_{16})$ for $\ell \in \{2, 3, 4, 5\}$ realizing the published tensor-product bounds $9R_\ell$, and $M_{4 \times 4}(\mathbb{F}_{16})$ matrix squaring $C = A^2$ (378 AND at AD=1).
3. **NIST FIPS 203 (ML-KEM) & FIPS 204 (ML-DSA) Gadgets**: `Compress_10`, `Compress_11`, `Decompress_4/5/10/11`, modular subtraction $(x - r) \bmod 3329$ (the unmasked core function used inside 2-share Boolean-to-Arithmetic conversion), full ML-DSA-44 `Decompose` ($\gamma_2 = 95232$), `MakeHint` ($\gamma_2 \in \{95232, 261888\}$), and `UseHint` ($\gamma_2 \in \{95232, 261888\}$).

Every circuit satisfies $f(0) = 0$ identically and is expressed strictly in the `{AND, XOR}` basis so every linear gate executes share-by-share with zero randomness in higher-order Boolean masking.

---

## Prior-Art Context & Summary Tables

### 1. NIST-Selected KEM HQC (`0x11D` Reed-Solomon, `RM(1,7)` Decoding, Rejection Sampling)

Prior masking literature on HQC covers masked fixed-weight vector sampling via masked Barrett reduction (Spyropoulos et al., ePrint 2024/1106 [14]), side-channel sensitivity analysis and the first fully masked software HQC implementation at arbitrary masking order (Goy et al., ePrint 2025/1344 [15]), and fully masked HQC hardware including a masked decoder (Buschkowski, Höher, and Güneysu, ePrint 2026/2509 [16]). Those works target full masked software/hardware protocols and report implementation-level cycle/LUT/randomness costs rather than publishing standalone pure-`{AND, XOR}` `.slp` Boolean gate netlists or gate-level `(AND, AD)` circuit counts for these individual sub-gadgets (`rm_abs`, `rm_argmax_node`, `0x11D` field arithmetic, or direct threshold comparators); likewise, standalone HQC gadgets are absent from `usnistgov/Circuits` (`master/data/slp`).

| Gadget | Published Prior Art / Standard Reference | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- |
| `hqc_gf256_inv` (`0x11D`) | `usnistgov/Circuits` (`data/slp/aes`, `0x11B` AES S-box, affine-equivalent): **28 AND** (AD=4, 134g, `aes-sbox-a28-ad4-g134-gd20`) and **35 AND** (AD=3, 139g, `aes-sbox-a35-ad3-g139-gd27`); classical Boyar–Peralta baselines: 32 AND (AD=6, SEA 2010) and 34 AND (AD=4, SEC 2012); masked HQC systems [15, 16] | **28 AND** (AD=4, 188g) / **35 AND** (**AD=3**, 200g) | **Ties** `usnistgov/Circuits` on `(AND, AD)` for `0x11D` in pure `{AND, XOR}` (more total XOR gates due to field-isomorphism conjugation) |
| `hqc_gf256_mul` (`0x11D`) | Barbulescu et al. (WAIFI 2012, ePrint 2012/110): **24-mul** bilinear upper bound for $\mathbb{F}_{2^8}$ (AD=1); `usnistgov/Circuits` `gf256-84310-mult.slp` (`0x11B`): **48 AND** (AD=1); masked HQC systems [15, 16] | **24 AND**, AD=1 (135g, GD=11) | **Ties** 24-mul bilinear bound; **-50.0% AND** vs `usnistgov/Circuits` 48-AND `0x11B` multiplier; explicit pure-`{AND, XOR}` SLP for `0x11D` |
| `hqc_rm_abs9` (HQC-128) | Masked HQC decoders in [15, 16] (no standalone `.slp` or Boolean AND-gadget count published; absent from `usnistgov/Circuits`) | **7 AND** (AD=7, 28g) / 12 AND (**AD=3**, 43g) | Domain-tightened 9-bit signed magnitude |
| `hqc_rm_abs10` (HQC-192/256) | Masked HQC decoders in [15, 16] (no standalone `.slp` or Boolean AND-gadget count published; absent from `usnistgov/Circuits`) | **8 AND** (AD=8, 32g) / 12 AND (**AD=4**, 44g) | Domain-tightened 10-bit signed magnitude |
| `hqc_rm_argmax_node` (16b) | Masked HQC decoders in [15, 16] (no standalone `.slp` or Boolean AND-gadget count published; absent from `usnistgov/Circuits`) | **24 AND** (AD=9, 71g) / 35 AND (**AD=5**, 97g) | 8b strict compare (`|b| > |a|`) + 16b MUX |
| `hqc_rej_ge17669` (HQC-128) | Masked HQC vector sampling in [14, 15] (no standalone `.slp` or Boolean AND-gadget count for direct $x \ge n$; absent from `usnistgov/Circuits`) | **14 AND** (AD=9, 34g) / 18 AND (**AD=4**, 46g) | 15-bit constant threshold comparator ($x \ge 17669$) |
| `hqc_rej_ge35851` (HQC-192) | Masked HQC vector sampling in [14, 15] (no standalone `.slp` or Boolean AND-gadget count for direct $x \ge n$; absent from `usnistgov/Circuits`) | **15 AND** (AD=7, 35g) / 19 AND (**AD=4**, 49g) | 16-bit constant threshold comparator ($x \ge 35851$) |
| `hqc_rej_ge57637` (HQC-256) | Masked HQC vector sampling in [14, 15] (no standalone `.slp` or Boolean AND-gadget count for direct $x \ge n$; absent from `usnistgov/Circuits`) | **15 AND** (AD=8, 33g) / 19 AND (**AD=4**, 43g) | 16-bit constant threshold comparator ($x \ge 57637$) |

### 2. NIST Round-2 SNOVA ($\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4+x+1)$)

| Gadget | Published Prior Art (Bilinear / Circuit Bound) | This Work (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- |
| `snova_gf16_inv_nz` | Self-constructed baseline composition (Boyar–Peralta 5-AND $\mathbb{F}_{16}$ `inv` + 3-AND `nz` OR-tree): **8 AND** (AD=3); no published joint SLP | **6 AND** (AD=3, 34g) / **7 AND** (**AD=2**, 31g, GD=6) | **-25.0%** AND vs separate-gadget composition at AD=3; joint pivot at AD=2 with 7 AND |
| `snova_mat2x2_gf16_mul` | Strassen $\otimes \mathbb{F}_{16}$ ($7 \times 9$): **63 AND** (AD=1) | **63 AND**, AD=1 (317g, GD=9) | **Ties** $7 \times 9 = 63$ bound; explicit pure-`{AND, XOR}` SLP |
| `snova_mat3x3_gf16_mul` | Laderman $\otimes \mathbb{F}_{16}$ ($23 \times 9$): **207 AND** (AD=1) | **207 AND**, AD=1 (1069g, GD=13) | **Ties** $23 \times 9 = 207$ bound; explicit pure-`{AND, XOR}` SLP |
| `snova_mat4x4_gf16_mul` | AlphaTensor $\langle 4,4,4 \rangle_{\mathbb{F}_2} \otimes \mathbb{F}_{16}$ ($47 \times 9$): **423 AND** (AD=1) | **423 AND**, AD=1 (2485g, GD=15) | **Ties** $47 \times 9 = 423$ bound (Fawzi et al., Nature 2022); explicit SLP |
| `snova_mat5x5_gf16_mul` | Moosbauer–Poole $\langle 5,5,5 \rangle_{\mathbb{F}_2} \otimes \mathbb{F}_{16}$ ($93 \times 9$): **837 AND** (AD=1) | **837 AND**, AD=1 (4767g, GD=16) | **Ties** $93 \times 9 = 837$ bound (arXiv:2502.04514); explicit SLP |
| `snova_mat4x4_gf16_sq` | General $M_{4\times 4}(\mathbb{F}_{16})$ multiply ($47 \times 9$): **423 AND** (AD=1) | **378 AND**, AD=1 (1048g, GD=9) | **-10.6%** AND vs general 423-AND multiply ($42 \times 9 = 378$) |

### 3. NIST FIPS 203 (ML-KEM) & FIPS 204 (ML-DSA) Gadgets

Prior masking papers cover bitsliced masked Kyber compression (Bos et al., TCHES 2021, ePrint 2021/483), bitsliced A2B/B2A conversions (Bronchain–Cassiers, TCHES 2022, ePrint 2022/158), and masked Dilithium `Decompose` / B2A mod $q$ (Azouaoui et al., TCHES 2023, ePrint 2022/1406; Coron et al., TCHES 2023, ePrint 2023/896), but do not publish standalone pure-`{AND, XOR}` `.slp` gate-level circuits for these functions, and none appear in `usnistgov/Circuits`. The table below summarizes the exact Pareto points provided in this release:

| Gadget | Domain / Function | This Work: Min-AND (`{AND, XOR}`) | This Work: Min-AD (`{AND, XOR}`) | Relevant Masking Literature |
| :--- | :--- | :--- | :--- | :--- |
| `mlkem_compress10` | $x \in [0, 3328] \mapsto \lfloor (2^{10} x + 1664)/3329 \rfloor \bmod 2^{10}$ | **80 AND**, AD=27 (327g, GD=104) | **186 AND**, **AD=9** (598g, GD=30) | Bos et al. [6] |
| `mlkem_compress11` | $x \in [0, 3328] \mapsto \lfloor (2^{11} x + 1664)/3329 \rfloor \bmod 2^{11}$ | **80 AND**, AD=27 (328g, GD=104) | **187 AND**, **AD=9** (603g, GD=30) | Bos et al. [6] |
| `mlkem_decompress4` | $y \in [0, 15] \mapsto \lfloor (3329 y + 8)/16 \rfloor$ (9 non-zero bits) | **8 AND**, AD=5 (28g, GD=12) | **15 AND**, **AD=4** (34g, GD=9) | FIPS 203 [2] |
| `mlkem_decompress5` | $y \in [0, 31] \mapsto \lfloor (3329 y + 16)/32 \rfloor$ (10 non-zero bits) | **10 AND**, AD=6 (38g, GD=15) | **22 AND**, **AD=4** (50g, GD=10) | FIPS 203 [2] |
| `mlkem_decompress10` | $y \in [0, 1023] \mapsto \lfloor (3329 y + 512)/1024 \rfloor$ | **24 AND**, AD=13 (103g, GD=36) | **55 AND**, **AD=5** (133g, GD=12) | FIPS 203 [2] |
| `mlkem_decompress11` | $y \in [0, 2047] \mapsto \lfloor (3329 y + 1024)/2048 \rfloor$ | **25 AND**, AD=14 (112g, GD=40) | **49 AND**, **AD=8** (133g, GD=19) | FIPS 203 [2] |
| `mlkem_secb2a_submod3329` | $(x, r) \in [0, 3328]^2 \mapsto (x - r) \bmod 3329$ | **23 AND**, AD=23 (110g, GD=73) | **82 AND**, **AD=6** (286g, GD=23) | Bronchain–Cassiers [7] |
| `mldsa_decompose44` | $r \in [0, q-1] \mapsto (r_1, r_0)$ for $\gamma_2 = 95232$ | **95 AND**, AD=37 (346g, GD=104) | **190 AND**, **AD=18** (621g, GD=57) | Azouaoui et al. [8]; Coron et al. [9] |
| `mldsa_makehint44` | $(a_0, a_1) \mapsto \mathrm{MakeHint}(a_0, a_1)$ ($\gamma_2 = 95232$) | **39 AND**, **AD=7** (112g, GD=20) | **39 AND**, **AD=7** (112g, GD=20) | FIPS 204 [3] |
| `mldsa_makehint65` | $(a_0, a_1) \mapsto \mathrm{MakeHint}(a_0, a_1)$ ($\gamma_2 = 261888$) | **33 AND**, **AD=6** (90g, GD=17) | **33 AND**, **AD=6** (90g, GD=17) | FIPS 204 [3] |
| `mldsa_usehint65` | $(r, h) \mapsto \mathrm{UseHint}(h, r)$ ($\gamma_2 = 261888$) | **46 AND**, AD=26 (132g, GD=67) | **80 AND**, **AD=15** (182g, GD=38) | FIPS 204 [3]; Coron et al. [9] |
| `mldsa_usehint44` | $(r, h) \mapsto \mathrm{UseHint}(h, r)$ ($\gamma_2 = 95232$) | **104 AND**, AD=41 (361g, GD=122) | **202 AND**, **AD=26** (617g, GD=71) | FIPS 204 [3]; Coron et al. [9] |

---

## Algebraic Structure & Invariants

- **HQC $\mathbb{F}_{2^8}$ (`0x11D`) Inversion (28 AND @ AD=4, 35 AND @ AD=3)**: Conjugates the affine-equivalent 28-AND (AD=4) and 35-AND (AD=3) `0x11B` AES S-box inversion cores from `usnistgov/Circuits` (`data/slp/aes`) [13] via an explicit field isomorphism $M \in \mathrm{GL}_8(\mathbb{F}_2)$ mapping $\mathbb{F}_2[x]/(0\mathrm{x}11\mathrm{D}) \xrightarrow{\sim} \mathbb{F}_2[x]/(0\mathrm{x}11\mathrm{B})$, with the zero-input polarity invariant ($0^{-1} = 0$) eliminating all NOT and XNOR gates without adding any AND gate. These circuits tie the `usnistgov/Circuits` `(AND, AD)` metrics directly in the HQC `0x11D` basis in pure `{AND, XOR}` (at higher total XOR gate counts than the native `0x11B` S-box files).
- **HQC $\mathbb{F}_{2^8}$ (`0x11D`) Multiplication (24 AND, AD=1)**: Realizes $\mathbb{F}_{2^8} \cong \mathbb{F}_4[y]/(Q_4(y))$ via Chinese Remainder Theorem over the 5 rational points $\mathbb{P}^1(\mathbb{F}_4) = \{0, 1, \omega, \omega^2, \infty\}$ and the irreducible quadratic $y^2 + y + \omega$, requiring $5 + 3 = 8$ multiplications in $\mathbb{F}_4$ ($8 \times 3 = 24$ AND gates, matching the 24-multiplication bilinear upper bound of Barbulescu et al. [11]).
- **HQC `RM(1,7)` `find_peaks` & Rejection Comparators**: Exact domain-tightened 9-bit/10-bit $|x| = (x \oplus s) + s$ prefix chains (excluding the most-negative two's-complement value $-256$ / $-512$, matching the $\mathrm{RM}(1,7)$ FHT output range; note that certain outputs in `abs9`/`abs10` and `Decompress_4`/`5` are direct pass-through input wires); 8-bit disjoint-XOR parallel-prefix comparison achieving $\mathrm{AD} = 4$ for strict magnitude comparison ($|b| > |a|$); and bit-level disjoint-operator prefix trees achieving $\mathrm{AD} = 4$ on direct 15/16-bit threshold comparisons $x \ge n$ for the three HQC code lengths $n \in \{17669, 35851, 57637\}$ (applicable to direct $x \ge n$ rejection checks, as distinct from PQClean's 24-bit multiply-shift fixed-weight sampler). Note on tie-breaking for `hqc_rm_argmax_node`: the circuit selects operand $B$ if and only if $|b| > |a|$ strictly, retaining operand $A$ on ties ($|b| = |a|$); this matches PQClean `find_peaks` earlier-index tie-breaking whenever operand $A$ carries the earlier index in the tournament tree.
- **SNOVA Matrix-Ring Arithmetic & Masked Gaussian Elimination**: Tensor product of $\mathbb{F}_2$ matrix multiplication algorithms of ranks $R \in \{7, 23, 47, 93\}$ ($\ell = 2, 3, 4, 5$) with the rank-9 tower multiplier for $\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4+x+1)$ yields explicit AD=1 SLPs with $9R \in \{63, 207, 423, 837\}$ AND gates. For $M_{4\times 4}(\mathbb{F}_{16})$ squaring $A^2$, Frobenius linearity ($a_{ii}^2$ uses 0 ANDs), off-diagonal grouping $a_{ik}(a_{ii} + a_{kk})$, and symmetric pair sharing $a_{ij}a_{ji}$ reduce the count to $42 \times 9 = 378$ AND gates. For the joint Gaussian-elimination pivot gadget $x \mapsto (x^{-1}, [x \ne 0])$, sharing intermediate quadratic terms between the inverse and nonzero indicator yields **6 AND @ AD=3** and **7 AND @ AD=2** (vs 8 AND @ AD=3 for a separate 5-AND inversion plus 3-AND OR-tree composition).
- **ML-KEM `Compress_10/11`, `Decompress_d`, and Modular Subtraction $(x - r) \bmod 3329$**: Factored Barrett constant $161271 = 5(2^{15} - 2^9) - 9$ collapses 6 signed digits into 4 operands for both $d=10$ ($S=19, B=262016$) and $d=11$ ($S=18, B=130944$). For `Decompress_d`, $3329 = 13 \cdot 256 + 1$ yields zero carry across bits $0..7$, allowing non-overlapping bit-packing of $(y \gg 8)$ into unused low bit positions of $(y \ll 2)$ and $(y \ll 3)$. All parallel-prefix adders exploit the disjointness invariant $g_{\mathrm{hi}} \land p_{\mathrm{hi}} = 0 \implies g_{\mathrm{hi}} \lor (p_{\mathrm{hi}} \land g_{\mathrm{lo}}) = g_{\mathrm{hi}} \oplus (p_{\mathrm{hi}} \land g_{\mathrm{lo}})$. The `mlkem_secb2a_submod3329` circuits evaluate the unmasked 24-input Boolean function $(x - r) \bmod 3329$ used as the core modular subtraction inside 2-share Boolean-to-Arithmetic conversion.
- **ML-DSA `Decompose44`, `MakeHint`, and `UseHint`**: Using $44 \cdot 190464 = q - 1$, $190464 = 93 \cdot 2^{11}$, and $-93 \equiv 35 = 2^5 + 2^1 + 2^0 \pmod{128}$, the low-bits component of `Decompose44` reduces to $r_0[0..10] = r[0..10] - \mathrm{wrap}$ and $r_0[11..17] = (r[11..17] + 35 r_{1,\mathrm{raw}} - \mathrm{borrow}_{11}) \bmod 128$. `MakeHint` implements the PQClean `make_hint(a0, a1)` predicate (corresponding to FIPS 204 Algorithm 39 `MakeHint` applied to the decomposed components $(a_0, a_1)$), folding signed comparisons via $\mathrm{mag} = a_0 \oplus s$ and the trailing zeros of $\gamma_2 \in \{93 \cdot 2^{10}, 1023 \cdot 2^8\}$. `UseHint` computes only the sign $[r_0 > 0]$ without materializing the full signed low-bits vector.

---

## Complete Circuit Inventory

| Circuit ID | Family | In | Out | AND | XOR | Total | AD | GD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hqc_gf256_mul_a24_ad1_g135_gd11` | HQC | 16 | 8 | **24** | 111 | 135 | **1** | 11 |
| `hqc_gf256_inv_a28_ad4_g188_gd30` | HQC | 8 | 8 | **28** | 160 | 188 | **4** | 30 |
| `hqc_gf256_inv_a35_ad3_g200_gd22` | HQC | 8 | 8 | **35** | 165 | 200 | **3** | 22 |
| `hqc_rm_abs9_a7_ad7_g28_gd16` | HQC | 9 | 8 | **7** | 21 | 28 | **7** | 16 |
| `hqc_rm_abs9_a11_ad4_g40_gd11` | HQC | 9 | 8 | **11** | 29 | 40 | **4** | 11 |
| `hqc_rm_abs9_a12_ad3_g43_gd10` | HQC | 9 | 8 | **12** | 31 | 43 | **3** | 10 |
| `hqc_rm_abs10_a8_ad8_g32_gd18` | HQC | 10 | 9 | **8** | 24 | 32 | **8** | 18 |
| `hqc_rm_abs10_a12_ad4_g44_gd12` | HQC | 10 | 9 | **12** | 32 | 44 | **4** | 12 |
| `hqc_rm_argmax_node_a24_ad9_g71_gd25` | HQC | 32 | 16 | **24** | 47 | 71 | **9** | 25 |
| `hqc_rm_argmax_node_a35_ad5_g97_gd13` | HQC | 32 | 16 | **35** | 62 | 97 | **5** | 13 |
| `hqc_rej_ge17669_a14_ad9_g34_gd21` | HQC | 15 | 1 | **14** | 20 | 34 | **9** | 21 |
| `hqc_rej_ge17669_a15_ad7_g35_gd16` | HQC | 15 | 1 | **15** | 20 | 35 | **7** | 16 |
| `hqc_rej_ge17669_a18_ad4_g46_gd11` | HQC | 15 | 1 | **18** | 28 | 46 | **4** | 11 |
| `hqc_rej_ge35851_a15_ad7_g35_gd17` | HQC | 16 | 1 | **15** | 20 | 35 | **7** | 17 |
| `hqc_rej_ge35851_a16_ad6_g36_gd15` | HQC | 16 | 1 | **16** | 20 | 36 | **6** | 15 |
| `hqc_rej_ge35851_a19_ad4_g49_gd11` | HQC | 16 | 1 | **19** | 30 | 49 | **4** | 11 |
| `hqc_rej_ge57637_a15_ad8_g33_gd16` | HQC | 16 | 1 | **15** | 18 | 33 | **8** | 16 |
| `hqc_rej_ge57637_a16_ad6_g34_gd12` | HQC | 16 | 1 | **16** | 18 | 34 | **6** | 12 |
| `hqc_rej_ge57637_a19_ad4_g43_gd9` | HQC | 16 | 1 | **19** | 24 | 43 | **4** | 9 |
| `snova_gf16_inv_nz_a6_ad3_g34_gd10` | SNOVA | 4 | 5 | **6** | 28 | 34 | **3** | 10 |
| `snova_gf16_inv_nz_a7_ad2_g31_gd6` | SNOVA | 4 | 5 | **7** | 24 | 31 | **2** | 6 |
| `snova_mat2x2_gf16_mul_a63_ad1_g317_gd9` | SNOVA | 32 | 16 | **63** | 254 | 317 | **1** | 9 |
| `snova_mat3x3_gf16_mul_a207_ad1_g1069_gd13` | SNOVA | 72 | 36 | **207** | 862 | 1069 | **1** | 13 |
| `snova_mat4x4_gf16_mul_a423_ad1_g2485_gd15` | SNOVA | 128 | 64 | **423** | 2062 | 2485 | **1** | 15 |
| `snova_mat5x5_gf16_mul_a837_ad1_g4767_gd16` | SNOVA | 200 | 100 | **837** | 3930 | 4767 | **1** | 16 |
| `snova_mat4x4_gf16_sq_a378_ad1_g1048_gd9` | SNOVA | 64 | 64 | **378** | 670 | 1048 | **1** | 9 |
| `mlkem_compress10_a80_ad27_g327_gd104` | FIPS203_MLKEM | 12 | 10 | **80** | 247 | 327 | **27** | 104 |
| `mlkem_compress10_a167_ad10_g557_gd34` | FIPS203_MLKEM | 12 | 10 | **167** | 390 | 557 | **10** | 34 |
| `mlkem_compress10_a186_ad9_g598_gd30` | FIPS203_MLKEM | 12 | 10 | **186** | 412 | 598 | **9** | 30 |
| `mlkem_compress11_a80_ad27_g328_gd104` | FIPS203_MLKEM | 12 | 11 | **80** | 248 | 328 | **27** | 104 |
| `mlkem_compress11_a167_ad10_g559_gd34` | FIPS203_MLKEM | 12 | 11 | **167** | 392 | 559 | **10** | 34 |
| `mlkem_compress11_a187_ad9_g603_gd30` | FIPS203_MLKEM | 12 | 11 | **187** | 416 | 603 | **9** | 30 |
| `mlkem_decompress4_a8_ad5_g28_gd12` | FIPS203_MLKEM | 4 | 9 | **8** | 20 | 28 | **5** | 12 |
| `mlkem_decompress4_a15_ad4_g34_gd9` | FIPS203_MLKEM | 4 | 9 | **15** | 19 | 34 | **4** | 9 |
| `mlkem_decompress5_a10_ad6_g38_gd15` | FIPS203_MLKEM | 5 | 10 | **10** | 28 | 38 | **6** | 15 |
| `mlkem_decompress5_a22_ad4_g50_gd10` | FIPS203_MLKEM | 5 | 10 | **22** | 28 | 50 | **4** | 10 |
| `mlkem_decompress10_a24_ad13_g103_gd36` | FIPS203_MLKEM | 10 | 12 | **24** | 79 | 103 | **13** | 36 |
| `mlkem_decompress10_a49_ad6_g124_gd14` | FIPS203_MLKEM | 10 | 12 | **49** | 75 | 124 | **6** | 14 |
| `mlkem_decompress10_a55_ad5_g133_gd12` | FIPS203_MLKEM | 10 | 12 | **55** | 78 | 133 | **5** | 12 |
| `mlkem_decompress11_a25_ad14_g112_gd40` | FIPS203_MLKEM | 11 | 12 | **25** | 87 | 112 | **14** | 40 |
| `mlkem_decompress11_a45_ad9_g127_gd20` | FIPS203_MLKEM | 11 | 12 | **45** | 82 | 127 | **9** | 20 |
| `mlkem_decompress11_a49_ad8_g133_gd19` | FIPS203_MLKEM | 11 | 12 | **49** | 84 | 133 | **8** | 19 |
| `mlkem_secb2a_submod3329_a23_ad23_g110_gd73` | FIPS203_MLKEM | 24 | 12 | **23** | 87 | 110 | **23** | 73 |
| `mlkem_secb2a_submod3329_a74_ad7_g264_gd27` | FIPS203_MLKEM | 24 | 12 | **74** | 190 | 264 | **7** | 27 |
| `mlkem_secb2a_submod3329_a82_ad6_g286_gd23` | FIPS203_MLKEM | 24 | 12 | **82** | 204 | 286 | **6** | 23 |
| `mldsa_decompose44_a95_ad37_g346_gd104` | FIPS204_MLDSA | 23 | 24 | **95** | 251 | 346 | **37** | 104 |
| `mldsa_decompose44_a190_ad18_g621_gd57` | FIPS204_MLDSA | 23 | 24 | **190** | 431 | 621 | **18** | 57 |
| `mldsa_makehint44_a39_ad7_g112_gd20` | FIPS204_MLDSA | 30 | 1 | **39** | 73 | 112 | **7** | 20 |
| `mldsa_makehint65_a33_ad6_g90_gd17` | FIPS204_MLDSA | 28 | 1 | **33** | 57 | 90 | **6** | 17 |
| `mldsa_usehint65_a46_ad26_g132_gd67` | FIPS204_MLDSA | 24 | 4 | **46** | 86 | 132 | **26** | 67 |
| `mldsa_usehint65_a80_ad15_g182_gd38` | FIPS204_MLDSA | 24 | 4 | **80** | 102 | 182 | **15** | 38 |
| `mldsa_usehint44_a104_ad41_g361_gd122` | FIPS204_MLDSA | 24 | 6 | **104** | 257 | 361 | **41** | 122 |
| `mldsa_usehint44_a202_ad26_g617_gd71` | FIPS204_MLDSA | 24 | 6 | **202** | 415 | 617 | **26** | 71 |

---

## Verification

Run the standalone zero-dependency Python verifier:

```bash
python3 verify_pqc_hqc_snova_fips.py
```

The verifier independently checks all 53 `.slp` files for:
- Strict `{AND, XOR}` basis (`0 NOT`, `0 XNOR`, `0` constants, `0` dead gates, `0` unused inputs), topological SSA order, and exact metric agreement with `.slp` headers and `circuits/index.json`.
- **100% exhaustive evaluation** on all HQC circuits, SNOVA $\mathbb{F}_{16}$ pivot circuits, ML-KEM `Compress_10/11`, and ML-KEM `Decompress_4/5/10/11`.
- **Complete weight-$\le 2$ degree-2 algebraic proofs** (covering all Hamming weight 0, 1, and 2 input vectors, including $A \cdot A$, $B \cdot B$, and $A \cdot B$ pairs) proving exactness over all $2^{8\ell^2}$ inputs for every AD=1 SNOVA matrix multiplier ($\ell = 2, 3, 4, 5$) and all $2^{64}$ inputs for $M_{4\times 4}(\mathbb{F}_{16})$ squaring, plus 256 random full-matrix tests.
- **Boundary KATs + 4,096 random vectors** for wide-domain FIPS 203/204 gadgets (`mlkem_secb2a_submod3329`, `mldsa_decompose44`, `mldsa_makehint44/65`, `mldsa_usehint44/65`).
- **Fail-closed last-gate mutation control** on every circuit.

---

## References

1. NIST IR 8545, *Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process* (HQC selection, March 2025), and PQClean `hqc-128/clean` (`parameters.h`, `gf.c`, `reed_muller.c`).
2. NIST FIPS 203, *Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)*, August 2024.
3. NIST FIPS 204, *Module-Lattice-Based Digital Signature Standard (ML-DSA)*, August 2024, and PQClean `ml-dsa-44/clean/rounding.c`.
4. L.-C. Wang, Y.-H. Chou, Y.-L. Pan, et al., *SNOVA: Simple Noncommutative Unbalanced Oil and Vinegar* (NIST Additional Digital Signature Schemes Round 2 Specification, 2025).
5. Q. Norga, S. Kundu, U. K. Ojha, A. Ganguly, A. Karmakar, and I. Verbauwhede, *Masking Gaussian Elimination at Arbitrary Order, with Application to Multivariate- and Code-Based PQC*, IACR Cryptology ePrint Archive, Paper 2024/1777.
6. J. W. Bos, M. Gourjon, J. Renes, T. Schneider, and C. van Vredendaal, *Masking Kyber: First- and Higher-Order Implementations*, IACR TCHES 2021(4), ePrint 2021/483.
7. O. Bronchain and G. Cassiers, *Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit: with Application to Lattice-Based KEMs*, IACR TCHES 2022(4), ePrint 2022/158.
8. M. Azouaoui, O. Bronchain, G. Cassiers, C. Hoffmann, Y. Kuzovkova, J. Renes, M. Schönauer, T. Schneider, F.-X. Standaert, and C. van Vredendaal, *Protecting Dilithium against Leakage: Revisited Sensitivity Analysis and Improved Implementations*, IACR TCHES 2023(4), pp. 58–79, ePrint 2022/1406.
9. J.-S. Coron, F. Gérard, M. Trannoy, and R. Zeitoun, *Improved Gadgets for the High-Order Masking of Dilithium*, IACR TCHES 2023(4), ePrint 2023/896.
10. J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, ePrint 2009/191 (32-AND, AD=6 AES S-box); and *A Small Depth-16 Circuit for the AES S-Box*, SEC 2012, ePrint 2011/332 (34-AND, AD=4 AES S-box).
11. R. Barbulescu, J. Detrey, N. Estibals, and P. Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, ePrint 2012/110 (24-multiplication bilinear upper bound for $\mathbb{F}_{2^8}$).
12. A. Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*, Nature 610 (2022) (rank-47 $\langle 4,4,4 \rangle_{\mathbb{F}_2}$); and J. Moosbauer and A. Poole, ISSAC 2025, arXiv:2502.04514 (rank-93 $\langle 5,5,5 \rangle_{\mathbb{F}_2}$).
13. NIST Circuit Complexity Project (`usnistgov/Circuits`, `master/data/slp`): `aes/aes-sbox-a28-ad4-g134-gd20` (28 AND, AD=4), `aes/aes-sbox-a35-ad3-g139-gd27` (35 AND, AD=3), and `gf256-84310-mult.slp` (48 AND, AD=1 for `0x11B`); standalone HQC `0x11D`, SNOVA, and FIPS 203/204 masked gadgets are absent from `master/data/slp`.
14. M. Spyropoulos, D. Vigilant, F. Perion, R. Pacalet, and L. Sauvage, *Masked Vector Sampling for HQC*, IACR Cryptology ePrint Archive, Paper 2024/1106 (https://eprint.iacr.org/2024/1106).
15. G. Goy, M. Spyropoulos, N. Aragon, P. Gaborit, R. Pacalet, F. Perion, L. Sauvage, and D. Vigilant, *Side-Channel Sensitivity Analysis on HQC: Towards a Fully Masked Implementation*, IACR Cryptology ePrint Archive, Paper 2025/1344 (https://eprint.iacr.org/2025/1344).
16. F. Buschkowski, N. Höher, and T. Güneysu, *Sparse Secrets, Dense Problems: Efficiently Masking HQC in Hardware*, IACR Cryptology ePrint Archive, Paper 2026/2509 (https://eprint.iacr.org/2026/2509).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T13:18:43Z`
- **Strongest Prior Published Record Checked:** The strongest directly comparable prior art is usnistgov/Circuits data/slp/aes/aes-sbox. Its 0x11B AES S-box circuits are affine-equivalent to GF(2^8) inversion: aes-sbox-a28-ad4-g134-gd20 (28 AND, AD=4; other 28-AND/AD=4 files go as low as 131 gates) and aes-sbox-a35-ad3-g139-gd27 (35 AND, AD=3). The bundle's 0x11D inversions tie these on (AND, AD) at more total gates (188 and 200), and the README states this openly as a tie. For GF(2^8) multiplication, the published comparator is usnistgov gf256-84310-mult.slp at 48 AND, and the 24-multiplication bilinear bound is credited to Barbulescu et al. (WAIFI 2012). The bundle ties the 24 bound and halves the 48-AND netlist. The SNOVA M_l(GF16) multipliers tie the 9R tensor-product bounds (Strassen 7, Laderman 23, AlphaTensor 47, Moosbauer–Poole 93), and the README says so. I found no published standalone gate-level AND/XOR netlists or exact AND/AD counts for: the HQC RM abs/argmax nodes, the HQC threshold comparators, the SNOVA joint inv+nz pivot, M4(GF16) squaring, ML-KEM Compress/Decompress/submod3329, or ML-DSA Decompose/MakeHint/UseHint. The masking papers that exist (Bos et al. 2021/483, Bronchain–Cassiers 2022/158, Azouaoui et al. 2022/1406, Coron et al. 2023/896, Goy et al. 2025/1344, Norga et al. 2024/1777) report implementation-level costs only, and the README cites them.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits/tree/master/data/slp/aes/aes-sbox (confirmed aes-sbox-a28-ad4-g134-gd20-xx106-41.circ.txt and aes-sbox-a35-ad3-g139-gd27-xx104-38.circ.txt exist; there are also 28-AND/AD4 files at 131 gates)
  - https://github.com/usnistgov/Circuits/tree/master/data/slp/gf (gf256-84310-mult.slp: 48 AND for 0x11B; no 0x11D, HQC, SNOVA, ML-KEM or ML-DSA files)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (2026 AES S-box entries at A28/AD4 and A35/AD3; the 2026 A<=27 target is listed as a goal, and no listed circuit reaches it)
  - https://eprint.iacr.org/2025/1344 (Goy et al., fully masked HQC, software level)
  - https://eprint.iacr.org/2026/071 (HQC RM side-channel, no gadget netlists)
  - https://eprint.iacr.org/2021/483 (Bos et al., masked Kyber compression)
  - https://eprint.iacr.org/2023/1340 (Ozeren-Yayla, masked Kyber compression)
  - https://eprint.iacr.org/2022/158 (Bronchain-Cassiers bitsliced A2B/B2A)
<!-- VERIFYHASH_PRIOR_ART_END -->
