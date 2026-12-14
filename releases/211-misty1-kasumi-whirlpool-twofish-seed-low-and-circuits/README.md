# Low-AND and Low-Depth Zero-NOT Boolean Circuits for MISTY1, KASUMI, Whirlpool, Twofish, and SEED S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25174740.svg)](https://doi.org/10.5281/zenodo.25174740)

Explicit, independently verifiable Boolean straight-line programs (`.slp`) over the basis `{AND, XOR, XNOR}` with **0 `NOT` gates**, **0 `OR` gates**, and **0 dead gates** for **10 standard cryptographic S-boxes** across five international, regional, and AES-finalist standards absent from both the NIST Circuit Complexity Project (`usnistgov/Circuits`) and the Bristol Fashion MPC archive:

1. **MISTY1 (RFC 2994 / ISO/IEC 18033-3 [1])** & **KASUMI (3GPP TS 35.202 [2]):**
   - **`S9` (`9 -> 9`, quadratic APN):** **`18` AND** at exact global optimal **`AD = 1`** for both MISTY1 (`125` total gates, `GD = 11`) and KASUMI (`130` total gates, `GD = 11`) — **`-50.0%`** AND vs. full monomial-shared ANF (`36` AND) and **`-79.8%`** / **`-79.1%`** vs. the unshared official RFC 2994 / 3GPP TS 35.202 ANF equations (`89` / `86` AND).
   - **`S7` (`7 -> 7`, cubic APN):** **`33` AND** at exact global optimal **`AD = 2`** (`204` total gates, `GD = 16`) for both MISTY1 and KASUMI — composing an exact sphere-packing-optimal **`11`-AND** $\mathbb{F}_{2^7}$ cube $x^3$ with a **`22`-AND** Chinese Remainder Theorem $\mathbb{F}_{2^7}$ multiplier (`-35.3%` AND vs. `51` monomial-shared ANF; `-68.3%` vs. `104` unshared ANF; `-58.8%` vs. two calls to NIST `gf128-730-mult.slp`).
2. **Whirlpool (ISO/IEC 10118-3 [3]):**
   - **Forward 8-bit S-box `S` (`8 -> 8`):** a 4-point `(AND, AD)` Pareto frontier spanning **`25` AND (`AD = 9`)**, **`26` AND (`AD = 8`)**, **`28` AND (`AD = 7`)**, down to **`30` AND (`AD = 6`, `GD = 20`)**, together with inverse **`S^-1`** endpoints at **`25` AND (`AD = 9`)** and **`30` AND (`AD = 6`)**.
3. **Twofish (AES Finalist, Schneier et al. 1998 [4]):**
   - **`q0` (`8 -> 8`):** 3-point Pareto frontier at **`18` AND (`AD = 6`)**, **`19` AND (`AD = 5`)**, and **`21` AND (`AD = 4`, `GD = 18`)**.
   - **`q1` (`8 -> 8`):** 3-point Pareto frontier at **`17` AND (`AD = 6`, `114` total gates)**, **`19` AND (`AD = 5`)**, and **`21` AND (`AD = 4`)**.
4. **SEED (RFC 4269 / ISO/IEC 18033-3 [5]):**
   - **`S1` ($x^{247}$) & `S2` ($x^{251}$) over $\mathbb{F}_{2^8}$ (`8 -> 8`):** 3-point Pareto frontiers per S-box at **`28` AND (`AD = 4`, `164` total gates)**, **`28` AND (`AD = 4`, `GD = 19`)**, and **`35` AND (`AD = 3`, `GD = 18` / `19`)**, obtained by exact algebraic folding of the RFC 4269 field isomorphism (`0x163` $\to$ `0x11B`), Frobenius automorphisms ($x^8$ and $x^4$), and output affine maps onto the published NIST `usnistgov/Circuits` $\mathbb{F}_{2^8}$-inversion nonlinear cores [7, 8].

All 22 circuits are verified **100% exhaustively** over every input (`128/128`, `256/256`, `512/512`) and cross-checked against all **5 official standard full-cipher / hash KATs** in `< 1 s` by [`verify_standard_sboxes.py`](verify_standard_sboxes.py).

---

## Verified Circuit Metrics & Prior-Art Comparisons

All circuit metrics below are read programmatically from [`circuits/index.json`](circuits/index.json).

### 1. MISTY1 (RFC 2994) & KASUMI (3GPP TS 35.202) `S9` and `S7`

| Circuit / Source | I/O | AND | XOR | XNOR | NOT | Total | AD | GD | Comparison / Algebraic Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| MISTY1 `S9` unshared ANF (RFC 2994 [1]) | `9 -> 9` | 89 | 101 | — | — | — | 1 | — | Unshared degree-2 ANF term count |
| MISTY1 `S9` shared-monomial ANF (`C(9,2)`) | `9 -> 9` | 36 | — | — | — | — | 1 | — | All 36 distinct quadratic monomials |
| [`misty1_s9_a18_ad1_g125_gd11`](circuits/misty1_s9_a18_ad1_g125_gd11.slp) | `9 -> 9` | **18** | 102 | 5 | 0 | 125 | **1** | 11 | **-50.0% AND vs shared ANF (-79.8% vs unshared); exact `AD=1` opt (`AD=1` bound `>=14`)** |
| KASUMI `S9` unshared ANF (3GPP TS 35.202 [2]) | `9 -> 9` | 86 | 97 | — | — | — | 1 | — | Official Section 4.5 ANF term count |
| KASUMI `S9` shared-monomial ANF (`C(9,2)`) | `9 -> 9` | 36 | — | — | — | — | 1 | — | All 36 distinct quadratic monomials |
| [`kasumi_s9_a18_ad1_g130_gd11`](circuits/kasumi_s9_a18_ad1_g130_gd11.slp) | `9 -> 9` | **18** | 107 | 5 | 0 | 130 | **1** | 11 | **-50.0% AND vs shared ANF (-79.1% vs unshared); exact `AD=1` opt (`AD=1` bound `>=14`)** |
| MISTY1 / KASUMI `S7` unshared ANF [1, 2] | `7 -> 7` | 104 | 77 | — | — | — | 2 | — | Unshared deg-2/3 ANF (`34*2 + 36`) |
| Two NIST `gf128-730-mult.slp` calls [8] | `7 -> 7` | 80 | — | — | 0 | — | 2 | — | `2 x 40 AND` (`x^3` + `x * x^12`) |
| MISTY1 / KASUMI `S7` shared-monomial ANF | `7 -> 7` | 51 | — | — | — | — | 2 | — | `21` deg-2 + `30` deg-3 monomials |
| Two Montgomery 7-term multipliers [9] | `7 -> 7` | 44 | — | — | 0 | — | 2 | — | `2 x 22 AND` (`x^3` + `x * x^12`) |
| [`misty1_s7_a33_ad2_g204_gd16`](circuits/misty1_s7_a33_ad2_g204_gd16.slp) | `7 -> 7` | **33** | 167 | 4 | 0 | 204 | **2** | 16 | **-35.3% AND vs shared ANF (-25.0% vs 2x Montgomery); exact `AD=2` opt** |
| [`kasumi_s7_a33_ad2_g204_gd16`](circuits/kasumi_s7_a33_ad2_g204_gd16.slp) | `7 -> 7` | **33** | 167 | 4 | 0 | 204 | **2** | 16 | **-35.3% AND vs shared ANF (-25.0% vs 2x Montgomery); exact `AD=2` opt** |

### 2. Whirlpool (ISO/IEC 10118-3) Forward & Inverse 8-Bit S-Box

*Note: `usnistgov/Circuits` contains only the 64x64 linear diffusion map (`Whirlpool+Maelstrom`), with no published `{AND, XOR, XNOR}` S-box circuits. Every 4-bit mini-box (`E`, `E^-1`, `R`) has all 15 nonzero component functions of degree 3, proving per-mini-box lower bounds `MC >= 5` and `AD = 2 => >= 6` AND. Global optimality over arbitrary undecomposed 8-bit circuits is not claimed.*

| Circuit | I/O | AND | XOR | XNOR | NOT | Total | AD | GD | Mini-Box Composition |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`whirlpool_sbox_a25_ad9_g150_gd31`](circuits/whirlpool_sbox_a25_ad9_g150_gd31.slp) | `8 -> 8` | **25** | 113 | 12 | 0 | 150 | **9** | 31 | All 5 mini-boxes at exact `5 AND / AD=3` |
| [`whirlpool_sbox_a26_ad8_g150_gd30`](circuits/whirlpool_sbox_a26_ad8_g150_gd30.slp) | `8 -> 8` | **26** | 105 | 19 | 0 | 150 | **8** | 30 | Middle `R` at `6 AND / AD=2`, outer 4 at `5 AND / AD=3` |
| [`whirlpool_sbox_a28_ad7_g146_gd25`](circuits/whirlpool_sbox_a28_ad7_g146_gd25.slp) | `8 -> 8` | **28** | 99 | 19 | 0 | 146 | **7** | 25 | Layer-1 + `R` at `6 AND / AD=2`, Layer-3 at `5 AND / AD=3` |
| [`whirlpool_sbox_a30_ad6_g144_gd20`](circuits/whirlpool_sbox_a30_ad6_g144_gd20.slp) | `8 -> 8` | **30** | 95 | 19 | 0 | 144 | **6** | 20 | All 5 mini-boxes at exact `6 AND / AD=2` |
| [`whirlpool_sbox_inv_a25_ad9_g150_gd31`](circuits/whirlpool_sbox_inv_a25_ad9_g150_gd31.slp) | `8 -> 8` | **25** | 113 | 12 | 0 | 150 | **9** | 31 | Inverse `S^-1`: all 5 mini-boxes at `5 AND / AD=3` |
| [`whirlpool_sbox_inv_a30_ad6_g144_gd20`](circuits/whirlpool_sbox_inv_a30_ad6_g144_gd20.slp) | `8 -> 8` | **30** | 95 | 19 | 0 | 144 | **6** | 20 | Inverse `S^-1`: all 5 mini-boxes at `6 AND / AD=2` |

### 3. Twofish (AES Finalist) 8-Bit `q0` and `q1` Permutations

*Note: `usnistgov/Circuits` contains only the 32x32 MDS linear map (`Twofish.mat.txt`), with no public `q0`/`q1` `{AND, XOR, XNOR}` netlists. For each 4-bit mini-box `t0..t3`, exact component-degree and dimension-collapse bounds prove `MC(q0.t0)=4, MC(q0.t1)=5, MC(q0.t2)=4, MC(q0.t3)=5` (sum `18`) and `MC(q1.t0)=MC(q1.t1)=MC(q1.t2)=4, MC(q1.t3)=5` (sum `17`). Global optimality over arbitrary undecomposed 8-bit circuits is not claimed.*

| Circuit | I/O | AND | XOR | XNOR | NOT | Total | AD | GD | Mini-Box Composition `(t0, t1; t2, t3)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`twofish_q0_a18_ad6_g118_gd23`](circuits/twofish_q0_a18_ad6_g118_gd23.slp) | `8 -> 8` | **18** | 86 | 14 | 0 | 118 | **6** | 23 | `(4/AD3, 5/AD3; 4/AD3, 5/AD2)` — min-AND |
| [`twofish_q0_a19_ad5_g118_gd21`](circuits/twofish_q0_a19_ad5_g118_gd21.slp) | `8 -> 8` | **19** | 85 | 14 | 0 | 118 | **5** | 21 | `(4/AD3, 5/AD3; 5/AD2, 5/AD2)` — +1 AND for -1 AD |
| [`twofish_q0_a21_ad4_g118_gd18`](circuits/twofish_q0_a21_ad4_g118_gd18.slp) | `8 -> 8` | **21** | 83 | 14 | 0 | 118 | **4** | 18 | `(5/AD2, 6/AD2; 5/AD2, 5/AD2)` — min-depth `AD=4` |
| [`twofish_q1_a17_ad6_g114_gd22`](circuits/twofish_q1_a17_ad6_g114_gd22.slp) | `8 -> 8` | **17** | 83 | 14 | 0 | 114 | **6** | 22 | `(4/AD3, 4/AD3; 4/AD3, 5/AD3)` — min-AND |
| [`twofish_q1_a19_ad5_g115_gd21`](circuits/twofish_q1_a19_ad5_g115_gd21.slp) | `8 -> 8` | **19** | 82 | 14 | 0 | 115 | **5** | 21 | `(5/AD2, 5/AD2; 4/AD3, 5/AD3)` — balanced `AD=5` |
| [`twofish_q1_a21_ad4_g120_gd20`](circuits/twofish_q1_a21_ad4_g120_gd20.slp) | `8 -> 8` | **21** | 84 | 15 | 0 | 120 | **4** | 20 | `(5/AD2, 5/AD2; 5/AD2, 6/AD2)` — min-depth `AD=4` |

### 4. SEED (RFC 4269 / ISO/IEC 18033-3) 8-Bit `S1` and `S2`

*Attribution & Scope Note: The underlying 28-AND (`AD = 4`) and 35-AND (`AD = 3`) $\mathbb{F}_{2^8}$-inversion nonlinear cores are drawn from the NIST Circuit Complexity Project (`usnistgov/Circuits` [8], building on Boyar–Peralta [7]). The circuits below fold the exact RFC 4269 $\mathbb{F}_{2^8}$ (`z^8 + z^6 + z^5 + z + 1`) field isomorphism, Frobenius maps ($x^8$ for `S1`, $x^4$ for `S2`), and output affine layers into compact 0-NOT `{AND, XOR, XNOR}` netlists. Standard composite-field $\mathbb{F}_{((2^2)^2)^2}$ inversion (Canright [6]) uses 36 nonlinear gates (9 $\mathbb{F}_{2^4}$/subfield multiplications).*

| Circuit | I/O | AND | XOR | XNOR | NOT | Total | AD | GD | Inversion Core & Folding |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`seed_s1_a28_ad4_g164_gd21`](circuits/seed_s1_a28_ad4_g164_gd21.slp) | `8 -> 8` | **28** | 107 | 29 | 0 | 164 | **4** | 21 | Compact 28-AND (`AD=4`), `-22.2%` AND vs Canright 36-NL tower [6] |
| [`seed_s1_a28_ad4_g170_gd19`](circuits/seed_s1_a28_ad4_g170_gd19.slp) | `8 -> 8` | **28** | 107 | 35 | 0 | 170 | **4** | 19 | Shallow-GD 28-AND (`AD=4`, `GD=19`) |
| [`seed_s1_a35_ad3_g180_gd18`](circuits/seed_s1_a35_ad3_g180_gd18.slp) | `8 -> 8` | **35** | 114 | 31 | 0 | 180 | **3** | 18 | Minimum-depth `AD=3` (`GD=18`) |
| [`seed_s2_a28_ad4_g164_gd22`](circuits/seed_s2_a28_ad4_g164_gd22.slp) | `8 -> 8` | **28** | 105 | 31 | 0 | 164 | **4** | 22 | Compact 28-AND (`AD=4`), `-22.2%` AND vs Canright 36-NL tower [6] |
| [`seed_s2_a28_ad4_g171_gd19`](circuits/seed_s2_a28_ad4_g171_gd19.slp) | `8 -> 8` | **28** | 110 | 33 | 0 | 171 | **4** | 19 | Shallow-GD 28-AND (`AD=4`, `GD=19`) |
| [`seed_s2_a35_ad3_g183_gd19`](circuits/seed_s2_a35_ad3_g183_gd19.slp) | `8 -> 8` | **35** | 117 | 31 | 0 | 183 | **3** | 19 | Minimum-depth `AD=3` (`GD=19`) |

---

## Algebraic Structure & Proven Lower Bounds

### 1. MISTY1 & KASUMI `S9` (`18` AND, `AD = 1`) and `S7` (`33` AND, `AD = 2`)

- **Proven `AD = 1` Lower Bound for `S9` ($R \ge 14$):** Both MISTY1 `S9` and KASUMI `S9` are quadratic Almost Bent (AB) permutations on $\mathbb{F}_2^9$ (KASUMI `S9` is affine-equivalent to $x \mapsto x^5$ over $\mathbb{F}_2[z]/(z^9 + z^6 + z^5 + z^3 + z^2 + z + 1)$). Every nonzero linear combination $b \cdot S_9(x)$ has Walsh spectrum $\{0, \pm 32\}$, hence exact symplectic rank $8$ and multiplicative complexity $4$. In any `AD = 1` circuit with $R$ `AND` gates, the $9 \times R$ output combining matrix therefore generates a binary linear $[R, 9, d \ge 4]$ code. By the extended sphere-packing bound ($R \le 2^{R-10}$), $R = 13$ is impossible ($13 > 8$), proving $R \ge 14$. Both `misty1_s9` and `kasumi_s9` achieve **`18` AND gates** (2 ANDs per output bit) at exact optimal **`AD = 1`**.
- **Exact `S7` Factorization (`33` AND = `11` + `22`, `AD = 2`):** MISTY1 `S7` satisfies $S_7(x) = B \cdot x^{13} \oplus \text{0x1b}$ over $\mathbb{F}_{2^7} = \mathbb{F}_2[z]/(z^7 + z^3 + 1)$ (since $81 \equiv 13 \cdot 16 \pmod{127}$), and KASUMI `S7` is related to MISTY1 `S7` by exact input bit-reversal (`(6,5,4,3,2,1,0)`) and output bit-permutation (`[6,2,5,1,3,0,4]`). Writing $x^{13} = x \cdot (x^3)^4$:
  1. **Layer 1 (`AD = 1`, exact `AD = 1` optimum `11` AND):** Every nonzero linear combination of $u = x^3$ over $\mathbb{F}_{2^7}$ has symplectic rank $6$ ($\ge 3$ ANDs), requiring a binary $[R, 7, 3]$ code; the Hamming bound $1 + R \le 2^{R-7}$ proves $R \ge 11$, achieved **exactly** by our `11`-AND layer.
  2. **Layer 2 (`AD = 2`, `22` AND CRT multiplier):** Folding the linear Frobenius $u \mapsto u^4$ into the second operand, $x \cdot u^4 \bmod (z^7 + z^3 + 1)$ is computed via Chinese Remainder Theorem evaluation over the six coprime moduli $z$ (`1` AND), $(z+1)^2$ (`3` AND), $\infty^2$ (`3` AND), $z^2 + z + 1$ (`3` AND), $z^3 + z + 1$ (`6` AND), and $z^3 + z^2 + 1$ (`6` AND) — total degree $1 + 2 + 2 + 2 + 3 + 3 = 13 > 12$ and exactly `22` AND gates.

### 2. Whirlpool Mini-Box Bounds & Inverse Identity

- **Proven Mini-Box Lower Bounds:** For all three 4-bit Whirlpool mini-boxes $E$, $E^{-1}$, and $R$, all 15 nonzero linear output combinations have algebraic degree $3$ (zero quadratic components). Because any 4-AND circuit for a 4-bit bijection with no affine component must place every AND output inside the 4-dimensional nonlinear span $V_S / \text{Aff}_4$ while any depth-1 AND gate has degree $2$, `4-AND` is impossible ($\text{MC} \ge 5$). Moreover, at `5` AND gates with zero quadratic components, at most one AND gate can lie at depth $1$, and exhaustive verification over all $35$ rank-1 quadratics modulo $\text{Aff}_4$ proves `5-AND, AD = 2` is impossible. Thus `5 AND / AD = 3` and `6 AND / AD = 2` are exact per-mini-box optima.
- **Inverse S-Box Identity:** Writing $S(u, v) = (y_H, y_L)$ with $a = E(u)$, $b = E^{-1}(v)$, $r = R(a \oplus b)$, $y_H = E(a \oplus r)$, and $y_L = E^{-1}(b \oplus r)$, inverting gives $c = E^{-1}(y_H) = a \oplus r$ and $d = E(y_L) = b \oplus r$, so $c \oplus d = a \oplus b$ and $r = R(c \oplus d)$ uses the **forward** $R$ mini-box without requiring $R^{-1}$.

### 3. Twofish `q0` / `q1` Mini-Box Exact Bounds

Evaluating the exact component degrees and depth-bounded nonlinear spans across all eight 4-bit permutations $t_0, \dots, t_3$ of `q0` and `q1` establishes:
- **`q0`:** `t0` (`4 AND / AD=3`, `5 AND / AD=2`), `t1` (0 quadratic components $\implies$ `5 AND / AD=3`, `6 AND / AD=2`), `t2` (`4 AND / AD=3`, `5 AND / AD=2`), `t3` (`4-AND` impossible $\implies$ `5 AND / AD=2`). Notice `q0.t3` already achieves `AD = 2` at `5` AND, so raising only `q0.t2` by `+1` AND lowers `q0` from `AD = 6` (`18` AND) to `AD = 5` (`19` AND).
- **`q1`:** `t0, t1, t2` (`4 AND / AD=3`, `5 AND / AD=2` each), `t3` (0 quadratic components $\implies$ `5 AND / AD=3`, `6 AND / AD=2`), giving `17` AND (`AD = 6`), `19` AND (`AD = 5`), and `21` AND (`AD = 4`).

### 4. SEED `S1` & `S2` Exact Field-Isomorphism Folding

In RFC 4269, both `S1` and `S2` operate over $\mathbb{F}_{2^8} = \mathbb{F}_2[z]/(z^8 + z^6 + z^5 + z + 1)$ (`0x163`):
$$S_1(x) = M_1 \cdot x^{247} \oplus \text{0xa9} = M_1 \cdot (x^{-1})^8 \oplus \text{0xa9}, \qquad S_2(x) = M_2 \cdot x^{251} \oplus \text{0x38} = M_2 \cdot (x^{-1})^4 \oplus \text{0x38}.$$
Because $x \mapsto x^8$ and $x \mapsto x^4$ are $\mathbb{F}_2$-linear Frobenius automorphisms, mapping $\mathbb{F}_2[z]/(\text{0x163}) \xrightarrow{\phi} \mathbb{F}_2[z]/(\text{0x11B})$ (composed with a $\Gamma L_1(\mathbb{F}_{2^8})$ field-inversion automorphism $x \mapsto a x^{2^k}$) folds `S1` and `S2` exactly onto $\mathbb{F}_{2^8}$ inversion with zero additional `AND` gates.

---

## Independent 100% Exhaustive Verification

All 22 circuits use strictly two-input `AND`, `XOR`, and `XNOR` gates with LSB-first bit ordering (`x0` = LSB, `y0` = LSB). Verify everything independently in `< 1 s` with standard Python 3 (zero external dependencies):

```bash
python3 verify_standard_sboxes.py
sha256sum -c SHA256SUMS
```

Every run checks:
1. Strict `{AND, XOR, XNOR}` basis (`0 NOT`, `0 OR`, `0` constants), topological ordering, no duplicate/trivial gates, `0` unused inputs, and `0` dead gates.
2. Exact programmatic agreement across `.slp` headers, filenames, and [`circuits/index.json`](circuits/index.json).
3. **100% exhaustive** truth-table equivalence over all `128`, `256`, or `512` inputs against the independent algebraic specifications.
4. **All 5 official standard full-cipher / hash KATs** (RFC 2994 MISTY1, 3GPP TS 35.202 KASUMI, ISO/IEC 10118-3 Whirlpool `""` & `"abc"`, Schneier Twofish-128 ECB, and RFC 4269 SEED-128 ECB) evaluated directly through the parsed `.slp` circuits.
5. Fail-closed last-gate mutation control on every circuit.

---

## References

1. H. Ohta and M. Matsui, *A Description of the MISTY1 Encryption Algorithm*, IETF RFC 2994, November 2000; M. Matsui, *"New Block Encryption Algorithm MISTY"*, FSE 1997, LNCS 1267, pp. 54–68.
2. 3rd Generation Partnership Project (3GPP), *Specification of the 3GPP Confidentiality and Integrity Algorithms; Document 2: KASUMI Specification*, 3GPP TS 35.202.
3. International Organization for Standardization (ISO/IEC), *Information technology — Security techniques — Hash-functions — Part 3: Dedicated hash-functions (Whirlpool)*, ISO/IEC 10118-3:2004; P. S. L. M. Barreto and V. Rijmen, *The WHIRLPOOL Hashing Function*, revised May 2003.
4. B. Schneier, J. Kelsey, D. Whiting, D. Wagner, C. Hall, and N. Ferguson, *Twofish: A 128-Bit Block Cipher*, AES Submission, June 1998.
5. H. J. Lee, S. J. Lee, J. H. Yoon, D. H. Cheon, and J. I. Lee, *The SEED Encryption Algorithm*, IETF RFC 4269, December 2005 (also ISO/IEC 18033-3).
6. D. Canright, *"A Very Compact S-Box for AES"*, CHES 2005, LNCS 3659, pp. 441–455, 2005.
7. J. Boyar and R. Peralta, *"A New Combinational Logic Minimization Technique with Applications to Cryptology"*, SEA 2010, LNCS 6049, pp. 178–189; *"A Small Depth-16 Circuit for the AES S-Box"*, SEC 2012.
8. National Institute of Standards and Technology (NIST), *Circuit Complexity Project*, `https://github.com/usnistgov/Circuits` (`aes-sbox-a28-ad4-g132-gd22`, `aes-sbox-a28-ad4-g141-gd16`, `aes-sbox-a35-ad3-g157-gd15`, `gf128-730-mult.slp`).
9. P. L. Montgomery, *"Five, Six, and Seven-Term Karatsuba-Like Formulae"*, IEEE Transactions on Computers, vol. 54, no. 3, pp. 362–369, 2005.

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T03:16:38Z`
- **Strongest Prior Published Record Checked:** No directly comparable published {AND,XOR,XNOR} netlist with exact AND-count / AND-depth metrics was found for any of the 10 S-boxes (MISTY1/KASUMI S7 and S9, Whirlpool S and S^-1, Twofish q0/q1, SEED S1/S2). Closest prior results: (1) Barreto-Rijmen, 'The WHIRLPOOL Hashing Function' (rev. 2003) hardware section - reported by a secondary search snippet as about 17 logic gates per 4-bit mini-box and 101 gates for the whole S-box, over a general logic-gate basis; the nonlinear-gate count and depth could not be read (paper fetch failed), so it is not a verified comparable AND/AD metric, and my own check shows each mini-box needs >= 5 ANDs, so a mini-box decomposition cannot go below the bundle's 25 AND. (2) NIST Circuit Complexity Project: GF(2^7) mod x^7+x^3+1 multiplier at 40 AND (two calls = 80 AND vs the bundle's 33 for S7), and AES S-box inversion cores at 28 AND/AD4 and 35 AND/AD3, which the SEED circuits reuse with attribution. (3) Montgomery 2005 7-term Karatsuba-like formula, 22 multiplications (2 x 22 = 44 AND vs 33). (4) Official RFC 2994 / 3GPP TS 35.202 ANF equations: 89 / 86 ANDs unshared for S9, 104 for S7 (recomputed and confirmed).
- **Live External Sources Checked:**
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST Circuit Complexity list: GF(2^7) mod x^7+x^3+1 multiplier at 40 AND / 45 XOR / depth 5 confirmed; Whirlpool-Maelstrom entry is the 64x64 linear map only; AES S-box A35/AD3 entry present; no MISTY1/KASUMI/Whirlpool/Twofish/SEED S-box circuits found)
  - https://github.com/usnistgov/Circuits (repo referenced by the NIST list; exact file names cited in README ref [8] could not be confirmed from search snippets)
  - https://eprint.iacr.org/2023/1721.pdf (SAT-based S-box optimisation for MC / bitslice gate count / depth; does not cover these S-boxes)
  - https://eprint.iacr.org/2026/726 (SLICE: low-depth AES/Ascon/Dillon APN and x^3 cube S-box circuits; no MISTY/KASUMI/Whirlpool/Twofish/SEED netlists seen in the result)
  - https://eprint.iacr.org/2016/557 (Goudarzi-Rivain, multiplicative complexity for bitsliced higher-order masking; generic method)
  - https://eprint.iacr.org/2021/1041 (Sonmez Turan-Peralta, multiplicative complexity of cubic Boolean functions; generic bounds)
  - https://arxiv.org/pdf/1407.6169 (Find-Boyar, multiplicative complexity of vector-valued Boolean functions; generic bounds)
  - https://www.iacr.org/archive/fse2012/75490370/75490370.pdf (Carlet et al., Higher-Order Masking Schemes for S-Boxes; counts field multiplications, not bit-level ANDs)
<!-- VERIFYHASH_PRIOR_ART_END -->
