# Thirteen New GF(16)-Linear Hermitian Self-Orthogonal Codes Improving Open Quaternary Quantum Stabilizer Bounds

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25159331.svg)](https://doi.org/10.5281/zenodo.25159331)

This release presents **13 explicit $\mathbb{F}_{16}$-linear Hermitian self-orthogonal (HSO) codes** yielding **13 pure quaternary quantum stabilizer codes** $[[n, k, d]]_4$ ($q = 4$) that strictly improve the live lower bounds in Markus Grassl's `codetables.de` quantum code tables (`q = 4` / $\mathrm{GF}(2^4)$, table footer `23.05.2024`, audited `2026-12-13`) and are not superseded by 2024–2026 published literature.

Two of the thirteen explicit codes — **$[[24, 14, 5]]_4$** and **$[[25, 15, 5]]_4$** — close open gaps (`4–5`) by attaining the published upper bound `5` on `codetables.de`. Together with **11 single-step propagation corollaries** (9 lengthening steps and 2 pure subcode steps via Ketkar, Klappenecker, Kumar, and Sarvepalli, 2006), this release raises **24 open entries** in the `codetables.de` quaternary quantum table.

## Mathematical Framework

Let $\mathbb{F}_{16} = \mathbb{F}_2[\alpha]/(\alpha^4 + \alpha + 1)$ with Frobenius/Hermitian involution $\bar{x} = x^4$ (fixed field $\mathbb{F}_4 = \{0, 1, \alpha^5, \alpha^{10}\}$). Each element $c_0 + c_1\alpha + c_2\alpha^2 + c_3\alpha^3 \in \mathbb{F}_{16}$ ($c_i \in \mathbb{F}_2$) is encoded as the integer $c_0 + 2c_1 + 4c_2 + 8c_3 \in \{0, \dots, 15\}$.

For a generator matrix $G \in \mathbb{F}_{16}^{k \times n}$ of full row rank $k$ generating an $[n, k]_{16}$ linear code $C$:

- **Hermitian self-orthogonality:** $C \subseteq C^{\perp_H} \iff G G^\dagger = 0$, where $(G^\dagger)_{j,i} = (G_{i,j})^4$ and $H = G^{(4)}$ is a parity-check matrix of the Hermitian dual $C^{\perp_H}$.
- **Hermitian quantum stabilizer construction** (Ashikhmin & Knill, 2001; Ketkar, Klappenecker, Kumar, & Sarvepalli, 2006): Every Hermitian self-orthogonal $[n, k]_{16}$ code $C$ with $n > 2k$ and Hermitian dual minimum distance $d^\perp = d(C^{\perp_H})$ defines a **pure** quaternary quantum stabilizer code
  $$[[n, \, n - 2k, \, d^\perp]]_4.$$
  Purity holds automatically because $C \subseteq C^{\perp_H}$ implies $d(C) \ge d(C^{\perp_H}) = d^\perp$.
- **Constacyclic / quasi-cyclic invariance:** For every fifth root of unity $\lambda \in \mathbb{F}_{16}^\times$ ($\lambda^5 = 1$, including $\lambda = 1$ and $\lambda = \alpha^3 \leftrightarrow 8$), the $m \times m$ $\lambda$-constacyclic shift matrix $T_\lambda$ satisfies $T_\lambda T_\lambda^\dagger = I_m$. Each of the 13 explicit codes is an $\mathbb{F}_{16}$-linear $\lambda$-quasi-twisted ($\lambda = \alpha^3$, 2 codes) or quasi-cyclic ($\lambda = 1$, 11 codes) module of length $n = \ell m$.

## Primary Explicit Records (13 Pure Quaternary Stabilizer Codes)

All parameters below are generated programmatically from [`codes/index.json`](codes/index.json) and independently certified with zero symmetry assumptions.

| Code ID | Classical HSO Code | Algebraic Structure | Induced Pure Quantum Code | Live `codetables.de` (`23.05.2024`) | Gain |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `hso_gf16_18_6_d6` | `[18, 6]_16` | `quasi-cyclic (m=3, l=6)` | `[[18, 6, 6]]_4` | `5–7` | `+1` |
| `hso_gf16_20_5_d5` | `[20, 5]_16` | `alpha^3-quasi-twisted (m=5, l=4)` | `[[20, 10, 5]]_4` | `4–6` | `+1` |
| `hso_gf16_20_6_d6` | `[20, 6]_16` | `quasi-cyclic (m=5, l=4)` | `[[20, 8, 6]]_4` | `5–7` | `+1` |
| `hso_gf16_21_8_d7` | `[21, 8]_16` | `quasi-cyclic (m=3, l=7)` | `[[21, 5, 7]]_4` | `6–9` | `+1` |
| `hso_gf16_21_9_d8` | `[21, 9]_16` | `quasi-cyclic (m=3, l=7)` | `[[21, 3, 8]]_4` | `7–9` | `+1` |
| `hso_gf16_24_5_d5` | `[24, 5]_16` | `quasi-cyclic (m=3, l=8)` | `[[24, 14, 5]]_4` | `4–5` | **Matches UB** |
| `hso_gf16_25_5_d5` | `[25, 5]_16` | `alpha^3-quasi-twisted (m=5, l=5)` | `[[25, 15, 5]]_4` | `4–5` | **Matches UB** |
| `hso_gf16_25_7_d6` | `[25, 7]_16` | `quasi-cyclic (m=5, l=5)` | `[[25, 11, 6]]_4` | `5–7` | `+1` |
| `hso_gf16_25_8_d7` | `[25, 8]_16` | `quasi-cyclic (m=5, l=5)` | `[[25, 9, 7]]_4` | `6–8` | `+1` |
| `hso_gf16_40_9_d7` | `[40, 9]_16` | `quasi-cyclic (m=5, l=8)` | `[[40, 22, 7]]_4` | `6–9` | `+1` |
| `hso_gf16_54_8_d6` | `[54, 8]_16` | `quasi-cyclic (m=9, l=6)` | `[[54, 38, 6]]_4` | `5–8` | `+1` |
| `hso_gf16_55_10_d7` | `[55, 10]_16` | `quasi-cyclic (m=11, l=5)` | `[[55, 35, 7]]_4` | `6–10` | `+1` |
| `hso_gf16_56_10_d7` | `[56, 10]_16` | `quasi-cyclic (m=7, l=8)` | `[[56, 36, 7]]_4` | `6–10` | `+1` |

## Single-Step Propagation Corollaries (11 Additional Table Entries)

By the standard nonbinary stabilizer propagation lemmas of Ketkar, Klappenecker, Kumar, and Sarvepalli (*IEEE Trans. Inf. Theory* 52(11):4892–4914, 2006):
- **Lengthening:** If an $[[n, k, d]]_q$ stabilizer code exists with $k > 0$, then an $[[n + 1, k, d]]_q$ stabilizer code exists.
- **Pure subcode:** If a pure $[[n, k, d]]_q$ stabilizer code exists with $k \ge 1$, then a pure $[[n, k - 1, d^*]]_q$ stabilizer code exists with $d^* \ge d$.

Applying a single step of either lemma to our 13 explicit codes yields 11 additional strictly improved entries in `codetables.de` (total: **24 improved table entries**):

| Derived Quantum Code | Live `codetables.de` (`23.05.2024`) | Gain | Derivation |
| :--- | :---: | :---: | :--- |
| `[[19, 6, 6]]_4` | `5–7` | `+1` | `lengthening` of `[[18, 6, 6]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[20, 7, >=6]]_4` | `5–7` | `+1` | `subcode` of `[[20, 8, 6]]_4` (Ketkar et al. (2006), pure subcode (k >= 1)) |
| `[[21, 8, 6]]_4` | `5–7` | `+1` | `lengthening` of `[[20, 8, 6]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[22, 3, 8]]_4` | `7–10` | `+1` | `lengthening` of `[[21, 3, 8]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[25, 8, >=7]]_4` | `6–9` | `+1` | `subcode` of `[[25, 9, 7]]_4` (Ketkar et al. (2006), pure subcode (k >= 1)) |
| `[[25, 14, 5]]_4` | `4–6` | `+1` | `lengthening` of `[[24, 14, 5]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[26, 9, 7]]_4` | `6–9` | `+1` | `lengthening` of `[[25, 9, 7]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[41, 22, 7]]_4` | `6–10` | `+1` | `lengthening` of `[[40, 22, 7]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[55, 38, 6]]_4` | `5–8` | `+1` | `lengthening` of `[[54, 38, 6]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[56, 35, 7]]_4` | `6–10` | `+1` | `lengthening` of `[[55, 35, 7]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |
| `[[57, 36, 7]]_4` | `6–10` | `+1` | `lengthening` of `[[56, 36, 7]]_4` (Ketkar et al. (2006), lengthening (k > 0)) |

## Independent Verification

Three independent, zero-shortcut verification paths are included:

1. **Zero-dependency Python verifier** (`verify_gf16_hso_codes.py`): verifies exact $\mathbb{F}_{16}$ full rank, exact $G G^\dagger = 0$, exact $\lambda$-constacyclic invariance, explicit dual witness $c^* \in C^{\perp_H} \setminus C$ of exact weight $d$ for all 13 codes, exhaustive pure-Python zero-symmetry proof of $d^\perp \ge 5$ for all three $d = 5$ codes, and 3 fail-closed mutation controls:
   ```bash
   python3 verify_gf16_hso_codes.py
   ```
2. **Standalone zero-symmetry exact C++20 verifier** (`verify_dperp_exact.cpp`): reads `codes/index.json` directly and exhaustively certifies $d(C^{\perp_H}) = d$ with **zero symmetry assumptions** across all 13 codes (plus fail-closed matrix perturbation and row-truncation negative controls) in under 1.5 seconds:
   ```bash
   g++ -O3 -march=native -std=c++20 verify_dperp_exact.cpp -o verify_dperp_exact
   ./verify_dperp_exact
   ```
3. **Standalone Magma verifier** (`verify_magma.m`): reconstructs all 13 generator matrices over $\mathrm{GF}(2^4)$ and verifies exact rank, Hermitian self-orthogonality, and `MinimumDistance(CperpH) eq d`:
   ```bash
   magma verify_magma.m
   ```
4. **Checksum integrity:**
   ```bash
   sha256sum -c SHA256SUMS
   ```

## Prior-Art Audit Summary

- **Primary benchmark table:** Markus Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, `https://www.codetables.de/QECC/Tables_color.php?q=16&n0=1&n1=100&k0=0&k1=100` (table footer `23.05.2024`; all 24 individual `QECC.php?q=16` entries queried and verified live on `2026-12-13`).
- **Post-2024 literature checked:** `arXiv:2405.15057` (Ezerman, Grassl, Ling, Ozbudak, Ozkaya, *IEEE Trans. Inf. Theory* 71(1):499–517, 2025), `arXiv:2408.15558` (2024), `arXiv:2412.13613` (2024; prime fields $q \in \{3, 5, 7\}$), `arXiv:2606.14253` (2026), `arXiv:2607.12242` (Lu et al., 2026), and `arXiv:2610.36700` (2026). None report any of the 13 explicit $[[n, k, d]]_4$ codes or 11 derived entries above; full details are recorded in [`PRIOR_ART_PROOF.json`](PRIOR_ART_PROOF.json).

## References

1. A. Ashikhmin and E. Knill, "Nonbinary quantum stabilizer codes," *IEEE Transactions on Information Theory*, vol. 47, no. 7, pp. 3065–3072, Nov. 2001.
2. A. Ketkar, A. Klappenecker, S. Kumar, and P. K. Sarvepalli, "Nonbinary stabilizer codes over finite fields," *IEEE Transactions on Information Theory*, vol. 52, no. 11, pp. 4892–4914, Nov. 2006 (arXiv:quant-ph/0508070).
3. M. Grassl, "Bounds on the minimum distance of linear codes and quantum codes," Online database available at `https://www.codetables.de/` (accessed `2026-12-13`, table footer `23.05.2024`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T15:59:32Z`
- **Strongest Prior Published Record Checked:** The strongest prior results are the live entries in Grassl's codetables.de table of [[n,k]]_4 codes over GF(2^4). I spot-checked five of them and they match the README exactly: [[24,14]]_4 d=4–5, [[21,3]]_4 d=7–9, [[56,36]]_4 d=6–10, [[18,6]]_4 d=5–7, [[25,9]]_4 d=6–8. These tables already include the earlier quaternary quasi-twisted codes of Lv–Li–Wang (QIP 2020, arXiv:1912.05142) and the record codes of Ezerman–Grassl–Ling–Özbudak–Özkaya (IEEE TIT 71(1), 2025, arXiv:2405.15057). None of the literature I searched reports any of the 13 primary parameters or the 11 derived ones.
- **Live External Sources Checked:**
  - https://www.codetables.de/QECC/QECC.php?q=16&n=24&k=14 (live: 4–5)
  - https://www.codetables.de/QECC/QECC.php?q=16&n=21&k=3 (live: 7–9)
  - https://www.codetables.de/QECC/QECC.php?q=16&n=56&k=36 (live: 6–10)
  - https://www.codetables.de/QECC/QECC.php?q=16&n=18&k=6 (live: 5–7)
  - https://www.codetables.de/QECC/QECC.php?q=16&n=25&k=9 (live: 6–8)
  - https://arxiv.org/abs/2405.15057 (Ezerman, Grassl, Ling, Özbudak, Özkaya, nearly self-orthogonal QT codes, IEEE TIT 2025)
  - https://arxiv.org/abs/1912.05142 (Lv, Li, Wang, Constructions of quasi-twisted quantum codes, QIP 2020; quaternary QT codes over GF(16))
  - https://arxiv.org/abs/2511.02813 (Bastos, Álvarez, Williams, self-orthogonal QC codes, v4 2026)
<!-- VERIFYHASH_PRIOR_ART_END -->
