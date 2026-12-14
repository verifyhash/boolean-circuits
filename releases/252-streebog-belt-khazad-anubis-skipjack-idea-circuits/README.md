# Low-AND & Low-Depth Zero-NOT Boolean Circuits for Streebog, BelT-256, Khazad-64, Anubis-128, Skipjack-64, and IDEA-128

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25198845.svg)](https://doi.org/10.5281/zenodo.25198845)

This release provides **23** verified, masking-friendly zero-NOT `{AND, XOR, XNOR}` Boolean circuits (`0 NOT`, `0` constant wires, `0` dead gates, `0` unused inputs) spanning six national-standard, NESSIE, NSA, and ISO/PGP symmetric cryptographic primitives—including both core algebraic components and full-round ciphers / hash compression functions with complete key schedules:

- **Streebog (GOST R 34.11-2012 / RFC 6986 [1], 6 circuits)**: 64×64 $\mathbb{F}_2$ MDS linear layer $L$ (**745 XOR**, GD=10 and **753 XOR**, **GD=6**, down from 1,674 naive XORs), 512-bit modular addition (**511 AND** ripple / **AD=9** Kogge–Stone), and the **full 12-round compression function $g_N(h, m)$** (**72,000 AND** at AD=143 and **83,200 AND** at **AD=91**), verified against official RFC 6986 Appendix A (`M1` 512-bit and 256-bit) KATs.
- **BelT-256 (STB 34.101.31-2011 / 2020 [2, 3], 3 circuits)**: 8-bit $H$ S-box in **52 AND gates at AD=3** (380 gates, GD=13) via its exact $\text{GF}(2)[z]/(z^8 + z^6 + z^3 + z^2 + 1)$ exponential representation with a rank-6 zero-insertion correction at $x = 10$, plus the **full 8-round BelT-256 block cipher** (**14,624 AND** min-AND / **AD=376** min-AD), verified against official STB 34.101.31 Table A.1 & A.2 KATs.
- **Khazad-64 & Anubis-128 (Barreto–Rijmen Tweaked NESSIE Finalists [4, 5], 6 circuits)**: Shared tweaked involutory 8-bit S-box via its 3-layer $PQ$-$QP$-$PQ$ 4-bit involution structure in **30 AND (AD=11, 190g)** and **36 AND (AD=6, 192g)** (using exact 5-AND and 6-AND/AD=2 realizations of the 4-bit involutions $P$ and $Q$ [6]), **full 8-round Khazad-64** with complete 9-round key schedule (**4,080 AND** / **AD=54**), and **full 12-round tweaked Anubis-128** with complete 13-subkey schedule (**12,000 AND** / **AD=78**), verified against official NESSIE KATs.
- **NSA Skipjack-64 ([7], 4 circuits)**: 8-bit $F$-table S-box via $2+6$ and $4+4$ Reed–Muller cofactor factorizations in **82 AND (AD=4)** and **142 AND (AD=3)**, plus the **full 32-round Skipjack-64 block cipher** with 0-AND key schedule (**10,496 AND** at AD=320 / **18,176 AND** at **AD=240**), verified against the official NSA/NIST KAT vector.
- **IDEA-128 (Lai–Massey, ISO/IEC 18033 / PGP [8], 4 circuits)**: 16-bit Fermat-prime multiplier $(a \odot b) \bmod 65537$ ($0 \leftrightarrow 2^{16}$) via zero-exception Diminished-1 arithmetic in **578 AND (AD=48, 2,397g)** and **889 AND (AD=24, 3,406g, GD=71)**, plus the **full 8.5-round IDEA-128 block cipher** with 0-AND key schedule (**20,162 AND** at AD=840 / **32,542 AND** at **AD=636**), verified against 5 official ISO/PGP KATs.

### Prior-Art Scope & Existing Linear-Layer Benchmarks

None of the six full-round ciphers/compression functions, S-boxes (`belt_sbox_h`, `khazad_anubis_sbox`, `skipjack_sbox_f`), `streebog_l_64x64`, `streebog_add512`, or `idea_mulmod65537` appear in the NIST Circuit Complexity repository (`usnistgov/Circuits`, `master` [9]) or the Bristol Fashion MPC Circuit collection [10].

Two standalone linear MDS matrices used inside Khazad and Anubis do have published standalone XOR-count benchmarks that we explicitly cite:
- **Anubis 32×32 MDS matrix $H(1,2,4,6)$**: Xiang, Zeng, Lin, Bao, and Zhang (ToSC 2020 [11]; `usnistgov/Circuits` `Anubis+ClefiaM0--XOR=98--XLZBZ20.circ.txt`) achieve **98 XORs**. Inside `anubis128_enc`, we use the structured depth-4 Hadamard butterfly (114 XORs, depth 4) to keep full-cipher gate depth low.
- **Khazad 64×64 MDS matrix $H(1,3,4,5,6,8,11,7)$**: Xiang et al. (ToSC 2020 [11]; `usnistgov/Circuits` `Khazad--XOR=366--XLZBZ20.circ.txt`) achieve **366 XORs**, and `jeckside/crypto-circuit-records` [12] publishes standalone records down to **340 XORs** (depth 14) and **468 XORs** (depth 5). We do not claim a standalone record for Khazad or Anubis linear MDS layers; they are included only inside the full-round cipher circuits.
- **Streebog / Kuznyechik 8-bit $\pi$ S-box**: Inside `streebog_g_compress`, we instantiate the 45-AND (AD=11, 187g) and 52-AND (AD=7, 193g) zero-NOT $\pi$ subcircuits derived from the Biryukov–Perrin–Udovenko algebraic TU-decomposition [13].

---

## Circuit Catalog & Verified Metrics

All metrics below are generated directly from [`circuits/index.json`](circuits/index.json) and independently checked against every `.slp` file by [`verify_symmetric_circuits.py`](verify_symmetric_circuits.py). Every netlist is unmasked and uses strictly `{AND, XOR, XNOR}` gates (`0 NOT`, `0` constant wires, `0` dead gates, `0` unused inputs).

| Circuit | Specification | Min-AND / Min-AD (`{AND, XOR, XNOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `streebog_l_64x64` | RFC 6986 §6.4 Streebog 64×64 MDS matrix $L$ (1,674 naive XORs) | **745 XOR** (GD=10, 0 AND) / 753 XOR (**GD=6**, 0 AND) | 64 basis + corners + 128 random |
| `streebog_add512` | RFC 6986 §9 Streebog 512-bit modular addition $(a+b) \bmod 2^{{512}}$ | **511 AND** (AD=511, 2,554g, GD=1532) / 8,177 AND (**AD=9**, 13,288g, GD=19) | Corners + 128 random |
| `streebog_g_compress` | RFC 6986 §8 Streebog full 12-round compression $g_N(h, m)$ (1,536b → 512b) | **72,000 AND** (AD=143, 512,034g, GD=834) / 83,200 AND (**AD=91**, 535,552g, GD=711) | RFC 6986 `M1` (512/256) KATs + 128 random |
| `belt_sbox_h` | STB 34.101.31 BelT 8-bit S-box $H$ ($\text{{GF}}(2^8)$ exp. + rank-6 corr.) | **52 AND** (AD=3, 380g, GD=13) | Exhaustive $256 / 256$ |
| `belt256_enc` | STB 34.101.31 full 8-round BelT-256 (128b PT + 256b Key → 128b CT) | **14,624 AND** (AD=853, 106,682g, GD=3285) / 35,552 AND (**AD=376**, 141,756g, GD=1183) | STB 34.101.31 Table A.1/A.2 KATs + 128 random |
| `khazad_anubis_sbox` | Tweaked NESSIE shared involutory 8-bit S-box ($PQ$-$QP$-$PQ$) | **30 AND** (AD=11, 190g, GD=38) / 36 AND (**AD=6**, 192g, GD=26) | Exhaustive $256 / 256$ |
| `khazad64_enc` | NESSIE Finalist full 8-round Khazad-64 (64b PT + 128b Key → 64b CT) | **4,080 AND** (AD=99, 36,096g, GD=454) / 4,896 AND (**AD=54**, 36,347g, GD=294) | 4 NESSIE KATs + 128 random |
| `anubis128_enc` | Tweaked NESSIE full 12-round Anubis-128 (128b PT + 128b Key → 128b CT) | **12,000 AND** (AD=143, 99,011g, GD=604) / 14,400 AND (**AD=78**, 100,064g, GD=400) | 2 Tweaked NESSIE KATs + 128 random |
| `skipjack_sbox_f` | NSA Skipjack 8-bit $F$-table S-box ($2+6$ / $4+4$ Reed–Muller) | **82 AND** (AD=4, 791g, GD=13) / 142 AND (**AD=3**, 697g, GD=12) | Exhaustive $256 / 256$ |
| `skipjack64_enc` | NSA Skipjack full 32-round cipher (64b PT + 80b Key → 64b CT) | **10,496 AND** (AD=320, 109,910g, GD=1399) / 18,176 AND (**AD=240**, 98,108g, GD=1271) | Official NSA/NIST KAT + 128 random |
| `idea_mulmod65537` | IDEA 16-bit $(a \odot b) \bmod 65537$ ($0 \leftrightarrow 2^{{16}}$, Diminished-1) | **578 AND** (AD=48, 2,397g, GD=150) / 889 AND (**AD=24**, 3,406g, GD=71) | 100 corners + 2,048 random |
| `idea128_enc` | ISO/PGP full 8.5-round IDEA-128 (64b PT + 128b Key → 64b CT) | **20,162 AND** (AD=840, 78,749g, GD=3218) / 32,542 AND (**AD=636**, 113,616g, GD=1805) | 5 ISO/PGP KATs + 128 random |

---

## Algebraic Structure & Identities

1. **BelT $H$ S-Box Exact $\text{GF}(2^8)$ Exponential-Correction Theorem (52 AND, AD=3)**:
   - Over $\mathbb{F}_2^8$, the BelT $H$ S-box satisfies the linear recurrence $H(x+1) = M \cdot H(x)$ for all $x \notin \{9, 10\}$ with $H(10) = 0$, $H(11) = M \cdot H(9)$, and $H(0) = M \cdot H(255) = \text{0xB1}$, where $M$ has primitive minimal polynomial $p(z) = z^8 + z^6 + z^3 + z^2 + 1$ (`0x14D`, cycle length 255).
   - Writing $x = 16h + l$ with $h, l \in \{0, \dots, 15\}$, $A(l) = z^{(l-1) \bmod 255}$, $B(0) = z$, and $B(h) = z^{16h}$ ($h \ge 1$) yields:
     $$H(16h + l) = T\big(A(l) \cdot B(h)\big) \oplus \mathbf{1}_{h=0} \cdot \Delta(l),$$
     where $T(z^k) = M^k \cdot \text{0xB1}$ is an invertible $\mathbb{F}_2$-linear map and $\Delta(l)$ is nonzero **only** on the 6 inputs $l \in \{10, 11, 12, 13, 14, 15\}$ (exact $\mathbb{F}_2$-rank $= 6$).
   - Computing the 4-bit monomial bases of $l$ and $h$ takes $11 + 11 = 22$ ANDs (AD=2). Mapping $\text{GF}(2^8) \cong \mathbb{F}_4[y]/(y^4 + y^3 + y^2 + \omega)$ and evaluating products at $y \in \{0, 1, \omega, \omega^2, \infty\}$ plus remainder modulo $y^2 + y + \omega$ uses 8 $\mathbb{F}_4$-multiplications $\times$ 3 ANDs $= \mathbf{24\text{ ANDs}}$ (AD=1, matching $\mu_2(8) = 24$ [14]). Evaluating $\mathbf{1}_{h=0} \cdot \Delta(l)$ in parallel adds **6 ANDs**, yielding **52 AND gates at AD=3** total (compared to 255 ANDs for a direct decoder, 142 ANDs for universal $4+4$ AD=3, or 82 ANDs for universal $2+6$ AD=4).

2. **Khazad & Anubis Shared $PQ$-$QP$-$PQ$ 4-Bit Involution Decomposition (30 AND / 36 AND AD=6)**:
   - Both Barreto–Rijmen tweaked NESSIE finalists share the involutory 8-bit S-box built from 3 layers of two 4-bit involutions $P$ and $Q$ (6 mini-boxes total) interleaved with a 0-gate nibble bit-shuffle [4, 5].
   - Both $P$ and $Q$ belong to optimal 4-bit differential-uniformity-4 classes with exact multiplicative complexity 5 (at AD=4) and minimum AD=2 complexity 6 [6], giving **30 ANDs (AD=11)** and **36 ANDs (AD=6)** for the full 8-bit S-box. In `anubis128_enc`, the key-extraction map $\omega$ and key-evolution step share the same $S(\kappa^r)$ outputs, eliminating 192 redundant S-box evaluations across the 12 rounds.

3. **Zero-Exception Diminished-1 Fermat-Prime Multiplier for IDEA-128 ($\bmod 65537$)**:
   - In IDEA, $0$ encodes $2^{16} = 65536$, so $A = (a - 1) \bmod 2^{16}$ and $B = (b - 1) \bmod 2^{16}$ form an exact bijection onto $[0, 2^{16}-1]$ with **zero special-case logic for zero operands**.
   - Since $65537 = 2^{16} + 1$ is prime, $Q = A B + A + B = (A+1)(B+1) - 1 \in [0, 2^{32}-1]$ satisfies $(Q_{\text{lo}} - Q_{\text{hi}}) \not\equiv -1 \pmod{65537}$, so setting $D = Q_{\text{lo}} + (\sim Q_{\text{hi}}) + 1$ and $\text{bor} = \neg D_{16}$ gives the exact IDEA product $C = (D[0..15] + 1 + \text{bor}) \bmod 2^{16}$ for all $2^{32}$ input pairs (`out[0] = D[0] ^ (~bor)`, `k1 = bor | D[0]`, `out[1..15] = D[1..15] + k1`).
   - In the Min-AND variant, 1-level Karatsuba fuses $+ A + B$ directly into the assembly Dadda CSA (**578 AND, AD=48**). In the Min-AD variant, the two 32-bit Dadda CSA rows $(r_0, r_1)$ fold directly modulo $2^{16} + 1$ via $S_2 = r_{0,\text{lo}} + r_{1,\text{lo}} + (\sim r_{0,\text{hi}}) + (\sim r_{1,\text{hi}}) + 4 \equiv Q \pmod{65537}$ (with 3-bit carry $S_{\text{hi}} \in [0, 4]$), followed by a parallel carry-select reduction (**889 AND, AD=24, GD=71**).

4. **Streebog 64×64 MDS Linear Layer $L$ & Full Compression $g_N(h, m)$ (RFC 6986)**:
   - The RFC 6986 §6.4 64×64 binary matrix $A$ (naive weight 1,674 XORs) is realized in **745 XORs (GD=10)** and **753 XORs (GD=6)** (0 ANDs). Combined with the 45-AND / 52-AND (AD=7) $\pi$ S-box from the TU-decomposition [13], the full 12-round compression function $g_N(h, m)$ (1,600 $\pi$ S-boxes across data and key schedule) achieves **72,000 ANDs (AD=143)** and **83,200 ANDs (AD=91)**.

5. **Skipjack $F$-Table Reed–Muller Factorizations & Parallel Rule-B Depth**:
   - Factoring the 8-bit Skipjack $F$-table via $2+6$ and $4+4$ Reed–Muller cofactors yields **82 ANDs (AD=4)** and **142 ANDs (AD=3)**. Across 32 rounds (128 $F$-table calls, 0-AND key schedule), the interleaved Rule-A / Rule-B Feistel schedule reduces full-cipher AND-depth to **AD=320** (min-AND) and **AD=240** (min-AD).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (checks SHA-256 digests, filename/header/index agreement, strict zero-NOT `{AND, XOR, XNOR}` / `0`-dead-gate / `0`-unused-input invariants, exhaustive 256/256 S-box tests, all official RFC/STB/NESSIE/NSA/ISO KATs, 100 corners + 2,048 random pairs for `idea_mulmod65537`, $\ge 128$ random vectors per cipher/hash/linear/adder circuit, and a fail-closed last-gate mutation control):

```bash
sha256sum -c SHA256SUMS
python3 verify_symmetric_circuits.py
```

---

## References

1. V. Dolmatov and A. Degtyarev, *"GOST R 34.11-2012: Hash Function"*, IETF RFC 6986, August 2013 (`https://www.rfc-editor.org/rfc/rfc6986.txt`).
2. Belarusian State Standard STB 34.101.31-2011 / 2020, *"Information technology. Data protection. Cryptographic algorithms of encryption and integrity control"* (BelT); reference implementations `https://github.com/agievich/bee2` and `https://github.com/RustCrypto/block-ciphers/tree/master/belt-block`.
3. S. V. Agievich, *"On the BelT S-box"* / exponential substitutions over $\text{GF}(2^8)$ via linear recurrence sequences; L. Perrin, *"Reverse-Engineering S-Boxes with Hidden Design Criteria or Structure"*, PhD Thesis, University of Luxembourg, 2017.
4. P. S. L. M. Barreto and V. Rijmen, *"The KHAZAD Legacy-Level Block Cipher"* (tweaked NESSIE Finalist specification, 2001/2003); reference implementation `https://github.com/libtom/libtomcrypt/blob/develop/src/ciphers/khazad.c`.
5. P. S. L. M. Barreto and V. Rijmen, *"The ANUBIS Block Cipher"* (tweaked NESSIE Finalist specification, 2001/2003); reference implementation `https://github.com/libtom/libtomcrypt/blob/develop/src/ciphers/anubis.c`.
6. K. Stoffelen, *"Optimizing S-Box Implementations for Several Criteria"* (FSE 2016 / IACR ePrint 2016/198, `https://eprint.iacr.org/2016/198`).
7. NSA / NIST, *"SKIPJACK and KEA Algorithm Specifications"*, Version 2.0, May 1998; reference implementation `https://github.com/libtom/libtomcrypt/blob/develop/src/ciphers/skipjack.c`.
8. X. Lai and J. L. Massey, *"A Proposal for a New Block Encryption Standard"*, EUROCRYPT 1990 (IDEA, ISO/IEC 18033 / RFC 4880); reference implementation `https://github.com/libtom/libtomcrypt/blob/develop/src/ciphers/idea.c`.
9. NIST Circuit Complexity (`https://github.com/usnistgov/Circuits`, `master`).
10. Bristol Fashion MPC Circuits (`https://nigelsmart.github.io/MPC-Circuits/`).
11. Z. Xiang, X. Zeng, D. Lin, Z. Bao, and S. Zhang, *"Optimizing Implementations of Linear Layers"*, IACR ToSC 2020(2), pp. 120–145.
12. `jeckside/crypto-circuit-records` (`https://github.com/jeckside/crypto-circuit-records`).
13. A. Biryukov, L. Perrin, and A. Udovenko, *"Reverse-Engineering the S-Box of Streebog, Kuznyechik and STRIBOBr1"*, EUROCRYPT 2016; L. Perrin, A. Udovenko, and A. Biryukov, *"Cryptanalysis of a Theorem: Decomposing the Only Known Solution to the Big APN Problem"*, CRYPTO 2016.
14. M. Cenk and F. Özbudak, *"On multiplication in finite fields"*, Journal of Complexity 26(2), 2010, pp. 172–186.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T14:59:53Z`
- **Strongest Prior Published Record Checked:** Searches found no published gate-level {AND,XOR} netlist or exact AND-count/AND-depth figure for the BelT H S-box, the Skipjack F-table, the tweaked Khazad/Anubis S-box, the IDEA mod-65537 multiplier, the Streebog 64×64 L matrix, or any of the full-round circuits for Streebog g_N, BelT-256, Khazad, Anubis, Skipjack or IDEA. The closest comparable prior results are the standalone linear MDS matrices in Xiang, Zeng, Lin, Bao & Zhang, "Optimizing Implementations of Linear Layers", ToSC 2020(2) (Khazad 366 XOR, Anubis 98 XOR; listed in NIST usnistgov/Circuits), and the jeckside/crypto-circuit-records Khazad matrix (340 XOR). The README cites these and explicitly claims no record for them. The non-netlist prior work is also cited: Biryukov–Perrin–Udovenko's TU-decomposition of π (EUROCRYPT 2016) and Stoffelen's 4-bit S-box multiplicative complexity (FSE 2016). Hardware papers on modulo 2^n+1 IDEA multipliers use unit-gate area/delay, which cannot be compared with AND counts.
- **Live External Sources Checked:**
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST circuit list: only Khazad/Anubis linear MDS matrices, cited in README)
  - https://github.com/usnistgov/Circuits
  - https://eprint.iacr.org/2023/1721 (SAT-based S-box optimisation for MC/BGC/GC/depth; no BelT/Skipjack/Khazad results)
  - https://eprint.iacr.org/2010/152 (Brumley, constant-time/bitsliced Anubis & Khazad software; no AND counts)
  - https://eprint.iacr.org/2016/071 (Biryukov-Perrin-Udovenko, Streebog/Kuznyechik pi TU-decomposition, cited as [13])
  - https://tosc.iacr.org/index.php/ToSC/article/view/7405/7450 (Perrin-Udovenko, On the S-Box of Streebog and Kuznyechik)
  - https://eprint.iacr.org/2020/903 and ToSC 2020(2) Xiang et al. Optimizing Implementations of Linear Layers (Khazad 366 / Anubis 98 XOR, cited)
  - https://eprint.iacr.org/2016/198 (Stoffelen, 4-bit S-box MC; cited for P/Q mini-boxes)
<!-- VERIFYHASH_PRIOR_ART_END -->
