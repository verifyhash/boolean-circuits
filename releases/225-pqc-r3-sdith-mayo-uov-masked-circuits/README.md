# Pure-{AND, XOR} Masked Boolean Circuits for NIST PQC Round-3 Finalists SDitH, UOV, and MAYO

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25179778.svg)](https://doi.org/10.5281/zenodo.25179778)

This release provides **39** machine-verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR}` (**0 `NOT` gates**, **0 `XNOR` gates**, **0 `OR` gates**, **0 dead gates**, and exact zero-input invariant $f(0) = 0$) for three NIST PQC Additional Digital Signatures Round-3 finalists (NIST IR 8610, May 2026) whose masked arithmetic and Gaussian-elimination primitives are absent from both `usnistgov/Circuits` (`master/data/slp`) and `nigelsmart.github.io/MPC-Circuits`:

1. **SDitH (`sdith/sdith`, NIST Round-1/2 $\mathbb{F}_{251}$ & Round-3 RSD VOLEitH):**
   - **Complete $\mathbb{F}_{251}$ ($p = 251 = 2^8 - 5$) Masked Prime-Field Arithmetic (`add`, `sub`, `sq`, `mul`, `inv`, `inv_nz`, `dot4`):**
     - **$\mathbb{F}_{251}$ Inversion ($a^{-1} \bmod 251$, $0 \mapsto 0$):** **60 AND gates** (`369g`, `AD = 11`) via Zero-Gate Half-Range Sign-Folding ($s = a_7$) and **91 AND gates at `AD = 3`** (`589g`, proven minimum AND-depth for ANF degree 7), reducing AND count by **`-94.2%`** vs. 11-op Fermat powering $a^{249} \bmod 251$ (`1041A`, `AD = 186` reference composition).
     - **Joint Pivot $(a^{-1} \bmod 251, [a \ne 0])$:** **61 AND gates** (`401g`, only `+1` AND over standalone inversion) and **93 AND gates at `AD = 3`** (`610g`).
     - **$\mathbb{F}_{251}$ Squaring ($a^2 \bmod 251$):** **55 AND gates** (`312g`, `AD = 6`) and **91 AND gates at `AD = 3`** (`544g`).
     - **$\mathbb{F}_{251}$ Addition, Subtraction, Multiplication & 4-Lane Inner Product:** `add` in **22A** (`AD=15`) / **62A @ `AD=5`**; `sub` in **15A** (`AD=15`) / **48A @ `AD=7`**; `mul` in **164A** (`AD=36`) / **206A @ `AD=19`**; and deferred-reduction `dot4` in **553A** (**`-23.4%`** vs. $4 \times 164 + 3 \times 22 = 722\text{A}$) / **590A @ `AD=23`**.
   - **SDitH Round-3 Regular Syndrome Decoding (RSD) Rejection Comparators (`src/sdith_signature_parameters.c`, `src/rsd.c`):** Exact constant-time masked comparators for CAT1 `[x >= 185]` (**7A @ `AD=5`** and **8A @ `AD=3`**), CAT5 `[x >= 191]` (**7A @ `AD=3`**, `9g`), and CAT3 `[x >= 252]` (**5A @ `AD=3`**, `5g`).
2. **UOV (`pqov/pqov`, `KULeuven-COSIC/Masking-Gaussian-Elimination`, $\mathbb{F}_{256} = \mathbb{F}_2[x]/(x^8+x^4+x^3+x+1)$, `0x11B`):**
   - **$\mathbb{F}_{256}$ Inversion ($a^{254}$):** **28 AND gates at `AD = 4`** (`201g`, **`-12.5%` ANDs** vs. Boyar–Peralta 32-AND inverter [7]) and **35 AND gates at `AD = 3`** (`199g`).
   - **Joint Masked Gaussian-Elimination Pivot $(a^{254}, [a \ne 0])$ (`uov_gf256_inv_nz`):** **29 AND gates at `AD = 4`** (`208g`, with `[a != 0]` ready at **`AD = 3`** via the $\mathbb{F}_{256}/\mathbb{F}_4$ Norm-Projection identity) and **36 AND gates at `AD = 3`** (`227g`), reducing AND count by **`-25.6%`** vs. Boyar–Peralta 32A + COSIC 7A `secNonzero_gf256` (`39A`) and **`-71.8%`** vs. 4-mul Fermat 96A + 7A (`103A`).
   - **Masked GE Row Operations & Vinegar Quadratic Kernels (`AD = 1`):** Standalone `is_nonzero` (`7A`, `AD=3`), 4-byte vectorized `secCondAdd_gf256` (`32A`), shared-$U$ 4-byte `secMultSub_gf256` (`96A`), 10-output 4-variable vinegar quadratic basis `uov_gf256_quad4` (**144A**, **`-40.0%`** vs. $10 \times 24\text{A}$), and Karatsuba symmetrized polar forms `sym_bilinear2/3` (**72A** / **144A**, **`-25.0%`** / **`-33.3%`**).
3. **MAYO (`PQCMayo/MAYO-C`, $\mathbb{F}_{16} = \mathbb{F}_2[x]/(x^4+x+1)$, `0x13`):**
   - **$\mathbb{F}_{16}$ Inversion (`inverse_f`, $a^{14}$):** **5 AND gates at `AD = 3`** (`30g`, matching Boyar–Peralta $\mathrm{MC} = 5$ [7] explicitly in MAYO's `0x13` basis; **`-72.2%`** vs. 2-mul Fermat `18A`) and **6 AND gates at `AD = 2`** (`26g`, proven minimum AD for ANF degree 3).
   - **Fused Masked Echelon-Form Pivot Normalization (`mayo_gf16_pivot_scale4`):** Computes $(p^{-1} r_0, \dots, p^{-1} r_3, [p \ne 0])$ in **42 AND gates at `AD = 4`** (`153g`) and **43 AND gates at `AD = 3`** (`150g`).
   - **Batched `vec_mul_add_u64`, Shared-$W$ Inner Product, and Whipped Polar Forms (`AD = 1`):** `mac4` (`36A`), `mac8` (`72A`), `dot8` (`72A`), `pairs4` (`54A`, 6 pairwise vinegar products), and Karatsuba whipped polar forms `sym_bilinear2/3/4` (**27A**, **54A**, **90A**, **`-25.0%`** / **`-33.3%`** / **`-37.5%`** vs. $k^2 \times 9\text{A}$).

Because every circuit uses strictly `{AND, XOR}` gates and satisfies $f(0) = 0$, every linear gate executes share-by-share with zero randomness in arbitrary-order Boolean masking (ISW/HPC/PINI) and Free-XOR MPC protocols.

---

## Comparison Against Published Baselines & Reference Arithmetic Compositions

Live repository audits (December 2026) confirm that neither `usnistgov/Circuits` (`master/data/slp`) nor `nigelsmart.github.io/MPC-Circuits` contains circuits for SDitH $\mathbb{F}_{251}$ arithmetic, SDitH Round-3 RSD rejection comparators, UOV masked joint pivots / vinegar quadratic kernels, or MAYO fused echelon-form / whipped polar-form kernels.

### Table 1: SDitH $\mathbb{F}_{251}$ Prime-Field Arithmetic & Round-3 RSD Rejection Comparators

No published gate-level pure-`{AND, XOR}` `.slp` circuits for $\mathbb{F}_{251}$ arithmetic or SDitH Round-3 RSD comparators were found in `usnistgov/Circuits`, `MPC-Circuits`, or prior masking literature. For transparent arithmetic reference (self-built reference compositions, not published gate-level baselines), the reference column shows 11-op Fermat powering $a^{249} \bmod 251$ ($7$ squarings + $4$ multiplications) and schoolbook 4-lane `dot4` instantiated with our own Min-AND $\mathbb{F}_{251}$ units:

| SDitH Primitive | Reference Arithmetic Composition | **This Release: Min-AND** | **This Release: Min-AD** | Comparison / Notes |
| :--- | :--- | :--- | :--- | :--- |
| $\mathbb{F}_{251}$ `add` (`(a+b) mod 251`) | No published pure-`{AND, XOR}` SLP | **22 AND**, `AD=15` (`65g`) | **62 AND**, **`AD=5`** (`140g`) | Sparse $256 \equiv 5 \pmod{251}$ carry-select |
| $\mathbb{F}_{251}$ `sub` (`(a-b) mod 251`) | No published pure-`{AND, XOR}` SLP | **15 AND**, `AD=15` (`61g`) | **48 AND**, **`AD=7`** (`143g`) | Pure-`{AND, XOR}` borrow-propagate |
| $\mathbb{F}_{251}$ `sq` (`a^2 mod 251`) | General `mul(a, a)` (`164A`, `AD=36`) | **55 AND**, **`AD=6`** (`312g`) | **91 AND**, **`AD=3`** (`544g`) | **-66.5%** AND vs. `mul`; `AD=3` proven min (deg 7) |
| $\mathbb{F}_{251}$ `mul` (`(a*b) mod 251`) | No published pure-`{AND, XOR}` SLP | **164 AND**, `AD=36` (`484g`) | **206 AND**, **`AD=19`** (`545g`) | Two-stage bit-heap + $2^8 \equiv 5$ fold |
| $\mathbb{F}_{251}$ `inv` (`a^-1 mod 251`) | Fermat $a^{249}$ ($7\times 55 + 4\times 164 = 1041\text{A}$, `AD=186`) | **60 AND**, `AD=11` (`369g`) | **91 AND**, **`AD=3`** (`589g`) | **-94.2%** AND (Min-AND) / **`AD=3`** proven min (deg 7) |
| $\mathbb{F}_{251}$ `inv_nz` (`(a^-1, [a!=0])`) | Fermat + 7A `nz` (`1048A`) | **61 AND**, `AD=11` (`401g`) | **93 AND**, **`AD=3`** (`610g`) | Only `+1` AND for `[a != 0]` (`+2` ANDs at `AD=3`) |
| $\mathbb{F}_{251}$ `dot4` (`sum_0^3 a_i b_i`) | $4 \times \text{mul} + 3 \times \text{add}$ (`722A`) | **553 AND**, `AD=37` (`1669g`) | **590 AND**, **`AD=23`** (`1728g`) | **-23.4%** AND via single deferred mod-251 bit-heap |
| RSD `rej_ge185` (CAT1, $n/w=185$) | No published pure-`{AND, XOR}` SLP [2] | **7 AND**, `AD=5` (`13g`) | **8 AND**, **`AD=3`** (`14g`) | `AD=3` proven min (ANF deg 8) |
| RSD `rej_ge191` (CAT5, $n/w=191$) | No published pure-`{AND, XOR}` SLP [2] | **7 AND**, **`AD=3`** (`9g`) | **7 AND**, **`AD=3`** (`9g`) | `AD=3` proven min (ANF deg 8), 9 total gates |
| RSD `rej_ge252` (CAT3, $n/w=252$) | No published pure-`{AND, XOR}` SLP [2] | **5 AND**, **`AD=3`** (`5g`) | **5 AND**, **`AD=3`** (`5g`) | Exact 6-way AND (`AD=3` proven min, deg 6) |

### Table 2: UOV (`0x11B`) & MAYO (`0x13`) Masked Gaussian-Elimination and Quadratic-Map Kernels

| Primitive (`pqov/pqov` & `PQCMayo/MAYO-C`) | Published Prior Art / Standard Baseline | **This Release (`{AND, XOR}`)** | Comparison vs. Prior Art |
| :--- | :--- | :--- | :--- |
| UOV $\mathbb{F}_{256}$ `inv` (`a^254`, `0x11B`) | Boyar–Peralta (SEA 2010 / SEC 2012) [7]: **32A** (`AD=4`); 4-mul Fermat ($4 \times 24\text{A}$) [3, 8]: **96A** | **28 AND**, `AD=4` (`201g`) / **35 AND**, **`AD=3`** (`199g`) | **-12.5%** AND vs. Boyar–Peralta 32A at `AD=4`; also provides `AD=3` point |
| UOV $\mathbb{F}_{256}$ `inv_nz` (`(a^254, [a!=0])`) | Boyar–Peralta 32A [7] + COSIC `secNonzero_gf256` 7A [5]: **39A**; Fermat 96A + 7A [5, 6]: **103A** | **29 AND**, `AD=4` (`208g`, `nz` @ `AD=3`) / **36 AND**, **`AD=3`** (`227g`) | **-25.6%** AND vs. Boyar–Peralta+COSIC (`-71.8%` vs. Fermat+COSIC); only `+1` AND for `nz` |
| UOV $\mathbb{F}_{256}$ `quad4` (10 outputs, `AD=1`) | $10 \times 24\text{A}$ Barbulescu et al. [8]: **240A** ($10 \times 64\text{A}$ schoolbook [3]: **640A**) | **144 AND**, `AD=1` (`594g`, `GD=8`) | **-40.0%** AND vs. $10 \times 24\text{A}$ (0-AND Frobenius squares + shared-$U$) |
| UOV $\mathbb{F}_{256}$ `sym_bilinear2/3` (`AD=1`) | $k^2 \times 24\text{A}$ [8]: **96A** ($k=2$), **216A** ($k=3$) | **72 AND** (`445g`), **144 AND** (`918g`), `AD=1` | **-25.0%** ($k=2$) / **-33.3%** ($k=3$) AND via Karatsuba symmetrization |
| MAYO $\mathbb{F}_{16}$ `inv` (`a^14`, `0x13`) | Boyar–Peralta [7]: **5A** (`AD=3`); 2-mul Fermat ($2 \times 9\text{A}$) [4]: **18A** | **5 AND**, `AD=3` (`30g`) / **6 AND**, **`AD=2`** (`26g`) | Ties Boyar–Peralta $\mathrm{MC}=5$ explicitly in `0x13` basis; provides `AD=2` proven min |
| MAYO $\mathbb{F}_{16}$ `pivot_scale4` (`(p^-1 r_0..3, nz)`) | Separate 5A `inv` + 3A `nz` + $4 \times 9\text{A}$ `mul`: **44A** (`AD=4`) | **42 AND**, `AD=4` (`153g`) / **43 AND**, **`AD=3`** (`150g`) | **-4.5%** AND at `AD=4` + `AD=3` Pareto point with shared-$U$ precomputation |
| MAYO $\mathbb{F}_{16}$ `sym_bilinear2/3/4` (`AD=1`) | $k^2 \times 9\text{A}$ [9]: **36A** ($k=2$), **81A** ($k=3$), **144A** ($k=4$) | **27A** (`127g`), **54A** (`276g`), **90A** (`482g`), `AD=1` | **-25.0%** ($k=2$), **-33.3%** ($k=3$), **-37.5%** ($k=4$) AND via Karatsuba polar form |

> **Scope & Optimality Note:** All counts above are verified programmatically against `circuits/index.json` by `verify_sdith_mayo_uov_circuits.py`. No claim of global gate-count or multiplicative-complexity optimality is made for any multi-output circuit; proven minimum-depth notes refer strictly to the algebraic-degree lower bound $\mathrm{AD} \ge \lceil \log_2 \deg(f) \rceil$ (for $\mathbb{F}_{251}$ `sq`/`inv` of degree 7 $\implies \mathrm{AD} \ge 3$, SDitH RSD comparators of degrees 6–8 $\implies \mathrm{AD} \ge 3$, and $\mathbb{F}_{16}$ `inv` of degree 3 $\implies \mathrm{AD} \ge 2$). The `mayo_gf16_inv` 5-AND circuit matches the published $\mathrm{MC} = 5$ bound [7] as an explicit pure-`{AND, XOR}` netlist in MAYO's `0x13` basis, and the batched `mac`/`dot`/`pairs` kernels realize the standard $9$-AND $\mathbb{F}_{16}$ and $24$-AND $\mathbb{F}_{256}$ bilinear bounds [8, 9] with shared-$U$/shared-$W$ linear networks.

---

## Intrinsic Algebraic Structure

### 1. SDitH $\mathbb{F}_{251}$ Zero-Gate Half-Range Sign-Folding & Deferred Bit-Heap Reduction
- **Zero-Gate Half-Range Sign-Folding ($s = a_7$) for $a^2 \bmod 251$ and $a^{-1} \bmod 251$:** Over $\mathbb{F}_{251}$, both squaring and inversion are symmetric/anti-symmetric under negation: $(251 - a)^2 \equiv a^2 \pmod{251}$ and $(251 - a)^{-1} \equiv 251 - a^{-1} \pmod{251}$. Setting the fold selector directly to the top input wire $s = a_7$ (0 AND gates, 0 XOR gates) maps $a \in [0, 127]$ identically to $u = a \in [0, 127]$ and $a \in [128, 250]$ to $u = 251 - a \in [1, 123] \subset [0, 127]$ with $u = 0 \iff a = 0$. Because $251 = 255 - 4$, conditional subtraction $251 - a$ has zero borrows across bits $0..2$ and requires only **4 AND gates** ($d_3 = a_7 a_2$, $d_4 = a_3 d_3$, $d_5 = a_4 d_4$, $d_6 = a_5 d_5$) to fold $a \mapsto u \in [0, 127]$ and **5 AND gates** to unfold $y \mapsto s ? (251 - y) : y$. Evaluating the resulting 7-bit function via a $5 + 2$ split (`26 + 1 + 24 = 51` ANDs) yields **55 ANDs** for `sq` (`AD=6`), **60 ANDs** for `inv`, and **61 ANDs** for `inv_nz` (since $[a \ne 0] = [u \ne 0] = [u_A \ne 0] \lor [u_B \ne 0]$ costs 1 AND on top of the existing monomial basis).
- **Proven Minimum-AD (`AD = 3`) $\mathbb{F}_{251}$ Squaring & Inversion via Don't-Care Cancellation:** Splitting $a$ as $x_A = (a_3, \dots, a_7)$ and $x_B = (a_0, a_1, a_2)$ places the five unused inputs $251..255$ into five distinct slices $x_B \in \{3, 4, 5, 6, 7\}$. Assigning those five don't-care values forces the coefficient of $m_5(x_A) = a_3 a_4 a_5 a_6 a_7$ to vanish for $x_B \in \{4, 5, 6, 7\}$ and satisfy $\alpha_3 = \alpha_0 \oplus \alpha_1 \oplus \alpha_2$, collapsing the entire degree-5-in-$x_A$ contribution to $(a_3 a_4 a_5 a_6) \land (a_7 (1 \oplus a_2) \cdot \text{linear}(a_0, a_1))$ in 6 ANDs at `AD = 3`. Combined with the 25 degree-$\le 4$ monomials of $x_A$ (`AD = 2`), 4 monomials of $x_B$ (`AD = 2`), and 56 slice selectors (`AD = 3`), this achieves exact **`AD = 3`** in **91 ANDs** (`93A` with `[a != 0]`).
- **Two-Stage Sparse $2^8 \equiv 5 \pmod{251}$ Bit-Heap Reduction (`mul`, `dot4`):** Compressing all integer partial products in columns $0..15$ (or $0..17$ for `dot4`) down to height $\le 2$ *before* folding bits $k \ge 8$ via $2^k \bmod 251$ avoids duplicating high partial products before compression, reducing `mul` to **164 ANDs** (Min-AND) / `AD = 19` (Min-AD) and `dot4` to **553 ANDs** (`-23.4%` vs. four separate multiplications and three additions).

### 2. UOV $\mathbb{F}_{256}$ (`0x11B`) Norm-Projection Joint Pivot & Vinegar Kernels
- **1-AND Norm-Projection Joint Pivot (`uov_gf256_inv_nz`):** Conjugating the 28-AND (`AD = 4`) and 35-AND (`AD = 3`) $\mathbb{F}_{2^8}$ inversion cores via an explicit $\mathbb{F}_2$-algebra isomorphism into UOV's `0x11B` field folds the basis change directly into the input/output linear layers. Inside both inversion cores, the two coordinate bits $(\delta_0, \delta_1)$ of the tower norm $N_{\mathbb{F}_{256}/\mathbb{F}_4}(a) = a^{85} \in \mathbb{F}_4$ lie in the `AD <= 2` linear span; since $\delta = 0 \iff a = 0$, the nonzero indicator $[a \ne 0] = \delta_0 \lor \delta_1 = \delta_0 \oplus \delta_1 \oplus (\delta_0 \land \delta_1)$ costs **1 extra AND gate** and completes at **`AD = 3`**, producing **29 ANDs (`AD = 4`)** and **36 ANDs (`AD = 3`)**.
- **Frobenius-Linear Vinegar Basis & Karatsuba Symmetrized Polar Forms (`quad4`, `sym_bilinear`):** Over characteristic-2 fields ($\mathbb{F}_{16}$ and $\mathbb{F}_{256}$), squaring $v_i \mapsto v_i^2$ is $\mathbb{F}_2$-linear (**0 AND gates**), so all 10 quadratic monomials $(v_i v_j)_{0 \le i \le j < 4}$ require only $\binom{4}{2} = 6$ multiplications sharing $U v_i$ (`144A` over $\mathbb{F}_{256}$; `54A` for the 6 pairwise products over $\mathbb{F}_{16}$). For the symmetrized polar form $(x_i y_j + x_j y_i)_{0 \le i \le j < k}$ used in MAYO's whipped map and UOV's central map, the identity $x_i y_j + x_j y_i = (x_i + x_j)(y_i + y_j) + x_i y_i + x_j y_j$ evaluated in the bilinear product domain reduces the multiplication count from $k^2$ to $\binom{k+1}{2}$ at `AD = 1`.

---

## Complete Verified Circuit Inventory (`circuits/index.json`)

| Circuit ID | Family | I/O | AND | XOR | Total Gates | AD | GD |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `sdith_gf251_add_a22_ad15_g65_gd33` | SDitH | `16 -> 8` | **22** | 43 | 65 | **15** | 33 |
| `sdith_gf251_add_a62_ad5_g140_gd12` | SDitH | `16 -> 8` | **62** | 78 | 140 | **5** | 12 |
| `sdith_gf251_sub_a15_ad15_g61_gd39` | SDitH | `16 -> 8` | **15** | 46 | 61 | **15** | 39 |
| `sdith_gf251_sub_a48_ad7_g143_gd16` | SDitH | `16 -> 8` | **48** | 95 | 143 | **7** | 16 |
| `sdith_gf251_sq_a55_ad6_g312_gd14` | SDitH | `8 -> 8` | **55** | 257 | 312 | **6** | 14 |
| `sdith_gf251_sq_a91_ad3_g544_gd12` | SDitH | `8 -> 8` | **91** | 453 | 544 | **3** | 12 |
| `sdith_gf251_mul_a164_ad36_g484_gd74` | SDitH | `16 -> 8` | **164** | 320 | 484 | **36** | 74 |
| `sdith_gf251_mul_a206_ad19_g545_gd44` | SDitH | `16 -> 8` | **206** | 339 | 545 | **19** | 44 |
| `sdith_gf251_inv_a60_ad11_g369_gd21` | SDitH | `8 -> 8` | **60** | 309 | 369 | **11** | 21 |
| `sdith_gf251_inv_a91_ad3_g589_gd12` | SDitH | `8 -> 8` | **91** | 498 | 589 | **3** | 12 |
| `sdith_gf251_inv_nz_a61_ad11_g401_gd21` | SDitH | `8 -> 9` | **61** | 340 | 401 | **11** | 21 |
| `sdith_gf251_inv_nz_a93_ad3_g610_gd12` | SDitH | `8 -> 9` | **93** | 517 | 610 | **3** | 12 |
| `sdith_gf251_dot4_a553_ad37_g1669_gd83` | SDitH | `64 -> 8` | **553** | 1116 | 1669 | **37** | 83 |
| `sdith_gf251_dot4_a590_ad23_g1728_gd59` | SDitH | `64 -> 8` | **590** | 1138 | 1728 | **23** | 59 |
| `sdith_rsd_rej_ge185_a7_ad5_g13_gd7` | SDitH | `8 -> 1` | **7** | 6 | 13 | **5** | 7 |
| `sdith_rsd_rej_ge185_a8_ad3_g14_gd7` | SDitH | `8 -> 1` | **8** | 6 | 14 | **3** | 7 |
| `sdith_rsd_rej_ge191_a7_ad3_g9_gd5` | SDitH | `8 -> 1` | **7** | 2 | 9 | **3** | 5 |
| `sdith_rsd_rej_ge252_a5_ad3_g5_gd3` | SDitH | `8 -> 1` | **5** | 0 | 5 | **3** | 3 |
| `uov_gf256_inv_a28_ad4_g201_gd26` | UOV | `8 -> 8` | **28** | 173 | 201 | **4** | 26 |
| `uov_gf256_inv_a35_ad3_g199_gd21` | UOV | `8 -> 8` | **35** | 164 | 199 | **3** | 21 |
| `uov_gf256_inv_nz_a29_ad4_g208_gd26` | UOV | `8 -> 9` | **29** | 179 | 208 | **4** | 26 |
| `uov_gf256_inv_nz_a36_ad3_g227_gd21` | UOV | `8 -> 9` | **36** | 191 | 227 | **3** | 21 |
| `uov_gf256_is_nonzero_a7_ad3_g21_gd6` | UOV | `8 -> 1` | **7** | 14 | 21 | **3** | 6 |
| `uov_gf256_cond_add4_a32_ad1_g64_gd2` | UOV | `65 -> 32` | **32** | 32 | 64 | **1** | 2 |
| `uov_gf256_mac4_a96_ad1_g486_gd9` | UOV | `72 -> 32` | **96** | 390 | 486 | **1** | 9 |
| `uov_gf256_quad4_a144_ad1_g594_gd8` | UOV | `32 -> 80` | **144** | 450 | 594 | **1** | 8 |
| `uov_gf256_sym_bilinear2_a72_ad1_g445_gd11` | UOV | `32 -> 24` | **72** | 373 | 445 | **1** | 11 |
| `uov_gf256_sym_bilinear3_a144_ad1_g918_gd11` | UOV | `48 -> 48` | **144** | 774 | 918 | **1** | 11 |
| `mayo_gf16_inv_a5_ad3_g30_gd7` | MAYO | `4 -> 4` | **5** | 25 | 30 | **3** | 7 |
| `mayo_gf16_inv_a6_ad2_g26_gd6` | MAYO | `4 -> 4` | **6** | 20 | 26 | **2** | 6 |
| `mayo_gf16_pivot_scale4_a42_ad4_g153_gd16` | MAYO | `20 -> 17` | **42** | 111 | 153 | **4** | 16 |
| `mayo_gf16_pivot_scale4_a43_ad3_g150_gd11` | MAYO | `20 -> 17` | **43** | 107 | 150 | **3** | 11 |
| `mayo_gf16_mac4_a36_ad1_g135_gd6` | MAYO | `36 -> 16` | **36** | 99 | 135 | **1** | 6 |
| `mayo_gf16_mac8_a72_ad1_g263_gd6` | MAYO | `68 -> 32` | **72** | 191 | 263 | **1** | 6 |
| `mayo_gf16_dot8_a72_ad1_g259_gd8` | MAYO | `64 -> 4` | **72** | 187 | 259 | **1** | 8 |
| `mayo_gf16_pairs4_a54_ad1_g154_gd5` | MAYO | `16 -> 24` | **54** | 100 | 154 | **1** | 5 |
| `mayo_gf16_sym_bilinear2_a27_ad1_g127_gd8` | MAYO | `16 -> 12` | **27** | 100 | 127 | **1** | 8 |
| `mayo_gf16_sym_bilinear3_a54_ad1_g276_gd8` | MAYO | `24 -> 24` | **54** | 222 | 276 | **1** | 8 |
| `mayo_gf16_sym_bilinear4_a90_ad1_g482_gd8` | MAYO | `32 -> 40` | **90** | 392 | 482 | **1** | 8 |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (verifies `SHA256SUMS`, strict `{AND, XOR}` gate basis, exact metric parity with `circuits/index.json`, $f(0) = 0$, all `39` circuits — `25` exhaustively and `14` on structured edge + `256` deterministic random vectors — and fail-closed last-gate mutation controls on every circuit):

```bash
sha256sum -c SHA256SUMS
python3 verify_sdith_mayo_uov_circuits.py
```

---

## References

1. NIST IR 8610, *Status Report on the Second Round of the Additional Digital Signature Schemes for the NIST Post-Quantum Cryptography Standardization Process* (May 2026), `https://csrc.nist.gov/projects/pqc-dig-sig`.
2. C. Aguilar Melchor, N. Gama, J. Howe, A. Hülsing, D. Joseph, and D. Yue (and T. Feneuil, M. Rivain, et al.), *Syndrome Decoding in the Head (SDitH)*, Official NIST Round-1–3 Specifications & Implementation, `https://sdith.org` and `https://github.com/sdith/sdith` (`src/sdith_signature_parameters.c`, `src/rsd.c`).
3. W. Beullens, M.-S. Chen, J. Ding, B. Gong, M. Kannwischer, J. Patarin, B.-Y. Peng, A. Petzoldt, D. Schmidt, C.-J. Shih, C. Tao, and B.-Y. Yang, *UOV: Unbalanced Oil and Vinegar*, Official NIST Implementation, `https://github.com/pqov/pqov` (`src/gf16.h`).
4. W. Beullens, F. Campos, S. Celi, B. Hess, and M. J. Kannwischer, *MAYO: Practical Post-Quantum Signatures from Oil-and-Vinegar Maps*, Official NIST Implementation, `https://pqmayo.org` and `https://github.com/PQCMayo/MAYO-C` (`include/mayo.h`, `src/generic/echelon_form.h`).
5. Q. Norga, S. Kundu, U. K. Ojha, A. Ganguly, A. Karmakar, and I. Verbauwhede, *Masking Gaussian Elimination at Arbitrary Order, with Application to Multivariate- and Code-Based PQC*, CT-RSA 2025, IACR ePrint 2024/1777 (`https://eprint.iacr.org/2024/1777`) and `https://github.com/KULeuven-COSIC/Masking-Gaussian-Elimination` (`src/gf256_util.c`, `src/blas.c`).
6. S. Kundu, Q. Norga, A. Karmakar, U. K. Ojha, A. Ganguly, and I. Verbauwhede, *mUOV: Masking the Unbalanced Oil and Vinegar Digital Signature Scheme at First- and Higher-Order*, IACR ePrint 2024/1875 (`https://eprint.iacr.org/2024/1875`); J.-S. Coron, F. Gérard, and R. Zhang, *Masking Gaussian Elimination*, arXiv:2411.00067 / IACR TCHES 2026 (`https://arxiv.org/abs/2411.00067`).
7. J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049, pp. 178–189 (IACR ePrint 2009/191); J. Boyar and R. Peralta, *A Small Depth-16 Circuit for the AES S-Box*, SEC 2012, IFIP AICT 376, pp. 287–298.
8. R. Barbulescu, J. Detrey, N. Estibals, and P. Zimmermann, *Finding Optimal Formulae for Bilinear Maps*, WAIFI 2012, LNCS 7369, pp. 168–186 (IACR ePrint 2012/110).
9. NIST Circuit Complexity Project, `https://github.com/usnistgov/Circuits`; N. Smart, *Bristol Fashion MPC Circuits*, `https://nigelsmart.github.io/MPC-Circuits/`; VerifyHash Circuit Releases `120` and `213`, `https://github.com/VerifyHash` (2026).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T06:47:29Z`
- **Strongest Prior Published Record Checked:** For the headline GF(2^8) inversion: Boyar–Peralta (SEA 2010, ePrint 2009/191), 32 AND gates, still described as the best-known multiplicative-complexity upper bound for the AES S-box/inversion (CHES 2016 Çalık–Turan–Peralta; RUB 2021 thesis). I found no published result below 32. For AND-depth 3: the best I found is ePrint 2026/2488 with 42 AND at AD=3. The bundle's 35 AND at AD=3 is lower. For the GF(16) inversion: Boyar–Peralta MC=5, which the bundle ties and labels as a tie. I found no published gate-level circuits for GF(251) SDitH arithmetic, the RSD comparators, the UOV/MAYO fused pivots or the polar-form kernels, so those parts are greenfield.
- **Live External Sources Checked:**
  - J. Boyar, R. Peralta, A New Combinational Logic Minimization Technique with Applications to Cryptology, SEA 2010 / IACR ePrint 2009/191 (32-AND AES S-box / GF(2^8) inversion) https://eprint.iacr.org/2009/191
  - J. Boyar, R. Peralta, A depth-16 circuit for the AES S-box, ePrint 2011/332 https://eprint.iacr.org/2011/332
  - Ç. Çalık, M. S. Turan, R. Peralta, On the Multiplicative Complexity of Boolean Functions and Bitsliced Higher-Order Masking, CHES 2016 / ePrint 2016/557 (states the 32-AND AES S-box is the best known MC) https://eprint.iacr.org/2016/557.pdf
  - B. Bilgin, L. De Meyer, S. Duval, I. Levi, F.-X. Standaert, Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking, ToSC 2020(1) https://www.doi.org/10.46586/TOSC.V2020.I1.144-184
  - J. Boyar, M. Find, R. Peralta, Small low-depth circuits for cryptographic applications, Cryptogr. Commun. 11 (2019) https://link.springer.com/10.1007/s12095-018-0296-3
  - IACR ePrint 2026/2488 (AND-depth-3 AES-equivalent S-box / inverse in 42 AND) https://eprint.iacr.org/2026/2488
  - Norga et al., Masking Gaussian Elimination at Arbitrary Order, ePrint 2024/1777 https://eprint.iacr.org/2024/1777
  - Coron/Gérard/Zhang / COSIC masked GE arXiv:2411.00067 https://arxiv.org/abs/2411.00067
<!-- VERIFYHASH_PRIOR_ART_END -->
