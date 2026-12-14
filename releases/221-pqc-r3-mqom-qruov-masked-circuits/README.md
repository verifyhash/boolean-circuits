# Pure-{AND, XOR} Masked Boolean Circuits for NIST PQC Round-3 Candidates QR-UOV and MQOM v2.1/v3

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25180519.svg)](https://doi.org/10.5281/zenodo.25180519)

This release provides **44** machine-verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR}` (**0 `NOT` gates**, **0 `XNOR` gates**, **0 `OR` gates**, **0 dead gates**, and exact zero-input invariant $f(0) = 0$) for two NIST PQC Additional Digital Signatures Round-3 candidates (NIST IR 8610, May 2026) whose gate-level arithmetic netlists are absent from both `usnistgov/Circuits` (`master/data/slp`) and `nigelsmart.github.io/MPC-Circuits`:

1. **QR-UOV Round 3 (`qruov/round3`, `qruov_param.h`, `gf.h`, `fql.h`) — First Open-Source Gate-Level Pure-`{AND, XOR}` Masked Arithmetic Suite:**
   - **Self-Dual Masked Prime-Field Inversions & Gaussian-Elimination Pivots ($q \in \{7, 31, 127\}$):**
     - $\mathbb{F}_7$: $a^{-1} \bmod 7$ is the **0-AND, 0-XOR wire permutation** $(x_0, x_1, x_2) \mapsto (x_0, x_2, x_1)$ on $[0, 6]$; joint pivot $(a^{-1} \bmod 7, [a \ne 0])$ takes **2 AND gates at `AD = 2`** (`6g`).
     - $\mathbb{F}_{31}$: $a^{-1} \bmod 31$ in **10 AND gates at `AD = 2`** (`53g`, proven minimum AND-depth for ANF degree 3; **`-97.3%` ANDs** vs. 7-mul Fermat powering $a^{29} \bmod 31$ at `371A`); joint pivot in **13 ANDs (`AD = 3`)** and **17 ANDs (`AD = 2`)**.
     - $\mathbb{F}_{127}$: $a^{-1} \bmod 127$ in **44 AND gates at `AD = 3`** (`238g`, proven minimum AND-depth for ANF degree 5; **`-95.3%` ANDs** vs. 9-mul Fermat powering $a^{125} \bmod 127$ at `927A`); joint pivot in **47 AND gates at `AD = 3`** (`251g`).
   - **Complete Mersenne Prime-Field Arithmetic ($\mathbb{F}_7, \mathbb{F}_{31}, \mathbb{F}_{127}$):** Pure-`{AND, XOR}` modular `add`, `sub`, and `mul` with low-depth circular prefix adders/subtractors (`AD = 2` for $\mathbb{F}_7$, `AD = 3` for $\mathbb{F}_{31}$ and $\mathbb{F}_{127}$) and `3k - 2` Min-AND ripple end-around-carry units (`7A`, `13A`, `19A`).
   - **All Five Official Round-3 Quotient-Ring Multipliers $\mathbb{F}_q[x]/(f(x))$:** Min-AND and Min-AD Pareto circuits for $\mathbb{F}_{31}[x]/(x^3-x-1)$, $\mathbb{F}_{127}[x]/(x^3-x-1)$, $\mathbb{F}_7[x]/(x^{10}-2x-1)$, $\mathbb{F}_{31}[x]/(x^{10}-5x^3-1)$, and $\mathbb{F}_{127}[x]/(x^{10}-2x^3-1)$, reducing AND count by **`-15.5%` to `-34.8%`** over schoolbook `fql_mul` reference composition and achieving **`AD = 14`–`19`** via flat deferred-reduction cyclic bit-heaps.
2. **MQOM v2.1 / v3 (`mqom/mqom-v3`, `fields_ref.h`, `fields_bitsliced/`) — Explicit Native-Basis `AD = 1` Pure-`{AND, XOR}` Netlists:**
   - **$\mathbb{F}_{2^{16}} = \mathbb{F}_{256}[X]/(X^2 + X + 32)$ (`mqom_gf256to2_mul`):** **60 AND gates at `AD = 1`** (`545` total gates, `GD = 12`), an explicit pure-`{AND, XOR}` netlist in MQOM's native basis realizing the published Chudnovsky-type projective-line bilinear bound $\mu_4(8) = 20 \implies \mu_2(16) \le 60$ of Ballet et al. [4, 5] (5 degree-1 places on $\mathbb{P}^1(\mathbb{F}_4)$ + 5 irreducible quadratic places, yielding $20$ $\mathbb{F}_4$-multiplications). This matches the published $\mu_2(16) \le 60$ tensor-rank bound while reducing AND count by **`-68.8%`** vs. MQOM default bitsliced (`192A`) and **`-44.4%`** vs. MQOM composite bitsliced (`108A`).
   - **Mixed-Field Multiplications (`AD = 1`):** Explicit pure-`{AND, XOR}` netlists via the standard subfield vector-space decomposition ($d \times \mu_2(4) = 9d$ ANDs) in MQOM's `rho -> 0xE0` basis: $\mathbb{F}_{16} \times \mathbb{F}_{256} \to \mathbb{F}_{256}$ in **18 AND gates** (**`-50.0%`** vs. MQOM composite lift `36A`, **`-71.9%`** vs. default `64A`); $\mathbb{F}_{16} \times \mathbb{F}_{2^{16}} \to \mathbb{F}_{2^{16}}$ in **36 AND gates** (**`-50.0%`** vs. MQOM composite `72A`); and $\mathbb{F}_{256} \times \mathbb{F}_{2^{16}} \to \mathbb{F}_{2^{16}}$ in **48 AND gates** (**`-33.3%`** vs. MQOM composite `72A`).
   - **Base Fields & Batched Kernels (`AD = 1`):** $\mathbb{F}_{16}$ (`9A`, `35g`), $\mathbb{F}_{256}$ (`24A`, `146g`), shared-$W$ inner products (`mqom_gf16_dot4` `36A`, `mqom_gf256_dot4` `96A`, `mqom_gf256to2_dot2` `120A`), and shared-$U$ scalar-vector kernel (`mqom_gf256_scale4` `96A`).

Because every circuit uses strictly `{AND, XOR}` gates and satisfies $f(0) = 0$, every linear gate executes share-by-share with zero randomness in arbitrary-order Boolean masking (ISW/HPC/PINI) and Garbled-Circuit / Free-XOR MPC protocols.

---

## Comparison Against Published Baselines

Live repository audits (December 2026) confirm that neither `usnistgov/Circuits` (`master/data/slp/gf`: only `gf64-630`, `gf128-730`, `gf128-740`, `gf256-84310`) nor `nigelsmart.github.io/MPC-Circuits` contains gate-level circuits for QR-UOV prime-field inversions or quotient-ring multipliers, nor explicit MQOM-basis mixed/extension-field multipliers ($\mathbb{F}_{2^{16}}$, $\mathbb{F}_{16}\times\mathbb{F}_{256}$, $\mathbb{F}_{16}\times\mathbb{F}_{2^{16}}$).

### Table 1: QR-UOV Round-3 Masked Inversions & Official Quotient-Ring Multipliers (Greenfield Gate-Level Suite)

No published pure-`{AND, XOR}` `.slp` circuits for QR-UOV inversions or quotient-ring multipliers were found in `usnistgov/Circuits`, `MPC-Circuits`, or prior masking literature: Norga et al. [12] (CT-RSA 2025 / ePrint 2024/1777) mask Gaussian elimination at arbitrary order for multivariate- and code-based PQC (including QR-UOV) at the algebraic gadget level, Kundu et al. [11] (`mUOV`, ePrint 2024/1875) mask UOV, and Coron–Gérard–Zhang [13] (TCHES 2026 / ePrint 2026/048) mask linear-system solving for UOV, none publishing gate-level `{AND, XOR}` netlists for QR-UOV; VerifyHash 202 [9] covers CROSS mod-7/127 scalar addition/multiplication. For transparent arithmetic reference (self-built reference compositions, not published gate-level baselines), the baseline column shows standard masked Fermat powering $a^{q-2} \bmod q$ and schoolbook `fql_mul` composition (`qruov/round3/src/fql.h` [3]) instantiated with our own Min-AND prime-field units:

| QR-UOV Primitive (`qruov/round3`) | Reference Arithmetic Composition Baseline | **This Release: Min-AND** | **This Release: Min-AD** | AND / Depth Reduction |
| :--- | :--- | :--- | :--- | :--- |
| $\mathbb{F}_7$ inversion (`a^-1 mod 7`) | Fermat $a^5$ ($3\times 19\text{A} = 57\text{A}$, `AD=21`) | **0 AND** (wire swap `(x0,x2,x1)`); `inv_nz`: **2A**, `AD=2` (`6g`) | **0 AND**, `AD=0`; `inv_nz`: **2A**, `AD=2` | **-100%** AND for `inv` (`-96.5%` incl. `nz`) |
| $\mathbb{F}_{31}$ inversion (`a^-1 mod 31`) | Fermat $a^{29}$ ($7\times 53\text{A} = 371\text{A}$, `AD=91`) | **10 AND**, **`AD=2`** (`53g`); `inv_nz`: **13A**, `AD=3` (`63g`) | **10 AND**, **`AD=2`**; `inv_nz`: **17A**, **`AD=2`** (`70g`) | **-97.3%** AND, **-97.8%** AD (`AD=2` proven min) |
| $\mathbb{F}_{127}$ inversion (`a^-1 mod 127`) | Fermat $a^{125}$ ($9\times 103\text{A} = 927\text{A}$, `AD=162`) | **44 AND**, **`AD=3`** (`238g`); `inv_nz`: **47A**, **`AD=3`** (`251g`) | **44 AND**, **`AD=3`** (`238g`) | **-95.3%** AND, **-98.1%** AD (`AD=3` proven min) |
| $\mathbb{F}_{31}[x]/(x^3 - x - 1)$ mul | Schoolbook `fql_mul` ($9\times 53 + 8\times 13 = 581\text{A}$) | **491 AND**, `AD=22` (`1,423g`) | **597 AND**, **`AD=14`** (`1,782g`, `GD=33`) | **-15.5%** AND (Min-AND) / **`AD=14`** (Min-AD) |
| $\mathbb{F}_{127}[x]/(x^3 - x - 1)$ mul | Schoolbook `fql_mul` ($9\times 103 + 8\times 19 = 1,079\text{A}$) | **906 AND**, `AD=67` (`2,544g`) | **1,152 AND**, **`AD=15`** (`3,504g`, `GD=36`) | **-16.0%** AND (5-mul Toom-3) / **`AD=15`** (Min-AD) |
| $\mathbb{F}_7[x]/(x^{10} - 2x - 1)$ mul | Schoolbook `fql_mul` ($100\times 19 + 99\times 7 = 2,593\text{A}$) | **1,781 AND**, `AD=32` (`4,870g`) | **2,136 AND**, **`AD=14`** (`6,691g`, `GD=37`) | **-31.3%** AND (Karatsuba + 5x5 bit-heap) / **`AD=14`** |
| $\mathbb{F}_{31}[x]/(x^{10} - 5x^3 - 1)$ mul | Schoolbook `fql_mul` ($100\times 53 + 108\times 13 = 6,704\text{A}$) | **4,686 AND**, `AD=63` (`13,191g`) | **7,176 AND**, **`AD=19`** (`24,829g`, `GD=48`) | **-30.1%** AND (Karatsuba + 5x5 bit-heap) / **`AD=19`** |
| $\mathbb{F}_{127}[x]/(x^{10} - 2x^3 - 1)$ mul | Schoolbook `fql_mul` ($100\times 103 + 99\times 19 = 12,181\text{A}$) | **7,940 AND**, `AD=96` (`21,061g`) | **11,935 AND**, **`AD=19`** (`38,371g`, `GD=48`) | **-34.8%** AND (45-mul Karatsuba) / **`AD=19`** |

### Table 2: MQOM v2.1 / v3 Finite-Field & Mixed-Field Arithmetic (`AD = 1`)

The MQOM circuits match published bilinear tensor-rank bounds ($\mu_2(4)=9$, $\mu_2(8)=24$, $\mu_2(16)\le 60$) rather than lowering theoretical rank bounds, and provide the first open-source, machine-verified pure-`{AND, XOR}` netlists in MQOM's native `mqom-v3` basis, reducing AND count by `-25.0%` to `-71.9%` relative to `mqom-v3`'s own bitsliced implementations [2]:

| Primitive (Exact `mqom/mqom-v3` Spec) | Published Literature & Reference Implementation Baselines | **This Release (`{AND, XOR}`, `AD=1`)** | Comparison vs. Prior Art |
| :--- | :--- | :--- | :--- |
| $\mathbb{F}_{16}$ mul (`0x13`) | `mqom-v3` composite `GF16_MUL` [2]: **12A**; Jain `final_f4.slp` [8]: **10A** (30g); VerifyHash 120 [9]: **9A** (31g) | **9 AND**, `35g`, `GD=6` | Ties $\mu_2(4)=9$ bilinear bound & VerifyHash 120 (more XORs than Jain/120); **-25.0%** vs. `mqom-v3` |
| $\mathbb{F}_{256}$ mul (`0x11B`) | `mqom-v3` default [2]: **64A**; NIST `gf256-84310` [7]: **48A** (117g); `mqom-v3` composite [2]: **36A**; Jain `aes108_d12` [8]: **34A** (108g); Barbulescu et al. [6] / VerifyHash 120 [9]: **24A** | **24 AND**, `146g`, `GD=10` | Ties published 24A bilinear bound [6] (more total gates than Jain/NIST); **-33.3%** vs. `mqom-v3` composite |
| $\mathbb{F}_{16} \times \mathbb{F}_{256} \to \mathbb{F}_{256}$ (`rho -> 0xE0`) | Standard subfield vector-space bound $2\mu_2(4)=$ **18A**; `mqom-v3` `gf16_lift` + `gf256_mult` [2]: **64A** default / **36A** composite | **18 AND**, `82g`, `GD=10` | Realizes $2\mu_2(4)=18\text{A}$ explicitly in MQOM basis; **-50.0%** vs. `mqom-v3` composite (`-71.9%` vs. default) |
| $\mathbb{F}_{2^{16}} = \mathbb{F}_{256}[X]/(X^2+X+32)$ | Ballet et al. Chudnovsky-type bound $\mu_2(16) \le 3\mu_4(8)=$ **60A** [4, 5]; `mqom-v3` Karatsuba $3\times \mathbb{F}_{256}$ [2]: **192A** default / **108A** composite | **60 AND**, `545g`, `GD=12` | **Ties** published $\mu_2(16)\le 60$ bound [4, 5] as first explicit MQOM-basis `{AND, XOR}` netlist; **-44.4%** vs. `mqom-v3` composite (`-68.8%` vs. default) |
| $\mathbb{F}_{16} \times \mathbb{F}_{2^{16}} \to \mathbb{F}_{2^{16}}$ | Standard subfield vector-space bound $4\mu_2(4)=$ **36A**; `mqom-v3` lift + $2\times \mathbb{F}_{256}$ [2]: **128A** default / **72A** composite | **36 AND**, `157g`, `GD=10` | Realizes $4\mu_2(4)=36\text{A}$ explicitly in MQOM basis; **-50.0%** vs. `mqom-v3` composite (`-71.9%` vs. default) |
| $\mathbb{F}_{256} \times \mathbb{F}_{2^{16}} \to \mathbb{F}_{2^{16}}$ | Standard $2\times\mu_2(8)=$ **48A**; `mqom-v3` $2\times \mathbb{F}_{256}$ [2]: **128A** default / **72A** composite | **48 AND**, `260g`, `GD=10` | Realizes $2\times 24=48\text{A}$ with shared-$U$ precomputation; **-33.3%** vs. `mqom-v3` composite |

> **Scope & Optimality Note:** All counts above are verified programmatically against `circuits/index.json` by `verify_mqom_qruov_circuits.py`. No claim of global gate-count or multiplicative-complexity optimality is made for any multi-output circuit; proven minimum-depth notes refer strictly to the algebraic-degree lower bound $\mathrm{AD} \ge \lceil \log_2 \deg(f) \rceil$ for $\mathbb{F}_{31}$ (deg 3) and $\mathbb{F}_{127}$ (deg 5) inversions. For MQOM, the 9A / 24A / 60A and $d\times\mu$ counts match published bilinear tensor-rank bounds [4, 5, 6] and contribute explicit MQOM-basis pure-`{AND, XOR}` netlists. On total gate count (AND + XOR), Jain [8] and NIST [7] have fewer total gates for standalone $\mathbb{F}_{16}$ and $\mathbb{F}_{256}$ multipliers, whereas this release targets minimum AND count and minimum AND depth in the zero-`NOT` `{AND, XOR}` basis.

---

## Intrinsic Algebraic Structure

### 1. QR-UOV Mersenne Prime-Field Self-Duality & Circular End-Around-Carry Arithmetic
All three QR-UOV field sizes are Mersenne primes $q = 2^k - 1$ ($k \in \{3, 5, 7\}$):
- **Complement-Invariance & Degree-Drop Theorem for $\mathrm{inv}_q$:** For every $a \in [1, q-1]$, $(q - a)^{-1} \equiv q - a^{-1} \pmod q$, and $q - a = (2^k - 1) \oplus a = \overline{a}$. Extending $\mathrm{inv}_q(0) = 0$ and the unused input $\mathrm{inv}_q(2^k - 1) = 2^k - 1$ makes $\mathrm{inv}_q$ self-dual on the entire hypercube $\mathbb{F}_2^k$ ($\mathrm{inv}_q(\overline{x}) = \overline{\mathrm{inv}_q(x)}$) and anti-equivariant under cyclic bit shifts ($\mathrm{inv}_q(\mathrm{rotl}_1(a)) = \mathrm{rotr}_1(\mathrm{inv}_q(a))$). Consequently, all monomials of degrees $k$ and $k - 1$ vanish identically, lowering algebraic degree from $k$ to $k - 2$:
  - **$q = 7$ ($k = 3$, degree 1):** $\mathrm{inv}_7(x_0, x_1, x_2) = (x_0, x_2, x_1)$ (**0 AND, 0 XOR**).
  - **$q = 31$ ($k = 5$, degree 3):** Each coordinate has closed form $y_i = u_0 \oplus q_i \oplus (q_i \land (S \oplus u_0))$ where $q_0 = x_2 x_3 \oplus x_1 x_4$ (and its cyclic rotations) and $S = \bigoplus_{j=0}^4 x_j$. The four weight-4 sums $r_m = e_2(x) \oplus q_m$ ($m = 0..3$) each have alternating rank 2 (1 AND each), yielding all five $q_i$ in 6 ANDs at `AD = 1`. Because $\bigoplus_{i=0}^4 q_i \land (S \oplus u_0) = 2 e_3(x) \equiv 0 \pmod 2$, the fifth cubic term is the XOR of the first four (`4` ANDs at `AD = 2`), giving **`10` ANDs at `AD = 2`** (exact $\lceil \log_2 3 \rceil = 2$).
  - **$q = 127$ ($k = 7$, degree 5):** Under a $4 + 3$ variable split ($11 + 4 = 15$ monomial ANDs at `AD = 2`), the resulting $15 \times 7 \times 7$ bilinear ANF tensor admits an explicit rank-`29` decomposition over $\mathbb{F}_2$, giving **`44` ANDs at `AD = 3`** (exact $\lceil \log_2 5 \rceil = 3$).
- **Single-Pass Zero-Canonicalization End-Around-Carry (EAC) Adders & Borrow Subtractors:** For $a, b \in [0, 2^k - 2]$, $c_0 = G_{k-1:0} \oplus P_{k-1:0} = \mathrm{carry\_out}(a + b + 1)$ equals $1$ iff $a + b \ge 2^k - 1$, simultaneously performing modular wrap-around and mapping $2^k - 1 \mapsto 0$ in one pass (`3k - 2` ANDs ripple; `AD = 2` for $k=3$ and `AD = 3` for $k \in \{5, 7\}$ circular parallel-prefix). For subtraction $(a - b) \bmod (2^k - 1)$, representing borrow propagate as $p_i = 1 \oplus q_i$ ($q_i = a_i \oplus b_i$) yields pure-`{AND, XOR}` merges $d_{\mathrm{hi}} \oplus d_{\mathrm{lo}} \oplus (q_{\mathrm{hi}} \land d_{\mathrm{lo}})$ with identical AND counts and depths (`0 NOT`, `0 XNOR`).
- **Quotient-Ring Multipliers $\mathbb{F}_q[x]/(f(x))$:** Multiplication by $2^s \bmod (2^k - 1)$ is a zero-gate cyclic bit rotation. Deferred-reduction cyclic bit-heaps compress all $L^2 k^2$ partial products in parallel via 1-AND pure-`{AND, XOR}` Full Adders (`cout = ((x^z)&(y^z))^z`) for `AD = 14`–`19`, while Toom-3 ($L=3$, $q=127$), recursive Karatsuba ($L=10$, $q=127$), and hybrid 2-way Karatsuba with $5 \times 5$ deferred-reduction bit-heap leaves ($L=10$, $q \in \{7, 31\}$) reduce total AND gates.

### 2. MQOM v2.1 / v3 Extension & Mixed-Field Bilinear Realizations
- **$\mathbb{F}_{2^{16}} = \mathbb{F}_{256}[X]/(X^2 + X + 32)$ in 60 ANDs (`AD = 1`):** Implementing the published Chudnovsky-type projective-line algorithm over $\mathbb{F}_4$ ($\mu_4(8) = 20$ [4, 5]; see also Cenk & Özbudak [6]) via an explicit $\mathbb{F}_2$-isomorphism $\mathbb{F}_{2^{16}} \cong \mathbb{F}_4[Y]/(Q_8(Y))$ evaluates over all 5 degree-1 places of $\mathbb{P}^1(\mathbb{F}_4)$ ($\{0, 1, \omega, \omega^2, \infty\}$: 5 $\mathbb{F}_4$-muls, total degree 5) plus 5 monic irreducible quadratics over $\mathbb{F}_4$ ($5 \times 3 = 15$ $\mathbb{F}_4$-muls via Karatsuba, total degree 10). Total degree $5 + 10 = 15 = 2 \cdot 8 - 1$ yields $20$ $\mathbb{F}_4$-multiplications, and 3-AND $\mathbb{F}_4$ Karatsuba produces an exact symmetric `60`-AND netlist at `AD = 1` in MQOM's basis.
- **Mixed-Field Subfield Decomposition ($\mathbb{F}_{16} \times \mathbb{F}_{256}$, $\mathbb{F}_{16} \times \mathbb{F}_{2^{16}}$):** Using the standard subfield vector-space view $\mathbb{F}_{256} \cong \mathbb{F}_{16}^2$ and $\mathbb{F}_{2^{16}} \cong \mathbb{F}_{16}^4$ over $\mathbb{F}_{16}$ (rather than lifting $a \in \mathbb{F}_{16}$ into $\mathbb{F}_{256}$ via $\rho \mapsto \text{0xE0}$ and calling a full $\mathbb{F}_{256}$ multiplier) realizes multiplication by $a \in \mathbb{F}_{16}$ via $d \in \{2, 4\}$ parallel 9-AND $\mathbb{F}_{16}$ multiplications sharing the 9 linear projections $U_{16} a$ (`18` ANDs and `36` ANDs at `AD = 1`).
- **Batched Shared-$U$ / Shared-$W$ Kernels:** In $k$-lane inner products $\sum_{t=0}^{k-1} a_t b_t$ (`mqom_gf16_dot4`, `mqom_gf256_dot4`, `mqom_gf256to2_dot2`), linearity of the CRT reconstruction matrix $W$ allows XOR-accumulating the $R$ bilinear products across all $k$ lanes *before* applying $W$ once, eliminating $(k-1)$ copies of the output reconstruction XOR network.

---

## Complete Verified Circuit Inventory (`circuits/index.json`)

| Circuit ID | Family | I/O | AND | XOR | Total Gates | AD | GD |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `mqom_gf16_mul_a9_ad1_g35_gd6` | MQOM | `8 -> 4` | **9** | 26 | 35 | **1** | 6 |
| `mqom_gf256_mul_a24_ad1_g146_gd10` | MQOM | `16 -> 8` | **24** | 122 | 146 | **1** | 10 |
| `mqom_gf16_gf256_mul_a18_ad1_g82_gd10` | MQOM | `12 -> 8` | **18** | 64 | 82 | **1** | 10 |
| `mqom_gf256to2_mul_a60_ad1_g545_gd12` | MQOM | `32 -> 16` | **60** | 485 | 545 | **1** | 12 |
| `mqom_gf16_gf256to2_mul_a36_ad1_g157_gd10` | MQOM | `20 -> 16` | **36** | 121 | 157 | **1** | 10 |
| `mqom_gf256_gf256to2_mul_a48_ad1_g260_gd10` | MQOM | `24 -> 16` | **48** | 212 | 260 | **1** | 10 |
| `mqom_gf16_dot4_a36_ad1_g131_gd9` | MQOM | `32 -> 4` | **36** | 95 | 131 | **1** | 9 |
| `mqom_gf256_dot4_a96_ad1_g482_gd13` | MQOM | `64 -> 8` | **96** | 386 | 482 | **1** | 13 |
| `mqom_gf256to2_dot2_a120_ad1_g937_gd13` | MQOM | `64 -> 16` | **120** | 817 | 937 | **1** | 13 |
| `mqom_gf256_scale4_a96_ad1_g488_gd10` | MQOM | `40 -> 32` | **96** | 392 | 488 | **1** | 10 |
| `qruov_gf7_add_a7_ad5_g18_gd11` | QR-UOV | `6 -> 3` | **7** | 11 | 18 | **5** | 11 |
| `qruov_gf7_add_a12_ad2_g27_gd6` | QR-UOV | `6 -> 3` | **12** | 15 | 27 | **2** | 6 |
| `qruov_gf7_sub_a7_ad5_g24_gd11` | QR-UOV | `6 -> 3` | **7** | 17 | 24 | **5** | 11 |
| `qruov_gf7_sub_a12_ad2_g39_gd7` | QR-UOV | `6 -> 3` | **12** | 27 | 39 | **2** | 7 |
| `qruov_gf7_mul_a19_ad7_g42_gd15` | QR-UOV | `6 -> 3` | **19** | 23 | 42 | **7** | 15 |
| `qruov_gf7_mul_a24_ad4_g51_gd10` | QR-UOV | `6 -> 3` | **24** | 27 | 51 | **4** | 10 |
| `qruov_gf31_add_a13_ad9_g32_gd19` | QR-UOV | `10 -> 5` | **13** | 19 | 32 | **9** | 19 |
| `qruov_gf31_add_a30_ad3_g60_gd7` | QR-UOV | `10 -> 5` | **30** | 30 | 60 | **3** | 7 |
| `qruov_gf31_sub_a13_ad9_g44_gd19` | QR-UOV | `10 -> 5` | **13** | 31 | 44 | **9** | 19 |
| `qruov_gf31_sub_a30_ad3_g95_gd9` | QR-UOV | `10 -> 5` | **30** | 65 | 95 | **3** | 9 |
| `qruov_gf31_mul_a53_ad13_g132_gd29` | QR-UOV | `10 -> 5` | **53** | 79 | 132 | **13** | 29 |
| `qruov_gf31_mul_a70_ad7_g160_gd17` | QR-UOV | `10 -> 5` | **70** | 90 | 160 | **7** | 17 |
| `qruov_gf127_add_a19_ad13_g46_gd27` | QR-UOV | `14 -> 7` | **19** | 27 | 46 | **13** | 27 |
| `qruov_gf127_add_a49_ad3_g98_gd7` | QR-UOV | `14 -> 7` | **49** | 49 | 98 | **3** | 7 |
| `qruov_gf127_sub_a19_ad13_g64_gd27` | QR-UOV | `14 -> 7` | **19** | 45 | 64 | **13** | 27 |
| `qruov_gf127_sub_a49_ad3_g154_gd9` | QR-UOV | `14 -> 7` | **49** | 105 | 154 | **3** | 9 |
| `qruov_gf127_mul_a103_ad18_g270_gd40` | QR-UOV | `14 -> 7` | **103** | 167 | 270 | **18** | 40 |
| `qruov_gf127_mul_a133_ad8_g322_gd20` | QR-UOV | `14 -> 7` | **133** | 189 | 322 | **8** | 20 |
| `qruov_gf7_inv_nz_a2_ad2_g6_gd4` | QR-UOV | `3 -> 4` | **2** | 4 | 6 | **2** | 4 |
| `qruov_gf31_inv_a10_ad2_g53_gd11` | QR-UOV | `5 -> 5` | **10** | 43 | 53 | **2** | 11 |
| `qruov_gf31_inv_nz_a13_ad3_g63_gd11` | QR-UOV | `5 -> 6` | **13** | 50 | 63 | **3** | 11 |
| `qruov_gf31_inv_nz_a17_ad2_g70_gd11` | QR-UOV | `5 -> 6` | **17** | 53 | 70 | **2** | 11 |
| `qruov_gf127_inv_a44_ad3_g238_gd13` | QR-UOV | `7 -> 7` | **44** | 194 | 238 | **3** | 13 |
| `qruov_gf127_inv_nz_a47_ad3_g251_gd13` | QR-UOV | `7 -> 8` | **47** | 204 | 251 | **3** | 13 |
| `qruov_f31_l3_mul_a491_ad22_g1423_gd54` | QR-UOV | `30 -> 15` | **491** | 932 | 1423 | **22** | 54 |
| `qruov_f31_l3_mul_a597_ad14_g1782_gd33` | QR-UOV | `30 -> 15` | **597** | 1185 | 1782 | **14** | 33 |
| `qruov_f127_l3_mul_a906_ad67_g2544_gd148` | QR-UOV | `42 -> 21` | **906** | 1638 | 2544 | **67** | 148 |
| `qruov_f127_l3_mul_a1152_ad15_g3504_gd36` | QR-UOV | `42 -> 21` | **1152** | 2352 | 3504 | **15** | 36 |
| `qruov_f7_l10_mul_a1781_ad32_g4870_gd76` | QR-UOV | `60 -> 30` | **1781** | 3089 | 4870 | **32** | 76 |
| `qruov_f7_l10_mul_a2136_ad14_g6691_gd37` | QR-UOV | `60 -> 30` | **2136** | 4555 | 6691 | **14** | 37 |
| `qruov_f31_l10_mul_a4686_ad63_g13191_gd139` | QR-UOV | `100 -> 50` | **4686** | 8505 | 13191 | **63** | 139 |
| `qruov_f31_l10_mul_a7176_ad19_g24829_gd48` | QR-UOV | `100 -> 50` | **7176** | 17653 | 24829 | **19** | 48 |
| `qruov_f127_l10_mul_a7940_ad96_g21061_gd216` | QR-UOV | `140 -> 70` | **7940** | 13121 | 21061 | **96** | 216 |
| `qruov_f127_l10_mul_a11935_ad19_g38371_gd48` | QR-UOV | `140 -> 70` | **11935** | 26436 | 38371 | **19** | 48 |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (verifies `SHA256SUMS`, the `F_7` zero-gate inversion identity, all `44` circuits — `27` exhaustively over the entire input domain, `7` wider `AD = 1` MQOM circuits algebraically proven exact over $\mathbb{F}_2^{n_{\text{in}}}$ via all Hamming weight $\le 2$ inputs plus edge and `256` random vectors, and `10` QR-UOV quotient-ring multipliers on structured edge + `1,024` deterministic random vectors — exact metric parity with `circuits/index.json`, `0 NOT` / `0 XNOR` / `0 dead` gates, $f(0) = 0$, and fail-closed last-gate mutation controls on every circuit):

```bash
sha256sum -c SHA256SUMS
python3 verify_mqom_qruov_circuits.py
```

---

## References

1. NIST IR 8610, *Status Report on the Second Round of the Additional Digital Signature Schemes for the NIST Post-Quantum Cryptography Standardization Process* (May 2026), `https://csrc.nist.gov/projects/pqc-dig-sig`.
2. T. Feneuil, M. Rivain, et al., *MQOM: MQ on my Mind* (v2 / v2.1 / v3 Reference & Bitsliced Implementations), `https://mqom.org` and `https://github.com/mqom/mqom-v3` (`fields/fields_ref.h`, `fields_bitsliced/fields_bitsliced_branchconst.h`, `fields_bitsliced/fields_bitsliced_branchconst_composite.h`); Y.-L. Hung, J.-P. Chen, H.-L. Chen, and B.-Y. Yang, *High-Order Masking for MQOM v2.1 Signing*, IACR Cryptology ePrint Archive, Paper 2026/769 (2026), `https://eprint.iacr.org/2026/769`; M. Sarde, N. Debande, and L. Goubin, *Masking Gadgets for MQOM*, IACR ePrint 2026/138, `https://eprint.iacr.org/2026/138`.
3. H. Furue, S. Nakamura, T. Takagi, et al., *QR-UOV: Practical Signature Scheme Based on Quotient Ring*, ASIACRYPT 2021, LNCS 13093, pp. 458–488; Official NIST Round-3 QR-UOV Implementation, `https://github.com/qruov/round3` (`src/qruov_param.h`, `src/gf.h`, `src/fql.h`).
4. S. Ballet, A. Bonnecaze, M. Pacifico, et al., *Multiplication in Finite Fields with Chudnovsky-Type Algorithms on the Projective Line*, WCC 2022 (`https://arxiv.org/abs/2007.16082`, Table 2: $\mu(U_{4,8}) = 20 \implies \mu_2(16) \le 60$).
5. S. Ballet, J. Chaumine, J. Pieltant, M. Rambaud, H. Randriambololona, and R. Rolland, *On the Tensor Rank of Multiplication in Finite Extensions of Finite Fields and Related Issues in Coding Theory*, Russian Mathematical Surveys 76(1), 2021 (`https://arxiv.org/abs/1906.07456`).
6. R. Barbulescu, J. Detrey, N. Estibals, and P. Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, LNCS 7369, pp. 168–186 (IACR ePrint 2012/110), `https://eprint.iacr.org/2012/110`; M. Cenk and F. Özbudak, *On Multiplication in Finite Fields*, Journal of Complexity 26 (2010), pp. 172–186.
7. NIST Circuit Complexity Project, `https://github.com/usnistgov/Circuits` (`data/slp/gf/gf256-84310-mult.slp`); N. Smart, *Bristol Fashion MPC Circuits*, `https://nigelsmart.github.io/MPC-Circuits/`.
8. S. Jain, *Low-Complexity Circuits for Multiplication in $\mathbb{F}_{2^m}$* (`gf2m-circuits`: `final_f4.slp`, `aes108_d12`).
9. VerifyHash Circuit Releases `120` (MAYO/UOV $\mathbb{F}_{16}/\mathbb{F}_{256}$ multipliers) and `202` (CROSS mod-7/127 arithmetic), `https://github.com/VerifyHash` (2026).
10. O. Bronchain and G. Cassiers, *Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit*, IACR TCHES 2022(4), pp. 553–588 (IACR ePrint 2022/158).
11. S. Kundu, Q. Norga, A. Karmakar, U. K. Ojha, A. Ganguly, and I. Verbauwhede, *mUOV: Masking the Unbalanced Oil and Vinegar Digital Signature Scheme at First- and Higher-Order*, IACR Cryptology ePrint Archive, Paper 2024/1875 (2024), `https://eprint.iacr.org/2024/1875`.
12. Q. Norga, S. Kundu, U. K. Ojha, A. Ganguly, A. Karmakar, and I. Verbauwhede, *Masking Gaussian Elimination at Arbitrary Order, with Application to Multivariate- and Code-Based PQC*, CT-RSA 2025 (IACR Cryptology ePrint Archive, Paper 2024/1777 / arXiv:2411.00067), `https://eprint.iacr.org/2024/1777`.
13. J.-S. Coron, F. Gérard, and B. Zhang, *Masked Solving of Linear Equations System and Application to UOV Signatures*, IACR TCHES 2026 (IACR Cryptology ePrint Archive, Paper 2026/048), `https://eprint.iacr.org/2026/048`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T07:02:34Z`
- **Strongest Prior Published Record Checked:** No published gate-level {AND,XOR} netlists turned up for QR-UOV Mersenne-prime inversion/add/sub/mul or for the quotient-ring multipliers. The masking papers (Norga et al. CT-RSA 2025 / ePrint 2024/1777; Kundu et al. ePrint 2024/1875; Coron–Gérard–Zhang TCHES 2026 / ePrint 2026/048) work only at the algebraic-gadget level, and the README cites all three. For MQOM, the strongest prior results are bilinear-rank bounds that this release ties and says it ties: μ2(4)=9; μ2(8)≤24 (Barbulescu et al., ePrint 2012/110); μ2(16)≤3·μ4(8)=60 (Ballet–Bonnecaze–Pacifico, arXiv 2007.16082; Ballet et al. survey). The MQOM masking papers (ePrint 2026/138, 2026/769) contain no explicit native-basis netlists for GF(2^16) or for mixed-field multiplication with fewer ANDs. Searches found no source giving a tensor-rank bound below 60 for μ2(16).
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/138 (Sarde–Debande–Goubin, Masking Gadgets for MQOM)
  - https://eprint.iacr.org/2026/769 (Hung–Chen–Chen–Yang, High-Order Masking for MQOM v2.1)
  - https://eprint.iacr.org/2024/1777 / https://arxiv.org/abs/2411.00067 (Norga et al., Masking Gaussian Elimination incl. QR-UOV)
  - https://eprint.iacr.org/2026/048 (Coron–Gérard–Zhang, masked linear solving for UOV, TCHES 2026)
  - https://arxiv.org/abs/2007.16082 and https://www.wcc2022.uni-rostock.de/storages/uni-rostock/Tagungen/WCC2022/Papers/WCC_2022_paper_65.pdf (Ballet–Bonnecaze–Pacifico, Chudnovsky-type on the projective line)
  - https://arxiv.org/pdf/1003.1864 and https://arxiv.org/html/1107.1184 (Ballet et al., tensor rank in extensions of F_2)
  - https://aperta.ulakbim.gov.tr/records/25333 (Cenk–Özbudak, On multiplication in finite fields, J. Complexity 2010)
  - https://arxiv.org/pdf/2611.28687 (QUISA QR-UOV coprocessor)
<!-- VERIFYHASH_PRIOR_ART_END -->
