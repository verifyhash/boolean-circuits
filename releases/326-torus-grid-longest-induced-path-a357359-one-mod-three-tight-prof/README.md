# A sharper upper bound for induced paths in the n X n torus grid, n = 1 (mod 3)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25235198.svg)](https://doi.org/10.5281/zenodo.25235198)

Let a(n) be the maximum number of nodes in an induced (chordless) path in the n X n torus grid graph (OEIS A357359).

**Theorem.** For every n >= 7 with n = 1 (mod 3),

    a(n) <= 2n(n-1)/3 - 1 + floor((2n+1)/5).

| n | OEIS A357359 | upper bound from OEIS | earlier VerifyHash bound | upper bound here | lower bound (file in `sets/`) |
|---|---|---|---|---|---|
| 19 | no term | 240 | 235 | **234** | 227 |
| 28 | no term | 522 | 515 | **514** | 503 |
| 31 | no term | 640 | 632 | **631** | 619 |
| 34 | no term | 770 | 761 | **760** | 747 |
| 46 | no term | 1410 | 1398 | **1397** | 1379 |

Prior art: https://oeis.org/A357359, retrieved 2026-12-15T08:12:32Z. Its data are a(3..9) = 5, 8, 14, 21, 28, 39, 50, and it gives a(n) <= (2n^2-1)/3.
The earlier VerifyHash bound has floor((2n+4)/5) in place of floor((2n+1)/5) (dataset torus-grid-longest-induced-path-a357359-one-mod-three-upper).
The improvement over it is exactly one cell, for n = 1, 3, 4 (mod 5); for n = 0, 2 (mod 5) the two bounds are equal. Steps 1 and 2 below repeat
that dataset's argument; steps 3 to 6 are new. The lower bounds 2n(n-1)/3 - 1 and their path files come from other earlier VerifyHash datasets.
No exact value is claimed. For n = 10 and 13 earlier VerifyHash datasets have the exact values 59 and 103, which are smaller than this bound.

## Proof

Let n = 3m + 1 >= 7, and take an induced path with k >= 2 cells. Rows are cyclic. In row r let e_r be the number of empty cells, rho_r the number of
horizontal runs of filled cells, h_r the number of horizontally adjacent empty pairs, v_r the number of columns in which rows r and r+1 are both empty
(a *vertical pair at the interface r|r+1*), and t_r the number of path ends. No row is full, since a full row is a cycle, so rho_r = e_r - h_r.
Put R_r = rho_r - m, g_r = e_r - m = R_r + h_r, H = sum h_r, V = sum v_r, A = sum R_r.

**1. Two facts.** Counting degrees in row r (n - e_r - rho_r horizontal path edges, n - e_r - e_(r+1) + v_r path edges to row r+1) gives

    v_(r-1) + v_r + t_r = 2g_r + g_(r-1) + g_(r+1) + 2R_r - 2.        (1)

Also |R_(r+1) - R_r| <= v_r (run lemma): an inner cell of a run already has two neighbours, so it faces an empty cell. So the empty cells of row r+1 that
face a given run of row r are contiguous, and all but v_r empty cells of row r+1 lie in at most rho_r blocks. A block of b cells contains b - 1 pairs, so
h_(r+1) >= e_(r+1) - v_r - rho_r, that is rho_(r+1) <= rho_r + v_r. The other inequality follows by symmetry.

**2. Excess.** Let K be the set of rows with R_r >= 1. Call the rows *mixed* if K is neither empty nor everything. Then K splits into maximal cyclic intervals,
separated by *gaps*. Sum (1) over an interval i..j of K and add v_(i-1) + v_j. Summing over all intervals gives

    2V + 2 = 4A + D,

where D is the sum of these terms, all >= 0 (for the brackets by the run lemma):

- for a row r of K: c_r h_r with c_r = 4 minus the number of sides on which r borders a gap, so c_r >= 2; and 2(R_r - 1);
- for every place where a row a of a gap borders a row b of K: the bracket h_a + (R_a - R_b + v_ab), where v_ab is the v-value between them;
- for a row of a gap: -4R_r and t_r; for an interface between two rows of a gap: 2v_r.

D is even. If K is everything, (1) gives 2V + 2 = 4 sum(g_r) + 2A - 2n >= 4A. So V >= 2A - 1 whenever K is not empty.

**3. Mixed rows have V >= 2A.** Suppose D = 0. Then all listed terms are 0: h = 0 in K, R = 0 in gaps, gap rows bordering K have h = 0, no ends and no v inside gaps, and
v_ab = R_b. Let a be a gap row next to the row b of K, and let x be the row on its other side. By (1), R_b + v_ax = R_b + g_x - 2. If x is in K, then v_ax = g_x = R_x, a
contradiction. So x is in the gap, v_ax = 0 and g_x = h_x = 2; hence x does not border K, and (1) for x gives 0 = 4 + g_y - 2 with g_y >= 0 for the next row y, a
contradiction.

**4. Tight profiles.** Suppose the rows are mixed, V = 2A (so D = 2), A >= 2 and n - A >= 7. We show: K is one
interval of A rows with R = 1, and in the single gap all rows have R = 0 and no ends, no interface inside the gap has a vertical pair, and h = 1, 0, 1, 0, ..., 0, 1.

Gap rows have R = 0, as -4R <= 2. *Suppose h_r > 0 for some r in K.* Then c_r h_r = 2, so h_r = 1, {r} is an interval of K by itself, R_r = 1, and all other terms of D are 0. If K had another interval,
it has h = 0, and step 3 applied to a gap row a next to it gives a contradiction again (if x is in K, then (1) reads v_ax = g_x - 2 <= R_x - 1, but v_ax = R_x). So K = {r} and
A = 1, against A >= 2. *So h = 0 on K.*

Every gap contributes at least 2 to D:

- Gap of one row a between b and b' (possibly b = b'). By (1), v_ab + v_ab' + t_a = 2h_a + R_b + R_b' - 2, so its terms add to 2h_a + (2h_a - 2) = 4h_a - 2, which is even, >= 0 and not 0.
- Longer gap. If both brackets are >= 1 this is clear. Otherwise some bracket is 0, say at a next to b. With x the next row of the gap, (1) gives v_ax + t_a = g_x - 2, so h_x >= 2. If x borders
  K, its bracket is >= 2. If not, let y be the row after x; (1) for x gives v_ax + v_xy + t_x = 2h_x + g_y - 2 >= 2, and the gap contributes at least 2v_ax + 2v_xy + t_x >= 2.

So there is exactly one gap, it contributes exactly 2, and all terms from K are 0: K is one interval with R = 1 and h = 0, so it has A rows and the gap has n - A >= 7 rows.

- *Some bracket is 0.* With a, x, y as above, x cannot border K (the gap is longer than 2), so 2(v_ax + v_xy) + t_x <= 2 and v_ax + v_xy + t_x >= 2h_x - 2 + g_y >= 2. This forces
  v_ax = v_xy = 0, t_x = 2, h_x = 2, g_y = 0, and every other term is 0. Now (1) for y gives g = 0 for the next row z, (1) for z gives g = 2 for the next row w, and (1) for w reads
  0 = 4 + 0 + g - 2 with g >= 0, a contradiction. (The rows a, x, y, z, w do not include the last row of the gap, as the gap has at least 7 rows.)
- *So both brackets are 1*, and there are no ends and no vertical pairs inside the gap. Let a border b in K, R_b = 1. If h_a = 0, then v_ab = 2 and (1) gives 2 = 1 + g_x - 2, g_x = 3, and then
  (1) for x reads 0 = 6 + g_y - 2, a contradiction. So h_a = 1 and v_ab = 1, and (1) gives g_x = 0. From then on (1) reads g_(r+1) = 2 - 2g_r - g_(r-1), which gives 1, 0, 1, 0, ...
  until the last row of the gap, which has h = 1 by the same argument from the other side.

**5. Drift.** Let rows r, r+1, r+2 lie in a gap as in step 4, with h = 1, 0, 1. Let the empty pair of row r be in columns p, p+1 and that of row r+2 in columns q, q+1. Then
q = p + 1 or q = p - 1, and the same sign occurs for the rows r+2, r+3, r+4 if these are in the gap too.

Proof. *No run in these rows has length 1.* Such a cell z is no end, so the cells above and below it are filled. At least one of these two lies in a gap row across an interface inside the gap; call it z'. It has at most one
filled neighbour other than z, so one of its left and right neighbours is empty, and that one and the empty cell beside z form a vertical pair inside the gap, a contradiction.

Row r has 2m filled cells in m runs, so all its runs have length 2; they are [p+2,p+3], [p+5,p+6], ..., [p-2,p-1], separated by single empty cells. Row r+1 has 2m+1 filled cells in m runs: one run
of length 3 and m-1 of length 2. Each cell of a run of length 2 has exactly one filled vertical neighbour. The two are not on the same side, since a filled 2 X 2 block is a cycle. So above each run of row r
exactly one cell is filled, the left or the right one. All cells above empty cells of row r are filled, in particular those in columns p and p+1. If the left cell is chosen for one run, then it is also chosen for the next
run to the right (up to the last run [p-2,p-1]), since otherwise the filled cell between them would be a run of length 1. So the right cell is chosen for the first i runs and the left one for the other m-i.
If 0 < i < m, then columns p and p+1 form a run of length 2 in row r+1 with both cells below empty, so both cells above are filled, a 2 X 2 block. So i = 0 or i = m. Let i = 0; the other case is the mirror image.

Row r+1 now has the run p, p+1, p+2, and its other runs are [p+4,p+5], ..., [p-3,p-2], each with the right cell over a filled cell. So the left cells of these runs have their filled neighbour above and the right ones do not.
The cell p+2 lies over a filled cell, so the cell above it is empty; the cell above p+1 is empty; the cell above p is filled. So the empty pair of row r+2 is p+1, p+2, and q = p + 1. Moreover in row r+2 the first run is
[p+3,p+4], its right cell lies over a filled cell, and so its left cell is the one continued upwards. This is the case i = 0 again for row r+2, so the sign is kept.

**6. Conclusion.** Let B be the analogue of A for columns. Exchanging rows and columns exchanges H and V. The numbers of horizontal and vertical runs add to 2k - (k-1) = k + 1, so k + 1 = 2nm + T
with T = A + B, and counting the 2n^2 torus edges by empty ends gives H + V = 2n^2 - 3k - 1 = 2n + 2 - 3T. It remains to show T <= (2n+1)/5. Moreover, summing (1) over all rows gives
V + 1 = 2H + 3A - n, and in the same way H + 1 = 2V + 3B - n; so V - H = A - B and

    V = n + 1 - A - 2B,    H = n + 1 - 2A - B.        (2)

- *Every row has R >= 1.* Then A >= n and 2n + 2 - 3T >= V >= 2A - 1 >= 2n - 1, so T <= 1. The same holds if this happens for columns.
- *No row has R >= 1.* Then A <= 0. If B <= 0, T <= 0. Otherwise H >= 2B - 1, and (2) gives 3B <= n + 2 - 2A, so T <= (n + 2 + A)/3 <= (n+2)/3 <= (2n+1)/5, as n >= 7. The same holds for columns.
- *Rows and columns are both mixed.* Then V >= 2A and H >= 2B by step 3, so 2n + 2 - 3T >= 2T, that is 5T <= 2n + 2. Suppose equality holds. Then V = 2A and H = 2B, and (2) gives
  3A + 2B = 2A + 3B = n + 1, so A = B = (n+1)/5 >= 8/5, hence A >= 2 and n = 5A - 1. As n - A = 4A - 1 >= 7, step 4 holds
  for the rows, and likewise for the columns. The gap of rows has 4A - 1 rows, and its rows number 1, 3, 5, ..., 4A - 1 contain one horizontal empty pair each, 2A in total. By step 5 they lie at 2A consecutive, and as 2A < n
  different, interfaces between columns. By step 4 for the columns, no interface inside the gap of columns has a horizontal pair, so all of them are among the A + 1 interfaces that touch the A special columns.
  So 2A <= A + 1, against A >= 2. Hence 5T <= 2n + 1.

So T <= floor((2n+1)/5) in all cases, and k = 2nm - 1 + T. QED

## Files

- `sets/nN.txt`: an induced path with 2N(N-1)/3 - 1 cells, one "row column" pair per line, in path order, 0-based.
- `verify_torus_one_mod_three_tight.py`: the verifier (Python 3, standard library only).

## Verification

    python3 verify_torus_one_mod_three_tight.py

It checks every path file over all pairs of cells and confirms that damaged copies are rejected. It tests the run lemma on all admissible pairs of rows for n <= 8, lists all mixed row profiles with
D <= 2 for n <= 13 and compares them with steps 3 and 4, checks step 5 on all stacks of five rows for n = 7, 10, 13, checks the identities and inequalities on all induced paths for n = 4 and on 2000 further ones for
n = 7 to 19, and the final arithmetic for n <= 3000. The bound for all n rests on the written proof above; these tests are a cross-check.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T11:25:36Z`
- **Strongest Prior Published Record Checked:** OEIS A357359 (https://oeis.org/A357359) lists exact values only for a(3..9) = 5, 8, 14, 21, 28, 39, 50 and general upper bound a(n) <= floor((2n^2-1)/3) (matching the induced-forest bound n^2 - ceil((n^2+2)/3) = (2n^2-2)/3 for n = 1 mod 3 from Pike & Zou, 'Decycling Cartesian Products of Two Cycles', SIAM J. Discrete Math. 2005, https://doi.org/10.1137/S0895480103425013); an earlier VerifyHash dataset (torus-grid-longest-induced-path-a357359-one-mod-three-upper) gave 2n(n-1)/3 - 1 + floor((2n+4)/5), which this theorem strictly beats by 1 for all n = 1 (mod 3) with n = 1, 3, 4 (mod 5).
- **Live External Sources Checked:**
  - https://oeis.org/A357359
  - https://oeis.org/search?q=id:A357359&fmt=json
  - https://oeis.org/A357358
  - https://oeis.org/A331968
  - https://doi.org/10.1137/S0895480103425013
  - https://arxiv.org/abs/2301.01152
  - https://arxiv.org/abs/2610.20034
  - https://arxiv.org/abs/2611.26640
<!-- VERIFYHASH_PRIOR_ART_END -->
