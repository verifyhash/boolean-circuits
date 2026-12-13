# Explicit 5-General Sets in PG(8, 7), PG(8, 8), and PG(8, 9): New Distance-6 Linear Codes and Strength-5 Orthogonal Arrays

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25157037.svg)](https://doi.org/10.5281/zenodo.25157037)

## Overview

A **$5$-general set** (or $m_4$-set) in the finite projective space $\mathrm{PG}(N, q)$ is a set $S$ of $n$ points spanning $\mathrm{PG}(N, q)$ such that **no five points of $S$ lie in a $3$-dimensional subspace** (equivalently, every $5$ points are linearly independent over $\mathbb{F}_q$). By standard coding-theoretic duality, an $n$-point $5$-general set in $\mathrm{PG}(8, q)$ is equivalent to:

1. The columns of a $9 \times n$ parity-check matrix $H$ over $\mathbb{F}_q$ of a projective **$[n, n - 9, \ge 6]_q$ linear code** $C = \ker(H)$, and
2. A linear **strength-$5$ orthogonal array** $\mathrm{OA}(q^9, n, q, 5)$ of index $q^4$ formed by the codewords of the dual code $C^\perp = \mathrm{rowspan}(H)$.

This release provides three explicit, independently verified $5$-general sets in $\mathrm{PG}(8, 7)$, $\mathrm{PG}(8, 8)$, and $\mathrm{PG}(8, 9)$, improving **19 live entries** in Markus Grassl's *Bounds on the Minimum Distance of Linear Codes* (`codetables.de`, snapshot 2026-12-13):

- **$\mathrm{PG}(8, 7)$ ($n = 75$):** An explicit $75$-point $5$-general set yielding a **`[75, 66, 6]_7`** linear code (plus 7 shortened distance-$6$ codes down to `[68, 59, 6]_7`) and **`OA(7^9, 75, 7, 5)`**, establishing **$m_4(8, 7) \ge 75$** and improving the live `codetables.de` lower bound of $67$ (`Gra`, last modified 2006-12-22) by **$+8$**.
- **$\mathrm{PG}(8, 8)$ ($n = 80$):** An explicit $80$-point $5$-general set yielding a **`[80, 71, 6]_8`** linear code (plus 6 shortened distance-$6$ codes down to `[74, 65, 6]_8`) and **`OA(8^9, 80, 8, 5)`**, establishing **$m_4(8, 8) \ge 80$** and improving the live `codetables.de` lower bound of $73$ (`DaH`, last modified 2007-07-31) by **$+7$**.
- **$\mathrm{PG}(8, 9)$ ($n = 93$):** An explicit $93$-point $5$-general set yielding a **`[93, 84, 6]_9`** linear code (plus 3 shortened distance-$6$ codes down to `[90, 81, 6]_9`) and **`OA(9^9, 93, 9, 5)`**, establishing **$m_4(8, 9) \ge 93$** and improving the live `codetables.de` lower bound of $89$ (`Gra`, last modified 2006-05-02) by **$+4$**.

No claim of global optimality or completeness in $\mathrm{PG}(8, q)$ is made; upper bounds on $m_4(8, q)$ remain open for all three fields.

## Verified Metrics and Live Prior-Art Comparison

All values below are generated programmatically from [`codes/index.json`](codes/index.json) and checked against live `codetables.de` bounds (accessed 2026-12-13):

| Space | Linear Code | Strength-5 OA | This Release ($n$) | Live `codetables.de` LB ($d=6$) | Live `codetables.de` $d$ at $[n, n-9]_q$ | Rao Sphere-Packing UB ($n$) | $\Delta$ vs `codetables.de` | $\binom{n}{5}$ Quintuples Certified | $\binom{n}{3}(q-1)^2$ Plane Combos Verified |
|---|---|---|---:|---:|:---:|---:|---:|---:|---:|
| `PG(8, 7)` | `[75, 66, 6]_7` | `OA(7^9, 75, 7, 5)` | **75** | 67 | 5-7 | 567 | **+8** | 17,259,390 | 2,430,900 |
| `PG(8, 8)` | `[80, 71, 6]_8` | `OA(8^9, 80, 8, 5)` | **80** | 73 | 5-7 | 828 | **+7** | 24,040,016 | 4,025,840 |
| `PG(8, 9)` | `[93, 84, 6]_9` | `OA(9^9, 93, 9, 5)` | **93** | 89 | 5-7 | 1161 | **+4** | 51,971,283 | 8,305,024 |

*(Note: On `codetables.de`, the linear-code tables terminate at $n = 100$ for $\mathbb{F}_7$ and $n = 130$ for $\mathbb{F}_8, \mathbb{F}_9$, where the listed upper bound on $d$ is still $\ge 7$; the column "Rao Sphere-Packing UB" gives the classical Rao bound $1 + n(q-1) + \binom{n}{2}(q-1)^2 + \binom{n-1}{2}(q-1)^3 \le q^9$ for strength-$5$ orthogonal arrays / $d = 6$ at redundancy $r = 9$.)*

### Induced Shortened Code Improvements on `codetables.de`

For each space, deleting trailing coordinates from $C$ preserves redundancy $r = 9$ and $d \ge 6$. Moreover, each explicit weight-$6$ codeword recorded in `codes/*.json` is supported strictly within the shortest improved prefix, proving exact minimum distance $d = 6$ tightly across all 19 improved entries:

| Shortened Codes | Derivation | Live `codetables.de` Bounds ($d$) | Verified $d$ (New Interval) |
|---|---|:---:|---|
| `[68, 59, 6]_7` .. `[74, 65, 6]_7` (7 codes) | Shortening of `[75, 66, 6]_7` (trailing columns) | `5–7` | **6** (`6–7`) |
| `[74, 65, 6]_8` .. `[79, 70, 6]_8` (6 codes) | Shortening of `[80, 71, 6]_8` (trailing columns) | `5–7` | **6** (`6–7`) |
| `[90, 81, 6]_9` .. `[92, 83, 6]_9` (3 codes) | Shortening of `[93, 84, 6]_9` (trailing columns) | `5–7` | **6** (`6–7`) |

## Field Conventions

- **$\mathbb{F}_7$:** Prime field $\mathbb{Z}/7\mathbb{Z}$ with elements $\{0, 1, 2, 3, 4, 5, 6\}$.
- **$\mathbb{F}_8$:** Constructed as $\mathbb{F}_2[a]/(a^3 + a + 1)$ (Conway polynomial). Integers $v \in \{0, \dots, 7\}$ encode $v = v_0 + 2v_1 + 4v_2 \leftrightarrow v_0 + v_1 a + v_2 a^2$ with $v_0, v_1, v_2 \in \mathbb{F}_2$.
- **$\mathbb{F}_9$:** Constructed as $\mathbb{F}_3[w]/(w^2 + 2w + 2)$ (Conway polynomial, so $w^2 = w + 1$, matching `codetables.de`). Integers $v \in \{0, \dots, 8\}$ encode $v = v_0 + 3v_1 \leftrightarrow v_0 + v_1 w$ with $v_0, v_1 \in \mathbb{F}_3$.

## Independent Verification

### 1. Zero-Dependency Python Verifier

Run the standalone Python verifier (requires only the Python 3 standard library):

```bash
python3 verify_5general_codes.py
```

The verifier independently checks:
1. All finite-field axioms exhaustively for $\mathbb{F}_7$, $\mathbb{F}_8 = \mathbb{F}_2[a]/(a^3 + a + 1)$, and $\mathbb{F}_9 = \mathbb{F}_3[w]/(w^2 + 2w + 2)$.
2. Canonical projective normalization (leading nonzero coordinate $= 1$) and distinctness of all $n$ columns of $H$.
3. Full spanning rank $\mathrm{rank}_{\mathbb{F}_q}(H) = 9$ for each full matrix and every shortened prefix.
4. **Exact $5$-generality certification** ($d(C) \ge 6$):
   - Disjointness of all $\binom{n}{2}(q - 1)$ normalized secant-line points ($16,650$, $22,120$, and $34,224$ secants) from $S$ and from one another (certifying $d(C) \ge 5$).
   - Exact disjointness of all $\binom{n}{3}(q - 1)^2$ non-degenerate $3$-point plane combinations ($2,430,900$, $4,025,840$, and $8,305,024$) from all nonzero scalar multiples of $S \cup \mathrm{SEC}(S)$, which is mathematically equivalent to every one of the $17,259,390$, $24,040,016$, and $51,971,283$ column quintuples having rank $5$ over $\mathbb{F}_q$.
5. Explicit weight-$6$ codewords in $\ker(H)$ supported strictly within the shortest improved prefixes, proving $d(C) = 6$ tightly for all 19 full and shortened codes.
6. Systematic generator matrix $G$ satisfying $\mathrm{rank}(G) = k$ and $G H^T = 0$.
7. Three fail-closed mutation controls (dependent $5$-tuple injection triggering the $5$-generality check, coplanar $4$-tuple injection triggering the secant check, and duplicate-point injection triggering the distinctness check), verifying all three are rejected.

### 2. Independent Magma Script

```bash
magma verify_magma.m
```

Constructs each linear code directly over `GF(7)`, `ext<GF(2) | x^3 + x + 1>`, and `ext<GF(3) | x^2 + 2*x + 2>` from the explicit $9 \times n$ parity-check matrices and asserts `Length(C)`, `Dimension(C)`, and `MinimumDistance(C) eq 6` for both the full codes and the boundary shortened codes (`[68, 59, 6]_7`, `[74, 65, 6]_8`, and `[90, 81, 6]_9`, which by monotonicity of shortening certifies $d = 6$ for all intermediate lengths).

## Repository Contents

- [`codes/index.json`](codes/index.json) — Master index of parameters, exact verified counts, and live `codetables.de` baselines.
- [`codes/pg8_7_n75.json`](codes/pg8_7_n75.json) — Explicit $9 \times 75$ parity-check matrix and $75$-point $5$-general set in $\mathrm{PG}(8, 7)$.
- [`codes/pg8_8_n80.json`](codes/pg8_8_n80.json) — Explicit $9 \times 80$ parity-check matrix and $80$-point $5$-general set in $\mathrm{PG}(8, 8)$.
- [`codes/pg8_9_n93.json`](codes/pg8_9_n93.json) — Explicit $9 \times 93$ parity-check matrix and $93$-point $5$-general set in $\mathrm{PG}(8, 9)$.
- [`verify_5general_codes.py`](verify_5general_codes.py) — Standalone zero-dependency Python verifier.
- [`verify_magma.m`](verify_magma.m) — Standalone Magma verification script.
- [`SHA256SUMS`](SHA256SUMS) — Cryptographic checksums for all bundle files.

## References

1. M. Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, online database at `https://www.codetables.de` (accessed 2026-12-13). Live baseline entries verified:
   - `[67, 58, 6]_7` (`Gra`, last modified 2006-12-22): `https://www.codetables.de/BKLC/BKLC.php?q=7&n=67&k=58`
   - `[68, 59]_7` .. `[75, 66]_7` (live `d = 5..7`): `https://www.codetables.de/BKLC/BKLC.php?q=7&n=75&k=66`
   - `[73, 64, 6]_8` (`DaH`, last modified 2007-07-31): `https://www.codetables.de/BKLC/BKLC.php?q=8&n=73&k=64`
   - `[74, 65]_8` .. `[80, 71]_8` (live `d = 5..7`): `https://www.codetables.de/BKLC/BKLC.php?q=8&n=80&k=71`
   - `[89, 80, 6]_9` (`Gra`, last modified 2006-05-02): `https://www.codetables.de/BKLC/BKLC.php?q=9&n=89&k=80`
   - `[90, 81]_9` .. `[93, 84]_9` (live `d = 5..7`): `https://www.codetables.de/BKLC/BKLC.php?q=9&n=93&k=84`
2. R. Daskalov and P. Hristov, *New One-Generator Quasi-Cyclic Codes over GF(7)*, preprint, October 2001 (`DaH` citation in `codetables.de`).
3. A. S. Hedayat, N. J. A. Sloane, and J. Stufken, *Orthogonal Arrays: Theory and Applications*, Springer Series in Statistics, Springer-Verlag, New York, 1999.
4. J. Bierbrauer and Y. Edel, *Extending and lengthening BCH-codes*, Finite Fields and Their Applications 3 (1997), 314–333.

## License

Released under the MIT License; see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T14:26:38Z`
- **Strongest Prior Published Record Checked:** Grassl codetables.de (accessed 2026-12-13): the longest known codes with redundancy 9 and d=6 are [67,58,6]_7 (Gra, 2006-12-22), [73,64,6]_8 (DaH cyclic code, 2007-07-31) and [89,80,6]_9 (Gra, 2006-05-02). The tables give d in 5–7 for [68..75]_7, [74..80]_8 and [90..93]_9. None of the literature I searched (arXiv 2611.14433, 1212.5197, the 4-general-set papers, Bierbrauer–Edel BCH extensions) has longer [n,n-9,6]_q codes for q=7,8,9.
- **Live External Sources Checked:**
  - https://www.codetables.de/BKLC/BKLC.php?q=7&n=67&k=58 (LB 6, Gra, 2006-12-22)
  - https://www.codetables.de/BKLC/BKLC.php?q=7&n=68&k=59 (LB 5, UB 7)
  - https://www.codetables.de/BKLC/BKLC.php?q=7&n=75&k=66 (LB 5, UB 7)
  - https://www.codetables.de/BKLC/BKLC.php?q=8&n=73&k=64 (LB 6, DaH cyclic [73,64,6], 2007-07-31)
  - https://www.codetables.de/BKLC/BKLC.php?q=8&n=74&k=65 (LB 5, UB 7)
  - https://www.codetables.de/BKLC/BKLC.php?q=8&n=80&k=71 (LB 5, UB 7)
  - https://www.codetables.de/BKLC/BKLC.php?q=9&n=89&k=80 (LB 6, Gra, 2006-05-02)
  - https://www.codetables.de/BKLC/BKLC.php?q=9&n=90&k=81 (LB 5, UB 7)
<!-- VERIFYHASH_PRIOR_ART_END -->
