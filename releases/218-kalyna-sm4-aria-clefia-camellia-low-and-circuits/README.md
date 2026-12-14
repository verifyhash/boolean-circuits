# Low-AND and Low-Depth Zero-NOT Boolean Circuits for Kalyna (DSTU 7624:2014) and Full-Round ISO Block Ciphers (SM4-128, ARIA-128, CLEFIA-128, Camellia-128)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25190720.svg)](https://doi.org/10.5281/zenodo.25190720)

Explicit, machine-verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**0 `NOT` gates**, **0 `OR` gates**, **0 dead gates**) across **38 circuits** spanning five standardized 128-bit block ciphers that are absent from both the NIST Circuit Complexity Repository (`usnistgov/Circuits`) and the Bristol Fashion MPC Circuits archive (`nigelsmart.github.io/MPC-Circuits`):

1. **Kalyna (DSTU 7624:2014 / IACR ePrint 2015/650):**
   - All four 8-bit S-boxes $\pi_0, \pi_1, \pi_2, \pi_3$ and their four inverses $\pi_0^{-1}, \pi_1^{-1}, \pi_2^{-1}, \pi_3^{-1}$ at explicitly bounded **AND-depth 4** (**72 AND gates**, `528`–`543` total gates, `GD = 15`–`16`) and **AND-depth 3** (`118`–`126` AND gates, `GD = 12`–`13`). While Goudarzi and Rivain (CHES 2016 [10]) give general $8\times 8$ S-box decompositions using `77` ANDs (generic) and `61` ANDs (improved S-box-dependent) at **unreported AND depth**, and Gewehr et al. [13] provide Verilog ASIC/masking implementations without reporting Boolean AND/AD netlist counts, our circuits provide explicit, machine-verified depth-bounded (`AD <= 4` and `AD <= 3`) zero-`NOT` straight-line Boolean Kalyna S-box netlists.
   - Explicit $8 \times 8$ circulant $\mathbb{F}_{2^8}$ MDS matrix (`kalyna_mds64_xor471_gd6`, `64 -> 64`) in **471 XOR gates** at **gate depth 6**.
   - Full 10-round **Kalyna-128/128** encryption circuits (pre-expanded round keys $K_0, \dots, K_{10}$) spanning **11,772 ANDs** (`AD = 164`, ripple-carry 64-bit whitening adders), **13,012 ANDs at `AD = 54`** (`-67.1%` AND-depth via `AD = 7` Sklansky parallel-prefix 64-bit adders), and **21,492 ANDs at `AD = 44`** (`-73.2%` AND-depth).
2. **Full-Round ISO / National 128-Bit Block Ciphers (Verified First-Published Full-Cipher Netlist Compositions — Pre-Expanded Round Keys and Full On-the-Fly Key Expansion):**
   Built by composing published `28`-AND (`AD = 4`) and `35`-AND (`AD = 3`) $\mathbb{F}_{2^8}$-inversion S-box cores (NIST `usnistgov/Circuits` [7]; Joe Bachir `Joe-b-20/xor-circuit-research` commit `bfe51b5` and E. Volokitin's `28A`/`35A` SM4/ARIA/CLEFIA/Camellia S-box netlists [12]; adapted in VerifyHash 206 [7], plus `19A@AD5` / `20A@AD4` CLEFIA `S0`) with zero-NOT linear layers, parallelized key schedules, and `XNOR` constant folding. These match (`0%` AND / AD change) the implied per-S-box composition counts of [7, 12] while providing standalone, machine-verified full-cipher netlists:
   - **SM4-128** (RFC 8998 / GB/T 32907 / ISO/IEC 18033-3): **3,584 ANDs** (`AD = 128`) and **4,480 ANDs** (`AD = 96`) with pre-expanded round keys (identical circuit for decryption with reversed round keys); **7,168 ANDs** (`AD = 132`) and **8,960 ANDs** (`AD = 99`) with full on-the-fly key schedule.
   - **ARIA-128** (RFC 5794 / KS X 1213): **5,376 ANDs** (`AD = 48`) and **6,720 ANDs** (`AD = 36`) with pre-expanded round keys (identical circuit for decryption with transformed decryption keys); **6,720 ANDs** (`AD = 52`) and **8,400 ANDs** (`AD = 39`) with full key schedule.
   - **CLEFIA-128** (RFC 6114 / ISO/IEC 29192-2): **3,384 ANDs** (`AD = 90`) and **3,456 ANDs** (`AD = 72`) for both encryption and explicit inverse-GFN decryption (`3,384A@AD90`, `3,456A@AD72`); **5,640 ANDs** (`AD = 150`) and **5,760 ANDs** (`AD = 120`) with full key schedule.
   - **Camellia-128** (RFC 3713 / ISO/IEC 18033-3): **4,288 ANDs** (`AD = 76`) and **5,296 ANDs** (`AD = 58`) with pre-expanded subkeys (identical circuit for decryption with reversed subkeys); **5,184 ANDs** (`AD = 92`) and **6,416 ANDs** (`AD = 70`) with full key schedule.

---

## Comparison Against Published Baselines

Live repository checks (December 2026) confirm that neither `usnistgov/Circuits` (`data/slp`) nor `nigelsmart.github.io/MPC-Circuits` ships full-cipher Boolean netlists for Kalyna, SM4, ARIA, CLEFIA, or Camellia.

- **ISO Ciphers (SM4, ARIA, CLEFIA, Camellia):** Because the S-boxes of SM4, ARIA, Camellia, and CLEFIA `S1` are affine-equivalent to $\mathbb{F}_{2^8}$ inversion (AES S-box), composing published `28`-AND (`AD = 4`) and `35`-AND (`AD = 3`) AES/ISO S-box circuits — published in `usnistgov/Circuits` [7] and directly for SM4, ARIA `S2`/`S2^-1`, CLEFIA `S1`, and Camellia `S1` (`28A@AD5`, `35A@AD3`) by E. Volokitin [12] (ePrint 2026/3315; `jeckside/crypto-circuit-records`, crediting the `28`-AND inversion cores to Joe Bachir, `Joe-b-20/xor-circuit-research`, commit `bfe51b5`) — incurs zero additional AND gates or AND-depth. Accordingly, the table below uses the **published `28A`/`35A` S-box composition baseline** ([7, 12]) for SM4, ARIA, and Camellia: the AND and AND-depth gains over that baseline are **`0%`**, and the contribution for these four ISO ciphers is delivering verified, zero-NOT, first-published full-cipher netlists (both pre-expanded RK and full key schedule, plus explicit CLEFIA decryption) with `XNOR` constant folding. (For historical context, earlier `32A`/`33A` S-box compositions in VerifyHash `021/023/024/025` [7] had higher AND counts, e.g., `4,096A` for SM4 and `6,144A` for ARIA.)
- **Kalyna (DSTU 7624:2014):**
  - *Multiplicative complexity (unbounded AND depth):* Goudarzi and Rivain [10] (CHES 2016, IACR ePrint 2016/557; generalized with Vergnaud and Vivek [11], CHES 2017) establish general AND-count decompositions applicable to any $8 \times 8$ S-box: `77` ANDs via their generic method and **`61` ANDs** via their improved S-box-dependent method (`62` ANDs on the CLEFIA S-box; compared to `87` ANDs for BPP-extended). On **AND count alone** (without AND-depth bounds), the GR16 improved method (`61` ANDs/S-box, implying `160 × 61 + 252 = 10,012` ANDs for full Kalyna-128/128 with ripple adders) uses fewer AND gates than our `72`-AND S-box circuits (`11,772` ANDs for full Kalyna-128/128). However, neither [10] nor [11] reports AND depth or publishes explicit Kalyna netlists.
  - *Total gate count (x86-64 SIMD bitslicing):* Sovyn, Khoma, and Podpora [9] published gate-level bitsliced Boolean representations of the Kalyna S-boxes over `{AND, OR, XOR, NOT}` achieving roughly `520` gates (initial bitsliced Kalyna), `~370` total gates per S-box, and `300`–`330` gates per table when minimized jointly — strictly fewer **total gates** than our `528`–`543` total-gate circuits — without reporting AND count or AND depth.
  - *Scope of this release for Kalyna:* Our Kalyna contribution is restricted strictly to **explicit, machine-verified depth-bounded (`AD = 4` and `AD = 3`)** zero-`NOT` `{AND, XOR, XNOR}` S-box and full-cipher netlists (`72A@AD4` and `118`–`126A@AD3` per S-box; `13,012A@AD54` and `21,492A@AD44` full Kalyna-128/128 via Sklansky prefix whitening), plus the `471`-XOR depth-`6` $8 \times 8$ MDS netlist. Within the uncompressed Shannon-basis monomial representations described in Section 1 below (internal reference only: `9 + 49 + 24 = 82A@AD4` for the $(3,3,2)$ partition and `22 + 120 = 142A@AD3` for the $(4,4)$ partition), the rank-1 subspace structure reduces AND count at fixed `AD <= 4` and `AD <= 3`; no improvement over GR16's `61`-AND depth-unbounded method or Sovyn et al.'s total gate count is claimed.

| Cipher (Standard) | Published Baseline (RK) | **This Release: RK Min-AND** | **This Release: RK Min-AD** | **This Release: Full-KS Min-AND / Min-AD** | Status vs. Baseline |
|---|---|---|---|---|---|
| **SM4-128** (RFC 8998 / ISO 18033-3) | `3,584A@AD128` (`128×28A`) / `4,480A@AD96` (`128×35A`) via Volokitin [12] / Bachir [12] / NIST [7] | **3,584A**, `AD=128` | **4,480A**, **`AD=96`** | **7,168A** (`AD=132`) / **8,960A** (**`AD=99`**) | **Ties** (`0%` AND/AD); first published full-cipher netlists |
| **ARIA-128** (RFC 5794 / KS X 1213) | `5,376A@AD48` (`192×28A`) / `6,720A@AD36` (`192×35A`) via Volokitin [12] / Bachir [12] / NIST [7] | **5,376A**, `AD=48` | **6,720A**, **`AD=36`** | **6,720A** (`AD=52`) / **8,400A** (**`AD=39`**) | **Ties** (`0%` AND/AD); first published full-cipher netlists |
| **CLEFIA-128** (RFC 6114 / ISO 29192-2) | `S1`: `28A@AD4` via Volokitin [12] / Bachir [12] / NIST [7]; `S0`: `19A@AD5`/`20A@AD4` via VerifyHash 206 [7] | **3,384A**, `AD=90` (Enc & Dec) | **3,456A**, **`AD=72`** (Enc & Dec) | **5,640A** (`AD=150`) / **5,760A** (**`AD=120`**) | **Ties** component composition (`0%` AND/AD); first published full-cipher netlists |
| **Camellia-128** (RFC 3713 / ISO 18033-3) | `4,288A@AD76` (`144×28A+256 FL`) / `5,296A@AD58` (`144×35A+256 FL`) via Volokitin [12] / Bachir [12] / NIST [7] | **4,288A**, `AD=76` | **5,296A**, **`AD=58`** | **5,184A** (`AD=92`) / **6,416A** (**`AD=70`**) | **Ties** (`0%` AND/AD); first published full-cipher netlists |
| **Kalyna-128/128** (DSTU 7624:2014) | **AND count (depth unreported):** Goudarzi & Rivain [10] (`77A` generic / `61A` improved per $8\times 8$ S-box; implied `10,012A` RK ripple, AD unreported). **Total gates:** Sovyn et al. [9] (`~370g`/S-box over `{AND,OR,XOR,NOT}`, AND/AD unreported). **Hardware Verilog:** Gewehr et al. [13] (no Boolean AND/AD counts). | **11,772A**, `AD=164` (`72A@AD4`/S-box) | **13,012A** (`AD=54`) / **21,492A** (**`AD=44`**, `118–126A@AD3`/S-box) | Pre-expanded RK (`1536 -> 128`) + 16 S-boxes + `471`-XOR MDS | **First published depth-bounded (`AD <= 4`, `AD <= 3`) explicit straight-line Boolean Kalyna netlists**; **higher AND count** than GR16 improved (`61A`, AD unreported) and **higher total gates** than Sovyn et al. [9] |

> **Attribution & Scope Note:** All metrics above are programmatic counts verified directly against `circuits/index.json` by `verify_kalyna_iso_circuits.py`. The `28`-AND (`AD = 4`) and `35`-AND (`AD = 3`) S-box subcircuits used inside SM4-128, ARIA-128, Camellia-128, and CLEFIA-128 (`S1`, which uses `28A@AD4` in both CLEFIA variants since `S0` has `AD = 5` or `AD = 4`) are affine-equivalent realizations of published `28`-AND / `35`-AND $\mathbb{F}_{2^8}$-inversion circuits — published for AES in `usnistgov/Circuits` [7], with the `28`-AND cores credited to Joe Bachir (`Joe-b-20/xor-circuit-research`, commit `bfe51b5`), and published directly as zero-NOT ISO S-box netlists for SM4, ARIA `S2`/`S2^-1`, CLEFIA `S1`, and Camellia `S1` (`28A@AD5`, `35A@AD3`) by E. Volokitin [12] (ePrint 2026/3315; `jeckside/crypto-circuit-records`), as well as VerifyHash 206 [7] alongside CLEFIA `S0` (`19A@AD5`, `20A@AD4`). No claim of AND or AND-depth improvement over those `28A`/`35A` S-box compositions [7, 12] is made for the four ISO ciphers, and no claim of proven global gate-count or multiplicative-complexity optimality is made for any 8-bit S-box or full-round block cipher. For Kalyna, Goudarzi and Rivain [10] achieve fewer AND gates per arbitrary $8 \times 8$ S-box (`61A` improved, `77A` generic; AD unreported), prior `32A`/`33A` S-box realizations in [12] achieve smaller *total* gate counts per AES-family S-box (`105`–`110g`), and Sovyn et al. [9] achieve smaller *total* gate counts (`~370g` per Kalyna S-box, `300`–`330g` jointly over `{AND, OR, XOR, NOT}`) than our `528`–`543g` Kalyna S-box netlists; the Kalyna circuits here target explicitly bounded AND depth (`AD <= 4` and `AD <= 3`) and zero-`NOT` `{AND, XOR, XNOR}` evaluation for Boolean masking, MPC, and FHE.

---

## Intrinsic Algebraic Structure

### 1. Bilinear Rank-1 Subspace Decomposition for Kalyna S-Boxes ($\pi_0, \dots, \pi_3, \pi_0^{-1}, \dots, \pi_3^{-1}$)

Each Kalyna S-box $S: \mathbb{F}_2^8 \to \mathbb{F}_2^8$ has algebraic degree `7` in every output coordinate and differential uniformity `8`. Under an input coordinate partition $x = (u, v, z) \in \mathbb{F}_2^3 \times \mathbb{F}_2^3 \times \mathbb{F}_2^2$:

- The non-constant monomial bases $\phi(u) \in \mathbb{F}_2^7$, $\phi(v) \in \mathbb{F}_2^7$, and $\phi(z) \in \mathbb{F}_2^3$ require `4 + 4 + 1 = 9` AND gates (`AD = 2` on $u, v$ and `AD = 1` on $z$).
- Expanding each output coordinate as $S_i(u,v,z) = H_{0,i}(u,v) \oplus z_0 D_{1,i}(u,v) \oplus z_1 D_{2,i}(u,v) \oplus (z_0 z_1) D_{3,i}(u,v)$ yields 32 bilinear forms over $\phi(u) \otimes \phi(v)$ spanning a 32-dimensional subspace $W \subset \mathbb{F}_2^{7 \times 7}$.
- For every one of $\pi_0, \dots, \pi_3$ and $\pi_0^{-1}, \dots, \pi_3^{-1}$, there exists an explicit 10-dimensional annihilator subspace $Q \subset W^\perp \subset \mathbb{F}_2^{7 \times 7}$ whose 39-dimensional kernel $\ker(Q) \supseteq W$ is spanned by **39 rank-1 matrices** $\{a_r \otimes b_r\}_{r=1}^{39}$ over $\mathbb{F}_2^{7 \times 7}$. Evaluating these 39 bilinear products (`AD = 3`) followed by the `3 x 8 = 24` output-coupling products (`AD = 4`) gives an exact zero-NOT realization in **`9 + 39 + 24 = 72` AND gates at `AD = 4`** (compared to `9 + 49 + 24 = 82` ANDs for the full 49-monomial basis).
- Under a balanced $x = (u, v) \in \mathbb{F}_2^4 \times \mathbb{F}_2^4$ partition, $\phi(u), \phi(v) \in \mathbb{F}_2^{15}$ require `11 + 11 = 22` AND gates at `AD = 2`, and an explicit rank-$R_4$ bilinear decomposition $T_S = \sum_{r=1}^{R_4} u_r \otimes v_r \otimes w_r$ of the $15 \times 15 \times 8$ ANF tensor ($R_4 \in [96, 104]$) produces exact **AND-depth 3** zero-NOT circuits in `118`–`126` AND gates.

### 2. Kalyna-128/128 Linear Layer and Parallel-Prefix Modular Whitening

- **Diffusion:** Each 64-bit column applies the DSTU 7624:2014 circulant MDS matrix with first row `(0x01, 0x01, 0x05, 0x01, 0x08, 0x06, 0x07, 0x04)` over $\mathbb{F}_{2^8} = \mathbb{F}_2[x]/(x^8 + x^4 + x^3 + x^2 + 1)$ via an explicit `471`-XOR, depth-`6` straight-line circuit.
- **Modular $2^{64}$ Whitening:** Pre- and post-whitening add two 64-bit words modulo $2^{64}$. Because generate $g_i = a_i \land b_i$ and propagate $p_i = a_i \oplus b_i$ are mutually exclusive ($g_i \land p_i = 0$), prefix carry-merge $G_{hi} \lor (P_{hi} \land G_{lo})$ equals $G_{hi} \oplus (P_{hi} \land G_{lo})$, yielding zero-NOT 64-bit Sklansky prefix adders [8] at exact **AND-depth `7`** (`1` initial generate level + `6` prefix levels). Combining two `AD = 7` whitening adders with 10 rounds of `AD = 4` or `AD = 3` S-boxes lowers total Kalyna-128/128 AND-depth from `164` (ripple-carry) down to **`54`** and **`44`**.

### 3. Algebraic Factorizations and Key-Schedule Alignment in ISO Ciphers

All four ISO full-cipher netlists instantiate affine-adapted variants of published `28`-AND (`AD = 4`) and `35`-AND (`AD = 3`) $\mathbb{F}_{2^8}$-inversion S-box circuits (`usnistgov/Circuits` [7]; E. Volokitin / Joe Bachir [12]; VerifyHash 206 [7]) for SM4, ARIA, Camellia, and CLEFIA `S1`, paired with zero-NOT linear layers and `XNOR` constant folding:

- **SM4-128 Linear Diffusion ($L(B)$):** Factoring $U = B \oplus (B \lll 8)$ (`32` XORs, depth `1`) yields
  $$X_i \oplus L(B) = \big((X_i \oplus (B \lll 18)) \oplus (U \lll 24)\big) \oplus (U \lll 2),$$
  reducing $L(B)$ from `128` XORs to **`96` XORs** (`-25%`, saving `1,024` XORs over 32 rounds) while keeping $X_i \oplus L(B)$ at depth `3`. Round constants $FK_0, \dots, FK_3$ and $CK_0, \dots, CK_{31}$ fold into `XNOR` gates with zero `NOT` gates. In the full-KS circuit, key-schedule round $r$ executes in parallel with encryption round $r - 1$, adding only `+4` AD (`128 -> 132`) or `+3` AD (`96 -> 99`) over pre-expanded round keys.
- **ARIA-128 Parallel Key Schedule & Involution:** The 16-byte involution $A$ uses the explicit `384`-XOR, depth-`4` straight-line circuit (`VerifyHash 018`), and $CK_1, CK_2, CK_3$ fold via `XNOR`. Because $W_1, W_2, W_3$ are computed in 3 rounds parallel to encryption rounds 1–3, full-KS ARIA-128 adds only `+4` AD (`48 -> 52`) or `+3` AD (`36 -> 39`) over pre-expanded round keys.
- **CLEFIA-128 GFN & Dual Diffusion:** Composes the `19A@AD5` (Min-AND) and `20A@AD4` (Min-AD) `S0` circuits with the `28A@AD4` `S1` circuit (Volokitin / Bachir [12]; NIST [7]; VerifyHash 206 [7] — because `AD(S1) = 4 <= AD(S0)` in both variants, `28A@AD4` achieves both lowest AND count in this release and minimum round depth `AD = 5` / `AD = 4`), the `91`-XOR depth-`6` $M_0$ and `101`-XOR depth-`7` $M_1$ linear circuits (`VerifyHash 018`), and zero-NOT `XNOR` folding of all 60 RFC 6114 `CON128` constants.
- **Camellia-128 $P$-Layer & Zero-NOT $FL/FL^{-1}$:** Realizes `S2, S3, S4` from `S1` via zero-gate wire rotations, instantiates explicit `130`-XOR depth-`7` and `151`-XOR depth-`5` $P$-layer subcircuits (note: the Camellia $P$-function itself admits a standard 4-step 32-bit rotate-and-XOR realization in `128` XORs at standalone depth `4` [5], which strictly dominates both subcircuits in XOR count and standalone depth), folds $\Sigma_1, \dots, \Sigma_4$ via `XNOR`, and evaluates the 32-bit `OR` in $FL / FL^{-1}$ strictly over `{AND, XOR}` via $a \lor b = (a \oplus b) \oplus (a \land b)$ (`0 NOT` gates, `64` ANDs and `AD = 2` per $FL/FL^{-1}$ block).

---

## Verified Circuit Inventory (`circuits/index.json`)

### Table 1: Kalyna 8-Bit S-Boxes ($\pi_0, \dots, \pi_3$ and $\pi_0^{-1}, \dots, \pi_3^{-1}$, MSB-first)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `kalyna_pi0_a72_ad4_g540_gd15` | `8 -> 8` | **540** | **72** | 454 | 14 | 0 | 15 | **4** |
| `kalyna_pi0_a126_ad3_g803_gd13` | `8 -> 8` | **803** | **126** | 674 | 3 | 0 | 13 | **3** |
| `kalyna_pi1_a72_ad4_g533_gd16` | `8 -> 8` | **533** | **72** | 439 | 22 | 0 | 16 | **4** |
| `kalyna_pi1_a125_ad3_g783_gd12` | `8 -> 8` | **783** | **125** | 653 | 5 | 0 | 12 | **3** |
| `kalyna_pi2_a72_ad4_g540_gd16` | `8 -> 8` | **540** | **72** | 453 | 15 | 0 | 16 | **4** |
| `kalyna_pi2_a126_ad3_g790_gd12` | `8 -> 8` | **790** | **126** | 660 | 4 | 0 | 12 | **3** |
| `kalyna_pi3_a72_ad4_g528_gd15` | `8 -> 8` | **528** | **72** | 439 | 17 | 0 | 15 | **4** |
| `kalyna_pi3_a123_ad3_g781_gd13` | `8 -> 8` | **781** | **123** | 655 | 3 | 0 | 13 | **3** |
| `kalyna_pi0_inv_a72_ad4_g537_gd15` | `8 -> 8` | **537** | **72** | 450 | 15 | 0 | 15 | **4** |
| `kalyna_pi0_inv_a119_ad3_g737_gd13` | `8 -> 8` | **737** | **119** | 615 | 3 | 0 | 13 | **3** |
| `kalyna_pi1_inv_a72_ad4_g543_gd15` | `8 -> 8` | **543** | **72** | 458 | 13 | 0 | 15 | **4** |
| `kalyna_pi1_inv_a120_ad3_g778_gd13` | `8 -> 8` | **778** | **120** | 655 | 3 | 0 | 13 | **3** |
| `kalyna_pi2_inv_a72_ad4_g540_gd15` | `8 -> 8` | **540** | **72** | 448 | 20 | 0 | 15 | **4** |
| `kalyna_pi2_inv_a121_ad3_g773_gd12` | `8 -> 8` | **773** | **121** | 649 | 3 | 0 | 12 | **3** |
| `kalyna_pi3_inv_a72_ad4_g532_gd15` | `8 -> 8` | **532** | **72** | 443 | 17 | 0 | 15 | **4** |
| `kalyna_pi3_inv_a118_ad3_g746_gd12` | `8 -> 8` | **746** | **118** | 624 | 4 | 0 | 12 | **3** |

### Table 2: Kalyna $8 \times 8$ MDS Matrix and Full 10-Round Kalyna-128/128 (LSB-first per byte)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `kalyna_mds64_xor471_gd6` | `64 -> 64` | **471** | **0** | 471 | 0 | 0 | 6 | **0** |
| `kalyna128_enc_rk_min_and_a11772_ad164` | `1536 -> 128` | **97,716** | **11,772** | 83,224 | 2,720 | 0 | 595 | **164** |
| `kalyna128_enc_rk_low_ad_a13012_ad54` | `1536 -> 128` | **98,956** | **13,012** | 83,224 | 2,720 | 0 | 256 | **54** |
| `kalyna128_enc_rk_min_ad_a21492_ad44` | `1536 -> 128` | **139,596** | **21,492** | 117,504 | 600 | 0 | 226 | **44** |

### Table 3: Full-Round ISO Block Ciphers — SM4-128, ARIA-128, CLEFIA-128, Camellia-128 (MSB-first)

| Circuit | I/O | Total Gates | AND | XOR | XNOR | NOT | Gate Depth (GD) | AND Depth (AD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `sm4_128_enc_rk_min_and_a3584_ad128` | `1152 -> 128` | **24,832** | **3,584** | 17,024 | 4,224 | 0 | 995 | **128** |
| `sm4_128_enc_rk_min_ad_a4480_ad96` | `1152 -> 128` | **28,544** | **4,480** | 19,584 | 4,480 | 0 | 706 | **96** |
| `sm4_128_enc_full_min_and_a7168_ad132` | `256 -> 128` | **47,616** | **7,168** | 31,377 | 9,071 | 0 | 1,026 | **132** |
| `sm4_128_enc_full_min_ad_a8960_ad99` | `256 -> 128` | **55,040** | **8,960** | 36,497 | 9,583 | 0 | 727 | **99** |
| `aria_128_enc_rk_min_and_a5376_ad48` | `1792 -> 128` | **32,144** | **5,376** | 19,376 | 7,392 | 0 | 417 | **48** |
| `aria_128_enc_rk_min_ad_a6720_ad36` | `1792 -> 128` | **37,424** | **6,720** | 24,848 | 5,856 | 0 | 273 | **36** |
| `aria_128_enc_full_min_and_a6720_ad52` | `256 -> 128` | **41,785** | **6,720** | 25,806 | 9,259 | 0 | 453 | **52** |
| `aria_128_enc_full_min_ad_a8400_ad39` | `256 -> 128` | **48,402** | **8,400** | 32,570 | 7,432 | 0 | 296 | **39** |
| `clefia_128_enc_rk_min_and_a3384_ad90` | `1408 -> 128` | **22,160** | **3,384** | 16,184 | 2,592 | 0 | 793 | **90** |
| `clefia_128_enc_rk_min_ad_a3456_ad72` | `1408 -> 128` | **22,664** | **3,456** | 15,680 | 3,528 | 0 | 589 | **72** |
| `clefia_128_dec_rk_min_and_a3384_ad90` | `1408 -> 128` | **22,160** | **3,384** | 16,184 | 2,592 | 0 | 780 | **90** |
| `clefia_128_dec_rk_min_ad_a3456_ad72` | `1408 -> 128` | **22,664** | **3,456** | 15,680 | 3,528 | 0 | 595 | **72** |
| `clefia_128_enc_full_min_and_a5640_ad150` | `256 -> 128` | **36,814** | **5,640** | 25,618 | 5,556 | 0 | 1,297 | **150** |
| `clefia_128_enc_full_min_ad_a5760_ad120` | `256 -> 128` | **37,612** | **5,760** | 24,920 | 6,932 | 0 | 949 | **120** |
| `camellia_128_enc_rk_min_and_a4288_ad76` | `1792 -> 128` | **25,540** | **4,288** | 15,636 | 5,616 | 0 | 821 | **76** |
| `camellia_128_enc_rk_min_ad_a5296_ad58` | `1792 -> 128` | **29,518** | **5,296** | 19,326 | 4,896 | 0 | 462 | **58** |
| `camellia_128_enc_full_min_and_a5184_ad92` | `256 -> 128` | **30,879** | **5,184** | 18,769 | 6,926 | 0 | 997 | **92** |
| `camellia_128_enc_full_min_ad_a6416_ad70` | `256 -> 128` | **35,743** | **6,416** | 23,312 | 6,015 | 0 | 558 | **70** |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (checks all `38` circuits, `SHA256SUMS`, exhaustive 256/256 S-box tables, 64-basis + 128-random MDS vectors, official DSTU/RFC/ISO KATs + 128 random vectors per cipher including decryption checks, metric parity with `circuits/index.json`, `0 NOT` / `0 dead` gates, and fail-closed last-gate mutation controls):

```bash
sha256sum -c SHA256SUMS
python3 verify_kalyna_iso_circuits.py
```

---

## References

1. R. Oliynykov, I. Gorbenko, O. Kazymyrov, V. Ruzhentsev, O. Kuznetsov, Y. Gorbenko, O. Dyrda, V. Dolgov, A. Pushkaryov, R. Mordvinov, and D. Kaidalov, *A New Encryption Standard of Ukraine: The Kalyna Block Cipher*, DSTU 7624:2014, IACR Cryptology ePrint Archive, Report 2015/650 (2015).
2. ISO/IEC 18033-3 & IETF RFC 8998 / GB/T 32907 (*SM4 Block Cipher*).
3. D. Kwon et al., *New Block Cipher: ARIA*, ICISC 2003, LNCS 2971, pp. 432–445; IETF RFC 5794 / KS X 1213 (*A Description of the ARIA Encryption Algorithm*).
4. T. Shirai, K. Shibutani, T. Akishita, S. Moriai, and T. Iwata, *The 128-Bit Blockcipher CLEFIA*, FSE 2007, LNCS 4593, pp. 181–195; IETF RFC 6114 / ISO/IEC 29192-2.
5. K. Aoki, T. Ichikawa, M. Kanda, M. Matsui, S. Moriai, J. Nakajima, and T. Tokita, *Camellia: A 128-Bit Block Cipher Suitable for Multiple Platforms — Design and Analysis*, SAC 2000, LNCS 2012, pp. 39–56; IETF RFC 3713 / ISO/IEC 18033-3.
6. J. Boyar and R. Peralta, *A Small Depth-16 Circuit for the AES S-Box*, IFIP SEC 2012, IFIP AICT 376, pp. 287–298 (IACR ePrint 2011/332); Z. Wei, S. Sun, L. Hu, M. Wei, J. Boyar, and R. Peralta, *Scrutinizing the Tower Field Implementation of the $\mathbb{F}_{2^8}$ Inverter — with Applications to AES, Camellia, and SM4*, IACR ePrint 2019/738 (2019).
7. NIST Circuit Complexity Project (`https://github.com/usnistgov/Circuits`, M. Nasr 28-AND and 35-AND AD-3 AES S-box circuits, 2026); Nigel Smart, *Bristol Fashion MPC Circuits* (`https://nigelsmart.github.io/MPC-Circuits/`); VerifyHash Circuit Releases `018`, `021`, `023`, `024`, `025`, and `206` (`https://github.com/VerifyHash`, 2026).
8. J. Sklansky, *Conditional-Sum Addition Logic*, IRE Transactions on Electronic Computers, EC-9(2):226–231 (1960).
9. Y. Sovyn, V. Khoma, and M. Podpora, *Bitsliced Implementation of Non-Algebraic 8×8 Cryptographic S-Boxes Using x86-64 Processor SIMD Instructions*, IEEE Transactions on Information Forensics and Security (2023), `https://ieeexplore.ieee.org/document/9956818`; Y. Sovyn et al., *Heuristic Method for Bitsliced Representation of Randomly Generated 8×8 Cryptographic S-Box*, Ukrainian Journal of Information Technology (2021), `https://ena.lpnu.ua/handle/ntb/61543`, and CEUR-WS Vol. 3421, Paper 2 (`https://ceur-ws.org/Vol-3421/paper2.pdf`); Y. Sovyn and V. Khoma, *Software Bitsliced Implementation of Kalyna Cipher*, `https://csecurity.kubg.edu.ua/index.php/journal/article/view/140`.
10. D. Goudarzi and M. Rivain, *On the Multiplicative Complexity of Boolean Functions and Bitsliced Higher-Order Masking*, CHES 2016, LNCS 9813, pp. 429–448, IACR Cryptology ePrint Archive, Report 2016/557 (`https://eprint.iacr.org/2016/557`).
11. D. Goudarzi, M. Rivain, D. Vergnaud, and S. Vivek, *Generalized Polynomial Decomposition for S-boxes with Application to Side-Channel Countermeasures*, CHES 2017, LNCS 10529, pp. 154–174 (`https://link.springer.com/chapter/10.1007/978-3-319-66787-4_8`).
12. E. Volokitin, *Breaking Low-Depth Linear Layer and ISO/IEC S-Box Circuit Records via Layer-Wise Shared-Pair Trees, DAG-Adjacent Value-Set Search, and 2,040-Automorphism Tower-Field Transfer*, IACR Cryptology ePrint Archive, Report 2026/3315 (2026), `https://eprint.iacr.org/2026/3315`, with public zero-NOT SM4/ARIA/CLEFIA/Camellia S-box netlists at `https://github.com/jeckside/crypto-circuit-records` (crediting the 28-AND inversion cores to Joe Bachir, `https://github.com/Joe-b-20/xor-circuit-research`, commit `bfe51b5`).
13. C. Gewehr, L. Aksoy, M. Rodinko, R. Oliynykov, and S. Pagliarini, *Kalyna Block Cipher: From Design Space Exploration to ASIC Design*, arXiv:2607.22269 (2026), `https://arxiv.org/abs/2607.22269`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T12:02:26Z`
- **Strongest Prior Published Record Checked:** Kalyna S-boxes: Goudarzi & Rivain, CHES 2016 (ePrint 2016/557) give 61 ANDs (improved, S-box-dependent) and 77 ANDs (generic) per arbitrary 8x8 S-box, with AND depth unreported. Sovyn et al. give bitsliced Kalyna S-boxes at ~370 total gates (~520 initially) over {AND,OR,XOR,NOT}, with AND count and depth unreported. Both are honestly cited, and the README concedes both dimensions. I found no published depth-bounded (AD≤4/AD≤3) Kalyna S-box netlist, Kalyna MDS SLP, or full Kalyna netlist. ISO ciphers: the prior art is the published 28A@AD4 and 35A@AD3 F_2^8-inversion S-box circuits (usnistgov/Circuits; Volokitin ePrint 2026/3315 / Bachir). The README explicitly states a 0% AND/AD tie with that per-S-box composition baseline and claims only first-published verified full-cipher netlists.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2016/557 (Goudarzi–Rivain CHES 2016, 61A/77A generic 8x8 S-box, AND depth unreported)
  - https://link.springer.com/chapter/10.1007/978-3-319-66787-4_8 (Goudarzi–Rivain–Vergnaud–Vivek CHES 2017)
  - https://arxiv.org/pdf/2607.22269 (Gewehr et al., Kalyna ASIC design space exploration)
  - https://core.ac.uk/download/327690888.pdf (Ukrainian bitsliced Kalyna, ~520 gates per S-box)
  - https://ela.kpi.ua/bitstreams/6c2a99b1-c43d-4f75-b403-45b852a97152/download (KPI S-box optimization applied to Kalyna 8-bit S-boxes; no AND-depth figures in snippet)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST circuit list, no Kalyna/SM4/ARIA/CLEFIA/Camellia full cipher)
  - https://eprint.iacr.org/2026/726 (Kim et al. low-depth bitsliced S-box search; AES/Ascon only)
  - https://www.doi.org/10.46586/TOSC.V2020.I1.144-184 (Low AND Depth and Efficient Inverses, ToSC 2020)
<!-- VERIFYHASH_PRIOR_ART_END -->
