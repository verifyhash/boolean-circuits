"""Verifier for: 0 <= a(n) - (2n(n-1)/3 - 1) <= floor((2n+1)/5), n = 1 (mod 3), n >= 7.

Standard library only. Checks the path files (lower bounds), and tests every step of the written
proof of the upper bound exhaustively for small sizes and on many induced paths.
"""
import glob, itertools, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = [19, 28, 31, 34, 46]


def fail(m):
    sys.exit("[VERIFY FAIL] " + m)


def low(n):
    return 2 * n * (n - 1) // 3 - 1


def upper(n):
    return low(n) + (2 * n + 1) // 5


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


def runs(row):
    """number of maximal cyclic runs of occupied cells in a row that is not full"""
    return sum(1 for c in range(len(row)) if row[c] and not row[c - 1])


def side(n, occ, ends):
    """check all row statements; return (H, V, A)"""
    m = (n - 1) // 3
    G = [[(r, c) in occ for c in range(n)] for r in range(n)]
    e = [n - sum(x) for x in G]
    if 0 in e:
        fail("full row")
    h = [sum(1 for c in range(n) if not x[c] and not x[c - 1]) for x in G]
    rho = [runs(x) for x in G]
    v = [sum(1 for c in range(n) if not G[r][c] and not G[(r + 1) % n][c]) for r in range(n)]
    t = [sum(1 for p in ends if p[0] == r) for r in range(n)]
    for r in range(n):
        s = (r + 1) % n
        if rho[r] != e[r] - h[r]:
            fail("run count")
        if v[r - 1] + v[r] + t[r] != 2 * e[r] + e[r - 1] + e[s] + 2 * rho[r] - 2 * n:
            fail("row identity")
        if abs(rho[s] - rho[r]) > v[r]:
            fail("run lemma")
    A = sum(rho) - n * m
    if sum(v) < 2 * A - 1:
        fail("V >= 2A-1")
    R = [x - m for x in rho]
    if min(R) <= 0 < max(R) and sum(v) < 2 * A:
        fail("V >= 2A for mixed rows")
    return sum(h), sum(v), A


def check_steps(n, P):
    occ, ends, k = set(P), (P[0], P[-1]), len(P)
    H, V, A = side(n, occ, ends)
    H2, V2, B = side(n, {(c, r) for r, c in occ}, [(c, r) for r, c in ends])
    m = (n - 1) // 3
    if (H2, V2) != (V, H):
        fail("transpose")
    if k + 1 != 2 * n * m + A + B:
        fail("run total")
    if H + V != 2 * n * n - 3 * k - 1 or H + V != 2 * n + 2 - 3 * (A + B):
        fail("slack")
    if n >= 7 and k > upper(n):
        fail("upper bound")


def extend(n, P, occ):
    r, c = P[-1]
    out = []
    for q in ((r + 1) % n, c), ((r - 1) % n, c), (r, (c + 1) % n), (r, (c - 1) % n):
        if q in occ:
            continue
        x, y = q
        near = {((x + 1) % n, y), ((x - 1) % n, y), (x, (y + 1) % n), (x, (y - 1) % n)}
        if len(near & occ) == 1:
            out.append(q)
    return out


def exhaust(n):
    """all induced paths with at least 2 cells that start at (0,0); returns (maximum, number)"""
    best = cnt = 0
    P, occ = [(0, 0)], {(0, 0)}
    stack = [extend(n, P, occ)]
    while stack:
        if stack[-1]:
            q = stack[-1].pop()
            P.append(q)
            occ.add(q)
            cnt += 1
            best = max(best, len(P))
            check_steps(n, P)
            stack.append(extend(n, P, occ))
        else:
            stack.pop()
            occ.discard(P.pop())
    return best, cnt


def run_lemma_all(n):
    """all pairs of rows, not full, in which inner cells of runs face empty cells"""
    rows = [x for x in itertools.product((0, 1), repeat=n) if 0 in x]
    inner = [[c for c in range(n) if x[c - 1] and x[c] and x[(c + 1) % n]] for x in rows]
    rho = [runs(x) for x in rows]
    cnt = 0
    for i, x in enumerate(rows):
        for j, y in enumerate(rows):
            if any(y[c] for c in inner[i]) or any(x[c] for c in inner[j]):
                continue
            cnt += 1
            v = sum(1 for c in range(n) if not x[c] and not y[c])
            if abs(rho[i] - rho[j]) > v:
                fail("run lemma, all pairs")
    return cnt


def excess(rows, vs):
    """the nonnegative terms whose sum is 2V + 2 - 4A; rows = (R, h, t), vs[i] between rows i and i+1"""
    n, D = len(rows), 0
    for i, (R, h, t) in enumerate(rows):
        p, q = rows[i - 1], rows[(i + 1) % n]
        if R >= 1:
            D += (4 - (p[0] < 1) - (q[0] < 1)) * h + 2 * (R - 1)
            for x, v in ((p, vs[i - 1]), (q, vs[i])):
                if x[0] < 1:
                    D += x[1] + x[0] - R + v
        else:
            D += -4 * R + t + (2 * vs[i] if q[0] < 1 else 0)
    return D


def profiles(n):
    """all mixed cyclic profiles of n rows with two ends and 2V+2-4A <= 2, first row in K, last not.
    Only the row identity and the run lemma are used."""
    cells = [(R, h, t) for R in range(-1, 4) for h in range(6) for t in range(3)]
    found = []

    def grow(rows, vs, D, ends):
        # rows[-1] is the newest row, vs[-1] lies between the last two rows
        (R0, h0, _), (R1, h1, t1) = rows[-2], rows[-1]
        for R2, h2, t2 in (cells if len(rows) < n else [rows[0]]):
            last = len(rows) == n
            if not last and ends + t2 > 2:
                continue
            w = 2 * (R1 + h1) + R0 + h0 + R2 + h2 + 2 * R1 - 2 - t1 - vs[-1]
            if w < abs(R2 - R1):
                continue
            d = D
            if R1 >= 1:
                d += (4 - (R0 < 1) - (R2 < 1)) * h1 + 2 * (R1 - 1)
                if R2 < 1:
                    d += h2 + R2 - R1 + w
            else:
                d += -4 * R1 + t1
                d += h1 + R1 - R2 + w if R2 >= 1 else 2 * w
            if d > 2:
                continue
            if not last:
                grow(rows + [(R2, h2, t2)], vs + [w], d, ends + t2)
            elif R1 < 1 and ends == 2:
                # remaining identity: row 0
                a, b = rows[0], rows[1]
                if w + vs[0] + a[2] == 2 * (a[0] + a[1]) + R1 + h1 + b[0] + b[1] + 2 * a[0] - 2:
                    found.append((rows, vs + [w]))

    for a in cells:
        if a[0] < 1:
            continue
        for b in cells:
            if a[2] + b[2] > 2:
                continue
            for v0 in range(abs(a[0] - b[0]), 12):
                d = (3 - (b[0] < 1)) * a[1] + 2 * (a[0] - 1)
                if b[0] < 1:
                    d += b[1] + b[0] - a[0] + v0
                if d <= 2:
                    grow([a, b], [v0], d, a[2] + b[2])
    return found


def tight_profiles():
    """no mixed profile has V < 2A; those with V = 2A, A >= 2 and at least 7 rows outside K alternate"""
    seen = 0
    for n in range(4, 14):
        num = 0
        for rows, vs in profiles(n):
            A, V = sum(x[0] for x in rows), sum(vs)
            D = excess(rows, vs)
            if D != 2 * V + 2 - 4 * A or D != 2:
                fail("V >= 2A, profiles")
            K = [x[0] >= 1 for x in rows]
            out = n - sum(K)
            if A < 2 or out < 7:
                continue
            num += 1
            j = sum(K)
            if K != [True] * j + [False] * out or j != A or any(x[:2] != (1, 0) for x in rows[:j]):
                fail("tight profile: rows of K")
            if rows[j:] != [(0, 1 - i % 2, 0) for i in range(out)] or out % 2 == 0 or any(vs[j:n - 1]):
                fail("tight profile: rows outside K")
        seen += num
    if not seen:
        fail("no tight profile seen")
    return seen


def drift(n):
    """rows 0..4 with h = 1,0,1,0,1 and R = 0, no empty vertical pair, no ends: the position of the
    empty horizontal pair moves by the same step +1 or -1 twice"""
    m = (n - 1) // 3
    full = (1 << n) - 1
    rot = lambda x, s: ((x << s) | (x >> (n - s))) & full
    one, zero = [], []
    for x in range(full):
        e = n - bin(x).count("1")
        y = full ^ x
        h = bin(y & rot(y, 1)).count("1")
        if e - h == m and h <= 1:
            (one if h else zero).append(x)

    def pos(x):
        y = full ^ x
        z = y & rot(y, n - 1)
        return z.bit_length() - 1

    def bits(x):
        return [x >> c & 1 for c in range(n)]

    def fits(lo, x, hi):
        """rows lo, x, hi (None = not given): cells of x have degree 2, or 1 or 2 if a row is missing"""
        X = bits(x)
        L = bits(lo) if lo is not None else None
        U = bits(hi) if hi is not None else None
        for c in range(n):
            if X[c]:
                d = X[c - 1] + X[(c + 1) % n] + (L[c] if L else 0) + (U[c] if U else 0)
                if d > 2 or d < (2 if L and U else 1):
                    return False
        return True

    def pair(x, y):
        z = x & y
        return (x | y) == full and not (z & rot(z, 1))

    nxt = {x: [y for y in zero if pair(x, y)] for x in one}
    nxt.update({x: [y for y in one if pair(x, y)] for x in zero})
    cnt = 0
    for a in one:
        if pos(a):
            continue
        for b in nxt[a]:
            if not fits(None, a, b):
                continue
            for c in nxt[b]:
                if not fits(a, b, c):
                    continue
                for d in nxt[c]:
                    if not fits(b, c, d):
                        continue
                    for f in nxt[d]:
                        if not fits(c, d, f) or not fits(d, f, None):
                            continue
                        cnt += 1
                        if (pos(c), pos(f)) not in ((1, 2 % n), (n - 1, n - 2)):
                            fail("drift")
    if not cnt:
        fail("drift: nothing tested")
    return cnt


def arithmetic():
    """the final case distinction, T = A + B"""
    for n in range(7, 3001, 3):
        new = (2 * n + 1) // 5
        mixed = max(T for T in range(0, n + 2) if 2 * n + 2 - 3 * T >= 2 * T)
        if 5 * mixed == 2 * n + 2:
            mixed -= 1
        if max(mixed, (n + 2) // 3, 1) != new:
            fail("arithmetic")
        if 2 * n * ((n - 1) // 3) + new - 1 != upper(n) or upper(n) != (10 * n * n - 4 * n - 12) // 15 + 0:
            fail("closed form")
        old = low(n) + (2 * n + 4) // 5
        if upper(n) != old - (n % 5 in (1, 3, 4)):
            fail("comparison with the earlier bound")
        if n >= 10 and upper(n) >= (2 * n * n - 1) // 3:
            fail("not below the general bound")


def load(n):
    with open(os.path.join(HERE, "sets", "n%d.txt" % n)) as f:
        return [tuple(map(int, s.split())) for s in f if s.strip()]


def main():
    names = sorted(os.path.basename(x) for x in glob.glob(os.path.join(HERE, "sets", "*")))
    if names != sorted("n%d.txt" % n for n in SIZES):
        fail("unexpected file list")
    arithmetic()
    known = {7: 28, 10: 59, 13: 103}
    if any(known[n] > upper(n) for n in known):
        fail("contradicts a known value")
    for n in range(3, 9):
        print("run lemma, n=%d: %d row pairs" % (n, run_lemma_all(n)))
    print("row profiles, n <= 13: %d tight ones, all of the stated form" % tight_profiles())
    for n in (7, 10, 13):
        print("drift, n=%d: %d stacks of five rows" % (n, drift(n)))
    best, cnt = exhaust(4)
    if best != 8:
        fail("a(4)")
    print("n=4: all %d induced paths from a fixed start satisfy every step; maximum 8" % cnt)
    rng = random.Random(1)
    for n in (7, 10, 13, 16, 19):
        for _ in range(400):
            P = [(0, 0)]
            occ = {(0, 0)}
            while True:
                q = extend(n, P, occ)
                if not q:
                    break
                P.append(rng.choice(q))
                occ.add(P[-1])
            check_steps(n, P)
    print("2000 further induced paths, n = 7..19: every step holds")
    for n in SIZES:
        P, k = load(n), low(n)
        if not check_path(n, k, P):
            fail("path n=%d" % n)
        check_steps(n, P)
        bad = [P[:-1], P[:-1] + [P[0]], P[:5] + [P[6], P[5]] + P[7:], P[:-1] + [(n, 0)]]
        used = set(P)
        r, c = P[0]
        chord = [q for q in (((r + 1) % n, c), ((r - 1) % n, c), (r, (c + 1) % n), (r, (c - 1) % n))
                 if q not in used][0]
        bad.append(P[:-1] + [chord])
        bad.append(P + [chord])
        for b in bad:
            if check_path(n, k, b):
                fail("damaged path accepted, n=%d" % n)
        if check_path(n, k + 1, P):
            fail("wrong count accepted")
        print("n=%d: %d <= a(n) <= %d (general upper bound %d)" % (n, k, upper(n), (2 * n * n - 1) // 3))
    print("[VERIFY PASS]")


if __name__ == "__main__":
    main()
