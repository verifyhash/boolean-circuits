# Zero-NOT Low-AND & Low-Depth Boolean Circuits for ISO/IEC 29192-2 (LEA-128, HIGHT) and Lightweight 4-Bit S-Box Ciphers (RECTANGLE, TWINE, LBlock, NOEKEON, Piccolo)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25179233.svg)](https://doi.org/10.5281/zenodo.25179233)

This release provides **50 independently verified Boolean circuits** over the pure 2-input basis `{AND, XOR, XNOR}` (**0 NOT gates**, **0 dead gates**, distinct gate inputs on every gate) covering two **ISO/IEC 29192-2:2019** ARX block ciphers, five lightweight 4-bit S-box block-cipher families (including NESSIE NOEKEON), and their standalone zero-NOT S-box and modular-adder primitives. All seven cipher families are absent from both the [NIST Circuit Complexity repository](https://github.com/usnistgov/Circuits) (`master`, checked 2026-12-14) and the [Bristol Fashion MPC Circuits catalog](https://nigelsmart.github.io/MPC-Circuits/) (checked 2026-12-14):

1. **LEA-128** (Hong et al., WISA 2013; ISO/IEC 29192-2:2019) — 24-round precomputed-round-key and full-key-schedule circuits at both ripple-carry low-AND (`2,232` AND / `5,037` AND) and exact depth-5 parallel-prefix low-AD (`AD = 120` / `AD = 125`).
2. **HIGHT** (Hong et al., CHES 2006; ISO/IEC 29192-2:2019) — 32-round precomputed-subkey and full-key-schedule circuits at both ripple-carry low-AND (`924` AND / `1,383` AND) and exact depth-3 parallel-prefix low-AD (`AD = 99` for both precomputed-key and full-key variants).
3. **RECTANGLE-80 & RECTANGLE-128** (Zhang et al., Sci. China Inf. Sci. 2015) — full 25-round encryption circuits with full key schedule (`2,000` / `2,400` AND @ `AD = 50`, in both compact and low-GD variants).
4. **TWINE-80 & TWINE-128** (Suzaki et al., SAC 2012) — full 36-round encryption circuits with full key schedule at both `5 AND @ AD=3` S-box (`1,785` / `1,955` AND @ `AD = 73`) and `6 AND @ AD=2` S-box (`2,142` / `2,346` AND @ `AD = 72`).
5. **LBlock** (Wu & Zhang, ACNS 2011 / IACR ePrint 2011/345) — full 32-round encryption circuits with full 80-bit key schedule (`1,272` AND @ `AD = 64`, compact and low-GD variants using `4 AND @ AD=2` realizations for all ten S-boxes $S_0\dots S_9$).
6. **NOEKEON (Direct-Key & Indirect-Key Modes)** (Daemen et al., NESSIE 2000) — full 16-round direct (`2,048` AND @ `AD = 32`) and indirect (`4,096` AND @ `AD = 64`) encryption circuits, halving the multiplicative depth of the specification's $\Gamma$ layer while parallelizing $\Theta$.
7. **Piccolo-80 & Piccolo-128** (Shibutani et al., CHES 2011) — full 25-round (`1,600` AND @ `AD = 88`) and 31-round (`1,984` AND @ `AD = 109`) encryption circuits with compact 48-XOR and depth-3 52-XOR factorings of the $\mathrm{GF}(2^4)$ MDS matrix $M$.
8. **Standalone Primitives** — 20 zero-NOT 4-bit S-box circuits covering all 14 distinct S-boxes in this family, plus 4 standalone 8-bit and 32-bit modular adders.

---

## Intrinsic Algebraic Properties & Exact Lower Bounds

### 1. Exact Depth-$k$ Modular Addition for $n = 2^k$ Bits (LEA-128 & HIGHT)
For $n$-bit modular addition $(A + B) \bmod 2^n$ with carry-in $c_0 = 0$, let $p_i = a_i \oplus b_i$ ($\mathrm{AD} = 0$) and $g_i = a_i \land b_i$ ($\mathrm{AD} = 1$). The top carry $c_{n-1} = g_{n-2} \oplus p_{n-2} g_{n-3} \oplus \dots \oplus p_{n-2}\cdots p_1 g_0$ has algebraic degree $n = 2^k$ (from the monomial $p_{n-2}\cdots p_1 a_0 b_0$), giving an exact algebraic degree lower bound $\mathrm{AD}(c_{n-1}) \ge \lceil \log_2 n \rceil = k$.

Standard Kogge–Stone (1973) and Sklansky (1960) parallel-prefix adders compute $g_0,\dots,g_{n-2}$ at $\mathrm{AD} = 1$ and then apply a $\lceil \log_2(n-1)\rceil = k$-level prefix tree over $(g_i, p_i)$, yielding $\mathrm{AD} = k + 1$ ($\mathrm{AD} = 4$ for 8-bit, $\mathrm{AD} = 6$ for 32-bit).

- **Property 1 (Exact Depth-$k$ Prefix Recurrence):** Define block propagate $P(\mathrm{hi}, \mathrm{lo}) = \bigwedge_{j=\mathrm{lo}}^{\mathrm{hi}} p_j$ as a balanced binary tree ($\mathrm{AD} = \lceil \log_2(\mathrm{hi} - \mathrm{lo} + 1)\rceil$, beginning at $\mathrm{AD} = 0$) and block generate $G(\mathrm{hi}, \mathrm{lo})$ over width $W = \mathrm{hi} - \mathrm{lo} + 1$ recursively by splitting at $m = \mathrm{lo} + (2^{d-1} - 1) - 1$ where $d = \lceil \log_2(W + 1)\rceil$:
  $$G(\mathrm{hi}, \mathrm{lo}) = G(\mathrm{hi}, m + 1) \oplus \bigl(P(\mathrm{hi}, m + 1) \land G(m, \mathrm{lo})\bigr).$$
  By induction on $d$, since $m - \mathrm{lo} + 1 = 2^{d-1} - 1$ satisfies $\mathrm{AD}(G(m, \mathrm{lo})) \le d - 1$ and $\mathrm{hi} - m \le 2^{d-1}$ satisfies $\mathrm{AD}(P(\mathrm{hi}, m + 1)) \le d - 1$ and $\mathrm{AD}(G(\mathrm{hi}, m + 1)) \le d$, every carry $c_i = G(i-1, 0)$ satisfies $\mathrm{AD}(c_i) \le \lceil \log_2(i + 1)\rceil \le k$:
  - **8-bit addition (`add8_min_ad_a24_ad3.slp`):** Exact **$\mathrm{AD} = 3$** (`24 AND`, `GD = 8`), attaining the degree bound $\log_2 8 = 3$ and yielding **`AD = 99` (`GD = 344`)** for full 32-round HIGHT (**2.01x** lower AD and **2.06x** lower GD than ripple-carry HIGHT).
  - **32-bit addition (`add32_min_ad_a184_ad5.slp`):** Exact **$\mathrm{AD} = 5$** (`184 AND`, `GD = 14`), attaining the degree bound $\log_2 32 = 5$ and yielding **`AD = 120` (`GD = 360`)** for 24-round precomputed-RK LEA-128 (**4.67x** lower AD and **4.86x** lower GD than ripple-carry LEA-128, and 16.7% lower AD than `AD = 6` prefix adders).
- **Constant-Folded Key-Schedule Addition:** For $(A + C) \bmod 2^n$ with fixed constant $C > 0$ having $\mathrm{tz}(C)$ trailing zero bits, all bits $i < \mathrm{tz}(C)$ require 0 gates, bit $\mathrm{tz}(C)$ propagates carry $c_{\mathrm{tz}+1} = A_{\mathrm{tz}}$ with 0 AND gates, and every bit has $(g_i, p_i)$ at $\mathrm{AD} = 0$. In full-key ripple-carry HIGHT this reduces key-schedule ANDs from `896` (`128 × 7`) to **`459`** (**-48.8%**), and in full-key low-AD HIGHT all 128 subkeys complete at $\mathrm{AD} \le 3$ off the critical path, preserving exact **`AD = 99`** and **`GD = 344`**. In full-key ripple-carry LEA-128, trailing-zero constant folding saves `171` key-schedule ANDs (`2,805` vs. `2,976`), and full-key low-AD LEA-128 achieves **`AD = 125`** (**5.23x** lower AD than full-key ripple-carry `AD = 654`).
- **Compact Ripple-Carry Identity:** Reusing $t_i = a_i \oplus c_i$ for both $s_i = t_i \oplus b_i$ and $c_{i+1} = c_i \oplus (t_i \land (b_i \oplus c_i))$ eliminates $n - 2$ XOR gates per $n$-bit ripple adder (`add8_min_and_a7_ad7.slp`: `7 AND, 27 XOR, 34 total`; `add32_min_and_a31_ad31.slp`: `31 AND, 123 XOR, 154 total`).

### 2. Parallel-Cancelled $(J_4 - I_4)$ Factoring of NOEKEON $\Theta$ & Exact `4 AND @ AD = 2` $\Gamma$
- **Property 2a (NOEKEON $\Theta$ Parallel Cancellation):** In NOEKEON's linear mixing layer $\Theta(k, a, b, c, d)$, let $L(t) = t \oplus (t \lll 8) \oplus (t \ggg 8)$. Standard sequential evaluation computes $t_1 = L(a \oplus c)$, updates $b' = b \oplus t_1 \oplus k_1$ and $d' = d \oplus t_1 \oplus k_3$, and then computes $t_2 = L(b' \oplus d')$. Because $t_1$ cancels identically in $b' \oplus d' = b \oplus d \oplus (k_1 \oplus k_3)$, $t_1$ and $t_2$ are algebraically independent and evaluate **completely in parallel** (with $k_1 \oplus k_3$ precomputed once at depth 1), halving the linear critical-path depth of every $\Theta$ layer.
- **Property 2b ($(J_4 - I_4)$ Byte-Slice Factoring of $L$):** On each bit position $j \in \{0,\dots,7\}$ across the four bytes $(B_0, B_1, B_2, B_3)$ of a 32-bit word, $L(t)$ acts as the $4 \times 4$ matrix $J_4 - I_4$: writing $u = B_0 \oplus B_1$ and $v = B_2 \oplus B_3$ gives $y_0 = u \oplus B_3$, $y_1 = u \oplus B_2$, $y_2 = v \oplus B_1$, $y_3 = v \oplus B_0$ (**6 XORs per 4 bits = 48 XORs at depth 2** instead of 64 direct XORs — a **25% XOR reduction** at zero depth overhead, saving 544 XORs in direct mode and 1,088 XORs in indirect mode).
- **Property 2c (Exact `4 AND @ AD = 2` NOEKEON $\Gamma$):** Although the NESSIE specification expresses the 4-bit involutive S-box $\Gamma$ as two cascaded quadratic layers (4 nonlinear gates at $\mathrm{AD} = 4$), $\Gamma$ has cubic dimension 2 and 3 nonzero degree-$\le 2$ coordinate combinations, admitting exact zero-NOT **`4 AND @ AD = 2`** realizations (`14 gates @ GD = 5` and `17 gates @ GD = 4`). This halves the full 16-round NOEKEON multiplicative depth from $\mathrm{AD} = 64$ to **`AD = 32`** (direct mode) and from $\mathrm{AD} = 128$ to **`AD = 64`** (indirect mode) with zero additional AND gates.

### 3. Exact 4-Bit S-Box Multiplicative-Complexity Structure & Piccolo MDS Factoring
Aligned with the systematic classification of low-AND and low-AND-depth realizations for 4-bit S-boxes in Bilgin et al. (ToSC 2020), Goudarzi–Rivain (CHES 2016), Stoffelen (FSE 2016), and Zhang–Huang (ePrint 2023/1721):
- **RECTANGLE, NOEKEON, Piccolo, and LBlock $S_0\dots S_9$ (13 S-boxes):** All 13 bijections have non-affine dimension 4, cubic dimension 2, and a 2-dimensional quadratic output subspace (3 nonzero degree-$\le 2$ linear combinations). Every one of these 13 S-boxes attains the exact lower bound **`4 AND @ AD = 2`** simultaneously in this release (`13–14` total gates compact; `GD = 4–5` low-GD), yielding `AD = 50` for 25-round RECTANGLE-80/128, `AD = 64` for 32-round LBlock, and `AD = 88` / `109` for 25-/31-round Piccolo-80/128.
- **TWINE S-box:** Every nonzero linear combination of the four output coordinates has algebraic degree 3 (0 degree-$\le 2$ combinations, cubic dimension 4). As established in the 4-bit S-box multiplicative-complexity theory, this forces $\mathrm{MC}(S_{\text{TWINE}}) \ge 5$ and requires at least **6 AND gates** at $\mathrm{AD} = 2$. Both exact bounds are tightly achieved by the released `sbox_twine_a5_ad3_g20_gd7.slp` / `sbox_twine_a5_ad3_g21_gd6.slp` (`5 AND @ AD = 3`) and `sbox_twine_a6_ad2_g21_gd6.slp` / `sbox_twine_a6_ad2_g22_gd5.slp` (`6 AND @ AD = 2`). Dead-gate elimination in the final round of the TWINE key schedule also removes 1 unused S-box in TWINE-80 (`357` active S-boxes: `1,785` / `2,142` ANDs) and 2 unused S-boxes in TWINE-128 (`391` active S-boxes: `1,955` / `2,346` ANDs).
- **Piccolo MDS Matrix $M = \mathrm{circ}(2, 3, 1, 1)$ over $\mathrm{GF}(2^4)/(x^4 + x + 1)$:** Direct bit-matrix evaluation requires 72 XOR gates per $F$-function. In line with low-XOR linear straight-line programs for MDS matrices (Kranz et al., ToSC 2017), the released Piccolo circuits use a **48-XOR** compact SLP (**-33.3% XORs**) for the compact variants and an exact **52-XOR, depth-3** algebraic factoring (**-27.8% XORs** at minimum depth 3, writing $y_0 = 2(a \oplus b) \oplus (b \oplus (c \oplus d))$ and cyclic shifts with 1-XOR multiplication by $2$) for the low-GD variants, cutting full Piccolo-80/128 gate depth by 77 and 95 levels respectively.

---

## Verified Circuit Metrics (Programmatically Generated from `circuits/index.json`)

### Family 1: ISO/IEC 29192-2 ARX Block Ciphers (`LEA-128` & `HIGHT` — Zero-NOT)

| Circuit File | Cipher / Variant | Inputs | Outputs | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lea128_rk_min_and_a2232_ad560.slp` | LEA-128 24-round (precomputed RK, min-AND ripple) | 3200 | 128 | **2,232** | 13,464 | 0 | 15,696 | 1749 | **560** |
| `lea128_rk_min_ad_a13248_ad120.slp` | LEA-128 24-round (precomputed RK, exact AD=5 prefix) | 3200 | 128 | **13,248** | 14,832 | 0 | 28,080 | 360 | **120** |
| `lea128_full_min_and_a5037_ad654.slp` | LEA-128 24-round (full 128-bit key, min-AND constant-folded) | 256 | 128 | **5,037** | 14,698 | 4,603 | 24,338 | 1800 | **654** |
| `lea128_full_min_ad_a23271_ad125.slp` | LEA-128 24-round (full 128-bit key, exact AD=5 prefix) | 256 | 128 | **23,271** | 21,392 | 2,441 | 47,104 | 374 | **125** |
| `hight_rk_min_and_a924_ad199.slp` | HIGHT 32-round (precomputed WK+SK, min-AND ripple) | 1152 | 64 | **924** | 6,668 | 0 | 7,592 | 708 | **199** |
| `hight_rk_min_ad_a3168_ad99.slp` | HIGHT 32-round (precomputed WK+SK, exact AD=3 prefix) | 1152 | 64 | **3,168** | 6,536 | 0 | 9,704 | 344 | **99** |
| `hight_full_min_and_a1383_ad199.slp` | HIGHT 32-round (full 128-bit key, min-AND constant-folded) | 192 | 64 | **1,383** | 6,878 | 664 | 8,925 | 708 | **199** |
| `hight_full_min_ad_a3936_ad99.slp` | HIGHT 32-round (full 128-bit key, exact AD=3 prefix) | 192 | 64 | **3,936** | 7,189 | 510 | 11,635 | 344 | **99** |

### Family 2: Lightweight 4-Bit S-Box Block Ciphers (`RECTANGLE`, `TWINE`, `LBlock`, `NOEKEON`, `Piccolo` — Zero-NOT)

| Circuit File | Cipher / Variant | Inputs | Outputs | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rectangle80_compact_a2000_ad50.slp` | RECTANGLE-80 25-round (compact, 4A@AD2 S-box) | 144 | 64 | **2,000** | 5,935 | 1,178 | 9,113 | 152 | **50** |
| `rectangle80_min_gd_a2000_ad50.slp` | RECTANGLE-80 25-round (min-GD, 4A@AD2 GD5 S-box) | 144 | 64 | **2,000** | 6,435 | 1,178 | 9,613 | 127 | **50** |
| `rectangle128_compact_a2400_ad50.slp` | RECTANGLE-128 25-round (compact, 4A@AD2 S-box) | 192 | 64 | **2,400** | 7,244 | 1,636 | 11,280 | 152 | **50** |
| `rectangle128_min_gd_a2400_ad50.slp` | RECTANGLE-128 25-round (min-GD, 4A@AD2 GD5 S-box) | 192 | 64 | **2,400** | 7,844 | 1,636 | 11,880 | 127 | **50** |
| `twine80_min_and_a1785_ad73.slp` | TWINE-80 36-round (min-AND, 5A@AD3 S-box) | 144 | 64 | **1,785** | 7,121 | 814 | 9,720 | 289 | **73** |
| `twine80_min_ad_a2142_ad72.slp` | TWINE-80 36-round (min-AD, 6A@AD2 GD5 S-box) | 144 | 64 | **2,142** | 7,478 | 814 | 10,434 | 252 | **72** |
| `twine128_min_and_a1955_ad73.slp` | TWINE-128 36-round (min-AND, 5A@AD3 S-box) | 192 | 64 | **1,955** | 7,685 | 906 | 10,546 | 289 | **73** |
| `twine128_min_ad_a2346_ad72.slp` | TWINE-128 36-round (min-AD, 6A@AD2 GD5 S-box) | 192 | 64 | **2,346** | 8,076 | 906 | 11,328 | 252 | **72** |
| `lblock_compact_a1272_ad64.slp` | LBlock 32-round (compact, 4A@AD2 S0..S9) | 144 | 64 | **1,272** | 4,044 | 1,248 | 6,564 | 241 | **64** |
| `lblock_min_gd_a1272_ad64.slp` | LBlock 32-round (min-GD, 4A@AD2 GD5 S0..S9) | 144 | 64 | **1,272** | 4,255 | 1,228 | 6,755 | 217 | **64** |
| `noekeon_direct_compact_a2048_ad32.slp` | NOEKEON Direct-Key 16-round (compact, 4A@AD2 Gamma + parallel Theta) | 256 | 128 | **2,048** | 10,718 | 2,050 | 14,816 | 165 | **32** |
| `noekeon_direct_min_gd_a2048_ad32.slp` | NOEKEON Direct-Key 16-round (min-GD, 4A@AD2 GD4 Gamma + parallel Theta) | 256 | 128 | **2,048** | 12,254 | 2,050 | 16,352 | 149 | **32** |
| `noekeon_indirect_compact_a4096_ad64.slp` | NOEKEON Indirect-Key 16+16-round (compact, 4A@AD2 Gamma + parallel Theta) | 256 | 128 | **4,096** | 18,684 | 4,100 | 26,880 | 313 | **64** |
| `noekeon_indirect_min_gd_a4096_ad64.slp` | NOEKEON Indirect-Key 16+16-round (min-GD, 4A@AD2 GD4 Gamma + parallel Theta) | 256 | 128 | **4,096** | 21,756 | 4,100 | 29,952 | 281 | **64** |
| `piccolo80_compact_a1600_ad88.slp` | Piccolo-80 25-round (compact, 4A@AD2 S-box + 48-XOR MDS) | 144 | 64 | **1,600** | 6,090 | 1,974 | 9,664 | 378 | **88** |
| `piccolo80_min_gd_a1600_ad88.slp` | Piccolo-80 25-round (min-GD, 4A@AD2 GD4 S-box + depth-3 52-XOR MDS) | 144 | 64 | **1,600** | 7,090 | 1,574 | 10,264 | 301 | **88** |
| `piccolo128_compact_a1984_ad109.slp` | Piccolo-128 31-round (compact, 4A@AD2 S-box + 48-XOR MDS) | 192 | 64 | **1,984** | 7,472 | 2,512 | 11,968 | 468 | **109** |
| `piccolo128_min_gd_a1984_ad109.slp` | Piccolo-128 31-round (min-GD, 4A@AD2 GD4 S-box + depth-3 52-XOR MDS) | 192 | 64 | **1,984** | 8,712 | 2,016 | 12,712 | 373 | **109** |

### Family 3: Standalone Zero-NOT 4-Bit S-Boxes (20 Circuits) & Modular Adders (4 Circuits)

| Circuit File | Primitive | Inputs | Outputs | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sbox_rectangle_a4_ad2_g13_gd6.slp` | RECTANGLE S-box | 4 | 4 | **4** | 7 | 2 | 13 | 6 | **2** |
| `sbox_rectangle_a4_ad2_g14_gd5.slp` | RECTANGLE S-box | 4 | 4 | **4** | 8 | 2 | 14 | 5 | **2** |
| `sbox_noekeon_a4_ad2_g14_gd5.slp` | NOEKEON Gamma S-box | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |
| `sbox_noekeon_a4_ad2_g17_gd4.slp` | NOEKEON Gamma S-box | 4 | 4 | **4** | 10 | 3 | 17 | 4 | **2** |
| `sbox_piccolo_a4_ad2_g14_gd5.slp` | Piccolo S-box | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |
| `sbox_piccolo_a4_ad2_g15_gd4.slp` | Piccolo S-box | 4 | 4 | **4** | 8 | 3 | 15 | 4 | **2** |
| `sbox_twine_a5_ad3_g20_gd7.slp` | TWINE S-box | 4 | 4 | **5** | 13 | 2 | 20 | 7 | **3** |
| `sbox_twine_a5_ad3_g21_gd6.slp` | TWINE S-box | 4 | 4 | **5** | 14 | 2 | 21 | 6 | **3** |
| `sbox_twine_a6_ad2_g21_gd6.slp` | TWINE S-box | 4 | 4 | **6** | 13 | 2 | 21 | 6 | **2** |
| `sbox_twine_a6_ad2_g22_gd5.slp` | TWINE S-box | 4 | 4 | **6** | 14 | 2 | 22 | 5 | **2** |
| `sbox_lblock_s0_a4_ad2_g14_gd5.slp` | LBlock S0 | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |
| `sbox_lblock_s1_a4_ad2_g14_gd6.slp` | LBlock S1 | 4 | 4 | **4** | 9 | 1 | 14 | 6 | **2** |
| `sbox_lblock_s2_a4_ad2_g14_gd6.slp` | LBlock S2 | 4 | 4 | **4** | 9 | 1 | 14 | 6 | **2** |
| `sbox_lblock_s3_a4_ad2_g14_gd7.slp` | LBlock S3 | 4 | 4 | **4** | 7 | 3 | 14 | 7 | **2** |
| `sbox_lblock_s4_a4_ad2_g14_gd5.slp` | LBlock S4 | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |
| `sbox_lblock_s5_a4_ad2_g14_gd6.slp` | LBlock S5 | 4 | 4 | **4** | 9 | 1 | 14 | 6 | **2** |
| `sbox_lblock_s6_a4_ad2_g14_gd7.slp` | LBlock S6 | 4 | 4 | **4** | 7 | 3 | 14 | 7 | **2** |
| `sbox_lblock_s7_a4_ad2_g14_gd5.slp` | LBlock S7 | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |
| `sbox_lblock_s8_a4_ad2_g14_gd6.slp` | LBlock S8 | 4 | 4 | **4** | 9 | 1 | 14 | 6 | **2** |
| `sbox_lblock_s9_a4_ad2_g14_gd5.slp` | LBlock S9 | 4 | 4 | **4** | 7 | 3 | 14 | 5 | **2** |

| Circuit File | Cipher / Variant | Inputs | Outputs | AND | XOR | XNOR | Total Gates | GD | AD |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `add8_min_and_a7_ad7.slp` | 8-bit modular adder (min-AND ripple, 7A @ AD=7) | 16 | 8 | **7** | 27 | 0 | 34 | 20 | **7** |
| `add8_min_ad_a24_ad3.slp` | 8-bit modular adder (exact depth-3 prefix, AD=3) | 16 | 8 | **24** | 26 | 0 | 50 | 8 | **3** |
| `add32_min_and_a31_ad31.slp` | 32-bit modular adder (min-AND ripple, 31A @ AD=31) | 64 | 32 | **31** | 123 | 0 | 154 | 92 | **31** |
| `add32_min_ad_a184_ad5.slp` | 32-bit modular adder (exact depth-5 prefix, AD=5) | 64 | 32 | **184** | 142 | 0 | 326 | 14 | **5** |

---

## Prior-Art Context & Catalog Gap Verification

- **Public Boolean Circuit Repositories (checked 2026-12-14):** Neither `usnistgov/Circuits` (`master`) nor `nigelsmart.github.io/MPC-Circuits` (Bristol Fashion) contains Boolean circuits for LEA, HIGHT, RECTANGLE, TWINE, LBlock, NOEKEON, or Piccolo.
- **4-Bit S-Box Multiplicative Complexity & Low-AND Literature:**
  - B. Bilgin, L. De Meyer, S. Duval, I. Levi, F.-X. Standaert, *"Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking"*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2020, Issue 1, pp. 144–184 (`https://doi.org/10.46586/TOSC.V2020.I1.144-184`).
  - D. Goudarzi, M. Rivain, *"On the Multiplicative Complexity of Boolean Functions and Bitsliced Higher-Order Masking"*, CHES 2016 / IACR ePrint `2016/557` (`https://eprint.iacr.org/2016/557`).
  - K. Stoffelen, FSE 2016 (LNCS 9783, pp. 140–160) and F. Zhang, Z. Huang, IACR ePrint `2023/1721` (`https://eprint.iacr.org/2023/1721`), studying 4-bit S-box multiplicative complexity, gate count, and circuit depth (including Piccolo and RECTANGLE).
- **Linear-Layer MDS Straight-Line Programs & Parallel-Prefix Adders:**
  - T. Kranz, G. Leander, K. Stoffelen, F. Wiemer, *"Shorter Linear Straight-Line Programs for MDS Matrices"*, IACR ToSC 2017(4) / IACR ePrint `2017/1151` (`https://eprint.iacr.org/2017/1151`).
  - J. Sklansky (IRE Trans. Electron. Comput., 1960), P. M. Kogge & H. S. Stone (IEEE Trans. Comput., 1973), R. E. Ladner & M. J. Fischer (JACM, 1980), and R. P. Brent & H. T. Kung (IEEE Trans. Comput., 1982).
- **Cipher Specifications & Official KAT Sources:**
  - **LEA-128:** D. Hong, J.-K. Lee, D.-C. Kim, D. Kwon, K. H. Ryu, D.-G. Lee, *"LEA: A 128-Bit Block Cipher for Fast Encryption on Common Processors"*, WISA 2013 (LNCS 8267, pp. 3–27); ISO/IEC 29192-2:2019 (KS X 3246).
  - **HIGHT:** D. Hong et al., *"HIGHT: A New Block Cipher Suitable for Low-Resource Device"*, CHES 2006 (LNCS 4249, pp. 46–59); ISO/IEC 29192-2:2019.
  - **RECTANGLE:** W. Zhang, Z. Bao, D. Lin, V. Rijmen, B. Yang, I. Verbauwhede, *"RECTANGLE: A bit-slice lightweight block cipher suitable for multiple platforms"*, Science China Information Sciences, Vol. 58, 122103:1–15, 2015 (IACR ePrint `2014/084`); FELICS test vectors.
  - **TWINE:** T. Suzaki, K. Minematsu, S. Morioka, E. Kobayashi, *"TWINE: A Lightweight Block Cipher for Multiple Platforms"*, SAC 2012 (LNCS 7707, pp. 339–354).
  - **LBlock:** W. Wu, L. Zhang, *"LBlock: A Lightweight Block Cipher"*, ACNS 2011 (LNCS 6715, pp. 327–344; revised S-box tables in IACR ePrint `2011/345`).
  - **NOEKEON:** J. Daemen, M. Peeters, G. Van Assche, V. Rijmen, *"NESSIE Proposal: NOEKEON"*, First Open NESSIE Workshop, 2000; NESSIE / LibTomCrypt test vectors.
  - **Piccolo:** K. Shibutani, T. Isobe, H. Hiwatari, A. Mitsuda, T. Akishita, T. Shirai, *"Piccolo: An Ultra-Lightweight Blockcipher"*, CHES 2011 (LNCS 6917, pp. 342–357).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (standard library only):

```bash
sha256sum -c SHA256SUMS
python3 verify_iso_lwc_circuits.py
```

The verifier independently checks for all 50 `.slp` circuits:
1. Pure `{AND, XOR, XNOR}` basis compliance (**0 NOT gates**, **0 dead gates**, distinct gate inputs, strict topological ordering) and exact programmatic match against `circuits/index.json`.
2. Exhaustive truth-table verification (`16/16` for all 20 4-bit S-boxes; `65,536/65,536` for both 8-bit adders).
3. Official published Known Answer Tests (KATs) across all seven cipher families.
4. **128 independent random test vectors** per full-cipher circuit and 32-bit adder.
5. **Fail-closed last-gate mutation control** on every circuit (confirming that flipping the final gate causes verification to fail).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T06:28:59Z`
- **Strongest Prior Published Record Checked:** No published classical {AND,XOR,XNOR} gate-level netlist with exact AND-count, AND-depth and gate-depth was found for full LEA-128, HIGHT, RECTANGLE, TWINE, LBlock, NOEKEON or Piccolo. The closest related work is quantum and reversible: Jang et al., ePrint 2024/1221 (depth-optimized quantum circuits for HIGHT and LEA, measured in Toffoli/T-depth); Baksi–Jang et al., QIP 2021 (quantum RECTANGLE/KNOT); and arXiv 2305.01269 (quantum LBlock). These use metrics that can't be compared directly, because they include uncomputation in a Toffoli/CNOT basis. The S-box-level results (4 AND at AND-depth 2 for 13 S-boxes; MC 5 for TWINE) agree with Stoffelen FSE 2016 and Bilgin et al. ToSC 2020, which the README cites. Depth-optimized MPC adders (ShallowCC, SynCirc) are related to the log2(n) AND-depth adder construction.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2024/1221 (Jang, Oh, Lee, Kim, Seo — Depth Optimized Quantum Circuits for HIGHT and LEA)
  - https://eprint.iacr.org/2020/640 (quantum Speck/ARX circuits, extensible to LEA/HIGHT/CHAM)
  - https://core.ac.uk/works/154732041 (Baksi, Jang et al. — Quantum Implementation and Resource Estimates for RECTANGLE and KNOT, QIP 2021)
  - https://arxiv.org/pdf/2305.01269 (Quantum Circuit Implementation and Resource Analysis of LBlock and LiCi)
  - https://link.springer.com/doi/10.1007/978-3-319-45741-3_5 (ShallowCC depth-optimized MPC adders)
  - https://encrypto.de/papers/PSSSY26.pdf (SynCirc, IEEE TC'26, depth-optimized MPC adders)
  - https://doi.org/10.46586/TOSC.V2020.I1.144-184 (Bilgin et al., ToSC 2020, low-AND-depth 4-bit S-boxes)
  - https://eprint.iacr.org/2016/557 (Goudarzi–Rivain, CHES 2016)
<!-- VERIFYHASH_PRIOR_ART_END -->
