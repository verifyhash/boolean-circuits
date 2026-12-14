# Pure-{AND, XOR} Masked Boolean Circuits for FrodoKEM and Streamlined NTRU Prime (`sntrup761`)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25189718.svg)](https://doi.org/10.5281/zenodo.25189718)

This release provides **47** verified pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates) targeting side-channel masked implementations (ISW/HPC/PINI/MPC) across two widely standardized post-quantum lattice KEMs absent from `usnistgov/Circuits` (`master/data/slp`):

1. **ISO/IEC 18033-2 / BSI FrodoKEM** (FrodoKEM-640, FrodoKEM-976, FrodoKEM-1344; 23 circuits): full 16-bit CDT discrete Gaussian samplers (`CDF_TABLE[13]`, `CDF_TABLE[11]`, `CDF_TABLE[7]`) reducing multiplicative complexity by **-52.9%** (FrodoKEM-640/976) and **-44.9%** (FrodoKEM-1344) and multiplicative depth by up to **-91.0%** (down to **AD=6** for all three parameter sets) relative to the TCHES 2026 bitsliced CDT implementation of Abou Haidar et al. (`hoffmanncl/frodo_cdt_sampler`), together with fused 2-share masked `Decode((a+b) mod 2^D)` gadgets and 15-bit/16-bit SecA2B/SecB2A arithmetic cores.
2. **OpenSSH Streamlined NTRU Prime `sntrup761`** ($p = 761$, $q = 4591 = 9 \cdot 2^9 - 17$, $w = 286$; 24 circuits): pure-`{AND, XOR}` masked $\mathbb{F}_{4591}$ modular addition, subtraction, `Rq_mult3` ($3a \bmod 4591$), `Rq_mult_small` ($a \cdot s$ for $s \in \{-1, 0, +1\}$), single-step Barrett reduction over $[0, 4590^2]$, full $\mathbb{F}_{4591}$ multiplication, `R3_fromRq` ($\mathrm{F3\_freeze}$) and `Round(a) = a - F3_freeze(a)`, $\mathbb{Z}_3 = R/3$ ternary addition/multiplication/MAC, and decapsulation control gadgets (`[weight == 286]`, 13-bit ciphertext inequality, 16-bit CMOV).

Every circuit satisfies $f(0) = 0$ identically and uses strictly 2-input `AND` and `XOR` gates so every linear gate executes share-by-share with zero fresh randomness in higher-order Boolean masking.

---

## Prior-Art Context & Verified Circuit Tables

### 1. ISO/BSI FrodoKEM 16-Bit CDT Gaussian Samplers

Baseline AND counts below are directly audited from the published CHES/TCHES 2026 artifact of Abou Haidar, Espitau, Hoffmann, and Tibouchi (`github.com/hoffmanncl/frodo_cdt_sampler`, ePrint 2026/1363, `code/gadgets_masked.c`: 15 `masked_and_core` calls per `masked_sec_leq` across 3 or 4 binary-tree levels, plus ANF pivot products and `masked_add_signs`). Comparing unmasked pure-`{AND, XOR}` SLP `AND` gate counts against `masked_and_core` gadget calls gives a direct 1:1 multiplicative-complexity comparison, because each `AND` gate instantiates one masked multiplication gadget while every `XOR` gate executes share-by-share with zero fresh randomness. Earlier high-order masked FrodoKEM designs by Gérard & Guerreau (ePrint 2025/1065) and Eid, Greuet, Reboud, & Zeitoun (TCHES 2026, ePrint 2025/1308) do not publish standalone pure-`{AND, XOR}` `.slp` circuits. Related work by Abou Haidar & Hoffmann (ePrint 2026/2287, TCHES 2027) introduces a masked bitsliced Knuth–Yao sampler requiring $L - 2$ masked AND gadgets (where $L$ is the total Hamming weight of the probability expansions) and outperforming masked CDT implementations on FrodoKEM distributions in ARM Cortex-M4 benchmarks; unlike Knuth–Yao tree sampling, the circuits below evaluate the exact deterministic ISO/BSI `Frodo.Sample(r)` CDT function from `CDF_TABLE`.

| Parameter Set (`CDF_TABLE`) | CHES/TCHES 2026 Artifact (`hoffmanncl/frodo_cdt_sampler`) | This Work: Low-AND | This Work: Balanced | This Work: Low-AD | Verified Reduction vs. TCHES 2026 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FrodoKEM-640** (`L=13`, 5b signed) | 68 AND, AD=67 | **32 AND**, AD=29 (164g, GD=69) | **50 AND**, AD=18 (204g, GD=55) | **87 AND**, **AD=6** (186g, GD=18) | **-52.9%** AND (low-AND); **-91.0%** AD (low-AD) |
| **FrodoKEM-976** (`L=11`, 5b signed) | 68 AND, AD=67 | **32 AND**, AD=29 (152g, GD=69) | **51 AND**, AD=18 (185g, GD=53) | **76 AND**, **AD=6** (158g, GD=19) | **-52.9%** AND (low-AND); **-91.0%** AD (low-AD) |
| **FrodoKEM-1344** (`L=7`, 4b signed) | 49 AND, AD=49 | **27 AND**, AD=24 (104g, GD=53) | **45 AND**, AD=16 (119g, GD=33) | **53 AND**, **AD=6** (109g, GD=18) | **-44.9%** AND (low-AND); **-87.8%** AD (low-AD) |

### 2. FrodoKEM Fused 2-Share Masked `Decode` & SecA2B/SecB2A Cores

No standalone pure-`{AND, XOR}` `.slp` circuits for these FrodoKEM arithmetic gadgets exist in `usnistgov/Circuits`.

| Gadget | Function | This Work: Low-AND | This Work: Low-AD |
| :--- | :--- | :--- | :--- |
| `frodo640_decode_a2b` | $\mathrm{Decode}((a+b) \bmod 2^{15})$ ($B=2$) | **16 AND**, AD=14 (61g, GD=38) | **51 AND**, **AD=5** (100g, GD=11) |
| `frodo976_decode_a2b` | $\mathrm{Decode}((a+b) \bmod 2^{16})$ ($B=3$) | **18 AND**, AD=15 (68g, GD=41) | **58 AND**, **AD=5** (113g, GD=11) |
| `frodo1344_decode_a2b` | $\mathrm{Decode}((a+b) \bmod 2^{16})$ ($B=4$) | **19 AND**, AD=15 (71g, GD=41) | **59 AND**, **AD=5** (115g, GD=11) |
| `frodo_add_mod2_15` | $(a + b) \bmod 2^{15}$ (Frodo-640 SecA2B core) | **14 AND**, AD=14 (69g, GD=41) | **51 AND**, **AD=5** (105g, GD=10) |
| `frodo_sub_mod2_15` | $(a - b) \bmod 2^{15}$ (Frodo-640 SecB2A core) | **14 AND**, AD=14 (96g, GD=68) | **51 AND**, **AD=5** (181g, GD=19) |
| `frodo_add_mod2_16` | $(a + b) \bmod 2^{16}$ (Frodo-976/1344 SecA2B core) | **15 AND**, AD=15 (74g, GD=44) | **57 AND**, **AD=5** (116g, GD=10) |
| `frodo_sub_mod2_16` | $(a - b) \bmod 2^{16}$ (Frodo-976/1344 SecB2A core) | **15 AND**, AD=15 (103g, GD=73) | **57 AND**, **AD=5** (201g, GD=19) |

### 3. OpenSSH Streamlined NTRU Prime `sntrup761` ($q = 4591$, $p = 761$, $w = 286$)

Prior hardware masking work by Land, Marotzke, Richter-Brockmann, and Güneysu (*Gadget-based Masking of Streamlined NTRU Prime Decapsulation in Hardware*, TCHES 2024, ePrint 2023/105; public Masked-SNTRUP VHDL artifact at `https://artifacts.iacr.org/tches/2024/a5/`) and masked fixed-weight sampling by Marotzke (ePrint 2026/218) report FPGA/ASIC area and randomness figures for full HDL architectures rather than standalone pure-`{AND, XOR}` `.slp` circuits, and no `sntrup761` circuits exist in `usnistgov/Circuits`.

| Gadget | Domain / Specification | This Work: Low-AND / Low-Gate | This Work: Low-AD | Verification Scope |
| :--- | :--- | :--- | :--- | :--- |
| `sntrup761_add_mod4591` | $(a + b) \bmod 4591$, $a,b \in [0, 4590]$ (SecA2B core) | **38 AND**, AD=26 (175g, GD=99) | **96 AND**, **AD=6** (242g, GD=16) | KAT + 4,107 vectors |
| `sntrup761_sub_mod4591` | $(a - b) \bmod 4591$, $a,b \in [0, 4590]$ (SecB2A core) | **25 AND**, AD=25 (134g, GD=89) | **94 AND**, **AD=6** (323g, GD=23) | KAT + 4,107 vectors |
| `sntrup761_mul3_mod4591` | $3a \bmod 4591$, $a \in [0, 4590]$ (`Rq_mult3`) | **46 AND**, AD=24 (138g, GD=54) | **139 AND**, **AD=6** (364g, GD=17) | Exhaustive $4{,}591$ inputs |
| `sntrup761_rq_mul_small` | $a \cdot s$, $a \in [-2295, 2295]$, $s \in \{-1,0,+1\}$ | **25 AND**, AD=12 (61g, GD=25) | **35 AND**, **AD=4** (91g, GD=12) | Exhaustive $13{,}773$ pairs |
| `sntrup761_barrett_mod4591` | $x \bmod 4591$, $x \in [0, 4590^2]$ (25b $\to$ 13b) | **127 AND**, AD=26 (514g, GD=126) | **263 AND**, **AD=19** (865g, GD=58) | KAT + 4,106 vectors |
| `sntrup761_mul_mod4591` | $(a \cdot b) \bmod 4591$, $a,b \in [0, 4590]$ | **473 AND**, AD=38 (1461g, GD=157) | **674 AND**, **AD=30** (1884g, GD=84) | KAT + 4,107 vectors |
| `sntrup761_r3_from_rq` | $\mathrm{F3\_freeze}(a) \in \{-1, 0, +1\}$, $a \in [-2295, 2295]$ | **19 AND**, AD=5 (73g, GD=18) | **20 AND**, **AD=4** (73g, GD=14) | Exhaustive $4{,}591$ inputs |
| `sntrup761_round` | $\mathrm{Round}(a) = a - \mathrm{F3\_freeze}(a)$, $a \in [-2295, 2295]$ | **31 AND**, AD=17 (134g, GD=54) | **78 AND**, **AD=5** (208g, GD=16) | Exhaustive $4{,}591$ inputs |
| `sntrup761_z3_add` | $(a + b) \bmod 3$ on 2-bit two's-complement $\{-1, 0, +1\}^2$ | **2 AND**, **AD=1** (7g, GD=4) | **2 AND**, **AD=1** (7g, GD=4) | Exhaustive $9$ pairs |
| `sntrup761_z3_mul` | $(a \cdot b) \bmod 3$ on 2-bit two's-complement $\{-1, 0, +1\}^2$ | **2 AND**, AD=2 (3g, GD=2) | **2 AND**, **AD=1** (5g, GD=3) | Exhaustive $9$ pairs |
| `sntrup761_z3_mac` | $(c + a \cdot b) \bmod 3$ on $\{-1, 0, +1\}^3$ (`R3_mult`) | **4 AND**, AD=3 (10g, GD=6) | **4 AND**, **AD=2** (12g, GD=7) | Exhaustive $27$ triples |
| `sntrup761_weight_eq286` | $[w = 286]$ on 10-bit weight (`Weightw_mask`) | **9 AND**, **AD=4** (15g, GD=6) | **9 AND**, **AD=4** (15g, GD=6) | Exhaustive $1{,}024$ inputs |
| `sntrup761_neq13` | $[a \ne b]$ on 13-bit $\mathbb{F}_{4591}$ coefficients | **12 AND**, **AD=4** (49g, GD=13) | **12 AND**, **AD=4** (49g, GD=13) | KAT + 4,455 vectors |
| `sntrup761_cmov16` | 16-bit masked CMOV $(\mathrm{sel} \mathbin{?} b : a)$ | **16 AND**, **AD=1** (48g, GD=3) | **16 AND**, **AD=1** (48g, GD=3) | KAT + 2,054 vectors |

---

## Algebraic Structure & Invariants

1. **Dyadic-Prefix Partition & Single Packed Comparator (FrodoKEM CDT Low-AND):** Because discrete Gaussian cumulative thresholds $T_0 < T_1 < \cdots < T_{M-1}$ decay super-exponentially toward $2^{15}-1$, partitioning the 15-bit domain $[0, 32767]$ along a hierarchical dyadic prefix tree isolates every threshold $T_k$ into its own mutually exclusive indicator $e_k$ with disjoint constant gaps. Packing the active threshold tails into a single linear pivot $P_j = 1 \oplus \bigoplus_{k : (T_k)_j = 0} e_k$ (0 AND gates, setting $P = 2^L - 1$ on constant buckets so $[r_{L-1:0} > P] = 0$ automatically) replaces 3–4 full 15-bit sequential comparisons with **one** shared comparator plus an $O(1)$-depth bit-masked incrementer.
2. **Monotone Gray-Parity Extraction & Exact Zero-Sign Shortcut (FrodoKEM CDT AD=6):** For the depth-6 CDT circuits, all $M$ constant-threshold comparisons $c_k = [r > T_k]$ execute in parallel at **AD=4**. Because $c_0 \ge c_1 \ge \cdots \ge c_{M-1}$ is monotone, every bit $j$ of the unsigned magnitude $m(r) = \sum_k c_k$ is an exact linear parity $m_j = \bigoplus_{k : ((k \oplus (k+1)) \gg j) \& 1 = 1} c_k$ (**0 AND gates**, AD=4). Moreover, $m(r) \ne 0 \iff c_0 = 1$, so the two's-complement MSB sign bit reduces directly to $y_{\mathrm{msb}} = \mathrm{sign} \land c_0$ (AD=5), keeping the entire signed sampler within **AD=6** for all three FrodoKEM parameter sets.
3. **Sparse Prime $q = 4591$ Barrett Factorization:** For $x \in [0, 4590^2] \subset [0, 2^{25})$, the exact quotient estimate $\hat{q} = \lfloor (x \gg 11) \cdot 1827 / 2^{12} \rfloor$ satisfies $x - 4591\hat{q} \in [0, 8741] \subset [0, 2q - 1]$ identically across all $21{,}068{,}101$ inputs. Both constants have ultra-sparse signed-digit structure: $1827 = 7 \cdot 261 = (2^3 - 1)(2^8 + 2^2 + 1) = 2^{11} - 2^8 + 2^5 + 2^2 - 1$ (NAF weight 5) and $4591 = 9 \cdot 2^9 - 17 = 2^{12} + 2^9 - 2^4 - 1$ (NAF weight 4), reducing exact 25-bit $\to$ 13-bit reduction modulo $4591$ to a single conditional subtraction.
4. **Alternating Base-3 Reduction (`R3_fromRq` and `Round`) & Optimal 2-AND $\mathbb{Z}_3$ Arithmetic:** All ternary `sntrup761_z3_*` and `r3_from_rq` circuit interfaces use 2-bit two's-complement encoding ($0 = 00$, $+1 = 01$, $-1 = 11$, i.e., LSB $x_0 = [x \ne 0]$, MSB $x_1 = [x = -1]$). On the 9 valid pairs, `sntrup761_z3_add` evaluates directly in **2 AND, AD=1** (7 gates, GD=4) via $y_1 = (a_0 \oplus b_1)(a_1 \oplus b_0)$ and $y_0 = y_1 \oplus (a_0 \oplus a_1 \oplus b_0)(a_0 \oplus b_0 \oplus b_1)$, and `sntrup761_z3_mul` evaluates in **2 AND, AD=1** (5 gates, GD=3) via $y_0 = a_0 b_0$, $y_1 = (a_1 \oplus b_1) \oplus (a_0 \oplus b_0)(a_1 \oplus b_1)$ (or **2 AND, AD=2** in 3 gates via $y_1 = y_0(a_1 \oplus b_1)$). For both `z3_add` and `z3_mul`, none of $y_0$, $y_1$, or $y_0 \oplus y_1$ is linear over $\mathbb{F}_2$ on the valid 9-point domain, so 2 AND gates and $\mathrm{AD} = 1$ are simultaneously optimal for both operations. Composing them yields `sntrup761_z3_mac` in **4 AND, AD=2** (12 gates, GD=7; $\mathrm{AD} = 2$ matches the degree-3 algebraic restriction on $\{0,+1\}^3$) and **4 AND, AD=3** (10 gates, GD=6). For `sntrup761_r3_from_rq`, centered 13-bit signed $a = -2^{12} a_{12} + \sum_{i=0}^{11} 2^i a_i \in [-2295, +2295]$ satisfies $2^i \equiv (-1)^i \pmod 3$ and $-2^{12} \equiv -1 \pmod 3$, reducing via balanced mod-3 compressor trees to **19 AND** (AD=5) or **20 AND** (**AD=4**), and fusing with parallel increment/decrement prefix networks achieves **AD=5** for `sntrup761_round`.

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
sha256sum -c SHA256SUMS
python3 verify_frodo_sntrup.py
```

`verify_frodo_sntrup.py` audits every `.slp` file against `circuits/index.json` (`0 NOT`, `0 XNOR`, `0` dead gates, exact gate/AND/XOR/AD/GD counts, $f(0) = 0$), runs exhaustive checks over all $65{,}536$ inputs for all 9 FrodoKEM CDT circuits (plus official `CDF_TABLE` boundary KATs) and all small/unary `sntrup761` domains, tests KAT + 4,096 deterministic pseudorandom vectors on wide binary circuits, and runs a fail-closed last-gate mutation control on all 47 circuits.

---

## References

1. E. Alkim, J. W. Bos, L. Ducas, P. Longa, I. Mironov, M. Naehrig, V. Nikolaenko, C. Peikert, A. Raghunathan, and D. Stebila, *FrodoKEM: Learning With Errors Key Encapsulation*, ISO/IEC 18033-2 / Microsoft `PQCrypto-LWEKE`.
2. C. Abou Haidar, T. Espitau, C. Hoffmann, and M. Tibouchi, *Slicing Bits and Cutting Costs in CDT Sampling: High-Order Masking of FrodoKEM's Gaussian Sampler, Revisited*, IACR TCHES 2026 (Issue 4), ePrint 2026/1363 (`github.com/hoffmanncl/frodo_cdt_sampler`).
3. C. Abou Haidar and C. Hoffmann, *Knuth–Yao masked (Gaussian) sampling*, IACR ePrint Archive 2026/2287 (TCHES 2027).
4. E. Eid, A. Greuet, N. Reboud, and R. Zeitoun, *Efficient High-Order Masking of FrodoKEM's CDT-Based Gaussian Sampler*, IACR ePrint Archive 2025/1308 (TCHES 2026).
5. F. Gérard and M. Guerreau, *High-Order and Cortex-M4 First-Order Implementations of Masked FrodoKEM*, IACR ePrint Archive 2025/1065.
6. D. J. Bernstein, B. B. Brumley, M.-S. Chen, C. Chuengsatiansup, T. Lange, A. Marotzke, B.-Y. Peng, N. Tuveri, C. van Vredendaal, and B.-Y. Yang, *NTRU Prime: Round 3* (`sntrup761`, deployed in OpenSSH).
7. G. Land, A. Marotzke, J. Richter-Brockmann, and T. Güneysu, *Gadget-based Masking of Streamlined NTRU Prime Decapsulation in Hardware*, IACR TCHES 2024 (`https://tches.iacr.org/index.php/TCHES/article/view/11238`, ePrint 2023/105; Masked-SNTRUP VHDL artifact: `https://artifacts.iacr.org/tches/2024/a5/`).
8. A. Marotzke, *Isochronous Fixed-Weight Sampling in Hardware: Lightweight, High-Performance and Side-Channel Secure*, IACR ePrint Archive 2026/218.
9. NIST Computer Security Division, *Circuit Complexity (`usnistgov/Circuits`)*, `master/data/slp` (verified absent for FrodoKEM and `sntrup761`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T11:34:22Z`
- **Strongest Prior Published Record Checked:** Strongest directly comparable prior result: the bitsliced masked CDT sampler of Abou Haidar, Espitau, Hoffmann, Tibouchi (ePrint 2026/1363, artifact github.com/hoffmanncl/frodo_cdt_sampler). Counting masked_and_core calls in code/gadgets_masked.c gives 68 AND gadgets per bitsliced evaluation for FrodoKEM-640/976 (4 x 15-AND ripple sec_leq + 1 + 3 pivot products + 4 sign-adder ANDs) and 49 for FrodoKEM-1344 (3 x 15 + 1 + 3), with serial AND depth of roughly 65-70 and 49. This confirms the README baseline AND counts; this work has 32/32/27 AND (low-AND) and AD=6 (low-AD). The Knuth-Yao sampler (ePrint 2026/2287) needs L-2 masked ANDs; my own computation of L from the Frodo CDF tables gives 52/51/41 ANDs, which is more than 32/32/27, and it computes a different function. For the sntrup761 gadgets and the FrodoKEM Decode/A2B cores I found no published standalone gate-level netlist or exact AND/depth metric (Land et al., TCHES 2024, report HDL area and randomness only), so those are first-published.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/1363 (Abou Haidar, Espitau, Hoffmann, Tibouchi, 'Slicing Bits and Cutting Costs in CDT Sampling' — existence and abstract confirmed via search; full text returned HTTP 403)
  - https://github.com/hoffmanncl/frodo_cdt_sampler (code/gadgets_masked.c and masked.h fetched; masked_and_core calls counted: 68 for Frodo-640/976, 49 for Frodo-1344)
  - https://eprint.iacr.org/2026/2287 (Abou Haidar, Hoffmann, 'Knuth–Yao masked (Gaussian) sampling', TCHES 2027 — abstract only: L-2 masked ANDs)
  - https://eprint.iacr.org/2025/1308 and https://tches.iacr.org/index.php/TCHES/article/view/12911 (Eid et al., masked FrodoKEM CDT sampler — abstract only)
  - https://eprint.iacr.org/2025/1065 (Gérard, Guerreau, masked FrodoKEM — abstract only)
  - https://eprint.iacr.org/2026/988 (Maskaglia, rejection-based masked Gaussian sampler, <5 masked AND per sample for HAWK — abstract only)
  - https://eprint.iacr.org/2026/728 (MAGNET, masked table-less Boolean-circuit Gaussian sampler — search listing only)
  - https://eprint.iacr.org/2023/105 and https://artifacts.iacr.org/tches/2024/a5/readme.html (Land, Marotzke, Richter-Brockmann, Güneysu, gate-level masked sntrup761 decapsulation in hardware)
<!-- VERIFYHASH_PRIOR_ART_END -->
