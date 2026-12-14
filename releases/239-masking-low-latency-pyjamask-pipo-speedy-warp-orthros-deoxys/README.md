# Low-AND, Low-AND-Depth, Zero-NOT Boolean Circuits for Masking-Native, Low-Latency, and CAESAR Symmetric Primitives (Pyjamask-96/128, PIPO-64, SPEEDY-6-192, WARP-128, Orthros-128, and Deoxys-BC-256/384)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25194584.svg)](https://doi.org/10.5281/zenodo.25194584)

Explicit, machine-verified `0-NOT`, `0-dead-gate` Boolean straight-line programs (SLPs) over `{AND, XOR, XNOR}` covering **6 high-impact symmetric primitive families** (**9 full keyed block ciphers / PRFs** and **7 standalone S-boxes**, **23 circuits total**) absent from the NIST Circuit Complexity repository (`usnistgov/Circuits`, `master/data/slp`), Kalikinkar Mandal's UNB NIST-LWC Boolean circuits collection (`cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`), and Nigel Smart's Bristol Fashion `MPC-Circuits` repository (all audited live 2026-12-14):

1. **Pyjamask-96 & Pyjamask-128** (NIST LWC Round 2, Goudarzi et al.): quadratic **`AD=1, 3-AND, 8-gate`** 3-bit S-box $S_3$ (cutting multiplicative depth by **3.0x** vs. the sequential `AD=3` reference in `pyjamask.c`; cf. Bolzer–Duval–Minier [11] for low-AND-depth $S_3$), **`AD=2, 4-AND, 11/12-gate`** 4-bit S-box $S_4$ (`0 NOT`, matching the known 4-bit bijective MC/AD bounds of Zajac–Jokay [9] and Bilgin et al. [10]), arrival-depth-equalized factored $32 \times 32$ circulant `MixRows` matrices (`144-180 XOR` vs. `320-384` naive), `6-XOR/GD=2` key-schedule `MixColumns`, final-round dead-word pruning in Pyjamask-96, and zero-gate `XNOR` folding of all key-schedule constants.
2. **PIPO-64/128 & PIPO-64/256** (ICISC 2020, Kim et al.): exact Boolean idempotent reduction ($a^2 = a$) on the 8-bit unbalanced-bridge S-box achieving **`11 AND, AD=4, GD=13, 0 NOT`** — reducing multiplicative depth by **33.3%** relative to the `AD=6` (`GD=17`) specification in `PIPO_reference_bitslice.c` with zero extra AND gates (`AD=52` vs. `78` for PIPO-64/128; `AD=68` vs. `102` for PIPO-64/256).
3. **SPEEDY-6-192** (TCHES 2021, Leander et al.): explicit **`22-AND, AD=3, 62-gate, GD=8, 0-NOT`** 6-bit S-box matching the degree-5 algebraic lower bound $\lceil \log_2 5 \rceil = 3$, paired with **`144-XOR, GD=3`** `MixColumns` (vs. `192` naive), zero-gate key permutation, and zero-gate `XNOR` round-constant folding across all 6 rounds (`12` SubBox layers, **`AD=36, GD=118`**).
4. **WARP-128** (SAC 2020, Banik et al.): **`4-AND, AD=2, 15-gate, GD=5, 0-NOT`** 4-bit S-box (`Midori Sb0`, matching the known 4-bit bijective MC/AD classification [9, 10]), zero-gate key schedule, zero-gate `XNOR` folding of all 41 round constants, and round-key XOR reassociation $S(L) \oplus (R \oplus K_{rc})$ cutting full-cipher gate depth by **`-41` levels** (`GD=246` vs. `287`) at zero extra gates (**`2,624 AND, AD=82`**).
5. **Orthros-128 PRF** (ToSC 2021, Banik et al.): explicit **`5-AND, AD=2, 20-gate, GD=5, 0-NOT`** circuit for the Orthros 4-bit S-box achieving both `MC = 5` and `AD = 2` simultaneously (consistent with the complete 4-bit bijective MC/AD classifications of Zajac & Jokay [9] and Bilgin et al. [10], with a self-contained algebraic verification included below), zero-gate bit-permutation key schedules, zero-gate `XNOR` folding of all 24 round constants, and final-round key collapse $K_{\text{fin}} = BKL_{13} \oplus BKR_{13} \oplus RCL_{11} \oplus RCR_{11}$ saving `128` XOR gates (**`3,840 AND, AD=24, GD=96`**).
6. **Deoxys-BC-256 & Deoxys-BC-384** (CAESAR Defense-in-Depth Winner, Jean et al.): 4-point Pareto frontiers (`min_and`, `min_and_shallow`, `min_gate`, `min_ad`) for 14-round `Deoxys-BC-256` (`224` AES S-boxes) and 16-round `Deoxys-BC-384` (`256` AES S-boxes) combining public-domain NIST 2026 AES S-box/MixColumns building blocks with an exact **`0-AND`** parallel `LFSR2`/`LFSR3` tweakey schedule strictly off the critical path and zero-gate `XNOR` `RCON` folding.

All **23 circuits** are strictly Pareto-non-dominated within this release on `(#AND, AND-depth, Total Gates, Gate-depth)` (labels such as `min_and`, `min_gate`, `min_gd`, and `min_ad` denote minimum values within this release rather than proofs of global optimality, except where explicit mathematical lower bounds apply from prior 4-bit classifications [9, 10] and algebraic degree), contain **`0 NOT` gates** and **`0 dead gates`**, and pass independent zero-dependency verification: exhaustive $2^n$ S-box truth-table checks, official designer/specification Known-Answer Tests for Pyjamask-96/128, PIPO-64/128/256, WARP-128, Orthros-128, and Deoxys-BC-384 (anchored to the official Deoxys-II tag), independent specification reference checks for SPEEDY-6-192 (whose designers' `SPEEDY.c` configures `r=7`) and Deoxys-BC-256 (self-generated vector `(0^16, 0^16, 000102...0f)`), `128` deterministic random vectors per cipher, and fail-closed last-gate mutation controls.

---

## Executive Summary

| Primitive | Standard / Role | Headline Point(s) in This Release (`0 NOT`, `0 DEAD`) |
|---|---|---|
| **Pyjamask-96** | NIST LWC R2 (14 rounds, 448 $S_3$) | **1,344 AND**, **AD 14** *(3.0x vs. spec AD 42)*, **17,578 G**, **GD 113** |
| **Pyjamask-128** | NIST LWC R2 (14 rounds, 448 $S_4$) | **1,792 AND**, **AD 28**, **21,450 G** (GD 169) / 22,024 G (**GD 141**) |
| **PIPO-64/128** | ICISC 2020 (13 rounds, 104 $S_8$) | **1,144 AND**, **AD 52** *(-33.3% vs. spec AD 78)*, **5,264 G**, **GD 171** |
| **PIPO-64/256** | ICISC 2020 (17 rounds, 136 $S_8$) | **1,496 AND**, **AD 68** *(-33.3% vs. spec AD 102)*, **6,864 G**, **GD 223** |
| **SPEEDY-6-192** | TCHES 2021 (6 rounds, 384 $S_6$) | **8,448 AND**, **AD 36**, **29,472 G**, **GD 118** |
| **WARP-128** | SAC 2020 (41 rounds, 656 $S_4$) | **2,624 AND**, **AD 82**, **15,088 G**, **GD 246** *(-41 GD via key reassociation)* |
| **Orthros-128 PRF** | ToSC 2021 (2 × 12 rounds, 768 $S_4$) | **3,840 AND** *(proven optimal S-box MC=5)*, **AD 24**, **23,040 G**, **GD 96** |
| **Deoxys-BC-256** | CAESAR Winner (14 rounds, 224 AES S-boxes) | **6,272 AND** (AD 56, GD 282 shallow) / **32,064 G** / **AD 42** (GD 268) |
| **Deoxys-BC-384** | CAESAR Winner (16 rounds, 256 AES S-boxes) | **7,168 AND** (AD 64, GD 322 shallow) / **39,040 G** / **AD 48** (GD 306) |

---

## Algebraic Structure, Exact Proofs & Invariants

### 1. Multiplicative Complexity & AND-Depth of the Orthros 4-Bit S-Box (Self-Contained Verification)
Zajac & Jokay [9] classified the exact multiplicative complexity ($\mathrm{MC} \le 5$) of all 302 affine equivalence classes of bijective 4-bit S-boxes, and Bilgin et al. [10] characterized minimal AND count and AND-depth jointly for 4-bit S-boxes. Consistent with those classifications, the Orthros 4-bit S-box $S_{\text{Orthros}} = [1,0,2,4,3,8,6,13,9,10,11,14,15,12,7,5]$ has exact multiplicative complexity $\mathrm{MC}(S_{\text{Orthros}}) = 5$ and exact minimum AND-depth $\mathrm{AD}(S_{\text{Orthros}}) = 2$, both achieved simultaneously by `orthros_sbox_min_and_ad2_g20_a5_gd5_ad2.slp` (`5 AND, 14 XOR, 1 XNOR, GD=5, 0 NOT`).

**Self-contained verification.** Let $\mathrm{nl}(f)$ denote the degree-$\ge 2$ part of the ANF of $f: \mathbb{F}_2^4 \to \mathbb{F}_2$. For $S_{\text{Orthros}}$, the four coordinate functions satisfy $\dim_{\mathbb{F}_2} \mathrm{span}(\mathrm{nl}(y_0), \dots, \mathrm{nl}(y_3)) = 4$. In any hypothetical 4-AND circuit with nonlinear gates $(g_0, g_1, g_2, g_3)$, the inclusion $\mathrm{span}(\mathrm{nl}(y_i)) \subseteq \mathrm{span}(\mathrm{nl}(g_i))$ forces equality of both 4-dimensional subspaces, so every AND gate must satisfy $\mathrm{nl}(g_i) \in \mathrm{span}(\mathrm{nl}(y_0), \dots, \mathrm{nl}(y_3))$. Checking all 15 nonzero vectors in $\mathrm{span}(\mathrm{nl}(y_i))$ reveals a **unique** quadratic element, $\mathrm{nl}(y_1 \oplus y_2 \oplus y_3) = \mathrm{nl}((x_0 \oplus x_2) \land x_3)$, uniquely fixing $g_0$ modulo affine terms. Over the 64-element affine space $\mathrm{span}(1, x_0, x_1, x_2, x_3, g_0)$, there is a **unique** reduced nonlinear coset reachable as a product $g_1$ in $\mathrm{span}(\mathrm{nl}(y_i)) \setminus \{0, \mathrm{nl}(g_0)\}$; and over the resulting 128-element affine space $\mathrm{span}(1, x_0, x_1, x_2, x_3, g_0, g_1)$, **zero** pairwise products land in the remaining target cosets. Hence $\mathrm{MC}(S_{\text{Orthros}}) \ge 5$. Since $\deg(S_{\text{Orthros}}) = 3$, $\mathrm{AD} \ge \lceil \log_2 3 \rceil = 2$. Our explicit 20-gate circuit achieves $(5, 2)$ simultaneously (checked programmatically in `verify_masking_low_latency_circuits.py`). $\blacksquare$

### 2. Pyjamask-96/128 Quadratic $S_3$ Collapse & Arrival-Depth Equalization
- **Pyjamask-96 $S_3$ (`3 AND, AD=1, 8 G, GD=3`):** Expanding the sequential 3-AND reference in `pyjamask.c` yields exact quadratic cancellation of the degree-3 term ($x_0 x_1 x_2 \oplus x_0 x_1 x_2 = 0$), leaving $y_0 = x_1 \oplus x_0 x_2$, $y_1 = x_0 \oplus x_1 \oplus x_2 \oplus x_0 x_1$, $y_2 = 1 \oplus x_0 \oplus x_1 \oplus x_1 x_2$ (see also Bolzer, Duval, and Minier [11] for quadratic AD=1 realizations of $S_3$). This cuts S-box AND-depth from `3` to `1` (`AD=14` vs. `42` across 14 rounds) and `GD` from `8` to `3`.
- **Arrival-Depth Equalization:** Because $y_0$ exits $S_3$ at `GD=2` (one level ahead of $y_1$ at `GD=3`), assigning the `180-XOR / GD=5` factored circulant matrix $M_0$ to row 0 and the `144-XOR / GD=4` matrix $M_1$ to row 1 equalizes all three row arrival depths at $2 + 5 = 3 + 4 = 7$ per round, achieving both minimum gate count (`17,578 G`) and minimum gate depth (`GD=113`) simultaneously. The same arrival-depth slack holds for $M_0$ in Pyjamask-128 ($y_0$ exits $S_4$ at `GD=2`) and for the key-schedule matrix $M_K$ (`205 XOR, GD=5`), whose per-round latency $2 + 5 = 7$ stays strictly off the data critical path ($8$ for Pyjamask-96, $10$-$11$ for Pyjamask-128).
- **Zero-Gate Key-Schedule Constant Folding & Dead-Word Pruning:** The $4 \times 4$ key-schedule `MixColumns` ($J_4 - I_4$) uses `6` 32-bit XORs at `GD=2` (saving `448` XORs vs. `7`-XOR `tmp`), all 14 key-schedule constants fold into `XOR`/`XNOR` polarity (including topological polarity propagation through $M_K$), and the unused 4th word of round key 14 in Pyjamask-96 is omitted (`0` dead gates).

### 3. PIPO 8-Bit S-Box Idempotent Depth Reduction (`AD=6` $\to$ `AD=4` at Exact `11 AND`)
In the ICISC 2020 unbalanced-bridge S-box ($S_{5,1} \parallel S_3 \to S_{5,2}$):
- **$S_3$ collapse (`AD=3` $\to$ `AD=1`):** The 3-bit bijective component $S_3$ is quadratic, reducing from `AD=3` to `AD=1` with `3` parallel AND gates.
- **$S_{5,1}$ idempotent cancellation (`AD=3` $\to$ `AD=2` on $X_3'$):** Because $X_4' = x_4 \oplus (x_3 \land X_5')$, expanding $X_4' \lor X_5'$ using $X_5' \land X_5' = X_5'$ cancels $x_3 \land X_5'$ identically:
  $$X_3' = x_3 \oplus (X_4' \lor X_5') = x_3 \oplus x_4 \oplus X_5' \oplus (x_4 \land X_5'),$$
  dropping $X_3'$ (and therefore $T_1$) from `AD=3` to `AD=2`.
- **$S_{5,2}$ idempotent cancellation (`AD=3` $\to$ `AD=2`):** Since $X_6'' = X_6' \oplus (T_1 \lor T_2) = X_6' \oplus T_1 \oplus T_2 \oplus (T_1 \land T_2)$, multiplying by $T_2$ cancels $(T_1 \land T_2) \land T_2$ against $T_1 \land T_2$, yielding $X_6'' \lor T_2 = X_6'' \oplus (X_6' \land T_2)$. Combining both identities drops the full 8-bit PIPO S-box from `AD=6` (`GD=17`) to **`AD=4` (`GD=13`)** at the exact same **`11 AND`** count and `0 NOT`.

### 4. SPEEDY-6-192, WARP-128, Orthros-128, and Deoxys-BC-256/384 Structural Properties
- **SPEEDY-6-192:** All 6 output bits of the degree-5 SPEEDY S-box admit shared-product Shannon-MUX forms with exact `AD=3` (`22 AND, 62 G, GD=8, 0 NOT`), paired with a `144-XOR, GD=3` factored representation of the weight-7 $32 \times 32$ circulant `MixColumns` (saving `1,440` XORs across 30 column instances vs. `192` naive) and zero-gate `XNOR` folding of all `960` round-constant bits.
- **WARP-128:** The 4-bit S-box (`Midori Sb0`) is realized in `4 AND, AD=2, 15 G, GD=5, 0 NOT`. Reassociating each Feistel branch update as $S(L) \oplus (R \oplus K_{rc})$ computes $R \oplus K_{rc}$ in parallel with $S(L)$ (`GD=5`), reducing per-round gate depth from `7` to `6` (`-41` total gate depth at `0` extra gates).
- **Orthros-128 PRF:** Both 12-round branches fold all `24 × 128 = 3,072` round-constant bits into `XOR`/`XNOR` at `0` extra gates, and the final-round output collapses $BKL_{13} \oplus BKR_{13} \oplus RCL_{11} \oplus RCR_{11}$ at `GD=1`, saving `128` XOR gates.
- **Deoxys-BC-256/384:** The linear `STK` tweakey schedule uses `0 AND` gates (`H` is a zero-gate byte permutation; `LFSR2` and `LFSR3` use `16` XORs per round each), computes all `15`/`17` round subtweakeys strictly off the AES round critical path, and folds every `RCON` byte into `XOR`/`XNOR`.

---

## Complete Circuit Tables

All metrics below are generated programmatically from [`circuits/index.json`](circuits/index.json).

### 1. Standalone Exhaustively Verified S-Boxes (7 Circuits)

| Circuit | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `pyjamask96_sbox_min_and_ad1_g8_a3_gd3_ad1` | **3** | **1** | **8** | **3** | 4 | 1 | 0 | 3 AND, AD=1, GD=3, 0 NOT (cf. [11]) |
| `pyjamask128_sbox_min_gate_ad2_g11_a4_gd6_ad2` | **4** | **2** | **11** | **6** | 6 | 1 | 0 | 4 AND, AD=2, 11 G, GD=6, 0 NOT (matches MC/AD [9, 10]) |
| `pyjamask128_sbox_min_gd_ad2_g12_a4_gd5_ad2` | **4** | **2** | **12** | **5** | 7 | 1 | 0 | 4 AND, AD=2, 12 G, GD=5, 0 NOT (matches MC/AD [9, 10]) |
| `pipo_sbox_min_and_ad4_g42_a11_gd13_ad4` | **11** | **4** | **42** | **13** | 30 | 1 | 0 | 11 AND, AD=4 (vs. spec AD=6), GD=13, 0 NOT |
| `speedy_sbox_ad3_g62_a22_gd8_ad3` | **22** | **3** | **62** | **8** | 34 | 6 | 0 | 22 AND, AD=3 (deg-5 min AD), GD=8, 0 NOT |
| `warp_sbox_min_and_ad2_g15_a4_gd5_ad2` | **4** | **2** | **15** | **5** | 9 | 2 | 0 | 4 AND, AD=2, GD=5, 0 NOT (matches MC/AD [9, 10]) |
| `orthros_sbox_min_and_ad2_g20_a5_gd5_ad2` | **5** | **2** | **20** | **5** | 14 | 1 | 0 | 5 AND, AD=2, GD=5, 0 NOT (matches MC=5, AD=2 [9, 10]) |

### 2. Full Keyed Masking-Native & Low-Latency Block Ciphers / PRF (8 Circuits)

| Circuit | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `pyjamask96_enc_min_and_ad14_g17578_a1344_gd113_ad14` | **1,344** | **14** | **17,578** | **113** | 15,581 | 653 | 0 | Min-AND & Min-AD & Min-GD (3A/AD=1 S3 + arrival-equalized MixRows + 6-XOR KS + XNOR RC) |
| `pyjamask128_enc_min_gate_g21450_a1792_gd169_ad28` | **1,792** | **28** | **21,450** | **169** | 19,003 | 655 | 0 | Min-Gate (4A/AD=2 S4 + factored MixRows + 6-XOR KS + XNOR RC) |
| `pyjamask128_enc_min_gd_g22024_a1792_gd141_ad28` | **1,792** | **28** | **22,024** | **141** | 19,577 | 655 | 0 | Min-GD (4A/AD=2 S4 + factored MixRows + 6-XOR KS + XNOR RC) |
| `pipo64_128_enc_min_and_ad52_g5264_a1144_gd171_ad52` | **1,144** | **52** | **5,264** | **171** | 3,991 | 129 | 0 | Min-AND & Low-AD (11A/AD=4 S8 + 0-gate R-layer + XNOR RCON) |
| `pipo64_256_enc_min_and_ad68_g6864_a1496_gd223_ad68` | **1,496** | **68** | **6,864** | **223** | 5,197 | 171 | 0 | Min-AND & Low-AD (11A/AD=4 S8 + 0-gate R-layer + XNOR RCON) |
| `speedy_6_192_enc_ad36_g29472_a8448_gd118_ad36` | **8,448** | **36** | **29,472** | **118** | 18,249 | 2,775 | 0 | Low-AND & Min-AD (22A/AD=3 S6 + 144-XOR/GD3 MC + 0-gate KS + XNOR RC) |
| `warp128_enc_min_and_ad82_g15088_a2624_gd246_ad82` | **2,624** | **82** | **15,088** | **246** | 11,013 | 1,451 | 0 | Min-AND & Min-AD (4A/AD=2/GD=5 S4 + key-XOR reassociation + XNOR RC + 0-gate KS) |
| `orthros128_prf_min_and_ad24_g23040_a3840_gd96_ad24` | **3,840** | **24** | **23,040** | **96** | 17,327 | 1,873 | 0 | Min-AND & Min-AD (optimal 5A/AD=2/GD=5 S4 + final-round key collapse + XNOR RC) |

### 3. CAESAR Defense-in-Depth Winner: Deoxys-BC-256 & Deoxys-BC-384 (8 Circuits)
*Built over public-domain NIST 2026 AES S-box (`A28/AD4/G131`, `A28/AD4/G141/GD16`, `A32/AD7/G103`, `A35/AD3/G157`) and AES MixColumns (`88-XOR/GD5`, `97-XOR/GD3`) circuits from `usnistgov/Circuits`.*

| Circuit | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `deoxys_bc_256_enc_min_and_g38336_a6272_gd506_ad56` | **6,272** | **56** | **38,336** | **506** | 22,088 | 9,976 | 0 | Min-AND (NIST A28/AD4/G131 S-box + 88-XOR MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_256_enc_min_and_shallow_g41080_a6272_gd282_ad56` | **6,272** | **56** | **41,080** | **282** | 28,416 | 6,392 | 0 | Min-AND Shallow-GD (NIST A28/AD4/G141/GD16 S-box + 97-XOR/GD3 MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_256_enc_min_gate_g32064_a7168_gd520_ad98` | **7,168** | **98** | **32,064** | **520** | 22,312 | 2,584 | 0 | Min-Gate (NIST A32/AD7/G103 S-box + 88-XOR MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_256_enc_min_ad_g44664_a7840_gd268_ad42` | **7,840** | **42** | **44,664** | **268** | 29,536 | 7,288 | 0 | Min-AD (NIST A35/AD3/G157 S-box + 97-XOR/GD3 MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_384_enc_min_and_g46208_a7168_gd578_ad64` | **7,168** | **64** | **46,208** | **578** | 27,648 | 11,392 | 0 | Min-AND (NIST A28/AD4/G131 S-box + 88-XOR MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_384_enc_min_and_shallow_g49344_a7168_gd322_ad64` | **7,168** | **64** | **49,344** | **322** | 34,880 | 7,296 | 0 | Min-AND Shallow-GD (NIST A28/AD4/G141/GD16 S-box + 97-XOR/GD3 MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_384_enc_min_gate_g39040_a8192_gd594_ad112` | **8,192** | **112** | **39,040** | **594** | 27,904 | 2,944 | 0 | Min-Gate (NIST A32/AD7/G103 S-box + 88-XOR MC + 0-AND parallel STK + XNOR RCON) |
| `deoxys_bc_384_enc_min_ad_g53440_a8960_gd306_ad48` | **8,960** | **48** | **53,440** | **306** | 36,160 | 8,320 | 0 | Min-AD (NIST A35/AD3/G157 S-box + 97-XOR/GD3 MC + 0-AND parallel STK + XNOR RCON) |

---

## Wire & Bit-Ordering Conventions

- **Standalone S-boxes:** `x0` is LSB and `x_{n-1}` is MSB (`y0` is LSB and `y_{n-1}` is MSB), directly matching the published lookup tables (`S3`, `S4`, `PIPO S8`, `SPEEDY S6`, `WARP S4`, `Orthros S4`).
- **Full ciphers / PRF:** Byte-wise LSB-first (`wire 8*i + b` = bit `b` of byte `i`, where `b = 0` is LSB and `b = 7` is MSB), with plaintext first followed by key / tweakey bytes:
  - `Pyjamask-96`: `pt[0..11]` (`x0..x95`), `key[0..15]` (`x96..x223`) $\to$ `ct[0..11]` (`y0..y95`).
  - `Pyjamask-128`: `pt[0..15]` (`x0..x127`), `key[0..15]` (`x128..x255`) $\to$ `ct[0..15]` (`y0..y127`).
  - `PIPO-64/128` & `PIPO-64/256`: little-endian byte order matching `PIPO_reference_bitslice.c` (`pt[0..7]` = `x0..x63`, `key` = `x64..x191` / `x64..x319` $\to$ `ct[0..7]` = `y0..y63`).
  - `SPEEDY-6-192`: `pt[0..23]` (`x0..x191`), `key[0..23]` (`x192..x383`) $\to$ `ct[0..23]` (`y0..y191`).
  - `WARP-128`: `pt[0..15]` (`x0..x127`), `key[0..15]` (`x128..x255`) $\to$ `ct[0..15]` (`y0..y127`), where byte `i` packs nibble `2i` in bits `4..7` and nibble `2i+1` in bits `0..3`.
  - `Orthros-128 PRF`: `pt[0..15]` (`x0..x127`), `key[0..15]` (`x128..x255`) $\to$ `out[0..15]` (`y0..y127`).
  - `Deoxys-BC-256`: `pt[0..15]` (`x0..x127`), `TK1[0..15]` (`x128..x255`), `TK2[0..15]` (`x256..x383`) $\to$ `ct[0..15]` (`y0..y127`).
  - `Deoxys-BC-384`: `pt[0..15]` (`x0..x127`), `TK1[0..15]` (`x128..x255`), `TK2[0..15]` (`x256..x383`), `TK3[0..15]` (`x384..x511`) $\to$ `ct[0..15]` (`y0..y127`).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
python3 verify_masking_low_latency_circuits.py
```

The verifier independently parses every `.slp` file in `circuits/`, audits all gate counts, depths, `0 NOT`, `0` dead gates, and `0` unused inputs against `circuits/index.json`, checks the self-contained lower-bound derivation $\mathrm{MC}(S_{\text{Orthros}}) = 5$, exhaustively checks all 7 standalone S-boxes on all $2^n$ inputs, evaluates all 16 full cipher/PRF circuits against official specification Known-Answer Tests (Pyjamask-96/128, PIPO-64/128/256, WARP-128, Orthros-128, and Deoxys-BC-384 via Deoxys-II) or independent specification reference implementations (SPEEDY-6-192 and Deoxys-BC-256) plus `128` deterministic random test vectors per cipher, and confirms that mutating the last gate of every circuit triggers a verification failure.

Verify file integrity via SHA-256:

```bash
sha256sum -c SHA256SUMS
```

---

## References

1. D. Goudarzi, J. Jean, S. Kölbl, T. Peyrin, M. Rivain, Y. Sasaki, and S. M. Sim, *Pyjamask*, NIST Lightweight Cryptography (LWC) Round-2 Submission Specification, 2019 (`https://github.com/pyjamask-cipher/pyjamask-reference-implementation`).
2. H. Kim, Y. Jeon, G. Kim, J. Kim, B.-Y. Sim, D.-G. Han, H. Seo, S. Kim, S. Hong, J. Sung, and D. Hong, *PIPO: A Lightweight Block Cipher with Efficient Higher-Order Masking Software Implementations*, ICISC 2020 (`https://github.com/PIPO-Blockcipher/PIPO-Blockcipher`).
3. G. Leander, T. Moos, A. Moradi, and S. Rasoolzadeh, *The SPEEDY Family of Block Ciphers: Engineering an Ultra Low-Latency Cipher from Gate Level for Secure Processor Architectures*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), Vol. 2021, Issue 4 (`https://github.com/Chair-for-Security-Engineering/SPEEDY`).
4. S. Banik, Z. Bao, T. Isobe, H. Kubo, F. Liu, K. Minematsu, K. Sakamoto, N. Shibata, and M. Shigeri, *WARP: Revisiting GFN for Lightweight 128-bit Block Cipher*, SAC 2020 (`https://github.com/WARP-Block-Cipher/Software`).
5. S. Banik, T. Isobe, F. Liu, K. Minematsu, and K. Sakamoto, *Orthros: A Low-Latency PRF*, IACR Transactions on Symmetric Cryptology (ToSC), 2021 (`https://github.com/subhadeep-banik/orthros`).
6. J. Jean, I. Nikolić, T. Peyrin, and Y. Seurin, *Deoxys v1.41*, CAESAR Competition Defense-in-Depth Portfolio Winner, 2016 (`https://competitions.cr.yp.to/round3/deoxysv141.pdf`, `https://github.com/oasisprotocol/deoxysii`).
7. NIST Circuit Complexity Project, *Boolean Circuits Repository (`usnistgov/Circuits`)*, `https://github.com/usnistgov/Circuits` (including 2026 AES S-box circuits `A28/AD4/G131`, `A28/AD4/G141/GD16`, `A32/AD7/G103`, `A35/AD3/G157` credited by NIST to M. Nasr, Anthropic, and AES MixColumns circuits; J. Jean, *88-XOR Implementation of the AES MixColumns Matrix*, IACR ePrint 2026/1481).
8. K. Mandal, *Boolean circuits for AE cores of NIST lightweight ciphers*, University of New Brunswick (`https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`, audited live 2026-12-14).
9. P. Zajac and M. Jokay, *Multiplicative Complexity of Bijective 4x4 S-Boxes*, Cryptography and Communications 6(3):255–277 (2014).
10. B. Bilgin, L. De Meyer, S. Duval, I. Levi, and F.-X. Standaert, *Low AND Depth and Efficient Inverses: A Guide on S-Boxes for Low-Latency Masking*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2020, Issue 1, pp. 144–184 (`https://doi.org/10.46586/tosc.v2020.i1.144-184`).
11. P. Bolzer, S. Duval, and M. Minier, *On Low-AND-Depth Implementations of S-Boxes* (Pyjamask $S_3$ at AND-depth 1), IACR Cryptology ePrint Archive, Report 2025/1505 (`https://eprint.iacr.org/2025/1505`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T13:31:01Z`
- **Strongest Prior Published Record Checked:** For full-cipher netlists I found no published gate-level circuits for Pyjamask-96/128, PIPO-64, SPEEDY-6-192, WARP-128, Orthros-128 or Deoxys-BC-256/384 in NIST usnistgov/Circuits, Bristol MPC-Circuits, the UNB NIST-LWC collection, ePrint or the ToSC/TCHES search results. So these are first-published (greenfield). For the S-box components, the strongest prior work is: the designers' own specifications (Pyjamask S3/S4 sequential AD=3; PIPO S8 with 11 AND and AD=6 in the reference bitslice code; SPEEDY's degree-5 S-box). Bolzer–Duval–Minier, ePrint 2025/1505, give an AD=1 Pyjamask S3; the README credits this, so the release ties that S-box point rather than improving it. Bilgin et al. (ToSC 2020) and Zajac–Jokay (2014) cover 4-bit MC/AD classifications; the README cites both and claims only to match them. I found no published AD=4, 11-AND PIPO S-box circuit.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2025/1505 (Bolzer–Duval–Minier, low-AND-depth S-boxes incl. Pyjamask S3 at AD=1; cited as [11])
  - https://doi.org/10.46586/tosc.v2020.i1.144-184 (Bilgin et al., Low AND Depth and Efficient Inverses, ToSC 2020; cited as [10])
  - https://www.doi.org/10.1007/978-3-030-68890-5_6 (PIPO, ICISC 2020: 11 nonlinear ops, no AD-4 circuit published)
  - https://tches.iacr.org/index.php/TCHES/article/download/9074/8661 (SPEEDY, TCHES 2021)
  - https://nigelsmart.github.io/MPC-Circuits (Bristol Fashion: no Deoxys-BC/Pyjamask/PIPO/SPEEDY/WARP/Orthros)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST circuit complexity list; AES S-box/MixColumns building blocks attributed)
  - https://eprint.iacr.org/2023/1600 (COMPRESS masked S-box tool, generic)
  - https://eprint.iacr.org/2023/1721.pdf (SAT encodings for 4-bit S-box MC/depth, generic)
<!-- VERIFYHASH_PRIOR_ART_END -->
