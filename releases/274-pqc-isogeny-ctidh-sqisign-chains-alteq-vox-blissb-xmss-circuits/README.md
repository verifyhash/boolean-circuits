# Prime-Field Addition Chains for Isogeny PQC (CSIDH-512, CTIDH, dCTIDH, SQIsign) and Low-Depth Boolean Circuits for ALTEQ, VOX/FOX, BLISS-B, and XMSS/LMS

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25241550.svg)](https://doi.org/10.5281/zenodo.25241550)

This release provides **33 verified constant-time prime-field addition chains** (`chains/*.chain`) and **23 verified Boolean-masking-ready straight-line circuits** (`circuits/*.slp`) over the basis `{AND, XOR, XNOR}` (`0 NOT` gates, `0` dead gates), accompanied by an independent zero-dependency Python verifier (`verify_isogeny_pqc_circuits.py`).

## Highlights

1. **CSIDH-512 / CTIDH-512, CTIDH-1024, CTIDH-2048, and dCTIDH-2047 Constant-Time Field Chains:**
   - **Field Inversion (`fp_inv`, $x^{p-2} \bmod p$):** Strictly reduces total operations and field multiplications across all 7 official primes compared to `high-ctidh-20210523` (Banegas et al., TCHES 2021) and `PaZeZeVaAt/dCTIDH`:
     - **CSIDH-512 / CTIDH-511 / CTIDH-512:** `505S + 85M = 590` vs `507S + 97M = 604` (**-14 ops, -12M**).
     - **CTIDH-1024:** `1017S + 153M = 1170` vs `1014S + 174M = 1188` (**-18 ops, -21M**).
     - **CTIDH-2048:** `2042S + 289M = 2331` vs `2041S + 317M = 2358` (**-27 ops, -28M**).
     - **dCTIDH-2047 (`m1l226`, `m4l205`, `m6l194`, `m7l188`):** **-33 to -46 total ops (-35 to -48M)**.
   - **Field Square Root (`fp_sqrt`, $x^{(p+1)/4} \bmod p$):** Exploits the smooth factorization $\frac{p+1}{4} = 2^{e-2} \prod_{i=1}^{N} \ell_i$ by decomposing the product of small odd primes into pairwise-disjoint low-weight factors (such as $2^{18}+1 = 5\cdot 13\cdot 37\cdot 109$, $2^{24}+1 = 97\cdot 257\cdot 673$, and $2^{40}+2^{20}+1 = 3\cdot 7\cdot 13\cdot 61\cdot 151\cdot 331\cdot 1321$) composed with a short chain for the remaining cofactor:
     - **CSIDH-512 / CTIDH-511 / CTIDH-512:** `503S + 73M = 576` vs `506S + 96M = 602` (**-26 ops, -23M, -24.0% multiplications**).
     - **CTIDH-1024:** `1010S + 137M = 1147` vs `1013S + 174M = 1187` (**-40 ops, -37M, -21.3% multiplications**).
     - **CTIDH-2048:** `2038S + 262M = 2300` vs `2040S + 316M = 2356` (**-56 ops, -54M**).
     - **dCTIDH-2047 (`m1l226`, `m4l205`, `m6l194`, `m7l188`):** **-41 to -55 total ops (-39 to -55M)**.
2. **SQIsign2D-West / NIST Round 2 & Round 3 SQIsign (`the-sqisign`) Chains:**
   - Covers all 5 official smooth primes $p = c \cdot 2^T - 1$: NIST Round 2 / SQIsign2D-West Levels I/III/V (`p5248` $= 5\cdot 2^{248}-1$, `p65376` $= 65\cdot 2^{376}-1$, `p27500` $= 27\cdot 2^{500}-1$) and NIST Round 3 (Sept. 2026) Levels I/III/V (`p324_3` $= 3\cdot 2^{324}-1$, `p27500` $= 27\cdot 2^{500}-1$, `p664_17` $= 17\cdot 2^{664}-1$).
   - Uses short Brauer-repunit addition chains for $2^k - 1$ together with the algebraic factorization $c \cdot 2^T - 3 = 3\big((c/3)\cdot 2^T - 1\big)$ whenever $3 \mid c$, improving `fp_inv`, `fp_is_square`, and all but one `fp_exp3div4` chain (tying `p324_3` `fp_exp3div4`) relative to `SQISign/the-sqisign` (`src/gf/sat64/lvlx/fp_generic.c`, `pow_ones`), including **-4M** on `p27500` `fp_inv` (`503S + 14M = 517` vs `503S + 18M = 521`) and **-2M** on `p324_3` `fp_inv` (`324S + 11M = 335` vs `324S + 13M = 337`).
   - Note: For `fp_sqrt` ($x^{(p+1)/4} = x^{c\cdot 2^{T-2}}$), the Broadwell implementations in `SQISign/sqisign2d-west-ac24` already achieve `248S + 1M` (`p5248`), `380S + 1M` (`p65376`), and `502S + 2M` (`p27500`); those square-root chains are not claimed as improvements here.
3. **Low-Depth Boolean-Masking-Ready Circuits (`{AND, XOR, XNOR}`, 0 NOT, 0 dead gates):**
   - All 23 circuits are unmasked straight-line Boolean circuits over `{AND, XOR, XNOR}` intended for Boolean masking schemes (such as ISW, DOM, and HPC2) in which `XOR`/`XNOR` gates execute linearly share-by-share and masked randomness and latency scale with AND-count and AND-depth (`AD`).
   - **NIST SP 800-208 XMSS / LMS Full 64-Round SHA-256 Compression (`xmss_sha256_compress_low_ad.slp`):** Achieves **AND-depth `505`** and **gate-depth `1310`** (`63304` AND, `114938` XOR, `1002` XNOR, `179244` total gates), a **3.18x reduction in AND-depth** and **4.17x reduction in gate-depth** compared to NIST `usnistgov/Circuits` (`22,632` AND, `AD = 1,607`, `GD = 5,458`) and Bristol Fashion `sha256.txt` (`22,573` AND, `AD = 1,607`), trading higher AND-gate count for substantially lower multiplicative depth.
   - **ALTEQ ($\mathbb{F}_{2^{32}-5}$), VOX/FOX ($\mathbb{F}_{251}, \mathbb{F}_{1021}, \mathbb{F}_{4093}$), BLISS-B CDT & Bernoulli Samplers, and XMSS WOTS+ Checksum:** Reference low-depth `22` standalone circuits using direct pseudo-Mersenne $2^W \equiv C$ bit-heap carry-save compression, parallel Sklansky prefix adders, and shared-prefix constant-threshold comparator DAGs (`AD = 4, 5, 6` for 16/32/64-bit BLISS-B CDT; `AD = 11` for 64-nibble WOTS+ checksum).

---

## Part 1: Isogeny PQC Prime-Field Addition Chains

### 1.1 CSIDH-512, CTIDH-512/1024/2048, and dCTIDH-2047

| Artifact | Scheme / Prime | Operation | SQR | MUL | Total | Published Baseline | Ref Source | Delta (Total / MUL) |
|---|---|---|---:|---:|---:|---:|---|---:|
| `ctidh_512_fp_inv.chain` | CSIDH-512 / CTIDH-511 / CTIDH-512 | fp_inv (p-2) | 505 | 85 | **590** | 507S + 97M = 604 | high-ctidh-20210523 (fp_inv512.c) | **-14 / -12M** |
| `ctidh_512_fp_sqrt.chain` | CSIDH-512 / CTIDH-511 / CTIDH-512 | fp_sqrt ((p+1)/4) | 503 | 73 | **576** | 506S + 96M = 602 | high-ctidh-20210523 (fp_sqrt512.c) | **-26 / -23M** |
| `ctidh_1024_fp_inv.chain` | CTIDH-1024 | fp_inv (p-2) | 1017 | 153 | **1170** | 1014S + 174M = 1188 | high-ctidh-20210523 (fp_inv1024.c) | **-18 / -21M** |
| `ctidh_1024_fp_sqrt.chain` | CTIDH-1024 | fp_sqrt ((p+1)/4) | 1010 | 137 | **1147** | 1013S + 174M = 1187 | high-ctidh-20210523 (fp_sqrt1024.c) | **-40 / -37M** |
| `ctidh_2048_fp_inv.chain` | CTIDH-2048 | fp_inv (p-2) | 2042 | 289 | **2331** | 2041S + 317M = 2358 | high-ctidh-20210523 (fp_inv2048.c) | **-27 / -28M** |
| `ctidh_2048_fp_sqrt.chain` | CTIDH-2048 | fp_sqrt ((p+1)/4) | 2038 | 262 | **2300** | 2040S + 316M = 2356 | high-ctidh-20210523 (fp_sqrt2048.c) | **-56 / -54M** |
| `dctidh_2047m1l226_fp_inv.chain` | dCTIDH-2047m1l226 | fp_inv (p-2) | 2042 | 284 | **2326** | 2040S + 319M = 2359 | PaZeZeVaAt/dCTIDH (fp_inv2047m1l226.c) | **-33 / -35M** |
| `dctidh_2047m1l226_fp_sqrt.chain` | dCTIDH-2047m1l226 | fp_sqrt ((p+1)/4) | 2038 | 254 | **2292** | 2038S + 309M = 2347 | PaZeZeVaAt/dCTIDH (fp_sqrt2047m1l226.c) | **-55 / -55M** |
| `dctidh_2047m4l205_fp_inv.chain` | dCTIDH-2047m4l205 | fp_inv (p-2) | 2043 | 283 | **2326** | 2040S + 325M = 2365 | PaZeZeVaAt/dCTIDH (fp_inv2047m4l205.c) | **-39 / -42M** |
| `dctidh_2047m4l205_fp_sqrt.chain` | dCTIDH-2047m4l205 | fp_sqrt ((p+1)/4) | 2037 | 237 | **2274** | 2038S + 280M = 2318 | PaZeZeVaAt/dCTIDH (fp_sqrt2047m4l205.c) | **-44 / -43M** |
| `dctidh_2047m6l194_fp_inv.chain` | dCTIDH-2047m6l194 | fp_inv (p-2) | 2043 | 279 | **2322** | 2041S + 324M = 2365 | PaZeZeVaAt/dCTIDH (fp_inv2047m6l194.c) | **-43 / -45M** |
| `dctidh_2047m6l194_fp_sqrt.chain` | dCTIDH-2047m6l194 | fp_sqrt ((p+1)/4) | 2037 | 221 | **2258** | 2039S + 260M = 2299 | PaZeZeVaAt/dCTIDH (fp_sqrt2047m6l194.c) | **-41 / -39M** |
| `dctidh_2047m7l188_fp_inv.chain` | dCTIDH-2047m7l188 | fp_inv (p-2) | 2044 | 282 | **2326** | 2042S + 330M = 2372 | PaZeZeVaAt/dCTIDH (fp_inv2047m7l188.c) | **-46 / -48M** |
| `dctidh_2047m7l188_fp_sqrt.chain` | dCTIDH-2047m7l188 | fp_sqrt ((p+1)/4) | 2037 | 215 | **2252** | 2040S + 256M = 2296 | PaZeZeVaAt/dCTIDH (fp_sqrt2047m7l188.c) | **-44 / -41M** |

### 1.2 SQIsign2D-West / NIST Round 2 & Round 3 SQIsign (`the-sqisign`)

| Artifact | Scheme / Prime | Operation | SQR | MUL | Total | Published Baseline | Ref Source | Delta (Total / MUL) |
|---|---|---|---:|---:|---:|---:|---|---:|
| `sqisign_p5248_exp3div4.chain` | SQIsign2D-West / NIST R2 Level I (p5248) | fp_exp3div4 ((p-3)/4) | 247 | 12 | **259** | 247S + 14M = 261 | SQISign/the-sqisign (fp_generic.c pow_ones) | **-2 / -2M** |
| `sqisign_p5248_fp_inv.chain` | SQIsign2D-West / NIST R2 Level I (p5248) | fp_inv (p-2) | 249 | 13 | **262** | 249S + 15M = 264 | SQISign/the-sqisign (fp_generic.c fp_inv) | **-2 / -2M** |
| `sqisign_p5248_is_square.chain` | SQIsign2D-West / NIST R2 Level I (p5248) | fp_is_square ((p-1)/2) | 248 | 13 | **261** | 248S + 15M = 263 | SQISign/the-sqisign (fp_generic.c fp_is_square) | **-2 / -2M** |
| `sqisign_p324_3_exp3div4.chain` | NIST R3 SQIsign Level I (p324_3) | fp_exp3div4 ((p-3)/4) | 322 | 12 | **334** | 322S + 12M = 334 | SQISign/the-sqisign (fp_generic.c pow_ones) | **+0 / +0M** |
| `sqisign_p324_3_fp_inv.chain` | NIST R3 SQIsign Level I (p324_3) | fp_inv (p-2) | 324 | 11 | **335** | 324S + 13M = 337 | SQISign/the-sqisign (fp_generic.c fp_inv) | **-2 / -2M** |
| `sqisign_p324_3_is_square.chain` | NIST R3 SQIsign Level I (p324_3) | fp_is_square ((p-1)/2) | 323 | 12 | **335** | 323S + 13M = 336 | SQISign/the-sqisign (fp_generic.c fp_is_square) | **-1 / -1M** |
| `sqisign_p65376_exp3div4.chain` | SQIsign2D-West / NIST R2 Level III (p65376) | fp_exp3div4 ((p-3)/4) | 379 | 13 | **392** | 379S + 15M = 394 | SQISign/the-sqisign (fp_generic.c pow_ones) | **-2 / -2M** |
| `sqisign_p65376_fp_inv.chain` | SQIsign2D-West / NIST R2 Level III (p65376) | fp_inv (p-2) | 381 | 14 | **395** | 381S + 16M = 397 | SQISign/the-sqisign (fp_generic.c fp_inv) | **-2 / -2M** |
| `sqisign_p65376_is_square.chain` | SQIsign2D-West / NIST R2 Level III (p65376) | fp_is_square ((p-1)/2) | 380 | 13 | **393** | 380S + 16M = 396 | SQISign/the-sqisign (fp_generic.c fp_is_square) | **-3 / -3M** |
| `sqisign_p27500_exp3div4.chain` | NIST R2 Level V / NIST R3 Level III (p27500) | fp_exp3div4 ((p-3)/4) | 501 | 15 | **516** | 501S + 17M = 518 | SQISign/the-sqisign (fp_generic.c pow_ones) | **-2 / -2M** |
| `sqisign_p27500_fp_inv.chain` | NIST R2 Level V / NIST R3 Level III (p27500) | fp_inv (p-2) | 503 | 14 | **517** | 503S + 18M = 521 | SQISign/the-sqisign (fp_generic.c fp_inv) | **-4 / -4M** |
| `sqisign_p27500_is_square.chain` | NIST R2 Level V / NIST R3 Level III (p27500) | fp_is_square ((p-1)/2) | 502 | 16 | **518** | 502S + 18M = 520 | SQISign/the-sqisign (fp_generic.c fp_is_square) | **-2 / -2M** |
| `sqisign_p664_17_exp3div4.chain` | NIST R3 SQIsign Level V (p664_17) | fp_exp3div4 ((p-3)/4) | 665 | 14 | **679** | 665S + 15M = 680 | SQISign/the-sqisign (fp_generic.c pow_ones) | **-1 / -1M** |
| `sqisign_p664_17_fp_inv.chain` | NIST R3 SQIsign Level V (p664_17) | fp_inv (p-2) | 667 | 15 | **682** | 667S + 16M = 683 | SQISign/the-sqisign (fp_generic.c fp_inv) | **-1 / -1M** |
| `sqisign_p664_17_is_square.chain` | NIST R3 SQIsign Level V (p664_17) | fp_is_square ((p-1)/2) | 666 | 14 | **680** | 666S + 16M = 682 | SQISign/the-sqisign (fp_generic.c fp_is_square) | **-2 / -2M** |

*(Note: `SQISign/sqisign2d-west-ac24/src/gf/ref/gfx/fp.c` computes `fp_exp3div4` via a generic bit-by-bit square-and-multiply loop, so `SQISign/the-sqisign/src/gf/sat64/lvlx/fp_generic.c` (`pow_ones`) is used above as the stronger published baseline.)*

### 1.3 ALTEQ and VOX/FOX Prime-Field Inversion Chains

| Artifact | Scheme / Prime | Operation | SQR | MUL | Total | Published Baseline | Ref Source | Delta (Total / MUL) |
|---|---|---|---:|---:|---:|---:|---|---:|
| `alteq_f2p32m5_inv.chain` | ALTEQ (F_{2^32-5}) | fp_inv (4294967289) | 31 | 8 | **39** | 31S + 29M = 60 | Binary square-and-multiply | **-21 / -21M** |
| `vox_f251_inv.chain` | VOX-128 / FOX-I (F_251) | fp_inv (249) | 6 | 4 | **10** | 7S + 5M = 12 | Binary square-and-multiply | **-2 / -1M** |
| `vox_f1021_inv.chain` | VOX-192 (F_1021) | fp_inv (1019) | 8 | 5 | **13** | 9S + 8M = 17 | Binary square-and-multiply | **-4 / -3M** |
| `fox_f4093_inv.chain` | FOX-III (F_4093) | fp_inv (4091) | 11 | 5 | **16** | 11S + 10M = 21 | Binary square-and-multiply | **-5 / -5M** |

*(Baselines in Table 1.3 are the elementary binary square-and-multiply formula $(\lfloor \log_2 E \rfloor, \mathrm{hw}(E)-1)$ rather than optimized implementation baselines; these four chains are provided as standalone reference artifacts. For $E = 249$, total length 10 equals the exact shortest addition-chain length $\ell(249) = 10$.)*

---

## Part 2: Boolean-Masking-Ready Circuits (`{AND, XOR, XNOR}`)

### 2.1 Full 64-Round SHA-256 Compression Depth Comparison (NIST SP 800-208 XMSS / LMS)

| Circuit / Source | AND | XOR | XNOR | NOT | Total Gates | AND-Depth (AD) | Gate-Depth (GD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| NIST `usnistgov/Circuits` (SHA-256 IV256+input512) | 22,632 | — | — | — | — | 1,607 | 5,458 |
| Bristol Fashion `sha256.txt` (IV256+input512) | 22,573 | 110,644 | — | — | — | 1,607 | — |
| **`xmss_sha256_compress_low_ad.slp` (this release)** | **63,304** | **114,938** | **1,002** | **0** | **179,244** | **505** | **1,310** |

The depth reduction comes from three structural properties: (1) 1-AND-per-bit `Ch(e,f,g) = g ^ (e & (f ^ g))` and `Maj(a,b,c) = a ^ ((a ^ b) & (a ^ c))`, (2) pre-adding early-arriving round operands $U_t = h + K_t + W_t$ and $V_t = d + U_t$ off the critical path of $(a, e)$, and (3) carry-save 3:2 compression followed by mutually-exclusive `(P, G)` Sklansky parallel-prefix adders (`AD = 6` per 32-bit addition). Note that the NIST and Bristol circuits above are size-optimized; depth-oriented MPC circuit synthesis frameworks (Demmler et al., CCS 2015 / TinyGMW; Büscher et al., ESORICS 2016 / ShallowCC; SynCirc, IACR ePrint 2026/561) also explore AND-depth tradeoffs, though no published explicit SHA-256 compression netlist with `AD <= 505` is known to the authors.

### 2.2 Complete Verified Circuit Inventory (23 Circuits)

| Circuit | Family | In | Out | AND | XOR | XNOR | NOT | Total | AD | GD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `alteq_f2p32m5_add.slp` | ALTEQ (F_{2^32-5}) | 64 | 32 | 331 | 375 | 7 | 0 | 713 | **8** | 17 |
| `alteq_f2p32m5_sub.slp` | ALTEQ (F_{2^32-5}) | 64 | 32 | 341 | 400 | 61 | 0 | 802 | **7** | 17 |
| `alteq_f2p32m5_reduce64.slp` | ALTEQ (F_{2^32-5}) | 64 | 32 | 410 | 657 | 5 | 0 | 1072 | **13** | 32 |
| `alteq_f2p32m5_sqr.slp` | ALTEQ (F_{2^32-5}) | 32 | 32 | 1613 | 3479 | 5 | 0 | 5097 | **18** | 47 |
| `alteq_f2p32m5_mul.slp` | ALTEQ (F_{2^32-5}) | 64 | 32 | 2844 | 6291 | 5 | 0 | 9140 | **20** | 51 |
| `vox_f251_add.slp` | VOX-128 / FOX-I (F_251) | 16 | 8 | 51 | 73 | 7 | 0 | 131 | **6** | 13 |
| `vox_f251_sqr.slp` | VOX-128 / FOX-I (F_251) | 8 | 8 | 167 | 320 | 5 | 0 | 492 | **14** | 35 |
| `vox_f251_mul.slp` | VOX-128 / FOX-I (F_251) | 16 | 8 | 243 | 479 | 5 | 0 | 727 | **16** | 40 |
| `vox_f251_inv.slp` | VOX-128 / FOX-I (F_251) | 8 | 8 | 1974 | 3836 | 50 | 0 | 5860 | **148** | 370 |
| `vox_f1021_add.slp` | VOX-192 (F_1021) | 20 | 10 | 65 | 94 | 7 | 0 | 166 | **7** | 16 |
| `vox_f1021_sqr.slp` | VOX-192 (F_1021) | 10 | 10 | 207 | 415 | 4 | 0 | 626 | **14** | 35 |
| `vox_f1021_mul.slp` | VOX-192 (F_1021) | 20 | 10 | 327 | 676 | 4 | 0 | 1007 | **16** | 39 |
| `vox_f1021_inv.slp` | VOX-192 (F_1021) | 10 | 10 | 3291 | 6700 | 52 | 0 | 10043 | **192** | 475 |
| `fox_f4093_add.slp` | FOX-III (F_4093) | 24 | 12 | 84 | 117 | 7 | 0 | 208 | **7** | 16 |
| `fox_f4093_sqr.slp` | FOX-III (F_4093) | 12 | 12 | 283 | 573 | 4 | 0 | 860 | **14** | 35 |
| `fox_f4093_mul.slp` | FOX-III (F_4093) | 24 | 12 | 455 | 948 | 4 | 0 | 1407 | **16** | 40 |
| `blissb_cdt_16bit.slp` | BLISS-B (Ducas CHES 2014) | 16 | 3 | 38 | 40 | 16 | 0 | 94 | **4** | 11 |
| `blissb_cdt_32bit.slp` | BLISS-B (Ducas CHES 2014) | 32 | 3 | 96 | 81 | 32 | 0 | 209 | **5** | 13 |
| `blissb_cdt_64bit.slp` | BLISS-B (Ducas CHES 2014) | 64 | 4 | 286 | 221 | 76 | 0 | 583 | **6** | 17 |
| `blissb_bernoulli_exp_32bit.slp` | BLISS-B (BLISS-BI sigma=215) | 32 | 8 | 151 | 111 | 36 | 0 | 298 | **5** | 11 |
| `xmss_wots_checksum_w16.slp` | NIST SP 800-208 XMSS / LMS | 256 | 10 | 261 | 816 | 172 | 0 | 1249 | **11** | 33 |
| `xmss_sha256_round_fused.slp` | NIST SP 800-208 XMSS / LMS | 288 | 64 | 602 | 1432 | 26 | 0 | 2060 | **9** | 23 |
| `xmss_sha256_compress_low_ad.slp` | NIST SP 800-208 XMSS / LMS | 768 | 256 | 63304 | 114938 | 1002 | 0 | 179244 | **505** | 1310 |

All 22 non-SHA-256 circuits above are standalone verified reference circuits over `{AND, XOR, XNOR}` (`0 NOT`, `0` dead gates). Their metrics are reported directly from `circuits/index.json` without synthetic baseline estimates. For the BLISS-B CDT circuits (`blissb_cdt_16bit/32bit/64bit.slp`), the exact threshold tables are listed in `circuits/index.json` (`blissb_thresholds`) and follow the sign-symmetric half-Gaussian $D_{\sigma_2}^+$ distribution (weights $w_0 = 1/2$, $w_k = 2^{-k^2}$ for $k \ge 1$), differing from floor truncation $\lfloor \mathrm{CDF}_k \cdot 2^w \rfloor$ by `+1` LSB at $k \in \{1, 2\}$ (16-bit), $k \in \{3, 4\}$ (32-bit), and $k \in \{2, 3, 5, 6\}$ (64-bit).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier from the repository root:

```bash
sha256sum -c SHA256SUMS
python3 verify_isogeny_pqc_circuits.py
```

The verifier independently parses every `.chain` and `.slp` file, checks `0 NOT` gates and `0` dead steps/gates, recounts all metrics against `chains/index.json` and `circuits/index.json`, symbolically checks all 33 addition-chain exponents and modular identities, verifies all 23 Boolean circuits (exhaustively on $\mathbb{F}_{251}$ add/sqr/mul/inv, $\mathbb{F}_{1021}$ sqr/inv, $\mathbb{F}_{4093}$ sqr, and 16-bit BLISS-B CDT; NIST FIPS 180-4 KATs `""`, `"abc"`, and 2-block `"abcdbcde...nopq"` plus 128 random blocks on `xmss_sha256_compress_low_ad`; and $\ge 256$ boundary and random vectors on all remaining circuits), and executes a fail-closed final-step/final-gate mutation check on every artifact.

---

## References

1. G. Banegas, D. J. Bernstein, F. Campos, T. Chou, T. Lange, M. Meyer, B. Smith, and J. Sotáková, *"CTIDH: faster constant-time CSIDH"*, IACR TCHES 2021(4):351–387, `https://ctidh.isogeny.org/` (`high-ctidh-20210523`).
2. W. Castryck, T. Lange, C. Martindale, L. Panny, and J. Renes, *"CSIDH: An Efficient Post-Quantum Commutative Group Action"*, ASIACRYPT 2018.
3. F. Campos, J. Hellenbrand, M. Meyer, and K. Reijnders, *"dCTIDH: Fast & Deterministic CTIDH"*, IACR TCHES 2025, IACR ePrint 2025/107 (`https://eprint.iacr.org/2025/107`), artifact `https://artifacts.iacr.org/tches/2025/a27/`, repository `https://github.com/PaZeZeVaAt/dCTIDH`.
4. A. Basso, P. Dartois, L. De Feo, A. Leroux, L. Maino, G. Pope, D. Robert, and B. Wesolowski, *"SQIsign2D-West: The Fast, the Small, and the Safer"*, ASIACRYPT 2024, IACR ePrint 2024/760 (`https://github.com/SQISign/sqisign2d-west-ac24`), and SQIsign NIST PQC Round 2 & Round 3 reference software (`https://github.com/SQISign/the-sqisign`; Round 2 primes $5\cdot 2^{248}-1, 65\cdot 2^{376}-1, 27\cdot 2^{500}-1$ and Round 3 primes $3\cdot 2^{324}-1, 27\cdot 2^{500}-1, 17\cdot 2^{664}-1$, cf. IACR ePrint 2026/2221).
5. F. Rodríguez-Henríquez et al., *"On Fast Calculation of Addition Chains for Isogeny-Based Cryptography"*, IACR ePrint 2016/1045; D. Cervantes-Vázquez et al., *"Stronger and Faster Side-Channel Protections for CSIDH"*, LATINCRYPT 2019, IACR ePrint 2019/837.
6. M. Bläser, D. H. Duong, A. Joux, D. H. Nguyen, T. Plantard, Y. Qiao, W. Susilo, and G. Tang, *"ALTEQ: Digital Signatures from Alternating Trilinear Form Equivalence"*, NIST PQC Additional Digital Signatures Round 1.
7. J. Patarin, A. Petzoldt, J.-C. Faugère, L. Perret, et al., *"VOX: Post-Quantum Multivariate Signature Scheme"* (v1.0 / v1.1 FOX), NIST PQC Additional Digital Signatures Round 1.
8. L. Ducas, A. Durmus, T. Lepoint, and V. Lyubashevsky, *"Lattice Signatures and Bimodal Gaussians"*, CRYPTO 2013; L. Ducas, *"Accelerating BLISS: the Geometry of Ternary Polynomials"*, CHES 2014 (BLISS-B).
9. D. Cooper, D. Apon, Q. Dang, M. Davidson, M. Dworkin, and C. Miller, *NIST SP 800-208: Recommendation for Stateful Hash-Based Signature Schemes* (2020); RFC 8391 (XMSS); RFC 8554 (LMS); NIST FIPS 180-4 (Secure Hash Standard).
10. NIST Circuit Complexity Project (`https://github.com/usnistgov/Circuits`), Bristol Fashion MPC Circuits (`sha256.txt`), D. Demmler, G. Dessouky, F. Koushanfar, A.-R. Sadeghi, T. Schneider, and S. Zeitouni, *"Automated Synthesis of Optimized Circuits for Secure Computation"* (TinyGMW), ACM CCS 2015, N. Büscher et al., *"ShallowCC"*, ESORICS 2016, and SynCirc, IACR ePrint 2026/561.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T13:52:18Z`
- **Strongest Prior Published Record Checked:** CTIDH/CSIDH chains: high-ctidh-20210523 (Banegas et al., TCHES 2021) achieves fp_inv 507S+97M=604 (512), 1014S+174M=1188 (1024), 2041S+317M=2358 (2048) and fp_sqrt 506S+96M=602 (512), 1013S+174M=1187 (1024), 2040S+316M=2356 (2048). dCTIDH-2047 chains: PaZeZeVaAt/dCTIDH (Campos et al., TCHES 2025, ePrint 2025/107) achieves fp_inv 2359-2372 (319-330M) and fp_sqrt 2296-2347 (256-309M). SQIsign R2/R3 chains: SQISign/the-sqisign binary repunit pow_ones achieves p5248 (exp3div4 261, inv 264, is_square 263), p324_3 (334, 337, 336), p65376 (394, 397, 396), p27500 (518, 521, 520), p664_17 (680, 683, 682). Explicit 2-input SHA-256 compression Boolean netlists: NIST usnistgov/Circuits (22,632 AND, AD=1,607, GD=5,458) and Bristol Fashion sha256.txt (22,573 AND, 110,644 XOR, AD=1,607); depth-oriented MPC synthesis frameworks (TinyGMW CCS 2015, ShallowCC ESORICS 2016, SynCirc ePrint 2026/561 with multi-input ANDs) explore depth tradeoffs, with no published explicit 2-input {AND, XOR, XNOR} SHA-256 compression netlist at AD <= 505 found. ALTEQ, VOX/FOX, BLISS-B CDT/Bernoulli, and XMSS WOTS+ checksum have no directly comparable published {AND, XOR, XNOR} gate-level netlists.
- **Live External Sources Checked:**
  - https://ctidh.isogeny.org/ (Banegas et al., CTIDH: faster constant-time CSIDH, IACR TCHES 2021(4):351-387; high-ctidh-20210523)
  - https://eprint.iacr.org/2025/107 and https://github.com/PaZeZeVaAt/dCTIDH (Campos et al., dCTIDH: Fast & Deterministic CTIDH, IACR TCHES 2025)
  - https://github.com/SQISign/the-sqisign and https://github.com/SQISign/sqisign2d-west-ac24 (Basso et al., SQIsign2D-West, ASIACRYPT 2024 / ePrint 2024/760; SQIsign NIST R2 & R3)
  - https://eprint.iacr.org/2026/2221 (Ray, Dimension-4 SQIsign at Round-3 Parameters, 2026)
  - https://eprint.iacr.org/2019/837 (Cervantes-Vazquez et al., Stronger and Faster Side-Channel Protections for CSIDH, LATINCRYPT 2019)
  - https://github.com/mmcloughlin/addchain and https://github.com/JJChiDguez/csidh_withstrategies (cryptographic addition-chain & CSIDH repositories)
  - https://github.com/usnistgov/Circuits (NIST Circuit Complexity Project: SHA-256 IV256+input512, 22,632 AND, AD=1,607, GD=5,458)
  - https://homes.esat.kuleuven.be/~nsmart/MPC/ (Bristol Fashion MPC Circuits: sha256.txt, 22,573 AND, 110,644 XOR, AD=1,607)
<!-- VERIFYHASH_PRIOR_ART_END -->
