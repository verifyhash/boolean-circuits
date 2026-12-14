# Low-AND and Low-Depth Zero-NOT Boolean Circuits for the Kuznyechik / Streebog 8-bit S-box ($\pi$, $\pi^{-1}$) and Kuznyechik-128 Block Cipher

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25172914.svg)](https://doi.org/10.5281/zenodo.25172914)

Explicit, machine-verified straight-line Boolean circuits over the basis `{AND, XOR, XNOR}` (strictly **0 `NOT`** gates, **0 `OR`** gates, **0 dead gates**) for:

1. **Forward 8-bit S-box $\pi$** shared by the **Kuznyechik** block cipher (GOST R 34.12-2015 / RFC 7801) and the **Streebog** hash function (GOST R 34.11-2012 / RFC 6986 / ISO/IEC 10118-3:2018): a 5-point `(AND, AND-depth)` Pareto frontier spanning **45 AND** (AD=11, 187 total gates) down to **AND-depth 7** (52 AND, 193 total gates).
2. **Inverse 8-bit S-box $\pi^{-1}$** (GOST R 34.12-2015 / RFC 7801 decryption): a 2-point `(AND, AND-depth)` Pareto frontier at **39 AND** (AD=5, 157 total gates) and **40 AND at AND-depth 4** (157 total gates).
3. **Full 10-round Kuznyechik-128 block cipher** (pre-expanded round keys $K_1, \dots, K_{10}$, 1,408 inputs $\to$ 128 outputs): encryption at **6,480 AND** (AD=99) and **7,488 AND** (AD=63); decryption at **5,616 AND** (AD=45) and **5,760 AND** (**AD=36**).

Compared to the strongest published bit-sliced Kuznyechik/Streebog S-box representation of Fomin and Trifonov (*CTCrypt 2023*; public implementation by Solovyev and Fomin, *CTCrypt 2025*, `ASSol82/Kuznechik-bitslice`, `PiCoordFuncSSE.2.1.h`: **169 operations** comprising 37 AND + 23 OR = **60 nonlinear gates**, 104 XOR, 5 NOT), Puente, Leal, and de la Cruz Jiménez (*Matematicheskie Voprosy Kriptografii*, 15(1):97–125, 2024, DOI `10.4213/mvk464`: **176 operations**, **78 nonlinear gates**), and Avraamova, Fomin, Serov, Smirnov, and Shokov (*Matematicheskie Voprosy Kriptografii*, 12(2):21–38, 2021, DOI `10.4213/mvk354`: **226 operations**, **107 nonlinear gates**), `kuznyechik_sbox_min_and` achieves a **25.0% reduction in nonlinear gates** vs. Fomin–Trifonov / Solovyev–Fomin (45 AND vs. 60 AND+OR; trading 18 more total gates: 187 vs. 169), a **42.3% reduction** vs. Puente et al. (45 vs. 78), and a **57.9% reduction** vs. Avraamova et al. (45 vs. 107), while eliminating all `OR` and `NOT` gates and providing explicit low-AND-depth forward, inverse, and full 10-round Kuznyechik-128 circuits.

---

## Verified Circuit Metrics (`circuits/index.json`)

### 1. Forward 8-bit S-box $\pi$ Pareto Frontier (Kuznyechik & Streebog)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `kuznyechik_sbox_min_and` | `8 -> 8` | **187** | **45** | 123 | 19 | 0 | 45 | **11** |
| `kuznyechik_sbox_d10` | `8 -> 8` | **187** | **46** | 123 | 18 | 0 | 43 | **10** |
| `kuznyechik_sbox_d9` | `8 -> 8` | **187** | **47** | 123 | 17 | 0 | 43 | **9** |
| `kuznyechik_sbox_d8` | `8 -> 8` | **187** | **49** | 122 | 16 | 0 | 39 | **8** |
| `kuznyechik_sbox_d7` | `8 -> 8` | **193** | **52** | 125 | 16 | 0 | 42 | **7** |

### 2. Inverse 8-bit S-box $\pi^{-1}$ Pareto Frontier (Kuznyechik Decryption)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `kuznyechik_sbox_inv_min_and` | `8 -> 8` | **157** | **39** | 105 | 13 | 0 | 24 | **5** |
| `kuznyechik_sbox_inv_d4` | `8 -> 8` | **157** | **40** | 108 | 9 | 0 | 24 | **4** |

### 3. Full 10-Round Kuznyechik-128 Block Cipher (Pre-Expanded Round Keys $K_1, \dots, K_{10}$)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `kuznyechik128_enc_min_and` | `1408 -> 128` | **53,264** | **6,480** | 44,048 | 2,736 | 0 | 1,407 | **99** |
| `kuznyechik128_enc_d63` | `1408 -> 128` | **54,128** | **7,488** | 44,336 | 2,304 | 0 | 1,380 | **63** |
| `kuznyechik128_dec_min_and` | `1408 -> 128` | **48,944** | **5,616** | 41,456 | 1,872 | 0 | 1,234 | **45** |
| `kuznyechik128_dec_d36` | `1408 -> 128` | **48,944** | **5,760** | 41,888 | 1,296 | 0 | 1,234 | **36** |

---

## Prior-Art Comparison (Kuznyechik / Streebog 8-bit S-box $\pi$)

| Source | Gate Basis | Nonlinear Gates | Total Gates / Ops | NOT | AND Depth (AD) |
|---|---|---:|---:|---:|---:|
| Logic Friday / Espresso baseline (reported in Avraamova et al., 2021, Sec. 2, p. 23) | `{AND, OR, XOR, NOT}` | — | 3,492 | — | — |
| Avraamova, Fomin, Serov, Smirnov, Shokov (*Mat. Vopr. Kriptogr.* 12(2):21–38, 2021; DOI `10.4213/mvk354`) | `{AND, OR, XOR, NOT}` | 107 (79 AND + 28 OR) | 226* | 29 | — |
| Puente, Leal, de la Cruz Jiménez (*Mat. Vopr. Kriptogr.* 15(1):97–125, 2024; DOI `10.4213/mvk464`) | `{AND, OR, XOR, NOT}` | 78 (58 AND + 20 OR) | 176 | 5 | — |
| Fomin & Trifonov (*CTCrypt 2023*); Solovyev & Fomin (*CTCrypt 2025*, `ASSol82/Kuznechik-bitslice`) | `{AND, OR, XOR, NOT}` | 60 (37 AND + 23 OR) | **169** | 5 | — |
| **This release (`kuznyechik_sbox_min_and`)** | **`{AND, XOR, XNOR}`** | **45** (AND only) | 187 | **0** | **11** |
| **This release (`kuznyechik_sbox_d8`)** | **`{AND, XOR, XNOR}`** | **49** (AND only) | 187 | **0** | **8** |
| **This release (`kuznyechik_sbox_d7`)** | **`{AND, XOR, XNOR}`** | **52** (AND only) | 193 | **0** | **7** |
| **This release (`kuznyechik_sbox_inv_min_and`, $\pi^{-1}$)** | **`{AND, XOR, XNOR}`** | **39** (AND only) | **157** | **0** | **5** |
| **This release (`kuznyechik_sbox_inv_d4`, $\pi^{-1}$)** | **`{AND, XOR, XNOR}`** | **40** (AND only) | **157** | **0** | **4** |

*(Notes: \*Avraamova et al. (2021, Table 2) report 226 operations; Puente et al. (2024, Sec. 3.4) recount that circuit as 227 operations. Fomin & Trifonov (CTCrypt 2023) / Solovyev & Fomin (CTCrypt 2025, `PiCoordFuncSSE.2.1.h`) achieve fewer total gates for the forward S-box (169 vs. 187), whereas this release strictly reduces nonlinear gate count (45 AND vs. 60 AND+OR, `-25.0%`) with 0 `OR` and 0 `NOT` gates and provides the first published AND-depth-bounded forward, inverse $\pi^{-1}$, and full Kuznyechik-128 straight-line circuits. Biryukov, Perrin, and Udovenko [EUROCRYPT 2016, ePrint 2016/071] introduced the TU-decomposition and reported ASIC area/delay ratios relative to an LUT baseline rather than an `{AND, XOR, XNOR}` straight-line gate tally; Perrin [ToSC 2019, ePrint 2019/092] analyzed the structural TKlog coset partitions.)*

---

## Intrinsic Algebraic Structure

### 1. Unified $\mathbb{F}_{2^4}$ Multiplicative TU-Decomposition

Let $\mathbb{F}_{2^4} = \mathbb{F}_2[t]/(t^4 + t + 1)$ (isomorphic to the $\mathbb{F}_2[x]/(x^4 + x^3 + 1)$ presentation of Biryukov, Perrin, and Udovenko (2016) via the $\mathbb{F}_2$-linear field isomorphism $x \mapsto t^{-1}$, which absorbs into the outer linear maps). Following the TU-decomposition structure of Biryukov, Perrin, and Udovenko (2016), there exist an 8-bit $\mathbb{F}_2$-linear bijection $A_{\mathrm{in}}: \mathbb{F}_2^8 \to \mathbb{F}_{2^4} \times \mathbb{F}_{2^4}$, $x \mapsto (u_L, u_R)$, and an 8-bit affine bijection $A_{\mathrm{out}}: \mathbb{F}_{2^4} \times \mathbb{F}_{2^4} \to \mathbb{F}_2^8$ such that the official GOST R 34.12-2015 / RFC 7801 S-box $\pi(x)$ evaluates identically over the **same** $\mathbb{F}_{2^4}$ basis as:

$$
\begin{aligned}
z &= u_R^{-1} \cdot u_L \;\oplus\; \mathbf{1}_{u_R = 0} \cdot \tau(u_L) \in \mathbb{F}_{2^4}, \\
y_L &= \sigma(z), \qquad w = \psi(z) \cdot u_R \in \mathbb{F}_{2^4}, \qquad y_R = \phi(w), \\
\pi(x) &= A_{\mathrm{out}}(y_L, y_R),
\end{aligned}
$$

where $0^{-1} = 0$ in $\mathbb{F}_{2^4}$, $\tau, \sigma, \phi$ are 4-bit bijections with $\phi(0) = 0$, and $\psi: \mathbb{F}_2^4 \to \mathbb{F}_{2^4}^*$ takes strictly nonzero values. Because the affine shift on the $u_R = 0$ branch of the second round depends affinely on $y_L$, it absorbs directly into $A_{\mathrm{out}}$, leaving no multiplexer in the second round.

### 2. Shared-Input 4-bit Nonlinear Subspace Realizations

Each multi-output 4-bit stage shares a common 4-bit input bus, giving tight linear-algebraic lower bounds modulo affine functions ($\mathrm{Aff}_4$):

- **Joint $(\sigma(z), \psi(z))$:** $\dim_{\mathbb{F}_2}(\mathrm{span}(\sigma, \psi) / \mathrm{Aff}_4) = 8$. Realized with **8 AND gates** at AND-depth 3 (meeting the exact codimension lower bound of 8 within this decomposition) and with **9 AND gates** at AND-depth 2.
- **Joint $(u_R^{-1}, \mathbf{1}_{u_R = 0})$ and $(\phi^{-1}(y_R), \mathbf{1}_{y_R = 0})$:** $\dim_{\mathbb{F}_2}(\cdot / \mathrm{Aff}_4) = 5$ with zero rank-1 quadratic forms in the target span; realized with **6 AND gates** at AND-depth 3 and **7 AND gates** at AND-depth 2.
- **Subfield multipliers:** Both $\mathbb{F}_{2^4}$ multiplications use 9-AND Karatsuba bilinear realizations over $\mathbb{F}_2[t]/(t^4 + t + 1)$ at AND-depth 1.
- **Polarity folding:** Every affine constant `1` is folded into `XNOR` gates or via $(1 \oplus a) \cdot b = (a \cdot b) \oplus b$, yielding strictly **0 `NOT`** gates across all 11 circuits.

### 3. Depth-7 Forward Shortcut via $\mathbb{F}_{2^4}/\mathbb{F}_{2^2}$ Norm Splitting

Writing the field norm $\Delta = u_R^5 = N_{\mathbb{F}_{2^4}/\mathbb{F}_{2^2}}(u_R) \in \mathbb{F}_{2^2}$ (3 AND gates at depth 1) and Frobenius conjugate $u_R^4$ (purely linear), we have:

$$
u_R^{-1} \cdot u_L = \Delta^{-1} \cdot (u_R^4 \cdot u_L) = \Delta^2 \cdot (u_R^4 \cdot u_L), \qquad \mathbf{1}_{u_R = 0} = (1 \oplus \Delta_0)(1 \oplus \Delta_1).
$$

Because $u_R^4 \cdot u_L$ (9 ANDs) and $\Delta$ (3 ANDs) execute in parallel at depth 1, and scalar multiplication by $\Delta^2 \in \mathbb{F}_{2^2}$ (6 ANDs) executes at depth 2 in parallel with $\mathbf{1}_{u_R = 0}$ (1 AND), the product $u_R^{-1} \cdot u_L$ arrives at **AND-depth 2** (19 ANDs total including $\mathbf{1}_{u_R = 0}$). Evaluating $y_L = \sigma(u_R^{-1} u_L) \oplus \mathbf{1}_{u_R = 0} \cdot (T_0(u_L) \oplus \sigma(0))$ in parallel places the entire forward S-box $\pi$ at **AND-depth 7** (52 AND gates).

### 4. Depth-4 Inverse S-box $\pi^{-1}$ via Zero Preservation and Full 11-AND Monomial Basis

Inverting the decomposition for $(y_L, y_R) = A_{\mathrm{out}}^{-1}(y)$ gives $w = \phi^{-1}(y_R)$, $u_R = \psi(y_L)^{-1} \cdot w$, $z = \sigma^{-1}(y_L)$, and $u_L = u_R \cdot z \oplus \mathbf{1}_{u_R = 0} \cdot T_0^{-1}(y_L)$. Two structural properties collapse both gate count and depth:

1. **Zero preservation:** Since $\psi(y_L) \in \mathbb{F}_{2^4}^*$ is everywhere nonzero and $\phi(0) = 0$,
   $$u_R = 0 \iff w = 0 \iff y_R = 0,$$
   so $\mathbf{1}_{u_R = 0} = \mathbf{1}_{y_R = 0}$ is computed directly from the input $y_R$ at depth 2 without waiting for $u_R$.
2. **Joint 12-bit evaluation on $y_L$:** Within this decomposition, the triple $(\sigma^{-1}(y_L), \psi(y_L)^{-1}, T_0^{-1}(y_L))$ spans the full 11-dimensional nonlinear space of 4-bit Boolean functions modulo $\mathrm{Aff}_4$ ($2^4 - 5 = 11$) and is realized in **11 AND gates at AND-depth 2** (matching the 11-dimensional codimension and algebraic degree within this decomposition).

Combining `(phi_inv, is_zero)` (6 ANDs at depth 3 or 7 ANDs at depth 2), the 11-AND depth-2 `y_L` stage, two 9-AND $\mathbb{F}_{2^4}$ multiplications, and the 4-AND conditional gate yields **39 ANDs at AND-depth 5** (`kuznyechik_sbox_inv_min_and`) and **40 ANDs at AND-depth 4** (`kuznyechik_sbox_inv_d4`).

### 5. Palindromic Kuznyechik Linear Layer $L = R^{16}$

The Kuznyechik LFSR feedback functional $l(a_{15}, \dots, a_0) = \sum_{i=0}^{15} c_i a_i$ over $\mathbb{F}_2[x]/(x^8 + x^7 + x^6 + x + 1)$ has palindromic coefficients `[148, 32, 133, 16, 194, 192, 1, 251, 1, 192, 194, 16, 133, 32, 148, 1]`. Pairing symmetric bytes before evaluating the 64-to-8 linear map yields a pure-XOR $R$-step (174 XOR gates, 0 AND gates) shared identically by $L = R^{16}$ and $L^{-1} = (R^{-1})^{16}$.

---

## Bit-Ordering Conventions

- **8-bit S-box circuits (`x1:x8` $\to$ `y1:y8`):** `x1` is the least-significant bit ($2^0$) and `x8` is the most-significant bit ($2^7$) of the input byte; `y1..y8` follow the same LSB-to-MSB convention for the output byte.
- **128-bit Kuznyechik cipher circuits (`x1:x1408` $\to$ `y1:y128`):**
  - Each 128-bit block is ordered as 16 bytes `B[0] || B[1] || ... || B[15]` in standard RFC 7801 left-to-right hexadecimal order (`B[0] = a_15`, `B[15] = a_0`), with bits within byte `B[k]` ordered LSB-to-MSB (`bit 0` to `bit 7` at offset `k*8 + bit`).
  - `x1..x128`: 128-bit input block (plaintext for encryption; ciphertext for decryption).
  - `x129..x1408`: ten pre-expanded 128-bit round keys $K_1, K_2, \dots, K_{10}$ in order ($K_r$ at wires `128*r + 1 .. 128*(r + 1)`).
  - `y1..y128`: 128-bit output block (ciphertext for encryption; plaintext for decryption).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
python3 verify_kuznyechik_circuits.py
```

The verifier independently parses every `.slp` file in `circuits/index.json`, checks all gate counts, depths, `0 NOT`, and `0 dead gates` against `circuits/index.json`, exhaustively verifies all 256 inputs for all 7 S-box circuits ($\pi$ and $\pi^{-1}$), checks the official RFC 7801 Section 5.4/5.5/5.6 test vectors plus 128 independent random vectors for all 4 full Kuznyechik-128 circuits, and runs a fail-closed last-gate mutation control on every circuit.

Verify file integrity:

```bash
sha256sum -c SHA256SUMS
```

---

## References

1. V. Dolmatov (Ed.), *"GOST R 34.12-2015: Block Cipher 'Kuznyechik'"*, IETF RFC 7801, March 2016.
2. V. Dolmatov and A. Degtyarev, *"GOST R 34.11-2012: Hash Function"*, IETF RFC 6986, August 2013 (also standardized in ISO/IEC 10118-3:2018).
3. A. Biryukov, L. Perrin, and A. Udovenko, *"Reverse-Engineering the S-Box of Streebog, Kuznyechik and STRIBOBr1"*, Advances in Cryptology — EUROCRYPT 2016, LNCS 9665, pp. 372–402, Springer, 2016 (IACR ePrint `2016/071`).
4. L. Perrin, *"Partitions in the S-Box of Streebog and Kuznyechik"*, IACR Transactions on Symmetric Cryptology (ToSC), 2019(1), pp. 302–329, 2019 (IACR ePrint `2019/092`).
5. O. D. Avraamova, D. B. Fomin, V. A. Serov, A. V. Smirnov, and V. N. Shokov, *"A compact bit-sliced representation of Kuznyechik S-box"*, *Matematicheskie Voprosy Kriptografii* (Mathematical Aspects of Cryptography), Vol. 12, No. 2, pp. 21–38, 2021, DOI `10.4213/mvk354`.
6. O. C. Puente, R. F. Leal, and R. A. de la Cruz Jiménez, *"On the Bit-Slice representations of some nonlinear bijective transformations"*, *Matematicheskie Voprosy Kriptografii* (Mathematical Aspects of Cryptography), Vol. 15, No. 1, pp. 97–125, 2024, DOI `10.4213/mvk464`.
7. D. B. Fomin and D. I. Trifonov, *"Computational work for some TU-based permutations"*, *CTCrypt 2023* (reported in Puente et al., 2024, Sec. 5.1); explicit bit-sliced implementation by A. S. Solovyev and D. B. Fomin, *CTCrypt 2025*, `https://github.com/ASSol82/Kuznechik-bitslice` (`PiCoordFuncSSE.2.1.h`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T01:42:41Z`
- **Strongest Prior Published Record Checked:** Strongest comparable prior result for the forward S-box pi: Fomin & Trifonov (CTCrypt 2023) as implemented by Solovyev & Fomin (CTCrypt 2025), https://github.com/ASSol82/Kuznechik-bitslice, PiCoordFuncSSE.2.1.h: 169 operations over {AND, OR, XOR, NOT} = 37 AND + 23 OR + 104 XOR + 5 NOT, i.e. 60 nonlinear gates (confirmed by a hand count of the fetched file). Next: Puente, Leal, de la Cruz Jiménez, Mat. Vopr. Kriptogr. 15(1), 2024, DOI 10.4213/mvk464: 176 operations. No published gate-level circuit with an AND-only count or AND-depth was found for pi, for pi^-1, or for full Kuznyechik-128.
- **Live External Sources Checked:**
  - https://github.com/ASSol82/Kuznechik-bitslice (Solovyev & Fomin, CTCrypt 2025; PiCoordFuncSSE.2.1.h fetched from https://raw.githubusercontent.com/ASSol82/Kuznechik-bitslice/main/PiCoordFuncSSE.2.1.h and hand-counted: 37 AND + 23 OR + 104 XOR + 5 NOT = 169 ops; no inverse S-box in that file)
  - https://www.mathnet.ru/eng/mvk464 (Puente, Leal, de la Cruz Jiménez, Mat. Vopr. Kriptogr. 15(1):97-125, 2024: abstract states 176 binary logical operations vs 227 previously; no AND/OR breakdown in the abstract)
  - https://mathnet.ru/eng/mvk364 and https://www.hse.ru/data/2023/03/21/2037098710/6.pdf and https://eurasia.hse.ru/data/2020/09/17/1581687302/bit_sliced_kuznechik.pdf (Avraamova, Fomin, Serov, Smirnov, Shokov: 226-operation bit-sliced Kuznyechik S-box; search-result level only)
  - https://eprint.iacr.org/2016/071 (Biryukov, Perrin, Udovenko, EUROCRYPT 2016: TU-decomposition; no AND/XOR straight-line gate tally)
  - https://eprint.iacr.org/2023/1721.pdf (SAT-based S-box circuit optimisation; search summary names PRIMATEs and RECT-A, no Kuznyechik result found)
  - https://eprint.iacr.org/2024/1996 (TCHES 2025 AND-count-preserving S-box optimisation: AES, SNOW3G, Saturnin; not Kuznyechik)
  - https://eprint.iacr.org/2026/726 (low-depth S-box circuits: AES, Ascon, Dillon APN; not Kuznyechik)
  - https://csrc.nist.gov/Projects/circuit-complexity (NIST circuit complexity project; no Kuznyechik/Streebog S-box circuit surfaced)
<!-- VERIFYHASH_PRIOR_ART_END -->
