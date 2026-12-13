# New Record Quinary Quantum Stabilizer Codes `[[n, k, d]]_5` from Explicit `GF(25)`-Linear Hermitian Self-Orthogonal Codes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25160482.svg)](https://doi.org/10.5281/zenodo.25160482)

This release presents **9 explicit $\mathbb{F}_{25}$-linear Hermitian self-orthogonal (HSO) quasi-cyclic and quasi-negacyclic codes** yielding **9 pure quinary ($q = 5$) quantum stabilizer codes** $[[n, k, d]]_5$, together with **6 single-step propagation corollaries**, strictly improving **15 open lower bounds** in Markus Grassl's live quantum code tables (`codetables.de`, $q = 5$, audited 2026-12-13) and remaining strictly outside all quinary records reported in 2024–2026 literature.

---

## 1. Main Results

### 1.1 Direct Explicit Pure Quinary Quantum Stabilizer Codes (9 Records)

Every generator matrix $G \in \mathbb{F}_{25}^{r \times n}$ in `codes/` satisfies $\operatorname{rank}_{\mathbb{F}_{25}}(G) = r$, exact Hermitian self-orthogonality $G G^\dagger = 0$, and exact Hermitian dual minimum distance $d^\perp = d(C^{\perp_H})$. By the Hermitian quantum stabilizer construction (Ashikhmin–Knill 2001; Ketkar–Klappenecker–Kumar–Sarvepalli 2006, Theorem 15), each $[n, r]_{25}$ HSO code yields a **pure** $[[n, n - 2r, d^\perp]]_5$ quantum stabilizer code.

| Code ID | Quantum Code $[[n, k, d]]_5$ | Classical HSO Code | Algebraic Structure | Live `codetables.de` ($q=5$) | Certified $d^\perp$ ($\Delta$) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `q5_18_4_d7` | `[[18, 4, 7]]_5` | `[18, 7]_25` | QNC (m=6, ell=3, lam=-1) | `6–8` | **`7`** (`+1`) |
| `q5_21_9_d6` | `[[21, 9, 6]]_5` | `[21, 6]_25` | QNC (m=7, ell=3, lam=-1) | `5–7` | **`6`** (`+1`) |
| `q5_21_7_d7` | `[[21, 7, 7]]_5` | `[21, 7]_25` | QNC (m=7, ell=3, lam=-1) | `6–8` | **`7`** (`+1`) |
| `q5_24_12_d6` | `[[24, 12, 6]]_5` | `[24, 6]_25` | QNC (m=12, ell=2, lam=-1) | `5–7` | **`6`** (`+1`) |
| `q5_27_11_d7` | `[[27, 11, 7]]_5` | `[27, 8]_25` | QC (m=9, ell=3) | `6–9` | **`7`** (`+1`) |
| `q5_30_14_d7` | `[[30, 14, 7]]_5` | `[30, 8]_25` | QNC (m=6, ell=5, lam=-1) | `6–9` | **`7`** (`+1`) |
| `q5_32_16_d7` | `[[32, 16, 7]]_5` | `[32, 8]_25` | QC (m=8, ell=4) | `6–9` | **`7`** (`+1`) |
| `q5_70_50_d7` | `[[70, 50, 7]]_5` | `[70, 10]_25` | QNC (m=14, ell=5, lam=-1) | `6–10` | **`7`** (`+1`) |
| `q5_72_52_d7` | `[[72, 52, 7]]_5` | `[72, 10]_25` | QC (m=24, ell=3) | `6–10` | **`7`** (`+1`) |

### 1.2 Immediate Single-Step Propagation Corollaries (6 Additional Open Entries)

By the standard quantum stabilizer propagation rules (Ketkar et al. 2006, Theorem 6; Rains 1999) — lengthening $[[n, k, d]]_5 \to [[n+1, k, \ge d]]_5$ for $k \ge 1$ and subcode dimension reduction $[[n, k, d]]_5 \to [[n, k-1, \ge d]]_5$ for $k \ge 1$ — the 9 explicit codes immediately raise 6 additional open entries in `codetables.de` ($q = 5$):

| Corollary Code | Parent Code | Propagation Rule | Live `codetables.de` ($q=5$) | Certified Lower Bound ($\Delta$) |
| :---: | :--- | :--- | :---: | :---: |
| `[[19, 4, >=7]]_5` | `q5_18_4_d7` | Lengthening (Theorem 6(b), Ketkar et al. 2006) | `6–8` | **`>=7`** (`+1`) |
| `[[21, 6, >=7]]_5` | `q5_21_7_d7` | Subcode (Theorem 6(a), Ketkar et al. 2006) | `6–8` | **`>=7`** (`+1`) |
| `[[22, 7, >=7]]_5` | `q5_21_7_d7` | Lengthening (Theorem 6(b), Ketkar et al. 2006) | `6–8` | **`>=7`** (`+1`) |
| `[[25, 12, >=6]]_5` | `q5_24_12_d6` | Lengthening (Theorem 6(b), Ketkar et al. 2006) | `5–7` | **`>=6`** (`+1`) |
| `[[70, 49, >=7]]_5` | `q5_70_50_d7` | Subcode (Theorem 6(a), Ketkar et al. 2006) | `6–11` | **`>=7`** (`+1`) |
| `[[73, 52, >=7]]_5` | `q5_72_52_d7` | Lengthening (Theorem 6(b), Ketkar et al. 2006) | `6–11` | **`>=7`** (`+1`) |

---

## 2. Field Convention and Algebraic Structure

- **Finite Field $\mathbb{F}_{25}$:** Defined as $\mathbb{F}_{25} = \mathbb{F}_5[\omega] / (\omega^2 + 4\omega + 2)$ (equivalently $\omega^2 = \omega + 3$ over $\mathbb{F}_5$, where $\omega$ is a primitive element of order $24$).
- **Integer Encoding:** Each entry $v \in \{0, 1, \dots, 24\}$ in `codes/*.json` encodes the element $a_0 + a_1 \omega \in \mathbb{F}_{25}$ via $v = a_0 + 5 a_1$ with $a_0, a_1 \in \{0, 1, 2, 3, 4\}$.
- **Hermitian Inner Product:** Frobenius conjugation is $\bar{a} = a^5$ (fixing $\mathbb{F}_5$ and mapping $\omega \mapsto 1 - \omega = 1 + 4\omega$). The Hermitian inner product on $\mathbb{F}_{25}^n$ is $\langle u, v \rangle_H = \sum_{j=0}^{n-1} u_j v_j^5$, and $G^\dagger = (G^{(5)})^T$.
- **Quasi-Cyclic / Quasi-Negacyclic Structure:** Each code has block length $n = \ell m$ and is invariant under the $\lambda$-quasi-twisted block shift $T_\lambda$ acting simultaneously on $\ell$ blocks of length $m$ with unitary twist $\lambda \in \{1, 4\}$ ($\lambda^6 = 1$, where $4 = -1$ in $\mathbb{F}_5$):
  - **Quasi-cyclic ($\lambda = 1$):** `q5_27_11_d7` ($m=9, \ell=3$), `q5_32_16_d7` ($m=8, \ell=4$), `q5_72_52_d7` ($m=24, \ell=3$).
  - **Quasi-negacyclic ($\lambda = -1$):** `q5_18_4_d7` ($m=6, \ell=3$), `q5_21_9_d6` ($m=7, \ell=3$), `q5_21_7_d7` ($m=7, \ell=3$), `q5_24_12_d6` ($m=12, \ell=2$), `q5_30_14_d7` ($m=6, \ell=5$), `q5_70_50_d7` ($m=14, \ell=5$).

---

## 3. Prior-Art Audit (Audited 2026-12-13)

All 15 improved entries were checked individually on **2026-12-13** against:
1. **Markus Grassl's live `codetables.de` quantum code database** (`https://codetables.de/QECC/Tables_color.php?q=25&n0=1&n1=100&k0=0&k1=100`, table footer `Last change: 23.05.2024`, and all 15 individual `QECC.php?q=25&n=N&k=K` detail pages, footer `Last change: 10.06.2024`; machine-readable log in `PRIOR_ART_PROOF.json`).
2. **M. F. Ezerman, M. Grassl, S. Ling, F. Özbudak, and B. Özkaya**, *Characterization of Nearly Self-Orthogonal Quasi-Twisted Codes and Related Quantum Codes*, arXiv:2405.15057v2 (2024) / *IEEE Trans. Inform. Theory* (2025) — all 81 reported quinary parameters and their standard propagations audited (zero overlap).
3. **T. Bag, H. Q. Dinh, and D. Panario**, *New Nonbinary Quantum Codes from Quasi-Twisted Codes with Scalar and Matrix Twists*, arXiv:2412.13613v3 (submitted 2024-12-18, revised 2026-11-20) — all 91 reported quinary parameters and their standard propagations audited (zero overlap).

---

## 4. Independent Verification

Three independent verifiers are included in this release (none relying on external libraries):

1. **Pure Python 3 algebraic & low-weight verifier (`< 1s`):**
   ```bash
   python3 verify_gf25_hso_codes.py
   ```
   Independently verifies all $\mathbb{F}_{25}$ field axioms, exact dimensions, full rank $\operatorname{rank}_{\mathbb{F}_{25}}(G) = r$, exact Hermitian self-orthogonality $G G^\dagger = 0$, exact $\lambda$-quasi-twisted shift invariance, zero-symmetry $d^\perp \ge 5$ on all 9 codes, and 3 fail-closed negative mutation controls.

2. **Zero-symmetry exact C++20 dual-distance verifier (`~7s`):**
   ```bash
   g++ -O3 -std=c++20 -o verify_dperp_exact verify_dperp_exact.cpp
   ./verify_dperp_exact
   ```
   Independently verifies full rank, $G G^\dagger = 0$, and **exact** $d^\perp = d$ across **all** unordered column subsets of $H = G^{(5)}$ with **zero** automorphism or symmetry assumptions (both proving no linear dependence of weight $< d$ and witnessing a linear dependence of weight $d$), plus 2 fail-closed negative mutation controls.

3. **Magma verification script:**
   ```bash
   magma verify_magma.m
   ```
   Independently constructs every code in Magma's native `GF(5^2)` and asserts `Dimension(C) eq r`, `C subset HermitianDual(C)`, and `MinimumDistance(HermitianDual(C)) eq d`.

4. **File integrity:**
   ```bash
   sha256sum -c SHA256SUMS
   ```

---

## 5. References

- A. Ashikhmin and E. Knill, *Nonbinary quantum stabilizer codes*, IEEE Trans. Inform. Theory **47**(7) (2001), 3065–3072.
- E. M. Rains, *Nonbinary quantum codes*, IEEE Trans. Inform. Theory **45**(6) (1999), 1827–1832.
- A. Ketkar, A. Klappenecker, S. Kumar, and P. K. Sarvepalli, *Nonbinary stabilizer codes over finite fields*, IEEE Trans. Inform. Theory **52**(11) (2006), 4892–4914.
- M. Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, `https://codetables.de/QECC/` (accessed 2026-12-13).
- M. F. Ezerman, M. Grassl, S. Ling, F. Özbudak, and B. Özkaya, *Characterization of Nearly Self-Orthogonal Quasi-Twisted Codes and Related Quantum Codes*, arXiv:2405.15057v2 (2024) / IEEE Trans. Inform. Theory (2025).
- T. Bag, H. Q. Dinh, and D. Panario, *New Nonbinary Quantum Codes from Quasi-Twisted Codes with Scalar and Matrix Twists*, arXiv:2412.13613v3 (2024–2026).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T16:42:36Z`
- **Strongest Prior Published Record Checked:** Markus Grassl's codetables.de (q=5, entries last changed 10.06.2024) gives d=6 for [[18,4]]_5 (from a stored generator matrix, 2014) and for [[72,52]]_5 ([[70,52,6]] extended by 2, 2024). The README's other live ranges are consistent with these. No paper from 2024–2026 found (Ezerman et al., arXiv:2405.15057; Bag–Dinh–Panario, arXiv:2412.13613; Lu et al., arXiv:2607.12242; IEICE E108.A 2025) reports any of the 15 claimed q=5 parameters, or anything that ties or beats them.
- **Live External Sources Checked:**
  - https://codetables.de/QECC.php?q=25&n=18&k=4 (live: [[18,4]]_5 lower bound 6, upper bound 8, footer Last change 10.06.2024)
  - https://codetables.de/QECC.php?q=25&n=72&k=52 (live: [[72,52]]_5 lower bound 6, upper bound 10, footer Last change 10.06.2024)
  - https://arxiv.org/abs/2405.15057 (Ezerman, Grassl, Ling, Özbudak, Özkaya: nearly self-orthogonal quasi-twisted codes, records for q in {2,3,4,5,7,8}; cited in README)
  - https://arxiv.org/pdf/2412.13613 (Bag, Dinh, Panario: quasi-twisted codes with scalar and matrix twists; cited in README)
  - https://arxiv.org/abs/2607.12242 (Lu et al. 2026, Hermitian hulls / Grassl-table improvements: only q=2 and q=3 codes found, no q=5 overlap; about 60% of the text read word for word)
  - https://arxiv.org/pdf/2210.08716 (dual-containing QC codes, Hermitian F_25 tables from 2022; predates the 2024 codetables state)
  - https://www.jstage.jst.go.jp/article/transfun/E108.A/2/E108.A_2024EAP1055/_article/-char/en (IEICE 2025, quasi-twisted Hermitian codes; ternary only)
  - https://arxiv.org/pdf/2611.08744 and https://arxiv.org/pdf/2610.36700 (2026 Grassl-table improvements; qubit only)
<!-- VERIFYHASH_PRIOR_ART_END -->
