# Low-AND, Low-Depth, Zero-NOT Boolean Circuits for NIST PQC Round-2 FAEST v2 (Rijndael-192/256 & FAEST-EM) and SPHINCS+ Haraka-256/512

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192123.svg)](https://doi.org/10.5281/zenodo.25192123)

Explicit, machine-verified `0-NOT`, `0-dead-gate` Boolean straight-line programs (SLPs) over `{AND, XOR, XNOR}` for two major post-quantum cryptographic symmetric primitive families absent from the NIST Circuit Complexity repository (`usnistgov/Circuits`):

1. **NIST PQC Round-2 FAEST v2 Witness Primitives & Keyed Rijndael-192/256** (Baum et al., FAEST v2 Specification):
   - **Even-Mansour One-Way Functions (`FAEST-EM-128`, `FAEST-EM-192`, `FAEST-EM-256`):** $y = \mathrm{Rijndael\text{-}}\lambda_{rk}(k) \oplus k$ over 160, 288, and 448 S-boxes (with input layout `k` followed by free round-key inputs `rk_0, ..., rk_{N_r}` and zero-depth-overhead feed-forward folding $rk_{N_r} \oplus k$).
   - **Full Keyed `Rijndael-192` ($N_b=N_k=6, N_r=12$, 336 S-boxes) and `Rijndael-256` ($N_b=N_k=8, N_r=14$, 560 S-boxes):** Complete `(key, plaintext) -> ciphertext` encryption circuits with on-circuit `KeyExpansion`, exact `Rcon` XNOR polarity folding, telescoped prefix key-schedule recurrences, and heterogeneous critical-path S-box allocation.
2. **SPHINCS+ / SLH-DSA Short-Input Hashes (`Haraka-256 v2` and `Haraka-512 v2`)** (Kölbl, Lauridsen, Mendel, and Rechberger, ToSC 2016):
   - **`Haraka-256 v2`** (256-bit $\to$ 256-bit, 320 S-boxes) with all 20 128-bit round constants folded via exact linear `XOR`/`XNOR` polarity propagation (eliminating all 2,560 explicit round-constant bit additions across all 10 sequential AES layers).
   - **`Haraka-512 v2`** (512-bit $\to$ 256-bit) reduced from 640 nominal S-boxes to **608 live S-boxes** via exact dead-column algebraic truncation pruning, combined with an explicit **55-XOR, depth-3 adjacent-2-row Half-MixColumns** linear block across all 16 penultimate columns and zero-gate XNOR folding of all 40 round constants.

All **27 circuits** are strictly Pareto-non-dominated within this release on `(#AND, AND-depth, Total Gates, Gate-depth)` (labels such as `min_and`, `min_gate`, and `min_ad` denote minimum values within this release rather than proofs of global optimality), contain **`0 NOT` gates** and **`0 dead gates`**, and pass independent zero-dependency verification against official FAEST v2 (`faest-sign/faest-ref`) and Haraka v2 (`kste/haraka` / ToSC 2016) Known-Answer Tests, `>=128` deterministic random test vectors, and fail-closed last-gate mutation controls.

---

## Executive Summary

| Primitive | Standard / Role | Min-AND Point | Min-Total-Gate Point | Min-AND-Depth Point |
|---|---|---|---|---|
| **FAEST-EM-128** | NIST PQC R2 FAEST v2 Cat-1 (160 S-boxes) | **4,480 AND**, AD 40, 25,824 G | 5,120 AND, **21,184 G** | 5,600 AND, **AD 30**, GD 188 |
| **FAEST-EM-192** | NIST PQC R2 FAEST v2 Cat-3 (288 S-boxes) | **8,064 AND**, AD 48, 46,512 G | 9,216 AND, **38,160 G** | 10,080 AND, **AD 36**, GD 226 |
| **FAEST-EM-256** | NIST PQC R2 FAEST v2 Cat-5 (448 S-boxes) | **12,544 AND**, AD 56, 72,384 G | 14,336 AND, **59,392 G** | 15,680 AND, **AD 42**, GD 264 |
| **Rijndael-192** | Full keyed cipher + KeyExp (336 S-boxes) | **9,408 AND**, AD 48, 54,960 G | 10,752 AND, **45,216 G** | 11,760 AND, **AD 36**, GD 226 |
| **Rijndael-256** | Full keyed cipher + KeyExp (560 S-boxes) | **15,680 AND**, AD 112, 86,912 G | 17,920 AND, **74,256 G** | **16,464 AND**, **AD 84**, GD 477 (GD 421 shallow) |
| **Haraka-256 v2** | SPHINCS+ short-input hash (320 S-boxes) | **8,960 AND**, AD 40, 49,536 G | 10,240 AND, **40,256 G** | 11,200 AND, **AD 30**, GD 181 |
| **Haraka-512 v2** | SPHINCS+ short-input hash (**608 live S-boxes**) | **17,024 AND**, AD 40, 93,360 G | 19,456 AND, **75,728 G** | 21,280 AND, **AD 30**, GD 181 |
| **Half-MixColumns** | 2 adjacent AES MixColumns rows (32 $\to$ 16) | **0 AND**, AD 0 | **55 XOR**, **GD 3** | 0 AND, **GD 3** |

---

## Algebraic Structure & Exact Invariants

### 1. Heterogeneous Critical-Path S-Box Allocation for Rijndael-256 (`Nb = Nk = 8, Nr = 14`)
In full keyed Rijndael-256 (`(key, pt) -> ct`), the 14-round encryption datapath contains 14 sequential S-box layers (448 S-boxes = 80% of all 560 S-boxes), whereas the key schedule contains **28 sequential S-box stages** (two `SubWord` calls per 8-word round: `w[8r]` and `w[8r+4]`, totaling 112 S-boxes = 20% of the cipher).

Let $(\mathrm{AD}_{\mathrm{ks}}, \mathrm{GD}_{\mathrm{ks}})$ and $(\mathrm{AD}_{\mathrm{enc}}, \mathrm{GD}_{\mathrm{enc}})$ denote the AND-depth and gate-depth of the key-schedule and encryption S-boxes respectively. Because round key $rk_r$ arrives at $\mathrm{AD}(rk_r) = 2r \cdot \mathrm{AD}_{\mathrm{ks}}$, the encryption state after round $r$ satisfies the recurrence:
$$\mathrm{AD}(\mathrm{state}_r) = \max\big(\mathrm{AD}(\mathrm{state}_{r-1}) + \mathrm{AD}_{\mathrm{enc}},\; 2r \cdot \mathrm{AD}_{\mathrm{ks}}\big).$$
Whenever $\mathrm{AD}_{\mathrm{enc}} \le 2 \cdot \mathrm{AD}_{\mathrm{ks}}$, exact induction yields $\mathrm{AD}(\mathrm{state}_r) = 2r \cdot \mathrm{AD}_{\mathrm{ks}}$ for every round $r = 1, \dots, 14$: **the encryption S-boxes lie strictly off the multiplicative critical path.**

Consequently:
- **At minimum AND-depth $\mathrm{AD} = 84$ (`28 x 3`):** assigning `35A/AD=3` S-boxes exclusively to the 112 key-schedule S-boxes and `28A/AD=5/G=124` S-boxes to all 448 encryption S-boxes achieves `AD = 84` with **`16,464 AND` gates** (`112*35 + 448*28`) instead of `19,600 AND` (`560*35`), saving **3,136 AND gates (-16.0%)** and **14,784 S-box gates** with zero depth penalty (`GD = 477` via telescoped 4-word key-schedule prefixes, since each encryption round requires `27 + 5 + 1 = 33 <= 34 = 2*(15+2)` gate levels).
- **At lowest AND count in this release (`15,680 AND = 560 x 28`):** assigning `28A/AD=4/G=132` to the 112 key-schedule S-boxes and `28A/AD=5/G=124` to the 448 encryption S-boxes preserves exact **`AD = 112`** (`28 x 4`, saving `-28 AD` vs homogeneous `AD=5`) while saving **`3,584` total gates** vs homogeneous `28A/AD=4/G=132`.
- **At near-lowest total gates in this release:** assigning `33A/AD=4/G=105` to the 112 key-schedule S-boxes and `32A/AD=7/G=103` to the 448 encryption S-boxes slashes AND-depth from `196` to **`112` (-84 AD, -42.9%)** at only `+224` total gates (`74,480` vs `74,256`).

### 2. Zero-Depth Even-Mansour Feed-Forward & Telescoped Key-Schedule Prefixes
- **FAEST-EM Feed-Forward Reassociation:** In `FAEST-EM-128/192/256`, the final output $y = \mathrm{ShiftRows}(\mathrm{SubBytes}(s_{N_r-1})) \oplus rk_{N_r} \oplus k$ is reassociated as $\mathrm{ShiftRows}(\mathrm{SubBytes}(s_{N_r-1})) \oplus (rk_{N_r} \oplus k)$. Because $rk_{N_r} \oplus k$ is computed at gate depth `1` in parallel with all $N_r$ cipher rounds, the Davies–Meyer / Even–Mansour feed-forward adds **`+0` gate depth** and **`+0` AND depth** (matching standalone `aes128-cipher` GD `188` at AD `30`).
- **Telescoped Prefix Recurrence & `Rcon` XNOR Folding:** In shallow-GD `Rijndael-192` ($N_k=6$) and `Rijndael-256` ($N_k=8$) key schedules, precomputing partial word-XOR prefixes of round $r-1$ during the S-box evaluation reduces the feedback word latency from `+5`/`+3` serial XOR levels to `+1` XOR level, preventing the key schedule from stalling encryption rounds. All FIPS-197 / Rijndael round constants `Rcon[0..13]` fold directly into `XOR`/`XNOR` gate polarity at `0` extra gates and `0 NOT`.

### 3. Exact Linear Polarity Propagation for Haraka Round Constants
In both `Haraka-256 v2` (20 AES rounds) and `Haraka-512 v2` (40 AES rounds), every `MixColumns` output is followed by `AddRoundConstant(RC_k)`. Because `MixColumns` is a linear `{XOR}` network, propagating the desired output parity vector `RC_k` topologically through each `MixColumns` instance (accounting for internal fanout of output wires) toggles `XOR <-> XNOR` in place to absorb **all 2,560 round-constant bit additions in Haraka-256 v2** (20 AES rounds $\times$ 128 bits) and **all 4,608 live round-constant bit additions in Haraka-512 v2** (rounds 0–3: $32 \times 128 = 4{,}096$; round 4 layer 0: $16 \text{ columns} \times 16 \text{ live bits} = 256$; round 4 layer 1: $8 \text{ live columns} \times 32 \text{ bits} = 256$) at **`0` extra gates and `0 NOT`**, avoiding an explicit round-constant XOR/NOT layer after each of the 10 sequential AES layers (up to `-10` gate-depth levels relative to an un-folded realization).

### 4. Haraka-512 Exact Dead-Column Truncation & 55-XOR Depth-3 Half-MixColumns
In `Haraka-512 v2`, the 512-bit permutation output after `mix512` is truncated to 256 bits (`s'[0][8:16] || s'[1][8:16] || s'[2][0:8] || s'[3][0:8]`). Tracing the kept bytes backwards through `mix512` and the final AES layer (`round 4, layer 1`):
- Exactly **8 of the 16 final-layer columns** are live (columns `{1, 2}` of states `s[0], s[2]` and columns `{0, 3}` of states `s[1], s[3]`).
- Consequently, **32 of the 64 final-layer S-boxes** and **8 of the 16 final-layer MixColumns** are algebraically dead, reducing Haraka-512 v2 from 640 nominal S-boxes to exactly **608 live S-boxes** (saving `32 x 28 = 896` AND gates at minimum-AND, and `32 x 35 = 1,120` AND gates at AD=3).
- Tracing one layer further into the penultimate AES layer (`round 4, layer 0`), every one of the 16 columns feeds **exactly 2 cyclically adjacent rows** into the live final-layer S-boxes (`(2,3), (3,0), (0,1), (1,2)` for `s[0], s[2]`, and `(0,1), (1,2), (2,3), (3,0)` for `s[1], s[3]`). By cyclic symmetry of AES `MixColumns`, all 16 columns share one 32-to-16 linear map realized in **`55 XOR` gates at depth `3`** (`haraka512_half_mixcols_min_xor_gd3_g55_a0_gd3_ad0.slp`), compared to `88-97` XOR gates for full `MixColumns`.

---

## Complete Circuit Tables & Published Baselines

All circuit metrics below are generated programmatically from [`circuits/index.json`](circuits/index.json). Every circuit uses byte-wise LSB-first bit ordering (`wire 8*i + b` = bit `b` of byte `i`) and is built over public-domain AES S-box (`A=28/AD=4`, `A=28/AD=5`, `A=32/AD=7`, `A=33/AD=4`, `A=35/AD=3`) and full `MixColumns` (`88 XOR/GD=5`, `97 XOR/GD=3`) building blocks from the NIST Circuit Complexity repository (`usnistgov/Circuits`).

### 1. FAEST-EM-128 OWF (160 S-boxes) vs. Published NIST `aes128-cipher` Reference Circuits
*Note: `usnistgov/Circuits` (`master`) has no FAEST-EM circuits; its flat `aes128-cipher` circuits (160 S-boxes without Even-Mansour feed-forward) are listed below for exact reference.*

| Circuit / Reference | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NIST `aes128-cipher-a4640` *(no EM XOR)* | 4,640 | 50 | 26,816 | 388 | 18,976 | 3,200 | 0 | NIST `usnistgov/Circuits` TM1 min-AND (`A29/AD5`) |
| NIST `aes128-cipher-a5120` *(no EM XOR)* | 5,120 | 50 | 22,176 | 286 | 16,576 | 480 | 0 | NIST `usnistgov/Circuits` TM4 min-gate (`A32/AD5`) |
| NIST `aes128-cipher-a7520` *(no EM XOR)* | 7,520 | 30 | 40,900 | 188 | 32,740 | 640 | 0 | NIST `usnistgov/Circuits` TM2 min-AD (`A47/AD3`) |
| `faest_em_128_min_and_g25824_a4480_gd276_ad40` | **4,480** | **40** | **25,824** | **276** | 14,944 | 6,400 | 0 | Min-AND (28A/AD4 S-box + 88-XOR MC, 160 S-boxes) |
| `faest_em_128_min_gate_g21184_a5120_gd367_ad70` | **5,120** | **70** | **21,184** | **367** | 14,464 | 1,600 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC, 160 S-boxes) |
| `faest_em_128_min_ad_g30148_a5600_gd188_ad30` | **5,600** | **30** | **30,148** | **188** | 19,588 | 4,960 | 0 | Min-AD (35A/AD3 S-box + 97-XOR/GD3 MC, 160 S-boxes) |

### 2. FAEST-EM-192 OWF (288 S-boxes) & FAEST-EM-256 OWF (448 S-boxes)
*Absent from `usnistgov/Circuits` (`master`). S-box counts match FAEST v2 Table 2.3 (`288` for EM-192, `448` for EM-256).*

| Circuit / Reference | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `faest_em_192_min_and_g46512_a8064_gd332_ad48` | **8,064** | **48** | **46,512** | **332** | 26,928 | 11,520 | 0 | Min-AND (28A/AD4 S-box + 88-XOR MC, 288 S-boxes) |
| `faest_em_192_min_gate_g38160_a9216_gd441_ad84` | **9,216** | **84** | **38,160** | **441** | 26,064 | 2,880 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC, 288 S-boxes) |
| `faest_em_192_min_ad_g54306_a10080_gd226_ad36` | **10,080** | **36** | **54,306** | **226** | 35,298 | 8,928 | 0 | Min-AD (35A/AD3 S-box + 97-XOR/GD3 MC, 288 S-boxes) |
| `faest_em_256_min_and_g72384_a12544_gd388_ad56` | **12,544** | **56** | **72,384** | **388** | 41,920 | 17,920 | 0 | Min-AND (28A/AD4 S-box + 88-XOR MC, 448 S-boxes) |
| `faest_em_256_min_gate_g59392_a14336_gd515_ad98` | **14,336** | **98** | **59,392** | **515** | 40,576 | 4,480 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC, 448 S-boxes) |
| `faest_em_256_min_ad_g84520_a15680_gd264_ad42` | **15,680** | **42** | **84,520** | **264** | 54,952 | 13,888 | 0 | Min-AD (35A/AD3 S-box + 97-XOR/GD3 MC, 448 S-boxes) |

### 3. Full Keyed Rijndael-192 (336 S-boxes) & Rijndael-256 (560 S-boxes)
*Absent from `usnistgov/Circuits` (`master`). Full `(key, plaintext) -> ciphertext` circuits including `KeyExpansion`.*

| Circuit / Reference | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `rijndael192_enc_min_and_g54960_a9408_gd337_ad48` | **9,408** | **48** | **54,960** | **337** | 32,088 | 13,464 | 0 | Min-AND (28A/AD4 S-box + 88-XOR MC, 336 S-boxes) |
| `rijndael192_enc_min_and_shallow_g60114_a9408_gd238_ad48` | **9,408** | **48** | **60,114** | **238** | 41,610 | 9,096 | 0 | Min-AND Shallow-GD (28A/AD4/GD16 + 97-XOR/GD3 MC + telescoped KS) |
| `rijndael192_enc_min_gate_g45216_a10752_gd457_ad84` | **10,752** | **84** | **45,216** | **457** | 31,080 | 3,384 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC, 336 S-boxes) |
| `rijndael192_enc_min_ad_g65490_a11760_gd226_ad36` | **11,760** | **36** | **65,490** | **226** | 43,290 | 10,440 | 0 | Min-AD (35A/AD3/GD15 + 97-XOR/GD3 MC + telescoped KS) |
| `rijndael256_enc_min_and_g86912_a15680_gd729_ad112` | **15,680** | **112** | **86,912** | **729** | 55,071 | 16,161 | 0 | Min-AND Heterogeneous (KS 28A/AD4/G132 + Enc 28A/AD5/G124 + 88-XOR MC) |
| `rijndael256_enc_min_gate_g74256_a17920_gd1009_ad196` | **17,920** | **196** | **74,256** | **1009** | 50,703 | 5,633 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC, 560 S-boxes) |
| `rijndael256_enc_low_gate_ad112_g74480_a18032_gd813_ad112` | **18,032** | **112** | **74,480** | **813** | 51,263 | 5,185 | 0 | Low-Gate AD=112 Heterogeneous (KS 33A/AD4/G105 + Enc 32A/AD7/G103) |
| `rijndael256_enc_min_ad_g91504_a16464_gd477_ad84` | **16,464** | **84** | **91,504** | **477** | 59,887 | 15,153 | 0 | Min-AD Heterogeneous (KS 35A/AD3/G157 + Enc 28A/AD5/G124 + telescoped KS) |
| `rijndael256_enc_min_ad_shallow_g102968_a16464_gd421_ad84` | **16,464** | **84** | **102,968** | **421** | 71,127 | 15,377 | 0 | Min-AD Shallow-GD Heterogeneous (KS 35A/AD3/GD13 + Enc 28A/AD4/GD16 + telescoped KS) |

### 4. SPHINCS+ Haraka-256 v2 (320 S-boxes) & Haraka-512 v2 (608 Live S-boxes) + Half-MixColumns
*Absent from `usnistgov/Circuits` (`master`). Haraka-512 v2 prunes 32 dead final-layer S-boxes (640 $\to$ 608) and uses the 55-XOR depth-3 Half-MixColumns block across all 16 penultimate columns.*

| Circuit / Reference | #AND | AND Depth | Total Gates | Gate Depth | #XOR | #XNOR | #NOT | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `haraka256_v2_min_and_g49536_a8960_gd271_ad40` | **8,960** | **40** | **49,536** | **271** | 26,508 | 14,068 | 0 | Min-AND (28A/AD4 S-box + 88-XOR MC + XNOR RC folding, 320 S-boxes) |
| `haraka256_v2_min_and_shallow_g53136_a8960_gd191_ad40` | **8,960** | **40** | **53,136** | **191** | 34,259 | 9,917 | 0 | Min-AND Shallow-GD (28A/AD4/GD16 + 97-XOR/GD3 MC + XNOR RC folding) |
| `haraka256_v2_min_gate_g40256_a10240_gd361_ad70` | **10,240** | **70** | **40,256** | **361** | 25,548 | 4,468 | 0 | Min-Gate (32A/G103 S-box + 88-XOR MC + XNOR RC folding) |
| `haraka256_v2_min_ad_g58256_a11200_gd181_ad30` | **11,200** | **30** | **58,256** | **181** | 35,859 | 11,197 | 0 | Min-AD (35A/AD3/GD15 + 97-XOR/GD3 MC + XNOR RC folding) |
| `haraka512_v2_min_and_g93360_a17024_gd269_ad40` | **17,024** | **40** | **93,360** | **269** | 49,694 | 26,642 | 0 | Min-AND (608 live 28A/AD4 S-boxes + 16 Half-MC55 + 88-XOR MC + XNOR RC) |
| `haraka512_v2_min_and_shallow_g100056_a17024_gd191_ad40` | **17,024** | **40** | **100,056** | **191** | 64,287 | 18,745 | 0 | Min-AND Shallow-GD (608 live 28A/AD4/GD16 + 16 Half-MC55 + 97-XOR/GD3 MC + XNOR RC) |
| `haraka512_v2_min_gate_g75728_a19456_gd360_ad70` | **19,456** | **70** | **75,728** | **360** | 47,870 | 8,402 | 0 | Min-Gate (608 live 32A/G103 S-boxes + 16 Half-MC55 + 88-XOR MC + XNOR RC) |
| `haraka512_v2_min_ad_g109784_a21280_gd181_ad30` | **21,280** | **30** | **109,784** | **181** | 67,327 | 21,177 | 0 | Min-AD (608 live 35A/AD3/GD15 + 16 Half-MC55 + 97-XOR/GD3 MC + XNOR RC) |
| `haraka512_half_mixcols_min_xor_gd3_g55_a0_gd3_ad0` | **0** | **0** | **55** | **3** | 55 | 0 | 0 | 2-row truncated AES MixColumns (32->16, 55 XOR, GD=3) |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier:

```bash
python3 verify_faest_haraka_circuits.py
```

The verifier independently derives the FIPS-197 AES S-box algebraically over $\mathbb{F}_{2^8}$, parses every `.slp` file in `circuits/`, validates all structural counts and depths against `circuits/index.json` (enforcing `0 NOT` and `0 dead gates`), evaluates every circuit on official FAEST v2 (`faest-sign/faest-ref`) and Haraka v2 (ToSC 2016) Known-Answer Tests plus `128` deterministic random test vectors (plus all `32` basis vectors for `Half-MixColumns`), and confirms that mutating the last gate of every circuit triggers a verification failure.

Verify file integrity via SHA-256:

```bash
sha256sum -c SHA256SUMS
```

---

## References

1. C. Baum, W. Beullens, L. Braun, C. Delpech de Saint Guilhem, M. Klooß, C. Majenz, S. Mukherjee, E. Orsini, S. Ramacher, C. Rechberger, L. Roy, and P. Scholl, *FAEST: Algorithm Specifications (Version 2.0)*, NIST PQC Round-2 Additional Digital Signatures Submission, 2024–2025 (`https://faest.info/`, `https://github.com/faest-sign/faest-ref`).
2. J. Daemen and V. Rijmen, *AES Proposal: Rijndael*, 1999; National Institute of Standards and Technology, *Advanced Encryption Standard (AES)*, FIPS PUB 197, 2001.
3. S. Kölbl, M. M. Lauridsen, F. Mendel, and C. Rechberger, *Haraka v2 – Efficient Short-Input Hashing for Post-Quantum Applications*, IACR Transactions on Symmetric Cryptology (ToSC), Vol. 2016, Issue 2, pp. 1–29 (`https://github.com/kste/haraka`).
4. D. J. Bernstein et al., *SPHINCS+: Submission to the NIST Post-Quantum Project (v3.1)*, 2022; National Institute of Standards and Technology, *Stateless Hash-Based Digital Signature Standard (SLH-DSA)*, FIPS PUB 205, 2024.
5. NIST Circuit Complexity Project, *Boolean Circuits Repository (`usnistgov/Circuits`)*, `https://github.com/usnistgov/Circuits` (including 2026 AES S-box circuits `A28/AD4`, `A28/AD5`, `A32/G103`, `A33/AD4`, `A35/AD3` credited by NIST to M. Nasr, Anthropic, and AES MixColumns / AES-128 cipher reference circuits).
6. J. Boyar and R. Peralta, *A Small Depth-16 Circuit for the AES S-Box*, IFIP SEC 2012, LNCS 7329, pp. 287–298; A. Maximov and P. Ekdahl, *New Circuit Minimization Techniques for Smaller and Faster AES SBoxes*, IACR TCHES 2019(4), pp. 91–125; J. Jean, *88-XOR Implementation of the AES MixColumns Matrix*, IACR ePrint 2026/1481.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T12:37:56Z`
- **Strongest Prior Published Record Checked:** No published gate-level netlist exists for FAEST-EM-128/192/256, keyed Rijndael-192/256 (192/256-bit block), Haraka-256/512 v2, or a 2-row truncated AES MixColumns. Closest comparable prior: NIST usnistgov/Circuits flat AES-128 cipher circuits (aes128-cipher-a4640-ad50-g26816-gd388, a5120-ad50-g22176-gd286, a5440-ad40-g25380-gd188, a7200-ad40-g29060-gd158, a7520-ad30-g40900-gd188) and NIST AES S-box/MixColumns building blocks (2026, credited to M. Nasr / Anthropic; MixColumns 88/GD5 and 97/GD3; Jean ePrint 2026/1481). None of these is the same primitive; FAEST-EM-128 min_ad (5600 AND, AD30, G30148, GD188, including the EM feed-forward) strictly beats a7520 (7520 AND, AD30, G40900, GD188), and min_and (4480 AND, AD40) beats a4640 on AND, AD, gates, and GD.
- **Live External Sources Checked:**
  - https://github.com/usnistgov/Circuits (data/slp/aes listing via https://api.github.com/repos/usnistgov/Circuits/contents/data/slp/aes/aes-sbox: confirmed aes-sbox-a28-ad5-g124, a28-ad4-g132, a33-ad4-g105, a28-ad4-g141-gd16, a35-ad3-g157-gd15, a35-ad3-g183-gd13, a32-ad7-g103; aes128-cipher-a4640/a5120/a5440/a7200/a7520; credit to Milad Nasr (@ Anthropic) 2026-09-24; no Haraka/FAEST/Rijndael-256-block circuits)
  - https://csrc.nist.gov/projects/circuit-complexity/list-of-circuits (MixColumns xor88-depth5, xor89-depth4, xor97-depth3)
  - https://eprint.iacr.org/2026/1481 (J. Jean, 88-XOR Implementation of the AES MixColumns Matrix — exists as cited)
  - https://faest.info/faest-spec-v1.1.pdf (FAEST EM OWF defined via QuickSilver constraints, no Boolean netlist)
  - https://eprint.iacr.org/2016/098 and https://github.com/kste/haraka (Haraka v2; no AND-count netlist published)
  - https://eprint.iacr.org/2023/174.pdf (depth-3 MixColumns 102 XOR; no 2-row partial MixColumns result)
  - https://eprint.iacr.org/2026/1035 and https://eprint.iacr.org/2026/1735 (Rijndael-256 SoK/implementations, no gate-level netlists)
  - https://eprint.iacr.org/2023/996.pdf (VOLE-ZK signatures context, no Haraka circuit)
<!-- VERIFYHASH_PRIOR_ART_END -->
