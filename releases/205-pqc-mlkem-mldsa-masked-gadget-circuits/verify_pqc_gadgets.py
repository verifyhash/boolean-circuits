#!/usr/bin/env python3
"""Standalone zero-dependency verifier for pure-{AND, XOR} NIST FIPS 203 (ML-KEM)
and NIST FIPS 204 (ML-DSA) non-linear coefficient gadget circuits.

Verifies:
1. Strict {AND, XOR} gate basis (0 NOT, 0 XNOR, 0 constants), topological order,
   no redefinitions, no trivial/duplicate gates, 0 dead gates, 0 unused inputs.
2. Exact programmatic match against circuits/index.json and .slp headers.
3. 100% EXHAUSTIVE functional equivalence across the ENTIRE canonical domain for
   every single circuit:
     - ML-KEM CBD_2:       all        16 inputs in {0,1}^4
     - ML-KEM CBD_3:       all        64 inputs in {0,1}^6
     - ML-KEM Compress_d:  all     3,329 inputs in Z_3329
     - ML-DSA gadgets:     all 8,380,417 inputs in Z_8380417
   plus cross-checks against scalar integer FIPS 203 / FIPS 204 specifications.
4. Fail-closed last-gate mutation control (AND <-> XOR on the final gate must fail).
"""

import json
import pathlib
import re
import sys
import time
from typing import Dict, List, Tuple

Q_KEM = 3329
Q_DSA = 8380417

GATE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(AND|XOR)\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)$")
HDR_IN_RE = re.compile(r"^#\s*Inputs\s*\(\d+[^)]*\):\s*(.+)$")
HDR_OUT_RE = re.compile(r"^#\s*Outputs\s*\(\d+[^)]*\):\s*(.+)$")
HDR_MET_RE = re.compile(r"^#\s*Metrics:\s*(\d+)\s*gates\s*\((\d+)\s*AND,\s*(\d+)\s*XOR\)\s*\|\s*AND-Depth:\s*(\d+)\s*\|\s*Gate-Depth:\s*(\d+)$")


def parse_slp(path: pathlib.Path):
    inputs: List[str] = []
    outputs: List[str] = []
    hdr_metrics = None
    gates: List[Tuple[str, str, str, str]] = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = HDR_IN_RE.match(line)
            if m:
                inputs = [w.strip() for w in m.group(1).split(",") if w.strip()]
            m = HDR_OUT_RE.match(line)
            if m:
                outputs = [w.strip() for w in m.group(1).split(",") if w.strip()]
            m = HDR_MET_RE.match(line)
            if m:
                hdr_metrics = tuple(int(m.group(i)) for i in range(1, 6))
            continue
        gm = GATE_RE.match(line)
        if not gm:
            raise ValueError(f"{path.name}: invalid or disallowed gate syntax: {line!r}")
        gates.append((gm.group(1), gm.group(2), gm.group(3), gm.group(4)))

    if not inputs or not outputs:
        raise ValueError(f"{path.name}: missing Inputs/Outputs header")

    defined = set(inputs)
    seen_expr = set()
    ad = {w: 0 for w in inputs}
    gd = {w: 0 for w in inputs}
    used = set(outputs)
    for out, op, a, b in gates:
        if out in defined:
            raise ValueError(f"{path.name}: wire {out} redefined")
        if a not in defined or b not in defined:
            raise ValueError(f"{path.name}: wire used before definition in {out} = {op}({a}, {b})")
        if a == b:
            raise ValueError(f"{path.name}: trivial gate {out} = {op}({a}, {b})")
        ek = (op, a, b) if a < b else (op, b, a)
        if ek in seen_expr:
            raise ValueError(f"{path.name}: duplicate gate {ek}")
        seen_expr.add(ek)
        defined.add(out)
        used.add(a)
        used.add(b)
        gd[out] = max(gd[a], gd[b]) + 1
        ad[out] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)

    for w in inputs:
        if w not in used:
            raise ValueError(f"{path.name}: unused input wire {w}")
    for w in outputs:
        if w not in defined:
            raise ValueError(f"{path.name}: undefined output wire {w}")

    # Dead-gate reachability from outputs
    gate_map = {g[0]: g for g in gates}
    live = set()
    stack = list(outputs)
    while stack:
        w = stack.pop()
        if w in live or w not in gate_map:
            continue
        live.add(w)
        _, _, a, b = gate_map[w]
        if a in gate_map:
            stack.append(a)
        if b in gate_map:
            stack.append(b)
    dead = len(gates) - len(live)
    n_and = sum(1 for _, op, _, _ in gates if op == "AND")
    n_xor = sum(1 for _, op, _, _ in gates if op == "XOR")
    max_ad = max(ad[w] for w in outputs)
    max_gd = max(gd[w] for w in outputs)
    metrics = {
        "inputs": len(inputs),
        "outputs": len(outputs),
        "gates": len(gates),
        "and_gates": n_and,
        "xor_gates": n_xor,
        "xnor_gates": 0,
        "not_gates": 0,
        "and_depth": max_ad,
        "gate_depth": max_gd,
        "dead_gates": dead,
    }
    if hdr_metrics is not None:
        exp_hdr = (len(gates), n_and, n_xor, max_ad, max_gd)
        if hdr_metrics != exp_hdr:
            raise ValueError(f"{path.name}: header metrics {hdr_metrics} != computed {exp_hdr}")
    return inputs, outputs, gates, metrics


# ---------------------------------------------------------------------------
# Fast bit-parallel input-mask & interval-mask helpers (pure Python stdlib)
# ---------------------------------------------------------------------------
def contiguous_bit_masks(n_bits: int, start: int, count: int) -> List[int]:
    """Return bitmasks [m_0, ..., m_{n_bits-1}] where bit j of m_i is ((start + j) >> i) & 1."""
    mask = (1 << count) - 1
    res = []
    for i in range(n_bits):
        step = 1 << i
        period = step << 1
        if period >= count:
            v = 0
            pos = 0
            while pos < count:
                val = start + pos
                rem = step - (val & (step - 1))
                take = min(rem, count - pos)
                if (val >> i) & 1:
                    v |= (((1 << take) - 1) << pos)
                pos += take
            res.append(v)
        else:
            pat = ((1 << step) - 1) << step
            need = ((count + period) + period - 1) // period
            v = pat
            cur = 1
            while cur < need:
                v |= (v << (cur * period))
                cur <<= 1
            shift = start & (period - 1)
            res.append((v >> shift) & mask)
    return res


def eval_slp_chunk(inputs: List[str], outputs: List[str], gates, inp_masks: List[int]) -> List[int]:
    env = dict(zip(inputs, inp_masks))
    for out, op, a, b in gates:
        if op == "AND":
            env[out] = env[a] & env[b]
        else:
            env[out] = env[a] ^ env[b]
    return [env[w] for w in outputs]


# ---------------------------------------------------------------------------
# Official FIPS 203 & FIPS 204 scalar reference specifications
# ---------------------------------------------------------------------------
def fips203_cbd2_signed(x: int) -> int:
    d = (x & 1) + ((x >> 1) & 1) - ((x >> 2) & 1) - ((x >> 3) & 1)
    return d & 7


def fips203_cbd3_signed(x: int) -> int:
    d = ((x & 1) + ((x >> 1) & 1) + ((x >> 2) & 1)
         - ((x >> 3) & 1) - ((x >> 4) & 1) - ((x >> 5) & 1))
    return d & 7


def fips203_compress(x: int, d: int) -> int:
    return ((x * (1 << (d + 1)) + Q_KEM) // (2 * Q_KEM)) & ((1 << d) - 1)


def fips204_power2round(r: int) -> Tuple[int, int]:
    # Algorithm 35 (d = 13)
    r1 = (r + (1 << 12) - 1) >> 13
    r0 = r - (r1 << 13)
    return r1, r0


def fips204_decompose(r: int, gamma2: int) -> Tuple[int, int]:
    # Algorithm 36
    alpha = 2 * gamma2
    r0 = r % alpha
    if r0 > gamma2:
        r0 -= alpha
    if r - r0 == Q_DSA - 1:
        return 0, r0 - 1
    return (r - r0) // alpha, r0


# ---------------------------------------------------------------------------
# Exact interval ground-truth builders for 100% exhaustive Z_8380417 checks
# ---------------------------------------------------------------------------
def build_step_intervals_power2round():
    # Power2Round(r): r1 = k on [max(0, 8192*k - 4095), min(Q_DSA-1, 8192*k + 4096)]
    # r0_sign = 1 iff r0 < 0 iff r < 8192*k (on interval for r1 = k >= 1)
    # Split each k into sub-intervals where (r1, r0_sign) is constant:
    intervals = []  # (lo, hi_excl, out_11bit_val)
    intervals.append((0, 4097, 0))  # r in [0..4096]: r1=0, r0>=0 -> sign=0
    for k in range(1, 1024):
        lo_neg = 8192 * k - 4095
        mid = 8192 * k
        hi_pos = min(Q_DSA, 8192 * k + 4097)
        intervals.append((lo_neg, mid, k | (1 << 10)))       # r0 in [-4095..-1], sign=1
        if mid < hi_pos:
            intervals.append((mid, hi_pos, k))               # r0 in [0..4096], sign=0
    return intervals


def build_step_intervals_highbits(gamma2: int):
    # FIPS 204 Algorithm 36/37 exact piecewise-constant intervals on [0, Q_DSA)
    alpha = 2 * gamma2
    m = (Q_DSA - 1) // alpha
    intervals = []  # (lo, hi_excl, r1, r0_offset) where r0 = r - r0_offset
    intervals.append((0, gamma2 + 1, 0, 0))
    for k in range(1, m):
        lo = k * alpha - gamma2 + 1
        hi = k * alpha + gamma2 + 1
        intervals.append((lo, hi, k, k * alpha))
    # Final wraparound interval: r in [m*alpha - gamma2 + 1, Q_DSA)
    intervals.append((m * alpha - gamma2 + 1, Q_DSA, 0, Q_DSA))
    return intervals


def cross_check_intervals(intervals, scalar_fn, is_decompose=False):
    """Cross-check every interval boundary + 4096 deterministic random points against scalar FIPS 204."""
    assert intervals[0][0] == 0 and intervals[-1][1] == Q_DSA
    for i in range(len(intervals) - 1):
        assert intervals[i][1] == intervals[i + 1][0], "Gap/overlap in intervals"
    pts = set()
    for iv in intervals:
        lo, hi = iv[0], iv[1]
        for p in (lo, lo + 1, hi - 1, (lo + hi) // 2):
            if 0 <= p < Q_DSA:
                pts.add(p)
    st = 0x243F6A8885A308D3
    for _ in range(4096):
        st = (st * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        pts.add(st % Q_DSA)
    # Binary search intervals
    import bisect
    starts = [iv[0] for iv in intervals]
    for r in pts:
        idx = bisect.bisect_right(starts, r) - 1
        iv = intervals[idx]
        if is_decompose:
            _, _, r1_iv, off = iv
            val_iv = r1_iv | (((r - off) & 0x7FFFF) << 4)
        else:
            val_iv = iv[2]
        assert val_iv == scalar_fn(r), f"Interval mismatch at r={r}: {val_iv} != {scalar_fn(r)}"


def interval_masks_for_chunk(intervals, n_out: int, x_start: int, cnt: int, include_r0_19: bool = False) -> List[int]:
    """Compute exact ground-truth output bitmasks on [x_start, x_start + cnt)."""
    import bisect
    x_end = x_start + cnt
    starts = [iv[0] for iv in intervals]
    idx = max(0, bisect.bisect_right(starts, x_start) - 1)
    out_masks = [0] * n_out
    while idx < len(intervals):
        iv = intervals[idx]
        lo, hi = iv[0], iv[1]
        if lo >= x_end:
            break
        a = max(lo, x_start)
        b = min(hi, x_end)
        if a < b:
            seg_len = b - a
            seg_pos = a - x_start
            ones = ((1 << seg_len) - 1) << seg_pos
            if include_r0_19:
                r1_val, r0_off = iv[2], iv[3]
                for bit in range(4):
                    if (r1_val >> bit) & 1:
                        out_masks[bit] |= ones
                # r0 = (r - r0_off) & 0x7FFFF on r in [a, b): contiguous range [a - r0_off, b - r0_off) mod 2^19!
                r0_start = (a - r0_off) & 0x7FFFF
                # Compute contiguous 19-bit masks for seg_len values starting at r0_start
                # Split if wrapping around 2^19 (r0 crosses 0 from -1 to 0!)
                if r0_start + seg_len <= (1 << 19):
                    r0_ms = contiguous_bit_masks(19, r0_start, seg_len)
                    for bit in range(19):
                        out_masks[4 + bit] |= (r0_ms[bit] << seg_pos)
                else:
                    first = (1 << 19) - r0_start
                    m1 = contiguous_bit_masks(19, r0_start, first)
                    m2 = contiguous_bit_masks(19, 0, seg_len - first)
                    for bit in range(19):
                        out_masks[4 + bit] |= (m1[bit] << seg_pos) | (m2[bit] << (seg_pos + first))
            else:
                val = iv[2]
                for bit in range(n_out):
                    if (val >> bit) & 1:
                        out_masks[bit] |= ones
        idx += 1
    return out_masks


def verify_mutation_fails(inputs, outputs, gates, test_x_start, test_cnt, expected_masks):
    # Flip last gate AND <-> XOR
    mut_gates = list(gates)
    out, op, a, b = mut_gates[-1]
    mut_gates[-1] = (out, "XOR" if op == "AND" else "AND", a, b)
    inp_masks = contiguous_bit_masks(len(inputs), test_x_start, test_cnt)
    got = eval_slp_chunk(inputs, outputs, mut_gates, inp_masks)
    diffs = 0
    for gm, em in zip(got, expected_masks):
        diffs |= (gm ^ em)
    n_caught = diffs.bit_count()
    if n_caught == 0:
        raise AssertionError("FAIL-CLOSED MUTATION CONTROL FAILED: mutating last gate was not detected!")
    return n_caught


def main():
    t_all = time.time()
    root = pathlib.Path(__file__).resolve().parent
    circ_dir = root / "circuits"
    index = json.loads((circ_dir / "index.json").read_text())
    assert index["basis"] == ["AND", "XOR"], f"Unexpected basis: {index['basis']}"

    # Precompute & cross-check exact FIPS 204 interval tables once
    iv_p2r = build_step_intervals_power2round()
    cross_check_intervals(iv_p2r, lambda r: (lambda t: t[0] | ((1 if t[1] < 0 else 0) << 10))(fips204_power2round(r)))
    iv_hb65 = build_step_intervals_highbits(261888)
    cross_check_intervals(iv_hb65, lambda r: fips204_decompose(r, 261888)[0])
    cross_check_intervals(iv_hb65, lambda r: (lambda t: t[0] | ((t[1] & 0x7FFFF) << 4))(fips204_decompose(r, 261888)), is_decompose=True)
    iv_hb44 = build_step_intervals_highbits(95232)
    cross_check_intervals(iv_hb44, lambda r: fips204_decompose(r, 95232)[0])

    # Precompute bitmasks for ML-DSA chunks (2^19 = 524,288 inputs per chunk -> 16 chunks total!)
    DSA_CHUNK = 1 << 19
    dsa_chunks = []
    pos = 0
    while pos < Q_DSA:
        cnt = min(DSA_CHUNK, Q_DSA - pos)
        dsa_chunks.append((pos, cnt, contiguous_bit_masks(23, pos, cnt)))
        pos += cnt

    # Cache ground-truth masks per ML-DSA family
    dsa_truth_cache: Dict[str, List[List[int]]] = {}
    for fam, iv, n_out, inc_r0 in [
        ("mldsa_power2round", iv_p2r, 11, False),
        ("mldsa_highbits65", iv_hb65, 4, False),
        ("mldsa_decompose65", iv_hb65, 23, True),
        ("mldsa_highbits44", iv_hb44, 6, False),
    ]:
        dsa_truth_cache[fam] = [interval_masks_for_chunk(iv, n_out, xs, cnt, inc_r0) for xs, cnt, _ in dsa_chunks]

    # Verify every circuit in index.json
    passed = 0
    for entry in index["circuits"]:
        cid = entry["id"]
        slp_path = circ_dir / entry["file"]
        inputs, outputs, gates, metrics = parse_slp(slp_path)
        for k, v in metrics.items():
            if entry[k] != v:
                raise AssertionError(f"{cid}: index.json {k}={entry[k]} != parsed {v}")
        assert metrics["not_gates"] == 0 and metrics["xnor_gates"] == 0 and metrics["dead_gates"] == 0
        expected_id = f"{entry['family']}_a{metrics['and_gates']}_ad{metrics['and_depth']}_g{metrics['gates']}_gd{metrics['gate_depth']}"
        assert cid == expected_id, f"Filename/id mismatch: {cid} != {expected_id}"

        fam = entry["family"]
        if fam in ("mlkem_cbd2_signed", "mlkem_cbd3_signed", "mlkem_compress1", "mlkem_compress4", "mlkem_compress5"):
            if fam == "mlkem_cbd2_signed":
                domain, ref_fn = 16, fips203_cbd2_signed
            elif fam == "mlkem_cbd3_signed":
                domain, ref_fn = 64, fips203_cbd3_signed
            elif fam == "mlkem_compress1":
                domain, ref_fn = Q_KEM, lambda x: fips203_compress(x, 1)
            elif fam == "mlkem_compress4":
                domain, ref_fn = Q_KEM, lambda x: fips203_compress(x, 4)
            else:
                domain, ref_fn = Q_KEM, lambda x: fips203_compress(x, 5)

            inp_masks = contiguous_bit_masks(len(inputs), 0, domain)
            got_masks = eval_slp_chunk(inputs, outputs, gates, inp_masks)
            exp_masks = [0] * len(outputs)
            for x in range(domain):
                ev = ref_fn(x)
                for b in range(len(outputs)):
                    if (ev >> b) & 1:
                        exp_masks[b] |= (1 << x)
            for b, (gm, em) in enumerate(zip(got_masks, exp_masks)):
                if gm != em:
                    diff = gm ^ em
                    x_bad = (diff & -diff).bit_length() - 1
                    raise AssertionError(f"{cid}: mismatch at x={x_bad}, out_bit={b}")
            mut_caught = verify_mutation_fails(inputs, outputs, gates, 0, domain, exp_masks)
            print(f"[PASS] {cid:42s} | AND={metrics['and_gates']:3d} XOR={metrics['xor_gates']:3d} TOT={metrics['gates']:3d} AD={metrics['and_depth']:2d} GD={metrics['gate_depth']:2d} | EXHAUSTIVE {domain:>9,}/{domain:<9,} | mut={mut_caught}/{domain}")
        else:
            truth_chunks = dsa_truth_cache[fam]
            for (xs, cnt, inp_masks), exp_masks in zip(dsa_chunks, truth_chunks):
                got_masks = eval_slp_chunk(inputs, outputs, gates, inp_masks)
                for b, (gm, em) in enumerate(zip(got_masks, exp_masks)):
                    if gm != em:
                        diff = gm ^ em
                        j = (diff & -diff).bit_length() - 1
                        raise AssertionError(f"{cid}: mismatch at r={xs+j}, out_bit={b}")
            # Mutation control on first chunk (524,288 inputs) — or across chunks if needed
            mut_caught = 0
            for (xs, cnt, _), exp_masks in zip(dsa_chunks, truth_chunks):
                mut_gates = list(gates)
                o, op, a, b = mut_gates[-1]
                mut_gates[-1] = (o, "XOR" if op == "AND" else "AND", a, b)
                inp_masks = contiguous_bit_masks(23, xs, cnt)
                got = eval_slp_chunk(inputs, outputs, mut_gates, inp_masks)
                diffs = 0
                for gm, em in zip(got, exp_masks):
                    diffs |= (gm ^ em)
                mut_caught = diffs.bit_count()
                if mut_caught > 0:
                    mut_dom = cnt
                    break
            if mut_caught == 0:
                raise AssertionError(f"{cid}: fail-closed mutation control failed across all {Q_DSA:,} inputs!")
            print(f"[PASS] {cid:42s} | AND={metrics['and_gates']:3d} XOR={metrics['xor_gates']:3d} TOT={metrics['gates']:3d} AD={metrics['and_depth']:2d} GD={metrics['gate_depth']:2d} | EXHAUSTIVE {Q_DSA:>9,}/{Q_DSA:<9,} | mut={mut_caught:,}/{mut_dom:,}")
        passed += 1

    dt = time.time() - t_all
    print(f"\nALL {passed} CIRCUITS PASSED 100% EXHAUSTIVE VERIFICATION (0 NOT, 0 XNOR, 0 dead gates) in {dt:.2f}s.")


if __name__ == "__main__":
    main()
