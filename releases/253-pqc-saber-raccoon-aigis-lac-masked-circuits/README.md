# Masking-Friendly Pure-{AND, XOR} Boolean Circuits for Saber, Raccoon, Aigis-Enc/Aigis-Sig, and LAC

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25199263.svg)](https://doi.org/10.5281/zenodo.25199263)

This release provides **80** verified masking-friendly pure-`{AND, XOR}` Boolean circuits (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs) targeting four post-quantum cryptographic schemes from the NIST PQC Round 3 Finalists (Saber), the NIST Additional Digital Signatures process (Raccoon), and the China CACR PQC Competition winners (Aigis-Enc, Aigis-Sig, and LAC):

- **Saber (21 circuits)**: NIST PQC Round 3 Finalist (`KULeuven-COSIC/SABER` [1]; masking literature [2, 3, 4, 5]) covering all three parameter sets (`LightSaber`, `Saber`, `FireSaber`: $q = 2^{13}$, $p = 2^{10}$, $T \in \{2^3, 2^4, 2^6\}$, $\mu \in \{10, 8, 6\}$). Provides Signed-Carry-Save centered binomial samplers (`CBD_6` in **4 AND, AD=2**; `CBD_8` in **7 AND, AD=3**; `CBD_10` in **9 AND, AD=3**), dead-LSB power-of-two rounding (`ModSwitch` $q \to p$ in **9 AND** / **AD=4**; encryption $p \to T$ in **6 AND** / **AD=3**), decryption message-bit extraction across all three security levels in **6 AND** / **AD=3**, and 2-share `SecA2B` adders modulo $2^{13}$ (**12 AND** / **AD=5**) and $2^{10}$ (**9 AND** / **AD=5**). All 21 Saber circuits are exhaustively verified (Python for domains $\le 2^{14}$, C++20 over all $2^{20}$ and $2^{26}$ pairs for `SecA2B`).
- **Raccoon (20 circuits)**: Masking-native lattice signature scheme (`masksign/raccoon`, TCHES 2024 [6]) over the 49-bit composite RNS modulus $q = q_1 q_2 = 549{,}824{,}583{,}172{,}097$ with sparse Solinas primes $q_1 = 16{,}515{,}073 = 2^{24} - 2^{18} + 1$ and $q_2 = 33{,}292{,}289 = 2^{25} - 2^{18} + 1$. Includes Solinas conditional-increment-decrement modular subtraction (**47 AND** for $q_1$, **49 AND** for $q_2$; **AD=7**), disjoint-carry modular addition (**70 / 73 AND**, **AD=7**), Karatsuba + Solinas-fold modular multiplication, dead-LSB `polyr_round` for $\nu_w = 44$ (**8 AND** / **AD=3**) and $\nu_t = 42$ (**11 AND** / **AD=3**), and zero-subtraction dual-bound centered infinity-norm checks across `Raccoon-128`, `Raccoon-192`, and `Raccoon-256` (**93 / 92 / 92 AND**, **AD=6**).
- **Aigis-Enc & Aigis-Sig (25 circuits)**: China CACR PQC Competition winners (`pqcrypto-cn/PQMagic`, ePrint 2019/510 / PKC 2020 [7]). Covers **Aigis-Enc** ($q = 7681 = 15 \cdot 2^9 + 1 = 2^{13} - 2^9 + 1$) with `addmod7681` (**37 AND** / **AD=6**), `submod7681` (**25 AND** / **AD=6**), direct-heap `mulmod7681` (**545 AND** / **AD=44**), all five compression bit-widths $d \in \{1, 3, 4, 9, 10\}$ (`poly_tomsg`, `poly_compress`, `polyvec_compress`), and `ETA_E = 8` `CBD_16` (**15 AND, AD=4**); plus **Aigis-Sig** (`PARAMS=1` $q = 2{,}021{,}377, D = 13, \alpha = 336{,}896$ and `PARAMS=2/3` $q = 3{,}870{,}721, D = 14, \alpha = 645{,}120$) `power2round` (**19 / 20 AND**, **AD=6**) and 6-bucket `decompose` `HighBits` (**46 / 47 AND**, **AD=5**). All 25 Aigis circuits are exhaustively verified (including all $7681^2 = 58{,}997{,}761$ pairs for `mod 7681` binary ops and all $2{,}021{,}377$ / $3{,}870{,}721$ inputs for Aigis-Sig in C++20).
- **LAC (14 circuits)**: China CACR PQC Competition winner (`pqc-lac/lac-intel64`, ePrint 2018/1009 [8]) over the byte-level sparse prime $q = 251 = 2^8 - 5$ plus binary BCH codes. Includes `addmod251` (**22 AND** / **AD=5**), `submod251` (**15 AND** / **AD=5**), direct-heap `mulmod251` (**187 AND** / **AD=23**), official LAC-v3a `D2` lattice decryption (**26 AND** / **AD=10**), BCH Galois-field multipliers in the official `bch128.h` ($\mathbb{F}_{2^8}/(x^8 + x^4 + x^3 + x^2 + 1)$, **24 AND, AD=1**) and `bch192.h`/`bch256.h` ($\mathbb{F}_{2^9}/(x^9 + x^4 + 1)$, **30 AND, AD=1**) bases matching the published Cenk–Özbudak bilinear bounds $\mu_2(8) \le 24$ and $\mu_2(9) \le 30$ [10], $\mathbb{F}_{2^9}$ field inversion $a^{510}$ in **54 AND (AD=4)** via the $\mathbb{F}_8[t]/(t^3 + t + w)$ Adjugate-Norm identity and **81 AND (AD=3)** via a 3-step Frobenius-point chain, and Chien-search nonzero indicators. All 14 LAC circuits are 100% exhaustively verified in Python.

None of Saber, Raccoon, Aigis-Enc/Aigis-Sig, or LAC appear in the NIST Circuit Complexity repository (`usnistgov/Circuits`, `master` [9]) or the Bristol Fashion MPC Circuit collection (`nigelsmart.github.io/MPC-Circuits/` [9]).

*Prior-art attribution note:* For Saber masking, high-order bitsliced and table-based `SecA2B`/rounding/CBD gadgets are studied in Van Beirendonck et al. [2], Kundu et al. [3], Bronchain & Cassiers [4], and Coron et al. [5]; the 2-share `saber_seca2b_10` and `saber_seca2b_13` circuits included here are standard ripple and disjoint-GP Sklansky prefix adders provided for completeness alongside the Signed-Carry-Save CBD and dead-LSB rounding/decryption circuits. For LAC's BCH binary extension fields, the bilinear multiplication ranks $\mu_2(8) \le 24$ and $\mu_2(9) \le 30$ are due to Cenk & Özbudak [10]; our `lac_bch_gf256_mul` and `lac_bch_gf512_mul` netlists provide explicit pure-`{AND, XOR}` realizations matching those bounds in the official LAC polynomial bases (`0x11D` and `0x211`).

---

## Circuit Catalog & Verified Metrics

All metrics below are extracted directly from [`circuits/index.json`](circuits/index.json) and independently checked against every `.slp` file by [`verify_pqc_saber_raccoon_aigis_lac.py`](verify_pqc_saber_raccoon_aigis_lac.py). Every netlist is unmasked and uses strictly `AND` and `XOR` gates (`0 NOT`, `0 XNOR`, `0` constant wires, `0` dead gates, `0` unused inputs), ready for Boolean masking (e.g., ISW/HPC/DOM) or MPC evaluation.

### 1. Saber (`KULeuven-COSIC/SABER` [1]: LightSaber, Saber, FireSaber)

| Gadget | Domain / Official Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `saber_cbd6` | FireSaber ($\mu = 6$): signed $\text{CBD}_6 \in [-3, 3]$ (3-bit two's complement) | **4 AND**, **AD=2** (18g, GD=7) | Exhaustive $64 / 64$ (Python) |
| `saber_cbd8` | Saber ($\mu = 8$): signed $\text{CBD}_8 \in [-4, 4]$ (4-bit two's complement) | **7 AND**, **AD=3** (29g, GD=11) | Exhaustive $256 / 256$ (Python) |
| `saber_cbd10` | LightSaber ($\mu = 10$): signed $\text{CBD}_{10} \in [-5, 5]$ (4-bit two's complement) | **9 AND**, **AD=3** (38g, GD=13) | Exhaustive $1{,}024 / 1{,}024$ (Python) |
| `saber_modswitch_q_to_p` | All levels ($q = 2^{13} \to p = 2^{10}$): $((x + h_1) \gg 3) \bmod 2^{10}$ on `x2..x12` (`x0, x1` dead) | **9 AND** (AD=9, 19g, GD=10) / 15 AND (**AD=4**, 25g, GD=5) | Exhaustive $2{,}048 / 2{,}048$ (Python) |
| `saber_enc_modswitch_t3` | LightSaber ($\epsilon_T = 3$): $((v - 2^9 m + h_1) \gg 7) \bmod 8$ on `v2..v9, m` | **6 AND** (AD=6, 10g, GD=8) / 8 AND (**AD=3**, 12g, GD=5) | Exhaustive $512 / 512$ (Python) |
| `saber_enc_modswitch_t4` | Saber ($\epsilon_T = 4$): $((v - 2^9 m + h_1) \gg 6) \bmod 16$ on `v2..v9, m` | **6 AND** (AD=6, 11g, GD=8) / 8 AND (**AD=3**, 13g, GD=5) | Exhaustive $512 / 512$ (Python) |
| `saber_enc_modswitch_t6` | FireSaber ($\epsilon_T = 6$): $((v - 2^9 m + h_1) \gg 4) \bmod 64$ on `v2..v9, m` | **6 AND** (AD=6, 13g, GD=8) / 9 AND (**AD=3**, 16g, GD=5) | Exhaustive $512 / 512$ (Python) |
| `saber_dec_msg_lightsaber` | LightSaber ($h_2 = 196, \epsilon_T = 3$): $((v + 196 - 2^7 c_m) \gg 9) \bmod 2$ on `v2..v9, cm` | **6 AND** (AD=6, 20g, GD=15) / 10 AND (**AD=3**, 30g, GD=10) | Exhaustive $2{,}048 / 2{,}048$ (Python) |
| `saber_dec_msg_saber` | Saber ($h_2 = 228, \epsilon_T = 4$): $((v + 228 - 2^6 c_m) \gg 9) \bmod 2$ on `v2..v9, cm` | **6 AND** (AD=6, 24g, GD=18) / 12 AND (**AD=3**, 36g, GD=11) | Exhaustive $4{,}096 / 4{,}096$ (Python) |
| `saber_dec_msg_firesaber` | FireSaber ($h_2 = 252, \epsilon_T = 6$): $((v + 252 - 2^4 c_m) \gg 9) \bmod 2$ on `v2..v9, cm` | **6 AND** (AD=6, 32g, GD=24) / 15 AND (**AD=3**, 49g, GD=11) | Exhaustive $16{,}384 / 16{,}384$ (Python) |
| `saber_seca2b_13` | 2-share $\text{SecA2B}$ mod $2^{13}$: $(a + b) \bmod 2^{13}$ | **12 AND** (AD=12, 59g, GD=35) / 41 AND (**AD=5**, 86g, GD=10) | Exhaustive $2^{26} = 67{,}108{,}864$ pairs (C++20) + Python KAT/2,048 |
| `saber_seca2b_10` | 2-share $\text{SecA2B}$ mod $2^{10}$: $(a + b) \bmod 2^{10}$ | **9 AND** (AD=9, 44g, GD=26) / 27 AND (**AD=5**, 59g, GD=10) | Exhaustive $2^{20} = 1{,}048{,}576$ pairs (C++20) + Python KAT/2,048 |

### 2. Raccoon (`masksign/raccoon` [6]: Raccoon-128, Raccoon-192, Raccoon-256)

| Gadget | Domain / Official Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `raccoon_addmod_q1` | RNS prime $q_1 = 16{,}515{,}073 = 2^{24} - 2^{18} + 1$: $(a + b) \bmod q_1$ | **70 AND** (AD=25, 239g, GD=74) / 222 AND (**AD=7**, 585g, GD=22) | Corner KATs + 2,048 random (Python) |
| `raccoon_submod_q1` | RNS prime $q_1 = 16{,}515{,}073 = 2^{24} - 2^{18} + 1$: $(a - b) \bmod q_1$ | **47 AND** (AD=47, 171g, GD=101) / 215 AND (**AD=7**, 730g, GD=23) | Corner KATs + 2,048 random (Python) |
| `raccoon_mulmod_q1` | RNS prime $q_1 = 16{,}515{,}073 = 2^{24} - 2^{18} + 1$: $(a \cdot b) \bmod q_1$ | **1422 AND** (AD=117, 4931g, GD=396) | Corner KATs + 2,048 random (Python) |
| `raccoon_addmod_q2` | RNS prime $q_2 = 33{,}292{,}289 = 2^{25} - 2^{18} + 1$: $(a + b) \bmod q_2$ | **73 AND** (AD=26, 247g, GD=77) / 234 AND (**AD=7**, 609g, GD=22) | Corner KATs + 2,048 random (Python) |
| `raccoon_submod_q2` | RNS prime $q_2 = 33{,}292{,}289 = 2^{25} - 2^{18} + 1$: $(a - b) \bmod q_2$ | **49 AND** (AD=49, 179g, GD=106) / 228 AND (**AD=7**, 773g, GD=23) | Corner KATs + 2,048 random (Python) |
| `raccoon_mulmod_q2` | RNS prime $q_2 = 33{,}292{,}289 = 2^{25} - 2^{18} + 1$: $(a \cdot b) \bmod q_2$ | **1774 AND** (AD=124, 6096g, GD=419) | Corner KATs + 2,048 random (Python) |
| `raccoon_round_nuw44` | `polyr_round` ($\nu_w = 44, q_w = 31$): $((a + 2^{43}) \gg 44) \bmod 31$ on `a43..a48` | **8 AND** (AD=4, 18g, GD=6) / 9 AND (**AD=3**, 19g, GD=5) | Exhaustive $63 / 63$ valid slices (Python) |
| `raccoon_round_nut42` | `polyr_round` ($\nu_t = 42, q_t = 125$): $((a + 2^{41}) \gg 42) \bmod 125$ on `a41..a48` | **11 AND** (AD=6, 24g, GD=8) / 13 AND (**AD=3**, 26g, GD=5) | Exhaustive $251 / 251$ valid slices (Python) |
| `raccoon128_inf_check` | Raccoon-128 ($B_\infty = 41{,}954{,}689{,}765{,}971$): $[|z|_{\pm q} > B_\infty]$ on `z1..z48` (`z0` dead) | **93 AND** (AD=47, 188g, GD=76) / 126 AND (**AD=6**, 239g, GD=14) | Exact boundaries + 2,048 random (Python) |
| `raccoon192_inf_check` | Raccoon-192 ($B_\infty = 47{,}419{,}426{,}657{,}048$): $[|z|_{\pm q} > B_\infty]$ on `z0..z48` | **92 AND** (AD=48, 195g, GD=79) / 103 AND (**AD=6**, 242g, GD=15) | Exact boundaries + 2,048 random (Python) |
| `raccoon256_inf_check` | Raccoon-256 ($B_\infty = 50{,}958{,}538{,}642{,}039$): $[|z|_{\pm q} > B_\infty]$ on `z1..z48` (`z0` dead) | **92 AND** (AD=47, 179g, GD=71) / 97 AND (**AD=6**, 209g, GD=14) | Exact boundaries + 2,048 random (Python) |

### 3. Aigis-Enc & Aigis-Sig (`pqcrypto-cn/PQMagic` [7])

| Gadget | Domain / Official Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `aigis_addmod7681` | Aigis-Enc ($q = 7681 = 2^{13} - 2^9 + 1$): $(a + b) \bmod 7681$ | **37 AND** (AD=14, 124g, GD=41) / 96 AND (**AD=6**, 259g, GD=18) | Exhaustive $7681^2 = 58{,}997{,}761$ pairs (C++20) + Python KAT/2,048 |
| `aigis_submod7681` | Aigis-Enc ($q = 7681 = 2^{13} - 2^9 + 1$): $(a - b) \bmod 7681$ | **25 AND** (AD=25, 92g, GD=55) / 92 AND (**AD=6**, 318g, GD=20) | Exhaustive $7681^2 = 58{,}997{,}761$ pairs (C++20) + Python KAT/2,048 |
| `aigis_mulmod7681` | Aigis-Enc ($q = 7681 = 2^{13} - 2^9 + 1$): $(a \cdot b) \bmod 7681$ | **545 AND** (AD=56, 2031g, GD=188) / 616 AND (**AD=44**, 2241g, GD=128) | Exhaustive $7681^2 = 58{,}997{,}761$ pairs (C++20) + Python KAT/2,048 |
| `aigis_compress_d1` | Aigis-Enc `poly_tomsg` ($d = 1$): $\text{Compress}_{7681}(a, 1) = [1921 \le a \le 5760]$ | **16 AND** (AD=12, 37g, GD=21) / 18 AND (**AD=4**, 43g, GD=11) | Exhaustive $7{,}681 / 7{,}681$ (Python) |
| `aigis_compress_d3` | Aigis-Enc PARAMS 1/3 (`BITS_C2 = 3`): $\text{Compress}_{7681}(a, 3)$ | **34 AND** (AD=23, 104g, GD=61) / 59 AND (**AD=4**, 137g, GD=13) | Exhaustive $7{,}681 / 7{,}681$ (Python) |
| `aigis_compress_d4` | Aigis-Enc PARAMS 2/4 (`BITS_C2 = 4`): $\text{Compress}_{7681}(a, 4)$ | **36 AND** (AD=20, 155g, GD=77) / 97 AND (**AD=4**, 221g, GD=14) | Exhaustive $7{,}681 / 7{,}681$ (Python) |
| `aigis_compress_d9` | Aigis-Enc PARAMS 2 (`BITS_PK/C1 = 9`): $\text{Compress}_{7681}(a, 9)$ | **60 AND** (AD=24, 241g, GD=86) / 196 AND (**AD=18**, 486g, GD=42) | Exhaustive $7{,}681 / 7{,}681$ (Python) |
| `aigis_compress_d10` | Aigis-Enc PARAMS 1/3/4 (`BITS_PK/C1 = 10`): $\text{Compress}_{7681}(a, 10)$ | **71 AND** (AD=32, 292g, GD=106) / 234 AND (**AD=18**, 587g, GD=43) | Exhaustive $7{,}681 / 7{,}681$ (Python) |
| `aigis_cbd16` | Aigis-Enc PARAMS 1 (`ETA_E = 8`): signed $\text{CBD}_{16} \in [-8, 8]$ (5-bit two's complement) | **15 AND**, **AD=4** (67g, GD=16) | Exhaustive $65{,}536 / 65{,}536$ (Python) |
| `aigis_sig_power2round_p1` | Aigis-Sig PARAMS 1 ($q = 2{,}021{,}377, D = 13$): `power2round` high bits $a_1$ | **19 AND** (AD=19, 49g, GD=31) / 28 AND (**AD=6**, 58g, GD=11) | Exhaustive $2{,}021{,}377 / 2{,}021{,}377$ (C++20) + Python KAT/2,048 |
| `aigis_sig_highbits_p1` | Aigis-Sig PARAMS 1 ($q = 2{,}021{,}377, \alpha = 336{,}896$): `decompose` 6-bucket $r_1 \in [0, 5]$ | **46 AND** (AD=43, 149g, GD=107) / 83 AND (**AD=5**, 188g, GD=14) | Exhaustive $2{,}021{,}377 / 2{,}021{,}377$ (C++20) + Python KAT/2,048 |
| `aigis_sig_power2round_p2` | Aigis-Sig PARAMS 2/3 ($q = 3{,}870{,}721, D = 14$): `power2round` high bits $a_1$ | **20 AND** (AD=20, 52g, GD=33) / 29 AND (**AD=6**, 61g, GD=11) | Exhaustive $3{,}870{,}721 / 3{,}870{,}721$ (C++20) + Python KAT/2,048 |
| `aigis_sig_highbits_p2` | Aigis-Sig PARAMS 2/3 ($q = 3{,}870{,}721, \alpha = 645{,}120$): `decompose` 6-bucket $r_1 \in [0, 5]$ | **47 AND** (AD=44, 157g, GD=113) / 91 AND (**AD=5**, 200g, GD=14) | Exhaustive $3{,}870{,}721 / 3{,}870{,}721$ (C++20) + Python KAT/2,048 |

### 4. LAC (`pqc-lac/lac-intel64` [8]: LAC-128, LAC-192, LAC-256)

| Gadget | Domain / Official Specification | Min-AND / Min-AD (`{AND, XOR}`) | Certification |
| :--- | :--- | :--- | :--- |
| `lac_addmod251` | LAC ($q = 251 = 2^8 - 5$): $(a + b) \bmod 251$ | **22 AND** (AD=9, 83g, GD=29) / 49 AND (**AD=5**, 119g, GD=13) | Exhaustive $251^2 = 63{,}001$ pairs (Python) |
| `lac_submod251` | LAC ($q = 251 = 2^8 - 5$): $(a - b) \bmod 251$ | **15 AND** (AD=15, 62g, GD=39) / 49 AND (**AD=5**, 174g, GD=17) | Exhaustive $251^2 = 63{,}001$ pairs (Python) |
| `lac_mulmod251` | LAC ($q = 251 = 2^8 - 5$): $(a \cdot b) \bmod 251$ | **187 AND** (AD=25, 617g, GD=78) / 205 AND (**AD=23**, 617g, GD=58) | Exhaustive $251^2 = 63{,}001$ pairs (Python) |
| `lac_d2_decode_251` | LAC-v3a `D2` lattice decode on $(t_1, t_2) \in [0, 250]^2$: $[|t_1 - 125| + |t_2 - 125| \le 125]$ | **26 AND** (AD=13, 120g, GD=50) / 33 AND (**AD=10**, 109g, GD=29) | Exhaustive $251^2 = 63{,}001$ pairs (Python) |
| `lac_bch_gf256_mul` | LAC-128 BCH $\mathbb{F}_{2^8}/(x^8 + x^4 + x^3 + x^2 + 1)$: bilinear mul (matches Cenk–Özbudak $\mu_2(8) \le 24$ [10]) | **24 AND**, **AD=1** (168g, GD=8) | Exhaustive $65{,}536 / 65{,}536$ pairs (Python) |
| `lac_bch_gf512_mul` | LAC-192/256 BCH $\mathbb{F}_{2^9}/(x^9 + x^4 + 1)$: bilinear mul (matches Cenk–Özbudak $\mu_2(9) \le 30$ [10]) | **30 AND**, **AD=1** (207g, GD=11) | Exhaustive $262{,}144 / 262{,}144$ pairs (Python) |
| `lac_bch_gf512_inv` | LAC-192/256 BCH $\mathbb{F}_{2^9}/(x^9 + x^4 + 1)$: field inversion $a^{510}$ ($0 \mapsto 0$) | **54 AND** (AD=4, 231g, GD=27) / 81 AND (**AD=3**, 616g, GD=40) | Exhaustive $512 / 512$ (Python) |
| `lac_bch_gf256_nonzero` | LAC-128 BCH Chien-search nonzero indicator $\bigvee_{i=0}^7 x_i$ | **7 AND**, **AD=3** (21g, GD=6) | Exhaustive $256 / 256$ (Python) |
| `lac_bch_gf512_nonzero` | LAC-192/256 BCH Chien-search nonzero indicator $\bigvee_{i=0}^8 x_i$ | **8 AND**, **AD=4** (24g, GD=8) | Exhaustive $512 / 512$ (Python) |

---

## Algebraic Structure & Identities

1. **Signed-Carry-Save Centered Binomial Samplers (Saber $\mu \in \{6, 8, 10\}$ & Aigis-Enc $\eta_e = 8$)**:
   - The 1-AND zero-preserving Signed Full Adder identity $x + y - z = -(x \oplus y \oplus z) + 2c$ with $c = x \oplus ((x \oplus y) \land (y \oplus z))$ (and its negated counterpart $-x - y + z = +(x \oplus y \oplus z) - 2c$) reduces mixed $+1/-1$ bit columns directly without separate positive/negative popcounts and subtraction.
   - This yields `saber_cbd6` in **4 AND, AD=2** (degree-3 optimal AD), `saber_cbd8` in **7 AND, AD=3** (degree-5 optimal AD), `saber_cbd10` in **9 AND, AD=3** (degree-5 optimal AD), and `aigis_cbd16` in **15 AND, AD=4**.

2. **Dead-LSB Constant Folding & MSB-Carry Cancellation (Saber Rounding & Decryption)**:
   - In `saber_modswitch_q_to_p` ($h_1 = 4$) and `saber_enc_modswitch_t*`, bits $x_0, x_1$ never enter bit 2, collapsing the map to a 10-bit or 7-bit prefix-AND incrementer with $m$ XORed onto the MSB at **0 AND** cost (**6 AND** / **AD=3**).
   - In `saber_dec_msg_*` across all three Saber security levels ($h_2 \in \{196, 228, 252\}$, all divisible by 4), setting $s = 8 - \epsilon_T$ gives $(h_2 / 4) \gg s = 2^{\epsilon_T - 2} - 1$. Writing $-c_m = \overline{c_m} + 1 - 2^{\epsilon_T}$ cancels the high constant into a single power of two $2^{\epsilon_T - 2}$, whose addition onto bit $\epsilon_T - 1$ reduces to a single XOR $X_{\epsilon_T - 1} \oplus X_{\epsilon_T - 2}$ (**6 AND** Min-AND and **AD=3** Min-AD across all three variants).

3. **Solinas Conditional-Increment-Decrement & Disjoint-Carry Arithmetic ($q = 2^k - 2^m + 1$)**:
   - Raccoon's RNS primes ($q_1 = 2^{24} - 2^{18} + 1$, $q_2 = 2^{25} - 2^{18} + 1$) and Aigis-Enc's prime ($q = 2^{13} - 2^9 + 1$) share the Solinas structure $q = 2^k - 2^m + 1$.
   - For modular subtraction $(a - b) \bmod q$, adding $q \equiv 1 - 2^m \pmod{2^k}$ conditionally on borrow `bor` runs an $m$-bit conditional incrementer producing carry $c_m \le \text{bor}$, followed by a $(k - m - 1)$-bit conditional decrementer driven by $b_m = \text{bor} \oplus c_m$ (**0 ANDs**), achieving exactly $2k - 1$ AND gates (`25` for $q=7681$, `47` for $q_1$, `49` for $q_2$).
   - For modular addition $(a + b) \bmod q$, the carry-out $s_k$ of $a + b$ and the carry-out $c_k$ of $s[0..k-1] + (2^m - 1)$ are mutually exclusive ($s_k \land c_k = 0$), so $\text{ov} = s_k \oplus c_k$ uses **0 ANDs**, giving $3k - 2$ AND gates (`37` for $q=7681$, `70` for $q_1$, `73` for $q_2$).
   - In all Min-AD parallel-prefix circuits (`add_prefix`, `sub_prefix`, `cmp_gt_const`), the inductive disjointness invariant $G_i \land P_i = 0$ replaces every prefix-level `OR` with a zero-AND `XOR`: $G_{\text{hi}} \lor (P_{\text{hi}} \land G_{\text{lo}}) = G_{\text{hi}} \oplus (P_{\text{hi}} \land G_{\text{lo}})$.

4. **Dead-LSB Rounding, Dual-Bound Infinity-Norm Checks & 6-Bucket LSB Collapse (Raccoon & Aigis-Sig)**:
   - In Raccoon `polyr_round`, bits `0..42` ($\nu_w = 44$) and `0..40` ($\nu_t = 42$) are dead; testing the wrap thresholds $31$ and $125$ directly from the input slice runs in parallel with the incrementer (**AD=3**, **0 MUX ANDs** via $x_i \oplus \text{eq}$).
   - Raccoon's centered infinity-norm check $|z|_{\pm q} > B_\infty$ is algebraically identical to $B_\infty < z < q - B_\infty$. Because $z > q - B_\infty - 1 \implies z > B_\infty$, the conjunction simplifies to $[z > B_\infty] \oplus [z > q - B_\infty - 1]$ (**0 extra ANDs**, eliminating 49-bit conditional negation `q - z` completely; for Raccoon-128 and Raccoon-256, `z0` is also dead because both bounds are odd).
   - In Aigis-Sig `decompose`, $(q - 1) = 6\alpha$ and every threshold $T_k = (2k + 1)\gamma_2$ is divisible by $2^9$ (`PARAMS=1`) or $2^{10}$ (`PARAMS=2/3`). Collapsing the low bits into $z = \bigvee a_{\text{lo}}$ reduces the 21/22-bit decomposition to 13 bits; the 6 monotonic threshold bits $(b_0, \dots, b_5)$ encode $r_1 \in [0, 5]$ (including the $6 \mapsto 0$ wrap-around) with **0 ANDs**: $r_0 = \bigoplus_{k=0}^5 b_k$, $r_1 = b_1 \oplus b_3$, $r_2 = b_3 \oplus b_5$. In the Min-AD variant, evaluating $[a_{\text{hi}} > M_k] \oplus ([a_{\text{hi}} == M_k] \land z)$ concurrently achieves **AD=5**.

5. **Byte-Modulus $2^8 \equiv 5$, Comparator-Free `D2` Lattice Decode & 54-AND $\mathbb{F}_{2^9}$ Adjugate-Norm Inversion (LAC)**:
   - For $q = 251 = 2^8 - 5$, conditional subtraction of $5 \cdot \text{bor}$ uses **15 ANDs** for `lac_submod251`, disjoint-carry addition uses **22 ANDs** for `lac_addmod251`, and direct-heap partial-product folding via $2^8 \equiv 1 + 4 \pmod{251}$ yields `lac_mulmod251` in **187 ANDs**.
   - For LAC-v3a `D2` decoding on $(t_1, t_2) \in [0, 250]^2$, setting $u_i = (t_i + 3) \bmod 256$ and $s_i = \overline{u_{i,7}}$ gives $|t_i - 125| = (u_i[0..6] \oplus s_i) + s_i$ with zero comparators or MUXes. Because $\text{tot} = |t_1 - 125| + |t_2 - 125| \in [0, 250]$ satisfies $\text{tot} \le 125 \iff \text{tot} + 2 < 128$, absorbing $+2$ into column 1 of the bit heap extracts the decrypted bit directly as $\overline{(\text{tot} + 2)_7}$ (**26 ANDs** Min-AND / **AD=10** Min-AD).
   - For LAC-192/256 BCH decoding over $\mathbb{F}_{2^9}/(x^9 + x^4 + 1)$, the explicit $\mathbb{F}_2$-linear isomorphism to $\mathbb{F}_8[t]/(t^3 + t + w)$ (with $\mathbb{F}_8 = \mathbb{F}_2[w]/(w^3 + w + 1)$) yields a **54-AND, AD=4** inversion circuit: the adjugate $u = (u_0, u_1, u_2)$ costs 3 $\mathbb{F}_8$-muls (**18 ANDs**, AD=1), the norm $\det = a_0(a_0^2 + a_1^2 + a_2^2) + w a_1(a_1^2 + a_0 a_2 + a_2^2) + w^2 a_2^3$ costs $6 + 6 + 3 = \mathbf{15\text{ ANDs}}$ (AD=2), $\det^{-1} = (\det^3)^2 \in \mathbb{F}_8$ costs **3 ANDs** (AD=3), and $\det^{-1} \cdot u$ costs **18 ANDs** (AD=4). An alternative 3-step Frobenius-point chain ($x \mapsto x^3 \mapsto x^{15} \mapsto x^{255} \mapsto x^{510}$) reduces the $t = 0$ evaluation slot from 6 to 3 ANDs per step, giving **81 ANDs at AD=3**.

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (includes SHA-256 integrity checks, strict pure-`{AND, XOR}` / `0`-dead-gate / `0`-unused-input checks, exhaustive tests for all 46 circuits with domains $\le 2^{18}$, boundary KATs + 2,048 random vectors for wide gadgets, and a fail-closed last-gate mutation control on every circuit):

```bash
sha256sum -c SHA256SUMS
python3 verify_pqc_saber_raccoon_aigis_lac.py
```

---

## References

1. J.-P. D'Anvers, A. Karmakar, S. Sinha Roy, and F. Vercauteren, *"Saber: Module-LWR Based Key Exchange, CPA-Secure Encryption and CCA-Secure KEM"*, AFRICACRYPT 2018 / NIST PQC Round 3 Finalist; official implementation `https://github.com/KULeuven-COSIC/SABER`.
2. M. Van Beirendonck, J.-P. D'Anvers, A. Karmakar, J. Balasch, and I. Verbauwhede, *"A Side-Channel-Resistant Implementation of SABER"*, ACM JETC 17(2) / IACR ePrint 2020/733.
3. S. Kundu, J.-P. D'Anvers, M. Van Beirendonck, A. Karmakar, and I. Verbauwhede, *"Higher-Order Masked Saber"*, SCN 2022 / IACR ePrint 2022/391.
4. O. Bronchain and G. Cassiers, *"Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit: with Application to Lattice-Based KEMs"*, IACR TCHES 2022(4):553–588 / IACR ePrint 2022/158.
5. J.-S. Coron, F. Gérard, S. Montoya, and R. Zeitoun, *"High-Order Table-Based Conversion Algorithms and Masking Lattice-Based Cryptography"*, IACR TCHES 2022(2):1–40 / IACR ePrint 2021/1615.
6. R. del Pino, S. Katsumata, M. Maller, F. Mouhartem, T. Prest, and M.-J. O. Saarinen, *"Raccoon: A Masking-Friendly Signature Scheme"*, NIST Additional Digital Signatures Round 1 / IACR TCHES 2024; official implementation `https://github.com/masksign/raccoon`.
7. J. Zhang, Y. Yu, S. Fan, Z. Zhang, and K. Yang, *"Tweaking the Asymmetry of Asymmetric-Key Cryptography on Lattices: KEMs and Signatures of Smaller Sizes"*, PKC 2020 / IACR ePrint 2019/510; official PQMagic implementation `https://github.com/pqcrypto-cn/PQMagic`.
8. X. Lu, Y. Liu, D. Jia, H. Xue, J. He, Z. Zhang, Z. Liu, H. Yang, B. Li, and K. Wang, *"LAC: Practical Ring-LWE Based Public-Key Encryption with Byte-Level Modulus"*, IACR ePrint 2018/1009; official implementation `https://github.com/pqc-lac/lac-intel64`.
9. NIST Circuit Complexity Project (`https://github.com/usnistgov/Circuits`, `master`) and Bristol Fashion MPC Circuits (`https://nigelsmart.github.io/MPC-Circuits/`).
10. M. Cenk and F. Özbudak, *"On multiplication in finite fields"*, Journal of Complexity 26(2):172–186 (2010), Table 1.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T15:08:38Z`
- **Strongest Prior Published Record Checked:** I found no published gate-level {AND,XOR} netlist or exact AND count/AND-depth for any of the bundled gadgets: Raccoon q1/q2 add/sub/mul mod, polyr_round, infinity-norm checks, Aigis-Enc mod-7681 arithmetic, compress and CBD16, Aigis-Sig power2round/HighBits, LAC mod-251 arithmetic and D2 decode, or GF(2^9)/(x^9+x^4+1) inversion. The closest prior work is algorithmic or gadget-level masking without explicit netlists or exact unmasked AND metrics: Bronchain & Cassiers, TCHES 2022(4) / ePrint 2022/158 (bitsliced Saber conversions); Van Beirendonck et al., ePrint 2020/733; Kundu et al., ePrint 2022/391; Coron et al., ePrint 2021/1615; and the masked prime-modulus SecADD work (ePrint 2024/114; CiC 1(2) paper 9). The only matched prior metrics are the GF(2^8) and GF(2^9) bilinear multipliers (24 and 30 AND), which tie Cenk & Özbudak's bounds μ2(8) ≤ 24 and μ2(9) ≤ 30 (J. Complexity 26(2), 2010). The README explicitly presents these as realizations that match those bounds and attributes them. For comparison, a direct Itoh–Tsujii translation of GF(2^9) inversion (3 multiplications × 30 AND = 90 AND, AND-depth 3) is beaten by the bundled 81-AND/AD=3 and 54-AND/AD=4 circuits.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2024/1291 (Raccoon: A Masking-Friendly Signature Scheme)
  - https://eprint.iacr.org/2025/278 (random-probing secure Raccoon gadgets)
  - https://eprint.iacr.org/2026/2540 (memory-constrained high-order masked Raccoon)
  - https://cic.iacr.org/p/1/2/9/pdf (Assael & Elbaz-Vincent, masked modular addition over Boolean shares)
  - https://eprint.iacr.org/2024/114.pdf (improved secure addition modulo prime)
  - https://eprint.iacr.org/2022/158 (Bronchain & Cassiers, bitsliced A2B/B2A for Kyber/Saber, TCHES 2022(4))
  - https://arxiv.org/pdf/2311.08040 (masking-friendly designs for PQC / Scabbard, masked CBD samplers)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST circuit complexity list)
<!-- VERIFYHASH_PRIOR_ART_END -->
