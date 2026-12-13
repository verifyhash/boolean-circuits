# Three New $\mathbb{F}_9$-Linear Hermitian Self-Orthogonal Codes Improving Open Ternary Quantum Stabilizer Bounds

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25160261.svg)](https://doi.org/10.5281/zenodo.25160261)

This release presents **three new explicit $\mathbb{F}_9$-linear Hermitian self-orthogonal codes** $C \subseteq C^{\perp_H}$ over $\mathbb{F}_9 = \mathbb{F}_3[i]/(i^2 + 1)$ — `[25, 10]_9` ($d^\perp = 8$), `[31, 11]_9` ($d^\perp = 8$), and `[42, 10]_9` ($d^\perp = 7$) — whose pure ternary (qutrit) quantum stabilizer corollaries `[[25, 5, 8]]_3`, `[[31, 9, 8]]_3`, and `[[42, 22, 7]]_3` strictly improve Markus Grassl's live online qutrit quantum code tables (`codetables.de`, table footer `Last change: 23.05.2024`, accessed 2026-12-13) and remain unimproved across all 2024–2026 literature checked below.

Together with one net-new lengthening corollary (`[[43, 22, >=7]]_3` from `[[42, 22, 7]]_3`), these three explicit codes raise **4 open entries** in the ternary quantum stabilizer code tables. Every code is provided in both compact quasi-twisted / bordered-row polynomial form and explicit $m \times n$ generator matrix form in [`codes/`](codes/) and [`codes/index.json`](codes/index.json), accompanied by explicit minimum-weight dual witnesses $v^* \in C^{\perp_H} \setminus C$, a zero-dependency Python verifier ([`verify_gf9_hso_codes.py`](verify_gf9_hso_codes.py)), a standalone zero-symmetry-assumption exact C++20 verifier ([`verify_dperp_exact.cpp`](verify_dperp_exact.cpp)), and an independent Magma CAS script ([`verify_magma.m`](verify_magma.m)).

## Mathematical Setting

Let $\mathbb{F}_9 = \mathbb{F}_3[i]/(i^2 + 1) = \{a + b i : a, b \in \mathbb{F}_3\}$ with Frobenius conjugation $\overline{a + b i} = (a + b i)^3 = a - b i$. Integer labels $0, 1, \dots, 8$ encode $a + 3b \leftrightarrow a + b i$ (`0=0, 1=1, 2=2, 3=i, 4=1+i, 5=2+i, 6=2i, 7=1+2i, 8=2+2i`). The Hermitian inner product on $\mathbb{F}_9^n$ is

$$\langle u, v \rangle_H = \sum_{j=0}^{n-1} u_j \bar{v}_j = \sum_{j=0}^{n-1} u_j v_j^3.$$

A linear $[n, m]_9$ code $C$ with full-rank generator matrix $G \in \mathbb{F}_9^{m \times n}$ is **Hermitian self-orthogonal** ($C \subseteq C^{\perp_H}$) if and only if $G G^\dagger = 0_{m \times m}$, where $(G^\dagger)_{j,r} = G_{r,j}^3$. By Ashikhmin–Knill (2001) and Ketkar–Klappenecker–Kumar–Sarvepalli (2006, Corollary 19), any $\mathbb{F}_9$-linear Hermitian self-orthogonal $[n, m]_9$ code $C$ with exact Hermitian dual minimum distance $d(C^{\perp_H}) = d^\perp$ yields a **pure** ternary quantum stabilizer code with parameters

$$[[n, n - 2m, d^\perp]]_3.$$

Because $C \subseteq C^{\perp_H}$, every nonzero codeword $c \in C$ belongs to $C^{\perp_H}$ and therefore satisfies $\operatorname{wt}(c) \ge d(C^{\perp_H}) = d^\perp$; exhibiting $v^* \in C^{\perp_H} \setminus C$ of weight $d^\perp$ together with an exact proof that no nonzero codeword of $C^{\perp_H}$ has weight $< d^\perp$ establishes both exactness $d(C^{\perp_H}) = d^\perp$ and unconditional purity $d(C) \ge d^\perp$.

## Summary of New Verified Records

All entries below are generated directly from [`codes/index.json`](codes/index.json) and verified independently by [`verify_gf9_hso_codes.py`](verify_gf9_hso_codes.py) and [`verify_dperp_exact.cpp`](verify_dperp_exact.cpp).

| Code ID | Primal HSO $C$ | Hermitian Dual $C^{\perp_H}$ | Pure Stabilizer Corollary | Live `codetables.de` Prior Bound | Gain |
|---|---|---|---|---|---|
| `hso_gf9_25_10_dperp8` | `[25, 10]_9` ($d \ge 8$) | `[25, 15, 8]_9` | `[[25, 5, 8]]_3` | `7–10` | `+1` |
| `hso_gf9_31_11_dperp8` | `[31, 11]_9` ($d \ge 8$) | `[31, 20, 8]_9` | `[[31, 9, 8]]_3` | `7–11` | `+1` |
| `hso_gf9_42_10_dperp7` | `[42, 10]_9` ($d \ge 7$) | `[42, 32, 7]_9` | `[[42, 22, 7]]_3` | `6–9` | `+1` |

### Prior-Art Cross-Check and Lengthening Corollary

- **Primary baseline:** Markus Grassl, *Bounds on the minimum distance of linear codes and quantum codes* (`https://codetables.de/QECC/`, local dimension $q = 3$ over $\mathbb{F}_9$, table footer `Last change: 23.05.2024`, accessed 2026-12-13).
- **2024–2026 literature cross-checks:** All primary codes and propagation corollaries were cross-checked against:
  - M. F. Ezerman, M. Grassl, S. Ling, F. Özbudak, and B. Özkaya, *Characterization of Nearly Self-Orthogonal Quasi-Twisted Codes and Related Quantum Codes*, IEEE Trans. Inf. Theory 71(1):499–517 (Jan. 2025; `arXiv:2405.15057`), integrated into the May 2024 `codetables.de` update.
  - *New Nonbinary Quantum Codes from Quasi-Twisted Codes with Scalar and Matrix Twists* (`arXiv:2412.13613`, Dec. 2024), whose ternary records occur at `(30, 3, 10)`, `(35, 13, 8)`, `(52, 8, 14)`, `(52, 27, 8)`, `(52, 31, 7)`, `(91, 61, 9)`, and `(91, 73, 6)` — disjoint from all entries here even under standard propagation.
  - *Construction of Self-Orthogonal Quasi-Cyclic Codes and Their Application to Quantum Error-Correcting Codes* (`arXiv:2507.17319`, Jul. 2025).
  - O. Campion, F. Hernando, and G. McGuire, *New Quantum Stabilizer Codes from generalized Monomial-Cartesian Codes constructed using two different generalized Reed-Solomon codes* (`arXiv:2512.16482`, Dec. 2025), which constructs ternary codes at length $n = 2046$.
  - Y. Li et al., *Generalized Extended Codes with Applications in Entanglement-Assisted Qubit and Qutrit Codes* (`arXiv:2607.02170`, Jul. 2026), which addresses entanglement-assisted codes ($c > 0$).
  - L. Lu, R. Yang, Y. Liu, Q. Fu, and G. Guo, *Hermitian Hulls of Cyclic Codes and Exact Dual Distances of Extended Linear Codes* (`arXiv:2607.12242`, Jul.–Oct. 2026), whose ternary improvements occur at `(80, 64, 6)`, `(81, 64, 6)`, `(92, 78, 5)`, and `(93, 78, 5)`.
- **Net-new lengthening corollary:** Applying stabilizer lengthening $[[n, k, d]]_3 \to [[n+1, k, \ge d]]_3$ to `[[42, 22, 7]]_3` yields `[[43, 22, >=7]]_3`, raising live `codetables.de` `(43, 22)` from `6–10` to `7–10` (`+1`).
- **No global-optimality claim:** All achieved distances strictly improve the best-known lower bounds while remaining below the published upper bounds in `codetables.de`.

## Explicit Code Specifications

### `hso_gf9_25_10_dperp8` — `[25, 10]_9` Hermitian Self-Orthogonal Code ($d(C^{\perp_H}) = 8$)

- **Structure:** 2-generator negacyclic quasi-twisted over GF(9) (l=5, m0=5, twist=2, border_rows=0, border_cols=0)
- **Hermitian self-orthogonality:** $G G^\dagger = 0_{10 \times 10}$, $\operatorname{rank}_{\mathbb{F}_9}(G) = 10$
- **Hermitian dual minimum distance:** $d(C^{\perp_H}) = 8$ (unconditionally pure: $C \subseteq C^{\perp_H} \implies d(C) \ge d(C^{\perp_H}) = 8$)
- **Pure ternary stabilizer corollary:** `[[25, 5, 8]]_3` (improves `codetables.de` lower bound `7` to `8`; upper bound `10`)
- **Explicit dual witness** $v^* \in C^{\perp_H} \setminus C$ (weight `8`): (3: `1`), (5: `2+i`), (8: `1+i`), (12: `1`), (15: `1`), (16: `1`), (20: `i`), (24: `2`)
- **Generator 1 block polynomials** ($\ell = 5$, $m_0 = 5$, twist $\lambda = 2$):
  - $a_{0,0}(x) = 1$
  - $a_{0,1}(x) = 1 + (2+2i)*x^2 + 2*x^3$
  - $a_{0,2}(x) = 1 + x + (2+2i)*x^2 + i*x^3 + 2*x^4$
  - $a_{0,3}(x) = 2 + (1+2i)*x + (1+i)*x^2 + (2+2i)*x^3 + (2+2i)*x^4$
  - $a_{0,4}(x) = (1+i)*x + (1+2i)*x^2 + (1+i)*x^3 + i*x^4$
- **Generator 2 block polynomials** ($\ell = 5$, $m_0 = 5$, twist $\lambda = 2$):
  - $a_{1,0}(x) = 0$
  - $a_{1,1}(x) = 1$
  - $a_{1,2}(x) = 2+i + i*x + (1+i)*x^2 + 2i*x^3 + (2+2i)*x^4$
  - $a_{1,3}(x) = 1 + (1+i)*x + (1+i)*x^2 + (1+i)*x^3 + (1+i)*x^4$
  - $a_{1,4}(x) = i + (2+i)*x + i*x^2 + 2*x^3 + i*x^4$
- **Generator matrix file:** [`codes/hso_gf9_25_10_dperp8.txt`](codes/hso_gf9_25_10_dperp8.txt)

### `hso_gf9_31_11_dperp8` — `[31, 11]_9` Hermitian Self-Orthogonal Code ($d(C^{\perp_H}) = 8$)

- **Structure:** 1-generator bordered-row quasi-cyclic over GF(9) (l=3, m0=10, twist=1, border_rows=1, border_cols=1)
- **Hermitian self-orthogonality:** $G G^\dagger = 0_{11 \times 11}$, $\operatorname{rank}_{\mathbb{F}_9}(G) = 11$
- **Hermitian dual minimum distance:** $d(C^{\perp_H}) = 8$ (unconditionally pure: $C \subseteq C^{\perp_H} \implies d(C) \ge d(C^{\perp_H}) = 8$)
- **Pure ternary stabilizer corollary:** `[[31, 9, 8]]_3` (improves `codetables.de` lower bound `7` to `8`; upper bound `11`)
- **Explicit dual witness** $v^* \in C^{\perp_H} \setminus C$ (weight `8`): (2: `1`), (4: `i`), (9: `2+2i`), (14: `1+i`), (15: `1`), (16: `2i`), (17: `2+i`), (19: `2+2i`)
- **Generator 1 block polynomials** ($\ell = 3$, $m_0 = 10$, twist $\lambda = 1$) | border cols: `[1]`:
  - $a_{0,0}(x) = 1$
  - $a_{0,1}(x) = 2 + (1+i)*x^2 + (1+2i)*x^3 + (2+2i)*x^4 + 2*x^5 + 2*x^6 + (2+i)*x^7 + 2i*x^9$
  - $a_{0,2}(x) = 1+i + 2*x + x^2 + (1+2i)*x^3 + x^5 + (2+i)*x^6 + (2+i)*x^7 + (2+i)*x^8$
- **Bordered row 10** (character $\zeta = 1$): block scalars `[i, 2, 1]`, border column scalars `[0]`
- **Generator matrix file:** [`codes/hso_gf9_31_11_dperp8.txt`](codes/hso_gf9_31_11_dperp8.txt)

### `hso_gf9_42_10_dperp7` — `[42, 10]_9` Hermitian Self-Orthogonal Code ($d(C^{\perp_H}) = 7$)

- **Structure:** 2-generator doubly-bordered quasi-cyclic over GF(9) (l=8, m0=5, twist=1, border_rows=0, border_cols=2)
- **Hermitian self-orthogonality:** $G G^\dagger = 0_{10 \times 10}$, $\operatorname{rank}_{\mathbb{F}_9}(G) = 10$
- **Hermitian dual minimum distance:** $d(C^{\perp_H}) = 7$ (unconditionally pure: $C \subseteq C^{\perp_H} \implies d(C) \ge d(C^{\perp_H}) = 7$)
- **Pure ternary stabilizer corollary:** `[[42, 22, 7]]_3` (improves `codetables.de` lower bound `6` to `7`; upper bound `9`)
- **Explicit dual witness** $v^* \in C^{\perp_H} \setminus C$ (weight `7`): (5: `1`), (6: `1`), (7: `1`), (8: `1`), (9: `1`), (40: `1`), (41: `1`)
- **Generator 1 block polynomials** ($\ell = 8$, $m_0 = 5$, twist $\lambda = 1$) | border cols: `[2, 2]`:
  - $a_{0,0}(x) = 1$
  - $a_{0,1}(x) = 2+i + x + (2+2i)*x^2 + (1+i)*x^3 + (2+2i)*x^4$
  - $a_{0,2}(x) = i + i*x^2 + (2+i)*x^3 + (2+i)*x^4$
  - $a_{0,3}(x) = 2+2i + (2+2i)*x + (1+2i)*x^2 + 2i*x^3 + x^4$
  - $a_{0,4}(x) = 1+2i + (1+i)*x + 2i*x^2 + (2+i)*x^4$
  - $a_{0,5}(x) = 1+i + (1+2i)*x + 2*x^3 + 2*x^4$
  - $a_{0,6}(x) = 1 + 2*x + (1+i)*x^2 + 2*x^3 + (2+2i)*x^4$
  - $a_{0,7}(x) = 2+2i + 2i*x + (1+2i)*x^2 + (2+i)*x^3 + x^4$
- **Generator 2 block polynomials** ($\ell = 8$, $m_0 = 5$, twist $\lambda = 1$) | border cols: `[1+i, 1+2i]`:
  - $a_{1,0}(x) = 0$
  - $a_{1,1}(x) = 1$
  - $a_{1,2}(x) = 2i + 2*x^2 + 2i*x^3 + (1+i)*x^4$
  - $a_{1,3}(x) = 2i + x + 2i*x^2 + (2+2i)*x^3 + (1+2i)*x^4$
  - $a_{1,4}(x) = x^2 + 2i*x^3 + (2+2i)*x^4$
  - $a_{1,5}(x) = 2i + (2+i)*x + 2*x^2 + (2+2i)*x^3 + 2i*x^4$
  - $a_{1,6}(x) = 1 + 2*x + x^2 + x^3 + 2i*x^4$
  - $a_{1,7}(x) = (2+i)*x + 2*x^2 + (1+i)*x^3 + 2i*x^4$
- **Generator matrix file:** [`codes/hso_gf9_42_10_dperp7.txt`](codes/hso_gf9_42_10_dperp7.txt)


## Independent Verification

1. **Zero-dependency Python verification** (algebraic reconstruction, full rank, $G G^\dagger = 0$, shift-isometry invariance, dual witness $v^* \in C^{\perp_H} \setminus C$, exact weight $\le 4$ exclusion, and single-entry mutation control):
   ```bash
   python3 verify_gf9_hso_codes.py
   ```
2. **Exact zero-symmetry-assumption C++20 dual-distance verification** (certifies no dual codeword of weight $< d^\perp$ for all three codes, independently finds a witness $v^* \in C^{\perp_H} \setminus C$ of weight $d^\perp$, and runs a truncated-code negative control):
   ```bash
   g++ -O3 -march=native -fopenmp -std=c++20 verify_dperp_exact.cpp -o verify_dperp_exact
   ./verify_dperp_exact
   ```
3. **Independent Magma CAS verification:**
   ```bash
   magma verify_magma.m
   ```

## References

1. M. Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, online database at `https://codetables.de/` (accessed 2026-12-13; qutrit table footer `Last change: 23.05.2024`).
2. A. Ashikhmin and E. Knill, *Nonbinary quantum stabilizer codes*, IEEE Trans. Inf. Theory 47(7):3065–3072, 2001.
3. A. Ketkar, A. Klappenecker, S. Kumar, and P. K. Sarvepalli, *Nonbinary stabilizer codes over finite fields*, IEEE Trans. Inf. Theory 52(11):4892–4914, 2006.
4. E. M. Rains, *Nonbinary quantum codes*, IEEE Trans. Inf. Theory 45(6):1827–1832, 1999.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T16:34:09Z`
- **Strongest Prior Published Record Checked:** Markus Grassl's codetables.de qutrit table, checked live 2026-12-13: [[25,5,7]]_3 (upper bound 10), [[31,9,7]]_3 (upper bound 11), [[42,22,6]]_3 (upper bound 9) and [[43,22,6]]_3 (upper bound 10). All four are stored-generator-matrix codes from 2008. The nearest recent literature is Li et al., IEICE Trans. Fundamentals E108-A(2), 2025 (ternary codes from Hermitian self-orthogonal 1-generator QT codes). Its Table 2 lists [[30,8,8]], [[40,20,7]], [[42,26,5]], [[46,22,8]], [[52,28,7]] and similar codes. None of these ties or beats (25,5,8), (31,9,8), (42,22,7) or (43,22,7), either directly or through the standard propagation rules. The other papers listed (2405.15057, 2412.13613, 2312.12288) work at other parameter points and do not reach these.
- **Live External Sources Checked:**
  - https://codetables.de/QECC.php?q=9&n=25&k=5 (live: lower 7, upper 10)
  - https://codetables.de/QECC.php?q=9&n=31&k=9 (live: lower 7, upper 11)
  - https://codetables.de/QECC.php?q=9&n=42&k=22 (live: lower 6, upper 9)
  - https://codetables.de/QECC.php?q=9&n=43&k=22 (live: lower 6, upper 10)
  - https://codetables.de/QECC/Tables_color.php?q=9&n0=1&n1=100&k0=0&k1=100 (footer Last change: 23.05.2024)
  - https://www.jstage.jst.go.jp/article/transfun/E108.A/2/E108.A_2024EAP1055/_article/-char/en (Z. Li, R. Li, C. Guan, L. Lu, H. Song, Q. Fu, Ternary Quantum Codes Constructed from a Class of Quasi-Twisted Codes, IEICE Trans. Fundamentals E108-A(2):117-122, 2025; Table 2 OCR-checked)
  - https://arxiv.org/abs/2405.15057 (Ezerman-Grassl-Ling-Ozbudak-Ozkaya, nearly self-orthogonal QT codes)
  - https://arxiv.org/pdf/2412.13613 (New nonbinary quantum codes from QT codes with scalar and matrix twists)
<!-- VERIFYHASH_PRIOR_ART_END -->
