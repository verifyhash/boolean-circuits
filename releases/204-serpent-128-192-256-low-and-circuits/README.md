# Low-AND, Low-Depth, 0-NOT Boolean Circuits for Serpent-128 / 192 / 256 and All 16 Forward/Inverse S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25173864.svg)](https://doi.org/10.5281/zenodo.25173864)

Explicit, machine-verified Boolean circuits over the basis `{AND, XOR, XNOR}` with **0 NOT gates** and **0 dead gates** for the AES Finalist #2 / NESSIE block cipher **Serpent** (Anderson, Biham & Knudsen, 1998): all 16 forward and inverse 4-bit S-boxes ($S_0, \dots, S_7, S_0^{-1}, \dots, S_7^{-1}$), 32-round encryption and decryption with pre-expanded round keys, and full key-expanded **Serpent-128**, **Serpent-192**, and **Serpent-256** encryption and decryption.

All 34 circuits in [`circuits/index.json`](circuits/index.json) are verified independently by [`verify_serpent_circuits.py`](verify_serpent_circuits.py) against official NESSIE Known-Answer Test vectors, exhaustive 16/16 truth-table checks for all S-boxes, 128 random vectors per cipher circuit, and a fail-closed last-gate mutation control on every circuit.

## Headline Results vs. Osvik (AES-3, 2000) / `RustCrypto/block-ciphers`

The canonical bitsliced Serpent reference deployed in `RustCrypto/block-ciphers` (`serpent/src/bitslice.rs`, implementing Dag Arne Osvik, *"Speeding up Serpent"*, AES-3, 2000) uses 46 nonlinear (`AND`/`OR`) gates across $S_0..S_7$ (138 total gates, 11 `NOT` gates, AND-depth sum 26) and 47 nonlinear gates across $S_0^{-1}..S_7^{-1}$ (142 total gates, 9 `NOT` gates, AND-depth sum 27).

| Primitive | Osvik (AES-3, 2000) / RustCrypto Baseline | VerifyHash Minimum-AND Circuit | VerifyHash Minimum-AND-Depth Circuit |
|---|---|---|---|
| **32-round Serpent Enc** *(pre-expanded $K_0..K_{32}$)* | 5888 NL, AD 104, 29514 G (1408 NOT) | **4352 AND** (-26.1%), AD 80 (-23.1%), 28106 G, 0 NOT | **4608 AND** (-21.7%), **AD 64** (-38.5%), 28362 G, 0 NOT |
| **32-round Serpent Dec** *(pre-expanded $K_0..K_{32}$)* | 6016 NL, AD 108, 30026 G (1152 NOT) | **4352 AND** (-27.7%), AD 72 (-33.3%), 28234 G, 0 NOT | **4608 AND** (-23.4%), **AD 64** (-40.7%), 28234 G, 0 NOT |
| **Full Serpent-128 Enc** *(132-word key sched + 32 rounds)* | 12000 NL, AD 108 | **8864 AND** (-26.1%), AD 82 (-24.1%), 57226 G, 0 NOT | **9376 AND** (-21.9%), **AD 66** (-38.9%), 57738 G, 0 NOT |
| **Full Serpent-128 Dec** *(132-word key sched + 32 rounds)* | 12128 NL, AD 112 | **8864 AND** (-26.9%), AD 74 (-33.9%), 57354 G, 0 NOT | **9376 AND** (-22.7%), **AD 66** (-41.1%), 57610 G, 0 NOT |
| **Full Serpent-192 Enc** *(132-word key sched + 32 rounds)* | 12000 NL, AD 108 | **8864 AND** (-26.1%), AD 82, 57386 G, 0 NOT | **9376 AND**, **AD 66**, 57898 G, 0 NOT |
| **Full Serpent-256 Enc** *(132-word key sched + 32 rounds)* | 12000 NL, AD 108 | **8864 AND** (-26.1%), AD 82, 57610 G, 0 NOT | **9376 AND**, **AD 66**, 58122 G, 0 NOT |

## Exact Algebraic Structure & S-Box Multiplicative Complexity

### 1. Exact Multiplicative Complexity & Depth-2 Tradeoff Across All 16 Serpent S-Boxes

Every Serpent 4-bit S-box $S \in \{S_0, \dots, S_7, S_0^{-1}, \dots, S_7^{-1}\}$ is an optimal 4-bit bijection with differential uniformity 4, maximum linear bias $2^{-1}$ (no affine component), and algebraic degree 3. For any 4-AND circuit computing a bijection $S: \mathbb{F}_2^4 \to \mathbb{F}_2^4$ with no affine component, the four multiplicative outputs $m_0, m_1, m_2, m_3$ span the 4-dimensional quotient space $\mathrm{span}(y_0, y_1, y_2, y_3) / \mathrm{Aff}_4$; consequently every $m_i$ lies in $V_S = \mathrm{span}(y_0, y_1, y_2, y_3, x_0, x_1, x_2, x_3, 1)$ and every depth-1 `AND` gate must correspond to a rank-1 quadratic component of $S$.

This exact algebraic invariant partitions the 16 Serpent S-boxes into three families:

1. **Two-dimensional quadratic component subspace (3 rank-1 quadratic components):** $S_0, S_1, S_2, S_6$ and $S_0^{-1}, S_1^{-1}, S_2^{-1}, S_6^{-1}$ each achieve **4 `AND` gates at AND-depth 2** (2 parallel depth-1 `AND` gates + 2 parallel depth-2 `AND` gates).
2. **One-dimensional quadratic component subspace with $\mathrm{MC} = 4$:** $S_4, S_5$ achieve **4 `AND` gates at AND-depth 4** and **5 `AND` gates at AND-depth 2**; their inverses $S_4^{-1}, S_5^{-1}$ achieve **4 `AND` gates at AND-depth 3** and **5 `AND` gates at AND-depth 2**.
3. **One-dimensional quadratic component subspace with $\mathrm{MC} = 5$:** $S_3, S_7, S_3^{-1}, S_7^{-1}$ admit no 4-AND representation at any depth ($\mathrm{MC} = 5$) and each achieve **5 `AND` gates at AND-depth 2** (2 depth-1 `AND` gates + 3 depth-2 `AND` gates).

| S-Box | Osvik (AES-3, 2000) / RustCrypto | VerifyHash Minimum-AND (0 NOT) | VerifyHash AND-Depth 2 (0 NOT) |
|---|---|---|---|
| $S_0$ | 5 NL / 17 G (1 NOT, AD 2) | **4 AND** / 15 G (0 NOT, AD 2, GD 6) | same (4 AND, AD 2) |
| $S_1$ | 7 NL / 17 G (2 NOT, AD 5) | **4 AND** / 14 G (0 NOT, AD 2, GD 6) | same (4 AND, AD 2) |
| $S_2$ | 4 NL / 14 G (1 NOT, AD 2) | **4 AND** / 14 G (0 NOT, AD 2, GD 6) | same (4 AND, AD 2) |
| $S_3$ | 7 NL / 17 G (0 NOT, AD 4) | **5 AND** / 19 G (0 NOT, AD 2, GD 7) | same (5 AND, AD 2) |
| $S_4$ | 6 NL / 19 G (2 NOT, AD 3) | **4 AND** / 17 G (0 NOT, AD 4, GD 9) | **5 AND** / 19 G (0 NOT, AD 2, GD 5) |
| $S_5$ | 5 NL / 18 G (2 NOT, AD 3) | **4 AND** / 16 G (0 NOT, AD 4, GD 9) | **5 AND** / 19 G (0 NOT, AD 2, GD 7) |
| $S_6$ | 5 NL / 17 G (2 NOT, AD 4) | **4 AND** / 16 G (0 NOT, AD 2, GD 6) | same (4 AND, AD 2) |
| $S_7$ | 7 NL / 19 G (1 NOT, AD 3) | **5 AND** / 20 G (0 NOT, AD 2, GD 6) | same (5 AND, AD 2) |
| **Forward Sum ($S_0..S_7$)** | **46 NL / 138 G (11 NOT, AD sum 26)** | **34 AND (-26.1%) / 131 G (0 NOT, AD sum 20)** | **36 AND (-21.7%) / 136 G (0 NOT, AD sum 16)** |
| $S_0^{-1}$ | 5 NL / 18 G (2 NOT, AD 3) | **4 AND** / 15 G (0 NOT, AD 2, GD 7) | same (4 AND, AD 2) |
| $S_1^{-1}$ | 6 NL / 18 G (1 NOT, AD 4) | **4 AND** / 15 G (0 NOT, AD 2, GD 7) | same (4 AND, AD 2) |
| $S_2^{-1}$ | 7 NL / 18 G (1 NOT, AD 3) | **4 AND** / 15 G (0 NOT, AD 2, GD 8) | same (4 AND, AD 2) |
| $S_3^{-1}$ | 5 NL / 17 G (0 NOT, AD 3) | **5 AND** / 20 G (0 NOT, AD 2, GD 8) | same (5 AND, AD 2) |
| $S_4^{-1}$ | 7 NL / 19 G (1 NOT, AD 5) | **4 AND** / 17 G (0 NOT, AD 3, GD 9) | **5 AND** / 18 G (0 NOT, AD 2, GD 8) |
| $S_5^{-1}$ | 6 NL / 18 G (2 NOT, AD 3) | **4 AND** / 17 G (0 NOT, AD 3, GD 9) | **5 AND** / 17 G (0 NOT, AD 2, GD 7) |
| $S_6^{-1}$ | 4 NL / 16 G (1 NOT, AD 2) | **4 AND** / 15 G (0 NOT, AD 2, GD 6) | same (4 AND, AD 2) |
| $S_7^{-1}$ | 7 NL / 18 G (1 NOT, AD 4) | **5 AND** / 20 G (0 NOT, AD 2, GD 6) | same (5 AND, AD 2) |
| **Inverse Sum ($S_0^{-1}..S_7^{-1}$)** | **47 NL / 142 G (9 NOT, AD sum 27)** | **34 AND (-27.7%) / 134 G (0 NOT, AD sum 18)** | **36 AND (-23.4%) / 135 G (0 NOT, AD sum 16)** |

### 2. Full-Cipher Algebraic Invariants

- **Affine-Offset Polarity Invariant:** Each round S-box $S_r(x)$ is factored as $S_r(x) = \tilde{S}_r(x \oplus \alpha_r) \oplus \beta_r$ where $\tilde{S}_r(0) = 0$ is realized strictly over `{AND, XOR}` (0 `XNOR`, 0 `NOT`), requiring 127 total gates across an 8-round forward cycle at 34 `AND` (129 gates at 36 `AND`, AD 2) and 128 total gates across an 8-round inverse cycle. The constant offset $\beta_r$ commutes linearly through Serpent's linear transformation `LT` ($\mathrm{LT}(u \oplus \beta_r) = \mathrm{LT}(u) \oplus \mathrm{LT}(\beta_r)$) and absorbs together with $\alpha_{r+1}$ into the `XOR`/`XNOR` polarity of the subsequent round-key addition at zero gate overhead.
- **Zero-Bit Shift Pruning in `LT` and `LT^{-1}`:** In the 128-bit wire expansion of Serpent's linear layer, `(x0 << 3)` introduces 3 constant-zero low bits and `(x1 << 7)` introduces 7 constant-zero low bits, yielding exactly **246 `XOR` gates** per round (`0 AND`, `0 NOT`) instead of 256 (310 `XOR` gates eliminated across 31 rounds).
- **Parallel Key-Schedule AND-Depth and Constant Folding:** All 132 prekey words $w_0, \dots, w_{131}$ are purely affine functions of the master key (`AND-depth = 0`), followed by a single parallel S-box layer generating $K_0, \dots, K_{32}$ (`AND-depth = 2` for every round key in the `AD=66` circuits). All public constants `0x9e3779b9 ^ i`, key-schedule S-box offsets $(\alpha_r, \beta_r)$, and the 128-bit / 64-bit key-padding tail (`0x01 || 0...0`) are folded directly into gate polarities and pruned (reducing total gate count from 57610 for Serpent-256 to 57386 for Serpent-192 and 57226 for Serpent-128).

## Complete Circuit Inventory (34 Circuits)

| Circuit | In | Out | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND Depth |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `serpent_s0` | 4 | 4 | 15 | **4** | 9 | 2 | 0 | 6 | **2** |
| `serpent_s1` | 4 | 4 | 14 | **4** | 6 | 4 | 0 | 6 | **2** |
| `serpent_s2` | 4 | 4 | 14 | **4** | 9 | 1 | 0 | 6 | **2** |
| `serpent_s3` | 4 | 4 | 19 | **5** | 14 | 0 | 0 | 7 | **2** |
| `serpent_s4_min_and` | 4 | 4 | 17 | **4** | 12 | 1 | 0 | 9 | **4** |
| `serpent_s4_ad2` | 4 | 4 | 19 | **5** | 13 | 1 | 0 | 5 | **2** |
| `serpent_s5_min_and` | 4 | 4 | 16 | **4** | 6 | 6 | 0 | 9 | **4** |
| `serpent_s5_ad2` | 4 | 4 | 19 | **5** | 10 | 4 | 0 | 7 | **2** |
| `serpent_s6` | 4 | 4 | 16 | **4** | 8 | 4 | 0 | 6 | **2** |
| `serpent_s7` | 4 | 4 | 20 | **5** | 12 | 3 | 0 | 6 | **2** |
| `serpent_s0_inv` | 4 | 4 | 15 | **4** | 8 | 3 | 0 | 7 | **2** |
| `serpent_s1_inv` | 4 | 4 | 15 | **4** | 9 | 2 | 0 | 7 | **2** |
| `serpent_s2_inv` | 4 | 4 | 15 | **4** | 9 | 2 | 0 | 8 | **2** |
| `serpent_s3_inv` | 4 | 4 | 20 | **5** | 14 | 1 | 0 | 8 | **2** |
| `serpent_s4_inv_min_and` | 4 | 4 | 17 | **4** | 11 | 2 | 0 | 9 | **3** |
| `serpent_s4_inv_ad2` | 4 | 4 | 18 | **5** | 11 | 2 | 0 | 8 | **2** |
| `serpent_s5_inv_min_and` | 4 | 4 | 17 | **4** | 9 | 4 | 0 | 9 | **3** |
| `serpent_s5_inv_ad2` | 4 | 4 | 17 | **5** | 8 | 4 | 0 | 7 | **2** |
| `serpent_s6_inv` | 4 | 4 | 15 | **4** | 7 | 4 | 0 | 6 | **2** |
| `serpent_s7_inv` | 4 | 4 | 20 | **5** | 12 | 3 | 0 | 6 | **2** |
| `serpent_enc_rkeys_min_and` | 4352 | 128 | 28106 | **4352** | 21487 | 2267 | 0 | 373 | **80** |
| `serpent_enc_rkeys_ad64` | 4352 | 128 | 28362 | **4608** | 21535 | 2219 | 0 | 341 | **64** |
| `serpent_dec_rkeys_min_and` | 4352 | 128 | 28234 | **4352** | 21428 | 2454 | 0 | 365 | **72** |
| `serpent_dec_rkeys_ad64` | 4352 | 128 | 28234 | **4608** | 21220 | 2406 | 0 | 349 | **64** |
| `serpent128_enc_min_and` | 256 | 128 | 57226 | **8864** | 44389 | 3973 | 0 | 383 | **82** |
| `serpent128_enc_ad66` | 256 | 128 | 57738 | **9376** | 44223 | 4139 | 0 | 351 | **66** |
| `serpent128_dec_min_and` | 256 | 128 | 57354 | **8864** | 43946 | 4544 | 0 | 503 | **74** |
| `serpent128_dec_ad66` | 256 | 128 | 57610 | **9376** | 44356 | 3878 | 0 | 487 | **66** |
| `serpent192_enc_min_and` | 320 | 128 | 57386 | **8864** | 44548 | 3974 | 0 | 384 | **82** |
| `serpent192_enc_ad66` | 320 | 128 | 57898 | **9376** | 44382 | 4140 | 0 | 352 | **66** |
| `serpent192_dec_min_and` | 320 | 128 | 57514 | **8864** | 44105 | 4545 | 0 | 504 | **74** |
| `serpent256_enc_min_and` | 384 | 128 | 57610 | **8864** | 44771 | 3975 | 0 | 385 | **82** |
| `serpent256_enc_ad66` | 384 | 128 | 58122 | **9376** | 44605 | 4141 | 0 | 353 | **66** |
| `serpent256_dec_min_and` | 384 | 128 | 57738 | **8864** | 44328 | 4546 | 0 | 505 | **74** |

## Wire Order & Encoding

- **Standalone 4-bit S-boxes:** Inputs `x1..x4` encode bits $0..3$ (LSB-first) of the 4-bit nibble; outputs `y1..y4` encode bits $0..3$ of $S(x)$.
- **Pre-expanded round-key circuits (`4352` inputs):** `x1..x128` encode the 16-byte plaintext (or ciphertext for decryption) as four 32-bit little-endian words (LSB-first within each byte/word), matching the bitsliced NESSIE / RustCrypto convention; `x129..x4352` encode the 33 round keys $K_0, \dots, K_{32}$ (128 bits each in the same order).
- **Full Serpent-128 / 192 / 256 circuits (`256` / `320` / `384` inputs):** `x1..x128` encode the 16-byte data block; `x129..x(128+k)` encode the $k$-bit master key (little-endian bytes, matching NESSIE test vectors).

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (no external packages required):

```bash
sha256sum -c SHA256SUMS
python3 verify_serpent_circuits.py
```

The verifier parses every `.slp` circuit directly, independently checks every gate tally, gate depth, AND depth, `NOT == 0`, and `dead_gates == 0` against `circuits/index.json`, runs exhaustive 16/16 checks on all 20 S-box circuits, runs official NESSIE KATs plus 128 random vectors on all 14 cipher circuits, and runs a fail-closed last-gate mutation control on every circuit.

## References

1. Ross Anderson, Eli Biham, and Lars Knudsen, *"Serpent: A Proposal for the Advanced Encryption Standard"*, First AES Candidate Conference (AES-1), 1998.
2. Dag Arne Osvik, *"Speeding up Serpent"*, Third AES Candidate Conference (AES-3), 2000; live Rust implementation in `RustCrypto/block-ciphers` (`serpent/src/bitslice.rs`).
3. NESSIE (New European Schemes for Signatures, Integrity, and Encryption), Verified Serpent-128 / 192 / 256 Test Vectors (`Serpent-128-128.verified.test-vectors`).
4. Begül Bilgin, Lauren De Meyer, Sébastien Duval, Itamar Levi, and François-Xavier Standaert, *"Low AND Depth and Efficient Inverses: A Guide on S-boxes for Low-Latency Masking"*, IACR Transactions on Symmetric Cryptology (ToSC), 2020(1), pp. 144–184.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T02:25:45Z`
- **Strongest Prior Published Record Checked:** Strongest directly comparable explicit Serpent circuit found: Osvik, 'Speeding up Serpent' (AES-3, 2000), as implemented in RustCrypto/block-ciphers serpent/src/bitslice.rs. My own count of that source gives 46 nonlinear (AND/OR) gates, 138 total gates, 11 NOT and AND-depth sum 26 for S0..S7, and 47 nonlinear, 142 total, 9 NOT and AND-depth sum 27 for the inverses — exactly the README baseline, per S-box and in total. This scales to 5888 NL / AD 104 for 32-round encryption and 12000 NL / AD 108 for full Serpent encryption. No published Serpent-specific netlist or full-cipher AND-count/AND-depth figure for MPC/FHE-style bases was found on ePrint, in the venues searched, or in public repos. Class-level non-netlist prior work exists: Zajac & Jokay 2014 (MC <= 5 for all bijective 4x4 S-boxes, per affine class) and Bilgin et al., ToSC 2020(1) (4 AND at AND-depth 2 for most 4-bit S-box classes). I did not read their full tables, so I found no exact Serpent-specific metric there that ties or beats the bundle.
- **Live External Sources Checked:**
  - https://raw.githubusercontent.com/RustCrypto/block-ciphers/master/serpent/src/bitslice.rs (RustCrypto Serpent bitslice S-boxes after Osvik; fetched and gate-counted programmatically)
  - https://www.ii.uib.no/~osvik/pub/aes3.pdf (Osvik, 'Speeding up Serpent', AES-3, 2000; surfaced via https://www.ii.uib.no/~osvik/serpent/)
  - https://tosc.iacr.org/index.php/ToSC/article/view/8562 (Bilgin, De Meyer, Duval, Levi, Standaert, 'Low AND Depth and Efficient Inverses', ToSC 2020(1); only the search snippet was read: 'most 4-bit S-boxes can be implemented with the minimal AND gate count and AND depth (4 ANDs ...)')
  - https://link.springer.com/article/10.1007/s12095-014-0100-y (Zajac & Jokay, 'Multiplicative complexity of bijective 4x4 S-boxes', Cryptogr. Commun. 2014; abstract only: every bijective 4x4 S-box has MC <= 5, bounds per affine class)
  - https://eprint.iacr.org/2023/1721 (SAT-based S-box optimisation incl. multiplicative complexity; snippet shows no Serpent results)
  - https://eprint.iacr.org/2012/510 (Kutzner, Nguyen, Poschmann; Serpent S-boxes for threshold implementations; not an AND-count/netlist result)
  - https://eprint.iacr.org/2009/038 and https://groups.google.com/g/crypto-optimization/c/a7Djp-8c7Jk (Serpent S-box instruction-sequence optimisation, Gladman/Osvik; instruction counts, not AND counts)
  - https://www.cl.cam.ac.uk/~rja14/Papers/serpent.pdf (Anderson, Biham, Knudsen, Serpent specification)
<!-- VERIFYHASH_PRIOR_ART_END -->
