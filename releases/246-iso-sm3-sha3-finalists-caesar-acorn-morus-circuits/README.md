# Zero-NOT Low-AND & Low-Depth Boolean Circuits for ISO Standard SM3, SHA-3 Finalists (Grøstl-256/512, JH, Threefish-256/512), and CAESAR Primitives (ACORN-128v3, MORUS-640/1280)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25195292.svg)](https://doi.org/10.5281/zenodo.25195292)

This release provides **29** verified zero-`NOT` Boolean circuits over `{AND, XOR, XNOR}` (`0 NOT`, `0` constant wires, `0` dead gates) covering **six** international-standard and competition-finalist cryptographic primitive families—**23** full-primitive circuits and **6** standalone algebraic building blocks (`JH S0/S1` and `Grøstl MixBytes`).

A live prior-art audit (2026-12-14) confirms that none of these six primitive families (`SM3`, `Grøstl`, `JH`, `Threefish/Skein`, `ACORN-128v3`, `MORUS-640/1280`) are included in NIST's `usnistgov/Circuits` (`master/data/slp`) or Nigel Smart's `MPC-Circuits` (`https://nigelsmart.github.io/MPC-Circuits/`). For the `Grøstl` S-box layer, this release explicitly composes the published zero-`NOT` AES S-box circuits from NIST `usnistgov/Circuits` (`a28-ad5-g124-gd27`, `a28-ad4-g132-gd22`, and `a35-ad3-g139-gd27`, originally contributed by M. Nasr / NIST 2026) with our factored `MixBytes` straight-line programs and polarity-folded `AddRoundConstant` layers.

---

## Headline Verified Metrics (Programmatically Audited from `circuits/index.json`)

- **ISO/IEC 10118-3 SM3 64-Round Compression (`768→256`):** Spans the full AND-vs.-depth Pareto frontier with 3:2 Carry-Save Adder (CSA) fusion, constant-folded round constants $T_j \lll j$, and off-critical-path `D + W'_j` / `H + W_j` pre-addition: **18,707 AND** (`Low-AND`), **42,240 AND / AD=1,152** (`Balanced` Brent-Kung), and **AD=748 / GD=1,812** (`Low-AD` depth-balanced prefix adders, **-75.7% AD** vs. `Low-AND`), all with **0 NOT**.
- **SHA-3 Finalist Grøstl-256 ($P_{512}, Q_{512}$) & Grøstl-512 ($P_{1024}, Q_{1024}$):** Factored $8 \times 8$ circulant MDS `MixBytes` (`circ(2,2,3,4,5,3,5,7)` over $\mathbb{F}_{2^8}$) achieves **392 XOR** (**-64.7%** vs. 1,112 direct matrix XORs) at `GD=10` and **440 XOR** at `GD=6`. Composed with NIST's 28-AND and 35-AND zero-`NOT` AES S-boxes and zero-gate `AddRoundConstant` polarity folding (eliminating all `0xFF` inversions in $Q_{512}$/$Q_{1024}$), $P_{512}$ achieves **17,920 AND** (`AD=50`, `G=123,128`), **17,920 AND / AD=40** (`GD=302`), and **AD=30** (`22,400 AND`, 3 AND-levels per round); $P_{1024}$/$Q_{1024}$ achieve **50,176 AND / AD=56** with **0 NOT**.
- **SHA-3 Finalist JH (42-Round $E_8$, `1024→1024`):** Both 4-bit S-boxes $S_0$ and $S_1$ have cubic ANF rank 4, establishing $\mathrm{MC}(S_0) = \mathrm{MC}(S_1) = 5$ (consistent with the 4-bit bijective S-box classifications of Zajac–Jókay 2014, Stoffelen FSE 2016, and Bilgin et al. ToSC 2020). Fixed-constant $S_0$/$S_1$ dispatch across all $42 \times 256 = 10{,}752$ S-box calls (`5,316` calls to $S_0$, `5,436` calls to $S_1$) yields **53,760 AND** (`AD=126`, **-41.2%** vs. `91,452` nonlinear gates in a direct constant-folded evaluation of Wu's bitsliced `ss` formula) in `Low-AND`, and **64,512 AND / AD=84** (`42 × 2`, optimal per-round for a round-by-round evaluation of degree-3 $S_0$/$S_1$, **-29.5%** nonlinear gates vs. Wu's `ss`, and fewer total gates at `314,011`) in `Low-AD`.
- **SHA-3 Finalist Threefish-256 & Threefish-512 (72 Rounds):** Exact key-tweak subkey sharing ($sk_{s, n_w-2} \equiv sk_{s+1, n_w-3}$, reducing 38 key-tweak adders to 15 in Threefish-256 and 20 in Threefish-512) plus CSA subkey-MIX fusion yields **15,866 AND** (`Low-AND`), **49,124 AND / AD=596** (`Balanced`), and **AD=402 / GD=967** (`Low-AD`, **-78.4% AD** vs. `Low-AND`) for Threefish-256; and **29,315 AND** (`Low-AND`) / **92,292 AND / AD=597** (`Balanced`) for Threefish-512, all with **0 NOT**.
- **CAESAR Winner ACORN-128v3:** 32-step parallel unrolling exploits the 48-step feedback tap separation to execute all **96 AND** gates (`3 AND/step`) at exact **AD=1** (`G=992`, `GD=10`, `0 NOT`). Exact zero-state constant folding cuts full 1,792-step initialization (`256→293`) from 5,376 to **4,961 AND** at **AD=35**, and full 3,072-step empty-AD/PT AEAD tag generation (`256→128`) from 9,216 to **8,231 AND** at **AD=61**.
- **CAESAR Finalist MORUS-640-128 & MORUS-1280-128:** Single 5-subround `StateUpdate` executes in **640 AND / AD=2 / GD=6** (`MORUS-640`) and **1,280 AND / AD=2 / GD=6** (`MORUS-1280`), both with **0 NOT**. Full 16-round initialization collapses Round 0 via exact constant propagation (saving 512 / 1,024 AND gates) and satisfies the exact $1 + 15 \times 5/3 = 26$ multiplicative-depth recurrence: **9,728 AND / AD=26 / GD=79** (`MORUS-640-128`) and **19,456 AND / AD=26 / GD=79** (`MORUS-1280-128`).

---

## Full-Primitive Circuit Table (23 Circuits)

| Family | Circuit Name | Profile | Width (bits) | AND | XOR | XNOR | NOT | Total Gates | AD | GD |
| :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **SM3** | `sm3_compress_low_and` | Low-AND | 768→256 | **18,707** | 78,054 | 16,705 | 0 | 113,466 | **3,080** | 9,574 |
| **SM3** | `sm3_compress_balanced` | Balanced | 768→256 | **42,240** | 79,180 | 18,620 | 0 | 140,040 | **1,152** | 2,534 |
| **SM3** | `sm3_compress_low_ad` | Low-AD | 768→256 | **69,890** | 93,005 | 18,620 | 0 | 181,515 | **748** | 1,812 |
| **Groestl-256** | `groestl_p512_low_and` | Low-AND | 512→512 | **17,920** | 88,276 | 16,932 | 0 | 123,128 | **50** | 356 |
| **Groestl-256** | `groestl_p512_balanced` | Balanced | 512→512 | **17,920** | 92,184 | 17,308 | 0 | 127,412 | **40** | 302 |
| **Groestl-256** | `groestl_p512_low_ad` | Low-AD | 512→512 | **22,400** | 97,992 | 20,300 | 0 | 140,692 | **30** | 321 |
| **Groestl-256** | `groestl_q512_balanced` | Balanced | 512→512 | **17,920** | 92,298 | 17,232 | 0 | 127,450 | **40** | 302 |
| **Groestl-512** | `groestl_p1024_balanced` | Balanced | 1024→1024 | **50,176** | 258,448 | 48,362 | 0 | 356,986 | **56** | 422 |
| **Groestl-512** | `groestl_q1024_balanced` | Balanced | 1024→1024 | **50,176** | 258,710 | 48,246 | 0 | 357,132 | **56** | 422 |
| **JH** | `jh_e8_low_and` | Low-AND | 1024→1024 | **53,760** | 226,010 | 50,687 | 0 | 330,457 | **126** | 409 |
| **JH** | `jh_e8_low_ad` | Low-AD | 1024→1024 | **64,512** | 198,987 | 50,512 | 0 | 314,011 | **84** | 336 |
| **Threefish-256** | `threefish256_enc_low_and` | Low-AND | 640→256 | **15,866** | 65,711 | 11,318 | 0 | 92,895 | **1,863** | 5,705 |
| **Threefish-256** | `threefish256_enc_balanced` | Balanced | 640→256 | **49,124** | 66,474 | 16,671 | 0 | 132,269 | **596** | 1,208 |
| **Threefish-256** | `threefish256_enc_low_ad` | Low-AD | 640→256 | **94,690** | 89,257 | 16,671 | 0 | 200,618 | **402** | 967 |
| **Threefish-512** | `threefish512_enc_low_and` | Low-AND | 1152→512 | **29,315** | 124,885 | 21,658 | 0 | 175,858 | **1,707** | 5,267 |
| **Threefish-512** | `threefish512_enc_balanced` | Balanced | 1152→512 | **92,292** | 126,811 | 31,832 | 0 | 250,935 | **597** | 1,236 |
| **ACORN-128v3** | `acorn128v3_step32` | Low-AND/AD=1 | 325→325 | **96** | 864 | 32 | 0 | 992 | **1** | 10 |
| **ACORN-128v3** | `acorn128v3_init` | Zero-NOT | 256→293 | **4,961** | 41,115 | 4,849 | 0 | 50,925 | **35** | 276 |
| **ACORN-128v3** | `acorn128v3_aead_empty` | Zero-NOT | 256→128 | **8,231** | 69,780 | 8,023 | 0 | 86,034 | **61** | 445 |
| **MORUS-640** | `morus640_state_update` | Zero-NOT | 768→640 | **640** | 1,792 | 0 | 0 | 2,432 | **2** | 6 |
| **MORUS-640** | `morus640_128_init` | Zero-NOT | 256→640 | **9,728** | 19,653 | 5,119 | 0 | 34,500 | **26** | 79 |
| **MORUS-1280** | `morus1280_state_update` | Zero-NOT | 1536→1280 | **1,280** | 3,584 | 0 | 0 | 4,864 | **2** | 6 |
| **MORUS-1280** | `morus1280_128_init` | Zero-NOT | 256→1280 | **19,456** | 39,246 | 10,210 | 0 | 68,912 | **26** | 79 |

---

## Standalone Algebraic Building Blocks (6 Circuits)

| Family | Circuit Name | Profile | Width (bits) | AND | XOR | XNOR | NOT | Total Gates | AD | GD |
| :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Groestl** | `groestl_mixbytes_low_xor` | Low-XOR | 64→64 | **0** | 392 | 0 | 0 | 392 | **0** | 10 |
| **Groestl** | `groestl_mixbytes_low_gd` | Low-GD | 64→64 | **0** | 440 | 0 | 0 | 440 | **0** | 6 |
| **JH** | `jh_s0_low_and` | Low-AND | 4→4 | **5** | 15 | 3 | 0 | 23 | **3** | 6 |
| **JH** | `jh_s1_low_and` | Low-AND | 4→4 | **5** | 17 | 2 | 0 | 24 | **3** | 8 |
| **JH** | `jh_s0_low_ad` | Low-AD | 4→4 | **6** | 14 | 2 | 0 | 22 | **2** | 6 |
| **JH** | `jh_s1_low_ad` | Low-AD | 4→4 | **6** | 13 | 2 | 0 | 21 | **2** | 5 |

---

## Prior-Art Context & Scope

| Primitive Family | `usnistgov/Circuits` (`master/data/slp`) | Smart `MPC-Circuits` | Relevant Published Literature & Comparison Context |
| :--- | :---: | :---: | :--- |
| **SM3** (ISO/IEC 10118-3) | Absent | Absent | No public verified zero-`NOT` SLP suite in NIST or Bristol MPC archives. (For scale context only, NIST `sha256-iv256+input512.slp` uses 22,573 ANDs; SM3 uses linear $P_1$ message expansion and 48 nonlinear rounds, yielding **18,707 AND** in our `Low-AND` profile.) |
| **Grøstl-256 / 512** | Absent (AES S-box present) | Absent | No full $P_{512}/Q_{512}/P_{1024}/Q_{1024}$ circuits in NIST or Bristol MPC archives. AES S-boxes (`28A/AD=5`, `28A/AD=4`, `35A/AD=3`) are taken directly from NIST `usnistgov/Circuits` (Nasr / NIST 2026); `MixBytes` (`circ(2,2,3,4,5,3,5,7)`) is absent from NIST `2021-linearmaps/matrices/mds-8x8-GF256` and is implemented here in **392 XOR** (`GD=10`) and **440 XOR** (`GD=6`). |
| **JH** (42-round $E_8$, $S_0/S_1$) | Absent | Absent | 4-bit bijective S-box MC and joint (AND, AD) classifications are established by Zajac–Jókay (2014), Stoffelen (FSE 2016), and Bilgin et al. (ToSC 2020). Wu's JH specification bitsliced `ss` uses 8/9 nonlinear ops for constant $k=0/1$ (`91,452` total across 42 rounds); fixed-constant $S_0/S_1$ dispatch cuts this to **53,760 AND** (`AD=126`) or **64,512 AND** (`AD=84`). |
| **Threefish-256 / 512** | Absent | Absent | No public verified zero-`NOT` Boolean circuits in NIST or Bristol MPC archives. |
| **ACORN-128v3** | Absent | Absent | No public verified zero-`NOT` Boolean circuits in NIST or Bristol MPC archives. |
| **MORUS-640 / 1280** | Absent | Absent | No public verified zero-`NOT` Boolean circuits in NIST or Bristol MPC archives. |

---

## Algebraic Structure & Invariants

1. **SM3 Carry-Save & Constant-Folding Structure:** In rounds $16 \le j \le 63$, $\mathrm{Maj}(a,b,c) = ((a \oplus b) \land (b \oplus c)) \oplus b$ and $\mathrm{Ch}(e,f,g) = (e \land (f \oplus g)) \oplus g$ evaluate in 1 `AND` per bit at `AD=1` with `0 NOT`, ordering early operands first so $b \oplus c$ and $f \oplus g$ complete before $a$ or $e$ arrives. In $SS_1 = ((A \lll 12) + E + (T_j \lll j)) \lll 7$, adding the fixed constant $K_j = T_j \lll j$ first in `Low-AND` eliminates `lsb(K_j)` trailing `AND` gates; in `Balanced` and `Low-AD`, 3:2 CSA compression folds $K_j$ at `AD=1` before carry-prefix addition, while $D + W'_j$ and $H + W_j$ execute off the critical path.
2. **Grøstl Zero-Cost Constant Folding & Factored $\mathbb{F}_{2^8}$ `MixBytes`:** Expressing $B = \mathrm{circ}(2,2,3,4,5,3,5,7)$ in Horner form $y_r = x \cdot (x \cdot c_{2,r} \oplus c_{1,r}) \oplus c_{0,r}$ (with 3-XOR `xtime`) yields a **392-XOR** (`GD=10`) straight-line program; expanding over $(a, 2a, 4a)$ yields **440 XOR** at **`GD=6`**. Every round-constant bit flip—including all `0xFF` masks in $Q_{512}$ and $Q_{1024}$—is absorbed into `XOR`/`XNOR` polarity flips (`0 NOT`).
3. **JH Cubic-Rank Lower Bound & Fixed-Constant Dispatch:** Every output bit of $S_0$ and $S_1$ has algebraic degree 3, and the 4 output cubic components over $\{x_0 x_1 x_2, x_0 x_1 x_3, x_0 x_2 x_3, x_1 x_2 x_3\}$ have full $\mathbb{F}_2$-rank 4 for both $S_0$ and $S_1$. Because the first `AND` gate in any circuit has degree $\le 2$, at least 4 additional `AND` gates are required to span a 4-dimensional cubic space, proving $\mathrm{MC}(S_0) = \mathrm{MC}(S_1) = 5$ (realized at `AD=3` in 23/24 gates, and at `AD=2` in 6 `AND` and 22/21 gates). Because the 256-bit round constant $C_r$ is fixed per round, replacing the multiplexed S-box with direct $S_0$/$S_1$ instances eliminates all selection `AND` gates.
4. **Threefish Key-Tweak Reuse & Subkey-MIX CSA Fusion:** Across all 19 subkeys $s = 0..18$, $sk_{s, n_w - 2} = k_{(s + n_w - 2) \bmod (n_w+1)} + t_{(s+1) \bmod 3} \equiv sk_{s+1, n_w - 3}$, reducing 38 key-tweak 64-bit additions to 15 (`Threefish-256`) and 20 (`Threefish-512`). At every subkey injection round $d = 4s$, the even lane $e_{2j} = v_{2j} + sk_{s,2j}$ enters only the MIX sum $f_{2j} = e_{2j} + e_{2j+1}$, so fusing $v_{2j} + sk_{s,2j} + e_{2j+1}$ through a single 3:2 CSA + 1 adder saves 1 `AND` and 1 carry-propagation stage per even lane.
5. **ACORN-128v3 Tap-Separation Parallelism & Zero-State Folding:** Every nonlinear tap in `KSG128` and `FBK128` lies at index $\le 244$ while feedback enters at index $292$, giving a 48-step nonlinear lag so 32 consecutive steps execute in parallel at **`AD=1`** (`96 AND`, `0 NOT`). Constant propagation from the all-zero initial state eliminates 415 `AND` gates in `acorn128v3_init` and 985 `AND` gates in `acorn128v3_aead_empty`.
6. **MORUS-640/1280 Exact $5/3$-AD-Per-Round Recurrence:** Within one 5-subround `StateUpdate`, sub-rounds 0–2 evaluate at `AD=1` and sub-rounds 3–4 at `AD=2` (`AD=2`, `GD=6` overall). Across $R$ consecutive rounds, the per-block arrival vector advances by $5/3$ `AD` per round on average; combined with Round-0 constant folding ($S_2 = \mathbf{1}, S_3 = \mathbf{0}$ collapsing Round 0 from 5 to 1 nonlinear sub-round at `AD=1`), full 16-round initialization achieves exact **`AD = 1 + 15 × 5/3 = 26`** for both MORUS-640-128 and MORUS-1280-128.

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
sha256sum -c SHA256SUMS
python3 verify_standards_circuits.py
```

`verify_standards_circuits.py` enforces the `{AND, XOR, XNOR}` basis (`0 NOT`, `0` dead gates), audits every `circuits/index.json` metric programmatically, verifies all 4 JH S-boxes exhaustively (`16/16`) and both `Grøstl MixBytes` circuits on all 64 unit-basis vectors + 128 random vectors, evaluates every full primitive on official published KATs (including end-to-end composite hash/AEAD KATs for `SM3`, `Grøstl-256/512`, `JH-256`, `Threefish-256/512`, `ACORN-128v3`, `MORUS-640-128`, and `MORUS-1280-128`) plus 128 pseudorandom vectors, and runs a fail-closed last-gate mutation control on all 29 circuits.

---

## References

1. ISO/IEC 10118-3:2018 (and GB/T 32905-2016), *Information technology — Security techniques — Hash-functions — Part 3: Dedicated hash-functions* (SM3 cryptographic hash algorithm and official test vectors).
2. P. Gauravaram, L. R. Knudsen, K. Matusiewicz, F. Mendel, C. Rechberger, M. Schläffer, and S. S. Thomsen, *Grøstl – a SHA-3 candidate*, NIST SHA-3 Round 3 Submission (March 2011).
3. H. Wu, *The Hash Function JH*, NIST SHA-3 Round 3 Submission (January 2011); initial-value `H0` constants cross-checked against `RustCrypto/hashes` (`jh/src/consts.rs`).
4. N. Ferguson, S. Lucks, B. Schneier, D. Whiting, M. Bellare, T. Kohno, J. Callas, and J. Walker, *The Skein Hash Function Family*, Version 1.3 (October 2010), Appendix C (Threefish-256/512 test vectors; cross-checked against Crypto++ `TestVectors/threefish.txt`).
5. H. Wu, *ACORN: A Lightweight Authenticated Cipher (v3)*, CAESAR Final Portfolio — Lightweight Applications (2016).
6. H. Wu and T. Huang, *The Authenticated Cipher MORUS (v2)*, CAESAR Finalist (2016); KATs cross-checked against Linux kernel `crypto/testmgr.h` (`morus640128v2`) and `jedisct1/rust-morus` (`morus1280128v2`).
7. NIST Computer Security Division, *Circuit Complexity (`usnistgov/Circuits`)* (`master/data/slp`, including `aes/aes-sbox` zero-`NOT` 28-AND and 35-AND circuits contributed by M. Nasr / NIST 2026) and N. Smart et al., *Circuits of Basic Functions Suitable for MPC and FHE* (`https://nigelsmart.github.io/MPC-Circuits/`), both audited live 2026-12-14.
8. P. Zajac and M. Jókay, *Multiplicative complexity of bijective $4 \times 4$ S-boxes*, Cryptography and Communications 6(3):255–277 (2014).
9. K. Stoffelen, *Optimizing S-Box Implementations for Several Criteria using SAT Solvers*, FSE 2016 (LNCS 9783, pp. 140–160; IACR ePrint 2016/198).
10. B. Bilgin, L. De Meyer, S. Duval, I. Levi, and F.-X. Standaert, *Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking*, IACR ToSC 2020(1):144–184 (`https://doi.org/10.46586/tosc.v2020.i1.144-184`).
11. T. Kranz, G. Leander, K. Stoffelen, and F. Wiemer, *Shorter Linear Straight-Line Programs for MDS Matrices*, IACR ToSC 2017(4):188–211; Z. Xiang, X. Zeng, D. Lin, Z. Bao, and S. Zhang, *Optimizing Implementations of Linear Layers*, IACR ToSC 2020(2):120–145.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T13:43:57Z`
- **Strongest Prior Published Record Checked:** I found no published gate-level AND/XOR netlist or exact AND/depth metric for full SM3 compression, Grøstl P/Q, JH E8, Threefish-256/512, ACORN-128v3 or MORUS-640/1280. The nearest prior work is: (1) the NIST usnistgov/Circuits zero-NOT AES S-boxes (28-AND and 35-AND, attributed to Nasr, 2026), which the README correctly says it reuses inside the Grøstl circuits; (2) Wu's JH specification, whose bitsliced 'ss' formula translates to 91,452 nonlinear operations over 42 rounds. I re-derived that figure as 42·256·8 + 5,436 S1 calls, and both JH circuits beat it (53,760 and 64,512 AND); (3) the 4-bit S-box MC/AND-depth classifications (Zajac–Jókay 2014, Stoffelen FSE 2016, Bilgin et al. ToSC 2020), which agree with the JH S-box result of MC = 5; (4) the Sensors 2022 SM3 zero-knowledge circuit, which is R1CS only, not a Boolean netlist, so it is not comparable. This makes the release a first-published (greenfield) contribution with honest attribution.
- **Live External Sources Checked:**
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (NIST usnistgov/Circuits list: 28-AND AES S-boxes attributed to Milad Nasr, 2026; no entries for SM3, Grøstl, JH, Threefish, ACORN or MORUS)
  - https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9414062/ (Sensors 2022, 'Implementation and Optimization of Zero-Knowledge Proof Circuit Based on Hash Function SM3': an R1CS arithmetic circuit, no AND/XOR netlist)
  - https://tosc.iacr.org/index.php/ToSC/article/download/813/766 (Kranz–Leander–Stoffelen–Wiemer ToSC 2017, shorter linear SLPs for MDS matrices; no Grøstl MixBytes count found)
  - https://scitepress.org/PublishedPapers/2011/35157/pdf/index.html (Byte-slicing Grøstl, 2011: multiply-by-2 decomposition, no explicit XOR SLP count)
  - https://eprint.iacr.org/2016/557 (Goudarzi–Rivain CHES 2016, multiplicative complexity of S-boxes for bitsliced masking)
  - https://personal.ntu.edu.sg/wuhj/research/publications/2011_JH_Round3.pdf (Wu, JH Round-3 spec, bitsliced S-box formula)
  - https://doi.org/10.46586/tosc.v2020.i1.144-184 (Bilgin et al. ToSC 2020, AND count and AND depth of 4-bit S-boxes)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol MPC circuits, cited in the README; none of these six families are listed)
<!-- VERIFYHASH_PRIOR_ART_END -->
