# NIST FN-DSA (Falcon, $q = 12289$) Masking-Friendly Pure-{AND, XOR} Boolean Circuits

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25152629.svg)](https://doi.org/10.5281/zenodo.25152629)

A suite of **22 pure-`{AND, XOR}` Boolean circuits** (`0 XNOR`, `0 NOT`, `0` dead gates) targeting side-channel masked gadget compilers for **NIST FIPS 206 FN-DSA (Falcon)** over the prime field $\mathbb{Z}_{12289}$ ($q = 3 \cdot 2^{12} + 1$) and its exact 72-bit discrete half-Gaussian `BaseSampler` (Falcon Specification v1.2, Algorithm 12, Table 3.1).

The circuits themselves are unmasked combinational netlists (no probing or SNI masking proof is included or claimed); because every circuit uses strictly the two-gate basis `{AND, XOR}` with zero inversions and zero constant-1 injections ($f(0) = 0$ on every primitive), every `XOR` gate executes locally per Boolean share at zero randomness cost when compiled with a standard Boolean masking gadget, and masking overhead scales solely with the explicit `AND` count and multiplicative depth (`AD`).

---

## Key Algebraic Results

1. **Exact 3-Quotient Reduction mod $q = 3 \cdot 2^{12} + 1$ (`modred28`, `modmul`, `modsqr`):**
   Writing any 28-bit product $P \in [0, 12288^2]$ as $P = L + H \cdot 2^{12}$ ($L \in [0, 2^{12}-1]$, $H \in [0, 36864]$) and dividing $H = 3Q + R$ ($R \in \{0,1,2\}$, $Q \in [0, 12288]$) yields
   $$P = L + R \cdot 2^{12} + Q \cdot (3 \cdot 2^{12}) \equiv (L + R \cdot 2^{12}) - Q \pmod{12289},$$
   where both $L + R \cdot 2^{12} \le 12287$ and $Q \le 12288$ are already strictly less than $q$, eliminating Barrett multiplication altogether.
   - **`min_and` (`modred28`):** Exact 3-state $\mathbb{Z}_3$ division-by-3 automaton paired with a 27-AND modular subtractor reduces any 28-bit product in **56 AND gates** (vs. generic Barrett reduction).
   - **`min_ad` (`modred28`, `modmul`, `modsqr`):** Since $4 \equiv 1 \pmod 3$, grouping $H$ into 2-bit radix-4 blocks reduces all suffix remainders $(H \gg 2k) \bmod 3$ to an Abelian $\mathbb{Z}_3$ prefix sum whose group law $(x_1,x_0) +_3 (y_1,y_0)$ takes **3 AND gates at `AD = 1`**, yielding **`AD = 10`** for exact 28-bit reduction and **`AD = 16`** (with **720 ANDs**) for full $14 \times 14 \bmod 12289$ multiplication via parallel $\mathbb{Z}_3$ division on the Dadda carry-save rows.

2. **Monotone Prefix-Invariant Modular Addition, Subtraction & Centering (`modadd`, `modsub`, `centered_modq`):**
   Exploiting $q = 3 \cdot 2^{12} + 1$ and $6145 = 3 \cdot 2^{11} + 1$, the single conditional borrow/carry chain simultaneously computes the threshold predicate and the low-bit correction without a second full adder:
   - `fndsa_modadd_min_and`: **29 ANDs** (`0 XNOR`); `fndsa_modadd_min_ad`: **`AD = 5`** (matching the algebraic degree bound $\lceil \log_2 26 \rceil = 5$).
   - `fndsa_modsub_min_and`: **27 ANDs** (`0 XNOR`); `fndsa_modsub_min_ad`: **`AD = 5`**.
   - `fndsa_centered_modq_min_and`: **14 ANDs** (`0 XNOR`, 50.0% fewer ANDs than our prior self-baseline #055).
   - Fused `half_add_modq` and `half_sub_modq` primitives cut Gentleman–Sande INTT butterfly cost to **476 ANDs** (`min_and`) and **`AD = 22`** (`min_ad`).

3. **Affine-Subspace Leaf Packing for 72-bit Falcon `BaseSampler` (`basesampler_ky`):**
   Evaluating Knuth–Yao discrete Gaussian DDG trees via minimized Boolean expressions of the input random bits was pioneered in the unmasked constant-time setting by Karmakar et al. (IEEE TC 2018; DAC 2019 / IACR ePrint 2019/267, which targeted unmasked Falcon parameters $\sigma = 2, n = 128$ and reported clock cycles without AND-gate counts). In the masked setting, Abou Haidar & Hoffmann (IACR ePrint 2026/2287) show that evaluating all $L$ leaves along the public Knuth–Yao tree order requires exactly $L - 2$ masked AND gadgets ($L = 460 \implies L - 2 = 458$ ANDs for Falcon's exact 72-bit `RCDT` probabilities). Packing same-depth leaves into 4-leaf affine subspaces ($z_0 \oplus z_1 \oplus z_2 \oplus z_3 = 0$, costing 2 ANDs instead of 3) and low-degree 8-leaf subspaces (costing 3–6 ANDs instead of 7) preserves the exact 72-bit probability mass $\Pr[Z = z] = p_z / 2^{72}$ over uniform $u \in \{0,1\}^{72}$ (note that the circuits match Falcon's exact output distribution rather than reproducing the point-by-point RCDT comparison map of Falcon Alg. 12) while improving on the $L - 2$ count of the tree-order evaluation:
   - `fndsa_basesampler_ky_min_and`: **375 ANDs** (`0 XNOR`, `0 NOT`), saving **83 masked AND gates (-18.1%)** relative to $L - 2 = 458$.
   - `fndsa_basesampler_ky_min_ad`: **`AD = 7`** (`0 XNOR`, `0 NOT`), matching the algebraic-degree lower bound $\lceil \log_2 72 \rceil = 7$ (since output bit $y_1$ has odd Hamming weight over $\{0,1\}^{72}$, giving algebraic degree 72).
   - Both circuits are mathematically proved exact across all $2^{72} = 4{,}722{,}366{,}482{,}869{,}645{,}213{,}696$ inputs by an independent black-box 3-valued Kleene logic evaluator inside `verify_fndsa_masked.py`.

---

## Complete Circuit Suite (22 Pure-`{AND, XOR}` Circuits)

All numbers below are generated directly from [`circuits/index.json`](circuits/index.json).

| Circuit | In | Out | AND | AD | XOR | XNOR | NOT | Total Gates | GD | Verification |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `fndsa_half_modq_min_and` | 14 | 14 | **13** | **13** | 19 | 0 | 0 | 32 | 17 | exhaustive 12,289/12,289 |
| `fndsa_half_modq_min_ad` | 14 | 14 | **39** | **4** | 19 | 0 | 0 | 58 | 7 | exhaustive 12,289/12,289 |
| `fndsa_centered_modq_min_and` | 14 | 14 | **14** | **14** | 41 | 0 | 0 | 55 | 28 | exhaustive 12,289/12,289 |
| `fndsa_centered_modq_min_ad` | 14 | 14 | **31** | **4** | 69 | 0 | 0 | 100 | 10 | exhaustive 12,289/12,289 |
| `fndsa_sign_norm_sq_min_and` | 14 | 26 | **171** | **36** | 324 | 0 | 0 | 495 | 93 | exhaustive 12,289/12,289 |
| `fndsa_sign_norm_sq_min_ad` | 14 | 26 | **283** | **13** | 349 | 0 | 0 | 632 | 31 | exhaustive 12,289/12,289 |
| `fndsa_modadd_min_and` | 28 | 14 | **29** | **27** | 95 | 0 | 0 | 124 | 68 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_modadd_min_ad` | 28 | 14 | **245** | **5** | 285 | 0 | 0 | 530 | 15 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_modsub_min_and` | 28 | 14 | **27** | **27** | 84 | 0 | 0 | 111 | 70 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_modsub_min_ad` | 28 | 14 | **174** | **5** | 294 | 0 | 0 | 468 | 17 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_modred28_min_and` | 28 | 14 | **56** | **42** | 156 | 0 | 0 | 212 | 106 | exhaustive 150,994,945/150,994,945 ([0..12288^2] C++20) + 8,204 py |
| `fndsa_modred28_min_ad` | 28 | 14 | **254** | **10** | 468 | 0 | 0 | 722 | 31 | exhaustive 150,994,945/150,994,945 ([0..12288^2] C++20) + 8,204 py |
| `fndsa_modsqr_min_and` | 14 | 14 | **238** | **68** | 491 | 0 | 0 | 729 | 180 | exhaustive 12,289/12,289 |
| `fndsa_modsqr_min_ad` | 14 | 14 | **460** | **15** | 926 | 0 | 0 | 1386 | 48 | exhaustive 12,289/12,289 |
| `fndsa_modmul_min_and` | 28 | 14 | **418** | **69** | 959 | 0 | 0 | 1377 | 177 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_modmul_min_ad` | 28 | 14 | **720** | **16** | 1420 | 0 | 0 | 2140 | 52 | exhaustive 151,019,521/151,019,521 (12289^2 C++20) + 8,313 py |
| `fndsa_ntt_ct_min_and` | 42 | 28 | **473** | **83** | 1137 | 0 | 0 | 1610 | 232 | 1,048,576 random (C++20) + 8,292 boundary+random (py) |
| `fndsa_ntt_ct_min_ad` | 42 | 28 | **1113** | **21** | 1985 | 0 | 0 | 3098 | 68 | 1,048,576 random (C++20) + 8,292 boundary+random (py) |
| `fndsa_ntt_gs_min_and` | 42 | 28 | **476** | **85** | 1141 | 0 | 0 | 1617 | 239 | 1,048,576 random (C++20) + 8,292 boundary+random (py) |
| `fndsa_ntt_gs_min_ad` | 42 | 28 | **1017** | **22** | 1892 | 0 | 0 | 2909 | 71 | 1,048,576 random (C++20) + 8,292 boundary+random (py) |
| `fndsa_basesampler_ky_min_and` | 72 | 5 | **375** | **71** | 821 | 0 | 0 | 1196 | 135 | exact 2^72-input 3-valued Kleene proof |
| `fndsa_basesampler_ky_min_ad` | 72 | 5 | **890** | **7** | 975 | 0 | 0 | 1865 | 20 | exact 2^72-input 3-valued Kleene proof |

---

## Comparison with Published Prior Art

### 1. Arithmetic & NTT Butterflies vs. Prior Self-Baseline VerifyHash #055

No independent published gate-level `{AND, XOR}` netlist with exact AND counts exists for $\mathbb{Z}_{12289}$ FN-DSA arithmetic. The table below compares against our own prior self-baseline release [VerifyHash #055](https://github.com/verifyhash/fn-dsa-arithmetic-boolean-circuits) (`055-fn-dsa-arithmetic-boolean-circuits/circuits/index.json`, which uses the `{AND, XOR, XNOR}` basis with 16–407 `XNOR` gates and sampled verification on 2-input circuits). Note that some `min_ad` profiles trade higher AND count for strictly lower AND depth (`AD`), and some `min_and` profiles trade higher AD for strictly lower AND count.

| Circuit | #055 AND | #055 AD | #055 XNOR | #055 Gates | Ours AND | Ours AD | Ours XNOR | Ours Gates | Delta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `fndsa_half_modq_min_and` | 13 | 13 | 0 | 52 | **13** | **13** | **0** | **32** | +0 (+0.0%) AND, +0 AD |
| `fndsa_half_modq_min_ad` | 26 | 5 | 0 | 44 | **39** | **4** | **0** | **58** | +13 (+50.0%) AND, -1 AD |
| `fndsa_centered_modq_min_and` | 28 | 14 | 34 | 98 | **14** | **14** | **0** | **55** | -14 (-50.0%) AND, +0 AD |
| `fndsa_centered_modq_min_ad` | 46 | 5 | 28 | 136 | **31** | **4** | **0** | **100** | -15 (-32.6%) AND, -1 AD |
| `fndsa_sign_norm_sq_min_and` | 212 | 37 | 26 | 611 | **171** | **36** | **0** | **495** | -41 (-19.3%) AND, -1 AD |
| `fndsa_sign_norm_sq_min_ad` | 291 | 15 | 74 | 710 | **283** | **13** | **0** | **632** | -8 (-2.7%) AND, -2 AD |
| `fndsa_modadd_min_and` | 41 | 16 | 35 | 162 | **29** | **27** | **0** | **124** | -12 (-29.3%) AND, +11 AD |
| `fndsa_modadd_min_ad` | 110 | 6 | 32 | 271 | **245** | **5** | **0** | **530** | +135 (+122.7%) AND, -1 AD |
| `fndsa_modsub_min_and` | 39 | 15 | 16 | 159 | **27** | **27** | **0** | **111** | -12 (-30.8%) AND, +12 AD |
| `fndsa_modsub_min_ad` | 102 | 6 | 40 | 269 | **174** | **5** | **0** | **468** | +72 (+70.6%) AND, -1 AD |
| `fndsa_modsqr_min_and` | 362 | 72 | 127 | 1217 | **238** | **68** | **0** | **729** | -124 (-34.3%) AND, -4 AD |
| `fndsa_modsqr_min_ad` | 701 | 22 | 252 | 2333 | **460** | **15** | **0** | **1386** | -241 (-34.4%) AND, -7 AD |
| `fndsa_modmul_min_and` | 548 | 73 | 147 | 1824 | **418** | **69** | **0** | **1377** | -130 (-23.7%) AND, -4 AD |
| `fndsa_modmul_min_ad` | 1035 | 26 | 347 | 3514 | **720** | **16** | **0** | **2140** | -315 (-30.4%) AND, -10 AD |
| `fndsa_ntt_ct_min_and` | 627 | 88 | 220 | 2156 | **473** | **83** | **0** | **1610** | -154 (-24.6%) AND, -5 AD |
| `fndsa_ntt_ct_min_ad` | 1261 | 32 | 407 | 4044 | **1113** | **21** | **0** | **3098** | -148 (-11.7%) AND, -11 AD |
| `fndsa_ntt_gs_min_and` | 653 | 89 | 209 | 2238 | **476** | **85** | **0** | **1617** | -177 (-27.1%) AND, -4 AD |
| `fndsa_ntt_gs_min_ad` | 1286 | 37 | 403 | 4106 | **1017** | **22** | **0** | **2909** | -269 (-20.9%) AND, -15 AD |

### 2. 72-bit Falcon `BaseSampler` vs. Published Knuth–Yao Boolean-Circuit Literature

| Construction | Reference | Basis | Exact 72-bit Dist. | AND | AD | XNOR | NOT |
|---|---|---|:---:|---:|---:|---:|---:|
| Unmasked Bitsliced KY Boolean Expressions | Karmakar et al., IEEE TC 2018; DAC 2019 / IACR ePrint 2019/267 | Unmasked Boolean | Different params ($\sigma=2, n=128$) | — (cycles only) | — | — | — |
| Bitsliced Knuth–Yao DDG Tree ($L - 2$, $L = 460$) | Abou Haidar & Hoffmann, *Knuth–Yao masked (Gaussian) sampling*, IACR ePrint 2026/2287 (Oct 2026) | Masked AND/XOR | Yes | 458 | — (not reported in public abstract) | — | — |
| `fndsa_basesampler_ky_min_and` (Affine-Subspace Leaf-Packed KY) | **This release** | Pure `{AND, XOR}` | **Yes (Kleene $2^{72}$ proof)** | **375** (-18.1%) | **71** | **0** | **0** |
| `fndsa_basesampler_ky_min_ad` (Depth-Optimal Balanced KY) | **This release** | Pure `{AND, XOR}` | **Yes (Kleene $2^{72}$ proof)** | **890** | **7** | **0** | **0** |

Note: The public abstract of IACR ePrint 2026/2287 states the $L - 2$ masked-AND count (yielding $460 - 2 = 458$ for Falcon's Table 3.1 RCDT) and does not report an explicit AND-depth value (for reference, evaluating a depth-72 DDG tree level by level sequentially has depth 71). Neither NIST `usnistgov/Circuits` nor the Bristol Fashion MPC circuit archive currently publishes pure-`{AND, XOR}` circuits for $\mathbb{Z}_{12289}$ FN-DSA arithmetic or the 72-bit Falcon `BaseSampler`. We make no claim of unconditional global gate-count optimality across all Boolean circuits.

---

## Independent Verification

### 1. Zero-Dependency Python Verifier (All 22 Circuits)

```bash
python3 verify_fndsa_masked.py
```

Checks performed on every circuit in `circuits/index.json`:
1. **Strict pure-`{AND, XOR}` SLP parse:** verifies every gate op is strictly in `{AND, XOR}` (`0 XNOR`, `0 NOT`), single assignment, topological order, and exact `Inputs:`/`Outputs:` headers.
2. **Exact metric & SHA-256 check:** recomputes `total_gates`, `and`, `xor`, `xnor`, `not`, `gate_depth`, `and_depth`, `dead_gates`, filename tags, and file SHA-256 against `circuits/index.json`.
3. **Functional & exact distribution verification:**
   - Exhaustive `12,289/12,289` on all 8 single-input circuits (`half_modq`, `centered_modq`, `sign_norm_sq`, `modsqr`).
   - Full boundary grid + 8,192 random vectors on all 12 multi-input circuits (`modadd`, `modsub`, `modmul`, `modred28`, `ntt_ct`, `ntt_gs`).
   - Exact $2^{72}$-input black-box 3-valued Kleene logic proof on both `basesampler_ky` circuits confirming $\#\{u \in \{0,1\}^{72} : C(u) = z\} = p_z$ for all $z \in \{0, \dots, 18\}$ and $0$ for $z \ge 19$.
4. **Negative mutation control:** mutating the final gate of each circuit must cause verification to fail.

### 2. Optional C++20 Exhaustive Verifier ($12{,}289^2 = 151{,}019{,}521$ Pairs)

```bash
g++ -O3 -std=c++20 -march=native -pthread exhaustive_verify_fndsa.cpp -o exhaustive_verify_fndsa
./exhaustive_verify_fndsa
```

Exhaustively verifies all $12{,}289^2 = 151{,}019{,}521$ input pairs on `modadd`, `modsub`, `modmul` (both profiles), all $12{,}288^2 + 1 = 150{,}994{,}945$ valid inputs on `modred28` (both profiles), and $1{,}048{,}576$ random vectors on `ntt_ct` and `ntt_gs` in ~3.2 seconds on 8 threads.

---

## References

1. P.-A. Fouque, J. Hoffstein, P. Kirchner, V. Lyubashevsky, T. Pornin, T. Prest, T. Ricosset, G. Seiler, W. Whyte, Z. Zhang, *FALCON: Fast-Fourier Lattice-based Compact Signatures over NTRU* (Specification v1.2, October 2020; NIST FIPS 206 FN-DSA draft).
2. A. Karmakar, S. Sinha Roy, O. Reparaz, F. Vercauteren, and I. Verbauwhede, *Constant-Time Discrete Gaussian Sampling*, IEEE Transactions on Computers, Vol. 67, No. 11, pp. 1561–1571 (2018), DOI: `10.1109/TC.2018.2814587`.
3. A. Karmakar, S. Sinha Roy, F. Vercauteren, and I. Verbauwhede, *Pushing the Speed Limit of Constant-Time Discrete Gaussian Sampling: A Case Study on the Falcon Signature Scheme*, Design Automation Conference (DAC 2019) / IACR Cryptology ePrint Archive, Paper 2019/267 (`https://ia.cr/2019/267`).
4. C. Abou Haidar and C. Hoffmann, *Knuth–Yao masked (Gaussian) sampling*, IACR Cryptology ePrint Archive, Paper 2026/2287 (`https://eprint.iacr.org/2026/2287`, 2026).
5. P.-A. Berthet, J. Paillet, and C. Tavernier, *Masked Computation of the Floor Function and its Application to the FALCON Signature*, IACR Cryptology ePrint Archive, Paper 2024/709 (2024).
6. VerifyHash Release #055, `055-fn-dsa-arithmetic-boolean-circuits`, `https://github.com/verifyhash/fn-dsa-arithmetic-boolean-circuits` (authors' own prior zero-NOT `{AND, XOR, XNOR}` FN-DSA Boolean circuit self-baseline).

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T11:38:42Z`
- **Strongest Prior Published Record Checked:** C. Abou Haidar & C. Hoffmann, 'Knuth–Yao masked (Gaussian) sampling', IACR ePrint 2026/2287 (TCHES 2027): masked KY evaluation using L-2 masked AND gadgets, L = total Hamming weight of the probability expansions. Independently computed L = 460 for Falcon's 72-bit RCDT table, so 458 ANDs; no AND-depth reported in the listing. For the q=12289 modular arithmetic and NTT butterflies, no published gate-level AND/XOR netlist with exact AND counts was found; the only baseline is the authors' own VerifyHash #055 release.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/2287 (Abou Haidar & Hoffmann, Knuth-Yao masked (Gaussian) sampling, TCHES 2027) - L-2 masked AND gadgets, L = total Hamming weight of probabilities
  - https://ia.cr/2019/267 (Karmakar et al., DAC 2019, constant-time KY for Falcon, cycles only)
  - https://eprint.iacr.org/2026/988 (Maskaglia, masked Gaussian sampling for HAWK, <5 ANDs/sample amortized - different distribution)
  - https://eprint.iacr.org/2026/728 (MAGNET, TCHES 2026 masked table-less Gaussian sampler - different distribution, no Falcon 72-bit RCDT netlist)
  - https://eprint.iacr.org/2026/2170 (Lin-Tibouchi-Yu, Falcon sign leakage mitigation)
  - https://cic.iacr.org/p/1/4/9/pdf (masked floor function for Falcon)
  - https://ches.iacr.org/2024/papers-issue-4/4_71.pdf (masking Falcon floating-point multiplication)
  - https://eprint.iacr.org/2024/066.pdf (masked central reduction, other moduli)
<!-- VERIFYHASH_PRIOR_ART_END -->
