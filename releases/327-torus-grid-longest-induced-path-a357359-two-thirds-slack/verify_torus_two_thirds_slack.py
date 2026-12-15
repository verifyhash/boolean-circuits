"""Verifier for: (2n-3)(n+1)/3 <= a(n) <= 2n^2/3 - ceil((2n-3)/9), n = 0 (mod 3).

Standard library only. Checks the path files (lower bounds), and tests every step of the written
proof of the upper bound on all induced paths for n = 4, 5 and on many larger sets with a clean row.
"""
import os, random, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = [24, 27, 30, 33, 36, 39, 42, 45, 48]


def fail(m):
    sys.exit("[VERIFY FAIL] " + m)


def low(n):
    return (2 * n - 3) * (n + 1) // 3


def upper(n):
    return (6 * n * n - 2 * n + 3) // 9


def check_path(n, k, P):
    """P is an induced path with k cells: adjacent exactly when consecutive."""
    if len(P) != k or len(set(P)) != k:
        return False
    if any(len(p) != 2 or not all(0 <= x < n for x in p) for p in P):
        return False
    for i in range(k):
        for j in range(i + 1, k):
            dr = (P[i][0] - P[j][0]) % n
            dc = (P[i][1] - P[j][1]) % n
            adj = (dr == 0 and dc in (1, n - 1)) or (dc == 0 and dr in (1, n - 1))
            if adj != (j == i + 1):
                return False
    return True


def nb(p, n):
    r, c = p
    return [((r + 1) % n, c), ((r - 1) % n, c), (r, (c + 1) % n), (r, (c - 1) % n)]


def slack(n, occ):
    """(H, V): horizontal and vertical edges with both ends empty"""
    H = V = 0
    for r in range(n):
        for c in range(n):
            if (r, c) not in occ:
                H += (r, (c + 1) % n) not in occ
                V += ((r + 1) % n, c) not in occ
    return H, V


def clean_rows(n, occ):
    out = []
    for r in range(n):
        ok = True
        for c in range(n):
            d = sum(q in occ for q in nb((r, c), n))
            if d != (2 if (r, c) in occ else 4):
                ok = False
                break
        if ok:
            out.append(r)
    return out


def charge(n, occ, r):
    """Check the statements for clean row r; return the numbers of doubly charged edges by kind."""
    X = lambda p: (p[0] % n, p[1] % n) in occ
    emp = [c for c in range(n) if not X((r, c))]
    if not emp:
        fail("full row")
    sides = {}

    def put(a, b, d, info):
        """charge edge ab on its side in direction d"""
        a = (a[0] % n, a[1] % n)
        b = (b[0] % n, b[1] % n)
        if X(a) or X(b) or b not in nb(a, n):
            fail("charged edge is not empty-empty")
        key = (frozenset((a, b)), d)
        if key in sides:
            fail("edge side charged twice")
        sides[key] = info

    cells = 0
    for i, c0 in enumerate(emp):
        L = (emp[(i + 1) % len(emp)] - c0 - 1) % n if len(emp) > 1 else n - 1
        if L < 2:
            fail("run shorter than 2")
        cells += L + 1
        left, right = c0 + 1, c0 + L
        got = 0
        for s in (1, -1):
            for c in range(left, right):
                if not X((r + s, c)) and not X((r + s, c + 1)):
                    put((r + s, c), (r + s, c + 1), (-s, 0), (1, i))
                    got += 1
        if got != 2 * (L - 2):
            fail("run count")
        for x, t in ((left, -1), (right, 1)):
            vert = [s for s in (1, -1) if X((r + s, x))]
            if len(vert) != 1:
                fail("run end")
            s = vert[0]
            w = [(r, x - t), (r, x)]
            while X(w[-1]):
                a, b = w[-1]
                w.append((a + s, b) if len(w) % 2 == 0 else (a, b + t))
                if len(w) > 2 * n:
                    fail("strand closes")
            j = len(w) - 1
            if j < 4:
                fail("strand too short")
            d = (w[j][0] - w[j - 1][0], w[j][1] - w[j - 1][1])
            e = (w[j - 2][0] + d[0], w[j - 2][1] + d[1])
            put(e, w[j], (-d[0], -d[1]), (2, i, (e[0] % n, e[1] % n)))
    if cells != n or len(sides) != 2 * (n - 2 * len(emp)):
        fail("total")
    # edges charged on both sides
    lens = [(emp[(i + 1) % len(emp)] - c - 1) % n if len(emp) > 1 else n - 1 for i, c in enumerate(emp)]
    by = {}
    for (edge, d), info in sides.items():
        by.setdefault(edge, []).append((d, info))
    loss, extra, kinds = [0] * len(lens), set(), Counter()
    for edge, L in by.items():
        if len(L) == 1:
            continue
        (d, x), (_, y) = sorted(L, key=lambda z: z[1][0])
        if x[0] == 1 and y[0] == 1:
            fail("two charges of type 1 on one edge")
        if x[0] == 1:
            kinds["A"] += 1
            if x[1] != y[1] or lens[y[1]] < 4:
                fail("case A")
            loss[y[1]] += 1
        elif x[2] != y[2]:
            kinds["B"] += 1
            if x[1] != y[1] or lens[x[1]] != 4:
                fail("case B")
            loss[x[1]] += 1
        else:
            kinds["C"] += 1
            a = x[2]
            b, = edge - {a}
            c = ((2 * a[0] - b[0]) % n, (2 * a[1] - b[1]) % n)
            if any(X((c[0] + u * d[0], c[1] + u * d[1])) for u in (1, -1)):
                fail("case C")
            if X(c):
                kinds["end"] += 1
                if sum(X(q) for q in nb(c, n)) > 1:
                    fail("case C, c is not an end")
            else:
                g = frozenset((a, c))
                if g in by or g in extra:
                    fail("extra edge is charged or used twice")
                extra.add(g)
    for L, q in zip(lens, loss):
        if q > (0 if L < 4 else 1 if L == 4 and kinds["A"] == 0 else 2) or 3 * (2 * (L - 1) - q) < 2 * (L + 1):
            fail("loss of a run")
    S = sum(slack(n, occ))
    if S < len(by) + len(extra) or 3 * (S + kinds["end"]) < 2 * n:
        fail("slack bound")
    return kinds


def test_path(n, occ):
    """every statement for an induced path with at least two cells"""
    k = len(occ)
    H, V = slack(n, occ)
    if H + V != 2 * n * n - 3 * k - 1:
        fail("edge count")
    flip = {(c, r) for r, c in occ}
    used = 0
    for o, h, v in ((occ, H, V), (flip, V, H)):
        rows = clean_rows(n, o)
        if h + 2 * v + 2 < n and not rows:
            fail("clean row must exist")
        for r in rows:
            charge(n, o, r)
            used += 1
    if 3 * (H + V) < 2 * n - 6 or k > upper(n):
        fail("bound")
    return used


def all_paths(n):
    """all induced paths starting at (0,0), with at least two cells"""
    out = []

    def go(path, occ):
        if len(path) > 1:
            out.append(frozenset(occ))
        for q in nb(path[-1], n):
            if q not in occ and sum(x in occ for x in nb(q, n)) == 1:
                path.append(q)
                occ.add(q)
                go(path, occ)
                path.pop()
                occ.remove(q)

    go([(0, 0)], {(0, 0)})
    return out


def addable(n, occ, q):
    """occ + q still has degrees at most 2 and no cycle"""
    N = [x for x in nb(q, n) if x in occ]
    if len(N) > 2 or any(sum(y in occ for y in nb(x, n)) > 1 for x in N):
        return False
    if len(N) == 2:
        prev, cur = q, N[0]
        while cur is not None:
            if cur == N[1]:
                return False
            nxt = [y for y in nb(cur, n) if y in occ and y != prev]
            prev, cur = cur, (nxt[0] if nxt else None)
    return True


def sample(n, rng):
    """an induced union of paths in which row 0 is clean, or None"""
    runs = []
    while sum(runs) + len(runs) < n:
        runs.append(rng.choice([2, 2, 2, 2, 2, 3, 3, 4, 5]))
    if sum(runs) + len(runs) != n:
        return None
    tilt = rng.random() < 0.3
    want, ban, c = [], set(), 0
    for L in runs:
        ban.add((0, c))
        want += [(1, c), (n - 1, c)] + [(0, c + i) for i in range(1, L + 1)]
        a = rng.choice([1, n - 1, 1]) if not tilt else 1
        b = n - a if L == 2 or tilt else rng.choice([1, n - 1])
        for i in range(1, L + 1):
            for s in (1, n - 1):
                if (i == 1 and s == a) or (i == L and s == b):
                    want.append((s, c + i))
                else:
                    ban.add((s, c + i))
        c += L + 1
    occ = set()
    for q in want:
        if not addable(n, occ, q):
            return None
        occ.add(q)
    rest = [(r, c) for r in range(2, n - 1) for c in range(n)]
    if rng.random() < 0.3:
        # follow the staircase at the right end of the first run as far as possible
        s, w = (1 if (1, runs[0]) in want else -1), [(0, runs[0])]
        while len(w) < 2 * n:
            a, b = w[-1]
            w.append(((a + s) % n, b) if len(w) % 2 else (a, (b + 1) % n))
        pos = {p: i for i, p in enumerate(w)}
        rest.sort(key=lambda p: (pos.get(p, 2 * n), rng.random()))
    elif rng.random() < 0.5:
        rng.shuffle(rest)
    else:
        u, w = rng.choice([1, -1]), rng.randrange(3)
        rest.sort(key=lambda p: ((p[0] + u * p[1] + w) % 3 == 0, rng.random()))
    for q in rest:
        if q not in ban and addable(n, occ, q):
            occ.add(q)
    return occ


def main():
    for n in SIZES:
        with open(os.path.join(HERE, "sets", "n%d.txt" % n)) as f:
            P = [tuple(map(int, l.split())) for l in f if l.strip()]
        k = low(n)
        if not check_path(n, k, P):
            fail("path file n=%d" % n)
        cells = set(P)
        chord = next(q for q in nb(P[k // 2], n) if q not in cells)
        bad = [P[:-1], P[:-1] + [P[0]], P[:5] + [P[6], P[5]] + P[7:], P[:-1] + [(n, 0)],
               P[:-1] + [chord], [chord] + P[1:]]
        if any(check_path(n, k, b) for b in bad) or check_path(n, k + 1, P) or check_path(n, k + 1, P + [chord]):
            fail("a damaged path was accepted")
        wrap = [(0, i) for i in range(n)]
        if check_path(n, n, wrap) or not check_path(n, n - 1, wrap[:-1]):
            fail("wrap-around adjacency")
        u = test_path(n, cells)
        print("n=%d: induced path with %d cells, upper bound %d (OEIS bound %d), clean lines tested %d"
              % (n, k, upper(n), (2 * n * n - 1) // 3, u))
    for n, want in ((4, 8), (5, 14)):
        A = set(all_paths(n))
        if max(map(len, A)) != want:
            fail("small maximum")
        u = sum(test_path(n, o) for o in A)
        print("n=%d: all %d induced paths through (0,0) as an end: maximum %d, clean lines tested %d" % (n, len(A), want, u))
    rng = random.Random(1)
    cnt = both = 0
    tot = Counter()
    while cnt < 12000:
        n = rng.randrange(5, 22)
        o = sample(n, rng)
        if o is None:
            continue
        if 0 not in clean_rows(n, o):
            fail("sample")
        tot += charge(n, o, 0)
        cnt += 1
        emp = [c for c in range(n) if (0, c) not in o]
        up = {((n - 1, (c + 1) % n) in o) for c in emp}
        both += len(up) == 2
    print("%d further sets with a clean row, n = 5..21, %d with strands of both slopes: every step holds" % (cnt, both))
    print("edges charged twice: case A %d, case B %d, case C %d (%d of them at a path end)"
          % (tot["A"], tot["B"], tot["C"], tot["end"]))
    if min(tot["A"], tot["B"], tot["C"], tot["end"]) == 0:
        fail("a case of the proof was never tested")
    for n in range(4, 3001):
        s = next(s for s in range(n + 3) if 3 * s >= 2 * n - 6 and (2 * n * n - 1 - s) % 3 == 0)
        if upper(n) != (2 * n * n - 1 - s) // 3:
            fail("arithmetic")
        if n % 3 == 0 and upper(n) != 2 * n * n // 3 - (2 * n - 3 + 8) // 9:
            fail("closed form")
    if any(upper(n) < v for n, v in zip(range(4, 10), [8, 14, 21, 28, 39, 50])):
        fail("OEIS data")
    print("[VERIFY PASS]")


if __name__ == "__main__":
    main()
