# Pure-{AND, XOR} Masked Modular Addition Circuits for NIST FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25173439.svg)](https://doi.org/10.5281/zenodo.25173439)

Explicit, independently verifiable, **0-NOT, 0-XNOR, 0-dead-gate** Boolean straight-line programs (`.slp`) over the pure `{AND, XOR}` basis for prime-modulus addition in NIST post-quantum standards:

- **NIST FIPS 203 (ML-KEM):** $(a + b) \bmod 3329$ for $a, b \in \{0, \dots, 3328\}$ ($24$ input wires $\to 12$ output wires).
- **NIST FIPS 204 (ML-DSA):** $(a + b) \bmod 8380417$ for $a, b \in \{0, \dots, 8380416\}$ ($46$ input wires $\to 23$ output wires).

These Boolean modular addition circuits implement **canonical-input / canonical-output** modular addition $(a, b) \in [0, q-1]^2 \mapsto (a + b) \bmod q \in [0, q-1]$ as share-count-independent core gadgets (`SecAddModp`) for higher-order side-channel masking (bitsliced software masking, DOM/HPC/PINI hardware masking, standalone modular addition and A2B/B2A conversion gadgets), multi-party computation (MPC), and fully homomorphic encryption (FHE).

> **Scope Note (Canonical vs. Pre-Offset Chained Addition):** All `AND`-count comparisons below apply strictly to the **canonical-input / canonical-output** function $(a, b) \in [0, q-1]^2 \mapsto (a + b) \bmod q \in [0, q-1]$. In chained A2B/B2A conversion trees where one operand is pre-offset in a shifted representation ($y' = y + 2^w - q$), the 2-adder construction of Fritzmann et al. (TCHES 2022) and Norga et al. (`X2X`, ePrint 2024/114, Algorithms 1–2) eliminates the third adder and requires $2k - 1$ `AND` gates in ripple-carry form ($23$ `AND` / `AD = 23` for $q = 3329$; $45$ `AND` / `AD = 45` for $q = 8380417$). For canonical $[0, q-1]$ inputs without a pre-offset operand, standard `SecAddModp` (as noted in `X2X` and implemented in `pqm4_masked`) uses three adders ($3k - 2$ `AND` gates).

## Key Verified Results

All counts below are computed programmatically from [`circuits/index.json`](circuits/index.json) and verified by [`verify_pqc_modadd.py`](verify_pqc_modadd.py). Global optimality across all possible Boolean circuits is not claimed; labels below refer to the best circuit in this release for canonical-input modular addition.

- **ML-KEM (`AddMod3329`, $q = 3329$, canonical inputs $[0, 3328]^2$):**
  - **Lowest-AND (this release):** **`27` AND**, `80` XOR, `0` NOT, **`107` total gates** (`-7` AND / `-20.6%` and `-40` total gates vs. Bronchain & Cassiers TCHES 2022 `34` AND, `19` NOT, `147` total).
  - **Strict All-Metric Dominance:** **`33` AND**, `89` XOR, `0` NOT, **`122` total**, **`AD = 20`**, **`GD = 51`** — strictly improving upon Bronchain & Cassiers TCHES 2022 (`34` AND, `94` XOR, `19` NOT, `147` total, `AD = 23`, `GD = 52`) on every metric simultaneously.
  - **Lowest-AND-Depth (this release):** **`AD = 6`** (`85` AND, `0` NOT, `GD = 18`) — **`3.83x`** shallower multiplicative depth than TCHES 2022 (`AD = 23`).
  - **Verification:** **100% exhaustive** over all $3329^2 = 11{,}082{,}241$ input pairs in $\mathbb{Z}_{3329}^2$ for every ML-KEM circuit.

- **ML-DSA (`AddMod8380417`, $q = 8380417$, canonical inputs $[0, 8380416]^2$):**
  - **Lowest-AND (this release):** **`55` AND**, `140` XOR, `0` NOT, **`195` total gates**, **`AD = 45`**, **`GD = 105`** (`-12` AND / `-17.9%` and `-88` total gates at equal `AD = 45` vs. Azouaoui et al. TCHES 2023 `67` AND, `27` NOT, `283` total, `AD = 45`, `GD = 110`).
  - **Strict All-Metric Dominance:** **`63` AND**, `152` XOR, `0` NOT, **`215` total**, **`AD = 35`**, **`GD = 89`** (`-4` AND, `-10` AD, `-68` total vs. TCHES 2023).
  - **Lowest-AND-Depth (this release):** **`AD = 7`** (`203` AND, `0` NOT, `GD = 21`) — **`6.43x`** shallower multiplicative depth than TCHES 2023 (`AD = 45`).

## Comparison Against Live Published Benchmarks

### 1. NIST FIPS 203 — ML-KEM `AddMod3329` ($q = 3329 = 13 \cdot 2^8 + 1$)

| Circuit / Source | Profile | Basis | AND | XOR | NOT | Total | AD | GD | Delta vs Baseline |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Bronchain & Cassiers (TCHES 2022, `pqm4_masked`) | Published baseline | `{AND, XOR, NOT}` | 34 | 94 | 19 | 147 | 23 | 52 | Baseline |
| [`mlkem_addmod3329_a27_ad25_g107_gd60`](circuits/mlkem_addmod3329_a27_ad25_g107_gd60.slp) | min-AND | `{AND, XOR}` | **27** | 80 | 0 | 107 | **25** | 60 | **-7 AND (-20.6%), -40 total, 0 NOT** |
| [`mlkem_addmod3329_a33_ad20_g122_gd51`](circuits/mlkem_addmod3329_a33_ad20_g122_gd51.slp) | strict-dominance | `{AND, XOR}` | **33** | 89 | 0 | 122 | **20** | 51 | **-1 AND (-2.9%), -3 AD, -25 total, 0 NOT** |
| [`mlkem_addmod3329_a59_ad13_g149_gd28`](circuits/mlkem_addmod3329_a59_ad13_g149_gd28.slp) | balanced | `{AND, XOR}` | **59** | 90 | 0 | 149 | **13** | 28 | **1.77x shallower AD (-10), 0 NOT** |
| [`mlkem_addmod3329_a75_ad7_g215_gd20`](circuits/mlkem_addmod3329_a75_ad7_g215_gd20.slp) | low-depth | `{AND, XOR}` | **75** | 140 | 0 | 215 | **7** | 20 | **3.29x shallower AD (-16), 0 NOT** |
| [`mlkem_addmod3329_a85_ad6_g234_gd18`](circuits/mlkem_addmod3329_a85_ad6_g234_gd18.slp) | min-depth | `{AND, XOR}` | **85** | 149 | 0 | 234 | **6** | 18 | **3.83x shallower AD (-17), 0 NOT** |

### 2. NIST FIPS 204 — ML-DSA `AddMod8380417` ($q = 8380417 = 1023 \cdot 2^{13} + 1$)

| Circuit / Source | Profile | Basis | AND | XOR | NOT | Total | AD | GD | Delta vs Baseline |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Azouaoui et al. (TCHES 2023, `pqm4_masked`) | Published baseline | `{AND, XOR, NOT}` | 67 | 189 | 27 | 283 | 45 | 110 | Baseline |
| [`mldsa_addmod8380417_a55_ad45_g195_gd105`](circuits/mldsa_addmod8380417_a55_ad45_g195_gd105.slp) | min-AND | `{AND, XOR}` | **55** | 140 | 0 | 195 | **45** | 105 | **-12 AND (-17.9%), equal AD, -88 total, 0 NOT** |
| [`mldsa_addmod8380417_a63_ad35_g215_gd89`](circuits/mldsa_addmod8380417_a63_ad35_g215_gd89.slp) | strict-dominance | `{AND, XOR}` | **63** | 152 | 0 | 215 | **35** | 89 | **-4 AND (-6.0%), -10 AD, -68 total, 0 NOT** |
| [`mldsa_addmod8380417_a139_ad12_g310_gd30`](circuits/mldsa_addmod8380417_a139_ad12_g310_gd30.slp) | balanced | `{AND, XOR}` | **139** | 171 | 0 | 310 | **12** | 30 | **3.75x shallower AD (-33), 0 NOT** |
| [`mldsa_addmod8380417_a175_ad8_g457_gd24`](circuits/mldsa_addmod8380417_a175_ad8_g457_gd24.slp) | low-depth | `{AND, XOR}` | **175** | 282 | 0 | 457 | **8** | 24 | **5.63x shallower AD (-37), 0 NOT** |
| [`mldsa_addmod8380417_a203_ad7_g504_gd21`](circuits/mldsa_addmod8380417_a203_ad7_g504_gd21.slp) | min-depth | `{AND, XOR}` | **203** | 301 | 0 | 504 | **7** | 21 | **6.43x shallower AD (-38), 0 NOT** |

> **Baseline Accounting Note:** Upstream counts are measured directly from the published bitsliced C implementations of `secadd_modp` in [`simple-crypto/pqm4_masked`](https://github.com/simple-crypto/pqm4_masked): `crypto_kem/kyber768/m4fspeed_masked/gadgets.c` (Bronchain & Cassiers, TCHES 2022) and `crypto_sign/dilithium3/m4f_masked/gadgets.c` (Azouaoui et al., TCHES 2023), which compose `secadd(k, k+1)` ($k$ `AND`), `secadd_constant(k+1, k+1, 2^{k+1} - q)` ($k - 1$ `AND` plus bitwise constant inversions `secxor_cst(..., 0xFFFFFFFF)`), and `secadd_constant_bmsk(k, k, q, sp[k])` ($k - 1$ `AND`), totaling $3k - 2$ `AND` gates ($34$ for $k = 12$; $67$ for $k = 23$) with `NOT` gates.

## Algebraic Structure

### 1. Zero-Input Polarity Invariance (`0 NOT`, `0 XNOR`)

Both target maps satisfy $f_q(0, 0) = 0$. Representing any wire $w$ as $w = \tilde{w} \oplus p_w$ with static constant parity $p_w = w(\mathbf{0}) \in \{0, 1\}$ eliminates all `NOT` and `XNOR` gates without increasing either `AND` count or `AND-depth`:

$$(\tilde{a} \oplus p_a) \land (\tilde{b} \oplus p_b) = (\tilde{a} \land \tilde{b}) \oplus (p_b \cdot \tilde{a}) \oplus (p_a \cdot \tilde{b}) \oplus (p_a \land p_b).$$

Because $f_q(\mathbf{0}) = \mathbf{0}$, every output wire satisfies $p_{y_i} = 0$ identically.

### 2. Sparse-Prime Fused Modular Reduction

Standard canonical-input `SecAddModp` performs three sequential full-width additions ($3k - 2$ `AND` gates; by contrast, when one operand is pre-offset in chained conversions, Fritzmann et al. TCHES 2022 and Norga et al. ePrint 2024/114 perform two additions totaling $2k - 1$ `AND` gates). Exploiting the sparse binary structure of both NIST primes eliminates the second full-width adder on canonical inputs and simplifies the conditional correction:

- **ML-KEM ($q = 3329 = 13 \cdot 2^8 + 1$):** Writing $s = a + b = 2^8 S_{\text{hi}} + S_{\text{lo}}$ with $S_{\text{hi}} \in [0, 26]$ and $S_{\text{lo}} \in [0, 255]$:
  1. Since $S_{\text{hi}} \le 26 < 28$, the events $s_{12} = 1$ and $s_{11} s_{10} = 1$ are mutually exclusive. Thus $g_{14} = [S_{\text{hi}} \ge 14] = s_{12} \oplus (s_{11} s_{10} s_9)$, $p_{13} = [S_{\text{hi}} = 13] = s_{11} s_{10} (1 \oplus s_9) s_8$, and $g_{13} = g_{14} \oplus p_{13}$ require only **3 `AND` gates** (matching the ANF degree lower bound $\deg(g_{13}) = 4 \implies \ge 3$).
  2. Propagating borrow $d_0 = g_{13}$, $d_{i+1} = d_i \land (1 \oplus s_i)$ for $i = 0, \dots, 7$ computes all lower borrows and $d_8 = g_{13} \cdot [S_{\text{lo}} = 0]$ in **8 `AND` gates**.
  3. A single correction $e = p_{13} d_8$ resolves the boundary case $(S_{\text{hi}} = 13, S_{\text{lo}} = 0)$ ($s = 3328 < 3329$): $y_i = s_i \oplus d_i \oplus e$ for $0 \le i \le 7$ (with $y_0 = s_0 \oplus m$ reusing $m = g_{13} \oplus e$).
  4. Since $-13 \equiv +3 \pmod{16}$ and $b_8 = d_8 \oplus e \le m$, the upper 4 bits satisfy $Y_{\text{hi}} = (s[11:8] + 2m + (g_{13} \oplus d_8)) \bmod 16$ with $c_{10} = c_9 \oplus s_9(g_{13} \oplus c_9)$, requiring only **3 `AND` gates**. Together with the 12-bit ripple adder, this yields $12 + 3 + 8 + 1 + 3 = 27$ `AND` gates (stage-wise tight over $\mathbb{F}_2$: the quotient rank of $(e, c_9, c_{10}, c_{11})$ modulo $(s_8, \dots, s_{12}, u, v, p_{13}, d_8)$ equals $4$).

- **ML-DSA ($q = 8380417 = 1023 \cdot 2^{13} + 1$):** Writing $s = a + b = 2^{13} S_{\text{hi}} + S_{\text{lo}}$ with $S_{\text{hi}} \in [0, 2046]$ and $S_{\text{lo}} \in [0, 8191]$:
  1. Since $S_{\text{hi}} \le 2046 < 2047$, $s_{23}$ and $p_{1023} = \bigwedge_{j=13}^{22} s_j$ are mutually exclusive. Thus $g_{1024} = s_{23}$ ($0$ `AND` gates), $p_{1023}$ takes **9 `AND` gates** (matching $\deg(p_{1023}) = 10 \implies \ge 9$), and $g_{1023} = s_{23} \oplus p_{1023}$.
  2. The 13-bit borrow chain $d_1, \dots, d_{13}$ takes **13 `AND` gates**, and $e = p_{1023} d_{13}$ takes **1 `AND` gate**, giving $y_i = s_i \oplus d_i \oplus e$ for $0 \le i \le 12$.
  3. Since $-1023 \equiv +1 \pmod{2^{10}}$, the upper 10 bits reduce to a single conditional increment $Y_{\text{hi}} = (s[22:13] + (g_{1023} \oplus d_{13})) \bmod 2^{10}$ requiring **9 `AND` gates**. Together with the 23-bit ripple adder, this yields $23 + 9 + 13 + 1 + 9 = 55$ `AND` gates.

### 3. Low-AND-Depth 3:2 CSA + Dual Parallel-Prefix Architecture

For $C = 2^k - q$ ($767 = \text{0x2FF}$ for ML-KEM; $8191 = \text{0x1FFF}$ for ML-DSA), the 3:2 carry-save reduction $(a, b, C) \mapsto (U, V)$ satisfies $U_i = p_i \oplus C_i$ and $V_{i+1} = g_i \oplus (C_i \cdot p_i)$ with $V_0 = 0$, reusing the bit-level generate/propagate signals $(p_i, g_i)$ of $a + b$ with **zero extra `AND` gates**. Evaluating $(a + b) \bmod 2^k$ and $(a + b + C) \bmod 2^k$ together with the overflow carry $m = [a + b \ge q]$ in parallel via depth-bounded prefix networks and selecting $y_i = s_i \oplus (m \land (s_i \oplus t_i))$ yields **`AD = 6`** for ML-KEM and **`AD = 7`** for ML-DSA.

## Wire Convention and File Format

Each `.slp` file in [`circuits/`](circuits/) is a plain-text straight-line program containing only `AND` and `XOR` two-input gates:

- **Inputs (LSB-first):** `a0..a{k-1}`, `b0..b{k-1}`, encoding $a = \sum_{i=0}^{k-1} a_i 2^i \in [0, q-1]$ and $b = \sum_{i=0}^{k-1} b_i 2^i \in [0, q-1]$. Non-canonical inputs ($a \ge q$ or $b \ge q$) are treated as don't-cares and are outside the specified domain.
- **Outputs (LSB-first):** `y0..y{k-1}`, encoding $y = \sum_{i=0}^{k-1} y_i 2^i = (a + b) \bmod q$.
- **Metadata:** [`circuits/index.json`](circuits/index.json) lists exact gate counts, `AND-depth`, `gate-depth`, and profiles for all 10 circuits.

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (takes `< 1 s` including 100% exhaustive ML-KEM verification over all $11{,}082{,}241$ pairs in $\mathbb{Z}_{3329}^2$):

```bash
python3 verify_pqc_modadd.py
```

Verify file integrity:

```bash
sha256sum -c SHA256SUMS
```

Every run checks:
1. Strict `{AND, XOR}` gate basis (`0 NOT`, `0 XNOR`, `0` constants), topological ordering, and `0` dead gates.
2. Exact programmatic agreement of every metric in [`circuits/index.json`](circuits/index.json).
3. Functional equivalence: **100% exhaustive** over all $3329^2 = 11{,}082{,}241$ pairs for all 5 ML-KEM circuits, plus structured algebraic boundary KATs and 4,096 deterministic pseudo-random pairs for all 5 ML-DSA circuits.
4. Fail-closed last-gate mutation control (`AND <-> XOR` substitution on the final gate must fail).

## References

1. National Institute of Standards and Technology (NIST), *Module-Lattice-Based Key-Encapsulation Mechanism Standard*, FIPS PUB 203, August 2024.
2. National Institute of Standards and Technology (NIST), *Module-Lattice-Based Digital Signature Standard*, FIPS PUB 204, August 2024.
3. O. Bronchain and G. Cassiers, *"Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit: with Application to Lattice-Based KEMs"*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), vol. 2022, no. 4, pp. 553–588, 2022. DOI: `10.46586/tches.v2022.i4.553-588`. Reference implementation: `https://github.com/simple-crypto/pqm4_masked` (`crypto_kem/kyber768/m4fspeed_masked/gadgets.c`).
4. M. Azouaoui, O. Bronchain, G. Cassiers, C. Hoffmann, Y. Kuzovkova, J. Renes, M. Schönauer, T. Schneider, F.-X. Standaert, and C. van Vredendaal, *"Leveling Dilithium against Leakage: Revisited Sensitivity Analysis and Improved Implementations"*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), vol. 2023, no. 4, pp. 58–79, 2023. DOI: `10.46586/tches.v2023.i4.58-79`. Reference implementation: `https://github.com/simple-crypto/pqm4_masked` (`crypto_sign/dilithium3/m4f_masked/gadgets.c`).
5. G. Barthe, S. Belaïd, T. Espitau, P.-A. Fouque, B. Grégoire, M. Rossi, and M. Tibouchi, *"Masking the GLP Lattice-Based Signature Scheme at Any Order"*, EUROCRYPT 2018, LNCS 10821, pp. 421–450, 2018.
6. T. Fritzmann, M. Van Beirendonck, D. Basu Roy, P. Karl, T. Schamberger, I. Verbauwhede, and G. Sigl, *"Masked Accelerators and Instruction Set Extensions for Post-Quantum Cryptography"*, IACR Transactions on Cryptographic Hardware and Embedded Systems (TCHES), vol. 2022, no. 1, pp. 414–460, 2022.
7. Q. Norga, J.-P. D'Anvers, S. Kundu, and I. Verbauwhede, *"X2X: Low-Randomness and High-Throughput A2B and B2A Conversions for $d+1$ Shares in Hardware"*, IACR Cryptology ePrint Archive, Paper 2024/114, 2024. `https://eprint.iacr.org/2024/114`.
8. M. Assael and P. Elbaz-Vincent, *"Provably Secure and Area-Efficient Modular Addition over Boolean Shares"*, IACR Communications in Cryptology (CiC), vol. 1, no. 2, 2024. `https://cic.iacr.org/p/1/2/9`.

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T02:08:35Z`
- **Strongest Prior Published Record Checked:** Strongest directly comparable prior result for canonical-input/canonical-output (a+b) mod q as an explicit Boolean circuit: the three-adder secadd_modp in simple-crypto/pqm4_masked (Bronchain & Cassiers, TCHES 2022(4) for q=3329; Azouaoui et al., TCHES 2023(4) for q=8380417), costing 3k-2 AND. My own gate-for-gate transcription of the upstream C source reproduces the README baseline exactly: q=3329: 34 AND, 94 XOR, 19 NOT, 147 total, AND-depth 23, gate-depth 52; q=8380417: 67 AND, 189 XOR, 27 NOT, 283 total, AND-depth 45, gate-depth 110. The 2k-1 AND two-adder construction (Fritzmann et al. TCHES 2022(1); Norga et al. X2X, ePrint 2024/114) computes a different function (one operand pre-offset in a shifted representation), is not directly comparable, and is disclosed in the README scope note. No published netlist or exact gate metric below 34 / 67 AND, or below AND-depth 23 / 45, was found for the canonical function.
- **Live External Sources Checked:**
  - https://github.com/simple-crypto/pqm4_masked (raw crypto_kem/kyber768/m4fspeed_masked/gadgets.c and crypto_sign/dilithium3/m4f_masked/gadgets.c downloaded; secadd / secadd_constant / secadd_constant_bmsk / secadd_modp read and transcribed gate-for-gate)
  - https://tches.iacr.org/index.php/TCHES/article/view/9831 (Bronchain & Cassiers, TCHES 2022(4), Bitslicing Arithmetic/Boolean Masking Conversions)
  - https://eprint.iacr.org/2024/114 (Norga et al., X2X — improved secure addition for prime moduli, pre-offset 2-adder form)
  - https://cic.iacr.org/p/1/2/9 (Assael & Elbaz-Vincent, CiC 1(2) 2024, Provably Secure and Area-Efficient Modular Addition over Boolean Shares)
  - https://cic.iacr.org/p/1/3/46 (Efficient Boolean-to-Arithmetic Mask Conversion in Hardware, CiC 2024)
  - https://eprint.iacr.org/2023/896 (A2B conversion for arbitrary modulus)
  - https://eprint.iacr.org/2018/693 (Boolean-masked modular addition in software, TCHES 2018)
  - https://eprint.iacr.org/2024/377
<!-- VERIFYHASH_PRIOR_ART_END -->
