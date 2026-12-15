#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for VerifyHash release 284:
  Short Addition Chains and Minimal-Operation Algebraic Circuits for
  Arithmetization-Oriented Primitives (Arion, Neptune, Rescue-Prime / Griffin / Anemoi).

Verifies:
  1. All 19 prime-field addition chains (.chain):
     - Exact syntax, strict topological ordering, 0 dead steps
     - Exact exponent identity a_L == alpha^{-1} mod (p - 1) and (e * alpha) == 1 mod (p - 1)
     - Exact S (squaring), M (multiplication), and L = S + M counts matching index.json and filenames
     - Multi-element modular exponentiation evaluation in F_p: chain(x) == x^e mod p and chain(x)^alpha == x mod p
     - Fail-closed mutation control (perturbing the last step must fail verification)
  2. All 9 algebraic straight-line programs (.aslp) for Neptune and Arion:
     - Exact syntax, valid topological order, 0 dead gates, 0 unused inputs
     - Exact operation counts (add, sub, dbl, sqr, mul, cmul, cadd, depth) matching index.json
     - Exact functional equivalence against independent specifications over 4 prime fields
       (BN254 F_r, BLS12-381 F_r, Goldilocks, BabyBear) on corners + 128 random vectors each
     - Fail-closed mutation control (perturbing the final gate must fail verification)
"""
import json
import math
import pathlib
import random
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
INDEX_PATH = ROOT / "circuits" / "index.json"

TEST_PRIMES = [
    ("BN254_Fr",     21888242871839275222246405745257275088548364400416034343698204186575808495617),
    ("BLS12_381_Fr", 52435875175126190479447740508185965837690552500527637822603658699938581184513),
    ("Goldilocks",   2**64 - 2**32 + 1),
    ("BabyBear",     2**31 - 2**27 + 1),
]


def parse_chain(path: pathlib.Path):
    ops = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        left, right = line.split(":")
        step_k = int(left.strip())
        parts = right.strip().split()
        if len(parts) != 2:
            raise ValueError(f"{path.name}: malformed step '{line}'")
        i, j = int(parts[0]), int(parts[1])
        if step_k != len(ops) + 1:
            raise ValueError(f"{path.name}: expected step {len(ops)+1}, got {step_k}")
        if not (0 <= i <= j < step_k):
            raise ValueError(f"{path.name}: invalid indices ({i}, {j}) at step {step_k}")
        ops.append((i, j))
    return ops


def eval_chain_int(ops):
    vals = [1]
    for i, j in ops:
        vals.append(vals[i] + vals[j])
    return vals


def eval_chain_mod(ops, x, p):
    vals = [x % p]
    for i, j in ops:
        if i == j:
            vals.append((vals[i] * vals[i]) % p)
        else:
            vals.append((vals[i] * vals[j]) % p)
    return vals[-1]


def verify_chain_entry(entry, rng):
    path = ROOT / entry["file"]
    if not path.exists():
        raise FileNotFoundError(f"Missing chain file: {path}")
    ops = parse_chain(path)
    vals = eval_chain_int(ops)

    p = int(entry["modulus_hex"], 16)
    alpha = int(entry["alpha"])
    e = int(entry["exponent_hex"], 16)

    assert math.gcd(alpha, p - 1) == 1, f"{entry['id']}: gcd(alpha, p-1) != 1"
    assert (e * alpha) % (p - 1) == 1, f"{entry['id']}: e * alpha != 1 mod (p-1)"
    assert vals[-1] == e, f"{entry['id']}: final chain value mismatch"

    length = len(ops)
    sq = sum(1 for i, j in ops if i == j)
    mu = sum(1 for i, j in ops if i != j)
    assert length == entry["length"], f"{entry['id']}: length mismatch"
    assert sq == entry["S"], f"{entry['id']}: S mismatch"
    assert mu == entry["M"], f"{entry['id']}: M mismatch"
    assert length == sq + mu
    expected_name = f"{entry['id']}_l{length}_s{sq}_m{mu}.chain"
    assert path.name == expected_name, f"{entry['id']}: filename {path.name} != {expected_name}"

    # Verify zero dead steps
    used = set()
    for i, j in ops:
        used.add(i)
        used.add(j)
    for k in range(len(vals) - 1):
        assert k in used, f"{entry['id']}: dead step {k}"

    # Verify modular field evaluation on corners + 12 deterministic random field elements
    test_xs = [0, 1, 2, p - 1] + [rng.randrange(2, p - 1) for _ in range(12)]
    for x in test_xs:
        y = eval_chain_mod(ops, x, p)
        assert y == pow(x, e, p), f"{entry['id']}: pow mismatch at x={x}"
        assert pow(y, alpha, p) == x % p, f"{entry['id']}: inverse map failed at x={x}"

    # Fail-closed mutation control: perturb final step indices
    mut_ops = list(ops)
    li, lj = mut_ops[-1]
    new_i = li - 1 if li > 0 else li + 1
    if new_i > lj:
        new_i, lj = lj, new_i
    mut_ops[-1] = (new_i, lj)
    mut_vals = eval_chain_int(mut_ops)
    assert mut_vals[-1] != e, f"{entry['id']}: mutation control unexpectedly matched target!"

    print(
        f"  [PASS] {path.name:42s} | L={length:3d} ({sq:3d}S+{mu:2d}M) "
        f"vs addchain={entry['addchain_baseline']:3d} ({entry['delta']:+3d}) | 16 F_p vectors + mut-fail"
    )


def parse_aslp(path: pathlib.Path):
    inputs = []
    outputs = []
    consts = []
    gates = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if line.startswith("# inputs:"):
                inputs = line.split(":", 1)[1].strip().split()
            elif line.startswith("# outputs:"):
                outputs = line.split(":", 1)[1].strip().split()
            elif line.startswith("# consts:"):
                c = line.split(":", 1)[1].strip()
                consts = [] if c == "none" else c.split()
            continue
        lhs, rhs = [s.strip() for s in line.split("=", 1)]
        toks = rhs.split()
        if len(toks) == 3 and toks[1] == "+":
            if toks[2] in consts:
                gates.append((lhs, "cadd", toks[0], toks[2]))
            else:
                gates.append((lhs, "add", toks[0], toks[2]))
        elif len(toks) == 3 and toks[1] == "-":
            gates.append((lhs, "sub", toks[0], toks[2]))
        elif len(toks) == 3 and toks[0] == "2" and toks[1] == "*":
            gates.append((lhs, "dbl", toks[2], None))
        elif len(toks) == 3 and toks[1] == "^" and toks[2] == "2":
            gates.append((lhs, "sqr", toks[0], None))
        elif len(toks) == 3 and toks[1] == "*":
            if toks[0] in consts:
                gates.append((lhs, "cmul", toks[2], toks[0]))
            else:
                gates.append((lhs, "mul", toks[0], toks[2]))
        else:
            raise ValueError(f"{path.name}: unparsed gate '{line}'")
    return inputs, outputs, consts, gates


def eval_aslp(gates, in_map, const_map, p):
    env = {k: v % p for k, v in in_map.items()}
    for out, op, a, b in gates:
        if op == "add":
            env[out] = (env[a] + env[b]) % p
        elif op == "sub":
            env[out] = (env[a] - env[b]) % p
        elif op == "dbl":
            env[out] = (env[a] + env[a]) % p
        elif op == "sqr":
            env[out] = (env[a] * env[a]) % p
        elif op == "mul":
            env[out] = (env[a] * env[b]) % p
        elif op == "cmul":
            env[out] = (env[a] * const_map[b]) % p
        elif op == "cadd":
            env[out] = (env[a] + const_map[b]) % p
        else:
            raise ValueError(op)
    return env


def ref_neptune_sbox(x0, x1, alpha, beta, gamma, p):
    d = (x0 - x1) % p
    q = (beta * d * d) % p
    t = (alpha * (x0 - 2 * x1) - q + gamma) % p
    w = (beta * t * t) % p
    y0 = (alpha * alpha * (2 * x0 + x1) + 3 * alpha * q + w) % p
    y1 = (alpha * alpha * (x0 + 3 * x1) + 4 * alpha * q + w) % p
    return [y0, y1]


def ref_neptune_m8(xs, p):
    out = list(xs)
    out[1], out[7] = out[7], out[1]
    out[3], out[5] = out[5], out[3]
    s1 = (xs[0] + xs[2] + xs[4] + xs[6]) % p
    s2 = (xs[1] + xs[3] + xs[5] + xs[7]) % p
    rot = out[2:] + out[:2]
    res = [(2 * out[i] + rot[i] + (s1 if i % 2 == 0 else s2)) % p for i in range(8)]
    res[3], res[7] = res[7], res[3]
    return res


def ref_arion_circ(xs, p):
    n = len(xs)
    return [sum((((j - i) % n) + 1) * xs[j] for j in range(n)) % p for i in range(n)]


def verify_aslp_entry(entry, rng):
    path = ROOT / entry["file"]
    if not path.exists():
        raise FileNotFoundError(f"Missing ASLP file: {path}")
    inputs, outputs, consts, gates = parse_aslp(path)

    # Structural audit: valid topological order, 0 dead gates, 0 unused inputs
    defined = set(inputs)
    used = set(outputs)
    counts = {"add": 0, "sub": 0, "dbl": 0, "sqr": 0, "mul": 0, "cmul": 0, "cadd": 0}
    depth = {w: 0 for w in inputs}
    for out, op, a, b in gates:
        assert a in defined, f"{entry['id']}: undefined wire {a}"
        used.add(a)
        if op in ("add", "sub", "mul"):
            assert b in defined, f"{entry['id']}: undefined wire {b}"
            used.add(b)
            db = depth[b]
        else:
            db = 0
        assert out not in defined, f"{entry['id']}: duplicate wire {out}"
        defined.add(out)
        counts[op] += 1
        depth[out] = max(depth[a], db) + 1
    for w in inputs:
        assert w in used, f"{entry['id']}: unused input {w}"
    for out, _, _, _ in gates:
        assert out in used, f"{entry['id']}: dead gate {out}"
    max_depth = max(depth[w] for w in outputs)
    lin = counts["add"] + counts["sub"] + counts["dbl"]

    assert len(inputs) == entry["inputs"]
    assert len(outputs) == entry["outputs"]
    assert len(gates) == entry["total_ops"]
    assert lin == entry["linear_ops"]
    for k in counts:
        assert counts[k] == entry[k], f"{entry['id']}: {k} count mismatch"
    assert max_depth == entry["depth"], f"{entry['id']}: depth mismatch"

    cid = entry["id"]
    total_vecs = 0
    for _, p in TEST_PRIMES:
        # Build corners + 128 random vectors
        n_in = len(inputs)
        vecs = [[0] * n_in, [1] * n_in, [p - 1] * n_in]
        for idx_b in range(n_in):
            evec = [0] * n_in
            evec[idx_b] = 1
            vecs.append(evec)
        for _ in range(128):
            vecs.append([rng.randrange(p) for _ in range(n_in)])

        for v in vecs:
            in_map = {inputs[i]: v[i] for i in range(n_in)}
            if cid == "neptune_sbox_prime_unit":
                gamma = rng.randrange(p)
                cmap = {"gamma": gamma}
                ref = ref_neptune_sbox(v[0], v[1], 1, 1, gamma, p)
            elif cid == "neptune_sbox_prime_general":
                alpha = rng.randrange(1, p)
                beta = rng.randrange(1, p)
                gamma = rng.randrange(p)
                inva = pow(alpha, -1, p)
                cmap = {"c1": (beta * inva) % p, "c2": (gamma * inva) % p, "beta": beta, "c3": (alpha * alpha) % p}
                ref = ref_neptune_sbox(v[0], v[1], alpha, beta, gamma, p)
            elif cid == "neptune_external_matmul_8":
                cmap = {}
                ref = ref_neptune_m8(v, p)
            elif cid.startswith("arion_circ_"):
                cmap = {}
                ref = ref_arion_circ(v, p)
            else:
                raise ValueError(f"Unknown circuit id: {cid}")

            env = eval_aslp(gates, in_map, cmap, p)
            got = [env[w] for w in outputs]
            assert got == ref, f"{cid}: mismatch on field p={p}"
            total_vecs += 1

    # Fail-closed mutation control: perturb last gate (replace op or swap operand)
    mut_gates = list(gates)
    lo, lop, la, lb = mut_gates[-1]
    if lop == "add":
        mut_gates[-1] = (lo, "sub", la, lb)
    elif lop == "sub":
        mut_gates[-1] = (lo, "add", la, lb)
    elif lop == "cmul":
        mut_gates[-1] = (lo, "dbl", la, None)
    else:
        mut_gates[-1] = (lo, "dbl", la, None)

    p = TEST_PRIMES[0][1]
    caught = False
    for _ in range(8):
        v = [rng.randrange(1, p) for _ in range(len(inputs))]
        in_map = {inputs[i]: v[i] for i in range(len(inputs))}
        if cid == "neptune_sbox_prime_unit":
            gamma = rng.randrange(1, p)
            cmap = {"gamma": gamma}
            ref = ref_neptune_sbox(v[0], v[1], 1, 1, gamma, p)
        elif cid == "neptune_sbox_prime_general":
            alpha = rng.randrange(2, p)
            beta = rng.randrange(2, p)
            gamma = rng.randrange(1, p)
            inva = pow(alpha, -1, p)
            cmap = {"c1": (beta * inva) % p, "c2": (gamma * inva) % p, "beta": beta, "c3": (alpha * alpha) % p}
            ref = ref_neptune_sbox(v[0], v[1], alpha, beta, gamma, p)
        elif cid == "neptune_external_matmul_8":
            cmap = {}
            ref = ref_neptune_m8(v, p)
        else:
            cmap = {}
            ref = ref_arion_circ(v, p)
        got = [eval_aslp(mut_gates, in_map, cmap, p)[w] for w in outputs]
        if got != ref:
            caught = True
            break
    assert caught, f"{cid}: fail-closed mutation control did not fail!"

    print(
        f"  [PASS] {path.name:34s} | total={len(gates):3d} lin={lin:3d} "
        f"(add={counts['add']:2d} sub={counts['sub']:2d} dbl={counts['dbl']:2d} sqr={counts['sqr']} cmul={counts['cmul']}) "
        f"depth={max_depth:2d} | {total_vecs} vectors + mut-fail"
    )


def main():
    t0 = time.time()
    idx = json.loads(INDEX_PATH.read_text())
    rng = random.Random(20261215)

    chains = idx["addition_chains"]
    circuits = idx["algebraic_circuits"]
    assert len(chains) == idx["chain_count"]
    assert len(circuits) == idx["aslp_count"]

    print(f"=== Verifying {len(chains)} Prime-Field Addition Chains ===")
    for entry in chains:
        verify_chain_entry(entry, rng)

    print(f"\n=== Verifying {len(circuits)} Algebraic Straight-Line Programs ===")
    for entry in circuits:
        verify_aslp_entry(entry, rng)

    dt = time.time() - t0
    print(
        f"\nALL {len(chains)} ADDITION CHAINS AND {len(circuits)} ALGEBRAIC CIRCUITS VERIFIED 100% PASS "
        f"(0 dead steps/gates, 0 unused inputs, all mutation controls caught) in {dt:.2f}s."
    )


if __name__ == "__main__":
    main()
