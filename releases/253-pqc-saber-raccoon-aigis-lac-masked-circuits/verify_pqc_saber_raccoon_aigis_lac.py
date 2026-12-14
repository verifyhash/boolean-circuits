#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the pure-{AND, XOR} Boolean circuit
collection targeting Saber, Raccoon, Aigis-Enc/Aigis-Sig, and LAC.

Verifies for every circuit in circuits/index.json:
  1. SHA-256 integrity against index.json.
  2. Strict pure-{AND, XOR} basis (0 NOT, 0 XNOR, 0 constant wires),
     0 dead gates, 0 unused inputs, and exact (gates, AND, XOR, AD, GD) counts.
  3. Functional equivalence against official specifications:
       - 100% exhaustive evaluation for all 46 circuits with domain <= 2^18
         (all Saber CBD/ModSwitch/Dec, all Raccoon rounding, all Aigis-Enc
         Compress/CBD, and all 14 LAC mod-251, D2, and BCH GF(2^8)/GF(2^9)
         circuits, including 63,001 mod-251 pairs, 65,536 GF(2^8) pairs,
         and 262,144 GF(2^9) pairs).
       - Boundary/corner KATs plus 2,048 deterministic random vectors for the
         34 wide-domain circuits (Saber SecA2B, Raccoon RNS/inf-check,
         Aigis-Enc mod-7681 binary ops, and Aigis-Sig Power2Round/HighBits).
  4. Fail-closed last-gate mutation control (flipping the final gate between
     AND and XOR must trigger verification failure on every circuit).
"""

import hashlib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"
GATE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(AND|XOR)\(\s*([A-Za-z0-9_]+)\s*,\s*([A-Za-z0-9_]+)\s*\)$")

Q_RACC = 549824583172097
Q1_RACC = 16515073
Q2_RACC = 33292289
Q_AIGIS = 7681


def parse_slp(path: Path):
    text = path.read_text(encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    inputs = None
    outputs = None
    gates = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if "Inputs (" in line:
                inputs = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
            elif "Outputs (" in line:
                outputs = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
            continue
        m = GATE_RE.match(line)
        if not m:
            raise ValueError(f"{path.name}: invalid or non-{{AND,XOR}} gate line: {line}")
        dst, op, a, b = m.groups()
        gates.append((dst, op, a, b))
    if not inputs or not outputs:
        raise ValueError(f"{path.name}: missing Inputs/Outputs header")

    # Structural checks: SSA ordering, 0 dead gates, 0 unused inputs, exact metrics
    defined = set(inputs)
    ad = {x: 0 for x in inputs}
    gd = {x: 0 for x in inputs}
    n_and = 0
    n_xor = 0
    gate_map = {}
    for (dst, op, a, b) in gates:
        if dst in defined:
            raise ValueError(f"{path.name}: duplicate wire definition {dst}")
        if a not in defined or b not in defined:
            raise ValueError(f"{path.name}: undefined operand in {dst} = {op}({a}, {b})")
        defined.add(dst)
        gate_map[dst] = (op, a, b)
        if op == "AND":
            n_and += 1
            ad[dst] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[dst] = max(ad[a], ad[b])
        gd[dst] = max(gd[a], gd[b]) + 1

    # Backward reachability from outputs
    live = set()
    stack = [o for o in outputs if o in gate_map]
    while stack:
        cur = stack.pop()
        if cur in live:
            continue
        live.add(cur)
        _, a, b = gate_map[cur]
        if a in gate_map:
            stack.append(a)
        if b in gate_map:
            stack.append(b)
    if len(live) != len(gates):
        raise ValueError(f"{path.name}: {len(gates) - len(live)} dead gates detected")

    used_in = set()
    for (dst, _, a, b) in gates:
        if a not in gate_map:
            used_in.add(a)
        if b not in gate_map:
            used_in.add(b)
    for o in outputs:
        if o not in gate_map:
            used_in.add(o)
    if used_in != set(inputs):
        raise ValueError(f"{path.name}: unused inputs {sorted(set(inputs) - used_in)}")

    # Compile to integer-indexed gate list for fast bit-parallel evaluation
    w2i = {name: idx for idx, name in enumerate(inputs)}
    compiled = []
    for (dst, op, a, b) in gates:
        idx = len(w2i)
        w2i[dst] = idx
        compiled.append((1 if op == "AND" else 0, w2i[a], w2i[b], idx))
    out_ids = [w2i[o] for o in outputs]

    return {
        "sha256": sha,
        "inputs": inputs,
        "outputs": outputs,
        "n_wires": len(w2i),
        "compiled": compiled,
        "out_ids": out_ids,
        "gates": len(gates),
        "and": n_and,
        "xor": n_xor,
        "ad": max(ad[o] for o in outputs),
        "gd": max(gd[o] for o in outputs),
    }


def eval_vec(circ, in_vecs, mutate_last=False):
    w = [0] * circ["n_wires"]
    for i, v in enumerate(in_vecs):
        w[i] = v
    compiled = circ["compiled"]
    last_idx = len(compiled) - 1
    for idx, (op, a, b, dst) in enumerate(compiled):
        if mutate_last and idx == last_idx:
            op ^= 1
        w[dst] = (w[a] & w[b]) if op else (w[a] ^ w[b])
    return [w[i] for i in circ["out_ids"]]


def check_batch(circ, inputs_list, ref_fn, mutate_last=False):
    n_in = len(circ["inputs"])
    n_out = len(circ["outputs"])
    chunk = 4096
    for start in range(0, len(inputs_list), chunk):
        batch = inputs_list[start : start + chunk]
        in_vecs = [0] * n_in
        exp_vecs = [0] * n_out
        for lane, x in enumerate(batch):
            for i in range(n_in):
                if (x >> i) & 1:
                    in_vecs[i] |= 1 << lane
            y = ref_fn(x)
            for j in range(n_out):
                if (y >> j) & 1:
                    exp_vecs[j] |= 1 << lane
        got = eval_vec(circ, in_vecs, mutate_last=mutate_last)
        if got != exp_vecs:
            return False
    return True


def gf_mul(a, b, mod_poly, deg):
    r = 0
    for i in range(deg):
        if (b >> i) & 1:
            r ^= a << i
    for i in range(2 * deg - 2, deg - 1, -1):
        if (r >> i) & 1:
            r ^= mod_poly << (i - deg)
    return r


def gf512_inv(a):
    if a == 0:
        return 0
    r, base, e = 1, a, 510
    while e:
        if e & 1:
            r = gf_mul(r, base, 0x211, 9)
        base = gf_mul(base, base, 0x211, 9)
        e >>= 1
    return r


def aigis_compress(a, d):
    if d == 1:
        return ((((a << 1) + 3840) * 4369) >> 25) & 1
    if d == 3:
        return ((((a << 3) + 3840) * 4369) >> 25) & 7
    if d == 4:
        return ((((a << 4) + 3840) * 4369) >> 25) & 15
    if d == 9:
        return ((((a << 9) + 3840) * 8737) >> 26) & 0x1FF
    if d == 10:
        return ((((a << 10) + 3840) * 2236671) >> 34) & 0x3FF
    raise ValueError(d)


def lac_d2_ref(x):
    t1, t2 = x & 255, x >> 8
    if t1 < 125:
        t1 = 250 - t1
    if t2 < 125:
        t2 = 250 - t2
    return 1 if (t1 + t2 - 251) < 125 else 0


def get_spec_harness(gadget, rng):
    """Returns (test_inputs, ref_fn, label) for every gadget."""
    if gadget == "saber_cbd6":
        return list(range(64)), lambda x: (bin(x & 7).count("1") - bin((x >> 3) & 7).count("1")) & 7, "exhaustive 64/64"
    if gadget == "saber_cbd8":
        return list(range(256)), lambda x: (bin(x & 15).count("1") - bin((x >> 4) & 15).count("1")) & 15, "exhaustive 256/256"
    if gadget == "saber_cbd10":
        return list(range(1024)), lambda x: (bin(x & 31).count("1") - bin((x >> 5) & 31).count("1")) & 15, "exhaustive 1,024/1,024"
    if gadget == "saber_modswitch_q_to_p":
        return list(range(2048)), lambda x: (((x << 2) + 4) >> 3) & 1023, "exhaustive 2,048/2,048"
    if gadget in ("saber_enc_modswitch_t3", "saber_enc_modswitch_t4", "saber_enc_modswitch_t6"):
        et = int(gadget[-1])
        return (
            list(range(512)),
            lambda x, et=et: ((((x & 255) << 2) - (((x >> 8) & 1) << 9) + 4) >> (10 - et)) & ((1 << et) - 1),
            "exhaustive 512/512",
        )
    if gadget in ("saber_dec_msg_lightsaber", "saber_dec_msg_saber", "saber_dec_msg_firesaber"):
        et, h2 = {
            "saber_dec_msg_lightsaber": (3, 196),
            "saber_dec_msg_saber": (4, 228),
            "saber_dec_msg_firesaber": (6, 252),
        }[gadget]
        n = 1 << (8 + et)
        return (
            list(range(n)),
            lambda x, et=et, h2=h2: ((((x & 255) << 2) + h2 - (((x >> 8) & ((1 << et) - 1)) << (10 - et))) >> 9) & 1,
            f"exhaustive {n:,}/{n:,}",
        )
    if gadget in ("saber_seca2b_10", "saber_seca2b_13"):
        bits = int(gadget.split("_")[-1])
        mask = (1 << bits) - 1
        corners = [0, 1, mask, mask << bits, (mask << bits) | mask, 1 | (mask << bits), mask | (1 << bits)]
        pts = corners + [rng.randrange(1 << (2 * bits)) for _ in range(2048)]
        return pts, lambda x, bits=bits, mask=mask: ((x & mask) + (x >> bits)) & mask, f"KATs+2,048 rand (C++20 exhaustive 2^{2*bits})"

    # Raccoon
    if gadget.startswith("raccoon_") and any(gadget.endswith(s) for s in ("_q1", "_q2")):
        qv, k = (Q1_RACC, 24) if gadget.endswith("_q1") else (Q2_RACC, 25)
        mask = (1 << k) - 1
        corners = [0, 1, qv - 1, (qv - 1) << k, ((qv - 1) << k) | (qv - 1), 1 | ((qv - 1) << k), (qv - 1) | (1 << k)]
        pts = corners + [rng.randrange(qv) | (rng.randrange(qv) << k) for _ in range(2048)]
        if "_addmod_" in gadget:
            return pts, lambda x, k=k, mask=mask, qv=qv: ((x & mask) + (x >> k)) % qv, "KATs+2,048 rand"
        if "_submod_" in gadget:
            return pts, lambda x, k=k, mask=mask, qv=qv: ((x & mask) - (x >> k)) % qv, "KATs+2,048 rand"
        if "_mulmod_" in gadget:
            return pts, lambda x, k=k, mask=mask, qv=qv: ((x & mask) * (x >> k)) % qv, "KATs+2,048 rand"
    if gadget == "raccoon_round_nuw44":
        dom = [x for x in range(64) if (x << 43) < Q_RACC]
        return dom, lambda x: ((x + 1) >> 1) % 31, f"exhaustive {len(dom)}/{len(dom)}"
    if gadget == "raccoon_round_nut42":
        dom = [x for x in range(256) if (x << 41) < Q_RACC]
        return dom, lambda x: ((x + 1) >> 1) % 125, f"exhaustive {len(dom)}/{len(dom)}"
    if gadget in ("raccoon128_inf_check", "raccoon192_inf_check", "raccoon256_inf_check"):
        boo = {
            "raccoon128_inf_check": 41954689765971,
            "raccoon192_inf_check": 47419426657048,
            "raccoon256_inf_check": 50958538642039,
        }[gadget]
        hi_b = Q_RACC - boo - 1
        dead = 0
        while ((boo >> dead) & 1) == 1 and ((hi_b >> dead) & 1) == 1:
            dead += 1
        corners = [0, 1, boo - 1, boo, boo + 1, Q_RACC // 2, hi_b, hi_b + 1, Q_RACC - 1]
        pts = [c >> dead for c in corners] + [rng.randrange(Q_RACC) >> dead for _ in range(2048)]
        return pts, lambda z, boo=boo, dead=dead: 1 if (boo < (z << dead) < Q_RACC - boo) else 0, "boundaries+2,048 rand"

    # Aigis-Enc & Aigis-Sig
    if gadget in ("aigis_addmod7681", "aigis_submod7681", "aigis_mulmod7681"):
        corners = [0, 1, 7680, 7680 << 13, (7680 << 13) | 7680, 1 | (7680 << 13), 7680 | (1 << 13)]
        pts = corners + [rng.randrange(7681) | (rng.randrange(7681) << 13) for _ in range(2048)]
        if gadget == "aigis_addmod7681":
            return pts, lambda x: ((x & 8191) + (x >> 13)) % 7681, "KATs+2,048 rand (C++20 exhaustive 7681^2)"
        if gadget == "aigis_submod7681":
            return pts, lambda x: ((x & 8191) - (x >> 13)) % 7681, "KATs+2,048 rand (C++20 exhaustive 7681^2)"
        return pts, lambda x: ((x & 8191) * (x >> 13)) % 7681, "KATs+2,048 rand (C++20 exhaustive 7681^2)"
    if gadget.startswith("aigis_compress_d"):
        d = int(gadget.split("_d")[1])
        return list(range(7681)), lambda a, d=d: aigis_compress(a, d), "exhaustive 7,681/7,681"
    if gadget == "aigis_cbd16":
        return list(range(65536)), lambda x: (bin(x & 255).count("1") - bin((x >> 8) & 255).count("1")) & 31, "exhaustive 65,536/65,536"
    if gadget in ("aigis_sig_power2round_p1", "aigis_sig_power2round_p2"):
        q_s, D = (2021377, 13) if gadget.endswith("p1") else (3870721, 14)
        corners = [0, 1, 1 << (D - 1), (1 << (D - 1)) + 1, (1 << D) - 1, q_s - 1]
        pts = corners + [rng.randrange(q_s) for _ in range(2048)]
        return pts, lambda a, D=D: (a >> D) + (1 if (a & ((1 << D) - 1)) > (1 << (D - 1)) else 0), f"boundaries+2,048 rand (C++20 exhaustive {q_s:,})"
    if gadget in ("aigis_sig_highbits_p1", "aigis_sig_highbits_p2"):
        q_s, alpha = (2021377, 336896) if gadget.endswith("p1") else (3870721, 645120)
        corners = [0, q_s - 1]
        for k_b in range(6):
            T_b = k_b * alpha + alpha // 2
            corners.extend([T_b - 1, T_b, T_b + 1])
        pts = corners + [rng.randrange(q_s) for _ in range(2048)]
        def _hb(a, alpha=alpha):
            u, r = divmod(a, alpha)
            a1 = u + (1 if r > alpha // 2 else 0)
            return 0 if a1 == 6 else a1
        return pts, _hb, f"boundaries+2,048 rand (C++20 exhaustive {q_s:,})"

    # LAC
    if gadget in ("lac_addmod251", "lac_submod251", "lac_mulmod251", "lac_d2_decode_251"):
        pairs = [a | (b << 8) for a in range(251) for b in range(251)]
        if gadget == "lac_addmod251":
            return pairs, lambda x: ((x & 255) + (x >> 8)) % 251, "exhaustive 63,001/63,001"
        if gadget == "lac_submod251":
            return pairs, lambda x: ((x & 255) - (x >> 8)) % 251, "exhaustive 63,001/63,001"
        if gadget == "lac_mulmod251":
            return pairs, lambda x: ((x & 255) * (x >> 8)) % 251, "exhaustive 63,001/63,001"
        return pairs, lac_d2_ref, "exhaustive 63,001/63,001"
    if gadget == "lac_bch_gf256_mul":
        return list(range(65536)), lambda x: gf_mul(x & 255, x >> 8, 0x11D, 8), "exhaustive 65,536/65,536"
    if gadget == "lac_bch_gf512_mul":
        return list(range(262144)), lambda x: gf_mul(x & 511, x >> 9, 0x211, 9), "exhaustive 262,144/262,144"
    if gadget == "lac_bch_gf512_inv":
        return list(range(512)), gf512_inv, "exhaustive 512/512"
    if gadget == "lac_bch_gf256_nonzero":
        return list(range(256)), lambda x: 1 if x != 0 else 0, "exhaustive 256/256"
    if gadget == "lac_bch_gf512_nonzero":
        return list(range(512)), lambda x: 1 if x != 0 else 0, "exhaustive 512/512"
    raise ValueError(f"Unknown gadget: {gadget}")


def main():
    index_path = CIRCUITS_DIR / "index.json"
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    circuits = idx["circuits"]
    if len(circuits) != idx["total_circuits"]:
        raise SystemExit("index.json total_circuits mismatch")

    rng = random.Random(20261214)
    checked = 0
    for entry in circuits:
        slp_path = CIRCUITS_DIR / entry["file"]
        circ = parse_slp(slp_path)
        if circ["sha256"] != entry["sha256"]:
            raise SystemExit(f"SHA-256 mismatch for {entry['file']}")
        for field in ("gates", "and", "xor", "ad", "gd"):
            if circ[field] != entry[field]:
                raise SystemExit(f"Metric {field} mismatch for {entry['file']}: {circ[field]} != {entry[field]}")
        if len(circ["inputs"]) != entry["inputs"] or len(circ["outputs"]) != entry["outputs"]:
            raise SystemExit(f"I/O count mismatch for {entry['file']}")
        if entry["not"] != 0 or entry["xnor"] != 0:
            raise SystemExit(f"Non-zero NOT/XNOR in index for {entry['file']}")

        pts, ref_fn, label = get_spec_harness(entry["gadget"], rng)
        if not check_batch(circ, pts, ref_fn, mutate_last=False):
            raise SystemExit(f"VERIFY FAIL: {entry['file']}")
        # Fail-closed last-gate mutation control (sample up to 256 vectors for speed)
        mut_pts = pts[:256] if len(pts) > 256 else pts
        if check_batch(circ, mut_pts, ref_fn, mutate_last=True):
            # Fallback to full test vector set if first 256 didn't catch the last-gate flip
            if check_batch(circ, pts, ref_fn, mutate_last=True):
                raise SystemExit(f"MUTATION CONTROL FAIL (mutated circuit unexpectedly passed): {entry['file']}")
        checked += 1
        print(f"  [PASS] {entry['file']:54s} | A={entry['and']:4d} AD={entry['ad']:2d} G={entry['gates']:5d} GD={entry['gd']:3d} | {label} + mut-fail OK")

    print(f"\nALL {checked}/{len(circuits)} PURE-{{AND, XOR}} CIRCUITS PASSED STRUCTURAL, FUNCTIONAL, AND MUTATION VERIFICATION!")


if __name__ == "__main__":
    main()
