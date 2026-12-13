# Ten New Best-Known Binary Linear Codes over $\mathbb{F}_2$ ($k \in \{20, 21\}$, $n \in [206, 228]$)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25163786.svg)](https://doi.org/10.5281/zenodo.25163786)

This repository provides explicit generator matrices, algebraic coordinate specifications, and independent exhaustive verifiers for **10 new record-breaking binary linear codes** $[n, k, d]_2$ over $\mathbb{F}_2$ that strictly improve the lower bounds in Markus Grassl's live *Bounds on the Minimum Distance of Linear Codes* (`codetables.de`, verified live 2026-12-13) and are disjoint from the recent 2024–2026 binary code literature audited below.

## Summary of New Record Parameters

All minimum distances $d$, minimum-weight multiplicities $A_d$, maximum weights, and parity invariants below are verified exhaustively over all $2^k - 1$ nonzero codewords directly from the explicit generator matrices in `codes/index.json`.

| New Record Code | `codetables.de` (2026-12-13) | Gain | $A_d$ | Max Weight | Even | Construction | Generator Matrix |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `[207, 21, 81]_2` | `80–90` | **+1** | `97` | `207` | `No` | Punctured Goppa (33 coordinates removed from [240, 21, 104]) | `codes/gf2_207_21_d81.txt` |
| `[208, 21, 82]_2` | `81–91` | **+1** | `438` | `208` | `Yes` | Overall parity extension of [207, 21, 81] | `codes/gf2_208_21_d82.txt` |
| `[211, 21, 83]_2` | `82–92` | **+1** | `64` | `211` | `No` | Punctured Goppa (29 coordinates removed from [240, 21, 104]) | `codes/gf2_211_21_d83.txt` |
| `[212, 21, 84]_2` | `83–93` | **+1** | `359` | `212` | `Yes` | Overall parity extension of [211, 21, 83] | `codes/gf2_212_21_d84.txt` |
| `[227, 21, 93]_2` | `92–100` | **+1** | `334` | `227` | `No` | Punctured Goppa (13 coordinates removed from [240, 21, 104]) | `codes/gf2_227_21_d93.txt` |
| `[228, 21, 94]_2` | `93–100` | **+1** | `1,926` | `228` | `Yes` | Overall parity extension of [227, 21, 93] | `codes/gf2_228_21_d94.txt` |
| `[206, 20, 81]_2` | `80–90` | **+1** | `60` | `126` | `No` | 1-coordinate shortening of [207, 21, 81] at coordinate 0 | `codes/gf2_206_20_d81.txt` |
| `[207, 20, 82]_2` | `81–91` | **+1** | `273` | `126` | `Yes` | 1-coordinate shortening of [208, 21, 82] at coordinate 0 | `codes/gf2_207_20_d82.txt` |
| `[226, 20, 93]_2` | `92–100` | **+1** | `211` | `134` | `No` | 1-coordinate shortening of [227, 21, 93] at coordinate 0 | `codes/gf2_226_20_d93.txt` |
| `[227, 20, 94]_2` | `93–100` | **+1** | `1,141` | `134` | `Yes` | 1-coordinate shortening of [228, 21, 94] at coordinate 0 | `codes/gf2_227_20_d94.txt` |

- **Total new records:** `10` (`3` primary punctured codes at $k = 21$, `3` overall parity-check extensions at $k = 21$, and `4` single-coordinate shortenings at $k = 20$).
- **Upper bounds:** Every new minimum distance lies strictly within the known `codetables.de` interval $(d_{\text{LB}}, d_{\text{UB}}]$.

## Explicit Algebraic Construction

### 1. Known Doubly-Even Parent Goppa Code $[240, 21, 104]_2$
The parent code $C_0 = \Gamma(L, (x^{16} + x)^6) = [240, 21, 104]_2$ was originally introduced by Carrasquillo-López, Gómez-Flores, Soto, and Piñero (*"Introducing Three Best Known Goppa Codes"*, arXiv:2010.07278, 2020), who also published earlier punctured descendants (including `[208, 21, 81]_2`, `[210, 21, 82]_2`, `[213, 21, 84]_2`, `[226, 21, 92]_2`, `[229, 21, 94]_2` in Sec. 4, credited to M. Grassl, as well as `[227, 21, 91]_2` and `[228, 21, 92]_2` in Sec. 3.4) that underpin the `codetables.de` lower bounds in this range; the same parent was later reused by Seddas, Shashkov, Viazovska, and Abbe (arXiv:2609.37056, Sec. 5.2, to construct `[200, 21, 77]_2`). The contribution of this release is the set of new explicit coordinate puncture patterns below (yielding `[207, 21, 81]_2`, `[211, 21, 83]_2`, and `[227, 21, 93]_2`) together with their 7 parity-extended and shortened descendants, strictly improving on the earlier punctured baselines.

For self-contained verification, we specify $C_0$ explicitly over $\mathbb{F}_{2^8} \cong \mathbb{F}_2[w] / (w^8 + w^4 + w^3 + w^2 + 1)$ (primitive polynomial `0x11d`), with elements indexed by their canonical 8-bit integer representation $0, 1, \dots, 255$. Define the binary Goppa polynomial
$$g(x) = (x^{16} + x)^6 = x^{96} + x^{66} + x^{36} + x^6 \in \mathbb{F}_2[x],$$
whose roots in $\mathbb{F}_{2^8}$ are precisely the 16 elements of the subfield $\mathbb{F}_{16}$. Let the support set be
$$L = \mathbb{F}_{2^8} \setminus \mathbb{F}_{16}, \qquad |L| = 240,$$
ordered in strictly increasing integer order $L_0 < L_1 < \dots < L_{239}$ (stored verbatim in `codes/index.json`). The binary Goppa code $C_0 = \Gamma(L, g)$ has parity-check entries $H_{j,i} = L_i^j / g(L_i) \in \mathbb{F}_{2^8}$ for $0 \le j < 96$ and $0 \le i < 240$ (expanded over $\mathbb{F}_2$ into $768 \times 240$). Exhaustive enumeration over all $2^{21} - 1 = 2{,}097{,}151$ nonzero codewords confirms:
- Parameters: $[240, 21, 104]_2$,
- Minimum-weight multiplicity: $A_{104} = 143,640$,
- Strict 4-divisibility (doubly-even): $\operatorname{wt}(c) \equiv 0 \pmod 4$ for every $c \in C_0$, with $\mathbf{1} \in C_0$ (maximum weight `240`).

### 2. Primary Punctured Codes ($k = 21$)
Deleting the following explicit index sets from $L_0, \dots, L_{239}$ produces the three primary punctured binary codes:

- **`[207, 21, 81]_2`** (33 coordinates removed from $L$): `{5, 19, 23, 31, 51, 55, 63, 64, 66, 77, 85, 107, 121, 126, 127, 131, 136, 137, 144, 146, 147, 149, 157, 159, 170, 180, 200, 206, 213, 214, 220, 232, 236}`
- **`[211, 21, 83]_2`** (29 coordinates removed from $L$): `{6, 17, 22, 32, 34, 38, 41, 46, 73, 79, 111, 123, 142, 153, 156, 163, 169, 171, 172, 174, 180, 183, 189, 191, 199, 219, 220, 228, 232}`
- **`[227, 21, 93]_2`** (13 coordinates removed from $L$): `{15, 67, 85, 91, 127, 135, 170, 176, 213, 214, 215, 216, 237}`

### 3. Parity Extensions and Shortenings
- **Overall parity-check extension:** Since each primary punctured code has odd minimum distance $d \in \{81, 83, 93\}$, appending a single overall parity-check coordinate increases both length and minimum distance by 1, yielding the even-weight codes $[208, 21, 82]_2$, $[212, 21, 84]_2$, and $[228, 21, 94]_2$.
- **Single-coordinate shortening:** Shortening $[207, 21, 81]_2$, $[208, 21, 82]_2$, $[227, 21, 93]_2$, and $[228, 21, 94]_2$ at coordinate `0` yields $[206, 20, 81]_2$, $[207, 20, 82]_2$, $[226, 20, 93]_2$, and $[227, 20, 94]_2$.

## Prior-Art Audit (2020–2026)

All 10 parameter triples were cross-checked on 2026-12-13 against:
1. **Carrasquillo-López, Gómez-Flores, Soto, and Piñero**, *"Introducing Three Best Known Goppa Codes"*, arXiv:2010.07278 (Oct 2020), `https://arxiv.org/abs/2010.07278` — original construction of the parent Goppa code $C_0 = \Gamma(L, (x^{16}+x)^6) = [240, 21, 104]_2$ and prior punctured descendants in this range (`[208, 21, 81]_2`, `[210, 21, 82]_2`, `[213, 21, 84]_2`, `[226, 21, 92]_2`, `[229, 21, 94]_2` in Sec. 4, credited to M. Grassl, plus `[227, 21, 91]_2` and `[228, 21, 92]_2` in Sec. 3.4), every one of which is strictly improved by the new records reported here.
2. **Markus Grassl**, *Bounds on the Minimum Distance of Linear Codes and Quantum Codes*, `https://www.codetables.de` (checked live per `(n, k)` entry on 2026-12-13).
3. **Amal Seddas, Vladyslav Shashkov, Maryna Viazovska, and Emmanuel Abbe**, *"Evolving Towards Better Codes: LLM-Guided Search for High-Distance Binary Linear Codes"*, arXiv:2609.37056 (Sep 2026) — improves 22 table entries spanning lengths 171–201 (derived from seven primary codes, including `[200, 21, 77]_2` obtained by puncturing the `[240, 21, 104]_2` Goppa parent of arXiv:2010.07278), disjoint from all 10 entries in `[206, 228]` reported here.
4. **Scott Duplichan**, *"A Database of Binary Cyclic Codes for Constructions, and 666 Improved Binary Linear Codes"*, arXiv:2612.07889 (Dec 2026) — in-paper improvement tables for $n \in [206, 228]$ contain only dimensions $k \ge 44$, disjoint from the $k \in \{20, 21\}$ entries reported here.
5. **Yu, Zhu, Chen, Li, and Zhang**, *"New record-breaking binary linear codes constructed from group codes"*, arXiv:2412.15551 (Dec 2024) — all improvements for $k \le 24$ lie at $n \le 111$, disjoint from `[206, 228]`.

## Independent Verification

### Pure Python (Zero External Dependencies, ~2 Seconds)
```bash
python3 verify_gf2_records.py
```
This script independently reconstructs the $[240, 21, 104]_2$ parent Goppa code from $\mathbb{F}_{2^8}$, verifies exact canonical RREF equivalence of all 10 stored generator matrices, exhaustively checks all $2^k - 1$ nonzero codewords via Gray-code enumeration, and executes a negative mutation control.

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

- **Verified (UTC):** `2026-12-13T18:45:30Z`
- **Strongest Prior Published Record Checked:** The strongest prior lower bounds are on Grassl's codetables.de as of 2026-12-13: [207,21] LB 80, [211,21] LB 82 (the [240,21,104] Goppa code punctured to [210,21,82], then extended), [227,21] LB 92 (punctured to [226,21,92], then extended), [206,20] LB 80 and [227,20] LB 93 (the latter from a quasi-cyclic [238,20,102], punctured). The parent Goppa code [240,21,104] = Γ(L,(x^16+x)^6) is from Carrasquillo-López et al., arXiv:2010.07278, which the README credits. All of these are one less than the new codes' d. Neither arXiv:2609.37056 nor arXiv:2612.07889 covers k∈{20,21} with n∈[206,228].
- **Live External Sources Checked:**
  - https://arxiv.org/abs/2010.07278 (Carrasquillo-López, Gómez-Flores, Soto, Piñero, 'Introducing Three Best Known Goppa Codes', parent [240,21,104] Goppa code (x^16+x)^6)
  - https://arxiv.org/pdf/2609.37056 (Seddas, Shashkov, Viazovska, Abbe, LLM-guided search; [200,21,77] from the same parent, no entries at n=206..228)
  - https://arxiv.org/abs/2612.07889 (Duplichan, 'A Database of Binary Cyclic Codes for Constructions, and 666 Improved Binary Linear Codes', Dec 2026; confirmed to exist)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=207&k=21 (LB 80, UB 90)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=211&k=21 (LB 82, UB 92; puncture of [240,21,104] to [210,21,82] plus extension)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=227&k=21 (LB 92, UB 100; puncture of [240,21,104] to [226,21,92] plus extension)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=206&k=20 (LB 80, UB 90)
  - https://www.codetables.de/BKLC/BKLC.php?q=2&n=227&k=20 (LB 93, UB 100)
<!-- VERIFYHASH_PRIOR_ART_END -->
