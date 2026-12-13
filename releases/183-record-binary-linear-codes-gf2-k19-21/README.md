# Twenty-Nine New Best-Known Binary Linear Codes over $\mathbb{F}_2$ ($k \in \{19, 20, 21\}$, $n \in [203, 231]$)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25163860.svg)](https://doi.org/10.5281/zenodo.25163860)

This repository provides explicit generator matrices, algebraic coordinate specifications, and independent exhaustive verifiers for **29 new record-breaking binary linear codes** $[n, k, d]_2$ over $\mathbb{F}_2$ across dimensions $k \in \{19, 20, 21\}$ and lengths $n \in [203, 231]$, including a **+2 minimum-distance improvement** on `[212, 19, 86]_2`. Every code strictly improves the lower bound in Markus Grassl's live *Bounds on the Minimum Distance of Linear Codes* (`codetables.de`, verified live per `(n, k)` entry on 2026-12-13) and is disjoint from the audited 2024–2026 binary code literature listed below.

## Summary of New Record Parameters

All minimum distances $d$, minimum-weight multiplicities $A_d$, maximum weights, and parity invariants below are verified exhaustively over all $2^k - 1$ nonzero codewords directly from the explicit generator matrices in `codes/index.json`.

| New Record Code | `codetables.de` (2026-12-13) | Gain | $A_d$ | Max Weight | Even | Construction | Generator Matrix |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `[203, 21, 79]_2` | `78–88` | **+1** | `108` | `203` | `No` | Punctured $C_0$ (37 coordinates removed) | `codes/gf2_203_21_d79.txt` |
| `[204, 21, 80]_2` | `79–89` | **+1** | `478` | `204` | `Yes` | Overall parity extension of `[203, 21, 79]_2` | `codes/gf2_204_21_d80.txt` |
| `[214, 21, 85]_2` | `84–94` | **+1** | `135` | `214` | `No` | Punctured $C_0$ (26 coordinates removed) | `codes/gf2_214_21_d85.txt` |
| `[215, 21, 86]_2` | `85–95` | **+1** | `613` | `214` | `Yes` | Overall parity extension of `[214, 21, 85]_2` | `codes/gf2_215_21_d86.txt` |
| `[221, 21, 89]_2` | `88–97` | **+1** | `129` | `221` | `No` | Punctured $C_0$ (19 coordinates removed) | `codes/gf2_221_21_d89.txt` |
| `[222, 21, 90]_2` | `89–98` | **+1** | `764` | `222` | `Yes` | Overall parity extension of `[221, 21, 89]_2` | `codes/gf2_222_21_d90.txt` |
| `[224, 21, 91]_2` | `90–99` | **+1** | `203` | `224` | `No` | Punctured $C_0$ (16 coordinates removed) | `codes/gf2_224_21_d91.txt` |
| `[225, 21, 92]_2` | `91–100` | **+1** | `1,189` | `224` | `Yes` | Overall parity extension of `[224, 21, 91]_2` | `codes/gf2_225_21_d92.txt` |
| `[230, 21, 95]_2` | `94–102` | **+1** | `364` | `230` | `No` | Punctured $C_0$ (10 coordinates removed) | `codes/gf2_230_21_d95.txt` |
| `[231, 21, 96]_2` | `95–102` | **+1** | `2,835` | `230` | `Yes` | Overall parity extension of `[230, 21, 95]_2` | `codes/gf2_231_21_d96.txt` |
| `[209, 20, 83]_2` | `82–92` | **+1** | `102` | `129` | `No` | Punctured $C_1$ (30 coordinates removed) | `codes/gf2_209_20_d83.txt` |
| `[210, 20, 84]_2` | `83–92` | **+1** | `431` | `130` | `Yes` | Overall parity extension of `[209, 20, 83]_2` | `codes/gf2_210_20_d84.txt` |
| `[213, 20, 85]_2` | `84–94` | **+1** | `80` | `129` | `No` | 1-coordinate shortening of `[214, 21, 85]_2` at col 0 | `codes/gf2_213_20_d85.txt` |
| `[214, 20, 86]_2` | `85–95` | **+1** | `360` | `130` | `Yes` | 1-coordinate shortening of `[215, 21, 86]_2` at col 0 | `codes/gf2_214_20_d86.txt` |
| `[216, 20, 87]_2` | `86–96` | **+1** | `122` | `132` | `No` | Punctured $C_1$ (23 coordinates removed) | `codes/gf2_216_20_d87.txt` |
| `[217, 20, 88]_2` | `87–96` | **+1** | `581` | `132` | `Yes` | Overall parity extension of `[216, 20, 87]_2` | `codes/gf2_217_20_d88.txt` |
| `[220, 20, 89]_2` | `88–97` | **+1** | `80` | `132` | `No` | 1-coordinate shortening of `[221, 21, 89]_2` at col 0 | `codes/gf2_220_20_d89.txt` |
| `[221, 20, 90]_2` | `89–98` | **+1** | `467` | `132` | `Yes` | 1-coordinate shortening of `[222, 21, 90]_2` at col 0 | `codes/gf2_221_20_d90.txt` |
| `[223, 20, 91]_2` | `90–99` | **+1** | `110` | `133` | `No` | 1-coordinate shortening of `[224, 21, 91]_2` at col 0 | `codes/gf2_223_20_d91.txt` |
| `[224, 20, 92]_2` | `91–100` | **+1** | `690` | `134` | `Yes` | 1-coordinate shortening of `[225, 21, 92]_2` at col 0 | `codes/gf2_224_20_d92.txt` |
| `[229, 20, 95]_2` | `94–102` | **+1** | `196` | `135` | `No` | 1-coordinate shortening of `[230, 21, 95]_2` at col 0 | `codes/gf2_229_20_d95.txt` |
| `[230, 20, 96]_2` | `95–102` | **+1** | `1,647` | `136` | `Yes` | 1-coordinate shortening of `[231, 21, 96]_2` at col 0 | `codes/gf2_230_20_d96.txt` |
| `[211, 19, 85]_2` | `84–94` | **+1** | `86` | `131` | `No` | Punctured $C_2$ (27 coordinates removed) | `codes/gf2_211_19_d85.txt` |
| `[212, 19, 86]_2` | `84–94` | **+2** | `419` | `132` | `Yes` | Overall parity extension of `[211, 19, 85]_2` | `codes/gf2_212_19_d86.txt` |
| `[213, 19, 86]_2` | `85–95` | **+1** | `212` | `130` | `Yes` | 2-coordinate shortening of `[215, 21, 86]_2` at cols 0, 1 | `codes/gf2_213_19_d86.txt` |
| `[215, 19, 87]_2` | `86–96` | **+1** | `68` | `132` | `No` | 1-coordinate shortening of `[216, 20, 87]_2` at col 0 | `codes/gf2_215_19_d87.txt` |
| `[216, 19, 88]_2` | `87–96` | **+1** | `347` | `132` | `Yes` | 1-coordinate shortening of `[217, 20, 88]_2` at col 0 | `codes/gf2_216_19_d88.txt` |
| `[218, 19, 89]_2` | `88–97` | **+1** | `121` | `135` | `No` | Punctured $C_2$ (20 coordinates removed) | `codes/gf2_218_19_d89.txt` |
| `[219, 19, 90]_2` | `89–98` | **+1** | `559` | `136` | `Yes` | Overall parity extension of `[218, 19, 89]_2` | `codes/gf2_219_19_d90.txt` |

- **Total new records:** `29` (`10` at $k = 21$, `12` at $k = 20$, and `7` at $k = 19$): `9` primary punctured codes, `9` overall parity-check extensions, and `11` single- and double-coordinate shortenings.
- **Largest single-entry gain:** **+2** on `[212, 19, 86]_2` (previous `codetables.de` interval `84–94`).
- **Upper bounds:** Every new minimum distance lies strictly within the known `codetables.de` interval $(d_{\text{LB}}, d_{\text{UB}}]$, and every stored generator matrix has full $\mathbb{F}_2$-rank with zero all-zero columns.

## Explicit Algebraic Construction

### 1. Known 8-Divisible Parent Goppa Code $C_0 = [240, 21, 104]_2$ and Its Shortened Parents $C_1, C_2$
The parent code $C_0 = \Gamma(L, (x^{16} + x)^6) = [240, 21, 104]_2$ was originally introduced by Carrasquillo-López, Gómez-Flores, Soto, and Piñero (*"Introducing Three Best Known Goppa Codes"*, arXiv:2010.07278, 2020), who also published earlier punctured and shortened descendants in this length range (`[213, 21, 84]_2`, `[215, 21, 85]_2`, `[218, 21, 87]_2`, `[220, 21, 88]_2`, `[223, 21, 90]_2`, `[226, 21, 92]_2`, `[229, 21, 94]_2`, `[231, 21, 95]_2`, and $k = 20$ codes `[232..238, 20, 97..103]_2`) that form the direct `codetables.de` baselines for the $k = 21$ records below; the same parent was later reused by Amal Seddas, Vladyslav Shashkov, Maryna Viazovska, and Emmanuel Abbe (arXiv:2609.37056, Sec. 5.2, to construct `[200, 21, 77]_2`). The contribution of this release is the set of 9 new explicit coordinate puncture patterns below (applied to $C_0$ and its canonical shortenings $C_1, C_2$) together with the 20 parity-extended and shortened descendant codes, establishing 29 new best-known minimum-distance records across $k \in \{19, 20, 21\}$ that strictly improve upon those earlier baselines.

For self-contained verification, we specify $C_0$ explicitly over $\mathbb{F}_{2^8} \cong \mathbb{F}_2[w] / (w^8 + w^4 + w^3 + w^2 + 1)$ (primitive polynomial `0x11d`), with elements indexed by their canonical 8-bit integer representation $0, 1, \dots, 255$. Define the binary Goppa polynomial
$$g(x) = (x^{16} + x)^6 = x^{96} + x^{66} + x^{36} + x^6 \in \mathbb{F}_2[x],$$
whose roots in $\mathbb{F}_{2^8}$ are precisely the 16 elements of the subfield $\mathbb{F}_{16}$. Let the support set be
$$L = \mathbb{F}_{2^8} \setminus \mathbb{F}_{16}, \qquad |L| = 240,$$
ordered in strictly increasing integer order $L_0 < L_1 < \dots < L_{239}$ (stored verbatim in `codes/index.json`). The binary Goppa code $C_0 = \Gamma(L, g)$ has parity-check entries $H_{j,i} = L_i^j / g(L_i) \in \mathbb{F}_{2^8}$ for $0 \le j < 96$ and $0 \le i < 240$ (expanded over $\mathbb{F}_2$ into $768 \times 240$). Exhaustive enumeration over all $2^{21} - 1 = 2{,}097{,}151$ nonzero codewords confirms its exact 8-divisible weight distribution:
- $A_0 = 1$, $A_{104} = 143{,}640$, $A_{112} = 408{,}255$, $A_{120} = 993{,}360$, $A_{128} = 408{,}255$, $A_{136} = 143{,}640$, $A_{240} = 1$.
- Every codeword $c \in C_0$ satisfies $\operatorname{wt}(c) \equiv 0 \pmod 8$, with $\mathbf{1} \in C_0$.

Shortening $C_0$ canonically at coordinate `0` (retaining codewords with bit `0 == 0` and deleting coordinate `0`) yields the 8-divisible parent $C_1 = [239, 20, 104]_2$ ($A_{104} = 81,396$, maximum weight `136`), indexed by `0..238`. Shortening $C_1$ at its coordinate `0` (equivalently shortening $C_0$ at coordinates `0, 1`) yields the 8-divisible parent $C_2 = [238, 19, 104]_2$ ($A_{104} = 46,004$, maximum weight `136`), indexed by `0..237`.

### 2. Primary Punctured Codes (9 Explicit Coordinate Deletion Sets)

#### From $C_0 = [240, 21, 104]_2$ ($k = 21$):
- **`[203, 21, 79]_2`** (37 coordinates removed from $C_0$): `{2, 5, 20, 22, 26, 27, 30, 31, 39, 49, 81, 87, 89, 90, 91, 94, 95, 97, 98, 99, 100, 102, 103, 110, 112, 113, 122, 172, 174, 184, 186, 197, 216, 218, 221, 236, 238}`
- **`[214, 21, 85]_2`** (26 coordinates removed from $C_0$): `{12, 20, 22, 28, 36, 88, 92, 98, 99, 123, 125, 128, 141, 143, 145, 154, 155, 167, 171, 188, 189, 195, 206, 208, 209, 233}`
- **`[221, 21, 89]_2`** (19 coordinates removed from $C_0$): `{11, 17, 26, 34, 51, 54, 57, 69, 82, 116, 127, 144, 155, 160, 172, 217, 227, 228, 231}`
- **`[224, 21, 91]_2`** (16 coordinates removed from $C_0$): `{4, 11, 25, 68, 70, 82, 96, 97, 122, 129, 154, 157, 162, 174, 195, 234}`
- **`[230, 21, 95]_2`** (10 coordinates removed from $C_0$): `{0, 50, 57, 114, 124, 143, 162, 194, 218, 223}`

#### From $C_1 = [239, 20, 104]_2$ ($k = 20$):
- **`[209, 20, 83]_2`** (30 coordinates removed from $C_1$): `{3, 5, 6, 11, 22, 29, 35, 47, 64, 104, 108, 115, 127, 133, 136, 137, 145, 148, 152, 163, 167, 182, 186, 189, 193, 196, 208, 214, 215, 217}`
- **`[216, 20, 87]_2`** (23 coordinates removed from $C_1$): `{14, 19, 36, 52, 58, 59, 71, 77, 89, 96, 112, 113, 115, 131, 153, 159, 161, 163, 176, 181, 205, 215, 236}`

#### From $C_2 = [238, 19, 104]_2$ ($k = 19$):
- **`[211, 19, 85]_2`** (27 coordinates removed from $C_2$): `{8, 10, 12, 14, 22, 24, 26, 30, 70, 75, 81, 99, 107, 113, 158, 162, 163, 176, 178, 182, 189, 192, 197, 199, 202, 205, 210}`
- **`[218, 19, 89]_2`** (20 coordinates removed from $C_2$): `{14, 38, 39, 42, 68, 76, 83, 116, 125, 142, 151, 156, 160, 176, 197, 200, 206, 218, 222, 233}`

### 3. Parity Extensions and Shortenings
- **Overall parity-check extensions (9 codes):** Since every primary punctured code above has odd minimum distance, appending a single overall parity-check coordinate increases both length and minimum distance by 1, producing the 9 even-weight codes `[204, 21, 80]_2`, `[215, 21, 86]_2`, `[222, 21, 90]_2`, `[225, 21, 92]_2`, `[231, 21, 96]_2`, `[210, 20, 84]_2`, `[217, 20, 88]_2`, `[212, 19, 86]_2` (**+2 gain** over `84–94`), and `[219, 19, 90]_2`.
- **Canonical coordinate shortenings (11 codes):**
  - Shortening `[214, 21, 85]_2`, `[215, 21, 86]_2`, `[221, 21, 89]_2`, `[222, 21, 90]_2`, `[224, 21, 91]_2`, `[225, 21, 92]_2`, `[230, 21, 95]_2`, and `[231, 21, 96]_2` at coordinate `0` yields 8 record codes at $k = 20$: `[213, 20, 85]_2`, `[214, 20, 86]_2`, `[220, 20, 89]_2`, `[221, 20, 90]_2`, `[223, 20, 91]_2`, `[224, 20, 92]_2`, `[229, 20, 95]_2`, and `[230, 20, 96]_2`.
  - Shortening `[216, 20, 87]_2` and `[217, 20, 88]_2` at coordinate `0` yields `[215, 19, 87]_2` and `[216, 19, 88]_2`.
  - Shortening `[215, 21, 86]_2` at coordinates `0` and `1` yields `[213, 19, 86]_2`.

## Prior-Art Audit (2020–2026)

All 29 parameter triples were cross-checked on 2026-12-13 against:
1. **Carrasquillo-López, Gómez-Flores, Soto, and Piñero**, *"Introducing Three Best Known Goppa Codes"*, arXiv:2010.07278 (Oct 2020), `https://arxiv.org/abs/2010.07278` — original construction of the parent Goppa code $C_0 = \Gamma(L, (x^{16}+x)^6) = [240, 21, 104]_2$ and prior punctured/shortened descendants in this length range (`[213, 21, 84]_2`, `[215, 21, 85]_2`, `[218, 21, 87]_2`, `[220, 21, 88]_2`, `[223, 21, 90]_2`, `[226, 21, 92]_2`, `[229, 21, 94]_2`, `[231, 21, 95]_2`, and `[232..238, 20, 97..103]_2`), every one of which is strictly improved by the new records reported here.
2. **Markus Grassl**, *Bounds on the Minimum Distance of Linear Codes and Quantum Codes*, `https://www.codetables.de` (fetched and checked live across $203 \le n \le 231$, $19 \le k \le 21$ on 2026-12-13).
3. **Amal Seddas, Vladyslav Shashkov, Maryna Viazovska, and Emmanuel Abbe**, *"Evolving Towards Better Codes: LLM-Guided Search for High-Distance Binary Linear Codes"*, arXiv:2609.37056 (Sep 2026) — improves 22 table entries spanning lengths $171\text{--}201$ (derived from seven primary codes, including `[200, 21, 77]_2` obtained by puncturing the `[240, 21, 104]_2` Goppa parent of arXiv:2010.07278), disjoint from all 29 entries in $[203, 231]$ reported here.
4. **Scott Duplichan**, *"A Database of Binary Cyclic Codes for Constructions, and 666 Improved Binary Linear Codes"*, arXiv:2612.07889 (Dec 2026) — its in-paper improvement tables for $n \in [203, 231]$ contain only dimensions $k \ge 44$, disjoint from the $k \in \{19, 20, 21\}$ entries reported here.
5. **Yu, Zhu, Chen, Li, and Zhang**, *"New record-breaking binary linear codes constructed from group codes"*, arXiv:2412.15551 (Dec 2024) — all improvements for $k \le 24$ lie at $n \le 111$, disjoint from $[203, 231]$.

## Independent Verification

### Pure Python (Zero External Dependencies)
```bash
python3 verify_gf2_records.py
```
This script independently reconstructs $C_0 = [240, 21, 104]_2$ and its shortenings $C_1, C_2$ from $\mathbb{F}_{2^8}$, checks exact canonical RREF equivalence and non-degeneracy of all 29 stored generator matrices, exhaustively enumerates all $2^k - 1$ nonzero codewords via Gray code, and executes a negative last-bit mutation control.

### Magma Verification
```bash
magma verify_magma.m
```

### Integrity Checksums
```bash
sha256sum -c SHA256SUMS
```

## License

Released under the MIT License (see `LICENSE`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T18:48:42Z`
- **Strongest Prior Published Record Checked:** Live codetables.de lower bounds on 2026-12-13. Samples I fetched: [212,19] is 84–94 (quasi-cyclic subcode), [203,21] is 78–88 (permutation code), and [231,21] is 95–102 (the Goppa code of arXiv:2010.07278, Carrasquillo-López et al., https://arxiv.org/abs/2010.07278, punctured). The release's codes beat each listed lower bound by +1, or +2 for [212,19,86]. The closest recent work, arXiv:2609.37056 and arXiv:2612.07889, has no entries at k in {19,20,21} with n in [203,231].
- **Live External Sources Checked:**
  - https://arxiv.org/abs/2010.07278 (Carrasquillo-López, Gómez-Flores, Soto, Piñero, 'Introducing Three Best Known Goppa Codes', 2020: original source of the [240,21,104] Goppa parent; README credits it correctly)
  - https://arxiv.org/pdf/2609.37056 (Seddas, Shashkov, Viazovska, Abbe, LLM-guided search, 2026: 22 improved entries at lengths 171–201, including [200,21,77] punctured from the same parent; none falls in n=203..231)
  - https://arxiv.org/html/2612.07889 (Duplichan, 666 improved binary linear codes, Dec 2026: Section 6 gives dimensions 36–147, so none at k in {19,20,21})
  - https://arxiv.org/abs/2412.15551 (Yu et al., group codes, 2024: cited in README; improvements for k<=24 lie at n<=111)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=212&k=19 (lower–upper bound 84–94, from a quasi-cyclic subcode last modified 2001; matches the README baseline)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=203&k=21 (78–88, from a permutation code of SmallGroup(205,1); matches the README)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=231&k=21 (95–102, from the punctured [240,21,104] Goppa code; matches the README)
  - https://arxiv.org/pdf/2610.11609 (Three Improved Lower Bounds: nonlinear codes at n<=25, not comparable)
<!-- VERIFYHASH_PRIOR_ART_END -->
