# Exact-MC and Low-AND-Depth Zero-NOT Boolean Circuits for PRINCE, Midori-64/128, MANTIS-7, and CRAFT

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25176349.svg)](https://doi.org/10.5281/zenodo.25176349)

Verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates**, **zero dead gates**) across **21 realizations**: **13 Pareto-frontier 4-bit S-box circuits** (`PRINCE S`, `PRINCE S^-1`, `Midori Sb0`, `Midori Sb1`) and **8 full-cipher MPC/FHE netlists** covering **PRINCE**, **Midori-64**, **Midori-128**, **MANTIS-7**, and **CRAFT**.

---

## Headline Contributions

1. **Exact `MC = 5` (`AD = 3`) and `6A` (`AD = 2`) Zero-NOT Realizations for `PRINCE S`, `PRINCE S^-1`, and `Midori Sb1`:**
   - Machine-certified exact bounds for `PRINCE S`, `PRINCE S^-1`, and `Midori Sb1`: all `15` nonzero component functions have algebraic degree `3` (cubic rank `4`), certifying **$\mathrm{MC} \ge 5$** and **$\ge 6$ AND gates at `AD=2`** ($r_1 \ge 2$ level-1 ANDs and $r_2 \ge 4$ level-2 ANDs).
   - Explicit zero-NOT circuits achieve both tight bounds: **`5 ANDs` at `AD=3`** (`22g` for `PRINCE S`, `21g` for `PRINCE S^-1`, `20g` for `Midori Sb1` — reducing `Sb1` from the `7` nonlinear gates of the Midori specification [3]) and **`6 ANDs` at `AD=2`** (`22g` / `23g@GD=6` for `PRINCE S`, improving total gates by `-7g` vs the `29g` HPC circuit of Cassiers et al. [7]; `22g` / `23g@GD=5` for `PRINCE S^-1`; `21g@GD=6` / `22g@GD=5` for `Midori Sb1`).
2. **Compact `AD = 2` Zero-NOT Realizations of `Midori Sb0` (= `MANTIS S` = `CRAFT S`):**
   - For the shared involutory 4-bit S-box `Midori Sb0` (cubic rank `2`, quadratic rank `2`, $\mathrm{MC} = 4$, minimum `AD = 2`), explicit zero-NOT circuits match the published `4A, AD=2` frontier of Bilgin et al. [6] and the `4A` AND count of Pohle et al. [10] (whose Fig. 7(b) circuit has `AD=4` and `2 NOT` gates) while achieving **`14` total gates (`GD=6`)** and **`15` total gates (`GD=5`)** at **`AD=2`**.
3. **Complete Verified Zero-NOT Full-Cipher MPC/FHE Netlists (5 Lightweight Block Ciphers):**
   - Because all linear layers and key/tweakey schedules of these five ciphers are purely affine over $\mathbb{F}_2$, each full-cipher AND count equals `(total S-boxes) × (S-box AND count)` and each full-cipher AND depth equals `(S-box layers) × (S-box AD)`, with all round constants absorbed via `XOR`/`XNOR` polarity (`0 NOT` gates):
     - **PRINCE** (128-bit key, 64-bit block, 12 rounds, 192 S-boxes): **`960` ANDs** at `AD=36` (`6,081` total gates, using `5A/AD=3` S-boxes) and **`1,152` ANDs** at **`AD=24`** (`6,369` total gates, `GD=101`, using `6A/AD=2` S-boxes, matching the 24-level multiplicative depth of Doröz et al. [2]). These two netlists form an explicit `AD=24` vs `AD=36` (`1,152A` vs `960A`) tradeoff.
     - **Midori-128** (128-bit key, 128-bit block, 20 rounds, 320 8-bit `SSb_i` = 640 `Sb1` evaluations): **`3,200` ANDs** at `AD=60` (`19,136` total gates) and **`3,840` ANDs** at **`AD=40`** (`19,776` total gates, `GD=179`). (Absent from Pohle et al. [10], Bristol Fashion [8], and NIST `usnistgov/Circuits` [9]; for cross-cipher 128-bit-block context only, Bristol Fashion AES-128 uses `6,400A`, `36,663g`, `2,087 INV` at `AD=60` [8].)
     - **Midori-64**, **MANTIS-7**, and **CRAFT**: verified standalone zero-NOT netlists giving **`1,024` ANDs at `AD=32`** for Midori-64 (`6,176g@GD=144` and `6,432g@GD=128`, matching the `1,024A` data-path count of Pohle et al. [10] while halving AND depth from `AD=64` to `AD=32`), **`1,024` ANDs at `AD=32`** for full 16-S-box-layer MANTIS-7 (`6,886g`), and **`1,984` ANDs at `AD=62`** for full 31-S-box-layer CRAFT (`10,784g`).

---

## Comparison Against Published Prior Art

### Part A: 4-Bit S-Box Circuits (`{AND, XOR, XNOR}`, `0 NOT`)

Prior SAT-based 4-bit S-box optimization frameworks include Stoffelen [11] and Zhang & Huang [12]; published baselines with explicit cited metrics for these specific S-boxes are summarized below.

| S-Box | Published Reference | **This Release: Exact-MC (`AD=3` / `AD=2`)** | **This Release: Min-AD (`AD=2`)** |
|---|---|---|---|
| **PRINCE `S`** [1] | `6A, 23 XOR` (`29g`, `AD=2`) [7]; `6A, AD=2` [6] | **`5A`**, `AD=3`, `22g` (`GD=8`) / `23g` (`GD=7`) | **`6A`**, **`AD=2`**, **`22g`** (`-7g` vs `29g` [7]) / `23g` (`GD=6`) |
| **PRINCE `S^-1`** [1] | `6A, AD=2` [6] | **`5A`**, `AD=3`, `21g` (`GD=7`) | **`6A`**, **`AD=2`**, `22g` (`GD=7`) / `23g` (`GD=5`) |
| **Midori `Sb1`** [3] | `7` nonlinear gates (Midori specification) [3] | **`5A`**, `AD=3`, `20g` (`GD=8`) / `23g` (`GD=7`) | **`6A`**, **`AD=2`**, `21g` (`GD=6`) / `22g` (`GD=5`) |
| **Midori `Sb0` / MANTIS / CRAFT** [3, 4, 5] | `4A, AD=2` [6]; `4A, 9 XOR, 2 NOT, AD=4` [10, Fig. 7(b)] | **`4A`**, **`AD=2`**, **`14g`** (`GD=6`, ties `4A, AD=2` [6]) | **`4A`**, **`AD=2`**, **`15g`** (`GD=5`, halves `AD` vs [10]) |

### Part B: Full-Cipher MPC/FHE Boolean Circuits

All full-cipher AND counts in this release arise directly from instantiating each cipher's S-box layers with the exact-MC or min-AD S-box circuits from Part A (`AND = N_sboxes × A_sbox`, `AD = N_layers × AD_sbox`) together with depth-2 linear layers and constant-folded `XOR`/`XNOR` key/tweakey addition.

| Primitive | Block / Key / Tweak | Published Reference | **This Release (`0 NOT`, `0 dead`)** |
|---|---|---|---|
| **PRINCE** [1] | 64 / 128 / 0 | `AD=24` homomorphic evaluation [2] (12 rounds × 2); absent from [8, 9, 10] | **`960A`**, `AD=36`, `6,081g` (`5A`/S-box tradeoff) / **`1,152A`**, **`AD=24`**, `6,369g` (`GD=101`, `6A`/S-box) |
| **Midori-64** [3] | 64 / 128 / 0 | `1,024A` data path (`256 × 4A`, `AD=64` via Fig. 7(b)) [10, Table V]; absent from [8, 9] | **`1,024A`** (ties AND), **`AD=32`** (`-50%` AD vs [10]), `6,176g` (`GD=144`) / `6,432g` (`GD=128`) |
| **Midori-128** [3] | 128 / 128 / 0 | Absent from [8, 9, 10] *(cross-cipher 128-bit context only: Bristol AES-128 uses `6,400A`, `36,663g`, `2,087 INV`, `AD=60` [8])* | **`3,200A`**, `AD=60`, `19,136g` / **`3,840A`**, **`AD=40`**, `19,776g` (`GD=179`) |
| **MANTIS-7** [4] | 64 / 128 / 64 | `896A` for 14-S-box-layer MANTIS (`224 × 4A`) [10, Table V]; absent from [8, 9] | **`1,024A`** (full 16 S-box layers, `256 × 4A`), **`AD=32`**, `6,886g` (`GD=143`) |
| **CRAFT** [5] | 64 / 128 / 64 | `1,920A` for 30-S-box-layer CRAFT (`480 × 4A`) [10, Table V]; absent from [8, 9] | **`1,984A`** (full 31 S-box layers of 32-round spec, `496 × 4A`), **`AD=62`**, `10,784g` (`GD=266`) |

> **Scope of Optimality Claims:** Proven exact lower bounds apply specifically to the 4-bit S-box AND counts (`MC = 5` and `AD=2` minimum `A = 6` for `PRINCE S`, `PRINCE S^-1`, and `Midori Sb1`; `MC = 4` and `AD = 2` for `Midori Sb0`). No claim of global optimality is made for total gate counts, gate depths, or full-cipher cross-round multiplicative complexity. For `Midori Sb0` and `Midori-64`, the `4A`/`1,024A` AND counts match published prior art [6, 10]; the improvements over [10] are halving the AND depth (`AD=2` vs `AD=4` per S-box, `AD=32` vs `AD=64` for Midori-64) and providing zero-NOT, independently verified straight-line netlists.

---

## Complete Verified Circuit Catalog (`circuits/index.json`)

### 1. Four-Bit S-Box Pareto Frontier (`13` Circuits)

| Circuit (`circuits/*.slp`) | Primitive | Total | AND | XOR | XNOR | NOT | GD | AD |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `midori_sb0_a4_ad2_g14_gd6` | Midori_Sb0 / MANTIS_S / CRAFT_S | **14** | **4** | 7 | 3 | 0 | **6** | **2** |
| `midori_sb0_a4_ad2_g15_gd5` | Midori_Sb0 / MANTIS_S / CRAFT_S | **15** | **4** | 9 | 2 | 0 | **5** | **2** |
| `midori_sb1_a5_ad3_g20_gd8` | Midori_Sb1 (Midori-128 SSb0-SSb3 constituent) | **20** | **5** | 14 | 1 | 0 | **8** | **3** |
| `midori_sb1_a5_ad3_g23_gd7` | Midori_Sb1 (Midori-128 SSb0-SSb3 constituent) | **23** | **5** | 17 | 1 | 0 | **7** | **3** |
| `midori_sb1_a6_ad2_g21_gd6` | Midori_Sb1 (Midori-128 SSb0-SSb3 constituent) | **21** | **6** | 14 | 1 | 0 | **6** | **2** |
| `midori_sb1_a6_ad2_g22_gd5` | Midori_Sb1 (Midori-128 SSb0-SSb3 constituent) | **22** | **6** | 15 | 1 | 0 | **5** | **2** |
| `prince_s_a5_ad3_g22_gd8` | PRINCE_S | **22** | **5** | 14 | 3 | 0 | **8** | **3** |
| `prince_s_a5_ad3_g23_gd7` | PRINCE_S | **23** | **5** | 15 | 3 | 0 | **7** | **3** |
| `prince_s_a6_ad2_g22_gd10` | PRINCE_S | **22** | **6** | 13 | 3 | 0 | **10** | **2** |
| `prince_s_a6_ad2_g23_gd6` | PRINCE_S | **23** | **6** | 15 | 2 | 0 | **6** | **2** |
| `prince_sinv_a5_ad3_g21_gd7` | PRINCE_S^-1 | **21** | **5** | 13 | 3 | 0 | **7** | **3** |
| `prince_sinv_a6_ad2_g22_gd7` | PRINCE_S^-1 | **22** | **6** | 13 | 3 | 0 | **7** | **2** |
| `prince_sinv_a6_ad2_g23_gd5` | PRINCE_S^-1 | **23** | **6** | 14 | 3 | 0 | **5** | **2** |

### 2. Full-Cipher Zero-NOT Netlists (`8` Circuits)

| Circuit (`circuits/*.slp`) | Primitive | In / Out | Total | AND | XOR | XNOR | NOT | GD | AD |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `prince_a960_ad36` | PRINCE (128-bit key, 64-bit block, 12 rounds) | 192 / 64 | **6,081** | **960** | 4,223 | 898 | 0 | **125** | **36** |
| `prince_a1152_ad24` | PRINCE (128-bit key, 64-bit block, 12 rounds) | 192 / 64 | **6,369** | **1,152** | 4,415 | 802 | 0 | **101** | **24** |
| `midori64_a1024_ad32` | Midori-64 (128-bit key, 64-bit block, 16 rounds) | 192 / 64 | **6,176** | **1,024** | 4,284 | 868 | 0 | **144** | **32** |
| `midori64_a1024_ad32_lowgd` | Midori-64 (128-bit key, 64-bit block, 16 rounds) | 192 / 64 | **6,432** | **1,024** | 4,796 | 612 | 0 | **128** | **32** |
| `midori128_a3200_ad60` | Midori-128 (128-bit key, 128-bit block, 20 rounds) | 256 / 128 | **19,136** | **3,200** | 15,171 | 765 | 0 | **219** | **60** |
| `midori128_a3840_ad40` | Midori-128 (128-bit key, 128-bit block, 20 rounds) | 256 / 128 | **19,776** | **3,840** | 15,171 | 765 | 0 | **179** | **40** |
| `mantis7_a1024_ad32` | MANTIS-7 (128-bit key, 64-bit tweak, 64-bit block) | 256 / 64 | **6,886** | **1,024** | 4,785 | 1,077 | 0 | **143** | **32** |
| `craft_a1984_ad62` | CRAFT (128-bit key, 64-bit tweak, 64-bit block, 32 rounds) | 256 / 64 | **10,784** | **1,984** | 7,193 | 1,607 | 0 | **266** | **62** |

---

## Algebraic Structure and Exact Lower Bounds

### 1. Exact Multiplicative Complexity and `AD=2` Cubic-Rank Theorem

Let $S : \mathbb{F}_2^4 \to \mathbb{F}_2^4$ be a 4-bit permutation whose `15` nonzero component functions $c \cdot S$ ($c \in \mathbb{F}_2^4 \setminus \{0\}$) all have algebraic degree `3` (equivalently, the homogeneous degree-3 projections of $(y_0, y_1, y_2, y_3)$ in $\Lambda^3(\mathbb{F}_2^4) \cong \mathbb{F}_2^4$ have $\mathbb{F}_2$-rank `4`). This holds for **`PRINCE S`**, **`PRINCE S^-1`**, and **`Midori Sb1`**.

- **Theorem 1 ($\mathrm{MC}(S) \ge 5$):** Any straight-line Boolean circuit over `{AND, XOR, XNOR}` computing $S$ begins with a first `AND` gate $q_1$ of algebraic degree $\le 2$. Because no nonzero linear combination of $y_0, \dots, y_3$ has degree $\le 2$, $q_1 \notin \mathrm{span}(y_0, \dots, y_3) + \mathrm{Aff}(x)$. Since $\dim(\mathrm{span}(y_0, \dots, y_3) \bmod \mathrm{Aff}(x)) = 4$, at least `4` additional `AND` gates are required, proving $\mathrm{MC}(S) \ge 5$. Our explicit `5`-AND (`AD=3`) realizations prove **$\mathrm{MC} = 5$ exact** for all three S-boxes.
- **Theorem 2 (`AD=2` Lower Bound $A \ge 6$):** In any `AD=2` circuit with $r_1$ depth-1 `AND` gates and $r_2$ depth-2 `AND` gates, only depth-2 gates can contribute degree-3 monomials, so the degree-3 projections of the `4` output bits lie in the span of the $r_2$ depth-2 cubic projections, forcing $r_2 \ge 4$. Moreover, any single depth-1 gate has the form $q_1 = (u + c_u)(v + c_v)$ for linear forms $u, v \in (\mathbb{F}_2^4)^*$ and constants $c_u, c_v \in \mathbb{F}_2$. Any depth-2 gate combining $q_1$ with affine functions has the form $(a_1 q_1 + \ell_1)(a_2 q_1 + \ell_2)$ with $a_1, a_2 \in \mathbb{F}_2$ and $\ell_1, \ell_2 \in \mathrm{Aff}(x)$; since $q_1^2 = q_1$ has degree $\le 2$ and $\ell_1 \ell_2$ has degree $\le 2$, its degree-3 projection is strictly the cubic part of $q_1 \cdot (a_1 \ell_2 + a_2 \ell_1) \equiv u \cdot v \cdot w \pmod{\deg \le 2}$ for the linear part $w \in (\mathbb{F}_2^4)^*$ of $a_1 \ell_2 + a_2 \ell_1$. Because $u^2 = u$ and $v^2 = v$ eliminate cubic terms whenever $w \in \mathrm{span}(u, v)$, the cubic subspace $\{u \cdot v \cdot w \bmod \deg \le 2 : w \in (\mathbb{F}_2^4)^*\} \subseteq \Lambda^3(\mathbb{F}_2^4)$ has dimension at most `2` (strictly less than `4`). Thus $r_1 = 1$ cannot generate a 4-dimensional cubic space, forcing $r_1 \ge 2$ and **$A = r_1 + r_2 \ge 6$**. Our explicit `6`-AND (`AD=2`) realizations prove **`6` ANDs is exact at `AD=2`** for all three S-boxes.
- **Midori `Sb0` (= `MANTIS S` = `CRAFT S`):** Has `3` degree-`2` nonzero component functions (quadratic rank `2`, cubic rank `2`), proving $\mathrm{MC}(Sb_0) \ge 4$ and `AD >= 2`. Both minima are achieved simultaneously (`4` ANDs at `AD=2`).

### 2. Structural Zero-NOT Linear-Layer & Constant-Folding Invariants

- **Depth-2 6-XOR Realization of $M = J_4 - I_4$:** PRINCE (`M'`), Midori-64, Midori-128, and MANTIS-7 all employ 4-cell involutory binary mixing matrices whose bit-slices are row permutations of $M = J_4 - I_4$. Computing $t_0 = a \oplus b$, $t_1 = c \oplus d$, and $(t_1 \oplus b,\; t_1 \oplus a,\; t_0 \oplus d,\; t_0 \oplus c)$ requires **6 `XOR` gates at depth `2`** per bit-slice (`96` XORs per 64-bit layer vs `128` naive). CRAFT's column matrix requires **3 `XOR` gates at depth `2`** per bit-slice (`48` XORs/round).
- **Zero-Gate Constant Absorption via `XOR`/`XNOR` Polarity:** Every round constant bit `c` across PRINCE (`RC_0..RC_11`), Midori-64/128 (`beta_0..beta_18`), MANTIS-7 (`RC_0..RC_7`, `alpha`), and CRAFT (`a_r, b_r`) is added alongside a key or tweakey wire; replacing `XOR(a, b)` with `XNOR(a, b)` whenever `c = 1` absorbs every public constant with **0 extra gates**, **0 `NOT` gates**, and **0 depth penalty**.
- **Midori-128 `SSb0`–`SSb3` Wire-Permutation Decomposition:** Each 8-bit Midori-128 S-box `SSb_i` applies two parallel `Sb1` evaluations conjugated by an 8-bit wire permutation [3], requiring `10` ANDs at `AD=3` (`40g`) or `12` ANDs at `AD=2` (`42g@GD=6` / `44g@GD=5`) with zero glue gates.

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
python3 verify_mpc_lightweight_circuits.py
```

The verifier independently executes:
1. Algebraic lower-bound certification from the exact 4-bit ANFs (`PRINCE S`, `PRINCE S^-1`, `Midori Sb1`, `Midori Sb0`).
2. Full SLP structural and metric audit against `circuits/index.json` (`{AND, XOR, XNOR}` only, `0 NOT`, `0` dead gates).
3. Exhaustive `16/16` input verification on all `13` 4-bit S-box circuits plus involution and inverse checks.
4. All `14` official specification KATs (`5` PRINCE [1], `2` Midori-64 [3], `2` Midori-128 [3], `1` MANTIS-7 [4], `4` CRAFT [5]), PRINCE and MANTIS-7 $\alpha$-reflection checks, and `256` random test vectors per full-cipher circuit.
5. Last-gate must-fail mutation control across all `21/21` circuits.

---

## References

1. J. Borghoff, A. Canteaut, T. Güneysu, E. B. Kavun, M. Knežević, L. R. Knudsen, G. Leander, V. Nikov, C. Paar, C. Rechberger, P. Rombouts, S. S. Thomsen, and T. Yalçın, *"PRINCE — A Low-Latency Block Cipher for Pervasive Computing Applications"*, ASIACRYPT 2012, LNCS 7658, pp. 208–225.
2. Y. Doröz, A. Shahverdi, T. Eisenbarth, and B. Sunar, *"Toward Practical Homomorphic Evaluation of Block Ciphers Using Prince"*, WAHC 2014, LNCS 8438, pp. 208–220 (IACR ePrint 2014/233).
3. S. Banik, A. Bogdanov, T. Isobe, K. Shibutani, H. Hiwatari, T. Akishita, and F. Regazzoni, *"Midori: A Block Cipher for Low Energy"*, ASIACRYPT 2015, LNCS 9453, pp. 411–436.
4. C. Beierle, J. Jean, S. Kölbl, G. Leander, A. Moradi, T. Peyrin, Y. Sasaki, P. Sasdrich, and S. M. Sim, *"The SKINNY Family of Block Ciphers and Its Low-Latency Variant MANTIS"*, CRYPTO 2016, LNCS 9815, pp. 123–153.
5. C. Beierle, G. Leander, A. Moradi, and S. Rasoolzadeh, *"CRAFT: Lightweight Tweakable Block Cipher with Efficient Protection Against DFA Attacks"*, IACR Transactions on Symmetric Cryptology (ToSC), 2019(1), pp. 5–45.
6. B. Bilgin, L. De Meyer, S. Duval, I. Levi, and F.-X. Standaert, *"Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking"*, IACR Transactions on Symmetric Cryptology (ToSC), 2020(1), pp. 144–184.
7. G. Cassiers, B. Grégoire, I. Levi, and F.-X. Standaert, *"Hardware Private Circuits: From Trivial Composition to Full Verification"*, IEEE Transactions on Computers, 2021 (IACR ePrint 2020/185).
8. D. Archer, V. Arribas Abril, S. Lu, P. Maene, N. Mertens, D. Sijacic, and N. Smart, *"Bristol Fashion MPC Circuits"*, KU Leuven COSIC / SCALE-MAMBA (`https://nigelsmart.github.io/MPC-Circuits/`).
9. National Institute of Standards and Technology (NIST), *"Circuit Complexity Project (`usnistgov/Circuits`)"*, `https://github.com/usnistgov/Circuits`.
10. E. Pohle, A. Abidin, and B. Preneel, *"Fast Evaluation of S-boxes with Garbled Circuits"*, IEEE Transactions on Information Forensics and Security (TIFS), vol. 19, pp. 5530–5544, 2024 (`arXiv:2405.20713`, `https://arxiv.org/abs/2405.20713`).
11. K. Stoffelen, *"Optimizing S-box Implementations for Several Criteria using SAT Solvers"*, FSE 2016, LNCS 9783, pp. 140–160 (IACR ePrint 2016/198).
12. F. Zhang and Z. Huang, *"Optimizing S-box Implementations Using SAT Solvers: Revisited"*, IACR Cryptology ePrint Archive, Report 2023/1721.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T04:31:48Z`
- **Strongest Prior Published Record Checked:** For the S-boxes: Bilgin et al., ToSC 2020(1):144–184 (6A at AD=2 for PRINCE-class cubic S-boxes; 4A at AD=2 for Midori Sb0), and Cassiers et al., IEEE TC 2021 / ePrint 2020/185 (PRINCE S-box 6A + 23 XOR = 29 gates, AD=2). For full ciphers: Pohle, Abidin, Preneel, TIFS 2024 (arXiv:2405.20713). It reports Midori64 1024A using a 4A/AD=4/2-NOT Sb0 circuit, MANTIS 896A for 14 S-box layers, and CRAFT 1920A for 30 S-box layers, with no AND depth reported. Doröz et al., WAHC 2014 (ePrint 2014/233) evaluates PRINCE homomorphically at depth 24 but publishes no netlist. No published gate-level netlists were found for PRINCE, Midori-128, or full 16-layer MANTIS-7 / 31-layer CRAFT.
- **Live External Sources Checked:**
  - https://arxiv.org/abs/2405.20713 (Pohle, Abidin, Preneel, TIFS 2024): Midori Sb0 Fig. 7(b) has 4 AND, 9 XOR, 2 NOT and AND depth 4; Table V gives Midori64 1024A, MANTIS 896A (224 S-boxes), CRAFT 1920A (480 S-boxes); no PRINCE or Midori-128; no full-cipher AND depth
  - https://doi.org/10.46586/tosc.v2020.i1.144-184 (Bilgin et al., ToSC 2020, 'Low AND Depth and Efficient Inverses'): AND count / AND depth frontier for 4-bit S-boxes; full text blocked by bot protection, but the README cites it only for AND count and AND depth
  - https://eprint.iacr.org/2016/198 (Stoffelen, FSE 2016, SAT-based MC/BGC/depth optimization)
  - https://eprint.iacr.org/2023/1721 (Zhang & Huang, SAT S-box optimization revisited)
  - https://eprint.iacr.org/2020/185 (Cassiers et al., HPC, PRINCE S-box 6A + 23 XOR)
  - https://eprint.iacr.org/2014/233 (Doröz et al., homomorphic PRINCE, depth 24)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion: no PRINCE/Midori/MANTIS/CRAFT)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits / https://github.com/usnistgov/Circuits (no such ciphers)
<!-- VERIFYHASH_PRIOR_ART_END -->
