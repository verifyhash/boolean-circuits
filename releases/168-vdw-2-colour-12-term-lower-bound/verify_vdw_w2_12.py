#!/usr/bin/env python3
"""Exhaustive check: the 2-colouring of {1..N} in sequences/w2_12_colouring.txt has no
monochromatic 12-term arithmetic progression, hence W(2,12) > N.  Standard library only."""
import os, sys

K = 12
PRIOR = 638727  # published: W(2,12) > 638727
HERE = os.path.dirname(os.path.abspath(__file__))


def find_mono_ap(s, k=K, colours="01"):
    """Return (colour, first, difference) of a monochromatic k-AP in s (position i <-> integer i+1), or None.
    Exhaustive over every colour and every common difference d >= 1; exact integer bit arithmetic."""
    n = len(s)
    for colour in colours:
        bits = int("".join("1" if ch == colour else "0" for ch in reversed(s)), 2)  # bit i <-> position i
        for d in range(1, (n - 1) // (k - 1) + 1):
            x = bits
            for j in range(1, k):
                x &= bits >> (j * d)
                if not x:
                    break
            if x:
                first = (x & -x).bit_length() - 1
                return colour, first + 1, d
    return None


def brute_has_ap(s, a, d, k=K):
    return len({s[a - 1 + j * d] for j in range(k)}) == 1


def extension_blocked(s, colour, k=K):
    """True if colouring the integer len(s)+1 with `colour` completes a monochromatic k-AP (direct scan)."""
    n = len(s)  # new integer n+1 sits at index n
    for d in range(1, n // (k - 1) + 1):
        if all(s[n - j * d] == colour for j in range(1, k)):
            return True
    return False


def main():
    s = open(os.path.join(HERE, "sequences", "w2_12_colouring.txt")).read().strip()
    n = len(s)
    if set(s) != {"0", "1"}:
        print("[VERIFY FAIL] colouring must use exactly the symbols 0 and 1"); return 1
    if n <= PRIOR:
        print("[VERIFY FAIL] length %d does not exceed the prior bound %d" % (n, PRIOR)); return 1
    hit = find_mono_ap(s)
    if hit is not None:
        print("[VERIFY FAIL] monochromatic AP: colour %s first %d difference %d" % hit); return 1
    # independent slow cross-check of the bit routine on all progressions with the 200 largest differences
    dmax = (n - 1) // (K - 1)
    for d in range(max(1, dmax - 199), dmax + 1):
        for a in range(1, n - (K - 1) * d + 1):
            if brute_has_ap(s, a, d):
                print("[VERIFY FAIL] cross-check found AP at %d difference %d" % (a, d)); return 1
    # fail-closed mutation test: planting a monochromatic 12-AP must always be detected
    planted = 0
    tests = [(1, 1, "01"), (n - 11, 1, "01"), (12345, 777, "01"), (7, 5000, "01"), (100000, 13, "01"),
             (1, dmax, "1"), (n - 11 * dmax, dmax, "0")]
    for (a, d, cols) in tests:
        for colour in cols:
            m = list(s)
            for j in range(K):
                m[a - 1 + j * d] = colour
            m = "".join(m)
            if not brute_has_ap(m, a, d):
                print("[VERIFY FAIL] mutation test: planting failed"); return 1
            got = find_mono_ap(m, colours=colour)
            if got is None:
                print("[VERIFY FAIL] mutation test: planted AP (%d,%d) not detected" % (a, d)); return 1
            planted += 1
    # the right end is not extendable: either colour for the integer n+1 completes a monochromatic 12-AP
    for colour in "01":
        if not extension_blocked(s, colour):
            print("[VERIFY FAIL] extension by colour %s is not blocked" % colour); return 1
    print("colouring length N = %d, colour counts: %d / %d" % (n, s.count("0"), s.count("1")))
    print("no monochromatic %d-term AP among all differences 1..%d; %d planted mutations detected" % (K, dmax, planted))
    print("W(2,12) > %d  (prior: > %d)" % (n, PRIOR))
    print("[VERIFY PASS]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
