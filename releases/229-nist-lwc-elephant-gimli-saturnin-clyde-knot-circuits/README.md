# Zero-NOT Low-AND & Low-Depth Boolean Circuits for NIST LWC Permutations & Tweakable Block Ciphers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25181786.svg)](https://doi.org/10.5281/zenodo.25181786)

Explicit straight-line Boolean circuits (`.slp`) over the zero-NOT basis `{AND, XOR, XNOR}` (0 `NOT` gates, 0 dead gates) for eight NIST Lightweight Cryptography (LWC) finalists and Round-2 primitives absent from both the NIST Circuit Complexity repository (`usnistgov/Circuits`) and the Bristol Fashion MPC-Circuits collection (`nigelsmart.github.io/MPC-Circuits/`):

- **Elephant** (NIST LWC Finalist): `Spongent-pi[160]` (Dumbo), `Spongent-pi[176]` (Jumbo), and `Keccak-f[200]` (Delirium)
- **Gimli-384** (24-round 384-bit permutation)
- **Subterranean 2.0** (257-bit round function `R = pi o theta o iota o chi`)
- **Saturnin-256** (256-bit block cipher, `R=10, D=1`: Pareto Min-AND and Min-AD circuits)
- **Spook Clyde-128** (128-bit tweakable block cipher: Encryption, Decryption Min-AD, and Decryption Min-Gates)
- **KNOT-256** (52-round 256-bit permutation)
- Five standalone 4-bit S-box circuits (`Spongent`, `Saturnin` Min-AND 5A/AD=3 and Min-AD 6A/AD=2, `Clyde-128` inverse 4A/AD=2, `KNOT` 4A/AD=2)

## Comparison Against Published UNB NIST LWC Baselines

All baseline metrics below are computed directly from Kalikinkar Mandal's public UNB NIST LWC Bristol circuits (`https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`, generated via CBMC-GC). Every metric for our circuits is computed programmatically from `circuits/index.json`.

| Primitive | Our Circuit | AND (Ours / UNB / Delta) | Total Gates (Ours / UNB / Delta) | NOT (Ours / UNB) | GD (Ours / UNB / Delta) | AD (Ours / UNB / Delta) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Spongent-pi[160] (Elephant Dumbo) | `spongent160_perm.slp` | **12,800** / 24,000 (-46.7%) | **48,010** / 67,261 (-28.6%) | **0** / 14,461 | **363** / 514 (-29.4%) | **160** / 160 (0.0%) |
| Spongent-pi[176] (Elephant Jumbo) | `spongent176_perm.slp` | **15,840** / 29,700 (-46.7%) | **59,406** / 82,658 (-28.1%) | **0** / 17,318 | **421** / 555 (-24.1%) | **180** / 180 (0.0%) |
| Keccak-f[200] (Elephant Delirium) | `keccak200_perm.slp` | **3,600** / 3,600 (0.0%) | **18,000** / 19,985 (-9.9%) | **0** / 5,585 | **126** / 201 (-37.3%) | **18** / 18 (0.0%) |
| Gimli-384 | `gimli384_perm.slp` | **8,640** / 8,640 (0.0%) | **29,376** / 35,427 (-17.1%) | **0** / 9,027 | **60** / 99 (-39.4%) | **24** / 24 (0.0%) |
| Subterranean 2.0 (1 round) | `subterranean2_round.slp` | **257** / 265 (-3.0%) | **1,285** / 1,327 (-3.2%) | **0** / 290 | **4** / 9 (-55.6%) | **1** / 2 (-50.0%) |
| Saturnin-256 (R=10, D=1, Min-AND) | `saturnin256_enc_min_and.slp` | **6,400** / 7,680 (-16.7%) | **40,576** / 45,772 (-11.4%) | **0** / 15,627 | **231** / 491 (-53.0%) | **60** / 120 (-50.0%) |
| Saturnin-256 (R=10, D=1, Min-AD) | `saturnin256_enc_min_ad.slp` | **7,680** / 7,680 (0.0%) | **40,576** / 45,772 (-11.4%) | **0** / 15,627 | **211** / 491 (-57.0%) | **40** / 120 (-66.7%) |
| Clyde-128 Enc (Spook) | `clyde128_enc.slp` | **1,536** / 1,536 (0.0%) | **13,568** / 13,655 (-0.6%) | **0** / 23 | **128** / 132 (-3.0%) | **24** / 24 (0.0%) |
| Clyde-128 Dec (Spook, Min-AD) | `clyde128_dec_min_ad.slp` | **1,536** / 1,536 (0.0%) | **14,720** / 13,655 (+7.8%) | **0** / 23 | **141** / 161 (-12.4%) | **24** / 37 (-35.1%) |
| Clyde-128 Dec (Spook, Min-Gates) | `clyde128_dec_min_gates.slp` | **1,536** / 1,536 (0.0%) | **13,568** / 13,655 (-0.6%) | **0** / 23 | **154** / 161 (-4.3%) | **37** / 37 (0.0%) |
| KNOT-256 (52 rounds) | `knot256_perm.slp` | **13,312** / 13,312 (0.0%) | **46,593** / 49,770 (-6.4%) | **0** / 13,162 | **261** / 312 (-16.3%) | **104** / 104 (0.0%) |

> **Baseline notes:** (1) UNB `subterranean_perm_circ.txt` pads the 257-bit state to 33 bytes (264 bits, 7 zero-padded bits), introducing 8 extra padding ANDs and raising AD from 1 to 2; our `subterranean2_round.slp` implements the exact 257-bit specification. (2) UNB `saturnin_perm_circ.txt` implements Saturnin-256 (`R=10, D=1`) with an output-byte truncation defect where odd bytes are constant `0x00` and even bytes hold the first 16 ciphertext bytes; both of our Saturnin-256 circuits output all 256 ciphertext bits in exact agreement with the specification.

## Complete Circuit Inventory (`circuits/index.json`)

| Circuit | Family | In | Out | Total | AND | XOR | XNOR | NOT | GD | AD | Dead |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `spongent160_perm` | Elephant (Spongent-pi[160]) | 160 | 160 | 48,010 | 12,800 | 24,988 | 10,222 | 0 | 363 | 160 | 0 |
| `spongent176_perm` | Elephant (Spongent-pi[176]) | 176 | 176 | 59,406 | 15,840 | 30,988 | 12,578 | 0 | 421 | 180 | 0 |
| `keccak200_perm` | Elephant (Keccak-f[200]) | 200 | 200 | 18,000 | 3,600 | 14,323 | 77 | 0 | 126 | 18 | 0 |
| `gimli384_perm` | Gimli | 384 | 384 | 29,376 | 8,640 | 20,637 | 99 | 0 | 60 | 24 | 0 |
| `subterranean2_round` | Subterranean 2.0 | 257 | 257 | 1,285 | 257 | 1,025 | 3 | 0 | 4 | 1 | 0 |
| `saturnin256_enc_min_and` | Saturnin | 512 | 256 | 40,576 | 6,400 | 28,909 | 5,267 | 0 | 231 | 60 | 0 |
| `saturnin256_enc_min_ad` | Saturnin | 512 | 256 | 40,576 | 7,680 | 32,749 | 147 | 0 | 211 | 40 | 0 |
| `clyde128_enc` | Spook (Clyde-128) | 384 | 128 | 13,568 | 1,536 | 12,009 | 23 | 0 | 128 | 24 | 0 |
| `clyde128_dec_min_ad` | Spook (Clyde-128) | 384 | 128 | 14,720 | 1,536 | 13,115 | 69 | 0 | 141 | 24 | 0 |
| `clyde128_dec_min_gates` | Spook (Clyde-128) | 384 | 128 | 13,568 | 1,536 | 11,963 | 69 | 0 | 154 | 37 | 0 |
| `knot256_perm` | KNOT | 256 | 256 | 46,593 | 13,312 | 29,802 | 3,479 | 0 | 261 | 104 | 0 |
| `spongent_sbox_a4_ad2_g15_gd5` | Elephant (Spongent) | 4 | 4 | 15 | 4 | 8 | 3 | 0 | 5 | 2 | 0 |
| `saturnin_sbox_min_and_a5_ad3_g20_gd7` | Saturnin | 4 | 4 | 20 | 5 | 11 | 4 | 0 | 7 | 3 | 0 |
| `saturnin_sbox_min_ad_a6_ad2_g20_gd6` | Saturnin | 4 | 4 | 20 | 6 | 14 | 0 | 0 | 6 | 2 | 0 |
| `clyde128_inv_sbox_a4_ad2_g11_gd6` | Spook (Clyde-128) | 4 | 4 | 11 | 4 | 7 | 0 | 0 | 6 | 2 | 0 |
| `knot_sbox_a4_ad2_g14_gd5` | KNOT | 4 | 4 | 14 | 4 | 9 | 1 | 0 | 5 | 2 | 0 |

## Intrinsic Algebraic Properties

1. **Quadratic-Component 4-AND / AD=2 Decomposition (Spongent, Clyde-128 Inverse, KNOT):**
   - Each of the Spongent, Clyde-128 inverse, and KNOT 4-bit S-boxes possesses a 2-dimensional subspace of rank-1 quadratic component functions (`y0, y1^y2` for Spongent; `y0, y3` for Clyde-128 inverse; `y2, y3` for KNOT). Two depth-1 AND gates span the quadratic component subspace, and two depth-2 AND gates span the remaining cubic outputs, yielding 4 ANDs at AND-depth 2 with 0 NOT gates.
   - For Spongent-pi[160] (3,200 S-boxes) and Spongent-pi[176] (3,960 S-boxes), this cuts AND counts by 46.7% (24,000 -> 12,800 and 29,700 -> 15,840) and total gates by over 28%.
   - For Clyde-128 decryption, replacing the serial AD=4 inverse S-box with our 11-gate 4-AND / AD=2 inverse S-box (`clyde128_inv_sbox_a4_ad2_g11_gd6.slp`) lowers full decryption AND-depth from 37 to 24 (-35.1%), matching encryption's AND-depth.

2. **Exact Multiplicative Complexity Theorem for Saturnin's Core 4-Bit S-Box:**
   - Every non-zero linear combination of the four output bits of Saturnin's core 4-bit S-box has algebraic degree 3 (0 quadratic components; the cubic parts span the full 4-dimensional space of degree-3 monomials in `F_2[x0,x1,x2,x3]`).
   - Because each AND gate of depth >= 2 increases the dimension of the spanned degree-3 quotient space by at most 1 and at least 1 depth-1 AND gate is required to produce degree-2 inputs, any Boolean circuit for Saturnin's S-box requires at least **5 AND gates**.
   - `saturnin_sbox_min_and_a5_ad3_g20_gd7.slp` achieves this exact lower bound of **5 AND gates** at AD=3 (20 gates, GD=7, 0 NOT), cutting full Saturnin-256 AND count from 7,680 to **6,400** (-16.7%) and AD from 120 to **60** (-50.0%).
   - `saturnin_sbox_min_ad_a6_ad2_g20_gd6.slp` achieves the exact minimum **AD=2** with 6 AND gates (20 gates, GD=6, 0 NOT), cutting full Saturnin-256 AD from 120 to **40** (-66.7%, a 3x reduction) and GD from 491 to **211** (-57.0%).

3. **Gimli-384 Shared Linear Term & Critical-Path Depth Induction (GD = 60):**
   - Inside each Gimli SP-box column, the linear term `u[j] = x[j] ^ z[j-1]` (`j=1..31`) appears in both `s8'[j] = u[j] ^ (y[j-2] & z[j-2])` and `s4'[j] = (y[j] ^ u[j]) ^ (x[j-1] ^ (x[j-1] & z[j-1]))`, saving 31 XORs per column (2,976 XORs across 24 rounds).
   - Balancing the `s4'` tree yields alternating round arrival depths `(2,3,2) -> (5,5,5)`, so every pair of rounds adds exactly 5 gate levels. Over 24 rounds this gives **GD = 60** (vs. 99 in UNB, -39.4%) with **29,376** total gates (-17.1%) and 0 NOT gates.

4. **3-Periodic Clyde-128 Tweakey Schedule (384 XORs):**
   - Clyde-128's tweak update `(t0, t1, t2, t3) -> (t0^t2, t1^t3, t0, t1)` has exact period 3, producing only three distinct 128-bit round tweakeys `TK^(0), TK^(1), TK^(2)` across all 7 tweakey additions. Precomputing `TK^(0) = k ^ t`, `TK^(1) = (TK^(0)_01 ^ t_23, k_23 ^ t_01)`, and `TK^(2) = (k_01 ^ t_23, TK^(0)_23 ^ t_01)` takes 384 XORs total.

5. **Zero-NOT Constant Folding & Chi/Iota Polarity Elimination:**
   - Round constants in Spongent, Keccak-f[200], Gimli-384, Subterranean 2.0, Saturnin-256, Clyde-128, and KNOT-256 fold directly into `XOR <-> XNOR` polarity inversions, eliminating all `NOT` (`INV`) gates across the entire suite.
   - In Keccak-f[200] and Subterranean 2.0, rewriting `s_i ^ ((~s_{i+1}) & s_{i+2}) = (s_i ^ s_{i+2}) ^ (s_{i+1} & s_{i+2})` computes `chi` in 1 AND + 2 XOR at AD=1, GD=2 with 0 NOT gates.

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (no third-party packages required):

```bash
sha256sum -c SHA256SUMS
python3 verify_nist_lwc_circuits.py
```

The verifier checks all 16 circuits in `circuits/index.json` for exact metric parity, zero `NOT` gates, zero dead gates, exhaustive 16/16 truth-table checks for all five 4-bit S-boxes, official NIST LWC Known Answer Tests plus 128 bit-parallel random vectors for all 11 full-primitive circuits, and a fail-closed last-gate mutation control on every circuit.

## References

- K. Mandal, *Boolean circuits for AE cores of NIST lightweight ciphers*, University of New Brunswick (`https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`, accessed 2026-12-14).
- T. Beyne, Y. L. Chen, C. Dobraunig, and B. Mennink, *Dumplings and Elephants: The Elephant Authenticated Encryption Mode*, IACR ToSC 2020(1) / NIST LWC Finalist Specification (v2).
- A. Bogdanov, M. Knezevic, G. Leander, D. Toz, K. Varici, and I. Verbauwhede, *SPONGENT: A Lightweight Hash Function*, CHES 2011.
- D. J. Bernstein, S. Kolbl, S. Lucks, P. M. C. Massolino, F. Mendel, K. Nawaz, T. Schneider, P. Schwabe, F.-X. Standaert, Y. Todo, and B. Viguier, *Gimli: A Cross-Platform Permutation*, CHES 2017.
- J. Daemen, P. M. C. Massolino, A. Mehrdad, and Y. Rotella, *The Subterranean 2.0 Cipher Suite*, IACR ToSC 2020(S1).
- A. Canteaut, S. Duval, G. Leurent, M. Naya-Plasencia, L. Perrin, T. Pornin, and A. Schrottenloher, *Saturnin: A Suite of Lightweight Symmetric Algorithms for Post-Quantum Security*, IACR ToSC 2020(S1).
- D. Bellizia, F. Berti, O. Bronchain, G. Cassiers, S. Duval, C. Guo, G. Leander, G. Leurent, I. Levi, C. Momin, O. Pereira, T. Peters, F.-X. Standaert, B. Udvarhelyi, and F. Wiemer, *Spook: Sponge-Based Leakage-Resistant Authenticated Encryption with a Masked Tweakable Block Cipher*, IACR ToSC 2020(S1).
- W. Zhang, Z. Bao, D. Lin, V. Rijmen, B. Yang, and I. Verbauwhede, *KNOT: Algorithm Specifications and Supporting Document*, NIST LWC Round 2 Submission (2019).
- NIST FIPS 202, *SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions* (2015).
- NIST Circuit Complexity Project (`https://github.com/usnistgov/Circuits`) and Bristol Fashion MPC Circuits (`https://nigelsmart.github.io/MPC-Circuits/`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T07:47:07Z`
- **Strongest Prior Published Record Checked:** The only directly comparable published gate-level netlists are K. Mandal's (with G. Gong) UNB CBMC-GC Bristol circuits for NIST LWC Round-2 AE cores (https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html). These are the README's cited baseline. They tie our AND counts for Keccak-f[200], Gimli, Clyde and KNOT, but have more total gates, NOT gates and greater gate depth. For Spongent, Saturnin and Subterranean they also have more AND gates and/or greater AND-depth. I found no published gate list or exact MC/AND-depth result for the Saturnin, Spongent, KNOT or Clyde-inverse 4-bit S-boxes that ties these, and no other comparable full-primitive netlists. NIST Circuits and Bristol Fashion do not cover these primitives.
- **Live External Sources Checked:**
  - https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html (UNB Bristol circuits for NIST LWC AE cores, CBMC-GC; it hosts spongent160/176, keccak200, gimli, subterranean, saturnin, clydetbc128 enc/dec, and knot256 circuit files and lists no gate counts)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion: has no Elephant/Gimli/Saturnin/Clyde/KNOT circuits)
  - https://csrc.nist.gov/Projects/circuit-complexity and https://github.com/usnistgov/Circuits (has no circuits for these primitives)
  - https://eprint.iacr.org/2016/198 (Stoffelen FSE 2016, SAT-optimal MC/AND-depth for 4-bit S-boxes; Saturnin postdates it)
  - https://eprint.iacr.org/2023/1721 (Zhang-Huang, revisited SAT S-box optimization)
  - https://eprint.iacr.org/2016/557 (Goudarzi-Rivain CHES 2016, multiplicative complexity of S-boxes for bitsliced masking)
  - https://eprint.iacr.org/2023/1426 (MPC arithmetic circuits for SKINNY/PHOTON S-boxes; cites the Mandal-Gong LWC Boolean circuits)
  - https://csrc.nist.gov/csrc/media/Projects/Lightweight-Cryptography/documents/round-1/spec-doc/SATURNIN-spec.pdf (Saturnin spec, bitsliced S-box with 6 nonlinear ops)
<!-- VERIFYHASH_PRIOR_ART_END -->
