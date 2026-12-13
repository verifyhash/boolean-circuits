#!/usr/bin/env python3
"""Exact verifier for straight-line drawings of K_53 and K_55 (standard library only).

For each point file in graphs/ (one "x y" integer pair per line) it checks, with exact
integer arithmetic only:
  1. the expected number of points, all distinct;
  2. general position: every one of the C(n,3) triples has a non-zero orientation determinant;
  3. the number of crossings of the straight-line drawing of K_n, counted directly as the number
     of pairs of vertex-disjoint segments that properly intersect;
  4. the same number recomputed independently from the left-count identity
     cr = C(n,4) - n*C(n-1,3) + sum over ordered pairs (q,r) of C(L(q,r),2),
     where L(q,r) is the number of points strictly left of the ray q->r;
  5. equality with the claimed value and strict inequality against the prior tabled bound.
Fail-closed mutation tests: a duplicated point and an inserted collinear triple must be rejected,
and moving one point across a line spanned by two other points must break the equality check.
"""
import os, sys
from itertools import combinations
from math import comb

CLAIMS = [  # file, n, claimed crossings, prior tabled upper bound
    ("k53_107341.txt", 53, 107341, 107343),
    ("k55_125195.txt", 55, 125195, 125199),
]

def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def check_general(pts, n):
    if len(pts) != n:
        raise ValueError("wrong number of points")
    if len(set(pts)) != n:
        raise ValueError("duplicate point")
    for a, b, c in combinations(pts, 3):
        if orient(a, b, c) == 0:
            raise ValueError("collinear triple")

def crossings_direct(pts):
    n = len(pts)
    segs = list(combinations(range(n), 2))
    total = 0
    for i in range(len(segs)):
        a, b = segs[i]
        pa, pb = pts[a], pts[b]
        side = [orient(pa, pb, p) > 0 for p in pts]
        for j in range(i + 1, len(segs)):
            c, d = segs[j]
            if c == a or c == b or d == a or d == b:
                continue
            if side[c] != side[d]:
                pc, pd = pts[c], pts[d]
                if (orient(pc, pd, pa) > 0) != (orient(pc, pd, pb) > 0):
                    total += 1
    return total

def crossings_leftcount(pts):
    n = len(pts)
    s = 0
    for q in range(n):
        for r in range(n):
            if r == q:
                continue
            l = sum(1 for t in range(n) if t != q and t != r and orient(pts[q], pts[r], pts[t]) > 0)
            s += l * (l - 1) // 2
    return comb(n, 4) - n * comb(n - 1, 3) + s

def verify(pts, n, claimed, prior, fast=False):
    check_general(pts, n)
    c2 = crossings_leftcount(pts)
    if not fast:
        c1 = crossings_direct(pts)
        if c1 != c2:
            raise ValueError("counting methods disagree")
    if c2 != claimed:
        raise ValueError("count %d differs from claimed %d" % (c2, claimed))
    if not claimed < prior:
        raise ValueError("not below the prior bound")
    return c2

def rejected(pts, n, claimed, prior):
    try:
        verify(pts, n, claimed, prior, fast=True)
    except ValueError:
        return True
    return False

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for name, n, claimed, prior in CLAIMS:
        with open(os.path.join(here, "graphs", name)) as f:
            pts = [tuple(int(v) for v in line.split()) for line in f if line.strip()]
        got = verify(pts, n, claimed, prior)
        print("K_%d: %d points in general position, %d crossings (two exact counts agree), prior bound %d"
              % (n, n, got, prior))
        # mutation 1: duplicate point
        m = list(pts); m[1] = m[0]
        assert rejected(m, n, claimed, prior), "duplicate point accepted"
        # mutation 2: collinear triple
        m = list(pts); m[2] = (2 * m[1][0] - m[0][0], 2 * m[1][1] - m[0][1])
        assert rejected(m, n, claimed, prior), "collinear triple accepted"
        # mutation 3: move one point across a line spanned by two others
        tested = 0
        for p, a, b in ((0, 1, 2), (5, 9, 17), (n - 1, 3, n // 2), (n // 3, n - 2, 7)):
            m = list(pts)
            m[p] = (m[a][0] + m[b][0] - m[p][0], m[a][1] + m[b][1] - m[p][1])
            assert orient(pts[a], pts[b], pts[p]) * orient(m[a], m[b], m[p]) < 0
            assert rejected(m, n, claimed, prior), "moved point accepted"
            tested += 1
        # mutation 4: wrong claimed value
        assert rejected(pts, n, claimed - 1, prior) and rejected(pts, n, claimed + 1, prior)
        print("  mutation tests rejected (duplicate, collinear, %d moved points, wrong value)" % tested)
    print("[VERIFY PASS]")

if __name__ == "__main__":
    main()
