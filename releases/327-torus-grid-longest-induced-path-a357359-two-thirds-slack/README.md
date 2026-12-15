# A sharper upper bound for induced paths in the n X n torus grid, n divisible by 3

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25235259.svg)](https://doi.org/10.5281/zenodo.25235259)

Let a(n) be the maximum number of nodes in an induced (chordless) path in the n X n torus grid graph (OEIS A357359).

**Theorem.** For every n >= 4, a(n) <= floor((6n^2 - 2n + 3)/9). For n divisible by 3 this says

    a(n) <= 2n^2/3 - ceil((2n-3)/9).

The general bound given in OEIS is floor((2n^2-1)/3) = 2n^2/3 - 1. The new bound is strictly below it for every n >= 9 divisible by 3, by about 2n/9 cells.

| n | OEIS A357359 | upper bound from OEIS | earlier VerifyHash bound | upper bound here | lower bound (file in `sets/`) |
|---|---|---|---|---|---|
| 24 | no term | 383 | 381 | **379** | 375 |
| 27 | no term | 485 | 482 | **480** | 476 |
| 30 | no term | 599 | 596 | **593** | 589 |
| 33 | no term | 725 | 722 | **719** | 714 |
| 36 | no term | 863 | 859 | **856** | 851 |
| 39 | no term | 1013 | 1009 | **1005** | 1000 |
| 42 | no term | 1175 | 1171 | **1167** | 1161 |
| 45 | no term | 1349 | 1344 | **1340** | 1334 |
| 48 | no term | 1535 | 1530 | **1525** | 1519 |

Prior art: https://oeis.org/A357359, retrieved 2026-12-15T08:08:22Z. Its data are a(3..9) = 5, 8, 14, 21, 28, 39, 50.
The earlier VerifyHash bound is 2n^2/3 - ceil((n+3)/9), from the dataset torus-grid-longest-induced-path-a357359-multiples-of-three-upper. Its clean-row
and staircase argument is repeated here; the treatment of edges charged twice is new.
Only the upper bounds are new. The lower bounds (2n-3)(n+1)/3 and their path files come from another earlier VerifyHash dataset.
No exact value is claimed. For n = 12, 15, 18, 21 earlier VerifyHash datasets have exact values, which are smaller than this bound.
For n not divisible by 3 the bound also holds, but earlier VerifyHash datasets have stronger ones for larger n.

## Proof

Let n >= 4 and take an induced path with k >= 2 cells (filled cells; the others are empty). Rows and columns are cyclic.
Let H and V be the numbers of horizontal and vertical edges of the torus with both ends empty, and S = H + V. Counting edge-ends at
filled cells, 4k - 2(k-1) = 2k + 2 edges join a filled and an empty cell, so 4(n^2 - k) = 2k + 2 + 2S, that is S = 2n^2 - 3k - 1.

**It is enough to show S >= (2n-6)/3**, since then 3k <= 2n^2 - 1 - (2n-6)/3, that is k <= (6n^2 - 2n + 3)/9.

**Clean rows.** Call a row clean if every empty cell in it has four filled neighbours, and every filled cell in it has exactly two. Exchanging
rows and columns if needed, let V <= H. For row r add the number of horizontal empty-empty edges in it, the number of vertical
empty-empty edges that touch it, and the number of path ends in it. Over all rows these add to H + 2V + 2 <= 3S/2 + 2. If
S < (2n-6)/3, this is less than n - 1, so some row has sum 0 and is clean. It remains to show that S >= (2n-6)/3 whenever a clean row exists.

**Runs.** Let row r be clean. It is not full, as a full row is a cycle. Its empty cells are isolated, so they split it into runs of
L_1, ..., L_c filled cells with sum (L_i + 1) = n. Let x be a filled cell of the row.

- No run has length 1: the two filled neighbours of x would be the cells above and below it. The cells left and right of x are empty, so the
  cells above those are filled. Then the cell above x has three filled neighbours, which is impossible.
- So L_i >= 2. An inner cell of a run has empty cells above and below it. An end cell of a run has exactly one filled vertical
  neighbour. If L_i = 2, the two end cells have theirs on opposite sides, since otherwise a 2 X 2 block is filled, which is a 4-cycle.

**Charges.** Each edge has two sides, the directions perpendicular to it; a side of the edge ab faces the two cells next to a and b in that
direction. We charge 2(L_i - 1) sides of empty-empty edges to every run, and show that no side is charged twice.

*Type 1.* Take the L_i cells above the run and the L_i cells below it. Exactly two of these cells are filled, next to the two ends of the run. So
among the horizontal edges inside these two blocks, exactly 2(L_i - 2) are empty-empty: if the filled cells are on the same side, (L_i - 3) + (L_i - 1),
and otherwise (L_i - 2) + (L_i - 2); for L_i = 2 there are none. Charge the side of each that faces row r.

*Type 2.* Let x be an end cell of the run, t = -1 if it is the left end and t = +1 if it is the right end, and let s = -1 or +1 be
the vertical direction to its filled vertical neighbour. Let w_0 be the neighbour of x inside the run, w_1 = x, and continue with steps that are alternately
vertical by s and horizontal by t: w_2 = w_1 + s, w_3 = w_2 + t, w_4 = w_3 + s, and so on. These cells form a staircase that closes after
2n steps, so w_(2n) = w_0. The cells w_0, w_1, w_2 are filled, and w_3 is filled because it lies next to the empty cell that ends the run.
Not all w_i are filled, as the staircase is a cycle. Let w_j be the first empty one, so 4 <= j <= 2n - 1. Let d be the step from w_(j-1) to w_j, and d' the step from
w_(j-2) to w_(j-1); the step before that is d again. The cell w_(j-2) has the two filled neighbours w_(j-3) = w_(j-2) - d and w_(j-1), so its neighbour e = w_(j-2) + d is empty.
Now e and w_j = e + d' are adjacent and both empty. Charge the side of this edge that faces w_(j-2) and w_(j-1), that is, the side -d.

**No side is charged twice.**

- *Two charges of type 1.* Different runs have disjoint blocks, the rows r-1 and r+1 are different, and only the side facing row r is used.
- *Type 1 and type 2.* The cells w_2, ..., w_(2n-1) lie outside row r, since w_(2i) and w_(2i+1) lie in row r + is. As 2 <= j-2 < j-1 <= 2n-2, a side charged by type 2 does
  not face two cells of row r. A side charged by type 1 does.
- *Two charges of type 2.* From the edge and its side we recover the end cell x. The side gives -d and the two facing cells p, p'. One of them is w_(j-2), and it has the property that the
  next cell in direction -d, which is w_(j-3), is filled. If both p and p' had this property, a 2 X 2 block would be filled, a 4-cycle. So w_(j-2) and w_(j-1) are
  determined, hence d, d', and from these s and t. Following the staircase backwards from w_(j-1), the first cell in row r is w_1 = x.
  Then x and t determine the run and its end.

**Edges charged on both sides.** In total 2(L_i - 1) sides are charged to run i, but an edge can be charged on both sides. Two charges of type 1
never share an edge. This leaves three cases.

*Case A: type 1 and type 2.* Let the edge lie in row r + u (u = 1 or -1). Its side away from row r is charged by a staircase with d = -u vertical,
so s = -u, and the facing cells lie in row r + 2u = r + (n-2)s. Hence j - 2 = 2(n-2), w_j = w_(2n-2) = w_0 - s - t and e = w_0 - s - 2t.
The type 1 edge therefore lies over the cells w_0 - t and w_0 - 2t of row r, which are filled. So the run of w_1 contains w_1, w_1 - t, w_1 - 2t and w_1 - 3t:
its length is at least 4, and the type 1 edge belongs to the same run.

*Case B: two staircases w and w', last cells w_(j-2) and w'_(j'-2) next to different ends of the edge.* The second staircase arrives with steps -d and -d', so it has (s', t') = (-s, -t),
and w'_(j') = e = w_j - d'.
If d is vertical, then j = 2i, j' = 2i', w_j = w_1 + is + (i-1)t and w'_(j') = w'_1 - i's - (i'-1)t. Comparing rows gives i + i' = n, and comparing
columns gives w'_1 = w_1 - 3t. The cells w_0 = w_1 - t and w'_0 = w'_1 + t = w_1 - 2t are filled. So both staircases start at the two ends of one run of length 4.
If d is horizontal, then j = 2i+1, j' = 2i'+1 with 1 <= i, i' <= n-1, w_j = w_1 + i(s+t) and w'_(j') = w'_1 - i'(s+t) = w_j - s. Comparing rows gives i + i' = n + 1, and comparing
columns gives w'_1 = w_1 + t. But w_1 + t is the empty cell after the run, a contradiction.

*Case C: two staircases, with w_(j-2) and w'_(j'-2) next to the same end a of the edge ab.* Here a = e, b = a + d', w_(j-2) = a - d and w'_(j'-2) = a + d. Let c = a - d' be the cell
on the other side of a. The cell a - d has the two filled neighbours w_(j-3) and w_(j-1) = b - d, so its neighbour c - d is empty. In the same way c + d is empty.

- If c is empty, then ac is a further empty-empty edge. It is not charged at all: a charged side always faces two filled cells, but the sides of ac
  face the pairs (a - d, c - d) and (a + d, c + d), each with an empty cell. The edge ac determines a (its neighbours a - d and a + d are filled, those of c are empty) and so b.
  Different edges ab therefore give different edges ac.
- If c is filled, then a, c - d, c + d are empty, so c is an end of the path, and a is the cell opposite to its only neighbour. This happens for at most two edges ab.

**Conclusion.** Let A, B, C be the numbers of edges in the three cases. The number of charged edges is sum 2(L_i - 1) - A - B - C, and case C gives at least C - 2 further edges. So

    S >= sum 2(L_i - 1) - A - B - 2 = sum (2(L_i - 1) - q_i) - 2,

where q_i counts the edges of cases A and B that belong to run i. Each of the two staircases of a run charges only one side, so q_i <= 2. Also q_i = 0 if L_i <= 3.
Each run satisfies 2(L_i - 1) - q_i >= (2/3)(L_i + 1): for L_i = 2 this is 2 >= 2, for L_i = 3 it is 4 >= 8/3, and for L_i >= 4
it follows from 2L_i - 4 >= (2L_i + 2)/3. As sum (L_i + 1) = n, we get S >= 2n/3 - 2 = (2n-6)/3. QED

For n = 3m the bound (6n^2 - 2n + 3)/9 is 6m^2 - (2m-1)/3, so k <= 2n^2/3 - ceil((2n-3)/9).

## Files

- `sets/nN.txt`: an induced path with (2N-3)(N+1)/3 cells, one "row column" pair per line, in path order, 0-based.
- `verify_torus_two_thirds_slack.py`: the verifier (Python 3, standard library only, under a minute).

## Verification

    python3 verify_torus_two_thirds_slack.py

It checks every path file over all pairs of cells and confirms that damaged copies are rejected. It builds the charges of the proof, sorts the
doubly charged edges into cases A, B, C and checks the claims made in each case, for every clean row and column of the path files, of all induced
paths for n = 4 and 5, and for 12000 further sets with a clean row (disjoint unions of induced paths, n = 5 to 21; there the number of case C
edges with c filled takes the place of the 2). All cases occur in these tests. It also checks the final arithmetic for n <= 3000.
The bound for all n rests on the written proof above; these tests are a cross-check.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T11:26:19Z`
- **Strongest Prior Published Record Checked:** OEIS A357359 (https://oeis.org/A357359, b-file https://oeis.org/A357359/b357359.txt): exact terms end at a(9) = 50 and the strongest general upper bound listed is a(n) <= floor((2n^2 - 1)/3) = 2n^2/3 - 1 for 3|n (matching the torus decycling bound n^2 - ceil((n^2 + 2)/3) of Pike and Zou 2005); README also notes an earlier internal VerifyHash bound of 2n^2/3 - ceil((n + 3)/9), which this theorem strictly improves for all listed n = 24..48.
- **Live External Sources Checked:**
  - https://oeis.org/A357359
  - https://oeis.org/A357359/b357359.txt
  - https://oeis.org/A357358
  - https://oeis.org/A331968
  - https://arxiv.org/abs/2301.01152
  - https://arxiv.org/abs/2505.13640
  - https://arxiv.org/abs/2610.20034
  - https://zenodo.org/api/records?q=A357359&size=20
<!-- VERIFYHASH_PRIOR_ART_END -->
