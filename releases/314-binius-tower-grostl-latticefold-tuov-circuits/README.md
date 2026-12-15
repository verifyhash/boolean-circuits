# Low-AND and Low-Depth Boolean Circuits for Binius Binary Tower Fields, Grøstl-256, LatticeFold/Goldilocks, LaBRADOR, and TUOV

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25239075.svg)](https://doi.org/10.5281/zenodo.25239075)

Explicit zero-NOT straight-line Boolean circuits (`24` circuits: `5` pure `{XOR}`, `18` pure `{AND, XOR}`, and `1` `{AND, XOR, XNOR}`; `0` NOT gates, `0` dead gates, and `0` unused inputs throughout) covering four post-quantum and zero-knowledge cryptographic families:

- **Binius Binary Tower Fields $\mathcal{T}_3 \dots \mathcal{T}_7$ ($\mathbb{F}_{2^8} \dots \mathbb{F}_{2^{128}}$)** (Wiedemann [1]; Diamond & Posen, IACR ePrint 2023/1784 [2])
- **Grøstl-256 Hash Function** (Gauravaram et al., SHA-3 Round 3 Finalist [3]; Binius ZK hash benchmark [2])
- **LatticeFold / Goldilocks ($p = 2^{64} - 2^{32} + 1$) & LaBRADOR ($q = 2^{32} - 5$)** (Boneh & Chen [4]; Beullens & Seiler [5])
- **TUOV (Triangular Unbalanced Oil and Vinegar)** (Ding et al., NIST PQC Additional Digital Signatures [6])

Every circuit is stored in straight-line program (`.slp`) format under `circuits/` with exact programmatic metadata in `circuits/index.json` and independently verified by the zero-dependency script `verify_circuits.py`.

## Headline Results and Reference Comparisons

| Primitive / Metric | Reference Baseline | This Dataset | Comparison |
|---|---|---|---|
| **Binius $\mathcal{T}_3 = \mathbb{F}_{2^8}$ mult (`AD=1`)** | Recursive Karatsuba ($3^3$): `27` ANDs | **`24` ANDs, `AD=1`** (`153` gates) | **`-3` ANDs (`-11.1%` vs Karatsuba); matches $\mu_2(8) \le 24$ [7]** |
| **Binius $\mathcal{T}_4 = \mathbb{F}_{2^{16}}$ mult (`AD=1`)** | Recursive Karatsuba ($3^4$): `81` ANDs; $\mathbb{F}_{16}$-Lagrange ($7 \times 9$): `63` ANDs | **`60` ANDs, `AD=1`** (`676` gates) | **`-21` ANDs (`-25.9%` vs Karatsuba); `-3` vs $\mathbb{F}_{16}$-Lagrange; matches $\mu_2^{\mathrm{sym}}(16) \le 60$ [7]** |
| **Binius $\mathcal{T}_5 = \mathbb{F}_{2^{32}}$ mult (`AD=1`)** | Recursive Karatsuba ($3^5$): `243` ANDs | **`135` ANDs, `AD=1`** (`2788` gates) | **`-108` ANDs (`-44.4%` vs Karatsuba; `4.2188` ANDs/bit)** |
| **Binius $\mathcal{T}_6 = \mathbb{F}_{2^{64}}$ mult (`AD=1`)** | Recursive Karatsuba ($3^6$): `729` ANDs | **`300` ANDs, `AD=1`** (`10849` gates) | **`-429` ANDs (`-58.8%` vs Karatsuba; `4.6875` ANDs/bit)** |
| **Binius $\mathcal{T}_7 = \mathbb{F}_{2^{128}}$ mult (`AD=1`)** | Recursive Karatsuba ($3^7$): `2,187` ANDs | **`669` ANDs, `AD=1`** (`43630` gates) | **`-1,518` ANDs (`-69.4%` vs Karatsuba; `5.2266` ANDs/bit)** |
| **Binius $\mathcal{T}_3 \dots \mathcal{T}_7$ inversion** | Karatsuba tower descent ($32, 113, 356, 1085, 3272$ ANDs); Karatsuba Itoh–Tsujii ($24,057$ ANDs at $\mathcal{T}_7$) | **`32, 104, 284, 689, 1589` ANDs** (`AD=5, 7, 9, 11, 13`) | **`-51.4%` vs Karatsuba tower descent (`-93.4%` vs Karatsuba Itoh–Tsujii) at $\mathcal{T}_7$** |
| **Binius $\mathcal{T}_7$ squaring ($x \mapsto x^2$)** | Naive dense `128x128` matrix: `1,917` XORs; recursive Wiedemann formula: `769` XORs | **`591` XORs** (`GD=12`) | **`-178` XORs (`-23.1%`) vs recursive formula; `-69.2%` vs dense** |
| **Binius $\mathbb{F}_{2^8}^{\mathrm{AES}} \leftrightarrow \mathcal{T}_3$ iso** | Naive dense `8x8` matrices: `19` / `21` XORs | **`11` / `12` XORs** (`GD=3` / `4`) | **Explicit zero-AND field isomorphism pair (`-42.1%` / `-42.9%` vs dense)** |
| **Grøstl `MixBytes` column (`64x64`)** | Naive dense matrix: `1,112` XORs; spec byte-Horner [3]: `432` XORs | **`384` XORs** (`GD=10`); **`536` XORs** at exact $D_{\min}=5$ | **`-48` XORs (`-11.1%`) vs `432` spec byte-Horner (`-65.5%` vs dense); exact $D_{\min}=5$ witness** |
| **Grøstl-256 512-bit round core** | `64` Boyar–Peralta S-boxes (`2,048` ANDs) [8] + `8` spec `MixBytes` | **`2048` ANDs, `AD=5`** (`12800` gates, `0` NOT) | **Single zero-NOT round circuit serving both $P_{512}$ and $Q_{512}$ (verified against SHA-3 KATs)** |
| **Goldilocks mod-add ($p=2^{64}-2^{32}+1$)** | 2 × Bristol `adder64` + mux + OR [9]: `193` ANDs; sequential 2 × Sklansky + mux [9]: per-wire `AD=14` | **`190` ANDs** (`min-AND`) and **`AD=8`** (`815` ANDs, `low-AD`) | **`-3` ANDs (`min-AND`); CSA-parallel shifted Sklansky cuts `AD` `14 -> 8` (`-42.9%`)** |
| **Goldilocks 128→64 Solinas reducer** | Explicit zero-NOT pure `{AND, XOR}` modular reduction (no prior published pure-`{AND, XOR}` baseline located) | **`318` ANDs** (`1360` gates, `0` NOT, `0` XNOR) | **Exact full-range $x \bmod (2^{64}-2^{32}+1)$ via $2^{64} \equiv 2^{32}-1, 2^{96} \equiv -1$** |
| **LaBRADOR mod-add ($q=2^{32}-5$)** | 2 × Bristol `adder32` + mux + OR [9]: `97` ANDs; sequential 2 × Sklansky + mux [9]: per-wire `AD=12` | **`94` ANDs** (`min-AND`) and **`AD=7`** (`335` ANDs, `low-AD`) | **`-3` ANDs (`min-AND`); CSA-parallel shifted Sklansky cuts `AD` `12 -> 7` (`-41.7%`)** |
| **LaBRADOR 64→32 Solinas reducer** | Explicit zero-NOT pure `{AND, XOR}` modular reduction (no prior published pure-`{AND, XOR}` baseline located) | **`161` ANDs** (`647` gates, `0` NOT, `0` XNOR) | **Exact full-range $x \bmod (2^{32}-5)$ via 3:2 CSA + sparse $+5$ fold** |
| **TUOV $2 \times 2$ matrix inv ($\mathbb{F}_{16}, \mathbb{F}_{256}$)** | Schoolbook: `107` / `416` ANDs; Karatsuba over $\mathbb{F}_{256}$: `194` ANDs | **`59` ANDs (`AD=5`)** and **`176` ANDs (`AD=7`)** | **`-18` ANDs (`-9.3%`) vs Karatsuba (`-57.7%` vs schoolbook) on $\mathbb{F}_{256}$; singular $\mapsto 0$** |

## Algebraic Structure of the Circuits

1. **Binius Wiedemann Binary Tower $\mathcal{T}_0 \subset \mathcal{T}_1 \subset \dots \subset \mathcal{T}_7$ [1, 2]:**
   The tower is defined by $\mathcal{T}_0 = \mathbb{F}_2$, $\mathcal{T}_1 = \mathcal{T}_0[X_0]/(X_0^2 + X_0 + 1)$, and $\mathcal{T}_{k+1} = \mathcal{T}_k[X_k]/(X_k^2 + X_{k-1} X_k + 1)$ for $k \ge 1$, with elements packed in the canonical multilinear monomial basis $\prod_{j \in S} X_j$.
   - **AD=1 CRT Bilinear Multipliers:** Conjugating each tower level $\mathcal{T}_k$ by an explicit $\mathbb{F}_2$-linear field isomorphism $\Phi_k: \mathcal{T}_k \xrightarrow{\sim} \mathbb{F}_q[u]/(F_k(u))$ collapses multiplication to a symmetric rank-$R$ bilinear tensor $A \cdot B = D((EA) \odot (EB))$ at `AD=1` via the Chinese Remainder Theorem with multiplicities [7]:
     - $\mathcal{T}_3 = \mathbb{F}_{2^8}$ ($q=4, m=4$, deg $7$): $5$ points of $\mathbb{P}^1(\mathbb{F}_4)$ ($5 \times 3 = 15$) + $1$ irreducible quadratic over $\mathbb{F}_4$ ($9$) $= 24$ ANDs.
     - $\mathcal{T}_4 = \mathbb{F}_{2^{16}}$ ($q=4, m=8$, deg $15$): $5$ points of $\mathbb{P}^1(\mathbb{F}_4)$ ($15$) + $5$ irreducible quadratics over $\mathbb{F}_4$ ($5 \times 9 = 45$) $= 60$ ANDs.
     - $\mathcal{T}_5 = \mathbb{F}_{2^{32}}$ ($q=16, m=8$, deg $15$): $15$ points of $\mathbb{P}^1(\mathbb{F}_{16})$ ($15 \times 9$) $= 135$ ANDs.
     - $\mathcal{T}_6 = \mathbb{F}_{2^{64}}$ ($q=4, m=32$, deg $63$): $4$ linear places ($12$) + $u^2$ ($9$) + $6$ irreducible quadratics ($54$) + $15$ irreducible cubics ($15 \times 15 = 225$) $= 300$ ANDs.
     - $\mathcal{T}_7 = \mathbb{F}_{2^{128}}$ ($q=4, m=64$, deg $127$): $3$ linear places ($9$) + $u^2, (u+1)^2$ ($18$) + $6$ irreducible quadratics ($54$) + $20$ irreducible cubics ($300$) + $12$ irreducible quartics ($12 \times 24 = 288$) $= 669$ ANDs.
   - **Tower-Norm Descent Inverters:** For $z = a + b X_{k-1} \in \mathcal{T}_k$, the relative norm $N(z) = (a + b)^2 + X_{k-2} a b \in \mathcal{T}_{k-1}$ costs one $\mathcal{T}_{k-1}$ multiplication, and $z^{-1} = (a + b X_{k-2}) N(z)^{-1} + (b N(z)^{-1}) X_{k-1}$ shares the linear evaluation $E_{k-1}(N(z)^{-1})$ across both lift multiplications. Terminating the descent at a `5`-AND, `AD=3` normal-basis $\mathcal{T}_2 = \mathbb{F}_{2^4}$ inverter yields $I(\mathcal{T}_k) = 3 M(\mathcal{T}_{k-1}) + I(\mathcal{T}_{k-1})$ giving `32, 104, 284, 689, 1589` ANDs at `AD = 5, 7, 9, 11, 13`, mapping $0 \mapsto 0$ identically in pure `{AND, XOR}`.
2. **Grøstl-256 `MixBytes` and Full 512-bit Round [3]:**
   For the $8 \times 8$ circulant MDS matrix $B = \mathrm{circ}(02, 02, 03, 04, 05, 03, 05, 07)$ over $\mathbb{F}_2[x]/(x^8+x^4+x^3+x+1)$, decomposing $B(Z) = s_0(Z) + 2 s_1(Z) + 4 s_2(Z)$ reveals the exact shift identity $s_1[i] \equiv s_0[i+3 \bmod 8]$, giving the Horner form $y_i = s_0[i] \oplus 2(s_0[i+3] \oplus 2 s_2[i])$. Computing the 16-byte vector $(s_0, s_2)$ in `26` byte-XORs (`208` bit-XORs) plus `176` bit-XORs for the two `xtime` combines yields `384` XORs (`grostl_mixbytes_col_minxor.slp`). Associating bit 4 of $4 s_2[i]$ with $p_i = a_{i+2} \oplus 2 a_{i+5}$ yields an exact $D_{\min} = \lceil \log_2 25 \rceil = 5$ depth circuit (`536` XORs, `grostl_mixbytes_col_d5.slp`). Because `SubBytes` commutes with `ShiftBytes`, the single 512-bit circuit `grostl256_round_512.slp` (`MixBytes o SubBytes`, `2,048` ANDs at `AD=5`, `0` NOT) evaluates both $P_{512}$ and $Q_{512}$ rounds.
3. **LatticeFold / Goldilocks ($p = 2^{64} - 2^{32} + 1$) & LaBRADOR ($q = 2^{32} - 5$) [4, 5]:**
   - **CSA-Parallel Shifted-Sklansky Modular Adders:** Since $a + b \ge p \iff a + b + (2^{32} - 1) \ge 2^{64}$ (and $a + b \ge q \iff a + b + 5 \ge 2^{32}$), both $s = a + b$ and $t = a + b + (-p \bmod 2^w)$ are evaluated in parallel. Compressing $(a, b, -p \bmod 2^w)$ via a 3:2 Carry-Save Adder produces a carry vector with LSB `0`, reducing the second adder to width $w - 1 = 2^L - 1$ (`63` and `31` bits) so shifted Sklansky prefix trees deliver both $t$ and the exact overflow bit `ovf` at `AD = 7` (64-bit) / `AD = 6` (32-bit), achieving total `AD = 8` (`goldilocks_add_lowad.slp`) and `AD = 7` (`labrador_q32m5_add_lowad.slp`) in pure `{AND, XOR}`.
   - **Solinas Reducers:** `goldilocks_reduce128.slp` uses $2^{64} \equiv 2^{32} - 1$ and $2^{96} \equiv -1 \pmod{p}$ to reduce arbitrary 128-bit inputs in `318` ANDs; `labrador_q32m5_reduce64.slp` compresses $x_{\mathrm{lo}} + x_{\mathrm{hi}} + 4 x_{\mathrm{hi}}$ via a 3:2 CSA and folds the 3-bit overflow with $+5$ in `161` ANDs.
4. **TUOV $2 \times 2$ Block Matrix Inversion [6]:**
   Using $M^{-1} = (\det M)^{-1} \begin{pmatrix} d & b \\ c & a \end{pmatrix}$ over characteristic 2, computing $\det M = ad + bc$ (`2` mults), inverting $\det M$ (`5` ANDs in $\mathbb{F}_{16}$, `32` ANDs in $\mathbb{F}_{256}$), and sharing the linear evaluation $E((\det M)^{-1})$ across all four output products yields `59` ANDs (`AD=5`) over $\mathbb{F}_{16}$ and `176` ANDs (`AD=7`) over $\mathbb{F}_{256}$ in pure `{AND, XOR}`, mapping singular matrices identically to `0`.

## Complete Circuit Inventory (`24` Circuits)

| File | Family | Function | I/O | AND | XOR | XNOR | Total | AD | GD | Basis |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `binius_t3_gf256_mul.slp` | Binius Tower | Wiedemann binary tower GF(2^8) = T_3 multiplication | 16→8 | 24 | 129 | 0 | 153 | 1 | 11 | {AND, XOR} |
| `binius_t4_gf65536_mul.slp` | Binius Tower | Wiedemann binary tower GF(2^16) = T_4 multiplication | 32→16 | 60 | 616 | 0 | 676 | 1 | 14 | {AND, XOR} |
| `binius_t5_gf2p32_mul.slp` | Binius Tower | Wiedemann binary tower GF(2^32) = T_5 multiplication | 64→32 | 135 | 2653 | 0 | 2788 | 1 | 19 | {AND, XOR} |
| `binius_t6_gf2p64_mul.slp` | Binius Tower | Wiedemann binary tower GF(2^64) = T_6 multiplication | 128→64 | 300 | 10549 | 0 | 10849 | 1 | 25 | {AND, XOR} |
| `binius_t7_gf2p128_mul.slp` | Binius Tower | Wiedemann binary tower GF(2^128) = T_7 multiplication | 256→128 | 669 | 42961 | 0 | 43630 | 1 | 27 | {AND, XOR} |
| `binius_t3_gf256_inv.slp` | Binius Tower | Wiedemann binary tower GF(2^8) = T_3 inversion (0->0) | 8→8 | 32 | 95 | 0 | 127 | 5 | 20 | {AND, XOR} |
| `binius_t4_gf65536_inv.slp` | Binius Tower | Wiedemann binary tower GF(2^16) = T_4 inversion (0->0) | 16→16 | 104 | 455 | 0 | 559 | 7 | 45 | {AND, XOR} |
| `binius_t5_gf2p32_inv.slp` | Binius Tower | Wiedemann binary tower GF(2^32) = T_5 inversion (0->0) | 32→32 | 284 | 2030 | 0 | 2314 | 9 | 76 | {AND, XOR} |
| `binius_t6_gf2p64_inv.slp` | Binius Tower | Wiedemann binary tower GF(2^64) = T_6 inversion (0->0) | 64→64 | 689 | 8531 | 0 | 9220 | 11 | 117 | {AND, XOR} |
| `binius_t7_gf2p128_inv.slp` | Binius Tower | Wiedemann binary tower GF(2^128) = T_7 inversion (0->0) | 128→128 | 1589 | 33917 | 0 | 35506 | 13 | 167 | {AND, XOR} |
| `binius_aes_to_t3_iso.slp` | Binius Tower | Field isomorphism GF(2^8)_AES -> Binius T_3 | 8→8 | 0 | 11 | 0 | 11 | 0 | 3 | {XOR} |
| `binius_t3_to_aes_iso.slp` | Binius Tower | Field isomorphism Binius T_3 -> GF(2^8)_AES | 8→8 | 0 | 12 | 0 | 12 | 0 | 4 | {XOR} |
| `binius_t7_square.slp` | Binius Tower | Wiedemann tower T_7 = GF(2^128) Frobenius squaring x -> x^2 | 128→128 | 0 | 591 | 0 | 591 | 0 | 12 | {XOR} |
| `grostl_mixbytes_col_minxor.slp` | Grøstl-256 | Grøstl MixBytes 8x8 circulant MDS column circ(2,2,3,4,5,3,5,7) (min-XOR) | 64→64 | 0 | 384 | 0 | 384 | 0 | 10 | {XOR} |
| `grostl_mixbytes_col_d5.slp` | Grøstl-256 | Grøstl MixBytes 8x8 circulant MDS column at exact D_min = 5 | 64→64 | 0 | 536 | 0 | 536 | 0 | 5 | {XOR} |
| `grostl256_round_512.slp` | Grøstl-256 | Full 512-bit Grøstl-256 round core MixBytes o SubBytes (serves both P_512 and Q_512) | 512→512 | 2048 | 10496 | 256 | 12800 | 5 | 36 | {AND, XOR, XNOR} |
| `goldilocks_add_minand.slp` | LatticeFold / Goldilocks | Goldilocks modular addition (a+b) mod (2^64-2^32+1) (min-AND) | 128→64 | 190 | 569 | 0 | 759 | 65 | 194 | {AND, XOR} |
| `goldilocks_add_lowad.slp` | LatticeFold / Goldilocks | Goldilocks modular addition (a+b) mod (2^64-2^32+1) (CSA-parallel low-AD) | 128→64 | 815 | 1033 | 0 | 1848 | 8 | 23 | {AND, XOR} |
| `goldilocks_reduce128.slp` | LatticeFold / Goldilocks | Goldilocks 128-to-64 Solinas reduction x mod (2^64-2^32+1) | 128→64 | 318 | 1042 | 0 | 1360 | 165 | 483 | {AND, XOR} |
| `labrador_q32m5_add_minand.slp` | LaBRADOR | LaBRADOR modular addition (a+b) mod (2^32-5) (min-AND) | 64→32 | 94 | 253 | 0 | 347 | 33 | 98 | {AND, XOR} |
| `labrador_q32m5_add_lowad.slp` | LaBRADOR | LaBRADOR modular addition (a+b) mod (2^32-5) (CSA-parallel low-AD) | 64→32 | 335 | 352 | 0 | 687 | 7 | 17 | {AND, XOR} |
| `labrador_q32m5_reduce64.slp` | LaBRADOR | LaBRADOR 64-to-32 Solinas reduction x mod (2^32-5) | 64→32 | 161 | 486 | 0 | 647 | 65 | 193 | {AND, XOR} |
| `tuov_gf16_mat2x2_inv.slp` | TUOV | TUOV 2x2 matrix inversion over GF(16) = F_2[x]/(x^4+x+1) (singular->0) | 16→16 | 59 | 131 | 0 | 190 | 5 | 21 | {AND, XOR} |
| `tuov_gf256_mat2x2_inv.slp` | TUOV | TUOV 2x2 matrix inversion over GF(256) = F_2[x]/(x^8+x^4+x^3+x+1) (singular->0) | 32→32 | 176 | 642 | 0 | 818 | 7 | 43 | {AND, XOR} |

## Verification

```bash
python3 verify_circuits.py
```

The standalone zero-dependency verifier `verify_circuits.py` checks every file in `circuits/` against `circuits/index.json`:

1. **Structural Integrity:** DAG acyclicity, `0` NOT gates, `0` dead gates, `0` unused inputs, and exact match of `inputs`, `outputs`, `gates`, `and`, `xor`, `xnor`, `not`, `ad`, `gd`, `basis`, and `sha256` against `circuits/index.json`.
2. **Exhaustive & Algebraic Verification:** Exhaustive `256/256` verification of `binius_t3_gf256_inv`, `binius_aes_to_t3_iso`, and `binius_t3_to_aes_iso` (including $\mathbb{F}_2$-linearity, field-homomorphism, and mutual-inverse checks); full standard-basis verification (`128/128` for `binius_t7_square`, `64/64` for `grostl_mixbytes_col_*`) plus `>= 256` random and boundary vectors per circuit; `>= 512` boundary and random vectors on modular adders, Solinas reducers, and TUOV block inversions (including singular matrices).
3. **Official SHA-3 Grøstl-256 KATs:** Executes full 10-round $P_{512}$ and $Q_{512}$ permutations directly through `grostl256_round_512.slp` and asserts exact match against the official SHA-3 digests for `""` (`1a52d11d550039be16107f9c58db9ebcc417f16f736adb2502567119f0083467`) and `"abc"` (`f3c1bb19c048801326a7efbcf16e3d7887446249829c379e1840d1a3a1e7d4d2`).
4. **Fail-Closed Mutation Controls:** For every one of the `24` circuits, flipping the final gate operator is verified to trigger a functional mismatch.

## References

1. D. Wiedemann, "An Iterated Quadratic Extension of GF(2)", *The Fibonacci Quarterly* 26(4) (1988), 290–295.
2. B. E. Diamond and J. Posen, "Succinct Arguments over Towers of Binary Fields", *Advances in Cryptology — EUROCRYPT 2025* (IACR ePrint 2023/1784), https://eprint.iacr.org/2023/1784.
3. P. Gauravaram, L. R. Knudsen, K. Matusiewicz, F. Mendel, C. Rechberger, M. Schläffer, and S. S. Thomsen, "Grøstl — a SHA-3 candidate", NIST SHA-3 Round 3 Submission (2011), https://www.groestl.info/.
4. D. Boneh and B. Chen, "LatticeFold: A Lattice-based Folding Scheme and its Applications to Succinct Proof Systems", *TCC 2024* (IACR ePrint 2024/257), https://eprint.iacr.org/2024/257.
5. W. Beullens and G. Seiler, "LaBRADOR: Compact Proofs for R1CS from Module-SIS", *Advances in Cryptology — CRYPTO 2023*, LNCS 14085, pp. 518–548 (IACR ePrint 2022/1341), https://eprint.iacr.org/2022/1341.
6. J. Ding, B. Gong, H. Guo, X. He, Y. Jin, Y. Pan, D. Schmidt, C. Tao, D. Xie, B.-Y. Yang, and Z. Zhao, "TUOV: Triangular Unbalanced Oil and Vinegar", NIST Post-Quantum Cryptography Additional Digital Signatures Round 1 Submission (2023), https://csrc.nist.gov/projects/pqc-dig-sig.
7. M. Cenk and F. Özbudak, "On multiplication in finite fields", *Journal of Complexity* 26(2) (2010), 172–186; S. Ballet, J. Pieltant, M. Rambaud, H. Randriambololona, R. Rolland, and J. Chaumine, "On the Tensor Rank of Multiplication in Finite Extensions of Finite Fields and Related Issues in Algebraic Geometry", *Russian Mathematical Surveys* 76(1) (2021), 29–94.
8. J. Boyar and R. Peralta, "A New Combinational Logic Minimization Technique with Applications to Cryptology", *SEA 2010*, LNCS 6049, pp. 178–189 (IACR ePrint 2009/191), https://eprint.iacr.org/2009/191.
9. J. Sklansky, "Conditional-Sum Addition Logic", *IRE Transactions on Electronic Computers* EC-9(2) (1960), 226–231; University of Bristol, "Circuits of Basic Functions Suitable for MPC and FHE" (Bristol Fashion `adder32` / `adder64`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T12:55:18Z`
- **Strongest Prior Published Record Checked:** For Binius/Wiedemann binary-tower multiplication the strongest directly comparable published figure is 2,187 AND gates for F_{2^128} (recursive Karatsuba down the tower, 3 base products per level), stated in "Toward Efficient Post-Quantum Bitcoin Bridges", IACR ePrint 2026/2877 (https://eprint.iacr.org/2026/2877.pdf); the best non-peer-reviewed public report is 837 ANDs via a polynomial-basis alternative (GOATNetwork/bitcoin-stark-verifier issue #22, https://github.com/GOATNetwork/bitcoin-stark-verifier/issues/22). This bundle's T_7 multiplier is 669 ANDs at AD=1, strictly better than both. For F_{2^8} and F_{2^16} the relevant prior art is the bilinear-complexity bound literature (Cenk & Özbudak, J. Complexity 26(2) 2010, and Ballet et al., Russ. Math. Surveys 76(1) 2021 — README ref [7]), against which README claims only PARITY ("matches mu_2(8) <= 24", "matches mu_2^sym(16) <= 60"), not improvement. For Grøstl MixBytes the strongest prior result is the spec/byte-slicing formula at 48 byte-XORs + 16 doublings per column = 432 bit-XORs (Grøstl SHA-3 Round 3 spec; Byte Slicing Grøstl, SECRYPT 2011), beaten here by 384. For the Grøstl round S-box layer, Boyar-Peralta's 32 ANDs/S-box (ePrint 2009/191) is matched exactly, not beaten, and is cited as the baseline. No published gate-level netlist or exact gate/AND/depth metric was found for: Wiedemann-tower inverters at T_3..T_7, T_7 Frobenius squaring, bit-level min-XOR or exact-D_min Grøstl MixBytes, pure-{AND,XOR} Goldilocks/LaBRADOR modular adders or Solinas reducers, or TUOV 2x2 block inversion.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2023/1784.pdf — Diamond & Posen, "Succinct Arguments over Towers of Binary Fields" (EUROCRYPT 2025): defines the Wiedemann tower T_0..T_7 exactly as README §1; gives no gate-level netlist or AND counts for tower multiplication/inversion.
  - https://eprint.iacr.org/2026/2877.pdf — "Toward Efficient Post-Quantum Bitcoin Bridges": explicitly costs F_{2^128} Wiedemann-tower multiplication at 2,187 AND gates via Karatsuba down the tower (3 base products per level), squaring/generator-multiplication/addition at 0 ANDs. This independently corroborates README's Karatsuba baseline row exactly; our 669 beats it.
  - https://github.com/GOATNetwork/bitcoin-stark-verifier/issues/22 — "Non-free gate breakdown and alternative GF(2^128) multiplication": reports the same 2,187-AND Wiedemann-tower baseline and a polynomial-basis alternative at 837 ANDs (claimed 61.7% reduction). 837 > 669, so our artifact still strictly beats the best public report found.
  - https://eprint.iacr.org/2012/110 — Barbulescu, Detrey, Estibals, Zimmermann, "Finding Optimal Formulae for Bilinear Maps" (WAIFI 2012): framework and tables for (symmetric) bilinear complexity over F_2. PDF returned HTTP 403, so the n=8 / n=16 rows could not be read at source.
  - http://etd.lib.metu.edu.tr/upload/3/12610363/index.pdf — M. Cenk, METU PhD thesis (basis of Cenk & Özbudak, J. Complexity 26(2) 2010 = README ref [7]): record states it gives upper bounds on mu_q(n) for 2 <= n <= 18 and q = 2,3,4, which covers n=8 and n=16. Confirms [7] is the correct source for the 'matches mu_2(8) <= 24' / 'matches mu_2^sym(16) <= 60' parity rows; exact table entries not readable.
  - https://eprint.iacr.org/2009/191 — Boyar & Peralta: 32 AND + 83 XOR/XNOR AES S-box. Corroborates README's 2,048-AND (64 x 32) Grøstl round baseline; 256 XNOR in the bundle = 64 x 4, matching the 79 XOR + 4 XNOR split reported for that circuit.
  - https://csrc.nist.gov/Projects/circuit-complexity — NIST Circuit Complexity / usnistgov Circuits project: lists 'Can the AES S-box be implemented with fewer than 32 non-linear gates?' as still OPEN; no Binius tower, Grøstl MixBytes bit-level, Goldilocks/LaBRADOR modular-adder or TUOV block-inversion netlists present.
  - https://github.com/Swapnil-jain/gf2m-circuits — public gate-count benchmark repo for GF(2^m) multipliers and the AES S-box (AES-field multiplier 112 gates, S-box 106 gates; PR #1 adds GF(2^9)/(2^10)/(2^11)/GHASH GF(2^128)). Contains no Wiedemann binary-tower multiplier/inverter, no Grøstl MixBytes, no Goldilocks/LaBRADOR adder, no TUOV circuits.
<!-- VERIFYHASH_PRIOR_ART_END -->
