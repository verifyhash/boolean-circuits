# Masking-Friendly Pure-{AND, XOR} Boolean Circuits for MEDS, HAWK, NTRU-HPS/HRSS, and Wave

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25198725.svg)](https://doi.org/10.5281/zenodo.25198725)

This release provides **57** verified masking-friendly pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs) targeting four post-quantum cryptographic schemes from the NIST Additional Digital Signatures process (MEDS, HAWK, Wave) and NIST PQC Round 3 Finalists (NTRU-HPS / NTRU-HRSS):

- **MEDS (17 circuits)**: Code-based signature scheme (`MEDSpqc/meds` [1]; NIST Additional Digital Signatures Round 1 candidate, did not advance past Round 1 per NIST IR 8528 [10]) covering **all 6** official parameter sets across Levels I/III ($q = 4093 = 2^{12} - 3$) and Level V ($q = 2039 = 2^{11} - 9$). Includes modular addition, subtraction, dedicated symmetry-folded squaring, Karatsuba/carry-save modular multiplication, fused multiply-accumulate (`MAC`), and Fermat field inversion $a^{4091} \bmod 4093$ via a 16-operation addition chain (**4113 AND** vs 21 field multiplications in binary square-and-multiply). All 12 binary modular circuits are verified over 100% of $4093^2 = 16{,}752{,}649$ pairs ($q = 4093$) and 100% of $2039^2 = 4{,}157{,}521$ pairs ($q = 2039$).
- **HAWK (17 circuits)**: Lattice-based signature scheme (`hawk-sign/dev` [2]; advanced to Round 3 of NIST Additional Digital Signatures in NIST IR 8610 [11], May 2026, and subsequently withdrawn by its submission team in July 2026; actively studied in power-analysis [3] and threshold MPC signing [4]). Provides **bit-exact, constant-time 78-bit dual-coset discrete Gaussian CDT circuits** reproducing `hawk_sign.c`'s `sig_gauss` input-output map identically for **HAWK-512** ($\sigma_{\text{sig}} = 1.278$) and **HAWK-1024** ($\sigma_{\text{sig}} = 1.299$) with masked coset parity `pbit` and masked `sign` in **316 / 315 AND** (magnitude) and **321 / 320 AND** (signed), alongside low-depth parallel variants at **AD=9** (magnitude, **1028 / 1008 AND**) and **AD=11** (signed, **1035 / 1015 AND**). *Prior-art scope note:* these netlists target bit-exact CDT evaluation (reproducing all 13 dual-coset 78/63-bit thresholds in `hawk_sign.c`); distribution-level masked Gaussian samplers that avoid bit-exact CDT evaluation achieve substantially lower AND counts per sample—notably Maskaglia [12] (<5 masked ANDs per HAWK sample via Marsaglia-based rejection sampling) and masked Knuth–Yao tree circuits [13], alongside high-order comparison-tree and bitsliced CDT gadgets for FrodoKEM [14, 15]. Also includes `poly_symbreak` (**18 AND**, **AD=6**), exact squared-$L_2$ norm rejection checks (`max_xnorm` $= 8317$ and $20218$, exhaustively verified over all $2^{16}$ inputs), and HAWK's signing NTT prime $q = 18433 = 9 \cdot 2^{11} + 1$ (`addmod18433` and `submod18433`, exhaustively verified across all $18433^2 = 339{,}775{,}489$ pairs).
- **NTRU-HPS & NTRU-HRSS (12 circuits)**: NIST PQC Round 3 Finalist (`jschanck/ntru` [5]; high-order masking context [6]). Centered `Rq_to_S3` circuits for all three power-of-two moduli $q \in \{2048, 4096, 8192\}$ achieving **exactly $k - 1$ AND gates** (**10**, **11**, and **12 AND** min-AND; **15**, **16**, and **18 AND** at **AD=4**), byte-to-trit `mod3(uint8)` in **7 AND** (min-AND) / **10 AND** (**AD=3**) (all exhaustively verified), `poly_s3_inv` divstep MAC (**4 AND** at **AD=3** / **5 AND** at **AD=2**), and `sample_fixed_type` signed 32-bit `int32_MINMAX` comparator-swap (**64 AND** / **AD=7**).
- **Wave / Wavelet (11 circuits)**: Code-based $\mathbb{F}_3$ signature scheme [7, 8] (NIST Additional Digital Signatures Round 1 candidate, did not advance past Round 1 per NIST IR 8528 [10]) in the units/sign bitsliced encoding $\{0=(0,0),\ 1=(1,0),\ 2=(1,1)\}$ (`(l, h)`, introduced in Boothby–Bradshaw [16] and used in Wavelet [8]). Provides pure-`{AND, XOR}` netlists for $\mathbb{F}_3$ addition and subtraction in **2 AND, 5 XOR (7 gates, AD=1, GD=4)** (matching the 2-nonlinear-gate complexity of Boothby–Bradshaw [16]), multiplication in **2 AND (AD=2, 3g)** / **3 AND (AD=1, 4g)**, `MAC` in **4 AND (AD=3, 10g)** / **5 AND (AD=2, 11g)**, balanced-tree 4-lane and 8-lane $\mathbb{F}_3$ dot products in **14 AND (AD=4, 33g)** / **18 AND (AD=3, 37g)** and **30 AND (AD=5, 73g)** / **38 AND (AD=4, 81g)**, and a 5-bit uniform 3-trit rejection sampler (`84.375%` acceptance, **26 AND**, **AD=3**, 102g).

None of MEDS, HAWK, NTRU-HPS/HRSS, or Wave appear in the NIST Circuit Complexity repository (`usnistgov/Circuits`, `master` [9]) or the Bristol Fashion MPC Circuit collection (`nigelsmart.github.io/MPC-Circuits/` [9]).

---

## Circuit Catalog & Verified Metrics

All metrics below are extracted directly from [`circuits/index.json`](circuits/index.json) and independently checked against every `.slp` file by [`verify_pqc_r2_circuits.py`](verify_pqc_r2_circuits.py). Every netlist is unmasked and uses strictly `AND` and `XOR` gates (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs), ready for direct Boolean masking (e.g., ISW/HPC/DOM) or MPC evaluation.

### 1. MEDS ($q = 4093 = 2^{12} - 3$ Levels I/III & $q = 2039 = 2^{11} - 9$ Level V)

Official parameter sets (`MEDSpqc/meds/ref/params.py` [1]): `MEDS-9923`, `MEDS-13220`, `MEDS-41711`, `MEDS-55604` ($q = 4093$) and `MEDS-134180`, `MEDS-167717` ($q = 2039$).

| Gadget | Domain / Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `meds_addmod4093` | $(a, b) \in [0, 4092]^2 \mapsto (a + b) \bmod 4093$ | **34 AND** (AD=13, 95g, GD=37) / 122 AND (**AD=6**, 254g, GD=15) | Exhaustive $4093^2 = 16{,}752{,}649$ pairs + Python KAT/2,048 |
| `meds_submod4093` | $(a, b) \in [0, 4092]^2 \mapsto (a - b) \bmod 4093$ | **23 AND** (AD=23, 102g, GD=68) / 120 AND (**AD=6**, 411g, GD=20) | Exhaustive $4093^2 = 16{,}752{,}649$ pairs + Python KAT/2,048 |
| `meds_sqmod4093` | $a \in [0, 4092] \mapsto a^2 \bmod 4093$ | **213 AND** (AD=36, 601g, GD=110) / 344 AND (**AD=22**, 813g, GD=50) | Exhaustive $4{,}093 / 4{,}093$ (Python) |
| `meds_mulmod4093` | $(a, b) \in [0, 4092]^2 \mapsto (a \cdot b) \bmod 4093$ | **357 AND** (AD=37, 1073g, GD=116) / 482 AND (**AD=23**, 1216g, GD=53) | Exhaustive $4093^2 = 16{,}752{,}649$ pairs + Python KAT/2,048 |
| `meds_macmod4093` | $(a, b, c) \in [0, 4092]^3 \mapsto (a \cdot b + c) \bmod 4093$ | **373 AND** (AD=37, 1076g, GD=116) / 516 AND (**AD=24**, 1307g, GD=56) | Corner KATs + 2,048 random vectors (Python) |
| `meds_invmod4093` | $a \in [0, 4092] \mapsto a^{4091} \bmod 4093$ ($0 \mapsto 0$) | **4113 AND** (AD=581, 11919g, GD=1790) | Exhaustive $4{,}093 / 4{,}093$ (Python) |
| `meds_addmod2039` | $(a, b) \in [0, 2038]^2 \mapsto (a + b) \bmod 2039$ | **31 AND** (AD=12, 116g, GD=38) / 106 AND (**AD=6**, 227g, GD=15) | Exhaustive $2039^2 = 4{,}157{,}521$ pairs + Python KAT/2,048 |
| `meds_submod2039` | $(a, b) \in [0, 2038]^2 \mapsto (a - b) \bmod 2039$ | **21 AND** (AD=21, 110g, GD=72) / 106 AND (**AD=6**, 351g, GD=18) | Exhaustive $2039^2 = 4{,}157{,}521$ pairs + Python KAT/2,048 |
| `meds_mulmod2039` | $(a, b) \in [0, 2038]^2 \mapsto (a \cdot b) \bmod 2039$ | **310 AND** (AD=34, 899g, GD=108) / 442 AND (**AD=23**, 1081g, GD=54) | Exhaustive $2039^2 = 4{,}157{,}521$ pairs + Python KAT/2,048 |

### 2. HAWK (Bit-Exact 78-Bit Dual-Coset CDT, `poly_symbreak`, $L_2$ Norm, $q = 18433$)

Official reference (`hawk-sign/dev/src/hawk_sign.c` [2]): `sig_gauss` evaluates 13 dual-coset thresholds $(T_0[k], T_1[k])$ ($k = 0 \dots 12$: 5 entries at 78 bits and 8 entries at 63 bits, totaling 894 bit-comparisons across the 13-entry linear table scan in `hawk_sign.c`). Defining $v = (2^{78} - 1) - u = \sim u$ (distribution-preserving on uniform 78-bit SHAKE-256 outputs) makes the CDT map strictly $0$-preserving (`0 NOT`, `0` constant wires): $r = \sum_{k=0}^{12} [v > C_{\text{pbit}}[k]]$ where $C_p[k] = (2^{78} - 1) - T_p[k]$, and the signed 5-bit output $q = \lfloor x \rfloor \in [-14, 13]$ satisfies $2x = 2q + \text{pbit} = (-1)^{\text{sign}}(2r + \text{pbit})$.

*Relation to masked Gaussian sampling literature:* The four CDT netlists below implement the **bit-exact** 78-bit CDT function of `hawk_sign.c`. When bit-exact CDT equivalence is not required and only the target discrete Gaussian distribution must be matched, specialized masked samplers such as Maskaglia [12] (<5 masked ANDs per HAWK sample) and masked Knuth–Yao tree circuits [13] require substantially fewer AND gates; for high-order masked CDT evaluation in lattice schemes (such as FrodoKEM), see Eid et al. [14] and Abou Haidar et al. [15].

| Gadget | Specification (`hawk_sign.c` [2]) | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `hawk512_cdt_mag` | Bit-exact `sig_gauss` magnitude ($\sigma_{\text{sig}}=1.278$, 78b, 13 dual-coset thresholds) | **316 AND** (AD=280, 1355g, GD=862) / 1028 AND (**AD=9**, 2069g, GD=23) | All 78 boundary transitions + 2,048 random |
| `hawk512_cdt_signed` | Bit-exact signed `sig_gauss` ($q = \lfloor x \rfloor$, $2x = 2q + \text{pbit}$) | **321 AND** (AD=284, 1374g, GD=871) / 1035 AND (**AD=11**, 2094g, GD=29) | All 156 signed boundaries + 2,048 random |
| `hawk1024_cdt_mag` | Bit-exact `sig_gauss` magnitude ($\sigma_{\text{sig}}=1.299$, 78b, 13 dual-coset thresholds) | **315 AND** (AD=280, 1344g, GD=851) / 1008 AND (**AD=9**, 2025g, GD=22) | All 78 boundary transitions + 2,048 random |
| `hawk1024_cdt_signed` | Bit-exact signed `sig_gauss` ($q = \lfloor x \rfloor$, $2x = 2q + \text{pbit}$) | **320 AND** (AD=284, 1363g, GD=860) / 1015 AND (**AD=11**, 2050g, GD=28) | All 156 signed boundaries + 2,048 random |
| `hawk_symbreak_step` | `poly_symbreak` 16-bit signed coeff state update (`done, pos, neg`) | **18 AND**, **AD=6** (55g, GD=17) | Corner KATs + 2,048 random |
| `hawk512_l2norm_check` | Rejection `[sn > 8317]` (`sn1..sn15`; `sn0` algebraically dead since $8317$ is odd) | **14 AND** (AD=14, 30g, GD=30) / 17 AND (**AD=4**, 42g, GD=10) | Exhaustive $65{,}536 / 65{,}536$ (Python) |
| `hawk1024_l2norm_check` | Rejection `[sn > 20218]` (`sn0..sn15`) | **15 AND** (AD=15, 25g, GD=25) / 18 AND (**AD=4**, 30g, GD=8) | Exhaustive $65{,}536 / 65{,}536$ (Python) |
| `hawk_addmod18433` | Signing NTT prime $q = 18433 = 9 \cdot 2^{11} + 1$: $(a + b) \bmod 18433$ | **43 AND** (AD=16, 182g, GD=61) / 180 AND (**AD=6**, 470g, GD=21) | Exhaustive $18433^2 = 339{,}775{,}489$ pairs + Python |
| `hawk_submod18433` | Signing NTT prime $q = 18433 = 9 \cdot 2^{11} + 1$: $(a - b) \bmod 18433$ | **29 AND** (AD=29, 132g, GD=100) / 178 AND (**AD=6**, 564g, GD=22) | Exhaustive $18433^2 = 339{,}775{,}489$ pairs + Python |

### 3. NTRU-HPS & NTRU-HRSS (`jschanck/ntru` [5], Coron et al. TCHES 2023 [6])

Canonical 2-bit $\mathbb{F}_3$ encoding $\{0=(0,0),\ 1=(1,0),\ 2=(0,1)\}$ (`(c0, c1)` with $c_0 c_1 = 0$) matching `poly_mod.c`, `poly_s3_inv.c`, and `sample.c` [5].

| Gadget | Domain / Specification (`jschanck/ntru` [5]) | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `ntru_rq_to_s3_q2048` | NTRU-HPS-2048-509/677: $(a \bmod^{\pm} 2048) \bmod 3$ ($k = 11$) | **10 AND** (AD=6, 47g, GD=18) / 15 AND (**AD=4**, 53g, GD=11) | Exhaustive $2{,}048 / 2{,}048$ (Python) |
| `ntru_rq_to_s3_q4096` | NTRU-HPS-4096-821: $(a \bmod^{\pm} 4096) \bmod 3$ ($k = 12$) | **11 AND** (AD=7, 52g, GD=20) / 16 AND (**AD=4**, 57g, GD=11) | Exhaustive $4{,}096 / 4{,}096$ (Python) |
| `ntru_rq_to_s3_q8192` | NTRU-HRSS-701: $(a \bmod^{\pm} 8192) \bmod 3$ ($k = 13$) | **12 AND** (AD=7, 57g, GD=20) / 18 AND (**AD=4**, 64g, GD=11) | Exhaustive $8{,}192 / 8{,}192$ (Python) |
| `ntru_mod3_u8` | `sample_iid`: $u \in [0, 255] \mapsto u \bmod 3$ ($k = 8$) | **7 AND** (AD=5, 37g, GD=18) / 10 AND (**AD=3**, 36g, GD=8) | Exhaustive $256 / 256$ (Python) |
| `ntru_s3_divstep_mac` | `poly_s3_inv` divstep update: $(g + s \cdot f) \bmod 3$ | **4 AND** (AD=3, 14g, GD=7) / 5 AND (**AD=2**, 15g, GD=6) | Exhaustive $27 / 27$ (Python) |
| `ntru_int32_minmax` | `sample_fixed_type` (`crypto_sort_int32`): signed 32b `(min, max)` | **64 AND** (AD=33, 224g, GD=98) / 121 AND (**AD=7**, 363g, GD=19) | Corner KATs + 2,048 random (Python) |

### 4. Wave / Wavelet (Bitsliced $\mathbb{F}_3$ Arithmetic & Rejection Sampling [7, 8, 16])

Units/sign bitsliced encoding $\{0=(0,0),\ 1=(1,0),\ 2=(1,1)\}$ (`(l, h)` where $l$ is the nonzero indicator and $h$ is the sign bit for $-1 \equiv 2 \pmod 3$, as introduced in Boothby–Bradshaw [16] and used in Wavelet [8]).

| Gadget | Domain / Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `wave_f3_add` | $(a + b) \bmod 3$ (2 AND, 5 XOR) | **2 AND**, **AD=1** (7g, GD=4) | Exhaustive $9 / 9$ (Python) |
| `wave_f3_sub` | $(a - b) \bmod 3$ (2 AND, 5 XOR) | **2 AND**, **AD=1** (7g, GD=4) | Exhaustive $9 / 9$ (Python) |
| `wave_f3_mul` | $(a \cdot b) \bmod 3$ | **2 AND** (AD=2, 3g, GD=2) / 3 AND (**AD=1**, 4g, GD=2) | Exhaustive $9 / 9$ (Python) |
| `wave_f3_mac` | $(a \cdot b + c) \bmod 3$ | **4 AND** (AD=3, 10g, GD=6) / 5 AND (**AD=2**, 11g, GD=6) | Exhaustive $27 / 27$ (Python) |
| `wave_f3_dot4` | $\sum_{i=0}^3 a_i b_i \bmod 3$ (balanced 2-AND adder tree) | **14 AND** (AD=4, 33g, GD=10) / 18 AND (**AD=3**, 37g, GD=10) | Exhaustive $3^8 = 6{,}561 / 6{,}561$ (Python) |
| `wave_f3_dot8` | $\sum_{i=0}^7 a_i b_i \bmod 3$ (balanced 2-AND adder tree) | **30 AND** (AD=5, 73g, GD=14) / 38 AND (**AD=4**, 81g, GD=14) | 2,048 random vectors (Python) |
| `wave_sample_3trits_5bit` | 5-bit $u \mapsto ([u \ge 27],\ t_0, t_1, t_2)$ ($27/32 = 84.375\%$ rate) | **26 AND**, **AD=3** (102g, GD=7) | Exhaustive $32 / 32$ (Python) |

---

## Algebraic Structure & Identities

1. **Disjoint-Carry Sparse-Prime Reduction (MEDS $q = 4093 = 2^{12} - 3$ and $q = 2039 = 2^{11} - 9$)**:
   - For $a, b \in [0, 4092]$, $s = a + b \le 8184 < 2^{12} + 4093 = 8189$, so the carry-out $s_{12}$ and the carry-out $c_{12}$ of $s[0..11] + 3$ are mutually exclusive ($s_{12} \land c_{12} = 0$). Hence the reduction flag $\text{ov} = s_{12} \oplus c_{12}$ requires **0 AND gates**.
   - For $a - b \bmod 4093$, subtracting $3 \cdot \text{bor}$ conditionally from $d = a - b$ collapses into `out[0] = d[0] ^ bor`, `out[1] = d[1] ^ (bor & d[0])`, and a single borrow chain $w_2 = \text{bor} \oplus ((\text{bor} \land d_0) \land d_1)$, $w_{k+1} = w_k \oplus (w_k \land d_k)$, yielding **23 AND gates** total.
   - For multiplication $P = a \cdot b \le 4092^2 = 16{,}744{,}464$, the identity $2^{12} \equiv 3 = 1 + 2 \pmod{4093}$ yields a two-stage fold $S = P_0 + 3 P_1 \le 16{,}359 < 4 \cdot 2^{12}$, $T = S_0 + 3 S_1 \le 4104 < 2 \cdot 4093$. In the Min-AD family, folding the two Wallace carry-save rows directly across bit 12 eliminates the intermediate 24-bit carry-propagate adder (**AD=23** for `mulmod4093`, **AD=22** for `sqmod4093`).
   - Fermat inversion $a^{4091} \bmod 4093$ uses the 16-operation addition chain $1 \to 2 \to 3 \to 6 \to 7 \to 14 \to 28 \to 56 \to 63 \to 126 \to 252 \to 504 \to 511 \to 1022 \to 2044 \to 4088 \to 4091$ (11 dedicated squarings + 5 multiplications).

2. **4-Round Affine-Basis Oblivious Binary-Search CDT & Zero-AND Thermometer Encoder (HAWK-512 / HAWK-1024)**:
   - Because $C_p[0] < C_p[1] < \dots < C_p[12]$ is strictly increasing, the 4 bits $(r_3, r_2, r_1, r_0)$ of $r = \sum_{k=0}^{12} [v > C_p[k]]$ are determined by 4 oblivious comparisons against thresholds indexed by $(p, r_3, \dots)$. Precomputing the 15 nonlinear Reed–Muller monomials of $(p, r_3, r_2, r_1)$ in **11 AND gates total** yields every dynamic threshold bit as a pure XOR of monomials (**0 MUX ANDs**), evaluated via the 1-AND-per-bit comparator $\text{gt}_{i+1} = \text{gt}_i \oplus ((v_i \oplus c_i) \land (\text{gt}_i \oplus v_i))$ gated by a shared suffix-AND chain $z[b] = \bigwedge_{j=b}^{77} v_j$.
   - In the Min-AD parallel family, all 13 comparisons execute concurrently (`AD=9`) and convert directly to binary with **0 AND gates** via the monotone thermometer identities $r_0 = \bigoplus_{k=0}^{12} b_k$, $r_1 = \bigoplus_{j=0}^5 b_{2j+1}$, $r_2 = b_3 \oplus b_7 \oplus b_{11}$, $r_3 = b_7$.
   - Signed reconstruction $q = \lfloor x \rfloor = (r \oplus \text{sign}) + (\text{sign} \land \neg \text{pbit})$ uses `c4 = cin & (~b_0)` in the Min-AD family, arriving at **AD=11**.

3. **Exact $(k - 1)$-AND Signed-Weight Mod-3 Carry-Save Theorem (NTRU-HPS / NTRU-HRSS)**:
   - For $q = 2^k$ ($k \in \{11, 12, 13\}$), the centered representative $a^{\pm} = \sum_{i=0}^{k-2} a_i 2^i - a_{k-1} 2^{k-1}$ satisfies $a^{\pm} \equiv \sum_{i=0}^{k-2} (-1)^i a_i - (-1)^{k-1} a_{k-1} \pmod 3$: every input bit carries weight $+1$ or $-1 \pmod 3$ with zero extra centering addition.
   - Each 1-AND full adder reduces 3 bits of equal sign to 1 bit of the same sign plus 1 bit of the opposite sign (since $2 \equiv -1 \pmod 3$), reducing $k$ bits to 3 bits in $k - 3$ ANDs; the 3-bit terminal identity $c_0 = (x \oplus z) \land (y \oplus z)$, $c_1 = x \oplus y \oplus z \oplus (c_0 \land z)$ uses **2 ANDs**, achieving **exactly $k - 1$ AND gates** (`10`, `11`, `12` ANDs for $q = 2048, 4096, 8192$ and `7` ANDs for `mod3_u8`).

4. **2-AND Pure-`{AND, XOR}` $\mathbb{F}_3$ Addition/Subtraction & Balanced Dot-Product Trees (NTRU & Wave / Wavelet)**:
   - In canonical NTRU encoding $\{0=(0,0),\ 1=(1,0),\ 2=(0,1)\}$, setting $u_0 = a_0 \oplus b_0$ and $u_1 = a_1 \oplus b_1$ gives $c_0 = (u_0 \oplus a_1) \land (u_0 \oplus b_1)$ and $c_1 = (u_1 \oplus a_0) \land (u_1 \oplus b_0)$ (**2 AND, 6 XOR = 8 gates, AD=1, GD=3**).
   - In Wavelet / Boothby–Bradshaw encoding $\{0=(0,0),\ 1=(1,0),\ 2=(1,1)\}$ [8, 16], setting $x_0 = a_h \oplus b_l$, $x_1 = a_l \oplus b_h$, $x_2 = x_0 \oplus a_l$, $x_3 = x_1 \oplus b_l$ gives addition $c_h = x_0 \land x_1,\ c_l = c_h \oplus (x_2 \land x_3)$ and subtraction $d_h = x_0 \land x_3,\ d_l = d_h \oplus (x_2 \land x_1)$ (**2 AND, 5 XOR = 7 gates, AD=1, GD=4**).
   - Composing 2-AND (AD=2) or 3-AND (AD=1) multipliers with balanced binary trees of 2-AND (AD=1) adders yields $k$-lane $\mathbb{F}_3$ dot products in $4k - 2$ ANDs at $\text{AD} = 2 + \lceil \log_2 k \rceil$ (**14 AND, AD=4** for `dot4`; **30 AND, AD=5** for `dot8`) or $5k - 2$ ANDs at $\text{AD} = 1 + \lceil \log_2 k \rceil$ (**18 AND, AD=3** for `dot4`; **38 AND, AD=4** for `dot8`), and `MAC` / `ntru_s3_divstep_mac` in **4 AND (AD=3)** / **5 AND (AD=2)**.

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (includes integrity checks, strict pure-`{AND, XOR}` / `0`-dead-gate / `0`-unused-input checks, exhaustive tests for all domains $\le 2^{16}$, all HAWK CDT threshold boundaries, 2,048 random vectors per wide gadget, and a fail-closed last-gate mutation control):

```bash
sha256sum -c SHA256SUMS
python3 verify_pqc_r2_circuits.py
```

---

## References

1. T. Chou, R. Niederhagen, E. Persichetti, T. H. Randrianarisoa, K. Reijnders, S. Samardjiska, and M. Trimoska, *"Take your MEDS: Digital Signatures from Matrix Code Equivalence"*, AFRICACRYPT 2023 / IACR ePrint 2022/1559; official implementation `https://github.com/MEDSpqc/meds`.
2. L. Ducas, W. van Woerden, T. Espitau, A. Wallet, and T. Pornin, *"HAWK: Module LIP makes Lattice Signatures Fast, Compact and Simple"*, IACR ePrint 2022/1155; official repositories `https://github.com/hawk-sign/dev` and `https://github.com/hawk-sign/aux`.
3. M. Guerreau and M. Rossi, *"A Not So Discrete Sampler: Power Analysis Attacks on HAWK signature scheme"*, IACR ePrint 2024/1248.
4. C. Abou Haidar, D. Escudero, T. Espitau, C. Hoffmann, K. Takemure, M. Tibouchi, and H. D. Vanegas Madrigal, *"Kettle: Short Post-Quantum Threshold Signatures from the HAWK Signature Scheme"*, IACR ePrint 2026/2288.
5. C. Chen, O. Danba, J. Hoffstein, A. Hülsing, J. Rijneveld, J. M. Schanck, P. Schwabe, W. Whyte, and Z. Zhang, *"NTRU: Algorithm Specifications and Supporting Documentation"* (NIST PQC Round 3 Finalist); reference implementation `https://github.com/jschanck/ntru`.
6. J.-S. Coron, F. Gérard, M. Trannoy, and R. Zeitoun, *"High-order masking of NTRU"*, IACR TCHES 2023.
7. T. Debris-Alazard, N. Sendrier, and J.-P. Tillich, *"Wave: A New Family of Trapdoor One-Way Preimage Sampleable Functions Based on Codes"*, ASIACRYPT 2019.
8. G. Banegas, T. Debris-Alazard, M. Nedeljković, and B. Smith, *"Wavelet: Code-based postquantum signatures with fast verification on microcontrollers"*, IACR ePrint 2021/1432; `https://github.com/waveletc/wavelet`.
9. NIST Circuit Complexity (`https://github.com/usnistgov/Circuits`, `master`) and Bristol Fashion MPC Circuits (`https://nigelsmart.github.io/MPC-Circuits/`).
10. NIST, *"Status Report on the First Round of the Additional Digital Signature Schemes for the NIST Post-Quantum Cryptography Standardization Process"*, NIST IR 8528, October 2024 (`https://nvlpubs.nist.gov/nistpubs/ir/2024/NIST.IR.8528.pdf`).
11. NIST, *"Status Report on the Second Round of the Additional Digital Signature Schemes for the NIST Post-Quantum Cryptography Standardization Process"*, NIST IR 8610, May 2026 (`https://csrc.nist.gov/pubs/ir/8610/final`).
12. C. Abou Haidar, T. Espitau, C. Hoffmann, and M. Tibouchi, *"Maskaglia: A New, Efficient Approach to Masked Discrete Gaussian Sampling"*, CRYPTO 2026 / IACR ePrint 2026/988 (`https://eprint.iacr.org/2026/988`).
13. C. Abou Haidar and C. Hoffmann, *"Knuth–Yao masked (Gaussian) sampling"*, IACR ePrint 2026/2287 (`https://eprint.iacr.org/2026/2287`).
14. E. Eid, A. Greuet, N. Reboud, and R. Zeitoun, *"Efficient High-Order Masking of FrodoKEM's CDT-Based Gaussian Sampler"*, IACR TCHES 2026 / IACR ePrint 2025/1308 (`https://eprint.iacr.org/2025/1308`).
15. C. Abou Haidar, T. Espitau, C. Hoffmann, and M. Tibouchi, *"Slicing Bits and Cutting Costs in CDT Sampling: High-Order Masking of FrodoKEM's Gaussian Sampler, Revisited"*, IACR ePrint 2026/1363 (`https://eprint.iacr.org/2026/1363`).
16. T. J. Boothby and R. W. Bradshaw, *"Bitslicing and the Method of Four Russians Over Larger Finite Fields"*, arXiv:0901.1413 (`https://arxiv.org/abs/0901.1413`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T14:56:44Z`
- **Strongest Prior Published Record Checked:** I found no published gate-level {AND, XOR} netlist with exact AND count and AND-depth for any of these primitives: MEDS mod 4093 or mod 2039 arithmetic, HAWK's bit-exact 78-bit dual-coset sig_gauss CDT, the HAWK L2 or symbreak checks, add/sub mod 18433, NTRU centered Rq_to_S3, mod3_u8, divstep MAC or int32 minmax, or Wave F3 gadgets. The closest prior work is all non-netlist, and the README cites all of it. Boothby–Bradshaw (arXiv:0901.1413) gives 6-operation bitsliced F3 addition in the same (units, sign) encoding; the README claims only to MATCH its 2 nonlinear gates and does not claim to beat it. Coron et al. (TCHES 2023) give high-order masked NTRU gadgets, but no exact Boolean AND-count netlist for Rq_to_S3. Maskaglia (ePrint 2026/988, <5 masked ANDs per HAWK sample), masked Knuth–Yao (ePrint 2026/2287), Eid et al. (ePrint 2025/1308) and Abou Haidar et al. (ePrint 2026/1363) do distribution-level or FrodoKEM masked Gaussian sampling rather than a bit-exact HAWK CDT. The README discloses these openly as cheaper per sample, so they are a different and incomparable objective.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2026/988 (Maskaglia, Abou Haidar–Espitau–Hoffmann–Tibouchi, CRYPTO 2026)
  - https://eprint.iacr.org/2026/2287 (Abou Haidar–Hoffmann, masked Knuth–Yao sampling)
  - https://eprint.iacr.org/2025/1308 (Eid et al., masked FrodoKEM CDT sampler, TCHES 2026)
  - https://eprint.iacr.org/2026/1363 (Slicing Bits and Cutting Costs in CDT Sampling)
  - https://eprint.iacr.org/2024/1248 (Guerreau–Rossi, power analysis of HAWK)
  - https://eprint.iacr.org/2026/2288 (Kettle, threshold HAWK)
  - https://tches.iacr.org/index.php/TCHES/article/view/10281 (Coron–Gérard–Trannoy–Zeitoun, High-order masking of NTRU, TCHES 2023)
  - https://arxiv.org/abs/0901.1413 (Boothby–Bradshaw, bitsliced F3 arithmetic, 6-op addition)
<!-- VERIFYHASH_PRIOR_ART_END -->
