# 3GPP Telecom (ZUC-128/256, SNOW 3G), eSTREAM (SOSEMANUK, Rabbit), and AES-Finalist (RC6-32/20, CAST-256) Zero-NOT Boolean Circuits

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25203019.svg)](https://doi.org/10.5281/zenodo.25203019)

Machine-verified, zero-`NOT` (`0 NOT`, `0` dead gates, zero constant-1 input wires) straight-line program (`.slp`) Boolean circuits for six standardized and portfolio symmetric ciphers across both **minimum-AND** and **minimum-AND-depth (AD)** Pareto profiles:

- **ZUC-128 / ZUC-256** (3GPP TS 35.221 / 35.222, ISO/IEC 18033-4; 4G LTE / 5G 128-EEA3 & 128-EIA3)
- **SNOW 3G** (3GPP TS 35.216 / 35.217; UMTS / LTE UEA2 & UIA2)
- **SOSEMANUK** (eSTREAM Profile 1 Portfolio)
- **Rabbit** (eSTREAM Profile 1 Portfolio, IETF RFC 4503)
- **RC6-32/20** (NIST AES Finalist, Rivest et al. 1998)
- **CAST-256** (NIST AES Finalist, IETF RFC 2612)

Across all **47 circuits**, **14** zero-preserving (`f(0) = 0`) circuits—including the ZUC Mersenne LFSR, ZUC `L1`/`L2`, SOSEMANUK `trans`, Rabbit `g`, RC6 `f`, RC6 single round, and full 20-round RC6-32/20—are strictly in the pure `{AND, XOR}` basis (`0 NOT`, `0 XNOR`), while **33** affine-constant circuits (`f(0) != 0`) are in the zero-`NOT` `{AND, XOR, XNOR}` basis (`0 NOT`, absorbing affine constants into `XNOR` gates with zero extra AND gates, zero masking randomness, and zero MPC interaction).

Every circuit is independently verified by [`verify_telecom_estream_circuits.py`](verify_telecom_estream_circuits.py) (zero external dependencies, Python stdlib only): exhaustive `16/16` or `256/256` truth-table checks on all S-boxes, `>= 256` random vectors on every multi-word primitive, **end-to-end execution of official primary-source KATs directly through the `.slp` circuits** for all six ciphers, and a fail-closed last-gate mutation control on every circuit (`47/47` pass in ~1.0s).

---

## Headline Summary

| Cipher Family | Standard / Spec | Core Algebraic Structure | Headline Full-Step / Full-Cipher Pareto Points (`AND`, `AD`) | Official KAT Suite Verified via `.slp` |
|---|---|---|---|---|
| **ZUC-128/256** | 3GPP TS 35.221 / 35.222 | Designers' published 3-round 4-bit Feistel + rotation for `S0` (ETSI/SAGE Doc. 4, Sec. 10) realized in 13A/AD=5, 14A/AD=4; `GF(2^8)/0x18b ~= GF(2^8)/0x11b` iso for `S1`; 96-XOR factored `L1`/`L2`; 4 cyclic 3:2 CSAs + cyclic EAC mod `(2^31-1)` LFSR (185A / AD=8) | Working-mode clock step: **411 AND** (AD=64) and **AD=10** (1025 AND) | 3GPP TS 35.222 Test Sets 1, 2, 3 (ZUC-128) |
| **SNOW 3G** | 3GPP TS 35.216 / 35.217 | Spec Dickson `SQ(x) = D_49(x) ^ 0x25 = D_7(D_7(x)) ^ 0x25` over `GF(2^8)/0x169` via 16-AND AD=1 `F_4[y]`-CRT cubing `x^3` + 24-AND AD=1 `F_4[y]`-CRT mul -> **80A/AD=4** (`S2`: 320A/AD=4); `S1` via NIST 28A/35A AES core | Working-mode keystream step: **494 AND** (AD=31) and **AD=6** (762 AND) | 3GPP TS 35.217 Test Sets 1, 2, 3 |
| **SOSEMANUK** | eSTREAM Profile 1 | Optimal 4A/AD=2 Serpent `S2`; `{3x, 5x}`-factored MCM + Dadda CSA for `rotl32(0x54655307*x, 7)` (150A / AD=9); pure-XOR `GF(2^32)` LFSR | 4-step 128-bit keystream block: **1101 AND** (AD=82) and **AD=35** (2698 AND) | eSTREAM official reference vector (`A7C083FEB7`) |
| **Rabbit** | eSTREAM / RFC 4503 | Karatsuba half-squaring (980A) & 496-AND symmetric half-squaring + Dadda CSA (AD=18) for `g(u,v)`; unified 256-bit constant Sklansky counter (AD=9) | Full next-state round + 128-bit extraction: **8592 AND** (AD=303) and **AD=32** (14707 AND) | RFC 4503 Appendix A.1 (no-IV) & A.2 (with-IV) |
| **RC6-32/20** | AES Finalist | Symmetric truncated squaring for `f(x) = (2x^2 + x) mod 2^32` (exact `15^2 = 225` off-diagonal ANDs + merged `+x` Dadda CSA: 459A / AD=10); 160A/AD=5 barrel rotators | Single round: **1268A** / **AD=21**; **Full 20-round RC6-32/20**: **25684 AND** (AD=751) and **AD=426** (35644 AND), pure `{AND, XOR}` | Rivest et al. AES-submission KATs (128-bit & 256-bit) |
| **CAST-256** | AES Finalist / RFC 2612 | Exact Bent Degree-4 Basis Theorem: all 128 output bits of 8-to-32-bit `S1..S4` have ANF degree 4 -> **154 AND, AD=2** per S-box (`28 + 56 + 70 = 154`) | Forward quad-round `Q_i`: **3381A** / **AD=85**; Reverse quad-round `QBAR_i`: **3381A** / **AD=45** (asymmetric parallelism) | RFC 2612 Appendix A KEYSIZE=128 (all 12 quad-rounds + CT) |

---

## Prior-Art Context & Attribution

A live audit of public Boolean circuit repositories and IACR literature (checked 2026-12-14) establishes the exact boundary between prior art and the contributions here:

1. **Public Boolean Circuit Repositories:**
   - **NIST Circuit Complexity Repository** (`https://github.com/usnistgov/Circuits`): hosts SLP circuits for AES S-box/InvS-box, SHA-256, `GF(2^n)` operations, and linear maps, but **no** full-round or component netlists for ZUC, SNOW 3G, SOSEMANUK, Rabbit, RC6, or CAST-256. Our SNOW 3G `S1` (`SR`) and ZUC `S1` (via field isomorphism) explicitly instantiate the published public-domain 28-AND/AD=4 (`aes-sbox-a28-ad4-g132-gd22-xx104-40`) and 35-AND/AD=3 (`aes-sbox-a35-ad3-g139-gd27-xx104-38`) AES S-box cores from NIST `usnistgov/Circuits` (Boyar–Peralta / Nasr); those S-box AND/AD counts are credited prior art, not claimed as new S-box records.
   - **Bristol Fashion MPC-Circuits** (`https://nigelsmart.github.io/MPC-Circuits/`): hosts AES-128/192/256, SHA-256, SHA-512, Keccak-f, and arithmetic primitives, with **no** circuits for any of these six ciphers.
   - **`jeckside/crypto-circuit-records`** (`https://github.com/jeckside/crypto-circuit-records`): hosts S-box and MDS linear-layer circuits for AES, SM4, ARIA, Camellia, CLEFIA, Twofish, Whirlpool, and Whirlwind, with **no** circuits for ZUC, SNOW 3G, SOSEMANUK, Rabbit, RC6, or CAST-256.
2. **Component-Level Literature:**
   - **ZUC `S0` Published Feistel Design:** The ETSI/SAGE *Specification of the 3GPP Confidentiality and Integrity Algorithms 128-EEA3 & 128-EIA3, Document 4: Design and Evaluation Report* (v2.0, Sec. 10, Fig. 10.1 / Tables 10.2–10.4, `https://www.gsma.com/aboutus/wp-content/uploads/2014/12/EEA3_EIA3_Design_Evaluation_v2_0.pdf`) explicitly publishes ZUC `S0` as a 3-round 4-bit Feistel structure using `GF(16)` transforms `P1, P2, P3` and a bit rotation (`m = 5`). Our `zuc_s0` circuits directly instantiate an equivalent `F1, F2, F3` + `ROL_8(·, 1)` parametrization of this published designer construction, realizing its round functions in `4 + 5 + 4 = 13 AND` (`AD = 5`) and `4 + 6 + 4 = 14 AND` (`AD = 4`).
   - **4-bit S-box Multiplicative Complexity:** Stoffelen, *"Optimizing S-Box Implementations for Several Criteria using SAT Solvers"* (FSE 2016, `https://eprint.iacr.org/2016/198`), and Lin–Wang–Wu, *"Optimal Implementations of All 4-bit S-boxes"* (`https://eprint.iacr.org/2024/565`), establish exact multiplicative complexity and AND-depth optima for all 4-bit S-box equivalence classes. Our `sosemanuk_s2` (4 AND, AD=2) and ZUC `S0`'s internal `F2` (5 AND, AD=3 and 6 AND, AD=2) realize these known 4-bit optima inside the full cipher architectures.
   - **`GF(2^8)` Bilinear Multiplication:** Cenk & Özbudak, *"On multiplication in finite fields"* (J. Complexity 26, 2010, pp. 172–186), prove the bilinear complexity upper bound `mu_2(8) <= 24`. Our explicit `F_4[y]`-CRT multiplier over `GF(2^8)/0x169` matches this upper bound (`24 AND` at `AD = 1`), and we pair it with an explicit `16-AND, AD = 1` `F_4[y]`-CRT cubing circuit `x^3` to realize SNOW 3G's spec Dickson S-box `SQ` in `80 AND, AD = 4`.
   - **Other Computational Models (Different Metrics):** Wei et al., *"Thunderbird: Efficient Homomorphic Evaluation of Symmetric Ciphers in 3GPP"* (TCHES 2024), study TFHE blind-rotation / CMux-LUT transciphering of ZUC and SNOW 3G; Yadav–Singh–Yadav (`https://eprint.iacr.org/2025/1664`) study quantum `u+cx` transpiled-depth synthesis of ZUC `S0`; low-T-depth quantum ZUC-128 circuits are studied in *Sci. Sin. Phys. Mech. Astron.* (`doi:10.1360/SSPMA-2024-0147`, reducing classical AND-depth of `S0`/`S1` to reach T-depth 7) and IACR ePrint 2025/1832 (full-round quantum ZUC-128 resource estimates). None publishes standalone classical gate-level `{AND, XOR, XNOR}` SLP netlists for these full working-mode steps.

To our knowledge, this release provides the first machine-verified gate-level zero-`NOT` Boolean netlists (with explicit min-AND and min-AD Pareto frontiers) for the full working-mode steps / rounds / block cipher across all six ciphers.

---

## Intrinsic Algebraic Structures & Exact Circuit Tables

### 1. ZUC-128 / ZUC-256 (3GPP TS 35.221 / 35.222, ISO/IEC 18033-4)

1. **Gate-Level Realization of the Designers' 3-Round 4-Bit Feistel Construction of `S0` (ETSI/SAGE Doc. 4, Sec. 10):** As published in the ETSI/SAGE 128-EEA3/EIA3 Design and Evaluation Report (v2.0, Sec. 10, Fig. 10.1), ZUC's 8-bit S-box `S0` is constructed as a 3-round 4-bit Feistel network followed by a bit rotation. Writing `x = (l, r)` with `l = x >> 4`, `r = x & 0xF`, the equivalent `F1, F2, F3` + `ROL_8(·, 1)` parametrization satisfies identically on all 256 inputs:
   - `a = l ^ F1(r)`, `b = r ^ F2(a)`, `c = a ^ F3(b)`, `S0(x) = ROL_8((b << 4) | c, 1)`, where:
     - `F1 = [0, 6, 9, 7, 6, 6, 11, 3, 9, 13, 9, 5, 14, 12, 10, 0]` is purely quadratic of rank 4 and factors into exactly **4 AND gates at AD = 1**: `y0 = x1 ^ x3 ^ (x3 & (x1 ^ x2))`, `y1 = x0 ^ x2 ^ (x0 & (x2 ^ x3))`, `y2 = x0 ^ x2 ^ (x2 & (x0 ^ x1))`, `y3 = x1 ^ x3 ^ (x1 & (x0 ^ x3))`.
     - `F2 = [1, 11, 10, 14, 3, 15, 2, 9, 13, 8, 5, 6, 0, 7, 4, 12]` is a 4-bit bijection with all 15 nonzero components of algebraic degree 3, realized in **5 AND at AD = 3** and **6 AND at AD = 2**.
     - `F3 = [11, 15, 3, 15, 9, 4, 3, 6, 10, 10, 4, 12, 9, 0, 5, 4]` is purely quadratic of rank 4 and factors into exactly **4 AND gates at AD = 1**.
   - Summing the three rounds yields **13 AND at AD = 5** (`zuc_s0_minand`) and **14 AND at AD = 4** (`zuc_s0_minad`)—compared to 247 AND for an 8-to-256 one-hot decoder.
2. **Exact Field Isomorphism for `S1`:** `ZUC_S1(x) = L(x^-1) ^ 0x55` over `GF(2^8)` modulo `x^8 + x^7 + x^3 + x + 1` (`0x18b`). Mapping through the field isomorphism `GF(2^8)/0x18b ~= GF(2^8)/0x11b` instantiates the NIST `usnistgov/Circuits` 28-AND/AD=4 and 35-AND/AD=3 AES S-box cores directly.
3. **Factored 32-Bit Diffusion `L1`, `L2`:** Setting `Y = X ^ (X <<< 8)` (32 XOR) yields `L1(X) = (Y <<< 24) ^ (Y <<< 2) ^ (X <<< 18)` and `L2(X) = Y ^ (Y <<< 14) ^ (X <<< 30)`, each using **96 XOR at GD = 3** (25% below the direct 128-XOR formula, 0 AND).
4. **Cyclic Mersenne Mod-`(2^31 - 1)` 3:2 CSA + Cyclic EAC LFSR:** Because `2^31 == 1 (mod 2^31 - 1)`, multiplying a 31-bit carry vector by 2 modulo `2^31 - 1` is an exact 1-bit cyclic left rotation with zero overflow. Four cyclic 3:2 CSAs (`4 * 31 = 124 AND`, AD = 3) compress the 6 work-mode LFSR operands into 2 words `(A, B)`, preserving ZUC's canonical nonzero residue (`(S, C) = (0, 0) <=> all inputs = 0`). A single cyclic end-around-carry (EAC) 31-bit adder finishes the sum in **185 AND** (`minand`, vs `5 * 61 = 305 AND` for five sequential `AddM` calls—a 39.3% reduction) or **AD = 8** (`minad`, disjoint cyclic parallel-prefix EAC).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `zuc_s0_minand` | 8 | 8 | **13** | **5** | 54 | 5 | 72 | 18 | `{AND, XOR, XNOR}` |
| `zuc_s0_minad` | 8 | 8 | **14** | **4** | 51 | 5 | 70 | 15 | `{AND, XOR, XNOR}` |
| `zuc_s1_minand` | 8 | 8 | **28** | **4** | 168 | 4 | 200 | 31 | `{AND, XOR, XNOR}` |
| `zuc_s1_minad` | 8 | 8 | **35** | **3** | 154 | 4 | 193 | 34 | `{AND, XOR, XNOR}` |
| `zuc_l1_linear` | 32 | 32 | **0** | **0** | 96 | 0 | 96 | 3 | `{AND, XOR}` |
| `zuc_l2_linear` | 32 | 32 | **0** | **0** | 96 | 0 | 96 | 3 | `{AND, XOR}` |
| `zuc_lfsr_work_minand` | 155 | 31 | **185** | **64** | 802 | 0 | 987 | 131 | `{AND, XOR}` |
| `zuc_lfsr_work_minad` | 155 | 31 | **527** | **8** | 930 | 0 | 1457 | 20 | `{AND, XOR}` |
| `zuc_step_minand` | 405 | 127 | **411** | **64** | 2283 | 36 | 2730 | 131 | `{AND, XOR, XNOR}` |
| `zuc_step_minad` | 405 | 127 | **1025** | **10** | 2314 | 36 | 3375 | 49 | `{AND, XOR, XNOR}` |

---

### 2. SNOW 3G (3GPP TS 35.216 / 35.217, UEA2 / UIA2)

1. **Spec Dickson Composition + `16-AND` `F_4[y]`-CRT Cubing for `SQ`:** In the 3GPP SNOW 3G specification, `SQ` is defined from the Dickson polynomial `g_49` over `GF(2^8)` modulo `x^8 + x^6 + x^5 + x^3 + 1` (`0x169`). By the standard Dickson composition identity `D_{mn} = D_m o D_n`, `SQ` satisfies identically on all 256 inputs:
   - `SQ(x) = D_49(x, 1) ^ 0x25 = D_7(D_7(x)) ^ 0x25`, where `D_7(x) = x + x^5 + x^7 = x * (x^3 + x^2 + 1)^2`.
   - Under the explicit `F_2`-linear isomorphism `GF(2^8)/0x169 ~= F_4[y]/(P_4(y))` (`P_4(y) = y^4 + w*y^2 + w^2*y + w^2`, `w = 0x7e`):
     - **Cubing `x^3` in 16 ANDs at AD = 1:** Evaluating `A(y)^3` (degree `<= 9`, 10 `F_4` coefficients) modulo the seven pairwise-coprime moduli `{y^2, y+1, y+w, y+w^2, Q_1, Q_2, infinity}` (total degree `2+1+1+1+2+2+1 = 10`) requires `1 + 3 = 4` ANDs mod `y^2`, `1` AND at each of the four scalar points (`z^3 = z_0 | z_1` in `F_4`), and `4` ANDs for each `GF(16)` cube mod irreducible quadratics `Q_1, Q_2`: `4 + 4*1 + 2*4 = 16 AND` at `AD = 1`.
     - **Field multiplication in 24 ANDs at AD = 1:** Evaluating `A(y)*B(y)` (degree `<= 6`, 7 `F_4` coefficients) modulo `{y, y+1, y+w, y+w^2, Q_1, infinity}` requires `5 * 3 + 9 = 24 AND` at `AD = 1` (matching the Cenk–Özbudak upper bound `mu_2(8) <= 24`).
   - Thus `D_7(x)` uses `16 + 24 = 40 AND` at `AD = 2`, and full `SQ(x) = D_7(D_7(x)) ^ 0x25` uses **80 AND at AD = 4** (vs 247 AND for an 8-to-256 one-hot decoder—a 67.6% reduction—and 108 AND for `4 x 27` tower-field Karatsuba). Four parallel instances plus pure-XOR `0x69` MixColumn give 32-bit `S2` in **320 AND at AD = 4**.
2. **Full Working-Mode Step:** Combining `S1` (4× NIST `SR` + `0x1b` MixColumn), `S2` (4× `SQ` + `0x69` MixColumn), two 32-bit modular adders, and pure-XOR `MULalpha`/`DIValpha` LFSR feedback yields the entire SNOW 3G clock step in **494 AND** (`minand`) and **AD = 6** (`minad`).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `snow3g_sq_minand` | 8 | 8 | **80** | **4** | 475 | 3 | 558 | 49 | `{AND, XOR, XNOR}` |
| `snow3g_s1_minand` | 32 | 32 | **112** | **4** | 676 | 16 | 804 | 29 | `{AND, XOR, XNOR}` |
| `snow3g_s1_minad` | 32 | 32 | **140** | **3** | 620 | 16 | 776 | 31 | `{AND, XOR, XNOR}` |
| `snow3g_s2_minand` | 32 | 32 | **320** | **4** | 2006 | 12 | 2338 | 52 | `{AND, XOR, XNOR}` |
| `snow3g_step_minand` | 256 | 160 | **494** | **31** | 3278 | 28 | 3800 | 94 | `{AND, XOR, XNOR}` |
| `snow3g_step_minad` | 256 | 160 | **762** | **6** | 3192 | 28 | 3982 | 52 | `{AND, XOR, XNOR}` |

---

### 3. SOSEMANUK (eSTREAM Profile 1 Portfolio)

1. **Serpent `S2`:** Optimal **4 AND, AD = 2** (`20` total gates, `GD = 5`), matching Stoffelen (2016) / Lin–Wang–Wu (2024).
2. **Constant Multiplication `trans(x) = rotl32((0x54655307 * x) mod 2^32, 7)`:**
   - Factoring `0x54655307 = 1 + 3*(2^1 + 2^8 + 2^21) + 5*(2^12 + 2^16 + 2^28) + 2^26` requires only `t_3 = 3x mod 2^31` and `t_5 = 5x mod 2^20` (because `5x` is shifted left by at least 12 bits) plus an 8-operand Dadda 3:2 CSA reduction, achieving **150 AND** in pure `{AND, XOR}` (vs 528+ partial-product ANDs for a general truncated 32×32 multiplier).
   - For minimum depth, compressing all 14 shifted operands directly from `AD = 0` via a true Dadda schedule + Sklansky adder achieves **AD = 9, GD = 22** in pure `{AND, XOR}`.
3. **Full 4-Step 128-Bit Keystream Block (`sosemanuk_block4`):** Unrolls 4 FSM transitions (each using a 32-AND 1-bit MUX + `trans` + two 32-bit adders), 4 pure-XOR `GF(2^32)` LFSR steps (`MUL_A`, `DIV_A`), and 32 parallel `S2` S-boxes (`Serpent1`).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `sosemanuk_s2` | 4 | 4 | **4** | **2** | 15 | 1 | 20 | 5 | `{AND, XOR, XNOR}` |
| `sosemanuk_trans_minand` | 32 | 32 | **150** | **30** | 733 | 0 | 883 | 91 | `{AND, XOR}` |
| `sosemanuk_trans_minad` | 32 | 32 | **310** | **9** | 834 | 0 | 1144 | 22 | `{AND, XOR}` |
| `sosemanuk_block4_minand` | 384 | 512 | **1101** | **82** | 5793 | 32 | 6926 | 257 | `{AND, XOR, XNOR}` |
| `sosemanuk_block4_minad` | 384 | 512 | **2698** | **35** | 6119 | 32 | 8849 | 83 | `{AND, XOR, XNOR}` |

---

### 4. Rabbit (eSTREAM Profile 1 Portfolio / RFC 4503)

1. **Nonlinear Squaring Core `g(u, v) = LSW((u+v)^2) ^ MSW((u+v)^2)` (Pure `{AND, XOR}`):**
   - **Symmetric Half-Squaring (`rabbit_g_minad`):** Exploiting `z_i^2 = z_i` (0 ANDs at even bit positions `2i`), identically zero bit 1, and only `C(32, 2) = 496` off-diagonal ANDs (vs 1,024 for a 32×32 multiplier), followed by a true logarithmic Dadda 3:2 CSA schedule and 64-bit Sklansky adder, achieves **AD = 18, GD = 42**.
   - **Recursive Karatsuba Half-Squaring (`rabbit_g_minand`):** Splitting `z = A + 2^m B` with pure-`{AND, XOR}` 1-AND borrow-chain subtraction `b_{i+1} = y_i ^ ((x_i ^ b_i) & (y_i ^ b_i))` reduces total AND gates to **980 AND** (`0 NOT`, `0 XNOR`).
2. **Unified 256-Bit Constant Counter System (`rabbit_counter`):** The eight chained 32-bit counter updates `C_j' = (C_j + A_j + b) mod 2^32` with fixed RFC 4503 constants `A_0..A_7` are algebraically identical to a single 256-bit constant addition `C[255..0] + A[255..0] + b_in`. Because the constant operand requires zero AND gates to form initial `(g_i, p_i)` signals, a unified 256-bit Sklansky constant-adder achieves **AD = 9** (a 5.3× depth reduction compared to eight chained 32-bit AD=6 adders at AD=48).
3. **Full Next-State Round + 128-Bit Extraction (`rabbit_round`):** Compresses each 3-operand state update `G_j + rot(G_{j-1}) + rot(G_{j-2})` with a 1-AND 3:2 CSA before the final adder, achieving **8592 AND** (`minand`) and **AD = 32** (`minad`, a 9.5× depth reduction over `minand`'s AD=303).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `rabbit_g_minand` | 64 | 32 | **980** | **63** | 3057 | 0 | 4037 | 206 | `{AND, XOR}` |
| `rabbit_g_minad` | 64 | 32 | **1448** | **18** | 2530 | 0 | 3978 | 42 | `{AND, XOR}` |
| `rabbit_counter_minand` | 257 | 257 | **256** | **256** | 641 | 129 | 1026 | 897 | `{AND, XOR, XNOR}` |
| `rabbit_counter_minad` | 257 | 257 | **1667** | **9** | 1150 | 129 | 2946 | 20 | `{AND, XOR, XNOR}` |
| `rabbit_round_minand` | 513 | 641 | **8592** | **303** | 33621 | 325 | 42538 | 1108 | `{AND, XOR, XNOR}` |
| `rabbit_round_minad` | 513 | 641 | **14707** | **32** | 33594 | 325 | 48626 | 90 | `{AND, XOR, XNOR}` |

---

### 5. RC6-32/20 (AES Finalist, Rivest et al. 1998)

1. **Symmetric Truncated Squaring Theorem for `f(x) = x(2x + 1) mod 2^32` (Pure `{AND, XOR}`):**
   - Expanding `f(x) = (2x^2 + x) mod 2^32` requires only `x^2 mod 2^31`: 16 diagonal wires `x_i` at odd weights `2^(2i+1)` (`0 AND`) and strictly `sum_{i=0}^{14} (29 - 2i) = 15^2 = 225` off-diagonal products `x_i & x_j` (`0 <= i < j`, `i + j <= 29`)—59.7% fewer partial-product ANDs than naive `x * (2x+1)` (`528 + 31 = 559`).
   - Merging the linear term `+ x` directly into the same Dadda 3:2 CSA bit-heap eliminates a separate adder stage, achieving **459 AND** (`minand`) and **AD = 10, GD = 24** (`minad`).
2. **Full 20-Round RC6-32/20 Block Encryption (`rc6_20r_full`):** Pairs two `f` cores, two 5-stage 160-AND/AD=5 barrel rotators, and two 32-bit adders per round across all 20 rounds plus pre/post key whitening—strictly in pure `{AND, XOR}` (`0 NOT`, `0 XNOR`) at **25684 AND** (`minand`) and **AD = 426** (`minad`).

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `rc6_f_minand` | 32 | 32 | **459** | **30** | 1112 | 0 | 1571 | 89 | `{AND, XOR}` |
| `rc6_f_minad` | 32 | 32 | **576** | **10** | 1099 | 0 | 1675 | 24 | `{AND, XOR}` |
| `rc6_round_minand` | 192 | 128 | **1268** | **66** | 3202 | 0 | 4470 | 197 | `{AND, XOR}` |
| `rc6_round_minad` | 192 | 128 | **1742** | **21** | 3146 | 0 | 4888 | 52 | `{AND, XOR}` |
| `rc6_20r_full_minand` | 1536 | 128 | **25684** | **751** | 64652 | 0 | 90336 | 2372 | `{AND, XOR}` |
| `rc6_20r_full_minad` | 1536 | 128 | **35644** | **426** | 63472 | 0 | 99116 | 1032 | `{AND, XOR}` |

---

### 6. CAST-256 (AES Finalist / RFC 2612)

1. **Exact Bent Degree-4 Basis Theorem for `S1..S4`:** Every one of the `4 * 32 = 128` output bits of CAST-256's four 8-to-32-bit S-boxes has exact ANF algebraic degree 4 (reflecting their bent-function construction). Therefore, all 32 output bits of each `S_i` lie in the `C(8,2) + C(8,3) + C(8,4) = 28 + 56 + 70 = 154`-dimensional nonlinear monomial subspace, computed in **154 AND gates at AD = 2** (`28` quadratic ANDs at AD=1, `126` cubic/quartic ANDs at AD=2, and a pure linear XOR/XNOR readout at `GD = 10`)—37.7% fewer ANDs and 33.3% lower AD than a 247-AND AD=3 8-to-256 one-hot decoder.
2. **Asymmetric Quad-Round Depth Corollary (`Q_i` vs `QBAR_i`):** In RFC 2612 Section 2.2, the forward quad-round `Q_i` forms a 4-stage serial critical path `D -> C -> B -> A -> D` (`AD = 85` in `minad`), whereas the reverse quad-round `QBAR_i` (`D ^= f1(A); A ^= f3(B); B ^= f2(C); C ^= f1(D)`) evaluates `f1(A)`, `f3(B)`, and `f2(C)` in parallel from unmodified inputs with only a single serial hop `D -> C`, cutting `minad` depth nearly in half to **AD = 45**.

| Circuit | In | Out | AND | AD | XOR | XNOR | Total | GD | Basis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `cast256_s1` | 8 | 32 | **154** | **2** | 915 | 14 | 1083 | 10 | `{AND, XOR, XNOR}` |
| `cast256_s2` | 8 | 32 | **154** | **2** | 897 | 10 | 1061 | 10 | `{AND, XOR, XNOR}` |
| `cast256_s3` | 8 | 32 | **154** | **2** | 905 | 15 | 1074 | 10 | `{AND, XOR, XNOR}` |
| `cast256_s4` | 8 | 32 | **154** | **2** | 901 | 12 | 1067 | 10 | `{AND, XOR, XNOR}` |
| `cast256_f1_minand` | 69 | 32 | **853** | **69** | 4507 | 15 | 5375 | 240 | `{AND, XOR, XNOR}` |
| `cast256_f1_minad` | 69 | 32 | **1221** | **23** | 4611 | 15 | 5847 | 69 | `{AND, XOR, XNOR}` |
| `cast256_f2_minand` | 69 | 32 | **822** | **38** | 4373 | 14 | 5209 | 142 | `{AND, XOR, XNOR}` |
| `cast256_f2_minad` | 69 | 32 | **1070** | **17** | 4509 | 14 | 5593 | 58 | `{AND, XOR, XNOR}` |
| `cast256_f3_minand` | 69 | 32 | **853** | **69** | 4544 | 9 | 5406 | 265 | `{AND, XOR, XNOR}` |
| `cast256_f3_minad` | 69 | 32 | **1229** | **23** | 4908 | 9 | 6146 | 70 | `{AND, XOR, XNOR}` |
| `cast256_quad_fwd_minand` | 276 | 128 | **3381** | **183** | 19710 | 62 | 23153 | 695 | `{AND, XOR, XNOR}` |
| `cast256_quad_fwd_minad` | 276 | 128 | **4741** | **85** | 20123 | 62 | 24926 | 275 | `{AND, XOR, XNOR}` |
| `cast256_quad_rev_minand` | 276 | 128 | **3381** | **107** | 18553 | 48 | 21982 | 394 | `{AND, XOR, XNOR}` |
| `cast256_quad_rev_minad` | 276 | 128 | **4741** | **45** | 19322 | 48 | 24111 | 146 | `{AND, XOR, XNOR}` |

---

## Independent Verification

```bash
sha256sum -c SHA256SUMS
python3 verify_telecom_estream_circuits.py
```

The standalone verifier checks:
1. Strict SLP grammar (`AND`/`XOR`/`XNOR` only, `0 NOT`, topological wire order, `0 dead` gates) and exact metric agreement with `circuits/index.json` across all 47 `.slp` files.
2. Exhaustive truth-table verification of all 4-bit (`16/16`) and 8-bit (`256/256`) S-boxes.
3. `>= 256` random test vectors on every multi-word primitive and full cipher circuit.
4. End-to-end official KAT verification executed directly through the `.slp` netlists (3GPP TS 35.222, 3GPP TS 35.217, eSTREAM SOSEMANUK, RFC 4503, Rivest RC6 AES submission, RFC 2612).
5. Independent proof checks of the ZUC `S0` 3-round Feistel identity, SNOW 3G `D_7(D_7(x)) ^ 0x25` identity, and CAST-256 `S1..S4` ANF degree-4 property.
6. Fail-closed last-gate mutation control on every single `.slp` file (`47/47`).

---

## References

- **3GPP TS 35.221 / TS 35.222 / Doc. 4** (ETSI SAGE): *Specification of the 3GPP Confidentiality and Integrity Algorithms 128-EEA3 & 128-EIA3; Document 2: ZUC Specification* (v1.6, 2011), *Document 3: Implementors' Test Data*, and *Document 4: Design and Evaluation Report* (v2.0, Sec. 10, `https://www.gsma.com/aboutus/wp-content/uploads/2014/12/EEA3_EIA3_Design_Evaluation_v2_0.pdf`); ISO/IEC 18033-4.
- **3GPP TS 35.216 / TS 35.217** (ETSI SAGE): *Specification of the 3GPP Confidentiality and Integrity Algorithms UEA2 & UIA2; Document 2: SNOW 3G Specification* (v1.1, 2006) and *Document 3: Implementors' Test Data*.
- C. Berbain, O. Billet, A. Canteaut, N. Courtois, H. Gilbert, L. Goubin, A. Gouget, L. Granboulan, C. Lauradoux, M. Minier, T. Pornin, H. Sibert: *SOSEMANUK, a fast software-oriented stream cipher*, eSTREAM Portfolio (2005/2008).
- M. Boesgaard, M. Vesterager, E. Zenner: *A Description of the Rabbit Stream Cipher Algorithm*, IETF RFC 4503 (May 2006).
- R. L. Rivest, M. J. B. Robshaw, R. Sidney, Y. L. Yin: *The RC6 Block Cipher*, NIST AES Candidate Submission (August 1998).
- C. Adams, J. Gilchrist: *The CAST-256 Encryption Algorithm*, IETF RFC 2612 (June 1999).
- NIST Circuit Complexity Repository: `https://github.com/usnistgov/Circuits` (Boyar–Peralta / Nasr 28-AND/AD=4 and 35-AND/AD=3 AES S-box cores).
- K. Stoffelen: *Optimizing S-Box Implementations for Several Criteria using SAT Solvers*, FSE 2016 (`https://eprint.iacr.org/2016/198`).
- D. Lin, W. Wang, D. Wu: *Optimal Implementations of All 4-bit S-boxes*, IACR ePrint 2024/565 (`https://eprint.iacr.org/2024/565`).
- M. Cenk, F. Özbudak: *On multiplication in finite fields*, Journal of Complexity 26(2), pp. 172–186 (2010).
- B. Wei et al.: *Thunderbird: Efficient Homomorphic Evaluation of Symmetric Ciphers in 3GPP*, IACR TCHES (2024).
- T. Yadav, S. Singh, S. Yadav: *Quantum Synthesis of Large S-Boxes: Heuristic and MILP-Based Transpiled-Depth Optimization*, IACR ePrint 2025/1664.
- Low-T-depth quantum ZUC-128 circuits: *Scientia Sinica Physica, Mechanica & Astronomica*, `doi:10.1360/SSPMA-2024-0147`, and IACR ePrint 2025/1832.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T16:50:15Z`
- **Strongest Prior Published Record Checked:** I found no published gate-level {AND,XOR(,XNOR)} netlist, and no exact AND/AND-depth figure, for any full working-mode step or round of ZUC, SNOW 3G, SOSEMANUK, Rabbit, RC6-32/20 or CAST-256. The closest work uses other models: Thunderbird (Wei et al., TCHES 2024) and Coral (ePrint 2026/1917) do TFHE/CMux evaluation; the low-T-depth quantum ZUC-128 paper (SSPMA-2024-0147) and ePrint 2025/1832 and 2025/1664 give T-depth or Toffoli resource estimates. The component prior art is correctly credited in the README: the NIST usnistgov/Circuits AES S-box cores (28A/AD4, 35A/AD3) reused for SNOW 3G S1 and ZUC S1; the 4-bit S-box optima of Stoffelen 2016 and Lin–Wang–Wu 2024 (Serpent S2 at 4A/AD2); the ETSI/SAGE ZUC S0 Feistel design; and the Cenk–Özbudak bound mu_2(8) <= 24.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits (source of the 28-AND/AD4 and 35-AND/AD3 AES S-box cores, credited in the README)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol circuits; no ZUC/SNOW 3G/SOSEMANUK/Rabbit/RC6/CAST-256)
  - https://tches.iacr.org/index.php/TCHES/article/view/11687 (Thunderbird, TCHES 2024: TFHE ZUC/SNOW 3G, a different metric, cited)
  - https://www.sciengine.com/doi/10.1360/SSPMA-2024-0147 (low-T-depth quantum ZUC-128, cited)
  - https://eprint.iacr.org/2025/1832 (quantum ZUC-128 resource estimates, cited)
  - https://eprint.iacr.org/2025/1664 (quantum transpiled-depth synthesis of ZUC S0, cited)
  - https://eprint.iacr.org/2026/1917 (Coral: TFHE transciphering including ZUC, a different metric, not cited)
  - https://eprint.iacr.org/2016/557 (Goudarzi–Rivain multiplicative complexity / bitsliced masking, general)
<!-- VERIFYHASH_PRIOR_ART_END -->
