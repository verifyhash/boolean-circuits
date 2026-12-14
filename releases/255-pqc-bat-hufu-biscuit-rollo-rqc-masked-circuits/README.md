# Pure-{AND, XOR} Masked Boolean Arithmetic & Sampler Circuits for BAT, HuFu, Biscuit, ROLLO, and RQC

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25202462.svg)](https://doi.org/10.5281/zenodo.25202462)

This release provides **64 explicit, zero-NOT, zero-XNOR, dead-gate-free** Straight-Line Program (SLP) Boolean circuits over the pure `{AND, XOR}` basis for four post-quantum cryptography (PQC) families that currently have zero circuits in the NIST Circuit Complexity repository (`usnistgov/Circuits`):

1. **BAT** (`29` circuits) — Compact NTRU-KEM (*TCHES 2022*, ePrint 2022/031, `pornin/BAT`) over ultra-sparse Fermat/Proth primes $q = 257 = 2^8 + 1$ (BAT-257-512), $q = 769 = 3 \cdot 2^8 + 1$ (BAT-769-1024), and auxiliary CRT prime $q' = 64513 = 2^{16} - 2^{10} + 1$ (`modqp.c`).
2. **HuFu** (`16` circuits) — NIST Additional PQC Signatures Round 1 unstructured lattice hash-and-sign scheme (`HuFu-spec-web.pdf`) over $Q = 2^{16}$ ($p = 2^{12}, q = 2^4$) and $Q = 2^{17}$ ($p = 2^{13}, q = 2^4$): compact gadget decomposition, $\chi = B_1$ samplers, 72-bit discrete Gaussian RCDT samplers (Algorithm 8 `BaseSample` and Algorithm 11 half-integer coset `SampleZd`), coset symmetry folding, and signature $\ell_2$-norm rejection checks.
3. **Biscuit** (`12` circuits) — NIST Additional PQC Signatures MPC-in-the-Head multivariate scheme (ePrint 2023/1760, *ACNS 2024*, `BiscuitTeam/Biscuit`) over its exact reference fields $\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4 + x + 1)$ (`0x13`) and $\mathbb{F}_{256} = \mathbb{F}_2[x]/(x^8 + x^4 + x^3 + x^2 + 1)$ (`0x11d`): AD=1 field multipliers, `PowAff2` fused quadratic gates, shared-$W$ inner products, shared-$U(\epsilon)$ broadcast multipliers, and the Phase-3 checking broadcast.
4. **ROLLO & RQC** (`7` circuits) — NIST PQC Rank-Metric KEMs (`rbc-lib`) over prime-degree binary extension fields $\mathbb{F}_{2^{79}}$ (ROLLO-I-192), $\mathbb{F}_{2^{83}}$ (ROLLO-II-128), $\mathbb{F}_{2^{97}}$ (ROLLO-I-256 / ROLLO-II-192/256), and $\mathbb{F}_{2^{127}}$ (RQC-128): explicit AD=1 symmetric bilinear multipliers instantiating the Cenk–Özbudak $\mathbb{F}_2[x]$-CRT-$\infty$ framework (IEEE TC 2009) and shared-$W$ 2-way rank-syndrome inner products.

Every circuit satisfies $C(0, \dots, 0) = 0$ with `0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, and `0` unused inputs, making each circuit directly instantiable in Boolean-masked (ISW/DOM/HPC) and MPC-in-the-Head / garbled-circuit settings where XOR gates are free and AND gates plus AND-depth (AD) determine randomness and online latency.

## Key Algebraic Results

- **BAT Fermat/Proth Modular Arithmetic:** Using $2^8 \equiv -1 \pmod{257}$, all 9-bit partial products fold into an 8-bit positive bit-heap yielding `192 AND` (`AD=18`) for `bat257_mul_minand` and `32 AND` (`AD=10`) for 17-to-9-bit reduction `bat257_reduce_17to9_minand`; `bat257_round_k2` compresses `c = ((snorm(x) + 129) >> 1) - 64` in `23 AND`, `AD=5`. For $q = 769$, minimal-NAF folding via $2^{10} \equiv 2^8 - 1 \pmod{769}$ yields `100 AND` for 20-to-10-bit reduction and `309 AND` for `bat769_mul_minand`. For the auxiliary CRT prime $q' = 64513 = 2^{16} - 2^{10} + 1$, `bat64513_reduce_32to16_minand` reduces 32-bit inputs in `121 AND` with zero multipliers.
- **HuFu Gadget Decomposition & 72-bit Discrete Gaussian RCDT:** Centered gadget decomposition `(e = cmod(v, p), v' = ((v - e)/p) mod 16)` requires only `4 AND` (`AD=2`, `8` total gates) for both HuFu-I ($Q=2^{16}$) and HuFu-III/V ($Q=2^{17}$). For HuFu's 72-bit `BaseSample` ($\bar{r} = \eta'_{{2^{-49}}}(\mathbb{Z})$, 13 thresholds), building on the masked CDT comparison-tree / binary-search-tree paradigm studied for FrodoKEM's 16-bit CDT by Eid et al. (*TCHES 2026*, ePrint 2025/1308) and Abou Haidar et al. (*TCHES 2026*, ePrint 2026/1363), the explicit 4-level oblivious decision-tree `.slp` circuit evaluates all 13 thresholds in `283 AND` (`1,026` total gates), while the shared suffix-AND tree with zero-AND monotone thermometer-to-binary achieves **`AD=8`** (`618 AND`). For the half-integer coset $c = 1/2$, one's-complement reflection $-(r + 1/2) = (-1 - r) + 1/2 = (\sim r) + 1/2$ encodes sign in **0 AND gates**, yielding `275 AND` (min-AND) and `569 AND`, **`AD=8`** (min-AD).
- **Biscuit Multi-Limb Shared-$U$/Shared-$W$ Bilinear Compression:** Over Biscuit's exact reference polynomials `0x13` ($\mathbb{F}_{16}$) and `0x11d` ($\mathbb{F}_{256}$), single multipliers attain $\mu_2(4) = 9$ and the published upper bound $\mu_2(8) \le 24$ (Cenk & Özbudak, *J. Complexity* 2010) at `AD=1` (`131 XOR` for $\mathbb{F}_{256}$). Factoring the $W$ reconstruction outside 8-way inner products (`biscuit_gf256_dot8`) uses `192 AND`, `803 XOR`, `AD=1` — saving **301 XORs** (**27.3%**) relative to 8 standalone multipliers plus XOR accumulation. Sharing $U(\epsilon)$ across 8 broadcast limbs (`biscuit_gf256_batch_mul8`) uses `192 AND`, `796 XOR`, `AD=1` — saving **252 XORs** (**24.0%**).
- **ROLLO & RQC Prime-Degree $\mathbb{F}_{2^m}$ AD=1 Multipliers:** Explicit $\mathbb{F}_2[x]$-CRT-$\infty$ bilinear `.slp` circuits instantiating the CRT polynomial-multiplication method of Cenk & Özbudak (*IEEE Trans. Computers* 2009) achieve **`402 AND`** ($5.09m$, $\mathbb{F}_{2^{79}}$), **`426 AND`** ($5.13m$, $\mathbb{F}_{2^{83}}$), **`510 AND`** ($5.26m$, $\mathbb{F}_{2^{97}}$), and **`690 AND`** ($5.43m$, $\mathbb{F}_{2^{127}}$), all at **`AD=1`**, together with 2-way shared-$W$ rank-syndrome dot products that share the CRT reconstruction network across both lanes.

## Prior-Art Comparison

No explicit pure-`{AND, XOR}` Boolean SLP circuits for BAT, HuFu, Biscuit, ROLLO, or RQC exist in NIST's `usnistgov/Circuits` repository. Below we compare our explicit circuits against the directly relevant published algebraic complexity bounds, masked CDT literature, and reference implementations:

| Primitive / Field | Published Baseline / Related Prior Art | Source | This Release (Pure `{AND, XOR}`) | Comparison / Scope |
| :--- | :--- | :--- | :--- | :--- |
| Biscuit $\mathbb{F}_{16}$ mul (`0x13`) | $\mu_2(4) = 9$ mults (AD=1) | Cenk & Özbudak, *J. Complexity* 26(2), 2010, Table 1 | 9 AND, 26 XOR, AD=1 | Matches $\mu_2(4)=9$; explicit `0x13` SLP + shared-$U$/$W$ batches |
| Biscuit $\mathbb{F}_{256}$ mul (`0x11d`) | $\mu_2(8) \le 24$ mults (AD=1) | Cenk & Özbudak, *J. Complexity* 26(2), 2010, Table 1 | 24 AND, 131 XOR, AD=1 | Matches published upper bound $\mu_2(8) \le 24$; explicit `0x11d` SLP + shared-$U$/$W$ batches |
| ROLLO-I-192 $\mathbb{F}_{2^{79}}$ mul | No explicit `.slp` in `usnistgov/Circuits` or `rbc-lib`; $\mathbb{F}_2[x]$-CRT method & $M_2(n)$ / Chudnovsky bounds | Cenk & Özbudak (*IEEE TC* 2009); Bârbulescu et al. (*WAIFI* 2012); De Piccoli et al. (*JCE* 2020); Ballet–Pieltant (*J. Comp.* 2011); Randriambololona (*J. Comp.* 2012) | **402 AND** ($5.09m$), 10,593 XOR, AD=1 | First explicit pure-`{AND, XOR}` AD=1 `.slp` circuit for `rbc-lib` $\mathbb{F}_{2^{79}}$ |
| ROLLO-II-128 $\mathbb{F}_{2^{83}}$ mul | No explicit `.slp` in `usnistgov/Circuits` or `rbc-lib`; $\mathbb{F}_2[x]$-CRT method & $M_2(n)$ / Chudnovsky bounds | Cenk & Özbudak (*IEEE TC* 2009); Bârbulescu et al. (*WAIFI* 2012); De Piccoli et al. (*JCE* 2020); Ballet–Pieltant (*J. Comp.* 2011); Randriambololona (*J. Comp.* 2012) | **426 AND** ($5.13m$), 11,624 XOR, AD=1 | First explicit pure-`{AND, XOR}` AD=1 `.slp` circuit for `rbc-lib` $\mathbb{F}_{2^{83}}$ |
| ROLLO-256 $\mathbb{F}_{2^{97}}$ mul | No explicit `.slp` in `usnistgov/Circuits` or `rbc-lib`; $\mathbb{F}_2[x]$-CRT method & $M_2(n)$ / Chudnovsky bounds | Cenk & Özbudak (*IEEE TC* 2009); Bârbulescu et al. (*WAIFI* 2012); De Piccoli et al. (*JCE* 2020); Ballet–Pieltant (*J. Comp.* 2011); Randriambololona (*J. Comp.* 2012) | **510 AND** ($5.26m$), 15,529 XOR, AD=1 | First explicit pure-`{AND, XOR}` AD=1 `.slp` circuit for `rbc-lib` $\mathbb{F}_{2^{97}}$ |
| RQC-128 $\mathbb{F}_{2^{127}}$ mul | No explicit `.slp` in `usnistgov/Circuits` or `rbc-lib`; $\mathbb{F}_2[x]$-CRT method & $M_2(n)$ / Chudnovsky bounds | Cenk & Özbudak (*IEEE TC* 2009); Bârbulescu et al. (*WAIFI* 2012); De Piccoli et al. (*JCE* 2020); Ballet–Pieltant (*J. Comp.* 2011); Randriambololona (*J. Comp.* 2012) | **690 AND** ($5.43m$), 25,478 XOR, AD=1 | First explicit pure-`{AND, XOR}` AD=1 `.slp` circuit for `rbc-lib` $\mathbb{F}_{2^{127}}$ |
| HuFu 72-bit `BaseSample` / `SampleZd` | Masked CDT comparison-tree / BST samplers for FrodoKEM 16-bit CDT; no explicit `.slp` for HuFu 72-bit RCDT | Eid et al. (*TCHES* 2026, ePrint 2025/1308); Abou Haidar et al. (*TCHES* 2026, ePrint 2026/1363); Yu et al. (`HuFu-spec-web.pdf`, Alg. 8 & 11) | **283 AND** (min-AND) / **618 AND, AD=8** (min-AD); half-coset **275 AND** / **569 AND, AD=8** | First explicit pure-`{AND, XOR}` `.slp` circuits for HuFu's 72-bit RCDT samplers |
| BAT $q=257, 769, 64513$ arithmetic | Software Montgomery/NTT C code (`pornin/BAT`, 0 Boolean SLPs) | Fouque, Kirchner, Pornin, Yu, *TCHES 2022* / ePrint 2022/031 | mul: 192 / 309 AND; red: 32 / 100 / 121 AND | First explicit pure-`{AND, XOR}` masked BAT arithmetic & compression SLPs |

*Scope note:* For $\mathbb{F}_{2^m}$ multiplication, our explicit `.slp` circuits instantiate the $\mathbb{F}_2[x]$-CRT-$\infty$ construction of Cenk & Özbudak (*IEEE TC* 2009); theoretical Chudnovsky–Chudnovsky algebraic-curve constructions (Ballet & Pieltant, *J. Complexity* 2011; Randriambololona, *J. Complexity* 2012) and explicit binary polynomial multiplication complexity bounds $M_2(n)$ (Bârbulescu et al., *WAIFI* 2012; De Piccoli, Visconti & Rizzo, *J. Cryptographic Engineering* 2020) study bilinear complexity across broader parameter regimes. Likewise, for HuFu's 72-bit RCDT, our decision-tree and shared suffix-AND circuits follow the masked CDT comparison-tree / binary-search-tree design space established for FrodoKEM by Eid et al. (*TCHES* 2026) and Abou Haidar et al. (*TCHES* 2026). We make no claim of global optimality for any circuit in this release.

## Complete Circuit Inventory

### Family 1 — BAT (`pornin/BAT`, $q = 257$, $q = 769$, $q' = 64513$)

| Circuit ID | Scheme | In | Out | AND | XOR | Total | AD | GD | Verification |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `bat257_add_minand` | BAT-257-512 | 18 | 9 | 26 | 90 | 116 | 11 | 40 | exhaustive (66,049 pairs) |
| `bat257_sub_minand` | BAT-257-512 | 18 | 9 | 24 | 68 | 92 | 10 | 37 | exhaustive (66,049 pairs) |
| `bat257_reduce_17to9_minand` | BAT-257-512 | 17 | 9 | 32 | 74 | 106 | 10 | 38 | exhaustive (65,537 inputs) |
| `bat257_mul_minand` | BAT-257-512 | 18 | 9 | 192 | 421 | 613 | 18 | 75 | exhaustive (66,049 pairs) |
| `bat257_ct_butterfly_minand` | BAT-257-512 | 27 | 18 | 241 | 578 | 819 | 28 | 111 | KATs + 16,384 random (16,509 total) |
| `bat257_add_minad` | BAT-257-512 | 18 | 9 | 51 | 106 | 157 | 9 | 23 | exhaustive (66,049 pairs) |
| `bat257_sub_minad` | BAT-257-512 | 18 | 9 | 47 | 97 | 144 | 8 | 24 | exhaustive (66,049 pairs) |
| `bat257_reduce_17to9_minad` | BAT-257-512 | 17 | 9 | 59 | 103 | 162 | 10 | 25 | exhaustive (65,537 inputs) |
| `bat257_mul_minad` | BAT-257-512 | 18 | 9 | 229 | 463 | 692 | 16 | 56 | exhaustive (66,049 pairs) |
| `bat257_ct_butterfly_minad` | BAT-257-512 | 27 | 18 | 315 | 657 | 972 | 23 | 74 | KATs + 16,384 random (16,509 total) |
| `bat257_neg` | BAT-257-512 | 9 | 9 | 25 | 47 | 72 | 5 | 14 | exhaustive (257 inputs) |
| `bat257_round_k2` | BAT-257-512 | 9 | 8 | 23 | 40 | 63 | 5 | 13 | exhaustive (257 inputs) |
| `bat769_add_minand` | BAT-769-1024 | 20 | 10 | 29 | 98 | 127 | 12 | 41 | exhaustive (591,361 pairs) |
| `bat769_sub_minand` | BAT-769-1024 | 20 | 10 | 27 | 79 | 106 | 11 | 41 | exhaustive (591,361 pairs) |
| `bat769_reduce_20to10_minand` | BAT-769-1024 | 20 | 10 | 100 | 353 | 453 | 33 | 133 | exhaustive (589,825 inputs) |
| `bat769_mul_minand` | BAT-769-1024 | 20 | 10 | 309 | 689 | 998 | 51 | 177 | exhaustive (591,361 pairs) |
| `bat769_ct_butterfly_minand` | BAT-769-1024 | 30 | 20 | 364 | 865 | 1,229 | 62 | 216 | KATs + 16,384 random (16,509 total) |
| `bat769_add_minad` | BAT-769-1024 | 20 | 10 | 58 | 114 | 172 | 9 | 23 | exhaustive (591,361 pairs) |
| `bat769_sub_minad` | BAT-769-1024 | 20 | 10 | 53 | 113 | 166 | 9 | 27 | exhaustive (591,361 pairs) |
| `bat769_reduce_20to10_minad` | BAT-769-1024 | 20 | 10 | 161 | 465 | 626 | 21 | 79 | exhaustive (589,825 inputs) |
| `bat769_mul_minad` | BAT-769-1024 | 20 | 10 | 418 | 811 | 1,229 | 30 | 103 | exhaustive (591,361 pairs) |
| `bat769_ct_butterfly_minad` | BAT-769-1024 | 30 | 20 | 515 | 1,028 | 1,543 | 38 | 127 | KATs + 16,384 random (16,509 total) |
| `bat769_round_k4` | BAT-769-1024 | 10 | 8 | 35 | 53 | 88 | 5 | 13 | exhaustive (769 inputs) |
| `bat64513_add_minand` | BAT-CRT-64513 | 32 | 16 | 47 | 152 | 199 | 18 | 54 | KATs + 16,384 random (16,409 total) |
| `bat64513_sub_minand` | BAT-CRT-64513 | 32 | 16 | 45 | 139 | 184 | 17 | 65 | KATs + 16,384 random (16,409 total) |
| `bat64513_reduce_32to16_minand` | BAT-CRT-64513 | 32 | 16 | 121 | 426 | 547 | 34 | 135 | KATs + 16,384 random (16,395 total) |
| `bat64513_add_minad` | BAT-CRT-64513 | 32 | 16 | 121 | 185 | 306 | 11 | 26 | KATs + 16,384 random (16,409 total) |
| `bat64513_sub_minad` | BAT-CRT-64513 | 32 | 16 | 112 | 241 | 353 | 10 | 35 | KATs + 16,384 random (16,409 total) |
| `bat64513_reduce_32to16_minad` | BAT-CRT-64513 | 32 | 16 | 233 | 620 | 853 | 20 | 68 | KATs + 16,384 random (16,395 total) |

### Family 2 — HuFu (`HuFu-spec-web.pdf`, $Q = 2^{16} / 2^{17}$, 72-bit RCDT)

| Circuit ID | Scheme | In | Out | AND | XOR | Total | AD | GD | Verification |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `hufu1_gadget_decomp_q16` | HuFu-I (Q=2^16) | 16 | 16 | 4 | 4 | 8 | 2 | 3 | exhaustive (65,536 inputs) |
| `hufu35_gadget_decomp_q17` | HuFu-III/V (Q=2^17) | 17 | 17 | 4 | 4 | 8 | 2 | 3 | exhaustive (131,072 inputs) |
| `hufu_b1_sampler_1x` | HuFu-I/III/V | 2 | 2 | 1 | 2 | 3 | 1 | 2 | exhaustive (4 inputs) |
| `hufu_b1_sampler_8x` | HuFu-I/III/V | 16 | 16 | 8 | 16 | 24 | 1 | 2 | exhaustive (65,536 inputs) |
| `hufu_samplezd_coset_fold` | HuFu-I/III/V | 4 | 5 | 7 | 17 | 24 | 3 | 10 | exhaustive (16 inputs) |
| `hufu_samplezd_sign_apply` | HuFu-I/III/V | 6 | 5 | 5 | 10 | 15 | 3 | 5 | exhaustive (64 inputs) |
| `hufu_basesample_72b_minand` | HuFu-I/III/V | 72 | 4 | 283 | 743 | 1,026 | 253 | 802 | all 13 exact boundaries +-2 + 16,384 random (16,453 total) |
| `hufu_basesample_72b_minad` | HuFu-I/III/V | 72 | 4 | 618 | 538 | 1,156 | 8 | 20 | all 13 exact boundaries +-2 + 16,384 random (16,453 total) |
| `hufu_samplezd_half_72b_minand` | HuFu-I/III/V | 72 | 5 | 275 | 714 | 989 | 244 | 768 | all 12 exact boundaries +-2 x sign + 16,384 random (16,512 total) |
| `hufu_samplezd_half_72b_minad` | HuFu-I/III/V | 72 | 5 | 569 | 499 | 1,068 | 8 | 21 | all 12 exact boundaries +-2 x sign + 16,384 random (16,512 total) |
| `hufu_norm_check_B62521_minand` | HuFu-I | 31 | 1 | 30 | 26 | 56 | 30 | 56 | exact boundary +-64 + 16,384 random (16,516 total) |
| `hufu_norm_check_B62521_minad` | HuFu-I | 31 | 1 | 39 | 28 | 67 | 5 | 11 | exact boundary +-64 + 16,384 random (16,516 total) |
| `hufu_norm_check_B108493_minand` | HuFu-III | 33 | 1 | 32 | 30 | 62 | 32 | 62 | exact boundary +-64 + 16,384 random (16,516 total) |
| `hufu_norm_check_B108493_minad` | HuFu-III | 33 | 1 | 42 | 37 | 79 | 6 | 12 | exact boundary +-64 + 16,384 random (16,516 total) |
| `hufu_norm_check_B130320_minand` | HuFu-V | 35 | 1 | 34 | 44 | 78 | 34 | 78 | exact boundary +-64 + 16,384 random (16,516 total) |
| `hufu_norm_check_B130320_minad` | HuFu-V | 35 | 1 | 44 | 61 | 105 | 6 | 15 | exact boundary +-64 + 16,384 random (16,516 total) |

### Family 3 — Biscuit (`BiscuitTeam/Biscuit`, $\mathbb{F}_{16}$ `0x13` & $\mathbb{F}_{256}$ `0x11d`)

| Circuit ID | Scheme | In | Out | AND | XOR | Total | AD | GD | Verification |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `biscuit_gf16_mul` | Biscuit-v1 GF(16) | 8 | 4 | 9 | 26 | 35 | 1 | 7 | exhaustive (256 pairs) |
| `biscuit_gf16_powaff2` | Biscuit-v1 GF(16) | 12 | 4 | 9 | 30 | 39 | 1 | 8 | exhaustive (4,096 triples) |
| `biscuit_gf16_dot4` | Biscuit-v1 GF(16) | 32 | 4 | 36 | 95 | 131 | 1 | 9 | algebraic exact (bilinear proof + all 64 basis pairs + 2,048 random) |
| `biscuit_gf16_batch_mul4` | Biscuit-v1 GF(16) | 20 | 16 | 36 | 83 | 119 | 1 | 7 | algebraic exact (bilinear proof + all 64 basis pairs + 2,048 random) |
| `biscuit_gf16_dot8` | Biscuit-v1 GF(16) | 64 | 4 | 72 | 187 | 259 | 1 | 10 | algebraic exact (bilinear proof + all 128 basis pairs + 2,048 random) |
| `biscuit_gf16_batch_mul8` | Biscuit-v1 GF(16) | 36 | 32 | 72 | 159 | 231 | 1 | 7 | algebraic exact (bilinear proof + all 128 basis pairs + 2,048 random) |
| `biscuit_gf256_mul` | Biscuit-v2 GF(256) | 16 | 8 | 24 | 131 | 155 | 1 | 9 | exhaustive (65,536 pairs) |
| `biscuit_gf256_powaff2` | Biscuit-v2 GF(256) | 24 | 8 | 24 | 139 | 163 | 1 | 10 | KATs + 16,384 random (16,388 total) |
| `biscuit_gf256_dot4` | Biscuit-v2 GF(256) | 64 | 8 | 96 | 419 | 515 | 1 | 11 | algebraic exact (bilinear proof + all 256 basis pairs + 2,048 random) |
| `biscuit_gf256_dot8` | Biscuit-v2 GF(256) | 128 | 8 | 192 | 803 | 995 | 1 | 12 | algebraic exact (bilinear proof + all 512 basis pairs + 2,048 random) |
| `biscuit_gf256_batch_mul8` | Biscuit-v2 GF(256) | 72 | 64 | 192 | 796 | 988 | 1 | 9 | algebraic exact (bilinear proof + all 512 basis pairs + 2,048 random) |
| `biscuit_gf256_check_triple` | Biscuit-v2 GF(256) | 40 | 32 | 96 | 416 | 512 | 1 | 9 | algebraic exact (bilinear proof + all 256 basis pairs + 2,048 random) |

### Family 4 — ROLLO & RQC (`rbc-lib`, $\mathbb{F}_{2^{79}}, \mathbb{F}_{2^{83}}, \mathbb{F}_{2^{97}}, \mathbb{F}_{2^{127}}$)

| Circuit ID | Scheme | In | Out | AND | XOR | Total | AD | GD | Verification |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `rollo_gf2_79_mul` | ROLLO-I-192 | 158 | 79 | 402 | 10,593 | 10,995 | 1 | 20 | algebraic exact (bilinear proof + all 6,241 basis pairs + 2,048 random) |
| `rollo_gf2_79_dot2` | ROLLO-I-192 | 316 | 79 | 804 | 17,441 | 18,245 | 1 | 21 | algebraic exact (bilinear proof + all 12,482 basis pairs + 2,048 random) |
| `rollo_gf2_83_mul` | ROLLO-II-128 | 166 | 83 | 426 | 11,624 | 12,050 | 1 | 20 | algebraic exact (bilinear proof + all 6,889 basis pairs + 2,048 random) |
| `rollo_gf2_83_dot2` | ROLLO-II-128 | 332 | 83 | 852 | 19,138 | 19,990 | 1 | 21 | algebraic exact (bilinear proof + all 13,778 basis pairs + 2,048 random) |
| `rollo_gf2_97_mul` | ROLLO-I-256 / ROLLO-II-192/256 | 194 | 97 | 510 | 15,529 | 16,039 | 1 | 21 | algebraic exact (bilinear proof + all 9,409 basis pairs + 2,048 random) |
| `rollo_gf2_97_dot2` | ROLLO-I-256 / ROLLO-II-192/256 | 388 | 97 | 1,020 | 25,559 | 26,579 | 1 | 22 | algebraic exact (bilinear proof + all 18,818 basis pairs + 2,048 random) |
| `rqc_gf2_127_mul` | RQC-128 | 254 | 127 | 690 | 25,478 | 26,168 | 1 | 22 | algebraic exact (bilinear proof + all 16,129 basis pairs + 2,048 random) |

## HuFu 72-bit RCDT Thresholds ($\bar{r} = \eta'_{2^{-49}}(\mathbb{Z})$)

Derived directly from `HuFu-spec-web.pdf` Section 2.3 and Section 3.1–3.2 with $\bar{r} = \frac{1}{\pi}\sqrt{\frac{1}{2}\ln(2(1 + 2^{49}))} \approx 1.3250518175969845$:

- **`BaseSample` (Algorithm 8, 72-bit `u`, 13 thresholds `RCDT[0..12]`):**
  `0x89852ce7d08613c0c2, 0x3066ddd45cf7166f6d, 0xa79d1b8437a69b51e, 0x15819eaebf23c344a, 0x19a45c03b39eedff, 0x118dbc9de0c2ff7, 0x6daf22cd72e18, 0x18593e8551a1, 0x310f090b9e, 0x38021e12, 0x243529, 0xd40, 0x3`
- **`SampleZd` half-integer coset $c = 1/2$ (Algorithm 11, 71-bit `u` + 1 sign bit, 12 thresholds):**
  `0x38388d9a6a7bfbacae, 0xf9c20499218b6d647, 0x29c2da4ff80c2c8de, 0x4175801290ca39b0, 0x3b3357d9bdeda0a, 0x1ea0be3c2271d6, 0x9055ff425673, 0x18230d60d18, 0x249c86f55, 0x1f74632, 0xf4ca, 0x43`

## Independent Verification

Run the zero-dependency Python 3 verifier and SHA-256 check:

```bash
sha256sum -c SHA256SUMS
python3 verify_pqc_untouched_circuits.py
```

The verifier independently parses every `.slp` file, checks SHA-256 hashes and every structural metric against `circuits/index.json` (`0 NOT`, `0 XNOR`, `0` dead gates, `0` unused inputs), proves exact functional equivalence (exhaustively over full input domains for BAT-257, BAT-769, HuFu gadget/coset/$B_1$ circuits, and Biscuit $\mathbb{F}_{16}$/$\mathbb{F}_{256}$ multipliers; via static bilinearity proofs plus all $m^2$ or $km^2$ basis pairs for all Biscuit multi-limb and ROLLO/RQC circuits; and via exact boundary KATs plus 16,384 random vectors for large-domain circuits), and runs a fail-closed last-gate mutation control on all 64 circuits.

## References

1. P.-A. Fouque, P. Kirchner, T. Pornin, Y. Yu, *BAT: Small and Fast KEM over NTRU Lattices*, IACR TCHES 2022(2):240–265, ePrint 2022/031, reference implementation `https://github.com/pornin/BAT`.
2. Y. Yu, X. Wang, et al., *HuFu: Hash-and-Sign Signatures From Powerful Gadgets*, NIST Post-Quantum Cryptography Additional Digital Signatures Round 1 Specification (`HuFu-spec-web.pdf`).
3. L. Bettale, D. Kahrobaei, L. Perret, J. Verbel, *Biscuit: New MPCitH Signature Scheme from Structured Multivariate Polynomials*, IACR ePrint 2023/1760 / ACNS 2024, reference implementation `https://github.com/BiscuitTeam/Biscuit`.
4. N. Aragon, O. Blazy, J.-C. Deneuville, P. Gaborit, A. Hauteville, O. Ruatta, J.-P. Tillich, G. Zémor, *ROLLO* and *RQC*, NIST PQC Standardization Submissions & Rank-Based Cryptography Library (`rbc-lib`).
5. M. Cenk, F. Özbudak, *Improved Polynomial Multiplication Formulas over $\mathbb{F}_2$ Using Chinese Remainder Theorem*, IEEE Transactions on Computers 58(4):572–576, 2009, DOI `10.1109/TC.2008.207`.
6. M. Cenk, F. Özbudak, *On multiplication in finite fields*, Journal of Complexity 26(2):172–186, 2010.
7. R. Bârbulescu, J. Detrey, N. Estibals, P. Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, LNCS 7369:168–186, IACR ePrint 2012/110 (`https://eprint.iacr.org/2012/110`).
8. A. De Piccoli, A. Visconti, O. G. Rizzo, *Polynomial multiplication over binary finite fields: new upper bounds*, Journal of Cryptographic Engineering 10(3):197–210, 2020, IACR ePrint 2018/091 (`https://eprint.iacr.org/2018/091`).
9. S. Ballet, J. Pieltant, *On the tensor rank of multiplication in any extension of $\mathbb{F}_2$*, Journal of Complexity 27(2):230–245, 2011 (`arXiv:1003.1864`).
10. H. Randriambololona, *Bilinear complexity of algebras and the Chudnovsky–Chudnovsky interpolation method*, Journal of Complexity 28(4):489–517, 2012.
11. É. Eid, A. Greuet, N. Reboud, R. Zeitoun, *Efficient High-Order Masking of FrodoKEM's CDT-Based Gaussian Sampler*, IACR TCHES 2026(2), ePrint 2025/1308 (`https://eprint.iacr.org/2025/1308`).
12. C. Abou Haidar, T. Espitau, C. Hoffmann, M. Tibouchi, *Slicing Bits and Cutting Costs in CDT Sampling: High-Order Masking of FrodoKEM's Gaussian Sampler, Revisited*, IACR TCHES 2026(4):549–574, ePrint 2026/1363 (`https://eprint.iacr.org/2026/1363`).
13. NIST Circuit Complexity Project, `https://github.com/usnistgov/Circuits`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T16:31:31Z`
- **Strongest Prior Published Record Checked:** The closest published comparable results are the bilinear-complexity bounds μ2(4)=9 and μ2(8)≤24 (Cenk & Özbudak, J. Complexity 26(2), 2010). The Biscuit GF(16)/GF(256) single multipliers only MATCH these bounds (9 and 24 AND at AD=1), and README says so honestly. For GF(2^m) with m=79/83/97/127, the nearest published explicit bound found is μ2^sym(163) ≤ 906 (≈5.56n; Ballet et al., arXiv:1303.7082, Table 3). It is for a different n, so it is not directly comparable. No published μ2/M2 value was found for n=79, 83, 97 or 127 that ties or beats 402/426/510/690. No published gate-level circuits were found for BAT q=257/769/64513 arithmetic, the HuFu 72-bit RCDT samplers, gadget decomposition or norm checks, the Biscuit shared-U/W batches, or the ROLLO/RQC multipliers. The masked CDT work (Eid et al. TCHES 2026, ePrint 2025/1308; Abou Haidar et al. TCHES 2026, ePrint 2026/1363) targets FrodoKEM's 16-bit CDT, and README cites it.
- **Live External Sources Checked:**
  - https://arxiv.org/pdf/1303.7082 (Ballet et al., elliptic Chudnovsky-type multiplication; Table 3: mu2^sym(163) <= 906, no entries for n=79/83/97/127)
  - https://arxiv.org/pdf/1003.1864 (Ballet & Pieltant, tensor rank of multiplication in extensions of F2 — asymptotic only)
  - https://eprint.iacr.org/2018/091 (De Piccoli, Visconti, Rizzo — bit-operation bounds for binary polynomial multiplication; host returned 403, abstract only via search)
  - https://eprint.iacr.org/2015/094 (Cenk & Hasan, new results on binary polynomial multiplication — bit-op counts, not AD=1 AND counts)
  - https://avesis.metu.edu.tr/yayin/63e384f5-3564-4a3b-9d7b-ee90b7c85c85/improved-polynomial-multiplication-formulas-over-f-2-using-chinese-remainder-theorem (Cenk & Özbudak IEEE TC 2009, CRT method — record only)
  - https://eprint.iacr.org/2026/1363 (Abou Haidar et al., masked FrodoKEM CDT, cited in README)
  - https://eprint.iacr.org/2026/728 (MAGNET masked Gaussian sampler — different sampler, not HuFu 72-bit RCDT)
  - https://tches.iacr.org/index.php/TCHES/article/view/10281 (High-order masking of NTRU — mod 2^k/3, not BAT q=257/769)
<!-- VERIFYHASH_PRIOR_ART_END -->
