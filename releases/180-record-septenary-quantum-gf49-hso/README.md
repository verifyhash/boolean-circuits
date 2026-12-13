# New Record Septenary Quantum Stabilizer Codes `[[n, k, d]]_7` from Explicit `GF(49)`-Linear Hermitian Self-Orthogonal Codes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25162018.svg)](https://doi.org/10.5281/zenodo.25162018)

This release presents **4 explicit $\mathbb{F}_{49}$-linear Hermitian self-orthogonal (HSO) bordered 2-quasi-cyclic codes** yielding **4 pure septenary ($q = 7$) quantum stabilizer codes** $[[n, k, d]]_7$ — including the **quantum MDS upper-bound closure** $[[13, 3, 6]]_7$ (meeting the quantum Singleton bound $2(d-1) = n - k = 10$ and resolving one of the three missing $d = 6$ septenary QMDS lengths noted in Grassl–Rötteler 2015) — together with **1 single-step propagation corollary** $[[22, 5, \ge 8]]_7$, strictly improving **5 open lower bounds** in Markus Grassl's live quantum code tables (`codetables.de`, $q = 7$, audited 2026-12-13) and remaining strictly outside all septenary records in 2015–2026 literature.

---

## 1. Main Results

### 1.1 Direct Explicit Pure Septenary Quantum Stabilizer Codes (4 Records, 1 Quantum MDS UB Closure)

Every generator matrix $G \in \mathbb{F}_{49}^{r \times n}$ in `codes/` satisfies $\operatorname{rank}_{\mathbb{F}_{49}}(G) = r$, exact Hermitian self-orthogonality $G G^\dagger = 0$, and exact Hermitian dual minimum distance $d^\perp = d(C^{\perp_H})$. By the Hermitian quantum stabilizer construction (Ashikhmin–Knill 2001; Ketkar–Klappenecker–Kumar–Sarvepalli 2006, Theorem 15), each $[n, r]_{49}$ HSO code yields a **pure** $[[n, n - 2r, d^\perp]]_7$ quantum stabilizer code.

| Code ID | Quantum Code $[[n, k, d]]_7$ | Classical HSO Code | Algebraic Structure | Live `codetables.de` ($q=7$) | Certified $d^\perp$ ($\Delta$) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `q7_13_3_d6` | `[[13, 3, 6]]_7` | `[13, 5]_49` | Bordered 2-quasi-cyclic (m=6, ell=2, border=1) | `5–6` | **`6`** (`+1`) **(UB closure / Quantum MDS)** |
| `q7_21_5_d8` | `[[21, 5, 8]]_7` | `[21, 8]_49` | Bordered 2-quasi-cyclic (m=10, ell=2, border=1) | `7–9` | **`8`** (`+1`) |
| `q7_33_15_d8` | `[[33, 15, 8]]_7` | `[33, 9]_49` | Bordered 2-quasi-cyclic (m=16, ell=2, border=1) | `7–10` | **`8`** (`+1`) |
| `q7_35_17_d8` | `[[35, 17, 8]]_7` | `[35, 9]_49` | Bordered 2-quasi-cyclic (m=17, ell=2, border=1) | `7–10` | **`8`** (`+1`) |

### 1.2 Immediate Single-Step Propagation Corollary (1 Additional Open Entry)

By the standard quantum stabilizer lengthening rule $[[n, k, d]]_7 \to [[n+1, k, \ge d]]_7$ for $k \ge 1$ (Ketkar et al. 2006, Theorem 6(b); Rains 1999), the explicit code `q7_21_5_d8` immediately raises 1 additional open entry in `codetables.de` ($q = 7$):

| Corollary Code | Parent Code | Propagation Rule | Live `codetables.de` ($q=7$) | Certified Lower Bound ($\Delta$) |
| :---: | :--- | :--- | :---: | :---: |
| `[[22, 5, >=8]]_7` | `q7_21_5_d8` | Lengthening | `7–9` | **`>=8`** (`+1`) |

---

## 2. Field Convention and Algebraic Structure

- **Finite Field $\mathbb{F}_{49}$:** Defined as $\mathbb{F}_{49} = \mathbb{F}_7[\omega] / (\omega^2 + 6\omega + 3)$ (equivalently $\omega^2 = \omega + 4$ over $\mathbb{F}_7$, where $\omega$ is a primitive element of order $48$).
- **Integer Encoding:** Each entry $v \in \{0, 1, \dots, 48\}$ in `codes/*.json` encodes the element $a_0 + a_1 \omega \in \mathbb{F}_{49}$ via $v = a_0 + 7 a_1$ with $a_0, a_1 \in \{0, 1, 2, 3, 4, 5, 6\}$.
- **Hermitian Inner Product:** Frobenius conjugation is $\bar{a} = a^7$ (fixing $\mathbb{F}_7$ and mapping $\omega \mapsto 1 - \omega = 1 + 6\omega$). The Hermitian inner product on $\mathbb{F}_{49}^n$ is $\langle u, v \rangle_H = \sum_{j=0}^{n-1} u_j v_j^7$, and $G^\dagger = (G^{(7)})^T$.
- **Bordered 2-Quasi-Cyclic Structure:** Each code has length $n = 2m + 1$ with $m \in \{6, 10, 16, 17\}$ ($7 \nmid m$) and is invariant under the simultaneous cyclic shift acting on the two $m$-coordinate blocks while fixing the single border coordinate at index $2m$. In all four codes, the single border coordinate is supported on the all-ones eigenspace ($x = 1$), while the remaining $r - 1$ rows lie in CRT components of $\mathbb{F}_{49}[x]/(x^m - 1)$ with zero border entry, giving exact Hermitian self-orthogonality $G G^\dagger = 0$.

---

## 3. Prior-Art Audit (Audited 2026-12-13)

All 5 improved entries were checked individually on **2026-12-13** against:
1. **Markus Grassl's live `codetables.de` quantum code database** (`https://codetables.de/QECC/Tables_color.php?q=49&n0=1&n1=100&k0=0&k1=100`, table footer `Last change: 23.05.2024`, and all 5 individual `QECC.php?q=49&n=N&k=K` detail pages; machine-readable proof in `PRIOR_ART_PROOF.json`).
2. **M. Grassl and M. Rötteler**, *Quantum MDS Codes over Small Fields*, Proc. IEEE ISIT 2015, pp. 1104–1108 (arXiv:1502.05267) — covers septenary $d = 6$ QMDS codes for $n \in \{10, 11, 12, 16, 18, \dots, 50\}$; explicitly omits $n \in \{13, 15, 17\}$. Our `[[13, 3, 6]]_7` resolves the $n = 13$ gap.
3. **M. F. Ezerman, M. Grassl, S. Ling, F. Özbudak, and B. Özkaya**, *Characterization of Nearly Self-Orthogonal Quasi-Twisted Codes and Related Quantum Codes*, arXiv:2405.15057v2 (2024) / *IEEE Trans. Inform. Theory* (2025) — audited (zero overlap).
4. **T. Bag, H. Q. Dinh, and D. Panario**, *New Nonbinary Quantum Codes from Quasi-Twisted Codes with Scalar and Matrix Twists*, arXiv:2412.13613v3 (2024–2026) — all 30 reported septenary ($q = 7$) parameters and their standard propagations audited (zero overlap).
5. **arXiv:2607.12242v3** (*Hermitian Hulls of Cyclic Codes and Exact Dual Distances of Extended Linear Codes*, 2026) — audited (zero $q = 7$ parameters reported).

---

## 4. Independent Verification

Three independent verifiers are included in this release (none relying on external libraries):

1. **Pure Python 3 algebraic & witness verifier (`< 1s`):**
   ```bash
   python3 verify_gf49_hso_codes.py
   ```
   Independently verifies all $\mathbb{F}_{49}$ field axioms, exact dimensions, full rank $\operatorname{rank}_{\mathbb{F}_{49}}(G) = r$, exact Hermitian self-orthogonality $G G^\dagger = 0$, exact bordered 2-quasi-cyclic invariance, all 4 exact minimum-weight dual witness codewords, exhaustive verification of all $\binom{13}{5} = 1{,}287$ five-column subsets for $[[13, 3, 6]]_7$, zero-symmetry $d^\perp \ge 5$ on all 4 codes, and 3 fail-closed negative mutation controls.

2. **Zero-symmetry exact C++20 dual-distance verifier (`~30s`):**
   ```bash
   g++ -O3 -std=c++20 -pthread -o verify_dperp_exact verify_dperp_exact.cpp
   ./verify_dperp_exact
   ```
   Independently verifies full rank, $G G^\dagger = 0$, the explicit weight-$d$ dual witness codeword, and **exact** $d^\perp = d$ across **all** unordered column subsets with **zero** automorphism or symmetry assumptions, plus 2 fail-closed negative mutation controls.

3. **Magma verification script:**
   ```bash
   magma verify_magma.m
   ```
   Independently constructs every code in Magma's native `GF(7^2)` and asserts `Dimension(C) eq r`, `C subset HermitianDual(C)`, and `MinimumDistance(HermitianDual(C)) eq d`.

4. **File integrity:**
   ```bash
   sha256sum -c SHA256SUMS
   ```

---

## 5. References

- A. Ashikhmin and E. Knill, *Nonbinary quantum stabilizer codes*, IEEE Trans. Inform. Theory **47**(7) (2001), 3065–3072.
- E. M. Rains, *Nonbinary quantum codes*, IEEE Trans. Inform. Theory **45**(6) (1999), 1827–1832.
- A. Ketkar, A. Klappenecker, S. Kumar, and P. K. Sarvepalli, *Nonbinary stabilizer codes over finite fields*, IEEE Trans. Inform. Theory **52**(11) (2006), 4892–4914.
- M. Grassl and M. Rötteler, *Quantum MDS codes over small fields*, Proc. IEEE ISIT (2015), 1104–1108 (arXiv:1502.05267).
- M. Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, `https://codetables.de/QECC/` (accessed 2026-12-13).
- M. F. Ezerman, M. Grassl, S. Ling, F. Özbudak, and B. Özkaya, *Characterization of Nearly Self-Orthogonal Quasi-Twisted Codes and Related Quantum Codes*, arXiv:2405.15057v2 (2024) / IEEE Trans. Inform. Theory (2025).
- T. Bag, H. Q. Dinh, and D. Panario, *New Nonbinary Quantum Codes from Quasi-Twisted Codes with Scalar and Matrix Twists*, arXiv:2412.13613v3 (2024–2026).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T17:31:32Z`
- **Strongest Prior Published Record Checked:** Grassl's codetables.de q=7 tables (snapshot recorded in the bundle; last change 23.05.2024) give lower bounds d=5 for [[13,3]]_7, d=7 for [[21,5]]_7 and [[22,5]]_7, and d=7 for [[33,15]]_7 and [[35,17]]_7. Grassl & Rötteler (ISIT 2015, arXiv:1502.05267) leave the d=6 septenary QMDS lengths n=13, 15 and 17 open. Ball & Vilar (arXiv:2106.10180) give the criterion for Hermitian self-orthogonal truncated GRS codes. A summarized, not verbatim, reading of their Theorem 4.5 implies a minimum length of 16 for q=7, k=5, which would mean no GRS-based [13,5]_49 code. I found no published [[13,3,6]]_7, [[21,5,8]]_7, [[22,5,8]]_7, [[33,15,8]]_7 or [[35,17,8]]_7.
- **Live External Sources Checked:**
  - https://arxiv.org/abs/1502.05267 (Grassl & Rötteler, Quantum MDS Codes over Small Fields, ISIT 2015)
  - https://arxiv.org/abs/2106.10180 (Ball & Vilar, Determining when a truncated GRS code is Hermitian self-orthogonal, IEEE TIT 2022)
  - https://arxiv.org/pdf/1804.08213 (Fang & Fu, Some New Constructions of Quantum MDS Codes)
  - https://arxiv.org/pdf/2501.17010 (New Quantum MDS Codes with Flexible Parameters from Hermitian Self-Orthogonal GRS Codes)
  - https://arxiv.org/pdf/2302.06169 (Wan & Zhu, New QMDS codes from Hermitian self-orthogonal GRS codes)
  - https://arxiv.org/pdf/2210.08716 (dual-containing quasi-cyclic quantum codes; tables only over F9/F16/F25)
  - https://arxiv.org/pdf/2008.07037 (Good classical and quantum codes from multi-twisted codes; q=7 entries, no overlap)
  - https://codetables.de/QECC/Tables_color.php?q=49&n0=1&n1=100&k0=0&k1=100 (snapshot recorded in PRIOR_ART_PROOF.json: [[13,3]]_7 5–6, [[21,5]]_7 7–9, [[22,5]]_7 7–9, [[33,15]]_7 7–10, [[35,17]]_7 7–10)
<!-- VERIFYHASH_PRIOR_ART_END -->
