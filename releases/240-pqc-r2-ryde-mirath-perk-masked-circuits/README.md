# Pure-{AND, XOR} Masked Boolean Circuits for NIST PQC Round-2 Candidates RYDE, Mirath, and PERK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25194811.svg)](https://doi.org/10.5281/zenodo.25194811)

This release provides **45 independently verified, constant-free, pure-`{AND, XOR}` straight-line-program (`.slp`) Boolean circuits** (**0 `NOT` gates**, **0 `XNOR` gates**, **0 `OR` gates**, **0 constant wires**, **0 dead gates**, and exact zero-input invariant $f(0) = 0$) implementing core nonlinear arithmetic and matrix/permutation primitives for the three NIST Post-Quantum Cryptography Additional Digital Signatures Round-2 MPC-in-the-Head / Threshold-Computation-in-the-Head candidates (**RYDE**, **Mirath**, and **PERK**):

1. **RYDE (Rank Syndrome Decoding — NIST PQC Round 2 [1], 15 circuits):**
   - Native polynomial-basis multiplication at strict multiplicative depth **`AD = 1`** across all three security levels — **RYDE-1** $\mathbb{F}_{2^{53}} = \mathbb{F}_2[x]/(x^{53} + x^6 + x^2 + x + 1)$, **RYDE-3** $\mathbb{F}_{2^{61}} = \mathbb{F}_2[x]/(x^{61} + x^5 + x^2 + x + 1)$, and **RYDE-5** $\mathbb{F}_{2^{67}} = \mathbb{F}_2[x]/(x^{67} + x^5 + x^2 + x + 1)$ — via explicit two-stage $\mathbb{F}_2[x]$-CRT bilinear factorizations following the CRT polynomial-multiplication framework of Cenk and Özbudak [13] achieving **`250` AND** (`4.72m`, `3,984g`), **`294` AND** (`4.82m`, `5,102g`), and **`330` AND** (`4.93m`, `6,005g`), paired with compact recursive Karatsuba–Montgomery multipliers (`588` / `701` / `831` AND).
   - Zero-AND Frobenius squarers (`85g`, `91g`, `100g`, `AD = 0`, `GD = 3`), shared-$W$ rank-$r$ inner products (`dot4`, `dot5`, `dot6` matching RYDE rank weights $r \in \{4, 5, 6\}$), and shared-$U$ rank-$r$ scalar-vector kernels (`scale4`, `scale5`, `scale6`).
   - All six field multipliers are **mathematically proven exact across all $2^{106}$, $2^{122}$, and $2^{134}$ input pairs** via structural bilinearity verification combined with exact $m^2 / m^2$ standard-basis checks (`2,809`, `3,721`, and `4,489` basis pairs).
2. **Mirath (MinRank TCitH over $\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4 + x + 1)$ — NIST PQC Round 2 [2], 16 circuits):**
   - Exact `9`-AND symmetric bilinear $\mathbb{F}_{16}$ multiplier (`31g`, `GD = 6`, `AD = 1`), `0`-AND Frobenius squarer (`2g`, `GD = 1`), shared-$W$ / shared-$U$ rank-$r$ kernels for **Mirath-1a** ($r = 4$), **Mirath-3a** ($r = 5$), and **Mirath-5a** ($r = 6$).
   - Bilinear matrix-matrix multiplication tiles at strict **`AD = 1`** composing Strassen's $2 \times 2$ (`7`-mul [8]) and Laderman's $3 \times 3$ (`23`-mul [9]) identities with the `9`-AND $\mathbb{F}_{16}$ tensor in the shared-$U/W$ domain: `2x2x2` (**`63` AND**), `2x4x2` (**`126` AND**), `2x5x2` (**`162` AND**), `2x6x2` (**`189` AND**), `3x3x3` (**`207` AND**), and `4x4x4` (**`441` AND**).
   - Standalone joint masked Gaussian-elimination pivots $(a^{-1}, [a \ne 0])$ over $\mathbb{F}_{16}$ in **`6` AND (`AD = 3`, `41g`)** and **`7` AND (`AD = 2`, `33g`)**, extending the published `5`-AND / `6`-AND $\mathbb{F}_{16}$ inversion cores [7, 12] with a single extra `AND` gate.
3. **PERK (Permuted Kernel Problem over Sparse Prime $q = 1021 = 2^{10} - 3$ — NIST PQC Round 2 [3], 14 circuits):**
   - Complete constant-free, pure-`{AND, XOR}` modular arithmetic exploiting $2^{10} \equiv 3 \pmod{1021}$: Min-AND and Min-AD Pareto frontiers for `add` (`28A @ AD=19` / `54A @ AD=9`), `sub` (`19A @ AD=19` / `53A @ AD=8`), `sq` (`138A @ AD=36` / `190A @ AD=19`), `mul` (`238A @ AD=38` / `307A @ AD=21`), and deferred-reduction 4-lane `dot4` (`850A @ AD=40` / `1031A @ AD=31`).
   - Oblivious PKP permutation gadgets (`cswap` in `10A @ AD=1`; 4-element `waksman4` realizing all `24/24` permutations of $S_4$ in `50A @ AD=3`), uniform rejection-sampling comparator `[x >= 1021]` (`9A @ AD=4`, `11g`), and masked nonzero predicate `[x != 0]` (`9A @ AD=4`, `27g`).

Because every circuit uses strictly 2-input `AND` and `XOR` gates with $f(0) = 0$, every `XOR` gate executes locally share-by-share at zero randomness cost in arbitrary-order Boolean masking (ISW, DOM, HPC, PINI) and Free-XOR garbled-circuit / MPC protocols.

---

## Comparison Against Published Baselines & Reference Arithmetic Compositions

Live repository checks (December 2026) confirm that neither `usnistgov/Circuits` (`master/data/slp`) nor `nigelsmart.github.io/MPC-Circuits` ships Boolean circuits for RYDE ($\mathbb{F}_{2^{53}}$, $\mathbb{F}_{2^{61}}$, $\mathbb{F}_{2^{67}}$), Mirath MinRank matrix multiplication kernels, or PERK ($\mathbb{F}_{1021}$) arithmetic. (`usnistgov/Circuits` lists the ANF specification `data/ANF/ANF-GF2^4-mult2.txt` for $\mathbb{F}_{16}$ multiplication, and VerifyHash releases `221` and `225` [12] previously published $\mathbb{F}_{16}$ multiplication at `9A` / `35g` and standalone $\mathbb{F}_{16}$ inversion at `5A@AD3` and `6A@AD2`.)

| Family & Primitive | Baseline / Reference Composition | Baseline AND (AD) | **This Release** | Reduction / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **RYDE-1 $\mathbb{F}_{2^{53}}$ Mul** | Schoolbook ($53^2$) | `2,809` AND (`AD=1`) | **`250` AND (`AD=1`, `3,984g`)** | **`11.24x` fewer ANDs** (`-91.1%`) |
| **RYDE-1 $\mathbb{F}_{2^{53}}$ Mul** | Karatsuba–Montgomery reference (`compact`, [5]) | `588` AND (`AD=1`, `3,802g`) | **`250` AND (`AD=1`)** | **`2.35x` fewer ANDs** (`-57.5%`) |
| **RYDE-3 $\mathbb{F}_{2^{61}}$ Mul** | Schoolbook ($61^2$) | `3,721` AND (`AD=1`) | **`294` AND (`AD=1`, `5,102g`)** | **`12.66x` fewer ANDs** (`-92.1%`) |
| **RYDE-3 $\mathbb{F}_{2^{61}}$ Mul** | Karatsuba–Montgomery reference (`compact`, [5]) | `701` AND (`AD=1`, `4,594g`) | **`294` AND (`AD=1`)** | **`2.38x` fewer ANDs** (`-58.1%`) |
| **RYDE-5 $\mathbb{F}_{2^{67}}$ Mul** | Schoolbook ($67^2$) | `4,489` AND (`AD=1`) | **`330` AND (`AD=1`, `6,005g`)** | **`13.60x` fewer ANDs** (`-92.6%`) |
| **RYDE-5 $\mathbb{F}_{2^{67}}$ Mul** | Karatsuba–Montgomery reference (`compact`, [5]) | `831` AND (`AD=1`, `5,530g`) | **`330` AND (`AD=1`)** | **`2.52x` fewer ANDs** (`-60.3%`) |
| **RYDE-1/3/5 `dot4/5/6`** | Separate CRT muls + XOR adds (`16,095` / `25,754` / `36,365`g) | `1,000` / `1,470` / `1,980` AND | **`12,240` / `19,246` / `26,695` gates** | **`-24.0%` / `-25.3%` / `-26.6%` total gates** via shared $W$ |
| **Mirath $\mathbb{F}_{16}$ Mul** | Schoolbook ($4^2$); bilinear bound $\mu_2(4) = 9$ [12] | `16` AND (`AD=1`); `9` AND (`35g`, [12]) | **`9` AND (`AD=1`, `31g`)** | Matches $\mu_2(4) = 9$ (`-43.8%` vs. schoolbook; `-4` XORs vs. [12]) |
| **Mirath $\mathbb{F}_{16}$ `2x2x2`** | Schoolbook (`128A`) / elementwise 9-AND (`72A`) | `128` / `72` AND (`AD=1`) | **`63` AND (`AD=1`, `313g`)** | **`-50.8%`** vs. schoolbook / **`-12.5%`** vs. 9-AND [8] |
| **Mirath-1a `2x4x2`** | Schoolbook (`256A`) / elementwise 9-AND (`144A`) | `256` / `144` AND (`AD=1`) | **`126` AND (`AD=1`, `614g`)** | **`-50.8%`** vs. schoolbook / **`-12.5%`** vs. 9-AND |
| **Mirath-3a `2x5x2`** | Schoolbook (`320A`) / elementwise 9-AND (`180A`) | `320` / `180` AND (`AD=1`) | **`162` AND (`AD=1`, `706g`)** | **`-49.4%`** vs. schoolbook / **`-10.0%`** vs. 9-AND |
| **Mirath-5a `2x6x2`** | Schoolbook (`384A`) / elementwise 9-AND (`216A`) | `384` / `216` AND (`AD=1`) | **`189` AND (`AD=1`, `915g`)** | **`-50.8%`** vs. schoolbook / **`-12.5%`** vs. 9-AND |
| **Mirath $\mathbb{F}_{16}$ `3x3x3`** | Schoolbook (`432A`) / elementwise 9-AND (`243A`) | `432` / `243` AND (`AD=1`) | **`207` AND (`AD=1`, `1,134g`)** | **`-52.1%`** vs. schoolbook / **`-14.8%`** vs. 9-AND [9] |
| **Mirath-1a `4x4x4`** | Schoolbook (`1,024A`) / elementwise 9-AND (`576A`) | `1,024` / `576` AND (`AD=1`) | **`441` AND (`AD=1`, `2,575g`)** | **`-56.9%`** vs. schoolbook / **`-23.4%`** vs. 9-AND (see Scope Note [10]) |
| **Mirath $\mathbb{F}_{16}$ `inv_nz`** | Separate inv (`5A`/`6A` [7, 12]) + 3-AND OR-tree (`8A`/`9A`) | `8A@AD3` / `9A@AD2` | **`6A@AD3` / `7A@AD2`** | **`-25.0%`** / **`-22.2%`** ANDs (`AD=2` min for deg 4) |
| **PERK $\mathbb{F}_{1021}$ `add` / `sub`** | No published pure-`{AND, XOR}` SLP | Self-built Min-AND: `28A@AD19` / `19A@AD19` | **`54A@AD9` / `53A@AD8`** | **`-52.6%`** / **`-57.9%`** AND-depth |
| **PERK $\mathbb{F}_{1021}$ `sq`** | General `perk_gf1021_mul` (`238A`, `AD=38`) | `238` AND (`AD=38`) | **`138A@AD36` / `190A@AD19`** | **`-42.0%`** ANDs vs. `mul` (45-product symmetry) |
| **PERK $\mathbb{F}_{1021}$ `dot4`** | Reference `4 x mul + 3 x add` (`1,036A`) | `1,036` AND | **`850A@AD40` / `1,031A@AD31`** | **`-18.0%`** ANDs via joint deferred reduction |
| **PERK $\mathbb{F}_{1021}$ `cswap`** | Two 10-bit muxes (`20A`, `AD=1`) | `20` AND (`AD=1`) | **`10` AND (`AD=1`, `40g`)** | **`-50.0%`** ANDs via shared difference mask |

> **Attribution & Scope Note:** All gate, AND, XOR, AND-depth, and gate-depth metrics above are generated directly from `circuits/index.json` and independently verified by `verify_ryde_mirath_perk_circuits.py`. No claim of proven global multiplicative-complexity or gate-count optimality is made for $\mathbb{F}_{2^{53}}$, $\mathbb{F}_{2^{61}}$, $\mathbb{F}_{2^{67}}$, $\mathbb{F}_{1021}$ arithmetic, or matrix-multiplication tiles. In particular: (i) the $\mathbb{F}_2[x]$-CRT bilinear multiplication framework over powers of low-degree irreducibles plus coefficients at infinity follows Cenk and Özbudak [13], whose CRT and finite-field multiplication-rank bounds $\mu_2(m)$ (together with algebraic-geometry Chudnovsky–Chudnovsky bounds [4]) establish theoretical bilinear upper bounds for general binary extensions $\mathbb{F}_{2^m}$ (for comparison, published bilinear-rank literature does not ship explicit verified `.slp` Boolean circuits for $m \in \{53, 61, 67\}$, and specialized Karatsuba-like tables [5, 6] target total binary polynomial gate count without modular reduction); (ii) for $4 \times 4$ matrix multiplication over fields of characteristic `2`, Fawzi et al. (*Nature* 2022 [10]) established a `47`-multiplication algorithm (implying `423` ANDs over $\mathbb{F}_{16}$), whereas `mirath_gf16_matmul_4x4x4` instantiates the classical two-level Strassen recursion (`49 x 9 = 441` ANDs); and (iii) the `5`-AND (`AD=3`) and `6`-AND (`AD=2`) $\mathbb{F}_{16}$ inversion cores embedded inside `mirath_gf16_inv_nz` are attributed to Boyar–Peralta [7] and VerifyHash `225` [12].

---

## Intrinsic Algebraic Structures

### 1. RYDE: Two-Stage $\mathbb{F}_2[x]$-CRT Bilinear Multiplication for $\mathbb{F}_{2^{53}}$, $\mathbb{F}_{2^{61}}$, $\mathbb{F}_{2^{67}}$
For a degree-$m$ extension $\mathbb{F}_{2^m} = \mathbb{F}_2[x]/(f_m(x))$, the unreduced product $C(x) = A(x)B(x)$ has degree $2m - 2$ ($2m - 1$ coefficients: `105`, `121`, and `133` for $m = 53, 61, 67$). Following the $\mathbb{F}_2[x]$-CRT polynomial multiplication method of Cenk and Özbudak [13], reconstructing $C(x)$ uniquely over coprime prime-power moduli $M_j(x) \in \mathbb{F}_2[x]$ together with three coefficients at infinity ($\infty^3$) uses exact symmetric bilinear blocks:
- **Order-3 local truncations** ($x^3$, $(x+1)^3$, and $\infty^3$): degree `3` each in **`5` ANDs** (`1.67` AND/deg) via the symmetric 5-product truncation identity ($p_0 = a_0 b_0$, $p_1 = a_1 b_1$, $p_2 = a_2 b_2$, $p_3 = (a_0+a_1)(b_0+b_1)$, $p_4 = (a_0+a_2)(b_0+b_2)$).
- **Powers of $p_2(x) = x^2 + x + 1$**: $p_2$ (deg `2`, `3` ANDs), $p_2^2$ (deg `4`, `3` $\mathbb{F}_4$-muls = `9` ANDs), $p_2^3$ (deg `6`, `5` $\mathbb{F}_4$-muls = `15` ANDs).
- **Low-degree irreducibles over $\mathbb{F}_2$**: both degree-`3` irreducibles (`6` ANDs each), all `3` degree-`4` irreducibles (`9` ANDs each), up to `6` degree-`5` irreducibles (`13` ANDs each via Montgomery's 5-term formula [5]), all `9` degree-`6` irreducibles (`15` ANDs each via $\mathbb{F}_{4^3}$ interpolation on $\mathbb{P}^1(\mathbb{F}_4)$), and up to `2` degree-`8` irreducibles (`24` ANDs each via `5` degree-`1` places + `1` degree-`2` place on $\mathbb{P}^1(\mathbb{F}_4)$).

Selecting exact degree sums `105`, `121`, and `133` with zero wasted degree yields symmetric `AD = 1` bilinear factorizations with **`250` ANDs** ($m=53$: `4.717m`), **`294` ANDs** ($m=61$: `4.820m`), and **`330` ANDs** ($m=67$: `4.925m`). Factoring both the evaluation map $U$ (input $\to$ CRT residues $\to$ local products) and the reconstruction map $W$ (local products $\to$ CRT residues $\to$ reduced field output) into two algebraic stages cuts linear XOR overhead nearly in half compared to flattened transforms, and enables shared-$W$ accumulation (`dot4/5/6`) and shared-$U$ broadcast (`scale4/5/6`) matched to RYDE's rank weights $r \in \{4, 5, 6\}$.

### 2. Mirath: Bilinear Tensor Composition for $\mathbb{F}_{16}$ MinRank Matrices
Mirath-1a ($m=n=16, r=4$), Mirath-3a ($m=n=19, r=5$), and Mirath-5a ($m=n=22, r=6$) express the secret low-rank matrix as $E = S \cdot C'$ over $\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4 + x + 1)$. Representing each $\mathbb{F}_{16}$ scalar $a$ in the 9-bit symmetric bilinear evaluation domain $U(a) \in \mathbb{F}_2^9$ (`5` XORs, depth `2`) lifts both Strassen's 7-product $2 \times 2$ identity [8] and Laderman's 23-product $3 \times 3$ identity [9] (both exact over characteristic `2` where $-1 = +1$) directly into the 9-wire domain:
- Every entry of $A$ and $B$ undergoes $U$ **once**, all block additions and bilinear multiplications occur coordinate-wise across the `9` lanes at strict **`AD = 1`**, and the 9-to-4 reconstruction transform $W$ executes **once** per output matrix entry.
- For joint Gaussian-elimination pivots $(a^{-1}, [a \ne 0])$, augmenting the `5`-AND (`AD = 3`) and `6`-AND (`AD = 2`) $\mathbb{F}_{16}$ inversion cores [7, 12] with a single bilinear product of existing internal wires evaluates $[a \ne 0]$ in **`6` ANDs (`AD = 3`)** and **`7` ANDs (`AD = 2`)**.

### 3. PERK: Constant-Free Sparse-Prime $\mathbb{F}_{1021}$ Arithmetic ($2^{10} \equiv 3 \pmod{1021}$)
Because $q = 1021 = 2^{10} - 3$, the only non-canonical 10-bit states are `1021`, `1022`, and `1023`. For any 11-bit sum $s = s_{0..9} + 2^{10} s_{10} \in [0, 2041]$:
- The wrap predicate $[s \ge 1021]$ has disjoint upper/lower terms ($s_{10} = 1$ and $s_{2..9} = 1 \land (s_0 \lor s_1)$ never coincide for $s \le 2041$), giving the constant-free pure-`{AND, XOR}` identity
  $$w = s_{10} \oplus \Big(\big(\textstyle\bigwedge_{i=2}^9 s_i\big) \land (s_0 \oplus s_1 \oplus (s_0 \land s_1))\Big).$$
- Subtracting $1021 w$ modulo $2^{10}$ equals adding $+3w$ modulo $2^{10}$, where the carry into bit $i \ge 2$ is $c_i = w \land ((s_0 \lor s_1) \land \bigwedge_{j=2}^{i-1} s_j)$ — reusing the exact prefix chain already computed for $w$ so all carry bits resolve in one parallel `AND` layer.
- Modular subtraction $(a - b) \bmod 1021$ uses the exact 1-AND pure-`{AND, XOR}` full-subtractor borrow $b_{\text{out}} = b \oplus ((a \oplus b_{\text{in}}) \land (b \oplus b_{\text{in}}))$ and complementary propagate tracking $X_i = a_i \oplus b_i$ in the Sklansky prefix tree (`19A @ AD=19` / `53A @ AD=8`).
- Squaring (`45` cross-product ANDs vs. `100`), multiplication (`100` partial products), and 4-lane `dot4` (`400` partial products) compress and fold upper weights via $2^{10} \equiv 1 + 2 \pmod{1021}$ using Boyar–Peralta 1-AND full adders before a single final wrap.
- Oblivious PKP permutations compose the 10-bit `cswap` (`10` ANDs at `AD = 1`) into a 5-switch 4-element Waksman network [11] (`50` ANDs at `AD = 3`) spanning all `24` elements of $S_4$.

---

## Verified Circuit Inventory (`circuits/index.json`)

### Table 1: RYDE Rank-Metric Arithmetic ($\mathbb{F}_{2^{53}}$, $\mathbb{F}_{2^{61}}$, $\mathbb{F}_{2^{67}}$, LSB-first)

| Circuit | Point | I/O | Total Gates | AND | XOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `ryde_gf2_53_mul_a250_ad1_g3984_gd21` | `min_and` | `106 -> 53` | **3,984** | **250** | 3,734 | 0 | 21 | **1** |
| `ryde_gf2_53_mul_a588_ad1_g3802_gd17` | `compact` | `106 -> 53` | **3,802** | **588** | 3,214 | 0 | 17 | **1** |
| `ryde_gf2_53_sq_a0_ad0_g85_gd3` | `exact` | `53 -> 53` | **85** | **0** | 85 | 0 | 3 | **0** |
| `ryde_gf2_53_dot4_a1000_ad1_g12240_gd23` | `min_and` | `424 -> 53` | **12,240** | **1,000** | 11,240 | 0 | 23 | **1** |
| `ryde_gf2_53_scale4_a1000_ad1_g12558_gd21` | `min_and` | `265 -> 212` | **12,558** | **1,000** | 11,558 | 0 | 21 | **1** |
| `ryde_gf2_61_mul_a294_ad1_g5102_gd22` | `min_and` | `122 -> 61` | **5,102** | **294** | 4,808 | 0 | 22 | **1** |
| `ryde_gf2_61_mul_a701_ad1_g4594_gd17` | `compact` | `122 -> 61` | **4,594** | **701** | 3,893 | 0 | 17 | **1** |
| `ryde_gf2_61_sq_a0_ad0_g91_gd3` | `exact` | `61 -> 61` | **91** | **0** | 91 | 0 | 3 | **0** |
| `ryde_gf2_61_dot5_a1470_ad1_g19246_gd25` | `min_and` | `610 -> 61` | **19,246** | **1,470** | 17,776 | 0 | 25 | **1** |
| `ryde_gf2_61_scale5_a1470_ad1_g19614_gd22` | `min_and` | `366 -> 305` | **19,614** | **1,470** | 18,144 | 0 | 22 | **1** |
| `ryde_gf2_67_mul_a330_ad1_g6005_gd24` | `min_and` | `134 -> 67` | **6,005** | **330** | 5,675 | 0 | 24 | **1** |
| `ryde_gf2_67_mul_a831_ad1_g5530_gd18` | `compact` | `134 -> 67` | **5,530** | **831** | 4,699 | 0 | 18 | **1** |
| `ryde_gf2_67_sq_a0_ad0_g100_gd3` | `exact` | `67 -> 67` | **100** | **0** | 100 | 0 | 3 | **0** |
| `ryde_gf2_67_dot6_a1980_ad1_g26695_gd27` | `min_and` | `804 -> 67` | **26,695** | **1,980** | 24,715 | 0 | 27 | **1** |
| `ryde_gf2_67_scale6_a1980_ad1_g27335_gd24` | `min_and` | `469 -> 402` | **27,335** | **1,980** | 25,355 | 0 | 24 | **1** |

### Table 2: Mirath MinRank Arithmetic ($\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4 + x + 1)$, LSB-first)

| Circuit | Point | I/O | Total Gates | AND | XOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `mirath_gf16_mul_a9_ad1_g31_gd6` | `min_and` | `8 -> 4` | **31** | **9** | 22 | 0 | 6 | **1** |
| `mirath_gf16_sq_a0_ad0_g2_gd1` | `exact` | `4 -> 4` | **2** | **0** | 2 | 0 | 1 | **0** |
| `mirath_gf16_dot4_a36_ad1_g115_gd8` | `min_and` | `32 -> 4` | **115** | **36** | 79 | 0 | 8 | **1** |
| `mirath_gf16_dot5_a45_ad1_g143_gd9` | `min_and` | `40 -> 4` | **143** | **45** | 98 | 0 | 9 | **1** |
| `mirath_gf16_dot6_a54_ad1_g171_gd9` | `min_and` | `48 -> 4` | **171** | **54** | 117 | 0 | 9 | **1** |
| `mirath_gf16_scale4_a36_ad1_g109_gd6` | `min_and` | `20 -> 16` | **109** | **36** | 73 | 0 | 6 | **1** |
| `mirath_gf16_scale5_a45_ad1_g135_gd6` | `min_and` | `24 -> 20` | **135** | **45** | 90 | 0 | 6 | **1** |
| `mirath_gf16_scale6_a54_ad1_g161_gd6` | `min_and` | `28 -> 24` | **161** | **54** | 107 | 0 | 6 | **1** |
| `mirath_gf16_matmul_2x2x2_a63_ad1_g313_gd9` | `min_and` | `32 -> 16` | **313** | **63** | 250 | 0 | 9 | **1** |
| `mirath_gf16_matmul_2x4x2_a126_ad1_g614_gd10` | `min_and` | `64 -> 16` | **614** | **126** | 488 | 0 | 10 | **1** |
| `mirath_gf16_matmul_2x5x2_a162_ad1_g706_gd11` | `min_and` | `80 -> 16` | **706** | **162** | 544 | 0 | 11 | **1** |
| `mirath_gf16_matmul_2x6x2_a189_ad1_g915_gd11` | `min_and` | `96 -> 16` | **915** | **189** | 726 | 0 | 11 | **1** |
| `mirath_gf16_matmul_3x3x3_a207_ad1_g1134_gd11` | `min_and` | `72 -> 36` | **1,134** | **207** | 927 | 0 | 11 | **1** |
| `mirath_gf16_matmul_4x4x4_a441_ad1_g2575_gd12` | `min_and` | `128 -> 64` | **2,575** | **441** | 2,134 | 0 | 12 | **1** |
| `mirath_gf16_inv_nz_a6_ad3_g41_gd8` | `min_and` | `4 -> 5` | **41** | **6** | 35 | 0 | 8 | **3** |
| `mirath_gf16_inv_nz_a7_ad2_g33_gd6` | `min_ad` | `4 -> 5` | **33** | **7** | 26 | 0 | 6 | **2** |

### Table 3: PERK Sparse-Prime Arithmetic & Oblivious Permutation Gadgets ($\mathbb{F}_{1021}$, LSB-first)

| Circuit | Point | I/O | Total Gates | AND | XOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `perk_gf1021_add_a28_ad19_g79_gd38` | `min_and` | `20 -> 10` | **79** | **28** | 51 | 0 | 38 | **19** |
| `perk_gf1021_add_a54_ad9_g102_gd15` | `min_ad` | `20 -> 10` | **102** | **54** | 48 | 0 | 15 | **9** |
| `perk_gf1021_sub_a19_ad19_g79_gd49` | `min_and` | `20 -> 10` | **79** | **19** | 60 | 0 | 49 | **19** |
| `perk_gf1021_sub_a53_ad8_g168_gd18` | `min_ad` | `20 -> 10` | **168** | **53** | 115 | 0 | 18 | **8** |
| `perk_gf1021_sq_a138_ad36_g415_gd79` | `min_and` | `10 -> 10` | **415** | **138** | 277 | 0 | 79 | **36** |
| `perk_gf1021_sq_a190_ad19_g519_gd38` | `min_ad` | `10 -> 10` | **519** | **190** | 329 | 0 | 38 | **19** |
| `perk_gf1021_mul_a238_ad38_g695_gd85` | `min_and` | `20 -> 10` | **695** | **238** | 457 | 0 | 85 | **38** |
| `perk_gf1021_mul_a307_ad21_g882_gd46` | `min_ad` | `20 -> 10` | **882** | **307** | 575 | 0 | 46 | **21** |
| `perk_gf1021_dot4_a850_ad40_g2536_gd96` | `min_and` | `80 -> 10` | **2,536** | **850** | 1,686 | 0 | 96 | **40** |
| `perk_gf1021_dot4_a1031_ad31_g3333_gd77` | `min_ad` | `80 -> 10` | **3,333** | **1,031** | 2,302 | 0 | 77 | **31** |
| `perk_gf1021_cswap_a10_ad1_g40_gd3` | `exact` | `21 -> 20` | **40** | **10** | 30 | 0 | 3 | **1** |
| `perk_gf1021_waksman4_a50_ad3_g200_gd9` | `exact` | `45 -> 40` | **200** | **50** | 150 | 0 | 9 | **3** |
| `perk_gf1021_ge1021_a9_ad4_g11_gd4` | `exact` | `10 -> 1` | **11** | **9** | 2 | 0 | 4 | **4** |
| `perk_gf1021_is_nonzero_a9_ad4_g27_gd8` | `exact` | `10 -> 1` | **27** | **9** | 18 | 0 | 8 | **4** |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (checks `SHA256SUMS`, strict `circuits/index.json` parity, pure `{AND, XOR}` basis with `0 NOT` / `0 XNOR` / `0` dead gates, exact $f(0) = 0$, structural bilinearity + all $m^2$ standard-basis pairs for all six RYDE multipliers, exhaustive checks on $\mathbb{F}_{16}$ `mul`/`sq`/`inv_nz` (`256`/`16`/`16`) and unary $\mathbb{F}_{1021}$ gadgets `sq`/`ge1021`/`is_nonzero` (`1,021`/`1,024`/`1,024`), all `32/32` Waksman switch configurations realizing `24/24` permutations of $S_4$, $\ge 1{,}024$ randomized plus corner-case vectors on binary and multi-operand gadgets including $\mathbb{F}_{1021}$ `add`/`sub`/`mul`/`dot4`/`cswap`, and fail-closed last-gate mutation controls):

```bash
sha256sum -c SHA256SUMS
python3 verify_ryde_mirath_perk_circuits.py
```

---

## References

1. N. Aragon, M. Bardet, L. Bidoux, J.-J. Chi-Domínguez, V. Dyseryn, T. Feneuil, P. Gaborit, R. Neveu, M. Rivain, and J.-P. Tillich, *RYDE: A Digital Signature Scheme Based on the Rank Syndrome Decoding Problem*, NIST PQC Additional Digital Signatures Round 2 Specification v2.0 (2025), `https://pqc-ryde.org/`.
2. G. Adj, N. Aragon, S. Barbero, M. Bardet, E. Bellini, L. Bidoux, J.-J. Chi-Domínguez, V. Dyseryn, A. Esser, T. Feneuil, P. Gaborit, R. Neveu, L. Rivera-Zamarripa, M. Rivain, C. Sanna, J.-P. Tillich, J. Verbel, and F. Zweydinger, *Mirath: A Digital Signature Scheme Based on the MinRank Problem*, NIST PQC Additional Digital Signatures Round 2 Specification v2.0 (2025), `https://pqc-mirath.org/`.
3. N. Aaraj, S. Bettaieb, L. Bidoux, A. Budroni, V. Dyseryn, A. Esser, T. Feneuil, P. Gaborit, M. Kulkarni, V. Mateu, M. Palumbi, L. Perin, M. Rivain, J.-P. Tillich, and K. Xagawa, *PERK: A Digital Signature Scheme Based on the Permuted Kernel Problem*, NIST PQC Additional Digital Signatures Round 2 Specification v2.0 (2025), `https://pqc-perk.org/`.
4. D. V. Chudnovsky and G. V. Chudnovsky, *Algebraic Complexities and Algebraic Curves over Finite Fields*, Journal of Complexity 4(4):285–316 (1988); S. Ballet, A. Bonnecaze, and M. Tukumuli, *On the Tensor Rank of Multiplication in Finite Extensions of Finite Fields and Related Issues in Algebraic Geometry*, Russian Mathematical Surveys 70(1):29–58 (2015).
5. P. L. Montgomery, *Five, Six, and Seven-Term Karatsuba-Like Formulae*, IEEE Transactions on Computers 54(3):362–369 (2005).
6. M. Cenk and M. A. Hasan, *Some New Results on Binary Polynomial Multiplication*, IEEE Transactions on Computers 64(4):1041–1054 (2015); M. G. Find and R. Peralta, *Better Circuits for Binary Polynomial Multiplication*, IEEE Transactions on Computers 68(4):624–630 (2019).
7. J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049, pp. 178–189 (IACR ePrint 2009/191).
8. V. Strassen, *Gaussian Elimination Is Not Optimal*, Numerische Mathematik 13(4):354–356 (1969).
9. J. D. Laderman, *A Noncommutative Algorithm for Multiplying $3 \times 3$ Matrices Using 23 Multiplications*, Bulletin of the American Mathematical Society 82(1):126–128 (1976).
10. A. Fawzi, M. Balog, A. Huang, T. Hubert, B. Romera-Paredes, M. Barekatain, A. Novikov, F. J. R. Ruiz, J. Schrittwieser, G. Swirszcz, D. Silver, D. Hassabis, and P. Kohli, *Discovering Faster Matrix Multiplication Algorithms with Reinforcement Learning*, Nature 610:47–53 (2022).
11. A. Waksman, *A Permutation Network*, Journal of the Association for Computing Machinery 15(1):159–163 (1968).
12. NIST Circuit Complexity Project (`https://github.com/usnistgov/Circuits`); N. Smart, *Bristol Fashion MPC Circuits* (`https://nigelsmart.github.io/MPC-Circuits/`); VerifyHash Circuit Releases `221` and `225` (`https://github.com/VerifyHash`, 2026).
13. M. Cenk and F. Özbudak, *Improved Polynomial Multiplication Formulas over $\mathbb{F}_2$ Using Chinese Remainder Theorem*, IEEE Transactions on Computers 58(4):572–576 (2009); M. Cenk and F. Özbudak, *On Multiplication in Finite Fields*, Journal of Complexity 26(2):172–186 (2010).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T13:35:09Z`
- **Strongest Prior Published Record Checked:** I found no published gate-level netlist or exact verified AND/gate count for GF(2^53), GF(2^61) or GF(2^67) field multiplication, Mirath GF(16) matrix tiles, or PERK GF(1021) modular arithmetic. The closest non-netlist prior work is: (1) Cenk and Ozbudak, IEEE TC 58(4) 2009, the CRT bilinear polynomial-multiplication framework (cited as [13]); (2) De Piccoli, Visconti and Rizzo, ePrint 2018/091 / JCEN, new upper bounds on M(n) for binary polynomial multiplication (not cited; its table was paywalled or blocked, so I could not read M(53), M(61) or M(67)); (3) Fawzi et al., Nature 2022, 47 multiplications for 4x4 matrix multiplication in characteristic 2, implying 423 AND at F16. That beats the 441-AND 4x4x4 tile, and the README already discloses it and makes no optimality claim for that tile. For GF(16) multiplication the strongest comparable is 9 AND (mu_2(4)=9) with 35 gates in VerifyHash release 225 [12]; this release has 9 AND and 31 gates.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2018/091 (De Piccoli, Visconti, Rizzo, Polynomial multiplication over binary finite fields: new upper bounds; PDF returned HTTP 403, so the table could not be read)
  - https://eprint.iacr.org/2012/110 (Barbulescu, Detrey, Estibals, Zimmermann, Finding optimal formulae for bilinear maps)
  - https://eprint.iacr.org/2015/094 (Cenk and Hasan, Some new results on binary polynomial multiplication)
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC6774206/ (Find and Peralta, Better Circuits for Binary Polynomial Multiplication; tables cover n<=7 only)
  - https://avesis.metu.edu.tr/yayin/63e384f5-3564-4a3b-9d7b-ee90b7c85c85/improved-polynomial-multiplication-formulas-over-f-2-using-chinese-remainder-theorem (Cenk and Ozbudak, IEEE TC 2009)
  - https://www.cs.yale.edu/homes/peralta/CircuitStuff/CMT.html (Peralta circuit minimization benchmarks)
  - https://github.com/usnistgov/Circuits
  - https://arxiv.org/pdf/2409.07501 (QUBO paper: optimality of the 9-AND GF(2^4) multiplier is still open)
<!-- VERIFYHASH_PRIOR_ART_END -->
