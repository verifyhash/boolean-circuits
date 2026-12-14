# Pure-{AND, XOR} Masked Boolean Circuits for KPQC Round-2 Finalists (PALOMA, NCC-Sign, MQ-Sign, SOLMAE) and Scloud+

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25213019.svg)](https://doi.org/10.5281/zenodo.25213019)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25206287.svg)](https://doi.org/10.5281/zenodo.25206287)

This release provides **56** verified pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs, `f(0) = 0`) covering **4** Korean Post-Quantum Cryptography (KpqC) Round-2 finalist schemes (**PALOMA**, **NCC-Sign**, **MQ-Sign**, **SOLMAE**) and the unstructured LWE + Barnes–Wall KEM **Scloud+**. None of these five schemes appear in `usnistgov/Circuits` (`master/data/slp`) or the Bristol Fashion MPC Circuit repository (`nigelsmart.github.io/MPC-Circuits/`).

1. **PALOMA ($\mathbb{F}_{2^{13}} = \mathbb{F}_2[x]/(x^{13}+x^7+x^6+x^5+1)$, `0x20E1`)**: Explicit symmetric ($U=V$) **48-AND, AD=1** multiplier matching the Cenk–Özbudak (J. Complexity 2010) bound $\mu_2(13) \le 48$ directly in PALOMA's polynomial basis (508 gates, GD=12), an explicit **35-AND, AD=1** cuber $x \mapsto x^3$, and a **177-AND, AD=4** field inverter $x \mapsto x^{-1}$ (1,714 gates) that saves **15 AND gates (-7.8%)** below $4 \times 48 = 192$ AND via the 35-AND cuber plus two 47-AND Trace-aligned Frobenius self-multiplications ($z \mapsto z^{2^3+1}, z^{2^6+1}$), alongside a **0-AND** pure-XOR Patterson square-root (`22` XORs, GD=3) and **12-AND** constant-time nonzero check.
2. **NCC-Sign (Round-2 trinomial-NTT signature, $Q_1 = 8401537, Q_3 = 8397313, Q_5 = 8404993 = 2^{23}+2^{14}+1$)**: Closed-form zero-multiplier `Decompose` circuits across all three parameter sets (down to **73 AND** for NCC-Sign-5 exploiting $2\gamma_2 = 513 \cdot 2^{10}$), zero-subtraction `Power2Round` (**22 AND** / **AD=8**), Solinas `caddq` (**23 AND** / **AD=5**), `make_hint` (**49 AND, AD=8**), and speculative dual-adder `AddModQ`/`SubModQ` (SecB2A core) reaching **AD=7** on all three 24-bit moduli.
3. **MQ-Sign (Round-2 multivariate signature over tower $\mathbb{F}_4 \subset \mathbb{F}_{16} \subset \mathbb{F}_{256}$)**: Symmetric **24-AND, AD=1** multiplier matching $\mu_2(8) = 24$ (Barbulescu et al., WAIFI 2012) directly in MQ-Sign's `gf16.h` tower basis (**-11.1%** vs 27-AND recursive Karatsuba in `gf16.h`), **34-AND, AD=4** tower-field inverter (**-68.5%** vs 108-AND 4-mul `gf256_inv` in `gf16.h`), shared-$W$ inner products (`dot2` **48 AND**, `dot4` **96 AND**, AD=1), and a shared-$U$ 4-variable oil-and-vinegar quadratic cross-product batch (`ov_quad4`, **144 AND, AD=1**).
4. **SOLMAE (Round-2 NTRU-lattice signature over $q = 12289 = 2^{13}+2^{12}+1$)**: Exact 64-bit discrete Gaussian base sampler `solmae_base_sampler_cdt` across all 13 official 64-bit CDT thresholds (`samplerZ.c`) in **488 AND at AD=9** (934 gates, GD=19) — **-39.5%** below 13 independent 64-bit threshold comparators ($\le 807$ AND, $\sum_i (63 - \mathrm{tz}(\mathrm{CDT}_i))$) via shared leading-ones prefix compression and zero-AND monotone thermometer-to-binary encoding — plus Box–Muller `ctz64` geometric core (**63 AND** (AD=63, 309g) / 321 AND (**AD=6**, 1,083g)), `H()` rejection/mod-12289 (`val >= 61445`), and Solinas-folded `AddMod12289`/`SubMod12289` (**AD=6**) and `MulMod12289`.
5. **Scloud+ (Unstructured LWE + Barnes–Wall $\text{BW}_{32}$ KEM, ePrint 2024/1306)**: Complete 64-bit $\to$ 96-bit 32-dimensional Barnes–Wall $\text{BW}_{32}$ message encoder `scloudplus_bw32_encode` in **175 AND at AD=2** (964 gates, GD=12), exact 4D $\text{BW}_4$ ($= D_4$) bounded-distance decoder `scloudplus_bw4_bdd` (**840 AND, AD=26**), 3-bit/4-bit $q$-rounding (`2`–`5` AND), and exact **1–3 AND** short-noise samplers (`bd2` 1A, `bd4` 3A, `bd6` 2A, `bd12` 3A).

Every circuit satisfies $f(0) = 0$ identically and uses strictly `{AND, XOR}` gates so every linear gate evaluates share-by-share with zero fresh randomness under higher-order Boolean masking (ISW/PINI/HPC) and MPC.

---

## Prior-Art Context & Summary Tables

### 1. PALOMA ($\mathbb{F}_{2^{13}} = \mathbb{F}_2[x]/(x^{13}+x^7+x^6+x^5+1)$, `IRR_POLY = 0x20E1`)

Official PALOMA (`kpqc-cryptocraft/KPQClean/WG0/pke-PALOMA/gf.c`, `gf.h` [1]) implements $\mathbb{F}_{2^{13}}$ multiplication via a 13-step schoolbook shift-and-reduce loop (169 ANDs) or non-maskable RAM lookup tables (`mul6bx6bTab`, `mul6bx7bTab`, `mul7bx7bTab`, `tab4inv`, `tab4sqrt`). Cenk and Özbudak (J. Complexity 2010, Table 1 [6]) proved the bilinear complexity bound $\mu_2(13) \le 48$ over $\mathbb{F}_2$ without publishing explicit gate-level Boolean netlists. Neither `usnistgov/Circuits` (`data/slp/gf` covers only $\mathbb{F}_{2^6}, \mathbb{F}_{2^7}, \mathbb{F}_{2^8}$) nor Bristol Fashion (`nigelsmart.github.io/MPC-Circuits/`) contains PALOMA $\mathbb{F}_{2^{13}}$ circuits.

| Gadget | Function (`pke-PALOMA/gf.h`, `0x20E1`) | Published / Algebraic Reference | This Work (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- | :--- |
| `paloma_gf13_mul` | $(a, b) \mapsto a \cdot b \in \mathbb{F}_{2^{13}}$ | Schoolbook: 169 AND; 2-way Karatsuba: 78 AND; Cenk–Özbudak [6]: $\mu_2(13) \le 48$ | **48 AND**, **AD=1** (508g, GD=12) | Matches $\mu_2(13) \le 48$ explicitly ($U=V$); **-71.6%** vs schoolbook; proven over all $2^{26}$ pairs |
| `paloma_gf13_cube` | $x \mapsto x^3 \in \mathbb{F}_{2^{13}}$ | General $\mu_2(13)$ mul: 48 AND | **35 AND**, **AD=1** (358g, GD=13) | **-27.1%** vs general mul; 4-AND $\mathbb{F}_{16}$ & 7-AND $\mathbb{F}_{32}$ CRT cubers; all 8,192 inputs verified |
| `paloma_gf13_inv` | $x \mapsto x^{-1}$ ($0 \mapsto 0$) | Itoh–Tsujii + $\mu_2(13)$ ($4 \times 48$): 192 AND; Karatsuba ($4 \times 78$): 312 AND | **177 AND**, **AD=4** (1,714g, GD=53) | **-7.8%** (-15 AND) below $4 \times \mu_2(13)=192$; 35A cube + 48A + $2 \times 47$A Trace-aligned steps; all 8,192 verified |
| `paloma_gf13_sqrt` | $x \mapsto x^{2^{12}}$ (Patterson $\sqrt{x}$) | Official `tab4sqrt` lookup table | **0 AND**, **AD=0** (22g, GD=3) | Pure linear XOR map; all 8,192 inputs verified |
| `paloma_gf13_is_nonzero` | $x \mapsto [x \neq 0]$ | 13-bit nonzero check | **12 AND**, **AD=4** (36g, GD=8) | Balanced OR-tree for masked Patterson decoding; all 8,192 verified |

### 2. NCC-Sign (Round-2 Trinomial-NTT Moduli $Q_1 = 8401537, Q_3 = 8397313, Q_5 = 8404993$)

Official Round-2 NCC-Sign (`jsk-NIMS/NCC-MQ-Sign/NCC-Sign/reference_implementation/{params.h, rounding.c, reduce.c}` [2]) uses 24-bit primes $Q_1 = 8401537 = 64 \cdot 131274 + 1$ ($D=12$), $Q_3 = 8397313 = 64 \cdot 131208 + 1$ ($D=12$), and $Q_5 = 8404993 = 2^{23} + 2^{14} + 1 = 32 \cdot 262656 + 1$ ($D=13$). Standalone pure-`{AND, XOR}` Boolean circuits for NCC-Sign are absent from `usnistgov/Circuits`, Bristol Fashion, and prior KPQC masking publications.

| Gadget | Domain / Function (`NCC-Sign/rounding.c`, `reduce.c`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Notes |
| :--- | :--- | :--- | :--- |
| `nccsign_power2round_d12` | NCC-Sign-1/3 ($D=12$): 24b $a \mapsto (12\text{b } a_1, a_{0,\text{sign}})$ | **22 AND** (AD=16, 54g) / 44 AND (**AD=8**, 76g) | Zero-subtraction: $a_0[0..11] = a[0..11]$ pass-through, $a_0[12] = \text{carry}$ |
| `nccsign_power2round_d13` | NCC-Sign-5 ($D=13$): 24b $a \mapsto (11\text{b } a_1, a_{0,\text{sign}})$ | **22 AND** (AD=15, 55g) / 41 AND (**AD=8**, 74g) | Zero-subtraction: $a_0[0..12] = a[0..12]$ pass-through, $a_0[13] = \text{carry}$ |
| `nccsign_decompose_q1` | NCC-Sign-1 ($Q_1=8401537, 2\gamma_2=2^{18}+404$): 24b $\mapsto (5\text{b } a_1, 19\text{b } a_0)$ | **110 AND** (AD=56, 488g) / 424 AND (**AD=30**, 1,285g) | Closed-form zero-multiplier quotient $q_0 = a \gg 18$, $\delta = 404$ |
| `nccsign_decompose_q3` | NCC-Sign-3 ($Q_3=8397313, 2\gamma_2=2^{18}+272$): 24b $\mapsto (5\text{b } a_1, 19\text{b } a_0)$ | **94 AND** (AD=52, 404g) / 361 AND (**AD=25**, 1,154g) | Closed-form zero-multiplier quotient $q_0 = a \gg 18$, $\delta = 272$ |
| `nccsign_decompose_q5` | NCC-Sign-5 ($Q_5=8404993, 2\gamma_2=513\cdot 2^{10}$): 24b $\mapsto (4\text{b } a_1, 20\text{b } a_0)$ | **73 AND** (AD=42, 306g) / 321 AND (**AD=22**, 1,114g) | Closed-form zero-multiplier quotient $q_0 = a \gg 19$, single shift $\delta = 2^{10}$ |
| `nccsign_make_hint_q5` | NCC-Sign-5 ($\gamma_2=262656$): $(20\text{b signed } a_0, 4\text{b } a_1) \mapsto 1\text{b hint}$ | **49 AND**, **AD=8** (123g, GD=19) | Exact signed range + boundary check $a_0 = -\gamma_2 \land a_1 \neq 0$ |
| `nccsign_caddq_q5` | NCC-Sign-5 (Solinas $Q_5=2^{23}+2^{14}+1$): 25b signed $a \mapsto a+[a<0]Q_5$ | **23 AND** (AD=23, 73g) / 94 AND (**AD=5**, 129g) | Disjoint Kogge-Stone prefix hits **AD=5** |
| `nccsign_addmod_q1` | $(a, b) \in [0, Q_1-1]^2 \mapsto (a+b) \bmod 8401537$ | **71 AND** (AD=26, 320g) / 385 AND (**AD=7**, 881g) | Speculative 3:2 CSA + disjoint Kogge-Stone hits **AD=7** |
| `nccsign_submod_q1` | $(a, b) \in [0, Q_1-1]^2 \mapsto (a-b) \bmod 8401537$ | **47 AND** (AD=47, 245g) / 384 AND (**AD=7**, 1,152g) | Core SecB2A mod-$Q_1$ subtraction; **AD=7** |
| `nccsign_addmod_q3` | $(a, b) \in [0, Q_3-1]^2 \mapsto (a+b) \bmod 8397313$ | **71 AND** (AD=26, 324g) / 385 AND (**AD=7**, 906g) | Speculative dual-adder hits **AD=7** |
| `nccsign_submod_q3` | $(a, b) \in [0, Q_3-1]^2 \mapsto (a-b) \bmod 8397313$ | **47 AND** (AD=47, 241g) / 384 AND (**AD=7**, 1,168g) | Core SecB2A mod-$Q_3$ subtraction; **AD=7** |
| `nccsign_addmod_q5` | $(a, b) \in [0, Q_5-1]^2 \mapsto (a+b) \bmod 8404993$ | **71 AND** (AD=26, 326g) / 385 AND (**AD=7**, 938g) | Speculative dual-adder hits **AD=7** |
| `nccsign_submod_q5` | $(a, b) \in [0, Q_5-1]^2 \mapsto (a-b) \bmod 8404993$ | **47 AND** (AD=47, 239g) / 384 AND (**AD=7**, 1,191g) | Core SecB2A mod-$Q_5$ subtraction; **AD=7** |

### 3. MQ-Sign (Official $\mathbb{F}_4 \subset \mathbb{F}_{16} \subset \mathbb{F}_{256}$ Tower Basis)

Official Round-2 MQ-Sign (`jsk-NIMS/NCC-MQ-Sign/MQ-Sign-RR/MQRR_s/reference_implementation/gf16.h` [2]) defines $\mathbb{F}_4 = \mathbb{F}_2[x]/(x^2+x+1)$, $\mathbb{F}_{16} = \mathbb{F}_4[y]/(y^2+y+x)$, and $\mathbb{F}_{256} = \mathbb{F}_{16}[X]/(X^2+X+xy)$, implementing `gf256_mul` via 3-level Karatsuba (**27 AND**, AD=1) and `gf256_inv` via 4 calls to `gf256_mul` (**108 AND**, AD=4). Barbulescu et al. (WAIFI 2012 [7]) established $\mu_2(8) = 24$, and Boyar–Peralta (SEA 2010, IFIP SEC 2012 [8, 9]) established 32–34 AND tower-field $\mathbb{F}_{2^8}$ inversion; here we instantiate these directly in MQ-Sign's exact tower basis and extend them with shared-$W$ inner products and shared-$U$ oil-and-vinegar quadratic batches.

| Gadget | Official Reference (`MQ-Sign/gf16.h`) | This Work (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- |
| `mqsign_gf256_mul` | `gf256_mul`: **27 AND**, AD=1 (3-level Karatsuba) | **24 AND**, **AD=1** (173g, GD=9) | **-11.1% AND** vs `gf16.h`; matches $\mu_2(8)=24$ [7]; all 65,536 pairs verified |
| `mqsign_gf256_inv` | `gf256_inv`: **108 AND**, AD=4 (4 $\times$ 27A muls) | **34 AND**, **AD=4** (132g, GD=20) | **-68.5% AND** vs `gf16.h`; 9A norm + 7A AD=2 $\mathbb{F}_{16}$ inv + 18A; all 256 verified |
| `mqsign_gf256_dot2` | $2 \times$ `gf256_mul`: **54 AND**, AD=1 | **48 AND**, **AD=1** (309g, GD=10) | **-11.1% AND** + shared $W$-reconstruction across both terms; proven over all $2^{32}$ inputs |
| `mqsign_gf256_dot4` | $4 \times$ `gf256_mul`: **108 AND**, AD=1 | **96 AND**, **AD=1** (581g, GD=12) | **-11.1% AND** + single shared $W$-reconstruction; proven over all $2^{64}$ inputs |
| `mqsign_ov_quad4` | $6 \times$ `gf256_mul`: **162 AND**, AD=1 | **144 AND**, **AD=1** (686g, GD=9) | **-11.1% AND** + shared $U(x_i)$ across all 6 OV pairs; proven over all $2^{32}$ inputs |
| `mqsign_gf256_is_nonzero` | `gf256_is_nonzero` | **7 AND**, **AD=3** (21g, GD=6) | Balanced OR-tree; all 256 inputs verified |

### 4. SOLMAE (Round-2 NTRU-Lattice Signature, $q = 12289 = 2^{13}+2^{12}+1$)

Official SOLMAE (`kpqc-cryptocraft/KPQClean/WG1/dsa-SOLMAE/Solmae512_variable_key/{samplerZ.c, sign.c, normaldist.c}` [3]) samples base half-Gaussian integers $z_0 \in [0, 13]$ via 13 comparisons `r >= CDT[i]` against 64-bit thresholds (`samplerZ.c`), hashes to $\mathbb{Z}_{12289}$ via `val < 5 * 12289` rejection (`sign.c`), and samples Box–Muller geometric exponents via `ffsll` (`normaldist.c`). Standalone pure-`{AND, XOR}` Boolean circuits for SOLMAE are absent from `usnistgov/Circuits` and Bristol Fashion.

| Gadget | Domain / Function (`dsa-SOLMAE`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Comparison / Notes |
| :--- | :--- | :--- | :--- |
| `solmae_base_sampler_cdt` | `samplerZ.c:base_sampler` (64b $r \mapsto 4\text{b } z_0 \in [0,13]$) | **488 AND**, **AD=9** (934g, GD=19) | **-39.5% AND** vs 13 independent 64b comparators ($\le 807$ AND, $\sum_i (63 - \mathrm{tz}(\mathrm{CDT}_i))$); shared leading-1 prefix + **0-AND** thermometer-to-binary |
| `solmae_hash_reject_5q` | `sign.c:H()` (16b $v \mapsto (v \bmod 12289, [v \ge 61445])$) | **84 AND** (AD=30, 348g) / 214 AND (**AD=15**, 767g) | Solinas $2^{14} \equiv 2^{12}-1$ folding; all 65,536 inputs verified |
| `solmae_addmod12289` | $(a, b) \in [0, 12288]^2 \mapsto (a+b) \bmod 12289$ | **41 AND** (AD=16, 186g) / 177 AND (**AD=6**, 451g) | Speculative dual-adder hits **AD=6** |
| `solmae_submod12289` | $(a, b) \in [0, 12288]^2 \mapsto (a-b) \bmod 12289$ | **27 AND** (AD=27, 139g) / 176 AND (**AD=6**, 566g) | Core SecB2A mod-12289 subtraction; **AD=6** |
| `solmae_mulmod12289` | $(a, b) \in [0, 12288]^2 \mapsto (a \cdot b) \bmod 12289$ | **542 AND** (AD=74, 1,778g) / 907 AND (**AD=47**, 2,478g) | Exact geometric-series Solinas folding $2^{14+2k} \equiv 2^{12} - \sum 4^j$ |
| `solmae_ctz64_geom` | `normaldist.c` Box–Muller `ffsll` core (64b $e \mapsto (6\text{b ctz}, \text{nz})$) | **63 AND** (AD=63, 309g) / 321 AND (**AD=6**, 1,083g) | **0-AND** monotone thermometer-to-binary; **AD=6** Kogge-Stone prefix OR |

### 5. Scloud+ (Unstructured LWE + Barnes–Wall $\text{BW}_{32}$ KEM, ePrint 2024/1306)

Official Scloud+ (`scloudplus/scloudplus/Implementations/_shared/scloudplus_core/common/{encode.c, sample.c, modarith.h}`, Wang et al., IACR ePrint 2024/1306 [4, 5]) encodes 64-bit messages into the 32-dimensional Barnes–Wall lattice $\text{BW}_{32} \bmod 8$ (`Scloud+-128`, $\tau=3, q=1024$), decodes via recursive bounded-distance decoding `bddbwn`, and samples short ternary noise via `BD2`/`BD4`/`BD6`/`BD12`. Standalone pure-`{AND, XOR}` Boolean circuits for Scloud+ are absent from `usnistgov/Circuits` and Bristol Fashion.

| Gadget | Domain / Function (`scloudplus_core`) | This Work: Min-AND / Min-AD (`{AND, XOR}`) | Notes |
| :--- | :--- | :--- | :--- |
| `scloudplus_bw32_encode` | `encode.c:msg_encode` (`BW32`, 64b $\mapsto$ 90b $w[2..31] \bmod 8$) | **175 AND**, **AD=2** (964g, GD=12) | Direct $G_{\text{BW32}} \bmod 8$ bit-heap CSA; **AD=2** optimal for mod-8 carry; $w[0..1]=m[0..5]$ pass-through |
| `scloudplus_bw4_bdd` | `encode.c:bddbwn(n=4, scale=7)` (40b $\mapsto$ 20b $\text{BW}_4$ point) | **840 AND**, **AD=26** (2,851g, GD=114) | Exact 16-bit residual squaring ($|e_1| \le 64, |e_2| \le 128$) replacing 64-bit `squared_distance` |
| `scloudplus_q_round_3b` | `modarith.h`: `q_to_bits_rounded(v, 3)` (`Scloud+-128/192`) | **2 AND**, **AD=2** (5g, GD=3) | $v[7..9] + v[6]$; all 16 inputs verified |
| `scloudplus_q_round_4b` | `modarith.h`: `q_to_bits_rounded(v, 4)` (`Scloud+-256`) | **3 AND** (AD=3, 7g) / 5 AND (**AD=2**, 9g) | $v[6..9] + v[5]$; all 32 inputs verified |
| `scloudplus_sample_bd2` | `sample.c:bd2_coeff_from_pair` (`Scloud+-128/192`) | **1 AND**, **AD=1** (3g, GD=2) | $s_0 = x_0 \oplus x_1, s_1 = x_0 \oplus (x_0 x_1)$; all 4 inputs verified |
| `scloudplus_sample_bd4` | `sample.c:bd4_coeff_from_nibble` (`Scloud+-128` secret) | **3 AND**, **AD=2** (9g, GD=4) | $a = x_0 \lor x_1, b = x_2 \lor x_3, s_0 = a \oplus b, s_1 = a \land \neg b$; all 16 verified |
| `scloudplus_sample_bd6_lane` | `sample.c:sample_bd6_bits_scalar` (`Scloud+-256`) | **2 AND**, **AD=2** (6g, GD=4) | Shared $c_1 c_2 = \text{rej}$ inside $c_0 \lor c_1 \lor c_2$; all 8 verified |
| `scloudplus_sample_bd12_lane` | `sample.c:sample_bd12_bits_scalar` (`Scloud+-384/512`) | **3 AND**, **AD=2** (9g, GD=4) | Shared $c_2 c_3 = \text{rej}$ inside $\bigvee c_i$; all 16 verified |

---

## Algebraic Structure & Invariants

- **PALOMA $\mathbb{F}_{2^{13}}$ 48-AND CRT Multiplier, 35-AND CRT Cuber & 177-AND Trace-Aligned Inverter**: Because $A(x)B(x)$ has degree $\le 24$ (25 coefficients), CRT evaluation modulo $\{x^3, (x+1)^3, x^2+x+1, x^3+x+1, x^3+x^2+1, x^4+x+1, x^4+x^3+1\}$ (degree 22, 43 symmetric products) together with the top 3 coefficients at $\infty^3$ (5 symmetric products) yields an explicit $U=V$ 48-AND AD=1 multiplier for `0x20E1`. For cubing $A(x)^3 = A(x)A(x^2)$ (degree $\le 36$, 37 coefficients), CRT modulo $\{x^4, (x+1)^4, \infty^4\}$ (3 ANDs each), $x^2+x+1$ (1 AND), two degree-3 irreducibles (3 ANDs each), all three degree-4 irreducibles (4 ANDs each via rank-1 quadratic subspace bases), and $x^5+x^2+1$ (7 ANDs via coset rank reduction) yields a **35-AND AD=1** cuber. In the polynomial basis generated by $\alpha = 38 \in \mathbb{F}_{2^{13}}$, the constant coordinate $y_0$ equals $\mathrm{Tr}_{\mathbb{F}_{2^{13}}/\mathbb{F}_2}(y)$, which is fixed by every Frobenius automorphism $z \mapsto z^{2^k}$; thus the $y=0$ product collapses to a linear wire ($\mathrm{Tr}(z)^2 = \mathrm{Tr}(z)$, 0 ANDs), giving 47-AND steps for $y_3^{2^3+1}$ and $y_6^{2^6+1}$ in the Itoh–Tsujii chain `[1, 2, 3, 6, 12]` and reducing total inversion complexity to $35 + 48 + 47 + 47 = \mathbf{177}$ **AND at AD=4**.
- **NCC-Sign Zero-Multiplier `Decompose` & Disjoint Parallel-Prefix Arithmetic**: Across all three Round-2 NCC-Sign parameter sets, $2\gamma_2 = 2^k + \delta$ with $k \in \{18, 19\}$ and $M \cdot \delta \le 32 \cdot 404 = 12{,}928 \ll 2^{18}$. Writing $a = 2^k q_0 + r_0$ guarantees $r_0 - q_0 \delta \in [-2\gamma_2, 2\gamma_2 - 1]$, so `Decompose` reduces to exact low-weight shift-and-subtract ($\delta \in \{404, 272, 1024\}$) with zero 24-bit multipliers. For `Power2Round`, $a_0$ passes $a[0..D-1]$ straight through with sign bit $a_0[D] = \text{carry}$. In parallel-prefix adders and constant comparators, maintaining the disjointness invariant $G \land P = 0$ replaces $G_H \lor (P_H \land G_L)$ with $G_H \oplus (P_H \land G_L)$, halving prefix AND-depth to **AD=7** for 24-bit modular add/sub and **AD=5** for Solinas `caddq`.
- **MQ-Sign Tower-Field Isomorphism & Batched Bilinear Evaluation**: Constructing an explicit $\mathbb{F}_2$-algebra isomorphism between MQ-Sign's `gf16.h` tower and $\mathbb{F}_4[Y]/(Y^4 + \omega Y^3 + Y^2 + 1)$ enables $\mathbb{F}_4$-CRT multiplication (4 linear places + $\infty$ + 1 quadratic place = $8 \times 3 = \mathbf{24}$ **AND**, AD=1). Tower-field inversion directly over $\mathbb{F}_{16}[X]/(X^2+X+xy)$ combines a 9-AND norm, a 7-AND AD=2 $\mathbb{F}_{16}$ inverter, and two 9-AND $\mathbb{F}_{16}$ multiplications (**34 AND, AD=4**). Bilinearity allows inner products (`dot2`, `dot4`) to factor a single shared $W$-reconstruction across all terms and quadratic batches (`ov_quad4`) to share $U(x_i)$ across pairs.
- **SOLMAE Shared-Prefix CDT, Zero-AND Thermometer Encoding & Geometric-Series Solinas Folding**: In `samplerZ.c`, the 13 official 64-bit CDT thresholds share nested all-ones prefixes of lengths $2, 4, 7, 11, 15, 21, 27, 34, 42, 51, 60, 64$. Evaluating the shared prefix chain once and comparing only the remaining low bits with disjoint prefix comparators cuts the 13 thresholds + summation to **488 AND at AD=9**, because any monotone thermometer vector $t_0 \ge \dots \ge t_{12}$ encodes into 4-bit binary via pure XORs ($b_0 = \bigoplus t_k, b_1 = t_1 \oplus t_3 \oplus t_5 \oplus t_7 \oplus t_9 \oplus t_{11}, b_2 = t_3 \oplus t_7 \oplus t_{11}, b_3 = t_7$, **0 ANDs**). The same zero-AND thermometer encoding applies to `solmae_ctz64_geom`. For $q = 12289 = 3 \cdot 2^{12} + 1$, $2^{14} \equiv 2^{12} - 1 \pmod{12289}$ iterates to the exact geometric-series fold $2^{14} P_1 \equiv 2^{12} \sum_{k=0}^6 c_k - \sum_{k=0}^6 \lfloor P_1 / 4^k \rfloor \pmod{12289}$ where $c_k$ are 2-bit chunks of $P_1$.
- **Scloud+ $\text{BW}_{32}$ Direct Mod-8 Bit-Heap & $\text{BW}_4$ Bounded-Residual BDD**: The four-layer $\text{BW}_{32}$ transform $G_{\text{BW32}} = \bigl(\begin{smallmatrix}1&0\\1&1+i\end{smallmatrix}\bigr)^{\otimes 4} \bmod 8$ maps the 64 message bits linearly over $\mathbb{Z}_8$ into 32 3-bit coordinates (with $w[0..1] = m[0..5]$ untouched); reducing each coordinate's 3-column mod-8 bit-heap via 3:2 CSAs yields **175 AND at AD=2** (optimal AND-depth for mod-8 carry). In `bddbwn(n=4, scale_bits=7)`, the two candidate residuals satisfy $|e_1| \le 64$ and $|e_2| \le 128$, bounding both squared distances strictly below $2^{16}$ (eliminating 64-bit arithmetic in `encode.c`) and cutting squaring products in half via $x_i^2 = x_i$.

---

## Complete Circuit Inventory

| Circuit ID | Family | In | Out | AND | XOR | Total | AD | GD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `mqsign_gf256_dot2_a48_ad1_g309_gd10` | MQ-Sign | 32 | 8 | **48** | 261 | 309 | **1** | 10 |
| `mqsign_gf256_dot4_a96_ad1_g581_gd12` | MQ-Sign | 64 | 8 | **96** | 485 | 581 | **1** | 12 |
| `mqsign_gf256_inv_a34_ad4_g132_gd20` | MQ-Sign | 8 | 8 | **34** | 98 | 132 | **4** | 20 |
| `mqsign_gf256_is_nonzero_a7_ad3_g21_gd6` | MQ-Sign | 8 | 1 | **7** | 14 | 21 | **3** | 6 |
| `mqsign_gf256_mul_a24_ad1_g173_gd9` | MQ-Sign | 16 | 8 | **24** | 149 | 173 | **1** | 9 |
| `mqsign_ov_quad4_a144_ad1_g686_gd9` | MQ-Sign | 32 | 48 | **144** | 542 | 686 | **1** | 9 |
| `nccsign_addmod_q1_a71_ad26_g320_gd98` | NCC-Sign | 48 | 24 | **71** | 249 | 320 | **26** | 98 |
| `nccsign_addmod_q1_a385_ad7_g881_gd22` | NCC-Sign | 48 | 24 | **385** | 496 | 881 | **7** | 22 |
| `nccsign_addmod_q3_a71_ad26_g324_gd100` | NCC-Sign | 48 | 24 | **71** | 253 | 324 | **26** | 100 |
| `nccsign_addmod_q3_a385_ad7_g906_gd22` | NCC-Sign | 48 | 24 | **385** | 521 | 906 | **7** | 22 |
| `nccsign_addmod_q5_a71_ad26_g326_gd101` | NCC-Sign | 48 | 24 | **71** | 255 | 326 | **26** | 101 |
| `nccsign_addmod_q5_a385_ad7_g938_gd23` | NCC-Sign | 48 | 24 | **385** | 553 | 938 | **7** | 23 |
| `nccsign_caddq_q5_a23_ad23_g73_gd70` | NCC-Sign | 25 | 24 | **23** | 50 | 73 | **23** | 70 |
| `nccsign_caddq_q5_a94_ad5_g129_gd8` | NCC-Sign | 25 | 24 | **94** | 35 | 129 | **5** | 8 |
| `nccsign_decompose_q1_a110_ad56_g488_gd193` | NCC-Sign | 24 | 24 | **110** | 378 | 488 | **56** | 193 |
| `nccsign_decompose_q1_a424_ad30_g1285_gd75` | NCC-Sign | 24 | 24 | **424** | 861 | 1,285 | **30** | 75 |
| `nccsign_decompose_q3_a94_ad52_g404_gd179` | NCC-Sign | 24 | 24 | **94** | 310 | 404 | **52** | 179 |
| `nccsign_decompose_q3_a361_ad25_g1154_gd61` | NCC-Sign | 24 | 24 | **361** | 793 | 1,154 | **25** | 61 |
| `nccsign_decompose_q5_a73_ad42_g306_gd147` | NCC-Sign | 24 | 24 | **73** | 233 | 306 | **42** | 147 |
| `nccsign_decompose_q5_a321_ad22_g1114_gd53` | NCC-Sign | 24 | 24 | **321** | 793 | 1,114 | **22** | 53 |
| `nccsign_make_hint_q5_a49_ad8_g123_gd19` | NCC-Sign | 24 | 1 | **49** | 74 | 123 | **8** | 19 |
| `nccsign_power2round_d12_a22_ad16_g54_gd21` | NCC-Sign | 24 | 13 | **22** | 32 | 54 | **16** | 21 |
| `nccsign_power2round_d12_a44_ad8_g76_gd13` | NCC-Sign | 24 | 13 | **44** | 32 | 76 | **8** | 13 |
| `nccsign_power2round_d13_a22_ad15_g55_gd20` | NCC-Sign | 24 | 12 | **22** | 33 | 55 | **15** | 20 |
| `nccsign_power2round_d13_a41_ad8_g74_gd13` | NCC-Sign | 24 | 12 | **41** | 33 | 74 | **8** | 13 |
| `nccsign_submod_q1_a47_ad47_g245_gd166` | NCC-Sign | 48 | 24 | **47** | 198 | 245 | **47** | 166 |
| `nccsign_submod_q1_a384_ad7_g1152_gd22` | NCC-Sign | 48 | 24 | **384** | 768 | 1,152 | **7** | 22 |
| `nccsign_submod_q3_a47_ad47_g241_gd166` | NCC-Sign | 48 | 24 | **47** | 194 | 241 | **47** | 166 |
| `nccsign_submod_q3_a384_ad7_g1168_gd23` | NCC-Sign | 48 | 24 | **384** | 784 | 1,168 | **7** | 23 |
| `nccsign_submod_q5_a47_ad47_g239_gd166` | NCC-Sign | 48 | 24 | **47** | 192 | 239 | **47** | 166 |
| `nccsign_submod_q5_a384_ad7_g1191_gd23` | NCC-Sign | 48 | 24 | **384** | 807 | 1,191 | **7** | 23 |
| `paloma_gf13_cube_a35_ad1_g358_gd13` | PALOMA | 13 | 13 | **35** | 323 | 358 | **1** | 13 |
| `paloma_gf13_inv_a177_ad4_g1714_gd53` | PALOMA | 13 | 13 | **177** | 1,537 | 1,714 | **4** | 53 |
| `paloma_gf13_is_nonzero_a12_ad4_g36_gd8` | PALOMA | 13 | 1 | **12** | 24 | 36 | **4** | 8 |
| `paloma_gf13_mul_a48_ad1_g508_gd12` | PALOMA | 26 | 13 | **48** | 460 | 508 | **1** | 12 |
| `paloma_gf13_sqrt_a0_ad0_g22_gd3` | PALOMA | 13 | 13 | **0** | 22 | 22 | **0** | 3 |
| `solmae_addmod12289_a41_ad16_g186_gd61` | SOLMAE | 28 | 14 | **41** | 145 | 186 | **16** | 61 |
| `solmae_addmod12289_a177_ad6_g451_gd21` | SOLMAE | 28 | 14 | **177** | 274 | 451 | **6** | 21 |
| `solmae_base_sampler_cdt_a488_ad9_g934_gd19` | SOLMAE | 64 | 4 | **488** | 446 | 934 | **9** | 19 |
| `solmae_ctz64_geom_a63_ad63_g309_gd131` | SOLMAE | 64 | 7 | **63** | 246 | 309 | **63** | 131 |
| `solmae_ctz64_geom_a321_ad6_g1083_gd19` | SOLMAE | 64 | 7 | **321** | 762 | 1,083 | **6** | 19 |
| `solmae_hash_reject_5q_a84_ad30_g348_gd118` | SOLMAE | 16 | 15 | **84** | 264 | 348 | **30** | 118 |
| `solmae_hash_reject_5q_a214_ad15_g767_gd41` | SOLMAE | 16 | 15 | **214** | 553 | 767 | **15** | 41 |
| `solmae_mulmod12289_a542_ad74_g1778_gd268` | SOLMAE | 28 | 14 | **542** | 1,236 | 1,778 | **74** | 268 |
| `solmae_mulmod12289_a907_ad47_g2478_gd121` | SOLMAE | 28 | 14 | **907** | 1,571 | 2,478 | **47** | 121 |
| `solmae_submod12289_a27_ad27_g139_gd96` | SOLMAE | 28 | 14 | **27** | 112 | 139 | **27** | 96 |
| `solmae_submod12289_a176_ad6_g566_gd21` | SOLMAE | 28 | 14 | **176** | 390 | 566 | **6** | 21 |
| `scloudplus_bw32_encode_a175_ad2_g964_gd12` | Scloud+ | 64 | 90 | **175** | 789 | 964 | **2** | 12 |
| `scloudplus_bw4_bdd_a840_ad26_g2851_gd114` | Scloud+ | 40 | 20 | **840** | 2,011 | 2,851 | **26** | 114 |
| `scloudplus_q_round_3b_a2_ad2_g5_gd3` | Scloud+ | 4 | 3 | **2** | 3 | 5 | **2** | 3 |
| `scloudplus_q_round_4b_a3_ad3_g7_gd4` | Scloud+ | 5 | 4 | **3** | 4 | 7 | **3** | 4 |
| `scloudplus_q_round_4b_a5_ad2_g9_gd3` | Scloud+ | 5 | 4 | **5** | 4 | 9 | **2** | 3 |
| `scloudplus_sample_bd12_lane_a3_ad2_g9_gd4` | Scloud+ | 4 | 2 | **3** | 6 | 9 | **2** | 4 |
| `scloudplus_sample_bd2_a1_ad1_g3_gd2` | Scloud+ | 2 | 2 | **1** | 2 | 3 | **1** | 2 |
| `scloudplus_sample_bd4_a3_ad2_g9_gd4` | Scloud+ | 4 | 2 | **3** | 6 | 9 | **2** | 4 |
| `scloudplus_sample_bd6_lane_a2_ad2_g6_gd4` | Scloud+ | 3 | 2 | **2** | 4 | 6 | **2** | 4 |

---

## Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
python3 verify_kpqc_scloud_circuits.py
```

It parses all **56** `.slp` files in `circuits/`, certifies strict pure-`{AND, XOR}` compliance (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs, `f(0) = 0`), checks exact metric agreement with `circuits/index.json`, verifies functional correctness against independent reference implementations of all 5 schemes (100% exhaustive for all $n \le 16$ inputs, algebraically exact over all basis pairs for bilinear field operations, and all specification boundary/CDT thresholds plus $\ge 512$–$2048$ random vectors for wider circuits), and confirms that mutating the final gate of every circuit (`AND <-> XOR`) causes verification to fail.

---

## References

1. Dong-Chan Kim et al. (FDL, Kookmin University), *PALOMA: Binary Separable Goppa-Based KEM*, KpqC Round-2 Specification & Reference Implementation (`kpqc-cryptocraft/KPQClean/WG0/pke-PALOMA`).
2. Kyung-Ah Shim et al. (NIMS), *NCC-Sign & MQ-Sign v2.0*, KpqC Round-2 Specifications & Reference Implementations (`jsk-NIMS/NCC-MQ-Sign`).
3. Kwangjo Kim et al., *SOLMAE: Quantum-Secure Algorithm for Long-Term Message Authentication and Encryption*, KpqC Round-2 Specification & Reference Implementation (`kpqc-cryptocraft/KPQClean/WG1/dsa-SOLMAE`).
4. Anyu Wang, Zhongxiang Zheng, Chunhuan Zhao, Zhiyuan Qiu, Guang Zeng, Ye Yuan, Changchun Mu, and Xiaoyun Wang, *Scloud+: a Lightweight LWE-based KEM without Ring/Module Structure*, IACR Cryptology ePrint Archive 2024/1306 (2024).
5. Scloud+ Team, *Scloud+ Reference & Optimized Implementations*, `https://github.com/scloudplus/scloudplus`.
6. Murat Cenk and Ferruh Özbudak, *On multiplication in finite fields*, Journal of Complexity 26(2), 172–186 (2010).
7. Razvan Barbulescu, Jérémie Detrey, Nicolas Estibals, and Paul Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, LNCS 7369, 168–186 (2012).
8. Joan Boyar and René Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049, 178–189 (2010).
9. Joan Boyar and René Peralta, *A Small Depth-16 Circuit for the AES S-Box*, IFIP SEC 2012, IFIP AICT 376, 287–298 (2012).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T21:43:59Z`
- **Strongest Prior Published Record Checked:** No published gate-level {AND,XOR} netlist for any of the 56 primitives (PALOMA GF(2^13)/0x20E1, NCC-Sign Decompose/Power2Round/MakeHint/caddq/mod-Q add/sub, MQ-Sign gf16.h tower ops, SOLMAE CDT/ctz64/mod-12289, Scloud+ BW32/BW4/samplers) was found. The closest results are formula- or bound-level and are cited in the README: Cenk–Özbudak (J. Complexity 26(2), 2010) μ2(13) ≤ 48, which the 48-AND PALOMA multiplier matches; Barbulescu et al. (WAIFI 2012) μ2(8) = 24, which the 24-AND MQ-Sign multiplier matches; Boyar–Peralta (SEA 2010; IFIP SEC 2012) 32/34-AND GF(2^8) inversion, which the 34-AND AD=4 MQ-Sign inverter ties. The README presents that inverter as an attributed instantiation, not an improvement. For the 177-AND AD=4 PALOMA inverter, the best comparable figure is the direct Itoh–Tsujii translation with four 48-AND multiplications (192 AND), and the circuit beats it.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2024/1777.pdf (masked Gaussian elimination for MQ-Sign/UOV-type schemes; no gate-level field/arithmetic netlists)
  - https://arxiv.org/pdf/2411.00067v2 (arbitrary-order masked GE incl. MQ-Sign)
  - https://eprint.iacr.org/2023/1853.pdf (KpqC compilation covering PALOMA/NCC-Sign/MQ-Sign/SOLMAE; no {AND,XOR} netlists)
  - https://iacr.org/news/item/25568 (Scloud+ side-channel analysis; no masked BW32 circuits)
  - https://avesis.metu.edu.tr/yayin/f52efd8b-1943-44a2-9971-13ef1ac5b43e/on-multiplication-in-finite-fields (Cenk–Özbudak, J. Complexity 2010, bilinear bounds n<=18)
  - https://arxiv.org/pdf/1003.1864 (tensor rank of multiplication in extensions of F_2)
  - https://ar5iv.labs.arxiv.org/html/1611.02883 (Chudnovsky-type algorithms, F_{2^13} examples)
  - https://www.cs.yale.edu/homes/peralta/CircuitStuff/CMT.html (Boyar–Peralta 32/34-AND GF(2^8) inversion)
<!-- VERIFYHASH_PRIOR_ART_END -->
