# Low-AND and Low-Depth Zero-NOT Boolean Circuits for NIST PQC Round-2 CROSS Arithmetic and Restriction-Lift Exponentiation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25173242.svg)](https://doi.org/10.5281/zenodo.25173242)

Explicit, independently verifiable, **0-`NOT`**, **0-dead-gate** straight-line Boolean circuits (`.slp`) covering the complete secret-dependent arithmetic and restriction-lift primitives of **CROSS v2.2** (*Codes and Restricted Objects Signature Scheme*, NIST Post-Quantum Cryptography Additional Digital Signatures Round 2) across both **R-SDP** ($p = 127, z = 7, g = 2$) and **R-SDP(G)** ($p = 509, z = 127, g = 16$) parameter families (NIST Security Categories 1, 3, and 5):

1. **R-SDP(G) Restriction-Lift Exponentiation `Exp509` ($x \mapsto 16^{x \bmod 127} \bmod 509$, `7 -> 9`, exact on all 128 inputs including double-zero $0, 127 \mapsto 1$):**
   - **53 `AND`** (`AD = 12`, `246` total gates, `0 NOT`) — a **55.8% reduction in `AND` gates** relative to the universal 7-bit nonlinear monomial basis (`120` `AND`).
   - **67 `AND` at `AD = 3`** (`396` total gates, `0 NOT`) — matching the exact algebraic degree lower bound $\lceil \log_2 \deg(f) \rceil = \lceil \log_2 7 \rceil = 3$.
   - *Arbitrary-order masking impact:* Mengwi, Mondal, Tchahou Tchendjeu, Fouotsa, and Kundu (*Masked CROSS: Masking the CROSS Digital Signature Scheme at Arbitrary Order*, IACR ePrint `2026/2278`) identify restriction-lift exponentiation ($G_3 / G_7$) as the sole bottleneck causing $O(d^3)$ chained-ISW scaling in the number of shares $d$. Evaluating these fixed `53`–`67`-`AND` straight-line circuits under standard probing-secure Boolean masking (ISW, DOM, HPC2, PINI) executes in **$O(A \cdot d^2)$** per coordinate with full word-level bitslicing.
2. **R-SDP Restriction-Lift Exponentiation & Subgroup Multiplication (`Exp127` & `MulExp127`):**
   - `Exp127` ($e \mapsto 2^{e \bmod 7} \bmod 127$, `3 -> 7`, exact on all 8 inputs): **4 `AND`, `AD = 2`**, `16` total gates (`0 NOT`).
   - `MulExp127` ($(a, e) \mapsto a \cdot 2^e \bmod 127$, `10 -> 7`, exact on all 1,016 inputs): **21 `AND`, `AD = 3`**, `63` total gates, pure `{AND, XOR}` (`0 NOT`, `0 XNOR`).
3. **Pure-`{AND, XOR}` Modular Addition (`AddMod7`, `AddMod127`, `AddMod509` — strictly `0 NOT`, `0 XNOR`):**
   - `AddMod7` ($\mathbb{Z}_7$): **5 `AND`** (`AD = 5`, `-2` `AND` / `-28.6%` vs. generic $3k-2 = 7$ `SecAddModp`) and **12 `AND` at `AD = 2`** (exact algebraic degree lower bound $\lceil \log_2 4 \rceil = 2$).
   - `AddMod127` ($\mathbb{F}_{127}$ & $\mathbb{Z}_{127}$): **13 `AND`** (`AD = 13`, `-6` `AND` / `-31.6%` vs. generic $3k-2 = 19$ `SecAddModp`), strict all-metric dominance at **17 `AND`, `AD = 9`**, and **49 `AND` at `AD = 3`** (exact algebraic degree lower bound $\lceil \log_2 8 \rceil = 3$, **`4.33x`** shallower than generic `AD = 13`).
   - `AddMod509` ($\mathbb{F}_{509}$): **24 `AND`, `AD = 12`** (strict all-metric dominance over generic $3k-2 = 25$ `AND`, `AD = 17` `SecAddModp`: `-1` `AND`, `-5` `AD`, `0 NOT`), and **75 `AND` at `AD = 5`** (**`3.40x`** shallower than generic `AD = 17`).
4. **Pure-`{AND, XOR}` Modular Multiplication (`MulMod127`, `MulMod509` — strictly `0 NOT`, `0 XNOR`):**
   - `MulMod127` ($\mathbb{F}_{127}$ & $\mathbb{Z}_{127}$): **97 `AND`** (`AD = 18`) and **133 `AND` at `AD = 8`**.
   - `MulMod509` ($\mathbb{F}_{509}$): **192 `AND`** (`AD = 21`) and **264 `AND` at `AD = 12`**.

Every one of the **17 circuits** is **100% exhaustively verified** across every valid input in its domain (up to all $509^2 = 259{,}081$ pairs for $\mathbb{F}_{509}$ primitives) in under 2 seconds by [`verify_cross_circuits.py`](verify_cross_circuits.py).

---

## Verified Circuit Metrics (`circuits/index.json`)

All figures below are generated programmatically from [`circuits/index.json`](circuits/index.json).

### 1. Restriction-Lift Exponentiation & Subgroup Action (`Exp509`, `Exp127`, `MulExp127`)

| Circuit | Profile | I/O | Basis | AND | XOR | XNOR | NOT | Total | GD | AD | Verification Domain |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`cross_exp509_min_and`](circuits/cross_exp509_min_and_g246_a53_gd26_ad12.slp) | min-AND | `7 -> 9` | `{AND, XOR, XNOR}` | **53** | 192 | 1 | 0 | 246 | 26 | **12** | 128 / 128 exhaustive + KATs |
| [`cross_exp509_d7`](circuits/cross_exp509_d7_g260_a63_gd22_ad7.slp) | balanced | `7 -> 9` | `{AND, XOR, XNOR}` | **63** | 196 | 1 | 0 | 260 | 22 | **7** | 128 / 128 exhaustive + KATs |
| [`cross_exp509_d3`](circuits/cross_exp509_d3_g396_a67_gd13_ad3.slp) | min-depth | `7 -> 9` | `{AND, XOR, XNOR}` | **67** | 328 | 1 | 0 | 396 | 13 | **3** | 128 / 128 exhaustive + KATs |
| [`cross_exp127_d2`](circuits/cross_exp127_d2_g16_a4_gd4_ad2.slp) | min-AND / min-depth | `3 -> 7` | `{AND, XOR, XNOR}` | **4** | 11 | 1 | 0 | 16 | 4 | **2** | 8 / 8 exhaustive + KATs |
| [`cross_mulexp127_d3`](circuits/cross_mulexp127_d3_g63_a21_gd9_ad3.slp) | min-AND / min-depth | `10 -> 7` | `{AND, XOR}` | **21** | 42 | 0 | 0 | 63 | 9 | **3** | 1,016 / 1,016 exhaustive |

### 2. Pure-`{AND, XOR}` Modular Addition (`AddMod7`, `AddMod127`, `AddMod509`)

| Circuit | Profile | I/O | Basis | AND | XOR | XNOR | NOT | Total | GD | AD | Verification Domain |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`cross_addmod7_min_and`](circuits/cross_addmod7_min_and_g20_a5_gd13_ad5.slp) | min-AND | `6 -> 3` | `{AND, XOR}` | **5** | 15 | 0 | 0 | 20 | 13 | **5** | 49 / 49 exhaustive |
| [`cross_addmod7_d2`](circuits/cross_addmod7_d2_g27_a12_gd5_ad2.slp) | min-depth | `6 -> 3` | `{AND, XOR}` | **12** | 15 | 0 | 0 | 27 | 5 | **2** | 49 / 49 exhaustive |
| [`cross_addmod127_min_and`](circuits/cross_addmod127_min_and_g52_a13_gd33_ad13.slp) | min-AND | `14 -> 7` | `{AND, XOR}` | **13** | 39 | 0 | 0 | 52 | 33 | **13** | 16,129 / 16,129 exhaustive |
| [`cross_addmod127_dom`](circuits/cross_addmod127_dom_g61_a17_gd25_ad9.slp) | strict-dominance | `14 -> 7` | `{AND, XOR}` | **17** | 44 | 0 | 0 | 61 | 25 | **9** | 16,129 / 16,129 exhaustive |
| [`cross_addmod127_d6`](circuits/cross_addmod127_d6_g70_a29_gd14_ad6.slp) | balanced | `14 -> 7` | `{AND, XOR}` | **29** | 41 | 0 | 0 | 70 | 14 | **6** | 16,129 / 16,129 exhaustive |
| [`cross_addmod127_d3`](circuits/cross_addmod127_d3_g98_a49_gd7_ad3.slp) | min-depth | `14 -> 7` | `{AND, XOR}` | **49** | 49 | 0 | 0 | 98 | 7 | **3** | 16,129 / 16,129 exhaustive |
| [`cross_addmod509_min_and`](circuits/cross_addmod509_min_and_g72_a24_gd33_ad12.slp) | min-AND / strict-dominance | `18 -> 9` | `{AND, XOR}` | **24** | 48 | 0 | 0 | 72 | 33 | **12** | 259,081 / 259,081 exhaustive |
| [`cross_addmod509_d5`](circuits/cross_addmod509_d5_g165_a75_gd14_ad5.slp) | min-depth | `18 -> 9` | `{AND, XOR}` | **75** | 90 | 0 | 0 | 165 | 14 | **5** | 259,081 / 259,081 exhaustive |

### 3. Pure-`{AND, XOR}` Modular Multiplication (`MulMod127`, `MulMod509`)

| Circuit | Profile | I/O | Basis | AND | XOR | XNOR | NOT | Total | GD | AD | Verification Domain |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [`cross_mulmod127_min_and`](circuits/cross_mulmod127_min_and_g276_a97_gd46_ad18.slp) | min-AND | `14 -> 7` | `{AND, XOR}` | **97** | 179 | 0 | 0 | 276 | 46 | **18** | 16,129 / 16,129 exhaustive |
| [`cross_mulmod127_d8`](circuits/cross_mulmod127_d8_g322_a133_gd20_ad8.slp) | min-depth | `14 -> 7` | `{AND, XOR}` | **133** | 189 | 0 | 0 | 322 | 20 | **8** | 16,129 / 16,129 exhaustive |
| [`cross_mulmod509_min_and`](circuits/cross_mulmod509_min_and_g586_a192_gd62_ad21.slp) | min-AND | `18 -> 9` | `{AND, XOR}` | **192** | 394 | 0 | 0 | 586 | 62 | **21** | 259,081 / 259,081 exhaustive |
| [`cross_mulmod509_d12`](circuits/cross_mulmod509_d12_g786_a264_gd33_ad12.slp) | min-depth | `18 -> 9` | `{AND, XOR}` | **264** | 522 | 0 | 0 | 786 | 33 | **12** | 259,081 / 259,081 exhaustive |

---

## Comparison Against Published Constructions & Algebraic Baselines

No prior published straight-line `{AND, XOR, XNOR}` Boolean circuits exist in the literature for CROSS's `Exp509`, `Exp127`, `MulExp127`, `AddMod7`, `AddMod127`, `AddMod509`, `MulMod127`, or `MulMod509` primitives. Below we compare directly against the applicable published constructions and algebraic baselines:

| Primitive | Reference Construction / Algebraic Baseline | Baseline AND | Baseline AD | This Release (min-AND) | This Release (min-AD) |
|---|---|---:|---:|---|---|
| `Exp509` ($7 \to 9$) | Universal 7-bit nonlinear monomial basis ($2^7 - 1 - 7$) | 120 | 3 | **53 `AND`** (`AD = 12`, **-55.8%**) | **67 `AND`, `AD = 3`** (**-44.2%**, exact degree bound) |
| `Exp509` masking | Mengwi et al. (ePrint `2026/2278`, gadgets $G_3 / G_7$) | $O(d^3)$ chained ISW over $\mathbb{F}_{509}$ | — | **$O(53 \cdot d^2)$** Boolean masking | **$O(67 \cdot d^2)$**, `AD = 3` |
| `AddMod7` ($k=3$) | Generic $3k-2$ `SecAddModp` instantiation [3, 4] (`{AND, XOR, NOT}`) | 7 | 5 | **5 `AND`, `AD = 5`** (`0 NOT`, **-28.6%**) | **12 `AND`, `AD = 2`** (`0 NOT`, exact degree bound) |
| `AddMod127` ($k=7$) | Generic $3k-2$ `SecAddModp` instantiation [3, 4] (`{AND, XOR, NOT}`) | 19 | 13 | **13 `AND`, `AD = 13`** (`0 NOT`, **-31.6%**) | **49 `AND`, `AD = 3`** (`0 NOT`, **`4.33x`** shallower) |
| `AddMod509` ($k=9$) | Generic $3k-2$ `SecAddModp` instantiation [3, 4] (`{AND, XOR, NOT}`) | 25 | 17 | **24 `AND`, `AD = 12`** (`0 NOT`, strict dominance) | **75 `AND`, `AD = 5`** (`0 NOT`, **`3.40x`** shallower) |

*(Note: Generic $3k-2$ `SecAddModp` counts follow the standard three-adder construction of Bronchain & Cassiers [TCHES 2022] and Azouaoui et al. [TCHES 2023], which composes a $k$-bit ripple adder $a + b$, a $(k+1)$-bit constant adder $+ (2^{k+1} - q)$, and a $k$-bit masked constant adder $+ q$ with bitwise `NOT` gates, requiring $3k - 2$ `AND` gates and `AD = 2k - 1` when instantiated for a $k$-bit prime modulus $q$. The CROSS v2.2 C reference `RESTR_TO_VAL(x)` in `fp_arith.h` evaluates six integer multiplications and three Barrett reductions modulo $509$ rather than a Boolean gate netlist.)*

---

## Intrinsic Algebraic Structure

### 1. Subgroup Automorphism $16^{64} \equiv -4 \pmod{509}$ and Exact 8-AND Map on $E$

In CROSS R-SDP(G), $p = 509 = 2^9 - 3$ and $g = 16$ generates the cyclic subgroup $E = \langle 16 \rangle \subset \mathbb{F}_{509}^*$ of prime order $z = 127$. Because $(16^{64})^2 = 16^{128} \equiv 16 \pmod{509}$ and $16^{64} \equiv 505 \equiv -4 \pmod{509}$:

1. **Exactness on all 128 inputs (including double-zero $x = 127$):** Writing $x = 64 x_6 + x'$ with $x' \in \{0, \dots, 63\}$, the identity
   $$16^{x \bmod 127} \equiv (-4)^{x_6} \cdot 16^{x'} \pmod{509}$$
   holds identically for all $x \in \{0, \dots, 127\}$ (at $x = 127$, $(-4) \cdot 16^{63} = (-4) \cdot 127 = -508 \equiv 1 = 16^0 \pmod{509}$).
2. **Exact 8-AND realization of $y \mapsto (-4y) \bmod 509$ on $E$:** Writing $y = 128 q + r$ with $q = (y_8, y_7) \in \{0, 1, 2, 3\}$, $r = y[6:0]$, and bitwise complement $\bar{r} = 127 - r$, we have $4r + 3q = 509 - (4\bar{r} + 1 - 3q)$. Among all $127$ elements of $E$, $255 \notin E$ and $382 \notin E$, leaving $y = 383$ ($q = 2, \bar{r} = 0$) as the **unique** element with $4\bar{r} + 1 - 3q < 0$. Consequently, the 7-bit borrow-out $c_7$ of $\bar{r} - \text{borrow}(q)$ (where $\text{borrow}(q) \in \{0, 1, 2\}$ has mutually exclusive bits $b_0 = (1 \oplus q_1) q_0$ and $q_1$) equals $\mathbf{1}_{y = 383}$ identically on $E$, and resolves the single exception by XORing $c_7$ into the two low output bits $((q + 1) \bmod 4) \oplus (3 \cdot c_7)$ at **zero extra `AND` cost** (**8 `AND` gates total**).
3. **Bilinear factorizations over $\mathbb{F}_2$:**
   - For `cross_exp509_min_and` and `cross_exp509_d7`, the 6-bit exponentiation $x' \mapsto 16^{x'} \bmod 509$ splits as $(u, v) \in \mathbb{F}_2^3 \times \mathbb{F}_2^3$ (two 4-`AND` depth-2 monomial bases plus a rank-28 bilinear map over $\mathbb{F}_2$), followed by conditional $(-4y) \bmod 509$ (8-`AND` serial or parallel-prefix `AD = 3`, plus 9-`AND` multiplexer), yielding **53 `AND`** (`AD = 12`) and **63 `AND`** (`AD = 7`).
   - For `cross_exp509_d3`, the full 7-bit map splits as $(u, v) \in \mathbb{F}_2^3 \times \mathbb{F}_2^4$ (4-`AND` and 11-`AND` depth-2 monomial bases plus a rank-52 bilinear map at depth 3), yielding **67 `AND` at `AD = 3`**, matching the exact algebraic degree lower bound $\lceil \log_2 7 \rceil = 3$.

### 2. Mersenne Cyclic Arithmetic ($p = 7 = 2^3 - 1$, $p = 127 = 2^7 - 1$)

- **Zero-input polarity invariance (`0 NOT`, `0 XNOR`):** Because $f(\mathbf{0}) = \mathbf{0}$ for every `AddMod`, `MulMod`, and `MulExp127` primitive, static constant parity propagation $w = \tilde{w} \oplus p_w$ eliminates all `NOT` and `XNOR` gates without increasing `AND` count or `AND`-depth. (For `Exp127` and `Exp509`, $g^0 = 1$ requires exactly **1 `XNOR` gate** on output bit `y0` and `0 NOT` gates.)
- **End-around-carry `AddMod` (`2k - 1` `AND`):** For $p = 2^k - 1$ and $a, b \in [0, p-1]$, $a + b \ge p \iff a + b + 1 \ge 2^k$. Computing $t = a + b + 1$ ($k$ `AND` gates, carry-out $c_k$) and conditionally decrementing $t$ when $c_k = 0$ ($k - 1$ `AND` gates) yields **5 `AND`** for `AddMod7` and **13 `AND`** for `AddMod127`.
- **Exact-degree-minimum cyclic prefix (`AD = 2` for mod 7, `AD = 3` for mod 127):** For cyclic carries $c_i = g_{i-1} \oplus p_{i-1} g_{i-2} \oplus \dots \oplus p_{i-1}\cdots p_{i-k+1}(g_i \oplus p_i)$ (indices mod $k$), factoring $P_{k-1} g_i \oplus P_k = P_{k-1}(g_i \oplus p_i)$ yields **`AD = 2`** (12 `AND`) for mod 7 and **`AD = 3`** (49 `AND`) for mod 127.
- **Cyclic Mersenne bit-heap (`MulMod127`):** Since $2^7 \equiv 1 \pmod{127}$, the 49 partial products $a_i b_j$ fold directly into 7 cyclic columns of height 7 and compress via 35 cyclic 3:2 full adders to two 7-bit operands $(U, V)$. By primality of $127$, $U + V = 254 \equiv 0 \pmod{127}$ is impossible for $a, b \in [1, 126]$ (and $U = V = 0$ when $a b = 0$), guaranteeing $U + V \le 253$ so a single final `AddMod127(U, V)` is exact across all $127^2 = 16{,}129$ pairs.

### 3. Sparse-Prime Prefix-Carry Reuse & Orthogonal CSA Depth Collapse ($p = 509 = 127 \cdot 4 + 1 = 2^9 - 3$)

- **`AddMod509` min-AND (`24` `AND`, `AD = 12`):** Writing $s = a + b = 4 S_{\text{hi}} + S_{\text{lo}}$ ($s \le 1016 < 1020$), the events $s_9 = 1$ and $p_{127} = \bigwedge_{j=2}^8 s_j$ are mutually exclusive. Computing $p_{127}$ bottom-up produces every prefix product $q_k = \bigwedge_{j=2}^k s_j$ in 6 `AND` gates by `AD = 9`. After resolving the 2-bit lower borrow $(d_1, d_2, e = p_{127} d_2)$ in 3 `AND` gates, the upper 7-bit conditional increment $s[8:2] + (g_{127} \oplus d_2)$ reuses $q_k$ directly in parallel ($c_{i} = \text{inc} \land q_{i-1}$ for $3 \le i \le 8$), achieving **24 `AND` gates at `AD = 12`** (saving 5 `AND`-depth levels over a serial upper increment with zero extra `AND` gates).
- **`AddMod509` low-depth (`75` `AND`, `AD = 5`):** Applying 3:2 carry-save reduction to $(a, b, 3) \mapsto (U, V)$ with $C = 2^9 - 509 = 3$ reuses $(p_i, g_i)$ with zero extra `AND` gates. Because $g_i \land p_i = (a_i \land b_i) \land (a_i \oplus b_i) \equiv 0$ identically, the distance-1 prefix generates simplify to $(p_{i+1} \oplus g_i) \land (p_i \land g_{i-1}) = (p_{i+1} \land p_i) \land g_{i-1}$, collapsing level-1 generates from `AD = 3` to **`AD = 2`** and the entire modular adder to **`AD = 5`**.
- **`MulMod509` ($2^9 \equiv 3 = 2^0 + 2^1 \pmod{509}$):** High partial products and carries out of bit 8 fold directly into columns $k$ and $k+1$ (or columns $0$ and $1$ on wrap), compressing cleanly to two 9-bit rows before a single `AddMod509` stage (**192 `AND`** min-AND; **`AD = 12`** low-depth).

---

## Bit-Ordering & Wire Conventions

- All integers are encoded **unsigned little-endian (LSB-first)**:
  - `Exp509`: `x0..x6` ($x = \sum_{i=0}^6 x_i 2^i \in [0, 127]$) $\to$ `y0..y8` ($y = 16^{x \bmod 127} \bmod 509$).
  - `Exp127`: `e0..e2` ($e \in [0, 7]$) $\to$ `y0..y6` ($y = 2^{e \bmod 7} \bmod 127$).
  - `MulExp127`: `a0..a6, e0..e2` ($a \in [0, 126], e \in [0, 7]$) $\to$ `y0..y6` ($y = (a \cdot 2^e) \bmod 127$).
  - `AddModq` / `MulModq`: `a0..a{k-1}, b0..b{k-1}` ($a, b \in [0, q-1]$) $\to$ `y0..y{k-1}` ($y = (a + b) \bmod q$ or $(a \cdot b) \bmod q$).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (100% exhaustive over every circuit's full valid input domain, `< 2 s`):

```bash
python3 verify_cross_circuits.py
```

Verify file integrity:

```bash
sha256sum -c SHA256SUMS
```

---

## References

1. M. Baldi, A. Barenghi, F. Chiaraluce, G. Pelosi, P. Santini, et al., *"CROSS — Codes and Restricted Objects Signature Scheme"*, NIST Post-Quantum Cryptography Standardization — Additional Digital Signature Schemes (Round 2), Reference Implementation v2.2 (July 2025), `https://www.cross-crypto.com/` and `https://github.com/open-quantum-safe/liboqs` (`src/sig/cross/upcross_cross-rsdp-*` and `upcross_cross-rsdpg-*`).
2. K. K. Mengwi, P. Mondal, A. E. Tchahou Tchendjeu, E. Fouotsa, and S. Kundu, *"Masked CROSS: Masking the CROSS Digital Signature Scheme at Arbitrary Order"*, IACR Cryptology ePrint Archive, Paper `2026/2278`, 2026, `https://eprint.iacr.org/2026/2278`.
3. O. Bronchain and G. Cassiers, *"Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit: with Application to Lattice-Based KEMs"*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), vol. 2022, no. 4, pp. 553–588, 2022, DOI `10.46586/tches.v2022.i4.553-588`.
4. M. Azouaoui, O. Bronchain, G. Cassiers, C. Hoffmann, Y. Kuzovkova, J. Renes, M. Schönauer, T. Schneider, F.-X. Standaert, and C. van Vredendaal, *"Leveling Dilithium against Leakage: Revisited Sensitivity Analysis and Improved Implementations"*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), vol. 2023, no. 4, pp. 58–79, 2023, DOI `10.46586/tches.v2023.i4.58-79`.

---

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T01:57:50Z`
- **Strongest Prior Published Record Checked:** No published gate-level Boolean circuit, netlist or exact AND/AND-depth metric was found for any of the CROSS primitives (Exp509, Exp127, MulExp127, AddMod 7/127/509, MulMod 127/509). The closest prior work is: (1) Mengwi et al., ePrint 2026/2278, which masks the restriction-lift exponentiation by table lookup, share-serial conversion and chained ISW multiplications with O(d^3) cost for gadgets G3/G7 and gives no Boolean circuit; (2) the generic SecAddModp three-adder construction of Bronchain & Cassiers (TCHES 2022(4), ePrint 2022/158), which the README instantiates as 3k-2 AND at AD 2k-1, i.e. 7/19/25 AND for k=3/7/9; (3) Rosenbaum, ePrint 2026/3158, exact multiplicative complexity of addition modulo 2^n only, not comparable to prime moduli. The textbook end-around-carry adder for 2^k-1 also costs 2k-1 AND but outputs a non-canonical double zero, so it is not the same function.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/2278 (Mengwi, Mondal, Tchahou Tchendjeu, Fouotsa, Kundu, Masked CROSS; abstract and search snippets only, PDF fetch returned 403)
  - https://eprint.iacr.org/2022/158 and https://tches.iacr.org/index.php/TCHES/article/view/9831 (Bronchain & Cassiers, TCHES 2022(4), SecAddModp; metadata and snippets only, PDF fetch returned 403)
  - https://arxiv.org/pdf/2305.16596 (Automated Verification of Correctness for Masked Arithmetic Programs; snippet confirms sec_add_modp calls sec_add three times, two at width k+1)
  - https://eprint.iacr.org/2026/3158 (Rosenbaum, Exact multiplicative complexity of multi-operand addition and bit heaps; modulo 2^n only)
  - https://eprint.iacr.org/2024/1929.pdf (constant-time CROSS on Cortex-M4; no Boolean netlists)
  - https://eprint.iacr.org/2025/116 (Schupp & Sigl, side-channel attack on CROSS)
  - https://eprint.iacr.org/2025/1161 (AVX2-optimised CROSS; word-level, no gate netlists)
  - https://artifacts.iacr.org/tches/2026/a30 (Lightening CROSS artifact; software, no netlists)
<!-- VERIFYHASH_PRIOR_ART_END -->
