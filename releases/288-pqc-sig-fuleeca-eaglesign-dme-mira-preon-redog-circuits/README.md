# Pure-`{AND, XOR}` Low-AND Boolean SLP Circuits for NIST PQC Additional Signatures (FuLeeca, EagleSign, DME-Sign, PROV, MIRA, Preon, Picnic3) and K-PQC (REDOG, ENHANCED-pqsigRM)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25237584.svg)](https://doi.org/10.5281/zenodo.25237584)

This release provides **38** verified straight-line-program (SLP) Boolean circuits strictly over the pure basis `{AND, XOR}` (`0 NOT`, `0 XNOR`, `0` dead gates, `0` unused inputs, $f(0) = 0$ identically across all 38 circuits) targeting core algebraic primitives of seven NIST PQC Additional Digital Signature / Round-3 Alternate schemes (**FuLeeca**, **EagleSign**, **DME-Sign**, **PROV**, **MIRA/Mirath**, **Preon**, **Picnic3**) and two K-PQC candidates (**REDOG**, **ENHANCED-pqsigRM**). None of these explicit netlists appear in NIST `usnistgov/Circuits` (`master/data/slp`) [17] or the Bristol Fashion MPC Circuits repository [18].

> **Standardization & Security Context:** FuLeeca [1], EagleSign [2], DME-Sign [3], PROV [4], MIRA [5], and Preon [6] were submitted to Round 1 of the NIST PQC Additional Digital Signatures call (MIRA subsequently merged with MiRitH into Round-2 candidate Mirath [5]; FuLeeca, EagleSign-V1, and DME-Sign underwent structural cryptanalysis in Round 1 [1, 2, 3]). Picnic3 [7] was a NIST PQC Round-3 Alternate signature candidate; REDOG [8] and ENHANCED-pqsigRM [9] are K-PQC candidates.
>
> **Masking / MPC Scope:** Every circuit in this release is a plain unmasked Boolean SLP over `{AND, XOR}`. In share-based Boolean masking (ISW/PINI/HPC) and MPC-in-the-Head / garbled-circuit protocols, `XOR` gates evaluate share-by-share with zero fresh randomness and zero cross-share interaction, so nonlinear randomness cost and round latency are governed by `AND` gate count and multiplicative depth (`AD`). Because `0 NOT` and `0 XNOR` gates appear anywhere in this release, no share complementation is required.

---

## Key Algebraic Identities & Structural Highlights

### 1. FuLeeca $\mathbb{F}_{65521}$ ($p = 2^{16} - 15$) — XOR-Folded 27-AND Lee Weight & MUX-Free Pseudo-Mersenne Arithmetic
- **Disjoint Half-Modulus Indicator & XOR-Folded Lee Weight (`fuleeca_lee_weight_minand`: 27 AND, 72 gates; `fuleeca_lee_weight_minad`: 43 AND, AD=9):**
  In $\mathbb{F}_{65521}$ [1], $\lfloor p/2 \rfloor = 32760 = 2^{15} - 2^3$. On the canonical domain $x \in [0, 65520]$, the events $x_{15} = 1$ and $\bigwedge_{i=3}^{14} x_i = 1$ are strictly disjoint (since $2^{15} + (2^{15} - 8) = 65528 > 65520$), collapsing the sign indicator to
  $$s = \mathbf{1}[x > 32760] = x_{15} \oplus \left(\Bigl(\bigwedge_{i=3}^{14} x_i\Bigr) \land (x_2 \lor x_1 \lor x_0)\right)$$
  in **14 AND gates** at AD=4. Setting $u_i = x_i \oplus s$ ($i = 0, \dots, 14$; 0 ANDs), the Lee weight satisfies the exact identity
  $$\mathrm{wt}_L(x) = \min(x, 65521 - x) \equiv u + (-14)s \pmod{2^{15}}$$
  identically for all $x \in [0, 65520]$. Because $(-14) \bmod 2^{15} = (\texttt{111\_1111\_1111\_0010})_2$, bit 0 needs 0 ANDs, bits 1–3 propagate 3 carry ANDs, and bits 4–13 propagate 10 borrow ANDs via $b_4 = s \oplus c_4$ and $b_{i+1} = b_i \oplus (u_i \land b_i)$, yielding `fuleeca_lee_weight_minand` in **27 AND gates** (with zero multiplexer ANDs) and the signed-magnitude pair `(wt_L(x), s)` (`fuleeca_centered_sign_minand`) in the same **27 AND gates**.
- **MUX-Free Canonical $\mathbb{F}_{65521}$ Arithmetic:** Using $65521 \equiv -15 = 1 - 2^4 \pmod{2^{16}}$, conditional modular correction requires only 15 AND gates (zero multiplexer), giving `fuleeca_fp_neg` (**29 AND**), `fuleeca_fp_sub_minand` (**31 AND**), and `fuleeca_fp_add_minand` (**46 AND**). Folding $2^{16} \equiv 16 - 1 \pmod{65521}$ twice reduces any 32-bit product $P \le 65520^2$ to $U \le 65716 < 2p$ with one final conditional correction, giving `fuleeca_fp_sq` (**354 AND**, exhaustively verified over all 65,521 inputs) and `fuleeca_fp_mul` (**625 AND**).

### 2. EagleSign $\mathbb{Z}_{12289}$ ($q = 3 \cdot 2^{12} + 1$) — 23-AND Centered Infinity-Norm, MUX-Free Arithmetic & Factorized Solinas NTT Butterfly
- **Hamming-Weight-2 XOR-Folded Centered Norm (`eaglesign_q12289_centered_abs_minand`: 23 AND, 70 gates; `eaglesign_q12289_centered_abs_minad`: 32 AND, AD=9):**
  In $\mathbb{Z}_{12289}$ [2] (also shared with Falcon and NewHope), $\lfloor q/2 \rfloor = 6144 = 3 \cdot 2^{11}$. On $x \in [0, 12288]$, $x_{13} = 1$ and $x_{12} \land x_{11} = 1$ are disjoint ($2^{13}+2^{12}+2^{11} = 14336 > 12288$), so $s = \mathbf{1}[x > 6144] = x_{13} \oplus (x_{12} \land x_{11} \land \bigvee_{i=0}^{10} x_i)$ requires **12 ANDs**. With $u_i = x_i \oplus s$ ($i = 0, \dots, 12$),
  $$\min(x, 12289 - x) \equiv u + (2^{12} + 2)s \pmod{2^{13}}$$
  identically for all $x \in [0, 12288]$. Because $4098 = 2^{12} + 2$ has Hamming weight 2, conditional addition requires only **11 ANDs** (0 MUX), yielding **23 AND gates** total.
- **MUX-Free Add/Sub/Neg & Factorized $21845 = 5 \cdot 17 \cdot 257$ Modular Reduction:**
  Using $-12289 \equiv 2^{12} - 1 \pmod{2^{14}}$ eliminates multiplexers in `eaglesign_q12289_neg` (**25 AND**), `eaglesign_q12289_sub_minand` (**27 AND**), and `eaglesign_q12289_add_minand` (**40 AND**). For a 28-bit product $P = a_0 + 2^{12} X \le 12288^2$, computing $k = \lfloor X \cdot 21845 / 2^{16} \rfloor$ via three shift-adds $21845 = (1+2^2)(1+2^4)(1+2^8)$ guarantees $r = X - 3k \in \{0,1,2,3\}$ exhaustively across all $X \in [0, 36863]$, so $r = (X + k) \bmod 4$ costs **1 AND gate** and $W = (r \| a_0) - k \in [-8125, 16383] \subset [-q, 2q-1]$, yielding `eaglesign_q12289_sq` (**316 AND**), `eaglesign_q12289_mul` (**524 AND**), and the shared-product Cooley–Tukey NTT butterfly `eaglesign_q12289_ct_butterfly` (**590 AND**).

### 3. DME-Sign $\mathbb{F}_{2^{48}}$, K-PQC REDOG $\mathbb{F}_{2^{59}}$, and Preon $\mathbb{F}_{2^{64}}$ — AD=1 CRT-with-Multiplicities Multipliers & Tower-Norm Descent Inverters
- **AD=1 Binary Extension-Field Multipliers (CRT with Multiplicities over $\mathbb{F}_2[x]$):**
  Combining $\widehat{M}_2(\ell) \in \{1, 3, 5, 8, 11\}$ ($\ell = 1..5$) [11], Montgomery's 13-multiplication 5-term formula ($\mu_2(5) \le 13$) [10], $\mu_2(6) = 15$ via $\mathbb{P}^1(\mathbb{F}_4)$, $\mu_2(8) = 24$ via $\mathbb{P}^1(\mathbb{F}_4)$ plus one quadratic place, and $\mathbb{F}_2[x]/(x^2+x+1)^2$ carry-propagated multiplication (9 ANDs) yields explicit, pure-`{AND, XOR}` **AD=1** netlists:
  - **DME-Sign** $\mathbb{F}_{2^{48}} = \mathbb{F}_2[t]/\langle t^{48} + t^{17} + t^2 + t + 1 \rangle$ [3]: `dme_gf48_mul` in **224 ANDs at AD=1** ($4.6667$ ANDs/bit; internal reference points: $48^2 = 2304$ schoolbook, $3^4 \cdot 6 = 486$ recursive 2-way Karatsuba) and its official quadratic extension $\mathbb{F}_{q^2} = \mathbb{F}_q[u]/\langle u^2 + t u + 1 \rangle$ `dme_gf48_ext2_mul` in **672 ANDs at AD=1** ($3 \times 224$).
  - **K-PQC REDOG** $\mathbb{F}_{2^{59}} = \mathbb{F}_2[x]/\langle x^{59} + x^7 + x^4 + x^2 + 1 \rangle$ [8]: `redog_gf59_mul` in **282 ANDs at AD=1** ($4.7797$ ANDs/bit; $59^2 = 3481$ schoolbook).
  - **Preon** $\mathbb{F}_{2^{64}} = \mathbb{F}_2[x]/\langle x^{64} + x^4 + x^3 + x + 1 \rangle$ [6]: `preon_gf64_mul` in **312 ANDs at AD=1** ($4.8750$ ANDs/bit; $64^2 = 4096$ schoolbook, $3^6 = 729$ recursive Karatsuba).
  *(Note: We cite Cenk–Özbudak [11], Ballet–Pieltant [12], and Randriambololona [13] for theoretical algebraic-geometry bilinear complexity bounds; these circuits provide fully explicit, verified 0-NOT Boolean SLP realizations.)*
- **Artin–Schreier Tower-Norm Descent Inversion & Norm Maps:**
  Expressing $\mathbb{F}_{2^{2k}} \cong \mathbb{F}_{2^k}[w]/\langle w^2 + w + \gamma \rangle$ ($\mathrm{Tr}_{\mathbb{F}_{2^k}/\mathbb{F}_2}(\gamma) = 1$) gives $N(a + b w) = a^2 + a b + \gamma b^2$ in **1** $\mathbb{F}_{2^k}$ multiplication (`dme_gf48_norm24`: **105 AND, AD=1** via $\mathbb{P}^1(\mathbb{F}_{64})$ with $7 \times 15 = 105$; `preon_gf64_norm32`: **135 AND, AD=1** via $\mathbb{P}^1(\mathbb{F}_{16})$ with $15 \times 9 = 135$) and $x^{-1} = N(x)^{-1} \cdot ((a+b) + bw)$ in $3 \cdot \mathrm{mul}(k) + \mathrm{inv}(k)$ ANDs:
  - **DME-Sign** $48 \to 24 \to 12 \to 6 \to 3$ descent (`dme_gf48_inv`): **507 ANDs at AD=9** ($105 + 42 + 15 + 6 + 3 + 12 + 30 + 84 + 210 = 507$; internal self-derived reference point: standard 8-multiplication Itoh–Tsujii composed with our own 224-AND multiplier would require $8 \times 224 = 1792$ ANDs — a **3.53× reduction**).
  - **Preon** $64 \to 32 \to 16 \to 8 \to 4 \to 2$ descent (`preon_gf64_inv`): **702 ANDs at AD=10** ($135 + 63 + 24 + 9 + 3 + 0 + 6 + 18 + 48 + 126 + 270 = 702$; internal self-derived reference point: 6-multiplication Itoh–Tsujii composed with our own 312-AND multiplier would require $6 \times 312 = 1872$ ANDs — a **2.67× reduction**).

### 4. PROV $\mathbb{F}_{256}$, MIRA/Mirath $\mathbb{F}_{16}$, Picnic3 LowMC, and ENHANCED-pqsigRM Majority Voters
- **Sub-Bilinear Trace-Interpolation Cubes (`mira_gf16_cube`: 4 AND, AD=1; `prov_gf256_cube`: 16 AND, AD=1) & Norm (`prov_gf256_norm16`: 9 AND, AD=1):**
  In $\mathbb{F}_{16} = \mathbb{F}_4[v]/\langle v^2 + v + \gamma \rangle$, $(a + b v)^3 = a^3 + (a^2 b) v + (a b^2) v^2 + b^3 v^3$ has $a b^2 = (a^2 b)^2$, so $a^2 b \in \mathbb{F}_4$ is uniquely determined by its two $\mathbb{F}_2$-traces from evaluating $(a + b \alpha)^3 \in \mathbb{F}_2$ at $\alpha \in \{0, 1, \omega, \infty\}$ (each cube in $\mathbb{F}_4$ is $u_0 \oplus u_1 \oplus u_0 u_1$ = 1 AND), yielding $x \mapsto x^3$ in $\mathbb{F}_{16}$ in **4 ANDs at AD=1** (vs $\mu_2(4) = 9$). Lifting to $\mathbb{F}_{256} = \mathbb{F}_{16}[v]/\langle v^2+v+\gamma \rangle$ evaluates 4 cubes in $\mathbb{F}_{16}$ at $\{0, 1, \alpha, \infty\} \subset \mathbb{P}^1(\mathbb{F}_{16})$, giving $x \mapsto x^3$ in $\mathbb{F}_{256}$ in **16 ANDs at AD=1** (vs $\mu_2(8) = 24$).
- **Strassen & Laderman Matrix-Product Blocks:** Composing Strassen [14] (7 products) and Laderman [15] (23 products) with $\mu_2(4) = 9$ and $\mu_2(8) = 24$ yields explicit AD=1 netlists `mira_gf16_mat2x2_mul` (**63 AND** vs $8 \times 9 = 72$), `mira_gf16_mat3x3_mul` (**207 AND** vs $27 \times 9 = 243$), and `prov_gf256_mat2x2_mul` (**168 AND** vs $8 \times 24 = 192$).
- **Picnic3-L1 LowMC S-Box Layers & ENHANCED-pqsigRM Majority Voters:** Full 129-bit (43 parallel 3-bit S-box) forward (`picnic3_lowmc_sbox_layer_l1`, **129 AND, AD=1**) and inverse (`picnic3_lowmc_invsbox_layer_l1`, **129 AND, AD=1**) layers following Albrecht et al. [7], plus dead-sum-pruned Boyar–Peralta [16] Reed–Muller majority voters `pqsigrm_rm_maj15` (**11 AND, AD=3**, matching the Boyar–Peralta $n - k = 11$ bound) and `pqsigrm_rm_maj31` (**26 AND, AD=4**, matching $31 - 5 = 26$).

---

## Complete Circuit Inventory & Metrics

All metrics below are generated programmatically from [`circuits/index.json`](circuits/index.json) and independently verified by [`verify_pqc_sig_circuits.py`](verify_pqc_sig_circuits.py).

### 1. FuLeeca ($\mathbb{F}_{65521}$, $p = 2^{16} - 15$)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `fuleeca_lee_weight_minand` | FuLeeca F_65521 Lee weight wt_L(x) = min(x, 65521-x), x in [0,65520] (min-AND) | Pure `{AND, XOR}` | **27** | **17** | 72 | 33 | Exhaustive (65,521) |
| `fuleeca_lee_weight_minad` | FuLeeca F_65521 Lee weight wt_L(x) = min(x, 65521-x), x in [0,65520] (min-AD) | Pure `{AND, XOR}` | **43** | **9** | 118 | 19 | Exhaustive (65,521) |
| `fuleeca_centered_sign_minand` | FuLeeca F_65521 centered signed-magnitude (wt_L(x), 1[x>32760]), x in [0,65520] | Pure `{AND, XOR}` | **27** | **17** | 72 | 33 | Exhaustive (65,521) |
| `fuleeca_fp_neg` | FuLeeca F_65521 canonical negation (-x) mod 65521, x in [0,65520] | Pure `{AND, XOR}` | **29** | **18** | 102 | 36 | Exhaustive (65,521) |
| `fuleeca_fp_sub_minand` | FuLeeca F_65521 canonical subtraction (a - b) mod 65521 (minand), a,b in [0,65520] | Pure `{AND, XOR}` | **31** | **31** | 136 | 75 | 2,048 boundary+random |
| `fuleeca_fp_sub_minad` | FuLeeca F_65521 canonical subtraction (a - b) mod 65521 (minad), a,b in [0,65520] | Pure `{AND, XOR}` | **98** | **10** | 305 | 26 | 2,048 boundary+random |
| `fuleeca_fp_add_minand` | FuLeeca F_65521 canonical addition (a + b) mod 65521 (minand), a,b in [0,65520] | Pure `{AND, XOR}` | **46** | **34** | 150 | 70 | 2,048 boundary+random |
| `fuleeca_fp_add_minad` | FuLeeca F_65521 canonical addition (a + b) mod 65521 (minad), a,b in [0,65520] | Pure `{AND, XOR}` | **105** | **15** | 198 | 24 | 2,048 boundary+random |
| `fuleeca_fp_sq` | FuLeeca F_65521 canonical squaring a^2 mod 65521, a in [0,65520] | Pure `{AND, XOR}` | **354** | **65** | 1138 | 140 | Exhaustive (65,521) |
| `fuleeca_fp_mul` | FuLeeca F_65521 canonical multiplication (a * b) mod 65521, a,b in [0,65520] | Pure `{AND, XOR}` | **625** | **66** | 2018 | 144 | 2,048 boundary+random |

### 2. EagleSign ($\mathbb{Z}_{12289}$, $q = 3 \cdot 2^{12} + 1$)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `eaglesign_q12289_centered_abs_minand` | EagleSign Z_12289 centered infinity norm min(x, 12289-x) (minand), x in [0,12288] | Pure `{AND, XOR}` | **23** | **16** | 70 | 23 | Exhaustive (12,289) |
| `eaglesign_q12289_centered_abs_minad` | EagleSign Z_12289 centered infinity norm min(x, 12289-x) (minad), x in [0,12288] | Pure `{AND, XOR}` | **32** | **9** | 79 | 16 | Exhaustive (12,289) |
| `eaglesign_q12289_neg` | EagleSign Z_12289 canonical negation (-x) mod 12289, x in [0,12288] | Pure `{AND, XOR}` | **25** | **16** | 81 | 24 | Exhaustive (12,289) |
| `eaglesign_q12289_sub_minand` | EagleSign Z_12289 canonical subtraction (a - b) mod 12289 (minand), a,b in [0,12288] | Pure `{AND, XOR}` | **27** | **27** | 111 | 57 | 2,048 boundary+random |
| `eaglesign_q12289_sub_minad` | EagleSign Z_12289 canonical subtraction (a - b) mod 12289 (minad), a,b in [0,12288] | Pure `{AND, XOR}` | **74** | **10** | 206 | 23 | 2,048 boundary+random |
| `eaglesign_q12289_add_minand` | EagleSign Z_12289 canonical addition (a + b) mod 12289 (minand), a,b in [0,12288] | Pure `{AND, XOR}` | **40** | **28** | 156 | 68 | 2,048 boundary+random |
| `eaglesign_q12289_add_minad` | EagleSign Z_12289 canonical addition (a + b) mod 12289 (minad), a,b in [0,12288] | Pure `{AND, XOR}` | **86** | **11** | 206 | 23 | 2,048 boundary+random |
| `eaglesign_q12289_sq` | EagleSign Z_12289 canonical squaring a^2 mod 12289, a in [0,12288] | Pure `{AND, XOR}` | **316** | **69** | 1077 | 161 | Exhaustive (12,289) |
| `eaglesign_q12289_mul` | EagleSign Z_12289 canonical multiplication (a * b) mod 12289, a,b in [0,12288] | Pure `{AND, XOR}` | **524** | **70** | 1745 | 166 | 2,048 boundary+random |
| `eaglesign_q12289_ct_butterfly` | EagleSign Z_12289 Cooley-Tukey NTT butterfly (u+w*v, u-w*v) mod 12289 | Pure `{AND, XOR}` | **590** | **85** | 1997 | 209 | 2,048 boundary+random |

### 3. DME-Sign ($\mathbb{F}_{2^{48}} = \mathbb{F}_2[t]/\langle t^{48}+t^{17}+t^2+t+1 \rangle$ & $\mathbb{F}_{q^2} = \mathbb{F}_q[u]/\langle u^2+tu+1 \rangle$)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `dme_gf48_mul` | DME-Sign GF(2^48) = F_2[t]/(t^48+t^17+t^2+t+1) multiplication (224 AND, AD=1) | Pure `{AND, XOR}` | **224** | **1** | 3457 | 26 | 256 boundary+random |
| `dme_gf48_norm24` | DME-Sign norm N: GF(2^48) -> GF(2^24) = F_2[u]/(u^24+u^4+u^3+u+1) (105 AND, AD=1) | Pure `{AND, XOR}` | **105** | **1** | 1726 | 32 | 256 boundary+random |
| `dme_gf48_inv` | DME-Sign GF(2^48) inversion x -> x^(2^48-2) mod (t^48+t^17+t^2+t+1) (507 AND, AD=9) | Pure `{AND, XOR}` | **507** | **9** | 5223 | 145 | 256 boundary+random |
| `dme_gf48_ext2_mul` | DME-Sign GF((2^48)^2) = GF(2^48)[u]/(u^2+t*u+1) multiplication (672 AND, AD=1) | Pure `{AND, XOR}` | **672** | **1** | 10658 | 29 | 256 boundary+random |

### 4. PROV ($\mathbb{F}_{256}$) & MIRA / Mirath ($\mathbb{F}_{16}$)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `prov_gf256_cube` | PROV GF(256) = F_2[x]/(x^8+x^4+x^3+x+1) cube x -> x^3 (16 AND, AD=1) | Pure `{AND, XOR}` | **16** | **1** | 176 | 20 | Exhaustive (256) |
| `prov_gf256_norm16` | PROV norm N: GF(256) -> GF(16) = F_2[u]/(u^4+u+1) (9 AND, AD=1) | Pure `{AND, XOR}` | **9** | **1** | 57 | 11 | Exhaustive (256) |
| `prov_gf256_mat2x2_mul` | PROV GF(256) 2x2 matrix multiplication via Strassen + mu_2(8)=24 (168 AND, AD=1) | Pure `{AND, XOR}` | **168** | **1** | 1096 | 14 | 256 boundary+random |
| `mira_gf16_cube` | MIRA/Mirath GF(16) = F_2[x]/(x^4+x+1) cube x -> x^3 (4 AND, AD=1) | Pure `{AND, XOR}` | **4** | **1** | 31 | 11 | Exhaustive (16) |
| `mira_gf16_mat2x2_mul` | MIRA/Mirath GF(16) 2x2 MinRank block multiplication via Strassen + mu_2(4)=9 (63 AND, AD=1) | Pure `{AND, XOR}` | **63** | **1** | 331 | 9 | 256 boundary+random |
| `mira_gf16_mat3x3_mul` | MIRA/Mirath GF(16) 3x3 MinRank block multiplication via Laderman-23 + mu_2(4)=9 (207 AND, AD=1) | Pure `{AND, XOR}` | **207** | **1** | 1171 | 12 | 256 boundary+random |

### 5. Preon ($\mathbb{F}_{2^{64}}$) & Picnic3 (LowMC-L1)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `preon_gf64_mul` | PREON GF(2^64) = F_2[x]/(x^64+x^4+x^3+x+1) multiplication (312 AND, AD=1) | Pure `{AND, XOR}` | **312** | **1** | 5720 | 27 | 256 boundary+random |
| `preon_gf64_norm32` | PREON norm N: GF(2^64) -> GF(2^32) = F_2[u]/(u^32+u^7+u^3+u^2+1) (135 AND, AD=1) | Pure `{AND, XOR}` | **135** | **1** | 2671 | 32 | 256 boundary+random |
| `preon_gf64_inv` | PREON GF(2^64) inversion x -> x^(2^64-2) mod (x^64+x^4+x^3+x+1) (702 AND, AD=10) | Pure `{AND, XOR}` | **702** | **10** | 8561 | 170 | 256 boundary+random |
| `picnic3_lowmc_sbox_layer_l1` | Picnic3-L1 LowMC full 43-S-box nonlinear layer (129-bit, 129 AND, AD=1) | Pure `{AND, XOR}` | **129** | **1** | 344 | 3 | 264 vectors (8 slice-exhaustive + 256 random) |
| `picnic3_lowmc_invsbox_layer_l1` | Picnic3-L1 LowMC full 43-S-box inverse nonlinear layer (129-bit, 129 AND, AD=1) | Pure `{AND, XOR}` | **129** | **1** | 344 | 3 | 264 vectors (8 slice-exhaustive + 256 random) |

### 6. K-PQC: REDOG ($\mathbb{F}_{2^{59}}$) & ENHANCED-pqsigRM (Reed–Muller Majority Voters)
| Circuit | Function / Domain | Basis | AND | AD | Gates | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `redog_gf59_mul` | K-PQC REDOG GF(2^59) = F_2[x]/(x^59+x^7+x^4+x^2+1) multiplication (282 AND, AD=1) | Pure `{AND, XOR}` | **282** | **1** | 4994 | 27 | 256 boundary+random |
| `pqsigrm_rm_maj15` | K-PQC ENHANCED-pqsigRM 15-input Reed-Muller majority voter HW(x)>=8 (11 AND) | Pure `{AND, XOR}` | **11** | **3** | 60 | 13 | Exhaustive (32,768) |
| `pqsigrm_rm_maj31` | K-PQC ENHANCED-pqsigRM 31-input Reed-Muller majority voter HW(x)>=16 (26 AND) | Pure `{AND, XOR}` | **26** | **4** | 148 | 20 | 2,048 boundary+random |

---

## Independent Verification

Run the standalone zero-dependency verifier (Python 3 stdlib only):

```bash
python3 verify_pqc_sig_circuits.py
```

The verifier parses every `.slp` file in `circuits/`, confirms `0 NOT`, `0 XNOR`, `0` dead gates, `0` unused inputs, and exact metric agreement with `circuits/index.json`, checks functional correctness (exhaustively across all 65,521 elements of $\mathbb{F}_{65521}$, all 12,289 elements of $\mathbb{Z}_{12289}$, all 32,768 inputs of `MAJ_15`, all 256 elements of $\mathbb{F}_{256}$, and all 16 elements of $\mathbb{F}_{16}$, plus 256–2,048 boundary and deterministic random vectors for multi-input and wide-field circuits), and runs a fail-closed last-gate mutation control (`XOR <-> AND`) that must fail on all 38/38 circuits.

To check file integrity:

```bash
sha256sum -c SHA256SUMS
```

---

## References

1. S. Ritterhoff, S. Bitzer, P. Karl, G. Maringer, T. Schamberger, J. Schupp, G. Sigl, A. Wachter-Zeh, and V. Weger, *FuLeeca: A Lee-based Signature Scheme*, NIST PQC Additional Digital Signatures Round 1 Submission (2023). (Cryptanalysis: F. Hörmann and W. van Woerden, 2023.)
2. D. Sow, A. C. Hounkpevi, S. Djimnaibeye, and M. Seck, *EagleSign: A new post-quantum ElGamal-like signature over lattices*, NIST PQC Additional Digital Signatures Round 1 Submission (2023). (Cryptanalysis: L. Pulles and M. Tibouchi, 2023.)
3. I. Luengo, M. Avendaño, and P. Coscojuela, *DME-Sign*, NIST PQC Additional Digital Signatures Round 1 Submission (`DME-3rnds-8vars-48bits-sign`, 2023).
4. L. Goubin, B. Cogliati, J.-C. Faugère, P.-A. Fouque, R. Larrieu, G. Macario-Rat, B. Minaud, and J. Patarin, *PROV: PRovable unbalanced Oil and Vinegar Specification v1.0*, NIST PQC Additional Digital Signatures Round 1 Submission (2023).
5. N. Aragon, L. Bidoux, J.-J. Chi-Domínguez, T. Feneuil, P. Gaborit, R. Neveu, and M. Rivain, *MIRA: a Digital Signature Scheme based on the MinRank problem and the MPC-in-the-Head paradigm*, NIST PQC Additional Digital Signatures Round 1 Submission (2023; merged into Round-2 candidate Mirath, 2024).
6. M.-S. Chen, Y.-S. Chen, C.-M. Cheng, S. Fu, W.-C. Hong, J.-H. Hsiang, S.-T. Hu, P.-C. Kuo, W.-B. Lee, F.-H. Liu, and J. Thaler, *Preon: zk-SNARK based Signature Scheme*, NIST PQC Additional Digital Signatures Round 1 Submission (2023).
7. M. R. Albrecht, C. Rechberger, T. Schneider, T. Tiessen, and M. Zohner, *Ciphers for MPC and FHE*, EUROCRYPT 2015, LNCS 9056, pp. 430–454 (2015); D. Kales and G. Zaverucha, *Improving the Performance of the Picnic Signature Scheme*, ACM CCS 2020 (2020).
8. REDOG Specification Team, *REDOG: REinforced modified Dual-Ouroboros based on Gabidulin codes*, Korean Post-Quantum Cryptography Competition (KpqC) Round 2 (2023–2024).
9. ENHANCED-pqsigRM Specification Team, *ENHANCED-pqsigRM*, Korean Post-Quantum Cryptography Competition (KpqC) (2023–2024).
10. P. L. Montgomery, *Five, Six, and Seven-Term Karatsuba-Like Formulae*, IEEE Transactions on Computers 54(3):362–369 (2005).
11. M. Cenk and F. Özbudak, *On multiplication in finite fields*, Journal of Complexity 26(2):172–186 (2010).
12. S. Ballet and J. Pieltant, *On the tensor rank of multiplication in any extension of $\mathbb{F}_2$*, Journal of Complexity 27(2):230–245 (2011).
13. H. Randriambololona, *Bilinear complexity of algebras and the Chudnovsky–Chudnovsky interpolation method*, Journal of Complexity 28(4):489–517 (2012).
14. V. Strassen, *Gaussian Elimination is not Optimal*, Numerische Mathematik 13:354–356 (1969).
15. J. D. Laderman, *A noncommutative algorithm for multiplying $3 \times 3$ matrices using 23 multiplications*, Bulletin of the AMS 82(1):126–128 (1976).
16. J. Boyar and R. Peralta, *Tight bounds for the multiplicative complexity of symmetric functions*, Theoretical Computer Science 396(1–3):223–246 (2008).
17. NIST Computer Security Resource Center, *Circuit Complexity Project (`usnistgov/Circuits`)*, https://github.com/usnistgov/Circuits.
18. N. P. Smart et al., *Circuits of Basic Functions Suitable for MPC and FHE (Bristol Fashion)*, https://nigelsmart.github.io/MPC-Circuits/.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T12:22:03Z`
- **Strongest Prior Published Record Checked:** No directly comparable published gate-level netlist or exact AND/depth metric exists for ANY of the 38 primitives. The closest concrete public artifacts, all verified by reading them directly: (1) NIST usnistgov/Circuits data/slp/gf/ — GF(2^6) mult at 27 AND / 57 gates / AD=1, GF(2^7) at 40 AND / 84-85 gates / AD=1, and GF(256) over the IDENTICAL polynomial x^8+x^4+x^3+x+1 at 48 AND / 117 gates / AD=1. These are far smaller fields than GF(2^48)/GF(2^59)/GF(2^64); the only direct overlap in field is GF(256), where NIST's 48-AND AD=1 multiplier is strictly worse than the 24-AND AD=1 GF(256) multiplier implied by this bundle's prov_gf256_mat2x2_mul (168 = 7 x 24 Strassen), and far worse than its 16-AND AD=1 prov_gf256_cube. No GF(2^48), GF(2^59), GF(2^64), GF(2^24)/GF(2^32) norm, mod-65521, mod-12289, Lee-weight, NTT-butterfly, GF(16)/GF(256) cube, matrix-product, LowMC-layer, or MAJ_15/MAJ_31 circuit exists in that repo or in Bristol Fashion. (2) Theory the bundle correctly cites rather than beats: Montgomery's 5-term formula (mu_2(5) <= 13) [IEEE TC 54(3), 2005], Cenk-Ozbudak M-hat_2(l) in {1,3,5,8,11} [J. Complexity 26(2), 2010], mu_2(6)=15, mu_2(8)=24, Strassen 7 products (1969), Laderman 23 products (1976), and the Boyar-Peralta symmetric-function bound n - HW(n) [TCS 396, 2008] = 11 for n=15 and 26 for n=31. The bundle's MAJ_15 (11 AND) and MAJ_31 (26 AND) exactly MATCH the Boyar-Peralta bound and are presented as "matching", not beating; the Picnic3 LowMC layers at 129 AND / AD=1 are the standard 3-AND-per-S-box construction attributed to Albrecht et al. (EUROCRYPT 2015). All of these are cited in README with correct numeric values. (3) Published LOWER bound (J. Cryptology 26:280-312): >= 3.52n AND gates for F_{2^n} multiplication, i.e. >= 169 / 208 / 225 for n = 48 / 59 / 64. The bundle's 224 / 282 / 312 are above these bounds, so nothing claimed is impossible. Nothing found ties or beats any headline claim.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits — read the actual directory listing of data/slp (2021-linearmaps/, aes/, gf/, n6/, polymult/, sha/). The gf/ folder holds ONLY four small-field multipliers, headers read verbatim: gf64-630-mult.slp = GF(64)=GF(2^6), X^6+X^3+1, 'Tally: 12 inputs, 6 outputs, 57 gates, 27 AND, 30 XOR', Depth(AND): 1; gf128-730-mult.slp = GF(2^7), 40 AND/85 gates, AD=1; gf128-740-mult.slp = GF(2^7), 40 AND/84 gates, AD=1; gf256-84310-mult.slp = GF(256), X^8+X^4+X^3+X+1, 48 AND/117 gates/AD=1. polymult/ holds only Bin-poly-mult-11..20. No GF(2^24/2^32/2^48/2^59/2^64), no mod-65521/mod-12289, no Lee weight, no NTT butterfly, no GF(16)/GF(256) cube, no matrix product, no LowMC, no MAJ_15/MAJ_31. Confirms README's non-appearance claim.
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion) — full page read. Contains only adder64/sub64/neg64/mult64/mult2_64/divide64/udivide64/zero_equal, aes_128/192/256, Keccak_f, sha256/sha512, and IEEE FP ops. No overlap with any of the 38 primitives. Confirms README's non-appearance claim.
  - https://eprint.iacr.org/2023/377 (Ritterhoff et al., FuLeeca) and https://eprint.iacr.org/2024/353 (FuLeakage: Breaking FuLeeca by Learning Attacks) — scheme + cryptanalysis sources for README ref [1]; neither contains Boolean/gate-level circuits or AND counts for F_65521 arithmetic or Lee weight.
  - https://eprint.iacr.org/2024/333 (Briaud et al., Practical Attack on All Parameters of the DME Signature Scheme) — DME cryptanalysis; its 'Gate Count' table is a security-level estimate, not a GF(2^48) netlist metric.
  - https://eprint.iacr.org/2015/094.pdf (Cenk & Hasan, Some New Results on Binary Polynomial Multiplication) and https://pmc.ncbi.nlm.nih.gov/articles/PMC6774206/ (Find & Peralta, Better Circuits for Binary Polynomial Multiplication, IEEE TC) — best-known bit-multiplication counts are for small n; no explicit n=48/59/64 field-multiplication gate list.
  - https://eprint.iacr.org/2018/091.pdf (Polynomial multiplication over binary finite fields: new upper bounds) — Bernstein Refined Karatsuba / FFT comparisons at low degree; no explicit n=48/59/64 AND-count netlist.
  - https://link.springer.com/article/10.1007/s13389-013-0066-2 (optimized Karatsuba reconstruction) — closed-form ~1.78·n^log2(3) AND asymptotic, i.e. 3^6=729 ANDs at n=64; strictly worse than 312.
  - https://arxiv.org/pdf/1003.1864 (Ballet & Pieltant, On the tensor rank of multiplication in any extension of F_2, J. Complexity 2011) and https://arxiv.org/pdf/1906.07456 + https://arxiv.org/pdf/1107.1184 (tensor-rank surveys) — AG/Chudnovsky-Chudnovsky uniform and asymptotic upper bounds. PDF text extraction failed, so the exact mu_2(48)/mu_2(59)/mu_2(64) table entries could NOT be read; these are in any case existence/interpolation bounds without published explicit bilinear formulas or gate lists at these degrees. Per the burden-of-proof rule, an unread paper is not used to dismiss.
<!-- VERIFYHASH_PRIOR_ART_END -->
