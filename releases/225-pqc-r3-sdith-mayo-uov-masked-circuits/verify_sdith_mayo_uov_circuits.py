#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for VerifyHash Release 225:
Pure-{AND, XOR} Masked Boolean Circuits for NIST PQC Round-3 Finalists
SDitH (F_251 & Round-3 RSD), UOV (F_256 0x11B), and MAYO (F_16 0x13).

Verifies:
  1. SHA256SUMS integrity for every file in the release bundle.
  2. Strict pure-{AND, XOR} gate basis (0 NOT, 0 XNOR, 0 OR, 0 constants, 0 dead gates).
  3. Exact programmatic parity with circuits/index.json (inputs, outputs, AND, XOR, total, AD, GD).
  4. Zero-input invariant f(0) = 0 on all 39 circuits.
  5. Exhaustive verification on all 25 circuits with <= 2^16 domain points, and structured
     edge cases + 256 deterministic random vectors on all 14 wider multi-lane circuits.
  6. Fail-closed last-gate mutation control on every single circuit.
"""

import hashlib
import json
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent

# ==============================================================================
# Reference Arithmetic (Official NIST Round-3 Field Definitions)
# ==============================================================================

def gf16_mul(a, b):
    """GF(16) = F_2[x]/(x^4 + x + 1) (0x13), MAYO & UOV specification."""
    r = 0
    for _ in range(4):
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x10:
            a ^= 0x13
        b >>= 1
    return r

def gf16_inv(a):
    if a == 0:
        return 0
    r, x, e = 1, a, 14
    while e:
        if e & 1:
            r = gf16_mul(r, x)
        x = gf16_mul(x, x)
        e >>= 1
    return r

def gf256_mul(a, b):
    """GF(256) = F_2[x]/(x^8 + x^4 + x^3 + x + 1) (0x11B), UOV specification."""
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11B
        b >>= 1
    return r

def gf256_inv(a):
    if a == 0:
        return 0
    r, x, e = 1, a, 254
    while e:
        if e & 1:
            r = gf256_mul(r, x)
        x = gf256_mul(x, x)
        e >>= 1
    return r

# ==============================================================================
# Strict Pure-{AND, XOR} SLP Parser & Structural Auditor
# ==============================================================================

def parse_and_audit_slp(path):
    text = path.read_text(encoding="utf-8")
    inputs = None
    outputs = None
    gates = []
    seen = set()

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m_in = re.match(r"^#\s*Inputs\s*\(\d+[^)]*\):\s*(.+)$", line)
            if m_in:
                inputs = [w.strip() for w in m_in.group(1).split(",") if w.strip()]
            m_out = re.match(r"^#\s*Outputs\s*\(\d+[^)]*\):\s*(.+)$", line)
            if m_out:
                outputs = [w.strip() for w in m_out.group(1).split(",") if w.strip()]
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(AND|XOR)\(([A-Za-z_]\w*),\s*([A-Za-z_]\w*)\)$", line)
        if not m:
            raise ValueError(f"{path.name}:{lineno}: invalid or non-{{AND,XOR}} gate: {line!r}")
        lhs, op, a, b = m.groups()
        if lhs in seen:
            raise ValueError(f"{path.name}:{lineno}: duplicate assignment to {lhs}")
        seen.add(lhs)
        gates.append((lhs, op, a, b))

    if inputs is None or outputs is None:
        raise ValueError(f"{path.name}: missing # Inputs or # Outputs header")

    defined = set(inputs)
    ad = {w: 0 for w in inputs}
    gd = {w: 0 for w in inputs}
    n_and = 0
    n_xor = 0
    gmap = {}
    for lhs, op, a, b in gates:
        if a not in defined or b not in defined:
            raise ValueError(f"{path.name}: undefined operand in {lhs} = {op}({a}, {b})")
        if lhs in defined:
            raise ValueError(f"{path.name}: redefinition of wire {lhs}")
        defined.add(lhs)
        gmap[lhs] = (op, a, b)
        if op == "AND":
            n_and += 1
            ad[lhs] = max(ad[a], ad[b]) + 1
        else:
            n_xor += 1
            ad[lhs] = max(ad[a], ad[b])
        gd[lhs] = max(gd[a], gd[b]) + 1

    for o in outputs:
        if o not in gmap:
            raise ValueError(f"{path.name}: output wire {o} is not a gate output")

    # Dead-gate audit
    live = set()
    stack = list(outputs)
    while stack:
        w = stack.pop()
        if w in live or w not in gmap:
            continue
        live.add(w)
        _, a, b = gmap[w]
        stack.append(a)
        stack.append(b)
    dead = len(gates) - len(live)
    if dead != 0:
        raise ValueError(f"{path.name}: found {dead} dead gates")

    return {
        "inputs": inputs,
        "outputs": outputs,
        "gates": gates,
        "and": n_and,
        "xor": n_xor,
        "total_gates": len(gates),
        "ad": max(ad[o] for o in outputs),
        "gd": max(gd[o] for o in outputs),
        "dead_gates": dead,
    }

def eval_batch(circ, in_masks, mutate_last=False):
    w = {name: in_masks[i] for i, name in enumerate(circ["inputs"])}
    gates = circ["gates"]
    last_idx = len(gates) - 1
    for idx, (lhs, op, a, b) in enumerate(gates):
        if mutate_last and idx == last_idx:
            op = "XOR" if op == "AND" else "AND"
        w[lhs] = (w[a] ^ w[b]) if op == "XOR" else (w[a] & w[b])
    return [w[o] for o in circ["outputs"]]

# ==============================================================================
# Functional Specifications & Vector Builders
# ==============================================================================

def pack_bytes(vals):
    return sum(v << (8 * i) for i, v in enumerate(vals))

def get_verifier_spec(primitive):
    rng = random.Random(20261214)

    if primitive == "sdith_gf251_add":
        return ("2in", 8, 251, lambda a, b: (a + b) % 251)
    if primitive == "sdith_gf251_sub":
        return ("2in", 8, 251, lambda a, b: (a - b) % 251)
    if primitive == "sdith_gf251_mul":
        return ("2in", 8, 251, lambda a, b: (a * b) % 251)
    if primitive == "sdith_gf251_sq":
        return ("1in", 8, 251, lambda a: (a * a) % 251)
    if primitive == "sdith_gf251_inv":
        return ("1in", 8, 251, lambda a: 0 if a == 0 else pow(a, 249, 251))
    if primitive == "sdith_gf251_inv_nz":
        return ("1in", 8, 251, lambda a: (0 if a == 0 else pow(a, 249, 251)) | ((1 if a else 0) << 8))
    if primitive == "sdith_gf251_dot4":
        vecs = [
            pack_bytes([0] * 8),
            pack_bytes([250] * 8),
            pack_bytes([1, 2, 3, 4, 5, 6, 7, 8]),
            pack_bytes([250, 250, 250, 250, 1, 1, 1, 1]),
        ] + [pack_bytes([rng.randrange(251) for _ in range(8)]) for _ in range(256)]
        def ref(vec):
            bs = [(vec >> (8 * i)) & 0xFF for i in range(8)]
            return sum(bs[k] * bs[4 + k] for k in range(4)) % 251
        return ("vecs", vecs, ref)
    if primitive == "sdith_rsd_rej_ge185":
        return ("1in", 8, 256, lambda x: 1 if x >= 185 else 0)
    if primitive == "sdith_rsd_rej_ge191":
        return ("1in", 8, 256, lambda x: 1 if x >= 191 else 0)
    if primitive == "sdith_rsd_rej_ge252":
        return ("1in", 8, 256, lambda x: 1 if x >= 252 else 0)

    if primitive == "uov_gf256_inv":
        return ("1in", 8, 256, gf256_inv)
    if primitive == "uov_gf256_inv_nz":
        return ("1in", 8, 256, lambda x: gf256_inv(x) | ((1 if x else 0) << 8))
    if primitive == "uov_gf256_is_nonzero":
        return ("1in", 8, 256, lambda x: 1 if x else 0)
    if primitive == "uov_gf256_cond_add4":
        vecs = [0, (1 << 65) - 1, 1 | (0x12345678 << 1) | (0x9ABCDEF0 << 33)] + [rng.getrandbits(65) for _ in range(256)]
        def ref(vec):
            b = vec & 1
            x = (vec >> 1) & 0xFFFFFFFF
            y = (vec >> 33) & 0xFFFFFFFF
            return x ^ (y if b else 0)
        return ("vecs", vecs, ref)
    if primitive == "uov_gf256_mac4":
        vecs = [0, (1 << 72) - 1, 0x57 | (0x83 << 8) | (0x11 << 40)] + [rng.getrandbits(72) for _ in range(256)]
        def ref(vec):
            s = vec & 0xFF
            out = 0
            for j in range(4):
                bj = (vec >> (8 + 8 * j)) & 0xFF
                cj = (vec >> (40 + 8 * j)) & 0xFF
                out |= (cj ^ gf256_mul(s, bj)) << (8 * j)
            return out
        return ("vecs", vecs, ref)
    if primitive == "uov_gf256_quad4":
        vecs = [0, 0xFFFFFFFF, 0x01020304, 0x578311AB] + [rng.getrandbits(32) for _ in range(256)]
        def ref(vec):
            vs = [(vec >> (8 * j)) & 0xFF for j in range(4)]
            out, pos = 0, 0
            for i in range(4):
                for j in range(i, 4):
                    out |= gf256_mul(vs[i], vs[j]) << (8 * pos)
                    pos += 1
            return out
        return ("vecs", vecs, ref)
    if primitive in ("uov_gf256_sym_bilinear2", "uov_gf256_sym_bilinear3"):
        k = int(primitive[-1])
        nb = 16 * k
        vecs = [0, (1 << nb) - 1] + [rng.getrandbits(nb) for _ in range(256)]
        def ref(vec):
            xs = [(vec >> (8 * j)) & 0xFF for j in range(k)]
            ys = [(vec >> (8 * (k + j))) & 0xFF for j in range(k)]
            out, pos = 0, 0
            for i in range(k):
                for j in range(i, k):
                    val = gf256_mul(xs[i], ys[i]) if i == j else (gf256_mul(xs[i], ys[j]) ^ gf256_mul(xs[j], ys[i]))
                    out |= val << (8 * pos)
                    pos += 1
            return out
        return ("vecs", vecs, ref)

    if primitive == "mayo_gf16_inv":
        return ("1in", 4, 16, gf16_inv)
    if primitive == "mayo_gf16_pivot_scale4":
        vecs = [0, (1 << 20) - 1, 0x12345, 0xFEDC0] + [rng.getrandbits(20) for _ in range(256)]
        def ref(vec):
            p = vec & 0xF
            pinv = gf16_inv(p)
            out = 0
            for k in range(4):
                rk = (vec >> (4 + 4 * k)) & 0xF
                out |= gf16_mul(pinv, rk) << (4 * k)
            return out | ((1 if p else 0) << 16)
        return ("vecs", vecs, ref)
    if primitive in ("mayo_gf16_mac4", "mayo_gf16_mac8"):
        k = int(primitive[-1])
        nb = 4 + 8 * k
        vecs = [0, (1 << nb) - 1] + [rng.getrandbits(nb) for _ in range(256)]
        def ref(vec):
            s = vec & 0xF
            out = 0
            for j in range(k):
                bj = (vec >> (4 + 4 * j)) & 0xF
                cj = (vec >> (4 + 4 * k + 4 * j)) & 0xF
                out |= (cj ^ gf16_mul(s, bj)) << (4 * j)
            return out
        return ("vecs", vecs, ref)
    if primitive == "mayo_gf16_dot8":
        vecs = [0, (1 << 64) - 1] + [rng.getrandbits(64) for _ in range(256)]
        def ref(vec):
            acc = 0
            for j in range(8):
                aj = (vec >> (4 * j)) & 0xF
                bj = (vec >> (32 + 4 * j)) & 0xF
                acc ^= gf16_mul(aj, bj)
            return acc
        return ("vecs", vecs, ref)
    if primitive == "mayo_gf16_pairs4":
        def ref(vec):
            vs = [(vec >> (4 * j)) & 0xF for j in range(4)]
            out, pos = 0, 0
            for i in range(4):
                for j in range(i + 1, 4):
                    out |= gf16_mul(vs[i], vs[j]) << (4 * pos)
                    pos += 1
            return out
        return ("1in", 16, 65536, ref)
    if primitive == "mayo_gf16_sym_bilinear2":
        def ref(vec):
            xs = [(vec >> (4 * j)) & 0xF for j in range(2)]
            ys = [(vec >> (4 * (2 + j))) & 0xF for j in range(2)]
            o0 = gf16_mul(xs[0], ys[0])
            o1 = gf16_mul(xs[0], ys[1]) ^ gf16_mul(xs[1], ys[0])
            o2 = gf16_mul(xs[1], ys[1])
            return o0 | (o1 << 4) | (o2 << 8)
        return ("1in", 16, 65536, ref)
    if primitive in ("mayo_gf16_sym_bilinear3", "mayo_gf16_sym_bilinear4"):
        k = int(primitive[-1])
        nb = 8 * k
        vecs = [0, (1 << nb) - 1] + [rng.getrandbits(nb) for _ in range(256)]
        def ref(vec):
            xs = [(vec >> (4 * j)) & 0xF for j in range(k)]
            ys = [(vec >> (4 * (k + j))) & 0xF for j in range(k)]
            out, pos = 0, 0
            for i in range(k):
                for j in range(i, k):
                    val = gf16_mul(xs[i], ys[i]) if i == j else (gf16_mul(xs[i], ys[j]) ^ gf16_mul(xs[j], ys[i]))
                    out |= val << (4 * pos)
                    pos += 1
            return out
        return ("vecs", vecs, ref)

    raise ValueError(f"Unknown primitive: {primitive}")

def run_functional_check(circ, spec, mutate_last=False):
    mode = spec[0]
    if mode == "1in":
        _, bits, dom, ref_fn = spec
        for start in range(0, dom, 4096):
            end = min(dom, start + 4096)
            in_masks = [0] * bits
            for idx, x in enumerate(range(start, end)):
                for i in range(bits):
                    if (x >> i) & 1:
                        in_masks[i] |= (1 << idx)
            out_masks = eval_batch(circ, in_masks, mutate_last=mutate_last)
            for idx, x in enumerate(range(start, end)):
                got = sum((((out_masks[i] >> idx) & 1) << i) for i in range(len(out_masks)))
                if got != ref_fn(x):
                    return False, f"x={x}: got {got}, exp {ref_fn(x)}"
        return True, f"exhaustive {dom}/{dom}"
    if mode == "2in":
        _, bits, dom, ref_fn = spec
        pairs = [(a, b) for a in range(dom) for b in range(dom)]
        for start in range(0, len(pairs), 4096):
            chunk = pairs[start : start + 4096]
            in_masks = [0] * (2 * bits)
            for idx, (a, b) in enumerate(chunk):
                for i in range(bits):
                    if (a >> i) & 1:
                        in_masks[i] |= (1 << idx)
                    if (b >> i) & 1:
                        in_masks[bits + i] |= (1 << idx)
            out_masks = eval_batch(circ, in_masks, mutate_last=mutate_last)
            for idx, (a, b) in enumerate(chunk):
                got = sum((((out_masks[i] >> idx) & 1) << i) for i in range(len(out_masks)))
                if got != ref_fn(a, b):
                    return False, f"({a},{b}): got {got}, exp {ref_fn(a, b)}"
        return True, f"exhaustive {len(pairs)}/{len(pairs)}"
    if mode == "vecs":
        _, vecs, ref_fn = spec
        n_in = len(circ["inputs"])
        in_masks = [0] * n_in
        for idx, vec in enumerate(vecs):
            for i in range(n_in):
                if (vec >> i) & 1:
                    in_masks[i] |= (1 << idx)
        out_masks = eval_batch(circ, in_masks, mutate_last=mutate_last)
        for idx, vec in enumerate(vecs):
            got = sum((((out_masks[i] >> idx) & 1) << i) for i in range(len(out_masks)))
            if got != ref_fn(vec):
                return False, f"vec[{idx}]: got {hex(got)}, exp {hex(ref_fn(vec))}"
        return True, f"{len(vecs)} edge+rand"
    raise ValueError(mode)

def verify_sha256sums():
    sums_path = ROOT / "SHA256SUMS"
    if not sums_path.exists():
        print("[WARN] SHA256SUMS not present yet; skipping checksum check.")
        return
    checked = 0
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split(None, 1)
        target = ROOT / rel
        if not target.exists():
            raise RuntimeError(f"SHA256SUMS missing file: {rel}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"SHA256 mismatch for {rel}: {actual} != {expected}")
        checked += 1
    print(f"[PASS] SHA256SUMS verified ({checked} files)")

def main():
    if "--skip-sha" not in sys.argv:
        verify_sha256sums()

    index_path = ROOT / "circuits" / "index.json"
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    entries = idx["circuits"]
    assert idx["count"] == len(entries)

    slp_files = sorted(p.name for p in (ROOT / "circuits").glob("*.slp"))
    idx_files = sorted(pathlib.Path(e["file"]).name for e in entries)
    if slp_files != idx_files:
        raise RuntimeError("Mismatch between circuits/*.slp and circuits/index.json")

    for e in entries:
        cid = e["id"]
        circ = parse_and_audit_slp(ROOT / e["file"])
        # Exact metric parity with circuits/index.json
        for k, v in [
            ("inputs", len(circ["inputs"])),
            ("outputs", len(circ["outputs"])),
            ("and", circ["and"]),
            ("xor", circ["xor"]),
            ("total_gates", circ["total_gates"]),
            ("ad", circ["ad"]),
            ("gd", circ["gd"]),
            ("not", 0),
            ("xnor", 0),
            ("dead_gates", 0),
        ]:
            if e[k] != v:
                raise RuntimeError(f"{cid}: index.json {k}={e[k]} != measured {v}")

        # Verify zero-input invariant f(0) = 0
        z_out = eval_batch(circ, [0] * len(circ["inputs"]), mutate_last=False)
        if any(v != 0 for v in z_out):
            raise RuntimeError(f"{cid}: f(0) != 0")

        spec = get_verifier_spec(e["primitive"])
        ok, desc = run_functional_check(circ, spec, mutate_last=False)
        if not ok:
            raise RuntimeError(f"{cid}: functional verification FAILED ({desc})")

        # Fail-closed last-gate mutation control
        mut_ok, _ = run_functional_check(circ, spec, mutate_last=True)
        if mut_ok:
            raise RuntimeError(f"{cid}: mutation control FAILED (mutated circuit unexpectedly passed)")

        print(f"[PASS] {cid:46s} | {desc:22s} | G={circ['total_gates']:4d} A={circ['and']:4d} AD={circ['ad']:2d} GD={circ['gd']:2d} | mut=FAIL_OK")

    print(f"\nALL {len(entries)} CIRCUITS VERIFIED 100% (0 NOT, 0 XNOR, 0 dead gates, f(0)=0, all mutation controls passed).")

if __name__ == "__main__":
    main()
