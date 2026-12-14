# Pure-{AND, XOR} Non-Linear Coefficient Gadget Circuits for NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25174112.svg)](https://doi.org/10.5281/zenodo.25174112)

Explicit, independently verifiable, **0-`NOT`, 0-`XNOR`, 0-dead-gate** Boolean straight-line programs (`.slp`) over the pure `{AND, XOR}` basis for the core non-linear secret-dependent coefficient gadgets of **NIST FIPS 203 (ML-KEM, $q = 3329$)** and **NIST FIPS 204 (ML-DSA, $q = 8380417$)**:

- **NIST FIPS 203 (ML-KEM, $q = 3329 = 13 \cdot 2^8 + 1$):**
  - `CBD_2` signed sampler (`4 -> 3`, $\text{HW}(a) - \text{HW}(b) \in [-2, 2]$ for ML-KEM-768/1024) and `CBD_3` signed sampler (`6 -> 3`, $[-3, 3]$ for ML-KEM-512).
  - `Compress_1` (`12 -> 1`, decapsulation message bit `poly_tomsg`), `Compress_4` (`12 -> 4`, ML-KEM-512/768 ciphertext $v$), and `Compress_5` (`12 -> 5`, ML-KEM-1024 ciphertext $v$) on canonical $x \in [0, 3328]$.
- **NIST FIPS 204 (ML-DSA, $q = 8380417 = 1023 \cdot 2^{13} + 1$):**
  - `Power2Round` (`23 -> 11`, Algorithm 35, $d = 13$: 10-bit $r_1$ plus sign bit $s_0 = [r_0 < 0]$, giving complete $r_0 = (s_0 \ll 13) \mid r[12:0]$ with zero extra gates).
  - `HighBits` (`23 -> 4`, Algorithm 37) and full `Decompose` (`23 -> 23`, Algorithm 36: 4-bit $r_1$ and 19-bit two's-complement $r_0$) for **ML-DSA-65 / ML-DSA-87** ($\gamma_2 = (q-1)/32 = 261888$).
  - `HighBits` (`23 -> 6`, Algorithm 37) for **ML-DSA-44** ($\gamma_2 = (q-1)/88 = 95232$).

These share-count-independent pure-`{AND, XOR}` circuits drop directly into arbitrary-order Boolean masking (ISW, DOM, HPC2, PINI, bitsliced software masking), multi-party computation (MPC), and fully homomorphic encryption (FHE) pipelines.

> **Scope Note (Boolean-Input Gadgets vs. Arithmetic-Domain Conversions):** All circuits in this release operate on **canonical Boolean-shared inputs** ($x \in [0, 3328]$ for ML-KEM `Compress_d`; $r \in [0, 8380416]$ for ML-DSA gadgets; uniform bits for `CBD`). In arithmetic-masked software/hardware implementations where inputs start as mod-$q$ arithmetic shares, specialized conversion gadgets—such as bit-sliced binary-search Boolean compression after A2B (Bos et al. TCHES 2021 [5]), `seccompress` (Coron et al. ePrint 2021/1615; Bronchain & Cassiers TCHES 2022), `msk_poly_decompose` using arithmetic scaling by $\alpha^{-1} \bmod q$ followed by `seca2b_modp` (Azouaoui et al. TCHES 2023), and hardware A2B/B2A trees (Fritzmann et al. TCHES 2022; Norga et al. `X2X`, ePrint 2024/114; Coron et al. ePrint 2024/1149)—combine domain conversion with rounding. The circuits here target the Boolean-domain evaluation layer (after A2B or inside pure-Boolean MPC/FHE/bitsliced pipelines). Non-canonical inputs ($x \ge 3329$ or $r \ge 8380417$) are outside the specified domain and treated as don't-cares.

## Key Verified Results & Proven Global Optima

All counts below are computed programmatically from [`circuits/index.json`](circuits/index.json) and verified **100% exhaustively** over every canonical input (**16 / 64 / 3,329** inputs for ML-KEM; **all 8,380,417 inputs of $\mathbb{Z}_{8380417}$** for every ML-DSA circuit) in `< 0.5 s` by [`verify_pqc_gadgets.py`](verify_pqc_gadgets.py).

### Proven Universal Care-Set Lower Bounds Achieved Exactly

For the five metrics below, an odd truth-table parity on a full subcube strictly inside the canonical care set $[0, q-1]$ proves that **no Boolean circuit under any don't-care extension** can use fewer `AND` gates or shallower `AND-depth`:

1. **ML-KEM `CBD_2` Signed (`4 -> 3`):** **`3` AND, `AD = 2`** (`0 NOT`) — achieves **exact simultaneous global optimality** on both `AND` count ($\deg(y_2) = 4 \implies \text{MC} \ge 3$) and `AND-depth` ($\lceil \log_2 4 \rceil = 2$).
2. **ML-KEM `CBD_3` Signed (`6 -> 3`):** **`4` AND, `AD = 2`** (`0 NOT`) — achieves **exact global `AND-depth` optimality** ($\deg(y_2) = 4 \implies \text{AD} \ge 2$).
3. **ML-KEM `Compress_1` (`12 -> 1`):** On the 11-dimensional care-set subcube $x_{11} = 0$ ($x \in [0, 2047] \subset [0, 3328]$), `Compress_1` has weight $2048 - 833 = 1215$ (odd), proving $\deg \ge 11$ for every don't-care extension $\implies \text{MC} \ge 10$ and $\text{AD} \ge 4$. Both exact global optima are achieved: **`10` AND** (`AD = 8`, `-85.3%` AND vs. CSD-lowered `pq-crystals/kyber` `poly_tomsg`, `-37.5%` AND vs. CSE-pruned two-comparator) and **`AD = 4`** (`13` AND, **`6.25x`** shallower than `poly_tomsg`, **`3.00x`** shallower than two-comparator).
4. **ML-DSA `Power2Round` (`23 -> 11`, full $(r_1, r_0)$):** On the 22-dimensional care-set subcube $r_{22} = 0$ ($r \in [0, 2^{22}-1] \subset [0, q-1]$), $r_1[9]$ has weight $2^{22} - 4190209 = 4095$ (odd), proving $\deg \ge 22 \implies \text{MC} \ge 21$ and $\text{AD} \ge 5$. Both exact global optima are achieved: **`21` AND** (`AD = 13`, strictly dominating ripple `power2round` `AD = 21`) and **`AD = 5`** (`35` AND, **`4.20x`** shallower than ripple).
5. **ML-DSA-65/87 `HighBits` (`23 -> 4`):** On the 21-dimensional care-set subcube $(r_{22} = 0, r_{18} = 0) \subset [0, q-1]$, $r_1[3]$ has weight $7 \cdot 512 + 255 = 3839$ (odd), proving $\deg \ge 21 \implies \text{MC} \ge 20$ and $\text{AD} \ge 5$. Exact global `AND-depth` optimality **`AD = 5`** is achieved (`40` AND, **`6.20x`** shallower than `pq-crystals/dilithium` `AD = 31`), while our lowest-AND circuit uses **`21` AND** (`AD = 13`, within 1 `AND` of the degree bound $20$, `-46.2%` AND vs. `pq-crystals/dilithium`).

### Additional Algebraic Circuit Highlights

For the remaining multi-output circuits below, global optimality across all Boolean circuits is not claimed; figures report the best circuits in this release:

- **ML-KEM `Compress_4` (`12 -> 4`):** **`23` AND** (`AD = 13`, `-72.3%` AND vs. `pq-crystals/kyber` `83` AND), **`38` AND at `AD = 9`** (`2.78x` shallower), and **`79` AND at `AD = 8`** (`3.12x` shallower, strict all-metric dominance).
- **ML-KEM `Compress_5` (`12 -> 5`):** **`34` AND** (`AD = 15`, `-58.0%` AND vs. `pq-crystals/kyber` `81` AND) and **`89` AND at `AD = 8`** (**`3.00x`** shallower).
- **ML-DSA-65/87 Full `Decompose` (`23 -> 23`, $(r_1, r_0)$):** **`44` AND** (`AD = 20`, `-53.2%` AND and `3.05x` shallower vs. `pq-crystals/dilithium` `94` AND / `AD = 61`) and **`76` AND at `AD = 7`** (strict all-metric dominance, **`8.71x`** shallower!).
- **ML-DSA-44 `HighBits` (`23 -> 6`):** **`62` AND** (`AD = 27`, `-58.4%` AND vs. `pq-crystals/dilithium` `149` AND) and **`163` AND at `AD = 12`** (**`3.08x`** shallower).

## Complete Verified Metrics & Baseline Comparisons

### Part I — NIST FIPS 203 (ML-KEM, $q = 3329$)

#### 1. Signed Centered Binomial Samplers (`CBD_2`, `CBD_3`)

| Circuit / Source | Profile | Basis | AND | XOR | NOT | Total | AD | GD | Notes / Comparison |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Bronchain & Cassiers (TCHES 2022, `pqm4_masked` `masked_cbd` $\eta=2$, unsigned `[0,4]`) | Published shifted | `{AND, XOR, NOT}` | 3 | 12 | 2 | 17 | 2 | 6 | Unsigned shifted `[0, 4]` (before `-2` mod $q$) |
| [`mlkem_cbd2_signed_a3_ad2_g13_gd7`](circuits/mlkem_cbd2_signed_a3_ad2_g13_gd7.slp) | exact-opt | `{AND, XOR}` | **3** | 10 | 0 | 13 | **2** | 7 | **Exact global opt (`MC=3`, `AD=2`), `0 NOT`, signed `[-2, 2]`** |
| Bronchain & Cassiers (TCHES 2022, `pqm4_masked` `masked_cbd` $\eta=3$, unsigned `[0,6]`) | Published shifted | `{AND, XOR, NOT}` | 4 | 16 | 3 | 23 | 2 | 6 | Unsigned shifted `[0, 6]` (before `-3` mod $q$) |
| [`mlkem_cbd3_signed_a4_ad2_g18_gd7`](circuits/mlkem_cbd3_signed_a4_ad2_g18_gd7.slp) | low-AND/min-depth | `{AND, XOR}` | **4** | 14 | 0 | 18 | **2** | 7 | **Exact global `AD=2` opt, `0 NOT`, signed `[-3, 3]`** |

#### 2. ML-KEM Compression (`Compress_1`, `Compress_4`, `Compress_5`)

| Circuit / Source | Profile | Basis | AND | XOR | NOT | Total | AD | GD | Delta vs Reference Lowering |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `pq-crystals/kyber` `poly_tomsg` (`Compress_1`, CSD lowering) | Ref C lowering | `{AND, XOR}` | 68 | 266 | 0 | 334 | 25 | 114 | Baseline |
| CSE-pruned two-comparator `[x >= 833] & [x <= 2496]` | Range baseline | `{AND, XOR}` | 16 | 21 | 0 | 37 | 12 | 29 | Baseline |
| [`mlkem_compress1_a10_ad8_g31_gd23`](circuits/mlkem_compress1_a10_ad8_g31_gd23.slp) | min-AND | `{AND, XOR}` | **10** | 21 | 0 | 31 | **8** | 23 | **Exact `MC=10` opt: -85.3% AND vs ref (-37.5% vs 2-cmp)** |
| [`mlkem_compress1_a13_ad4_g32_gd11`](circuits/mlkem_compress1_a13_ad4_g32_gd11.slp) | min-depth | `{AND, XOR}` | **13** | 19 | 0 | 32 | **4** | 11 | **Exact `AD=4` opt: 6.25x shallower vs ref (3.00x vs 2-cmp)** |
| `pq-crystals/kyber` `poly_compress` (`Compress_4`, CSD lowering) | Ref C lowering | `{AND, XOR}` | 83 | 284 | 0 | 367 | 25 | 108 | Baseline |
| [`mlkem_compress4_a23_ad13_g94_gd41`](circuits/mlkem_compress4_a23_ad13_g94_gd41.slp) | min-AND | `{AND, XOR}` | **23** | 71 | 0 | 94 | **13** | 41 | **-72.3% AND, 1.92x shallower AD, -74.4% total** |
| [`mlkem_compress4_a38_ad9_g107_gd25`](circuits/mlkem_compress4_a38_ad9_g107_gd25.slp) | balanced | `{AND, XOR}` | **38** | 69 | 0 | 107 | **9** | 25 | **-54.2% AND, 2.78x shallower AD, strict dominance** |
| [`mlkem_compress4_a79_ad8_g252_gd24`](circuits/mlkem_compress4_a79_ad8_g252_gd24.slp) | min-depth | `{AND, XOR}` | **79** | 173 | 0 | 252 | **8** | 24 | **-4.8% AND, 3.12x shallower AD, strict dominance** |
| `pq-crystals/kyber` `poly_compress` (`Compress_5`, CSD lowering) | Ref C lowering | `{AND, XOR}` | 81 | 252 | 0 | 333 | 24 | 89 | Baseline |
| [`mlkem_compress5_a34_ad15_g139_gd47`](circuits/mlkem_compress5_a34_ad15_g139_gd47.slp) | min-AND | `{AND, XOR}` | **34** | 105 | 0 | 139 | **15** | 47 | **-58.0% AND, 1.60x shallower AD, -58.3% total** |
| [`mlkem_compress5_a89_ad8_g290_gd24`](circuits/mlkem_compress5_a89_ad8_g290_gd24.slp) | min-depth | `{AND, XOR}` | **89** | 201 | 0 | 290 | **8** | 24 | **3.00x shallower AD, -12.9% total** |

### Part II — NIST FIPS 204 (ML-DSA, $q = 8380417$)

| Circuit / Source | Profile | Basis | AND | XOR | NOT | Total | AD | GD | Delta vs Reference Lowering |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `pq-crystals/dilithium` `power2round` (ripple lowering) | Ref C lowering | `{AND, XOR}` | 21 | 33 | 0 | 54 | 21 | 44 | Baseline |
| [`mldsa_power2round_a21_ad13_g52_gd22`](circuits/mldsa_power2round_a21_ad13_g52_gd22.slp) | min-AND | `{AND, XOR}` | **21** | 31 | 0 | 52 | **13** | 22 | **Exact `MC=21` opt: equal AND, -8 AD (1.62x), -22 GD** |
| [`mldsa_power2round_a35_ad5_g67_gd14`](circuits/mldsa_power2round_a35_ad5_g67_gd14.slp) | min-depth | `{AND, XOR}` | **35** | 32 | 0 | 67 | **5** | 14 | **Exact `AD=5` opt: 4.20x shallower AD, 3.14x shallower GD** |
| `pq-crystals/dilithium` `decompose` (`HighBits` 65/87 lowering) | Ref C lowering | `{AND, XOR}` | 39 | 52 | 0 | 91 | 31 | 56 | Baseline |
| [`mldsa_highbits65_a21_ad13_g52_gd31`](circuits/mldsa_highbits65_a21_ad13_g52_gd31.slp) | min-AND | `{AND, XOR}` | **21** | 31 | 0 | 52 | **13** | 31 | **-46.2% AND (within 1 of bound 20), 2.38x shallower AD** |
| [`mldsa_highbits65_a31_ad6_g58_gd15`](circuits/mldsa_highbits65_a31_ad6_g58_gd15.slp) | strict-dominance | `{AND, XOR}` | **31** | 27 | 0 | 58 | **6** | 15 | **-20.5% AND, 5.17x shallower AD, strict dominance** |
| [`mldsa_highbits65_a40_ad5_g70_gd14`](circuits/mldsa_highbits65_a40_ad5_g70_gd14.slp) | min-depth | `{AND, XOR}` | **40** | 30 | 0 | 70 | **5** | 14 | **Exact `AD=5` opt: 6.20x shallower AD, -23.1% total** |
| `pq-crystals/dilithium` `decompose` (full 65/87 lowering) | Ref C lowering | `{AND, XOR}` | 94 | 226 | 0 | 320 | 61 | 168 | Baseline |
| [`mldsa_decompose65_a44_ad20_g110_gd37`](circuits/mldsa_decompose65_a44_ad20_g110_gd37.slp) | min-AND | `{AND, XOR}` | **44** | 66 | 0 | 110 | **20** | 37 | **-53.2% AND, 3.05x shallower AD, -65.6% total** |
| [`mldsa_decompose65_a76_ad7_g155_gd19`](circuits/mldsa_decompose65_a76_ad7_g155_gd19.slp) | low-depth | `{AND, XOR}` | **76** | 79 | 0 | 155 | **7** | 19 | **-19.1% AND, 8.71x shallower AD, strict dominance** |
| `pq-crystals/dilithium` `decompose` (`HighBits` 44, CSD lowering) | Ref C lowering | `{AND, XOR}` | 149 | 499 | 0 | 648 | 37 | 166 | Baseline |
| [`mldsa_highbits44_a62_ad27_g216_gd81`](circuits/mldsa_highbits44_a62_ad27_g216_gd81.slp) | min-AND | `{AND, XOR}` | **62** | 154 | 0 | 216 | **27** | 81 | **-58.4% AND, 1.37x shallower AD, -66.7% total** |
| [`mldsa_highbits44_a163_ad12_g557_gd34`](circuits/mldsa_highbits44_a163_ad12_g557_gd34.slp) | min-depth | `{AND, XOR}` | **163** | 394 | 0 | 557 | **12** | 34 | **3.08x shallower AD, -14.0% total** |

> **Baseline Accounting Note:** No published gate-level `{AND, XOR}` netlists exist for ML-KEM `Compress_d` or ML-DSA `Power2Round`/`HighBits`/`Decompose`. To provide fair, reproducible comparisons against the exact constant-time arithmetic used in the official standards, the `pq-crystals/kyber` (commit `3edd5af5991927164edd4aacebfcbee00b8064e7`, `ref/poly.c`: `poly_tomsg`, `poly_compress`) and `pq-crystals/dilithium` (commit `d35ba3fe5449bee3e6d43e1f296c3ca818bd36be`, `ref/rounding.c`: `power2round`, `decompose`) rows are self-measured Boolean lowerings of those verbatim C formulas using Canonical Signed Digit (CSD) constant multiplication, 1-`AND` full adders, static polarity elimination (`0 NOT`), and dead-bit pruning. The `pqm4_masked` `masked_cbd` rows are counted directly from `simple-crypto/pqm4_masked` (commit `cc1af2ad79ea139f7fe72a2d897d2a07e31640c5`, `crypto_kem/kyber768/m4fspeed_masked/gadgets.c::masked_cbd`), which executes 3 `secfulladd` calls + 2 `NOT`s ($\eta=2$) or 4 `secfulladd` calls + 3 `NOT`s ($\eta=3$) to produce an unsigned shifted `[0, 2*eta]` output before `B2A` conversion.

## Algebraic Structure of the Circuits

### 1. Zero-Input Polarity Invariance (`0 NOT`, `0 XNOR`)

Every target map satisfies $f(\mathbf{0}) = \mathbf{0}$ (for `CBD`, $\text{HW}(0) - \text{HW}(0) = 0$; for `Compress_d`, $\lfloor 1664 / 3329 \rfloor = 0$; for `Power2Round` and `Decompose`, $(0, 0)$). Tracking each wire as $w = \tilde{w} \oplus p_w$ with static zero-input parity $p_w = w(\mathbf{0}) \in \{0, 1\}$ eliminates every `NOT` and `XNOR` gate without increasing `AND` count or `AND-depth`.

### 2. ML-KEM ($q = 3329 = 13 \cdot 2^8 + 1$) Algebraic Reductions

- **Signed `CBD_2` (`3` AND, `AD = 2`):** A 3:2 full adder on $(a_0, a_1, \bar{b}_0) \mapsto (s_1, c_1)$ and half adder on $(s_1, \bar{b}_1) \mapsto (y_0, c_2)$ give the shifted sum $z = 2(c_1 + c_2) + y_0 \in [0, 4]$ (as in Bronchain & Cassiers [7]; the signed two's-complement output is an affine re-encoding $y_0 = z_0$, $y_1 = \bar{z}_1$, $y_2 = \neg(z_1 \oplus z_2)$). Subtracting $2$ collapses directly to $y_1 = \neg(c_1 \oplus c_2)$ (`0` AND) and $y_2 = \bar{c}_1 \land \bar{c}_2$ (`1` AND), matching the published 3-AND / `AD = 2` nonlinear cost while eliminating both `NOT` gates and reducing total gates from 17 to 13 (gate depth 7 vs. 6).
- **`Compress_1` (`10` AND / `AD = 4`):** Since $833 = 13 \cdot 64 + 1$ and $2496 = 39 \cdot 64$, both range endpoints align modulo $64$. Thus `Compress_1(x)` depends on the 6 LSBs $x[5:0]$ solely through the single shared OR-bit $z = \bigvee_{i=0}^5 x_i$ (`5` ANDs, `AD = 3`), collapsing the remaining check to $u = x[11:6] \in [0, 52]$ via $g_0(u) \oplus (g_1(u) \land z)$ (`AD = 4`) or a 5-`AND` parity-folded selector (`10` ANDs total).
- **`Compress_4` and `Compress_5` (`3329 = 13 \cdot 256 + 1`):** Because $3329 = 16 \cdot 208 + 1 = 32 \cdot 104 + 1$, both compression functions satisfy **zero-exception exact integer division identities** for all $x \in [0, 3328]$:
  $$\text{Compress}_4(x) = \left\lfloor \frac{(x \gg 4) + 6 + c_4}{13} \right\rfloor \bmod 16, \qquad \text{Compress}_5(x) = \left\lfloor \frac{(x \gg 3) + 6 + c_3}{13} \right\rfloor \bmod 32,$$
  where $c_4 = x_3 \land (x_2 \lor x_1 \lor x_0)$ (`3` AND) and $c_3 = x_2 \land (x_1 \lor x_0)$ (`2` AND). Writing $U = 16 A + B = 13 A + (3A + B)$ folds $+6 + c_d$ directly into a small 6- or 7-bit remainder $R$, and on 2-bit $R_h = R[5:4]$, the threshold offset $3(R_h + 1) = (R_{h,1}, R_{h,0}, \bar{R}_{h,1}, \bar{R}_{h,0})$ costs **zero gates**. For the `AD = 8` circuits, the exact 4-term reciprocal identity $315 \cdot 13 = 4095 = 2^{12} - 1$ ($315 = 2^8 + 2^6 - 2^2 - 1$) evaluates $\lfloor V / 13 \rfloor = (315(V+1)) \gg 12$ in one Wallace CSA tree + Sklansky adder.

### 3. ML-DSA ($q = 8380417 = 1023 \cdot 2^{13} + 1$) Algebraic Reductions

- **`Power2Round` (`21` AND / `AD = 5`):** $r_1 = r[22:13] + c_{13}$ and $r_0 = (c_{13} \ll 13) \mid r[12:0]$ where $c_{13} = r_{12} \land \bigvee_{i=0}^{11} r_i = r_{12} \oplus (r_{12} \land \bigwedge_{i=0}^{11} \bar{r}_i)$ (`12` ANDs, `AD = 4`). Distributing $z_{12} = \bigvee_{i=0}^{11} r_i$ (`AD = 4`) across a depth-4 prefix AND chain of $r[12:21]$ hits `AD = 5`.
- **ML-DSA-65/87 `HighBits` & `Decompose` ($\alpha = 523776 = (2^{10} - 1) \cdot 2^9$):** Splitting $r = 2^{19} H + 2^9 M + L$ with $H \in [0, 15]$, $M \in [0, 1023]$, $L \in [0, 511]$ and using $2^{19} = \alpha + 2^9$ yields the exact identity:
  $$r_1 = \big(H + q_R\big) \bmod 16, \qquad q_R = \big[M + H + c_L \ge 512\big], \qquad c_L = r_8 \land \bigvee_{i=0}^7 r_i,$$
  requiring only `21` AND gates (and `AD = 5` by distributing the affine-in-$c_L$ carry $q_R = M_9 \oplus m_G \oplus (m_P \land c_L)$ across the prefix products of $H$). For full `Decompose`, $\alpha \equiv 0 \pmod{2^9}$ gives $r_0[8:0] = (L - \text{wrap}) \bmod 512$ and $r_0[18:9] = (M + H + (q_R \oplus (\text{wrap} \land [L = 0]))) \bmod 1024$ where $\text{wrap} = [H = 15] \land q_R$.
- **ML-DSA-44 `HighBits` ($\alpha = 190464 = 93 \cdot 2^{11} = 3 \cdot 31 \cdot 2^{11}$):** Collapsing the bottom 11 bits via $c_L = r_{10} \oplus (r_{10} \land \bigwedge_{i=0}^9 \bar{r}_i)$ (`10` ANDs, `AD = 4`) yields $r_1 = \lfloor (Q + 46 + c_L)/93 \rfloor \bmod 44$ on 12-bit $Q = r[22:11]$. Factoring $93 = 3 \cdot (2^5 - 1)$ performs base-32 division by $31$ followed by factored division by $3$ via $\lfloor W/3 \rfloor = (5 \cdot 17 \cdot (W+1)) \gg 8$ (`62` ANDs); for `AD = 12`, the 5-term reciprocal $2819 \cdot 93 = 2^{18} + 23$ ($2819 = 2^{11} + 2^{10} - 2^8 + 2 + 1$) evaluates in one Wallace CSA tree + Sklansky adder with parallel mod-44 wrap.

## Wire Conventions

All `.slp` files in [`circuits/`](circuits/) use strictly two-input `AND` and `XOR` gates with LSB-first bit ordering:

- `mlkem_cbd2_signed` (`4 -> 3`): inputs `a0, a1, b0, b1`; outputs `y0..y2` (3-bit two's complement of $\text{HW}(a) - \text{HW}(b) \in [-2, 2]$).
- `mlkem_cbd3_signed` (`6 -> 3`): inputs `a0, a1, a2, b0, b1, b2`; outputs `y0..y2` (3-bit two's complement in $[-3, 3]$).
- `mlkem_compress{1,4,5}` (`12 -> d`): inputs `x0..x11` encoding $x \in [0, 3328]$; outputs `y0..y{d-1}` encoding $\text{Compress}_d(x)$.
- `mldsa_power2round` (`23 -> 11`): inputs `r0..r22` encoding $r \in [0, 8380416]$; outputs `y0..y9` = $r_1 \in [0, 1023]$ and `y10` = $[r_0 < 0]$ (14-bit two's-complement $r_0 = (y_{10} \ll 13) \mid r[12:0]$).
- `mldsa_highbits{65,44}` (`23 -> 4` / `23 -> 6`): inputs `r0..r22` encoding $r \in [0, 8380416]$; outputs `y0..y{m-1}` = $r_1$.
- `mldsa_decompose65` (`23 -> 23`): inputs `r0..r22` encoding $r \in [0, 8380416]$; outputs `y0..y3` = $r_1 \in [0, 15]$ and `y4..y22` = 19-bit two's-complement $r_0 \in [-261888, 261888]$.

## Independent 100% Exhaustive Verification

Run the standalone zero-dependency Python 3 verifier (completes in `< 0.5 s`, exhaustively checking **every single canonical input** of all 18 circuits, including all $8{,}380{,}417$ elements of $\mathbb{Z}_{8380417}$ for all 9 ML-DSA circuits):

```bash
python3 verify_pqc_gadgets.py
sha256sum -c SHA256SUMS
```

Every run checks:
1. Strict `{AND, XOR}` basis (`0 NOT`, `0 XNOR`, `0` constants), topological ordering, no duplicate/trivial gates, `0` unused inputs, and `0` dead gates.
2. Exact programmatic agreement across `.slp` headers, filenames, and [`circuits/index.json`](circuits/index.json).
3. **100% exhaustive** functional equivalence over the entire canonical domain of every circuit, cross-checked against scalar FIPS 203 / FIPS 204 integer specifications.
4. Fail-closed last-gate mutation control (`AND <-> XOR` substitution on the final gate must fail).

## References

1. National Institute of Standards and Technology (NIST), *Module-Lattice-Based Key-Encapsulation Mechanism Standard*, FIPS PUB 203, August 2024.
2. National Institute of Standards and Technology (NIST), *Module-Lattice-Based Digital Signature Standard*, FIPS PUB 204, August 2024.
3. R. Avanzi, J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler, and D. Stehlé, *CRYSTALS-Kyber Reference Implementation*, `https://github.com/pq-crystals/kyber` (commit `3edd5af5991927164edd4aacebfcbee00b8064e7`).
4. L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, P. Schwabe, G. Seiler, and D. Stehlé, *CRYSTALS-Dilithium Reference Implementation*, `https://github.com/pq-crystals/dilithium` (commit `d35ba3fe5449bee3e6d43e1f296c3ca818bd36be`).
5. J. W. Bos, M. Gourjon, J. Renes, T. Schneider, and C. van Vredendaal, *"Masking Kyber: First- and Higher-Order Implementations"*, IACR TCHES, vol. 2021, no. 4, pp. 173–214, 2021. `https://eprint.iacr.org/2021/483`.
6. J.-S. Coron, F. Gérard, S. Montoya, and R. Zeitoun, *"High-Order Polynomial Comparison and Masking Lattice-Based Encryption"*, IACR ePrint Archive, Paper 2021/1615, 2021. `https://eprint.iacr.org/2021/1615`.
7. O. Bronchain and G. Cassiers, *"Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit: with Application to Lattice-Based KEMs"*, IACR TCHES, vol. 2022, no. 4, pp. 553–588, 2022. `https://eprint.iacr.org/2022/158`. Reference: `https://github.com/simple-crypto/pqm4_masked` (commit `cc1af2ad79ea139f7fe72a2d897d2a07e31640c5`).
8. T. Fritzmann, M. Van Beirendonck, D. Basu Roy, P. Karl, T. Schamberger, I. Verbauwhede, and G. Sigl, *"Masked Accelerators and Instruction Set Extensions for Post-Quantum Cryptography"*, IACR TCHES, vol. 2022, no. 1, pp. 414–460, 2022.
9. M. Azouaoui, O. Bronchain, G. Cassiers, C. Hoffmann, Y. Kuzovkova, J. Renes, M. Schönauer, T. Schneider, F.-X. Standaert, and C. van Vredendaal, *"Leveling Dilithium against Leakage: Revisited Sensitivity Analysis and Improved Implementations"*, IACR TCHES, vol. 2023, no. 4, pp. 58–79, 2023. `https://eprint.iacr.org/2022/1406`.
10. Q. Norga, J.-P. D'Anvers, S. Kundu, and I. Verbauwhede, *"X2X: Low-Randomness and High-Throughput A2B and B2A Conversions for $d+1$ Shares in Hardware"*, IACR ePrint Archive, Paper 2024/114, 2024. `https://eprint.iacr.org/2024/114`.
11. J.-S. Coron, F. Gérard, T. Lepoint, M. Trannoy, and R. Zeitoun, *"Improved High-Order Masked Generation of Masking Vector and Rejection Sampling in Dilithium"*, IACR ePrint Archive, Paper 2024/1149, 2024. `https://eprint.iacr.org/2024/1149`.

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T02:40:31Z`
- **Strongest Prior Published Record Checked:** The only directly comparable published gate-level object found is the bitsliced masked_cbd in simple-crypto/pqm4_masked (Bronchain & Cassiers, TCHES 2022, https://eprint.iacr.org/2022/158, commit cc1af2a). I fetched the source and counted: eta=2 uses 3 secfulladd (1 AND + 4 XOR each) plus 2 complements = 3 AND / 12 XOR / 2 NOT / 17 gates, AD 2, for the unsigned shifted output in [0,4]; eta=3 uses 4 secfulladd plus 3 complements = 4 AND / 16 XOR / 3 NOT / 23 gates, AD 2. This matches the README baseline rows exactly. It ties the bundle's CBD circuits on AND count and AND-depth (README says so explicitly); the bundle has fewer total gates (13 vs 17, 18 vs 23), zero NOT, and a signed output, but gate depth 7 vs 6. For Compress_1/4/5, Power2Round, HighBits and Decompose, no published explicit {AND,XOR} netlist or exact AND/AND-depth figure on canonical Boolean inputs was found; prior work (Bos et al. 2021/483, Coron et al. 2021/1615 and 2023/896, Fritzmann et al. TCHES 2022, Azouaoui et al. 2022/1406, Özeren & Yayla 2023/1340) gives masked algorithms that combine A2B conversion with rounding, not comparable gate lists.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2022/158 (Bronchain & Cassiers, TCHES 2022, bitsliced A2B/B2A, masked Kyber768)
  - https://raw.githubusercontent.com/simple-crypto/pqm4_masked/cc1af2ad79ea139f7fe72a2d897d2a07e31640c5/crypto_kem/kyber768/m4fspeed_masked/gadgets.c (masked_cbd / secfulladd source at the pinned commit, fetched and counted)
  - https://eprint.iacr.org/2021/483 (Bos et al., Masking Kyber, TCHES 2021: bit-sliced binary-search Compress_1)
  - https://eprint.iacr.org/2019/910 (Schneider et al., Efficiently Masking Binomial Sampling at Arbitrary Orders)
  - https://eprint.iacr.org/2023/1340 (Özeren & Yayla, alternative masked Kyber compression)
  - https://eprint.iacr.org/2023/896 (Coron et al., Improved Gadgets for the High-Order Masking of Dilithium, TCHES 2023)
  - https://eprint.iacr.org/2024/1149 (Coron et al., masked generation of masking vector / rejection sampling in Dilithium)
  - https://eprint.iacr.org/2022/1406 (Azouaoui et al., Leveling Dilithium against Leakage, TCHES 2023)
<!-- VERIFYHASH_PRIOR_ART_END -->
