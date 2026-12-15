# FHE/MPC Transciphering Wave 2 & Lightweight Primitives (YuX-8, Chaghri, Alzette/SPARKLE, BAKSHEESH, Agrasta, Dasta-5) Zero-NOT Boolean Circuits

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25220736.svg)](https://doi.org/10.5281/zenodo.25220736)

Machine-verified, zero-`NOT` (`0 NOT`, `0` dead gates, zero constant-1 input wires) straight-line program (`.slp`) Boolean circuits for six FHE/MPC transciphering and lightweight symmetric cryptographic families:

- **YuX-8 (`Yu2X-8`)** (Liu, Li, Chen, Jiao, Luo, Wang, *IEEE Transactions on Information Theory*, 2024; `YuXenc/Yux_FHE_HElib`) — 128-bit FHE-friendly block cipher over `GF(2^8)`
- **Chaghri** (Ashur, Mahzoun, Toprakhisar, *ACM CCS 2022* / IACR ePrint 2022/592; `KULeuven-COSIC/Chaghri`) — 189-bit BGV-friendly block cipher over `(GF(2^63))^3`
- **Alzette & SPARKLE** (Beierle, Biryukov, Cardoso dos Santos, Großschädl, Perrin, Udovenko, Velichkov, Wang, *CRYPTO 2020*; `cryptolu/sparkle`) — 64-bit ARX-box and NIST LWC Finalist permutation family
- **BAKSHEESH** (Baksi, Breier, Chattopadhyay, Gerlich, Guilley, Gupta, Isobe, Jati, Jedlička, Kim, Liu, Martinásek, Sakamoto, Seo, Shiba, Shrivastwa, *IACR ePrint 2023/750*; `shb115/MIFA`) — 128-bit 35-round lightweight block cipher
- **Agrasta & Dasta-5** (Dobraunig et al., *CRYPTO 2018*; Hebborn & Leander, *IACR ToSC 2020(3)*; `IAIK/hybrid-HE-framework`) — binary `chi`-based FHE transciphering ciphers

Across all **29 circuits**, **15** zero-preserving (`f(0) = 0`) circuits are strictly in the pure `{AND, XOR}` (or `{XOR}`) basis (`0 NOT`, `0 XNOR`), while **14** affine-constant circuits (`f(0) != 0`) are in the zero-`NOT` `{AND, XOR, XNOR}` (or `{XOR, XNOR}`) basis (`0 NOT`).

Every circuit is independently verified by [`verify_fhe_lwc_circuits.py`](verify_fhe_lwc_circuits.py) (zero external dependencies, Python stdlib only): exhaustive truth-table verification of `yux8_gf256_mul` (`65,536/65,536`), `chaghri_gf128_mul` (`16,384/16,384`), `baksheesh_sbox` (`16/16`), and `baksheesh_invsbox` (`16/16`); `256` random test vectors on every multi-word primitive and full round/cipher; **end-to-end execution of five primary-source KAT suites directly through the `.slp` circuits** (YuX-8 12-round encryption/decryption, Chaghri 16-step iteration + rank-63 bijectivity check, SPARKLE-256/384/512 permutations, BAKSHEESH 8/8 official 35-round KATs, and AGRASTA-128 official IAIK KAT); and a fail-closed last-gate mutation control on all `29/29` circuits.

---

## Headline Summary

| Cipher Family | Venue / Primary Reference | Core Algebraic Structure | Verified Headline `.slp` Metrics (`AND`, `AD`, Basis) | Verification Coverage |
|---|---|---|---|---|
| **YuX-8 (`Yu2X-8`)** | IEEE Trans. Inf. Theory 2024 (`YuXenc/Yux_FHE_HElib`) | `GF(2^2)[t]` CRT over `P^1(GF(2^2)) U {t^2+t+w}` achieving `mu_2(8) = 24` (50% fewer ANDs than NIST `gf256-84310-mult.slp` [48A]), shared operand pre-transforms, 4-cycle circulant linear factoring | `gf256_mul`: **24A / AD=1**; `dec_sbox`: **96A / AD=2**; `dec_linear`: **0A / 432 XOR**; `dec_round`: **384A / AD=2** | **Exhaustive `65,536/65,536`** on `gf256_mul`; 12-round enc+dec round-trip on `test-blockcipher.cpp` vectors |
| **Chaghri (`GF(2^63)`)** | ACM CCS 2022 / ePrint 2022/592 (`KULeuven-COSIC/Chaghri`) | Tower `GF(2^63) ~= GF(2^7)[u]/(P_9(u))` with 17-point `P^1(GF(2^7))` Lagrange interpolation x 22-AND `GF(2^7)` CRT kernel (`17 * 22 = 374 AND`, `AD=1`); fused post-AND `B + MDS` linear composition | `gf128_mul`: **22A / AD=1**; `gf63_mul`, `g_x33`, `g_x2p32p1`: **374A / AD=1**; fused 189-bit `step_x33`: **1122A / AD=1** | **Exhaustive `16,384/16,384`** on `gf128_mul`; 16-step `GF(2^63)` iteration + rank-63 bijective `B(x)` check |
| **Alzette & SPARKLE** | CRYPTO 2020 (`cryptolu/sparkle`) | `ceil(log2(L+1))` carry-lookahead hitting exact `AD = log2(32) = 5` per 32-bit adder + arrival-aware cross-round scheduling (`AD = 20` vs `4*6 = 24`); Peralta 1-AND FA chain (`124A / AD=80`) | `add32`: **31A / AD=31** (`minand`) & **184A / AD=5** (`minad`); `alzette`: **124A / AD=80** (`minand`) & **689A / AD=20** (`minad`); `sparkle256_linear`: **0A / 352 XOR** | Full **SPARKLE-256 (7/10)**, **SPARKLE-384 (7/11)**, **SPARKLE-512 (8/12)** end-to-end + `sparkle_inv` round-trip |
| **BAKSHEESH** | IACR ePrint 2023/750 (`shb115/MIFA`) | Quadratic 4-bit S-box with linear structure `x_3` + explicit 3-product quadratic factorization of `S^-1`; round constants folded into key-addition XNORs (`0 NOT`) | `sbox`: **3A / AD=1** (`13g`); `invsbox`: **3A / AD=1** (`12g`); `round`: **96A / AD=1**; full 35-round `full35`: **3360A / AD=35** | **Exhaustive `16/16`** on `S`, `S^-1`; **8/8 official KATs** directly through `baksheesh_full35.slp` and `35x baksheesh_round.slp` |
| **Agrasta & Dasta-5** | CRYPTO 2018 / IACR ToSC 2020(3) (`IAIK/hybrid-HE-framework`) | Direct zero-`NOT` pure-`{AND, XOR}` transcription `chi(x)_i = x_i ^ x_{i+2} ^ (x_{i+1} & x_{i+2})` (`n AND, 2n XOR, GD=2, AD=1`) | `agrasta_chi129`: **129A / AD=1 / GD=2**; `dasta5_chi525`: **525A / AD=1 / GD=2** (pure `{AND, XOR}`) | **Official IAIK `AGRASTA-128` KAT** (`bf5f034c...00`) through `agrasta_chi129.slp`; 256 random on both |

---

## Prior-Art Comparison & Attribution

1. **Finite-Field Bilinear Multiplication (`GF(2^8)`, `GF(2^7)`, `GF(2^63)`):**
   - Murat Cenk and Ferruh Özbudak, *"On multiplication in finite fields"*, *Journal of Complexity* 26(2):172–186 (2010), Table 1 establishes the bilinear complexity bounds `mu_2(7) <= 22` and `mu_2(8) <= 24`. Our explicit pure-`{AND, XOR}` circuits `chaghri_gf128_mul.slp` (**22 AND, AD = 1**) and `yux8_gf256_mul.slp` (**24 AND, AD = 1**) explicitly realize these bounds over the exact cipher polynomials `x^7 + x + 1` and `x^8 + x^4 + x^3 + x + 1`.
   - Compared to the published NIST Circuit Complexity Project multiplier [`usnistgov/Circuits/data/slp/gf/gf256-84310-mult.slp`](https://github.com/usnistgov/Circuits/blob/master/data/slp/gf/gf256-84310-mult.slp) (**48 AND, 69 XOR, 117 total, GD = 6, AD = 1**), `yux8_gf256_mul.slp` (**24 AND, 115 XOR, 139 total, GD = 11, AD = 1**) cuts the AND-gate count in half (50% reduction) at the same `AD = 1`.
   - For `GF(2^63)` (`X^63 + X + 1`), schoolbook polynomial multiplication requires `63^2 = 3969` AND gates. Composing the degree-9 tower `GF(2^63) ~= GF(2^7)[u]/(P_9(u))` with 17-point Lagrange interpolation over `P^1(GF(2^7))` and the 22-AND `GF(2^7)` CRT multiplier yields **374 AND gates at `AD = 1`** (`10.6x` fewer ANDs than schoolbook), and **1122 AND gates at `AD = 1`** for the entire fused 189-bit Chaghri step.
   - **Chaghri Reference Discrepancy Note (`simpleCHAGHRI.cpp` vs `chaghri.cpp`):** In `KULeuven-COSIC/Chaghri`, `simpleCHAGHRI.cpp` evaluates `G(x) = x^(2^5 + 1) = x^33` and `B(x) = c_1 x^8 + c_2 x^2 + c_3 x + c_4`, whereas `chaghri.cpp` calls HElib's `frobeniusAutomorph(k)` with `k in {32, 8, 2}` (which raises to `2^32, 2^8, 2^2`). Exact `F_2`-rank analysis shows `c_1 x^8 + c_2 x^2 + c_3 x` has full rank **63** (bijective), whereas `c_1 x^(2^8) + c_2 x^(2^2) + c_3 x` has rank **62** (singular). Both `chaghri_g_x33` (`x^33`) and `chaghri_g_x2p32p1` (`x^(2^32+1)`) are provided at **374 AND, `AD = 1`**, alongside the rank-63 bijective `chaghri_affine_b` and fused `chaghri_step_x33`.
2. **32-Bit Modular Addition & Alzette (`CRYPTO 2020`):**
   - For low-AND ripple-carry synthesis in this release, Boyar & Peralta (*ECCC 2005* / *Theor. Comput. Sci. 2008*) 1-AND full adders yield `31 AND` for 32-bit addition (`add32_minand`) and `4 * 31 = 124 AND` for 4-round 64-bit Alzette (`alzette_generic_minand`, `alzette_c0_minand`). Because the rotation offsets `(31, 24), (17, 17), (0, 31), (24, 16)` feed low-order sum bits from round `r` into earlier positions of round `r + 1`, the four ripple-carry chains overlap to total **`AD = 80`** (rather than `4 * 31 = 124`).
   - For low-AND-depth carry-lookahead synthesis in this release, because propagate bits `p_i = a_i ^ b_i` have `AD = 0` while generate bits `g_i = a_i & b_i` have `AD = 1`, the prefix carry `G[0..L-1]` achieves AND-depth `ceil(log2(L + 1))` (`5` for `L = 31`, matching the algebraic-degree lower bound `log2(32) = 5` of 32-bit addition, one multiplicative level below uniform `1 + ceil(log2(31)) = 6` Kogge–Stone/Sklansky). Applying arrival-time-aware cross-round carry-lookahead across all four rounds yields **`AD = 20`** (`689 AND`) for full 64-bit Alzette (four multiplicative levels below `4 * 6 = 24`).
3. **BAKSHEESH 4-Bit S-Box & Full 35-Round Cipher:**
   - Exact multiplicative complexity and low-latency masking bounds for all 4-bit S-box affine classes are established prior art: Ko Stoffelen, *"Optimizing S-Box Implementations for Several Criteria Using SAT Solvers"* (FSE 2016, `https://eprint.iacr.org/2016/198`), and Begül Bilgin, Lauren De Meyer, Sébastien Duval, Itamar Levi, François-Xavier Standaert, *"Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking"* (*IACR ToSC* 2020(1):144–184). BAKSHEESH's S-box was explicitly chosen by Baksi et al. (ePrint 2023/750) to have algebraic degree 2 and a non-trivial linear structure (`x_3` linear in all four output bits), achieving `3 AND` at `AD = 1`. We additionally provide an explicit 3-product quadratic factorization of its inverse `baksheesh_invsbox` (`3 AND, AD = 1, 12` gates total):
     - `m_1 = (x_0 ^ x_3) & (x_1 ^ x_2)`, `m_2 = (x_0 ^ x_2) & (x_1 ^ x_2)`, `m_3 = (x_0 ^ x_2) & (x_2 ^ x_3)`
     - `y_0 = 1 ^ x_2 ^ x_3 ^ m_1`, `y_1 = x_0 ^ x_1 ^ x_2 ^ x_3 ^ m_3`, `y_2 = x_0 ^ x_3 ^ m_2`, `y_3 = x_0 ^ x_1 ^ x_2`
   - Composing 35 rounds with round constants folded into key-addition XNORs produces a single zero-`NOT` 35-round 128-bit encryption circuit `baksheesh_full35.slp` (**3360 AND, `AD = 35`**) verified on all 8/8 official test vectors.
4. **Agrasta & Dasta-5 `chi` Layers (Direct Transcription):**
   - The zero-`NOT` pure-`{AND, XOR}` identity `chi(x)_i = x_i ^ x_{i+2} ^ (x_{i+1} & x_{i+2})` (`n AND, 2n XOR, GD = 2, AD = 1`) is already used directly in `IAIK/hybrid-HE-framework` (`agrasta_plain.cpp`, `dasta_5_plain.cpp`). Our `agrasta_chi129.slp` and `dasta5_chi525.slp` are direct, machine-verified `.slp` transcriptions of this identity rather than an AND-count or depth improvement over the cipher papers.

---

## Complete Verified Circuit Tables (`circuits/index.json`)

Every number in the tables below is generated programmatically from [`circuits/index.json`](circuits/index.json) and independently checked against every `.slp` file header by [`verify_fhe_lwc_circuits.py`](verify_fhe_lwc_circuits.py). All 29 circuits have `NOT = 0` and `dead = 0`.

### 1. YuX-8 (`Yu2X-8`, 9 circuits)

| Circuit | In | Out | AND | XOR | XNOR | Total | GD | AD | Basis | Verification & Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `yux8_gf256_mul` | `16` | `8` | **24** | `115` | `0` | `139` | `11` | **1** | `{AND, XOR}` | Exhaustive `65,536/65,536`; matches `mu_2(8) = 24` (50% fewer ANDs than NIST `gf256-84310-mult.slp` [48A]) |
| `yux8_enc_sbox_fi` | `32` | `32` | **24** | `126` | `5` | `155` | `11` | **1** | `{AND, XOR, XNOR}` | Single 32-bit `encSboxFi` Generalized Feistel step (`RC = 0xCD` folded into XNOR) |
| `yux8_dec_sbox_fi` | `32` | `32` | **24** | `126` | `5` | `155` | `11` | **1** | `{AND, XOR, XNOR}` | Single 32-bit `decSboxFi` Generalized Feistel step (`RC = 0xCD` folded into XNOR) |
| `yux8_enc_sbox` | `32` | `32` | **96** | `402` | `20` | `518` | `44` | **4** | `{AND, XOR, XNOR}` | 4-step 32-bit `encSbox` with shared operand pre-transforms |
| `yux8_dec_sbox` | `32` | `32` | **96** | `402` | `20` | `518` | `25` | **2** | `{AND, XOR, XNOR}` | 4-step 32-bit `decSbox` (`u_1, u_2` at `AD=1`; `u_3, u_4` at `AD=2`) |
| `yux8_enc_linear` | `128` | `128` | **0** | `576` | `0` | `576` | `5` | **0** | `{XOR}` | 128-bit `encLinearLayer` circulant diffusion (`0 AND`) |
| `yux8_dec_linear` | `128` | `128` | **0** | `432` | `0` | `432` | `4` | **0** | `{XOR}` | 128-bit `decLinearLayer` circulant diffusion (`432 XOR` vs `768` direct bit-XORs) |
| `yux8_enc_round` | `128` | `128` | **384** | `2184` | `80` | `2648` | `49` | **4** | `{AND, XOR, XNOR}` | Full 128-bit encryption round (`4x encSbox + encLinearLayer`) |
| `yux8_dec_round` | `128` | `128` | **384** | `2040` | `80` | `2504` | `29` | **2** | `{AND, XOR, XNOR}` | Full 128-bit decryption round (`4x decSbox + decLinearLayer`, `AD=2`) |

### 2. Chaghri (`GF(2^63)`, 7 circuits)

| Circuit | In | Out | AND | XOR | XNOR | Total | GD | AD | Basis | Verification & Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `chaghri_gf128_mul` | `14` | `7` | **22** | `103` | `0` | `125` | `9` | **1** | `{AND, XOR}` | Exhaustive `16,384/16,384`; `GF(2^7)` `[x^7+x+1]` subfield kernel matching `mu_2(7) = 22` |
| `chaghri_gf63_mul` | `126` | `63` | **374** | `7323` | `0` | `7697` | `32` | **1** | `{AND, XOR}` | General `GF(2^63)` `[X^63+X+1]` mult via 17-point `P^1(GF(2^7))` Lagrange (`10.6x` below `63^2 = 3969`) |
| `chaghri_g_x33` | `63` | `63` | **374** | `7375` | `0` | `7749` | `32` | **1** | `{AND, XOR}` | Chaghri power map `G(x) = x^(2^5+1) = x^33` (`simpleCHAGHRI.cpp`) |
| `chaghri_g_x2p32p1` | `63` | `63` | **374** | `7380` | `0` | `7754` | `33` | **1** | `{AND, XOR}` | Chaghri power map `G(x) = x^(2^32+1)` (`chaghri.cpp` / CCS 2022 notation) |
| `chaghri_affine_b` | `63` | `63` | **0** | `836` | `25` | `861` | `8` | **0** | `{XOR, XNOR}` | Bijective rank-63 affine layer `B(x) = c_1 x^8 + c_2 x^2 + c_3 x + c_4` (`0 AND`) |
| `chaghri_mds3x3` | `189` | `189` | **0** | `1125` | `0` | `1125` | `5` | **0** | `{XOR}` | 189-bit `3x3` MDS matrix over `GF(2^63)` (`0 AND`) |
| `chaghri_step_x33` | `189` | `189` | **1122** | `23231` | `94` | `24447` | `36` | **1** | `{AND, XOR, XNOR}` | Fused 189-bit step (`3x x^33 + B + 3x3 MDS`, single post-AND linear composition) |

### 3. Alzette & SPARKLE (7 circuits)

| Circuit | In | Out | AND | XOR | XNOR | Total | GD | AD | Basis | Verification & Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `add32_minand` | `64` | `32` | **31** | `123` | `0` | `154` | `92` | **31** | `{AND, XOR}` | 32-bit adder: 1 HA + 30 Peralta 1-AND FAs + 0-AND MSB sum (`31 AND`) |
| `add32_minad` | `64` | `32` | **184** | `142` | `0` | `326` | `14` | **5** | `{AND, XOR}` | 32-bit adder: `ceil(log2(L+1))` carry-lookahead hitting exact `AD = log2(32) = 5` |
| `alzette_generic_minand` | `96` | `64` | **124** | `748` | `0` | `872` | `249` | **80** | `{AND, XOR}` | Generic 64-bit Alzette (`x, y, rc` inputs); cross-round overlap gives `AD = 80 < 124` |
| `alzette_generic_minad` | `96` | `64` | **689** | `814` | `0` | `1503` | `56` | **20** | `{AND, XOR}` | Generic 64-bit Alzette; arrival-aware carry-lookahead hits exact `AD = 4 * 5 = 20` |
| `alzette_c0_minand` | `64` | `64` | **124** | `492` | `128` | `744` | `249` | **80** | `{AND, XOR, XNOR}` | Fixed `c_0 = 0xB7E15162` Alzette (`rc` folded into XNOR, `124 AND`, `AD = 80`) |
| `alzette_c0_minad` | `64` | `64` | **689** | `558` | `128` | `1375` | `55` | **20** | `{AND, XOR, XNOR}` | Fixed `c_0 = 0xB7E15162` Alzette (`rc` folded into XNOR, `AD = 20`) |
| `sparkle256_linear` | `256` | `256` | **0** | `352` | `0` | `352` | `3` | **0** | `{XOR}` | 256-bit SPARKLE-256 Feistel linear layer `M_4` (`0 AND`, `GD = 3`) |

### 4. BAKSHEESH (4 circuits)

| Circuit | In | Out | AND | XOR | XNOR | Total | GD | AD | Basis | Verification & Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `baksheesh_sbox` | `4` | `4` | **3** | `8` | `2` | `13` | `3` | **1** | `{AND, XOR, XNOR}` | Exhaustive `16/16`; quadratic 4-bit S-box with linear structure `x_3` (`3 AND, AD=1`) |
| `baksheesh_invsbox` | `4` | `4` | **3** | `8` | `1` | `12` | `3` | **1** | `{AND, XOR, XNOR}` | Exhaustive `16/16`; explicit 3-product quadratic factorization (`3 AND, AD=1`) |
| `baksheesh_round` | `128` | `128` | **96** | `256` | `64` | `416` | `3` | **1** | `{AND, XOR, XNOR}` | 128-bit round core (`32x S-box + 128-bit P-layer`, `96 AND, AD=1`) |
| `baksheesh_full35` | `256` | `128` | **3360** | `13467` | `2341` | `19168` | `141` | **35** | `{AND, XOR, XNOR}` | Full 35-round 128-bit encryption (`256-in P||MK -> 128-out C`); **8/8 official KATs** |

### 5. Agrasta & Dasta-5 (2 circuits)

| Circuit | In | Out | AND | XOR | XNOR | Total | GD | AD | Basis | Verification & Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `agrasta_chi129` | `129` | `129` | **129** | `258` | `0` | `387` | `2` | **1** | `{AND, XOR}` | Direct zero-`NOT` transcription of Agrasta `chi_129` (`n AND, 2n XOR`); official IAIK KAT |
| `dasta5_chi525` | `525` | `525` | **525** | `1050` | `0` | `1575` | `2` | **1** | `{AND, XOR}` | Direct zero-`NOT` transcription of Dasta-5 `chi_525` (`n AND, 2n XOR`) |

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (completes in ~1 second):

```bash
sha256sum -c SHA256SUMS
python3 verify_fhe_lwc_circuits.py
```

The verifier independently checks:
1. Basis compliance (`<= {AND, XOR, XNOR}`, `0 NOT`, `0` dead gates) and exact metric agreement with every `.slp` header and `circuits/index.json` across all `29/29` circuits.
2. Exhaustive truth-table equivalence on `yux8_gf256_mul` (`65,536/65,536`), `chaghri_gf128_mul` (`16,384/16,384`), `baksheesh_sbox` (`16/16`), and `baksheesh_invsbox` (`16/16`).
3. `256` random test vectors on every multi-word primitive and full round/cipher.
4. End-to-end execution of all five primary-source KAT suites directly through the `.slp` circuits (`YuX-8`, `Chaghri`, `SPARKLE-256/384/512`, `BAKSHEESH 8/8`, `AGRASTA-128`).
5. Fail-closed last-gate mutation control on all `29/29` circuits.

## References

1. F. Liu, Y. Li, H. Chen, L. Jiao, M. Luo, M. Wang, *"YuX: Finite Field Multiplication Based Block Ciphers for Efficient FHE Evaluation"*, IEEE Transactions on Information Theory (2024); code: `https://github.com/YuXenc/Yux_FHE_HElib`.
2. M. Cenk, F. Özbudak, *"On multiplication in finite fields"*, Journal of Complexity 26(2):172–186 (2010).
3. NIST Circuit Complexity Project, `https://github.com/usnistgov/Circuits` (`data/slp/gf/gf256-84310-mult.slp`).
4. T. Ashur, M. Mahzoun, D. Toprakhisar, *"Chaghri – An FHE-friendly Block Cipher"*, ACM CCS 2022 / IACR ePrint 2022/592; code: `https://github.com/KULeuven-COSIC/Chaghri`.
5. C. Beierle, A. Biryukov, L. Cardoso dos Santos, J. Großschädl, L. Perrin, A. Udovenko, V. Velichkov, Q. Wang, *"Alzette: a 64-bit ARX-box (feat. CRAX and TRAX)"*, CRYPTO 2020 (LNCS 12172, pp. 419–448; IACR ePrint 2019/1378); code: `https://github.com/cryptolu/sparkle`.
6. A. Baksi, J. Breier, A. Chattopadhyay, T. Gerlich, S. Guilley, N. Gupta, T. Isobe, A. Jati, P. Jedlička, H. Kim, F. Liu, Z. Martinásek, K. Sakamoto, H. Seo, R. Shiba, R. R. Shrivastwa, *"BAKSHEESH: Similar Yet Different From GIFT"*, IACR ePrint 2023/750; reference code & KATs: `https://github.com/shb115/MIFA`.
7. K. Stoffelen, *"Optimizing S-Box Implementations for Several Criteria Using SAT Solvers"*, FSE 2016 (IACR ePrint 2016/198).
8. B. Bilgin, L. De Meyer, S. Duval, I. Levi, F.-X. Standaert, *"Low AND Depth and Efficient Inverses: a Guide on S-boxes for Low-latency Masking"*, IACR ToSC 2020(1):144–184.
9. C. Dobraunig, M. Eichlseder, L. Grassi, V. Lallemand, G. Leander, E. List, F. Mendel, C. Rechberger, *"Rasta: A Cipher with Low ANDdepth and Few ANDs per Bit"*, CRYPTO 2018 (IACR ePrint 2018/181); Agrasta/Dasta reference & KATs: `https://github.com/IAIK/hybrid-HE-framework`.
10. P. Hebborn, G. Leander, *"Dasta – Alternative Linear Layer for Rasta"*, IACR ToSC 2020(3):46–86.
11. J. Boyar, R. Peralta, *"Tight Bounds for the Multiplicative Complexity of Symmetric Functions"*, Theoretical Computer Science 396(1–3):223–246 (2008).

## License

MIT License — see [`LICENSE`](LICENSE).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T03:43:48Z`
- **Strongest Prior Published Record Checked:** For GF(2^8) multiplication over x^8+x^4+x^3+x+1 the strongest directly comparable published gate-level artifact is the NIST Circuit Complexity Project netlist usnistgov/Circuits/data/slp/gf/gf256-84310-mult.slp, which I fetched and whose own header states exactly "117 gates, 48 AND, 69 XOR" with "Depth(Gate): 6; Depth(AND): 1". This artifact's yux8_gf256_mul.slp achieves 24 AND / 115 XOR / 139 total at the same AD=1 — a strict 2x reduction in AND count at equal AND-depth. The only other public classical AND/XOR GF(2^8) multiplier found (Swapnil-jain/gf2m-circuits issue #3) is 36 AND / 75 XOR at depth 6, also strictly worse in AND count. The underlying bilinear bounds mu_2(8) <= 24 and mu_2(7) <= 22 are established prior art (Cenk & Ozbudak, J. Complexity 26(2):172-186, 2010; Barbulescu-Detrey-Estibals-Zimmermann), and README correctly presents its circuits as explicit realizations of those bounds rather than as new bounds. For Chaghri GF(2^63), YuX-8, Alzette/SPARKLE and BAKSHEESH, no published gate-level Boolean netlist or exact AND/AND-depth metric exists at all — Chaghri is costed only in field operations (16 multiplications / 48 Frobenius / 32 rotations, depth 32), and Alzette/BAKSHEESH are published only as algorithmic specifications. The 31-AND 32-bit adder is optimal and correctly attributed to Boyar & Peralta; the AD=5 carry-lookahead adder matches the algebraic-degree lower bound ceil(log2(deg c_31 = 32)) = 5, so it is provably depth-optimal. The Agrasta/Dasta-5 chi layers are explicitly and honestly disclaimed as direct transcriptions of the IAIK/hybrid-HE-framework identity, not improvements.
- **Live External Sources Checked:**
  - https://raw.githubusercontent.com/usnistgov/Circuits/master/data/slp/gf/gf256-84310-mult.slp — NIST Circuit Complexity Project GF(2^8) multiplier; fetched and its own header verified verbatim: '117 gates, 48 AND, 69 XOR' and 'Depth(Gate): 6; Depth(AND): 1'. Confirms the README baseline row exactly.
  - https://github.com/Swapnil-jain/gf2m-circuits/issues/3 — public community GF(2^8) mod-0x11B multiplier benchmark repo: 111 gates / 36 AND / 75 XOR at depth 6. Worse than this artifact's 24 AND at AD=1.
  - https://eprint.iacr.org/2023/750 — BAKSHEESH design paper (ePrint 2023/750). PDF returned HTTP 403, but the S-box (306DB58ECF924A71), GIFT-128 bit permutation, 35-round structure, full-128-bit AddRoundKey and 6-bit round constants were cross-confirmed through three independent secondary sources.
  - https://eprint.iacr.org/2024/1926.pdf — Zeng, 'Cryptanalysis of BAKSHEESH Block Cipher': confirms 35 rounds, 128-bit block/key, 32 parallel 4x4 S-boxes, and the round-constant sequence beginning 2,33,16,9,36,19.
  - https://github.com/1054reddy/Baksheesh_Linked-Fault-Analysis — third-party BAKSHEESH reference implementation and Table-14 KATs; supplied the key schedule (ror128 by 1), tap positions [8,13,19,35,67,106] and 8 test vectors that my own from-spec reference reproduces 8/8.
  - https://dl.acm.org/doi/pdf/10.1145/3548606.3559364 and https://www.esat.kuleuven.be/cosic/blog/acm-ccs-2022-chaghri/ — Chaghri (CCS 2022): costs are given only in GF(2^63) field operations (16 multiplications, 48 Frobenius automorphisms, 32 rotations, depth 32). No gate-level AND/XOR circuit or AND count is published.
  - https://eprint.iacr.org/2022/991.pdf — Bariant et al., 'Coefficient Grouping: Breaking Chaghri and More': cryptanalysis only, no Boolean circuit or gate metrics.
  - https://eprint.iacr.org/2025/093.pdf — 'A Survey on Transciphering and Symmetric Ciphers for Homomorphic Encryption' (2025): lists Chaghri among HE-friendly ciphers but gives no AND-gate figure for it.
<!-- VERIFYHASH_PRIOR_ART_END -->
