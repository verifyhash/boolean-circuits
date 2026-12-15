# Masked Boolean Circuits for NIST PQC Round-2 Signatures (CROSS, LESS, FAEST v2), FIPS 205 SLH-DSA WOTS+, and SPHINCS+ Haraka-256/512

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25218419.svg)](https://doi.org/10.5281/zenodo.25218419)

This release provides **46** verified 0-NOT Boolean straight-line-program (SLP) circuits — **29** strictly pure-`{AND, XOR}` circuits (`0 NOT`, `0 XNOR`, `0` dead gates, `0` unused inputs, $f(0) = 0$) and **17** `{AND, XOR, XNOR}` (`0 NOT`, `0` dead gates, `0` unused inputs) circuits for primitives with $f(0) \neq 0$ — covering three NIST PQC Round-2 Additional Signature candidates (**CROSS**, **LESS**, **FAEST v2**), **FIPS 205 SLH-DSA** WOTS+ checksum arithmetic, and **SPHINCS+ Round-3** **Haraka-256/512 v2** short-input hash functions. None of these five primitive suites appear in NIST `usnistgov/Circuits` (`master/data/slp`) or the Bristol Fashion MPC Circuits repository (`nigelsmart.github.io/MPC-Circuits/`).

## Key Algebraic Highlights

1. **LESS & CROSS $\mathbb{F}_{127}$ ($p = 2^7 - 1$) — Self-Dual 29-AND, AD=3 Field Inverter & Cyclic Mersenne Arithmetic**:
   - In $\mathbb{F}_{127}$, additive negation satisfies $-x \equiv 127 - x = \overline{x}$ bitwise on $\mathbb{F}_{127}^*$, so multiplicative inversion obeys the self-dual involution $\mathrm{inv}(\overline{x}) = \overline{\mathrm{inv}(x)}$ (with $\mathrm{inv}(0) = 0$). Setting $y_i = x_i \oplus x_6$ ($i = 0, \dots, 5$) collapses the 7-bit inverter to a 6-bit function $F_6(y)$ with zero extra nonlinear gates, yielding a strictly pure-`{AND, XOR}` circuit `less_gf127_inv` in **29 AND gates at AND-depth 3** (162 total gates, GD=21). For an internal self-derived reference point, composing this release's own squaring (`48 AND`) and multiplication (`97 AND`) circuits along an unrolled Fermat square-and-multiply chain for $x^{125} = x^{5^3} \bmod 127$ (6 squarings and 3 multiplications) would require $6 \times 48 + 3 \times 97 = 579$ ANDs.
   - Because $127$ is prime, $a \cdot b \not\equiv 0 \pmod{127}$ whenever $a, b \in [1, 126]$ while $a = 0$ or $b = 0$ annihilates every partial product; hence the 2-row cyclic bit-heap sum $(U, V)$ never takes the double-zero value $127$ or $254$, eliminating the all-ones detector from the final end-around-carry adder and giving `cross_f127_mul` in **97 AND** (min-AND) and **124 AND at AD=8** (min-AD), alongside `cross_f127_sub` (**13 AND** / **AD=4**), `cross_f127_add` (**19 AND** / **AD=4**), `less_gf127_mac` (**110 AND**), and `less_gf127_rref_scale` (**126 AND**).
2. **CROSS Restricted-Subgroup Exponentiation & Crandall $\mathbb{F}_{509}$ ($p = 2^9 - 3$) Arithmetic**:
   - For CROSS R-SDP ($p = 127, z = 7, g = 2$), the domain restriction $x \in \{0, \dots, 6\}$ forces $x_0 x_1 x_2 \equiv 0$, so `cross_rsdp_restr_to_val` ($x \mapsto 2^x \bmod 127$) is exact of algebraic degree 2 and requires only **3 AND gates at AD=1** (13 gates, GD=5).
   - For CROSS R-SDP(G) ($p = 509, z = 127, g = 16$), using $16^{64} \equiv -4 \pmod{509}$ gives `cross_rsdpg_restr_to_val_minand` in **71 AND**, while a direct 4+3 minterm-basis decomposition achieves `cross_rsdpg_restr_to_val_minad` in **77 AND at AD=3** — providing explicit gate-level Boolean circuits alongside the arbitrary-order masked CROSS R-SDP(G) gadget framework of Mengwi et al. [11], which masks `RESTR_TO_VAL` via table lookups, share-serial conversions, and ISW multiplication without publishing a standalone Boolean netlist.
   - For $\mathbb{F}_{509}$ arithmetic, folding $2^9 \equiv 3 \pmod{509}$ ($2^k \equiv 2^{k-9} + 2^{k-8}$ for $k \ge 9$) directly into the partial-product bit-heap yields `cross_f509_mul` in **223 AND** (exhaustively verified over all $509^2 = 259,081$ input pairs), `cross_f509_sq` in **126 AND**, `cross_f509_mac` in **239 AND**, `cross_f509_sub` in **17 AND** / **AD=5**, and `cross_f509_neg` in **15 AND** — completely eliminating the 64-bit Barrett multiplier `((x * 2160140723) >> 40) * 509` in `fp_arith.h` [1].
3. **FIPS 205 SLH-DSA WOTS+ Checksum (`w = 16`) — Zero-Overhead Polarity-Invariant Compression**:
   - In FIPS 205 Algorithm 7 [4], WOTS+ computes $\mathrm{csum} = \sum_{i=0}^{\mathrm{len}_1 - 1} (15 - m_i) = \sum_{i=0}^{\mathrm{len}_1 - 1} \overline{m_i}$ for $\mathrm{len}_1 \in \{32, 48, 64\}$ (SLH-DSA-128/192/256). Because the full-adder carry $((a \oplus c) \land (b \oplus c)) \oplus c$ has AND inputs invariant under simultaneous bit negation, negating all nibble bits adds **0 AND gates** and **0 total gates** over the unsigned nibble sum $\sum m_i$: both hit the exact bit-heap count $4\,\mathrm{len}_1 - H_2(15\,\mathrm{len}_1) = 4\,\mathrm{len}_1 - 4$, giving **124 / 188 / 252 AND gates** at **AD = 8 / 9 / 9**.
4. **FAEST v2 Rijndael-192/256 & SPHINCS+ Round-3 Haraka-256/512 v2 (Output-Cone Pruning & 0-Gate Constant Folding)**:
   - Note on standardization scope: **FIPS 205 (SLH-DSA)** standardized only SHA-2 and SHAKE instantiations and excluded Haraka; **Haraka-256/512 v2** [5] is the AES-NI short-input hash used in **SPHINCS+ Round 3**.
   - All AES-based circuits explicitly instantiate the public-domain NIST `usnistgov/Circuits` [6] AES S-box cores (`aes-sbox-a28-ad4-g132-gd22` and `aes-sbox-a35-ad3-g139-gd27`, following Boyar–Peralta [7, 8] and Nasr [6]) and `aes-mixcols-xor88-depth5` [6] (Jérémy Jean, IACR ePrint 2026/1481 [9], improving upon earlier 92-XOR MixColumns designs); we do not claim new single-S-box or single-MixColumns records. Our contribution is the full-primitive 0-NOT composition for **FAEST v2** Rijndael-192 ($N_b=6$, 12 rounds, ShiftRows `(0,1,2,3)`) and Rijndael-256 ($N_b=8$, 14 rounds, ShiftRows `(0,1,3,4)`): rounds, complete key schedules (with 0-gate `Rcon` XNOR folding), and complete Even-Mansour OWFs `faest_em192_owf` (**9,408 AND** total: 8,064 secret-state encryption ANDs across 288 S-boxes at AD=48 plus 1,344 in-circuit public-key-schedule ANDs across 48 S-boxes) and `faest_em256_owf` (**15,680 AND** total: 12,544 secret-state encryption ANDs across 448 S-boxes at AD=56 plus 3,136 in-circuit public-key-schedule ANDs across 112 S-boxes, where the key schedule determines the combined AD=112). In FAEST-EM, the Rijndael key is public and the plaintext is secret, so the key-schedule S-boxes need not be masked when round keys are pre-expanded publicly.
   - For **Haraka-512 v2**, tracing the 512-to-256-bit digest truncation (`s0[8:16] || s1[8:16] || s2[0:8] || s3[0:8]`) backward through `mix512` proves that exactly **half (8 of 16) of the columns** in the final (10th) AES layer — columns `(0,3)` of blocks 0, 2 and `(1,2)` of blocks 1, 3 — are algebraically dead. Pruning these **32 dead S-boxes and 8 dead MixColumns** reduces full `haraka512_full` from 640 S-boxes (17,920 AND) to **608 S-boxes (17,024 AND)** — saving **896 AND gates (-5.0%)** — while all 40 (resp. 20 for Haraka-256) 128-bit round constants fold into `XNOR` polarity flips with `0 NOT` gates.

In Boolean masking (ISW/PINI/HPC), both `XOR` and `XNOR` evaluate share-by-share with zero fresh randomness and zero nonlinear interaction (for `XNOR`, a single share is complemented), so nonlinear randomness cost and round latency are governed solely by `AND` count and `AD`.

---

## Complete Circuit Inventory & Metrics

All metrics below are generated directly from [`circuits/index.json`](circuits/index.json) and verified programmatically by [`verify_pqc_r2_circuits.py`](verify_pqc_r2_circuits.py).

### 1. CROSS (NIST PQC Round 2 — R-SDP $\mathbb{F}_{127}/\mathbb{Z}_7$ & R-SDP(G) $\mathbb{F}_{509}/\mathbb{Z}_{127}$)

| Circuit | Domain / Function (`CROSS/fp_arith.h`, `restr_arith.h` [1]) | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `cross_z7_add_minand` | $a,b \in \mathbb{Z}_7 \mapsto (a+b)\bmod 7$ | Pure `{AND, XOR}` | **7** | **5** | 22 | 11 | Exhaustive (49) |
| `cross_z7_sub_minand` | $a,b \in \mathbb{Z}_7 \mapsto (a-b)\bmod 7$ | Pure `{AND, XOR}` | **5** | **5** | 22 | 13 | Exhaustive (49) |
| `cross_rsdp_restr_to_val` | $x \in \mathbb{Z}_7 \mapsto 2^x \bmod 127$ (`RESTR_TO_VAL`) | `{AND, XOR, XNOR}` (0 NOT) | **3** | **1** | 13 | 5 | Exhaustive (7) |
| `cross_f127_add_minand` | $a,b \in \mathbb{F}_{127} \mapsto (a+b)\bmod 127$ (min-AND) | Pure `{AND, XOR}` | **19** | **14** | 58 | 27 | Exhaustive (16,129) |
| `cross_f127_add_minad` | $a,b \in \mathbb{F}_{127} \mapsto (a+b)\bmod 127$ (min-AD) | Pure `{AND, XOR}` | **41** | **4** | 76 | 9 | Exhaustive (16,129) |
| `cross_f127_sub_minand` | $a,b \in \mathbb{F}_{127} \mapsto (a-b)\bmod 127$ (min-AND) | Pure `{AND, XOR}` | **13** | **13** | 58 | 33 | Exhaustive (16,129) |
| `cross_f127_sub_minad` | $a,b \in \mathbb{F}_{127} \mapsto (a-b)\bmod 127$ (min-AD) | Pure `{AND, XOR}` | **40** | **4** | 127 | 13 | Exhaustive (16,129) |
| `cross_f127_neg` | $x \in \mathbb{F}_{127} \mapsto (-x)\bmod 127$ | Pure `{AND, XOR}` | **6** | **3** | 25 | 7 | Exhaustive (127) |
| `cross_f127_sq_minand` | $a \in \mathbb{F}_{127} \mapsto a^2 \bmod 127$ (min-AND) | Pure `{AND, XOR}` | **48** | **16** | 156 | 33 | Exhaustive (127) |
| `cross_f127_sq_minad` | $a \in \mathbb{F}_{127} \mapsto a^2 \bmod 127$ (min-AD) | Pure `{AND, XOR}` | **75** | **7** | 179 | 15 | Exhaustive (127) |
| `cross_f127_mul_minand` | $a,b \in \mathbb{F}_{127} \mapsto ab \bmod 127$ (min-AND) | Pure `{AND, XOR}` | **97** | **17** | 310 | 37 | Exhaustive (16,129) |
| `cross_f127_mul_minad` | $a,b \in \mathbb{F}_{127} \mapsto ab \bmod 127$ (min-AD) | Pure `{AND, XOR}` | **124** | **8** | 333 | 19 | Exhaustive (16,129) |
| `cross_f509_add_minand` | $a,b \in \mathbb{F}_{509} \mapsto (a+b)\bmod 509$ (min-AND) | Pure `{AND, XOR}` | **25** | **19** | 82 | 38 | Exhaustive (259,081) |
| `cross_f509_add_minad` | $a,b \in \mathbb{F}_{509} \mapsto (a+b)\bmod 509$ (min-AD) | Pure `{AND, XOR}` | **74** | **6** | 162 | 14 | Exhaustive (259,081) |
| `cross_f509_sub_minand` | $a,b \in \mathbb{F}_{509} \mapsto (a-b)\bmod 509$ (min-AND) | Pure `{AND, XOR}` | **17** | **17** | 79 | 44 | Exhaustive (259,081) |
| `cross_f509_sub_minad` | $a,b \in \mathbb{F}_{509} \mapsto (a-b)\bmod 509$ (min-AD) | Pure `{AND, XOR}` | **74** | **5** | 258 | 17 | Exhaustive (259,081) |
| `cross_f509_neg` | $x \in \mathbb{F}_{509} \mapsto (-x)\bmod 509$ | Pure `{AND, XOR}` | **15** | **11** | 55 | 24 | Exhaustive (509) |
| `cross_f509_sq` | $a \in \mathbb{F}_{509} \mapsto a^2 \bmod 509$ ($2^9 \equiv 3$) | Pure `{AND, XOR}` | **126** | **32** | 471 | 62 | Exhaustive (509) |
| `cross_f509_mul` | $a,b \in \mathbb{F}_{509} \mapsto ab \bmod 509$ ($2^9 \equiv 3$) | Pure `{AND, XOR}` | **223** | **34** | 832 | 67 | Exhaustive (259,081) |
| `cross_f509_mac` | $c,a,b \in \mathbb{F}_{509} \mapsto (c+ab)\bmod 509$ | Pure `{AND, XOR}` | **239** | **42** | 907 | 91 | Corners + 16,384 rnd |
| `cross_f509_is_nonzero` | $x \in \mathbb{F}_{509} \mapsto [x \neq 0]$ | Pure `{AND, XOR}` | **8** | **4** | 24 | 8 | Exhaustive (509) |
| `cross_rsdpg_restr_to_val_minand` | $x \in \mathbb{Z}_{127} \mapsto 16^x \bmod 509$ (min-AND) | `{AND, XOR, XNOR}` (0 NOT) | **71** | **22** | 371 | 62 | Exhaustive (127) |
| `cross_rsdpg_restr_to_val_minad` | $x \in \mathbb{Z}_{127} \mapsto 16^x \bmod 509$ (min-AD) | `{AND, XOR, XNOR}` (0 NOT) | **77** | **3** | 518 | 30 | Exhaustive (127) |

### 2. LESS (NIST PQC Round 2 — Linear Equivalence over $\mathbb{F}_{127}$)

Official `less-sig/LESS` `fq_arith.h` [2] implements constant-time `fq_inv` via a 127-entry masked table scan or an 11-multiplication Fermat square-and-multiply chain for $x^{125} \bmod 127$. The self-dual involution $\mathrm{inv}(\overline{x}) = \overline{\mathrm{inv}(x)}$ yields a 29-AND, AD=3 pure-`{AND, XOR}` inverter and a 126-AND fused RREF pivot scaler targeting masked Gaussian elimination (cf. Czuprynko et al., SAC 2026 [10]).

| Circuit | Domain / Function (`LESS/fq_arith.h` [2]) | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `less_gf127_inv` | $x \in \mathbb{F}_{127} \mapsto x^{125} \bmod 127$ ($0 \mapsto 0$) | Pure `{AND, XOR}` | **29** | **3** | 162 | 21 | Exhaustive (127) |
| `less_gf127_is_nonzero` | $x \in \mathbb{F}_{127} \mapsto [x \neq 0]$ (pivot check) | Pure `{AND, XOR}` | **6** | **3** | 18 | 6 | Exhaustive (127) |
| `less_gf127_cmov` | $\mathrm{sel} ? a : b$ over $\mathbb{F}_{127}$ | Pure `{AND, XOR}` | **7** | **1** | 21 | 3 | Exhaustive (32,258) |
| `less_gf127_cswap` | Conditional swap $(a, b)$ over $\mathbb{F}_{127}$ | Pure `{AND, XOR}` | **7** | **1** | 28 | 3 | Exhaustive (32,258) |
| `less_gf127_mac` | $c,a,b \in \mathbb{F}_{127} \mapsto (c+ab)\bmod 127$ | Pure `{AND, XOR}` | **110** | **18** | 359 | 39 | Corners + 16,384 rnd |
| `less_gf127_rref_scale` | $(p, a) \in \mathbb{F}_{127}^2 \mapsto a \cdot p^{-1} \bmod 127$ | Pure `{AND, XOR}` | **126** | **20** | 472 | 57 | Exhaustive (16,129) |

### 3. FAEST v2 (NIST PQC Round 2 — Rijndael-192 & Rijndael-256)

Instantiates Rijndael-192 ($N_b=6$, 12 rounds, ShiftRows `(0,1,2,3)`) and Rijndael-256 ($N_b=8$, 14 rounds, ShiftRows `(0,1,3,4)`) matching `faest-sign/faest-ref` (`aes.c`, `owf.c` [3]) using NIST `usnistgov/Circuits` [6] AES S-box (`28A/AD4` and `35A/AD3`) and MixColumns (`88 XOR`) cores with 0-gate `Rcon` constant folding.

| Circuit | Function (`faest-ref/aes.c`, `owf.c` [3]) | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `faest_rijndael192_round_minand` | Rijndael-192 full round (24 S-boxes, 6 MC) | `{AND, XOR, XNOR}` (0 NOT) | **672** | **4** | 3,888 | 28 | 10,000 rnd |
| `faest_rijndael192_round_minad` | Rijndael-192 full round (min-AD, AD=3) | `{AND, XOR, XNOR}` (0 NOT) | **840** | **3** | 4,056 | 33 | 10,000 rnd |
| `faest_rijndael256_round_minand` | Rijndael-256 full round (32 S-boxes, 8 MC) | `{AND, XOR, XNOR}` (0 NOT) | **896** | **4** | 5,184 | 28 | 10,000 rnd |
| `faest_rijndael256_round_minad` | Rijndael-256 full round (min-AD, AD=3) | `{AND, XOR, XNOR}` (0 NOT) | **1,120** | **3** | 5,408 | 33 | 10,000 rnd |
| `faest_rijndael192_keyexp` | Rijndael-192 12-round key expansion (48 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **1,344** | **48** | 8,640 | 336 | KAT + 2,049 rnd |
| `faest_rijndael256_keyexp` | Rijndael-256 14-round key expansion (112 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **3,136** | **112** | 18,368 | 728 | KAT + 2,049 rnd |
| `faest_em192_owf` | Complete FAEST-EM-192 OWF $E_K(x) \oplus x$ (336 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **9,408** | **48** | 55,152 | 338 | Rijndael KAT + 2,048 rnd |
| `faest_em256_owf` | Complete FAEST-EM-256 OWF $E_K(x) \oplus x$ (560 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **15,680** | **112** | 90,752 | 730 | Rijndael KAT + 2,048 rnd |

### 4. FIPS 205 SLH-DSA (WOTS+ Checksum) & SPHINCS+ Round-3 (Haraka-256 / Haraka-512 v2)

| Circuit | Function (`FIPS 205` Alg. 7 [4] / `kste/haraka` [5]) | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `slhdsa_wots_sum_128` | SLH-DSA-128 WOTS+ $\sum_{i=0}^{31} m_i$ (9b out) | Pure `{AND, XOR}` | **124** | **8** | 724 | 30 | Corners + 10,000 rnd |
| `slhdsa_wots_csum_128` | SLH-DSA-128 WOTS+ $\sum_{i=0}^{31} (15-m_i)$ (9b out) | `{AND, XOR, XNOR}` (0 NOT) | **124** | **8** | 724 | 30 | Corners + 10,000 rnd |
| `slhdsa_wots_sum_192` | SLH-DSA-192 WOTS+ $\sum_{i=0}^{47} m_i$ (10b out) | Pure `{AND, XOR}` | **188** | **9** | 1,104 | 31 | Corners + 10,000 rnd |
| `slhdsa_wots_csum_192` | SLH-DSA-192 WOTS+ $\sum_{i=0}^{47} (15-m_i)$ (10b out) | `{AND, XOR, XNOR}` (0 NOT) | **188** | **9** | 1,104 | 31 | Corners + 10,000 rnd |
| `slhdsa_wots_sum_256` | SLH-DSA-256 WOTS+ $\sum_{i=0}^{63} m_i$ (10b out) | Pure `{AND, XOR}` | **252** | **9** | 1,488 | 35 | Corners + 10,000 rnd |
| `slhdsa_wots_csum_256` | SLH-DSA-256 WOTS+ $\sum_{i=0}^{63} (15-m_i)$ (10b out) | `{AND, XOR, XNOR}` (0 NOT) | **252** | **9** | 1,488 | 35 | Corners + 10,000 rnd |
| `haraka256_round0` | Haraka-256 v2 round 0 (2 AES layers $\times$ 2 blk + `mix256`) | `{AND, XOR, XNOR}` (0 NOT) | **1,792** | **8** | 9,874 | 54 | KAT in + 2,049 rnd |
| `haraka256_full` | Haraka-256 v2 full 5-round DM hash (320 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **8,960** | **40** | 49,694 | 271 | Official KAT + 2,049 rnd |
| `haraka512_full` | Haraka-512 v2 full 5-round DM hash (pruned 608 S-boxes) | `{AND, XOR, XNOR}` (0 NOT) | **17,024** | **40** | 93,821 | 271 | Official KAT + 2,049 rnd |

---

## Independent Verification

Run the zero-dependency Python 3 verifier and checksum audit:

```bash
sha256sum -c SHA256SUMS
python3 verify_pqc_r2_circuits.py
```

The verifier checks strict 2-input syntax (`0 NOT`, `0` dead gates, `0` unused inputs, valid topological order, exact `circuits/index.json` & filename metric agreement), exhaustively evaluates all $\mathbb{Z}_7$, $\mathbb{F}_{127}$, and $\mathbb{F}_{509}$ arithmetic/inversion/exponentiation circuits (up to $509^2 = 259,081$ input pairs), checks official FAEST Rijndael-192/256 and Kölbl et al. Haraka-256/512 v2 test vectors plus random/boundary test suites, and runs a fail-closed last-gate mutation control on every circuit.

---

## References

1. M. Baldi, A. Barenghi, S. Bitzer, P. Karl, F. Manganiello, A. Pavoni, G. Pelosi, P. Santini, J. Schupp, F. Slaughter, A. Wachter-Zeh, and V. Weger, *CROSS — Codes and Restricted Objects Signature Scheme*, NIST PQC Additional Signatures Round 2, reference implementation `CROSS-signature/CROSS-implementation` v2.2 (`fp_arith.h`, `restr_arith.h`).
2. J.-F. Biasse, G. Micheli, E. Persichetti, P. Santini, et al., *LESS — Linear Equivalence Signature Scheme*, NIST PQC Additional Signatures Round 2, reference implementation `less-sig/LESS` (`fq_arith.h`).
3. C. Baum, L. Braun, C. Delpech de Saint Guilhem, M. Klooß, E. Orsini, L. Roy, and P. Scholl, *FAEST v2 Algorithm Specifications*, NIST PQC Additional Signatures Round 2, reference implementation `faest-sign/faest-ref` (`aes.c`, `owf.c`, `tests/aes.cpp`).
4. National Institute of Standards and Technology (NIST), *Stateless Hash-Based Digital Signature Standard (SLH-DSA)*, FIPS PUB 205, August 2024 (Algorithm 7, WOTS+).
5. S. Kölbl, M. M. Lauridsen, F. Mendel, and C. Rechberger, *Haraka v2 — Efficient Short-Input Hashing for Post-Quantum Applications*, IACR Trans. Symmetric Cryptology 2016(2), 1–29 (`eprint.iacr.org/2016/098`; reference code `kste/haraka`).
6. NIST Circuit Complexity Project, `usnistgov/Circuits` (`data/slp/aes/aes-sbox/aes-sbox-a28-ad4-g132-gd22-xx104-40.circ.txt`, `aes-sbox-a35-ad3-g139-gd27-xx104-38.circ.txt`, `data/slp/aes/aes-mixcols/aes-mixcols-xor88-depth5.circ.txt`, accessed 2026-12-14).
7. J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049, pp. 178–189.
8. J. Boyar and R. Peralta, *A Small Depth-16 Circuit for the AES S-Box*, IFIP SEC 2012, IFIP AICT 376, pp. 287–298.
9. J. Jean, *88-XOR Implementation of the AES MixColumns Matrix*, IACR ePrint Archive 2026/1481 (`https://eprint.iacr.org/2026/1481`).
10. M. Czuprynko et al., *Power side-channel leakage distinguishers on LESSv2.0*, IACR ePrint Archive 2026/1601 (SAC 2026).
11. K. K. Mengwi, P. Mondal, A. E. Tchahou Tchendjeu, E. Fouotsa, and S. Kundu, *Masked CROSS: Masking the CROSS Digital Signature Scheme at Arbitrary Order*, IACR ePrint Archive 2026/2278 (`https://eprint.iacr.org/2026/2278`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T01:39:37Z`
- **Strongest Prior Published Record Checked:** No directly comparable gate-level netlist exists for any of the five primitive suites. The closest prior work is as follows. Mengwi et al. (ePrint 2026/2278) mask CROSS R-SDP(G) at arbitrary order using table-lookup/ISW gadgets but publish no Boolean netlist; README cites it. The AES S-box and MixColumns cores come from NIST usnistgov/Circuits (Boyar–Peralta 28A/AD4 and 35A/AD3; Jean 88-XOR, ePrint 2026/1481), and README credits these and makes no claim on them. The Haraka v2 paper (ToSC 2016) gives active-S-box counts only. FAEST spec v2 describes the EM witness structure but gives no AND-level netlist. This is a first-published, greenfield contribution with the relevant prior non-netlist work cited.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/2278 (Mengwi et al., Masked CROSS: masks the gadgets, including RESTR_TO_VAL, but publishes no Boolean netlist; cited in README as [11])
  - https://eprint.iacr.org/2026/1481 (Jean, 88-XOR AES MixColumns; exists and is cited as [9])
  - https://eprint.iacr.org/2026/1601 (Czuprynko et al., LESS power side-channel; exists and is cited as [10])
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST circuit list: AES S-box and MixColumns cores only, nothing for CROSS/LESS/FAEST-EM/Haraka/WOTS+)
  - https://eprint.iacr.org/2026/1422 (Seo, LESS v2.0 on Cortex-M4 with SWAR F127 arithmetic; software, not a gate-level circuit)
  - https://eprint.iacr.org/2024/1777 (Norga et al., masked Gaussian elimination for UOV/MAYO; not LESS, no F127 netlist)
  - https://faest.info/faest-spec-v2.0.pdf and https://faest.info/components.html (FAEST-EM structure; no published AND-level netlist)
  - https://www.iacr.org/workshops/fse2017/slides/05-01.pdf and https://typeset.io/pdf/haraka-v2-efficient-short-input-hashing-for-post-quantum-adij4h3nqw.pdf (Haraka v2: gives active S-box counts only, no Boolean netlist)
<!-- VERIFYHASH_PRIOR_ART_END -->
