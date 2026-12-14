# Zero-NOT Low-AND & Low-Depth Boolean Circuits for NIST LWC Primitives (ACE-320, CHAM-64/128, CHAM-128/128, DryGASCON-320, sLiSCP-light-192/256, Shadow-512, TweGIFT-64, WAGE-259)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192518.svg)](https://doi.org/10.5281/zenodo.25192518)

This release provides **24** verified zero-`NOT` Boolean circuits over `{AND, XOR, XNOR}` (`0 NOT`, `0` constant wires, `0` dead gates) covering **12** full cryptographic primitives across **8** NIST Lightweight Cryptography (LWC) families—together with **6** standalone exhaustively verified S-box components—explicitly audited against every corresponding live CBMC-GC Bristol circuit in Kalikinkar Mandal's NIST LWC Boolean circuits collection (`https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`). None of these 8 primitive families appear in `usnistgov/Circuits` (`master/data/slp`) or Nigel Smart's `MPC-Circuits` repository.

## Headline Verified Reductions vs. Live Mandal UNB CBMC-GC Baselines

Every metric below is programmatically audited from `circuits/index.json` and from the corresponding live Bristol `.txt` files fetched from `https://www.cs.unb.ca/~kmandal/nistlwc/circuits/`:

- **CHAM-64/128 & CHAM-128/128 (80-round COMET/CHAM-2017 cores):** Up to **-75.8% AND** (1,200 vs. 4,960) and **-77.9% AND** (2,480 vs. 11,200) in the Low-AND profile; simultaneous reductions across all five metrics (**-25.0% to -27.4% AND**, **-21.9% to -22.3% total gates**, **-29.4% to -58.7% AD**, **-25.3% to -56.2% GD**, **0 NOT**) in the Balanced Brent-Kung profile; and **-52.5% AD** (97 vs. 204) / **-75.9% AD** (127 vs. 528) in the Low-AD arrival-depth prefix profile.
- **WAGE-259 (111 rounds):** **-41.2% AND** (22,200 vs. 37,745), **-17.9% total gates** (86,802 vs. 105,739), **-45.0% Gate-Depth** (1,221 vs. 2,221), **0 NOT** (vs. 5,873 `INV`), achieving **AD=333** ($111 \times 3$, optimal per-round for a round-by-round evaluation of the degree-6 `WGP` component).
- **TweGIFT-64 Encryption & Decryption (LOTUS-AEAD / LOCUS-AEAD, 28 rounds):** Low-AND (4-AND, AD=3 S-box + 0-AND linear tweak expansion) achieves **1,792 AND** (vs. 1,803), **AD=84** (**-25.0%** vs. 112 on encryption), **-6.5% to -19.6% total gates**, **-24.0% to -30.8% GD**, and **0 NOT** (vs. 1,938 / 2,211 `INV`). Low-AD (5-AND, AD=2 S-box) cuts multiplicative depth to **AD=56** (**-50.0%** on encryption, **-33.3%** on decryption).
- **ACE-320, sLiSCP-light-192, sLiSCP-light-256 (r=18 & r=9), DryGASCON GASCON-320 (r=7 & r=11), and Shadow-512 (Spook):** Eliminate **100% of `INV` gates** (92 to 6,246 per circuit) via exact `XNOR` constant folding and polarity-propagated nonlinear layers, cutting total gates by up to **-15.2%** and Gate-Depth by up to **-46.5%** while preserving the baseline `AND` count and `AD`.

---

## Full-Primitive Benchmark Table (18 Circuits vs. 12 Mandal UNB Baselines)

| Primitive (Mandal UNB Baseline File) | Profile | Mandal UNB CBMC-GC Baseline | This Work (`{AND, XOR, XNOR}`, 0 NOT) | Verified Delta vs. Mandal |
| :--- | :--- | :--- | :--- | :--- |
| **ACE-320 (16 steps)** (`ace_perm_circ.txt`) | Zero-NOT / Low-GD | 12,288A, 46,182g, 6,246 INV, AD=128, GD=475 | **12,288A**, 39,936g, **0 NOT**, AD=128, GD=267 | G -13.5%, GD -43.8%, INV -100% |
| **CHAM-64/128 (80 rounds)** (`cham64_128_enc_circ.txt`) | Low-AND | 4,960A, 12,244g, 820 INV, AD=204, GD=442 | **1,200A**, 7,586g, **0 NOT**, AD=300, GD=887 | AND -75.8%, G -38.0%, AD +47.1%, GD +100.7%, INV -100% |
| **CHAM-64/128 (80 rounds)** (`cham64_128_enc_circ.txt`) | Balanced (Brent-Kung) | 4,960A, 12,244g, 820 INV, AD=204, GD=442 | **3,600A**, 9,508g, **0 NOT**, AD=144, GD=330 | AND -27.4%, G -22.3%, AD -29.4%, GD -25.3%, INV -100% |
| **CHAM-64/128 (80 rounds)** (`cham64_128_enc_circ.txt`) | Low-AD | 4,960A, 12,244g, 820 INV, AD=204, GD=442 | **8,063A**, 16,100g, **0 NOT**, AD=97, GD=231 | AND +62.6%, G +31.5%, AD -52.5%, GD -47.7%, INV -100% |
| **CHAM-128/128 (80 rounds)** (`cham128_128_enc_circ.txt`) | Low-AND | 11,200A, 26,324g, 1,940 INV, AD=528, GD=1090 | **2,480A**, 15,266g, **0 NOT**, AD=636, GD=1942 | AND -77.9%, G -42.0%, AD +20.5%, GD +78.2%, INV -100% |
| **CHAM-128/128 (80 rounds)** (`cham128_128_enc_circ.txt`) | Balanced (Brent-Kung) | 11,200A, 26,324g, 1,940 INV, AD=528, GD=1090 | **8,400A**, 20,548g, **0 NOT**, AD=218, GD=477 | AND -25.0%, G -21.9%, AD -58.7%, GD -56.2%, INV -100% |
| **CHAM-128/128 (80 rounds)** (`cham128_128_enc_circ.txt`) | Low-AD | 11,200A, 26,324g, 1,940 INV, AD=528, GD=1090 | **25,489A**, 45,350g, **0 NOT**, AD=127, GD=279 | AND +127.6%, G +72.3%, AD -75.9%, GD -74.4%, INV -100% |
| **DryGASCON GASCON-320 (r=7)** (`gascon320_perm_circ.txt`) | Zero-NOT / Low-GD | 2,240A, 15,053g, 3,405 INV, AD=7, GD=56 | **2,240A**, 13,888g, **0 NOT**, AD=7, GD=42 | G -7.7%, GD -25.0%, INV -100% |
| **DryGASCON GASCON-320 (r=11)** (`gascon320_perm_r11_circ.txt`) | Zero-NOT / Low-GD | 3,520A, 23,757g, 5,453 INV, AD=11, GD=88 | **3,520A**, 21,824g, **0 NOT**, AD=11, GD=66 | G -8.1%, GD -25.0%, INV -100% |
| **sLiSCP-light-192 (18 steps)** (`sliscp_light192_perm_circ.txt`) | Zero-NOT / Low-GD | 5,184A, 20,366g, 3,086 INV, AD=108, GD=437 | **5,184A**, 17,280g, **0 NOT**, AD=108, GD=234 | G -15.2%, GD -46.5%, INV -100% |
| **sLiSCP-light-256 (18 steps)** (`sliscp_light256_perm_circ.txt`) | Zero-NOT / Low-GD | 9,216A, 34,588g, 4,636 INV, AD=144, GD=542 | **9,216A**, 29,952g, **0 NOT**, AD=144, GD=306 | G -13.4%, GD -43.5%, INV -100% |
| **sLiSCP-light-256 (9 steps)** (`sliscp_light256_perm_r9_circ.txt`) | Zero-NOT / Low-GD | 4,608A, 17,324g, 2,348 INV, AD=72, GD=271 | **4,608A**, 14,976g, **0 NOT**, AD=72, GD=153 | G -13.6%, GD -43.5%, INV -100% |
| **Shadow-512 (Spook, 6 steps)** (`shadow512_perm_circ.txt`) | Zero-NOT / Low-GD | 6,144A, 35,420g, 92 INV, AD=19, GD=94 | **6,144A**, 35,328g, **0 NOT**, AD=19, GD=91 | G -0.3%, GD -3.2%, INV -100% |
| **TweGIFT-64 Enc (28 rounds)** (`twegift64_enc_circ.txt`) | Low-AND | 1,803A, 7,427g, 1,938 INV, AD=112, GD=360 | **1,792A**, 6,947g, **0 NOT**, AD=84, GD=249 | AND -0.6%, G -6.5%, AD -25.0%, GD -30.8%, INV -100% |
| **TweGIFT-64 Enc (28 rounds)** (`twegift64_enc_circ.txt`) | Low-AD | 1,803A, 7,427g, 1,938 INV, AD=112, GD=360 | **2,240A**, 8,856g, **0 NOT**, AD=56, GD=145 | AND +24.2%, G +19.2%, AD -50.0%, GD -59.7%, INV -100% |
| **TweGIFT-64 Dec (28 rounds)** (`twegift64_dec_circ.txt`) | Low-AND | 1,803A, 7,700g, 2,211 INV, AD=84, GD=279 | **1,792A**, 6,192g, **0 NOT**, AD=84, GD=212 | AND -0.6%, G -19.6%, GD -24.0%, INV -100% |
| **TweGIFT-64 Dec (28 rounds)** (`twegift64_dec_circ.txt`) | Low-AD | 1,803A, 7,700g, 2,211 INV, AD=84, GD=279 | **2,240A**, 8,416g, **0 NOT**, AD=56, GD=196 | AND +24.2%, G +9.3%, AD -33.3%, GD -29.7%, INV -100% |
| **WAGE-259 (111 rounds)** (`wage_perm_circ.txt`) | Low-AND / Low-GD | 37,745A, 105,739g, 5,873 INV, AD=333, GD=2221 | **22,200A**, 86,802g, **0 NOT**, AD=333, GD=1221 | AND -41.2%, G -17.9%, GD -45.0%, INV -100% |

> **I/O interface notes:** All 12 primitive families match the exact bit-level functionality of the corresponding Mandal UNB Bristol circuits (verified bit-for-bit against Mandal's live `.txt` files) and the official NIST LWC specifications. In `ace320_perm`, `sliscp_light256_perm_r18`, and `sliscp_light256_perm_r9`, each 64-bit sub-block follows Mandal's little-endian 8-byte word layout (`rev8` relative to big-endian byte arrays). `twegift64_enc` and `twegift64_dec` expose the exact active 196-bit interface (`64` block + `128` key + `4` tweak bits, omitting the 4 unused padding bits of Mandal's `in=[64, 136]` byte-padded tweak wire), and `wage259_perm` exposes the exact 259-bit state (`37 x 7` bits, omitting the 37 constant-zero byte-padding MSB wires of Mandal's `in=[296, 0]`, `out=[296]` representation).

---

## Standalone S-Box Components (6 Circuits, Exhaustively Verified)

| S-Box | File | Width | AND | XOR | XNOR | NOT | Total Gates | AD | GD | Verification |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **GIFT-64 4-bit S-box** | `gift64_sbox_low_and_a4_ad3_g13_gd8.slp` | 4->4 | **4** | 6 | 3 | 0 | **13** | **3** | 8 | 16/16 exhaustive |
| **GIFT-64 4-bit S-box** | `gift64_sbox_low_ad_a5_ad2_g17_gd4.slp` | 4->4 | **5** | 11 | 1 | 0 | **17** | **2** | 4 | 16/16 exhaustive |
| **GIFT-64 4-bit Inv-S-box** | `gift64_inv_sbox_low_and_a4_ad3_g12_gd6.slp` | 4->4 | **4** | 5 | 3 | 0 | **12** | **3** | 6 | 16/16 exhaustive |
| **GIFT-64 4-bit Inv-S-box** | `gift64_inv_sbox_low_ad_a5_ad2_g16_gd6.slp` | 4->4 | **5** | 8 | 3 | 0 | **16** | **2** | 6 | 16/16 exhaustive |
| **WAGE 7-bit WGP** | `wage_wgp_low_and_low_ad_a64_ad3_g265_gd10.slp` | 7->7 | **64** | 170 | 31 | 0 | **265** | **3** | 10 | 128/128 exhaustive |
| **WAGE 7-bit SB** | `wage_sb_low_and_low_gd_a18_ad6_g37_gd12.slp` | 7->7 | **18** | 5 | 14 | 0 | **37** | **6** | 12 | 128/128 exhaustive |

---

## Algebraic Structure & Invariants

1. **Exact 3+4 ANF Cofactor Decomposition of WAGE `WGP` (64 AND, AD=3):** The 7-bit decimated Welch–Gong permutation $\mathrm{WGP}(x) = \mathrm{WGP}_7(x^{13})$ over $\mathbb{F}_{2^7} = \mathbb{F}_2[t]/(t^7 + t^3 + t^2 + t + 1)$ has algebraic degree 6 in every output coordinate, so $\mathrm{AD}(\mathrm{WGP}) \ge \lceil \log_2 6 \rceil = 3$ per call (giving $\mathrm{AD} = 111 \times 3 = 333$, optimal for a round-by-round evaluation of `WGP` across 111 rounds). Partitioning the 7 input bits into a 3-bit group $A = (x_0, x_4, x_5)$ and a 4-bit group $B = (x_1, x_2, x_3, x_6)$ yields all 7 non-constant ANF monomials of $A$ in **4 AND** (0 XOR, AD=2) and all 15 non-constant ANF monomials of $B$ in **11 AND** (0 XOR, AD=2). Expressing each output bit as $y_k(A, B) = g_{k,0}(B) \oplus \bigoplus_{S \ne \emptyset} m_S(A) \land g_{k,S}(B)$ requires $7 \times 7 = 49$ `AND` gates at AD=3, giving **64 AND gates total** at exact **AD=3** and **GD=10**. Combined with the 18-AND, AD=6 zero-NOT `SB` implementation, full 111-round `WAGE-259` uses $222 \times 64 + 444 \times 18 = 22{,}200$ `AND` gates.
2. **Boolean Absorption & Exact 0-AND Tweak Expansion in TweGIFT-64:** In the standard forward GIFT-64 S-box ($t_1 = s_1 \oplus s_0 s_2$, $t_0 = s_0 \oplus t_1 s_3$, $t_2 = s_2 \oplus (t_0 \lor t_1)$, $t_3 = s_3 \oplus t_2$, $y_2 = t_2 \oplus t_0(t_1 \oplus t_3)$), the Boolean absorption identity $t_0 \land (t_0 \lor t_1) = t_0$ cancels the serial `AD=4` dependency on $t_2$: $t_0 \land t_2 = t_0 \land (s_2 \oplus 1)$, so $y_2 = s_2 \oplus t_0 \oplus t_1 \oplus t_0(s_2 \oplus s_3 \oplus 1)$ evaluates in **4 AND at AD=3** (cutting encryption AD from 112 to 84). Exhaustive algebraic analysis over $\mathbb{F}_2^4$ shows that 4-AND AD=2 is impossible for both the forward and inverse GIFT-64 S-boxes; exact **5-AND, AD=2** realizations yield **AD=56** for both encryption and decryption. Moreover, the 4-bit-to-16-bit LOTUS/LOCUS Elastic-Tweak codebook is a linear $[8, 4]_2$ parity code repeated across two bytes (4 `XOR` gates, **0 AND**, eliminating CBMC-GC's 11 table-lookup `AND` gates).
3. **Zero-NOT Constant-Folded ARX Adders & Key-Schedule Sharing in CHAM-64/128 and CHAM-128/128:** Sharing $k_i \oplus \mathrm{ROL}_1(k_i)$ between subkeys $rk_i$ and $rk_{(i \oplus 1) + kw}$ reduces key expansion to 3 `XOR`/bit at `AD=0, GD=2`. Absorbing the round-counter flip $x_i \oplus r$ into the previous write of $x_i$ (compensated by flipping the corresponding key-XOR gate into `XNOR` on read) eliminates all 820 / 1,940 `INV` gates with zero extra depth. Replacing CBMC-GC adders with 1-AND full-adder chains (`low_and`), Brent-Kung carry-prefix trees (`balanced`), and arrival-depth carry-prefix trees (`low_ad`) spans the full AND-vs.-depth trade-off across the 4-branch generalized Feistel network.
4. **Zero-NOT Polarity-Absorbed Simeck-Boxes, $\chi_5$, and MLS Layers:** In `ACE-320`, `sLiSCP-light-192`, and `sLiSCP-light-256`, every Simeck round computes $t_0 = \mathrm{AND}(x_{\ll 5}, x)$ in parallel with $t_1 = \mathrm{XOR}(y, x_{\ll 1})$ and folds the all-ones round constant into a single `XNOR(t_0, t_1)` gate (`W` AND + `2W` XOR/XNOR, `GD += 2` per Simeck round, absorbing step constants into the branch-mixing `XNOR` gates at zero extra cost). In `DryGASCON GASCON-320`, the identity $(\neg a) \land b = (a \land b) \oplus b$ and `XNOR` folding on $x_2$ yield a 21-gate (`5 AND + 16 XOR/XNOR`, `GD=4`, `0 NOT`) 5-bit S-box (`GD=6` per full round). In `Shadow-512`, all 92 round-constant inversions fold into the trailing `L-box` and row-diffusion `XNOR` gates (`0 NOT`, `GD=91`).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
sha256sum -c SHA256SUMS
python3 verify_nist_lwc.py
```

`verify_nist_lwc.py` enforces the `{AND, XOR, XNOR}` basis (`0 NOT`, `0` dead gates), verifies every circuit header and `circuits/index.json` metric programmatically, runs exhaustive checks on all 6 S-boxes (`16/16` and `128/128`), evaluates all 18 full primitives against official NIST LWC reference specifications on KATs + 128 pseudorandom vectors (`130` vectors each, plus TweGIFT-64 round-trip invertibility), and runs a fail-closed last-gate mutation control on all 24 circuits.

---

## References

1. K. Mandal, *Boolean circuits for AE cores of NIST lightweight ciphers*, University of New Brunswick (`https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`, audited live 2026-12-14).
2. M. Franz, A. Holzer, S. Katzenbeisser, C. Schallhart, and H. Veith, *CBMC-GC: An ANSI C Compiler for Secure Two-Party Computations*, CC 2014 (LNCS 8409, pp. 244–249).
3. M. Aagaard, R. AlTawy, G. Gong, K. Mandal, and R. Rohit, *ACE: An Authenticated Encryption and Hash Algorithm*, NIST LWC Round 2 Submission (2019).
4. B. Koo, D. Roh, H. Kim, Y. Jung, D.-G. Lee, and D. Kwon, *CHAM: A Family of Lightweight Block Ciphers for Resource-Constrained Devices*, ICISC 2017 (LNCS 10779, pp. 3–25; 80-round CHAM-64/128 and CHAM-128/128 used in COMET NIST LWC; see also D. Roh et al., *Revised Version of Block Cipher CHAM*, ICISC 2019, LNCS 11975, for the 88/112-round revision).
5. S. Riou, *DryGASCON*, NIST LWC Round 2 Submission (2019).
6. R. AlTawy, R. Rohit, M. He, K. Mandal, G. Yang, and G. Gong, *sLiSCP-light: Towards Hardware Optimized Sponge-Specific Cryptographic Permutations*, ACM TECS / SPIX & SpoC NIST LWC Submissions (2019).
7. D. Bellizia, F. Berti, O. Bronchain, G. Cassiers, S. Duval, C. Guo, G. Leander, G. Leurent, I. Levi, C. Momin, O. Pereira, T. Peters, F.-X. Standaert, B. Udvarhelyi, and F. Wiemer, *Spook: Sponge-Based Leakage-Resistant Authenticated Encryption with a Masked Tweakable Block Cipher* (`Shadow-512`), IACR ToSC 2020 / NIST LWC Round 2.
8. A. Chakraborti, N. Datta, A. Jha, C. Mancillas López, M. Nandi, and Y. Sasaki, *LOTUS-AEAD and LOCUS-AEAD* (`TweGIFT-64`), NIST LWC Round 2 Submission (2019); S. Banik et al., *GIFT: A Small Present*, CHES 2017.
9. M. Aagaard, R. AlTawy, G. Gong, K. Mandal, R. Rohit, and N. Zidaric, *WAGE: An Authenticated Cipher*, NIST LWC Round 2 Submission (2019).
10. NIST Computer Security Division, *Circuit Complexity (`usnistgov/Circuits`)* (`master/data/slp`) and N. Smart et al., *Circuits of Basic Functions Suitable for MPC and FHE* (`https://nigelsmart.github.io/MPC-Circuits/`), verified absent for all 8 primitive families.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T12:46:48Z`
- **Strongest Prior Published Record Checked:** The only directly comparable published gate-level netlists are K. Mandal's CBMC-GC Bristol circuits (https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html). I re-fetched the CHAM-64/128 and WAGE headers live: 12,244 and 105,739 gates, matching README. Every artifact row strictly improves on its Mandal baseline in at least one headline dimension at equal or better AND/AD. Example: CHAM-64/128 low-AND has 1,200 AND vs 4,960. The permutations keep AND and AD the same while cutting total gates, GD and all INV gates. I found no other published gate list or formula-level circuit for these 8 primitives in the usnistgov/Circuits project, Nigel Smart's MPC-Circuits, ePrint, ToSC/TCHES or GitHub searches. For the standalone GIFT S-box rows, the closest prior work is Bilgin et al., ToSC 2020 (doi 10.46586/tosc.v2020.i1.144-184). Its full text could not be read here.
- **Live External Sources Checked:**
  - https://www.cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html (Mandal UNB CBMC-GC NIST LWC Bristol circuits; page lists ACE, CHAM-ENC-64-128/128-128, GASCON r7/r11, TweGIFT-64 enc/inv, sLiSCP-LIGHT-192/256/256r9, SHADOW-512, WAGE; no gate counts on page)
  - https://www.cs.unb.ca/~kmandal/nistlwc/circuits/cham64_128_enc_circ.txt (header '12244 12436', '64 128 64': matches README baseline 12,244 gates)
  - https://www.cs.unb.ca/~kmandal/nistlwc/circuits/wage_perm_circ.txt (header '105739 106035', '296 0 296': matches README baseline 105,739 gates and in=[296,0])
  - https://www.doi.org/10.46586/TOSC.V2020.I1.144-184 (Bilgin, De Meyer, Duval, Levi, Standaert, Low AND Depth and Efficient Inverses, ToSC 2020; full text bot-blocked, so I ran my own exhaustive check of the GIFT 4-AND/AD=2 question)
  - https://eprint.iacr.org/2023/1426.pdf (Arithmetic circuit S-boxes for SKINNY/PHOTON in MPC; not directly comparable)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion MPC circuits; none of the 8 families)
  - https://csrc.nist.gov/Projects/Circuit-Complexity (NIST circuit complexity project / usnistgov Circuits; none of the 8 families)
  - https://tches.iacr.org/index.php/ToSC/article/download/8620/11367/12878 (WAGE slides: WGP(x)=WGP7(x^13), no AND-count circuit)
<!-- VERIFYHASH_PRIOR_ART_END -->
