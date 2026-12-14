# Low-AND & Low-Depth Zero-NOT Boolean Circuits for NSA ARADI, GOST Magma, Chaskey-8/12, QARMAv2-64/128, ForkSkinny-128-256 & LED-64/128

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25197131.svg)](https://doi.org/10.5281/zenodo.25197131)

This release provides **16** explicit, independently verified, full-round Boolean straight-line programs (SLPs) over the pure zero-NOT basis `{AND, XOR, XNOR}` (`0 NOT` gates, `0` dead gates) for six international-standard, NSA-2024, ToSC-2023, NIST-LWC, and lightweight block ciphers and permutations:

1. **NSA ARADI** (`128`-bit block, `256`-bit key, `16` rounds; IACR ePrint 2024/1240) [1]
2. **GOST Magma** (`64`-bit block, `256`-bit key, `32` rounds; RFC 8891 / GOST R 34.12-2015 / ISO/IEC 18033-3) [2]
3. **Chaskey-8 & Chaskey-12** (`128`-bit ARX permutation, `8` and `12` rounds; SAC 2014 / ISO/IEC 29192-6 / ePrint 2015/1182) [3, 4]
4. **QARMAv2-64 & QARMAv2-128** (`r = 9`, `2`-block tweak; IACR ToSC 2023 / ePrint 2023/929) [5]
5. **ForkSkinny-128-256** (`21 + 27 + 27 = 75` rounds, dual `256`-bit output `C0 || C1`; ASIACRYPT 2019 / NIST LWC ForkAE) [6]
6. **LED-64 & LED-128** (`64`-bit block, `64`/`128`-bit key, `32`/`48` rounds; CHES 2011 / ePrint 2012/600) [7]

A live audit on `2026-12-14` confirmed that full-cipher Boolean SLPs for all six primitives are absent from NIST `usnistgov/Circuits` (`master`, `756` files, which contains only `16x16` linear-layer maps for QARMAv1 and SKINNY) [8], the Bristol Fashion `MPC-Circuits` repository (`nigelsmart.github.io/MPC-Circuits/`) [9], and `jeckside/crypto-circuit-records` (`main`, `1,055` files) [10].

---

## Complete Circuit Summary (16 Explicit Zero-NOT Circuits)

All metrics below are computed programmatically from `circuits/index.json` and independently verified by `verify_ciphers.py`. Every circuit uses `0 NOT` gates and `0` dead gates.

| Circuit File | Family | Profile | I/O Bits | AND | AD | Total Gates | XOR | XNOR | NOT | GD |
| :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `aradi_128_256_min_ad_a2048_ad32_g14592_gd129.slp` | NSA ARADI | `min_ad_min_and` | 384 -> 128 | **2,048** | **32** | 14,592 | 12,479 | 65 | 0 | 129 |
| `aradi_128_256_min_gate_a2048_ad48_g14080_gd145.slp` | NSA ARADI | `min_gate_min_and` | 384 -> 128 | **2,048** | **48** | 14,080 | 11,967 | 65 | 0 | 145 |
| `magma_min_and_a2272_ad839_g11392_gd2548.slp` | GOST Magma | `min_and` | 320 -> 64 | **2,272** | **839** | 11,392 | 8,448 | 672 | 0 | 2548 |
| `magma_low_ad_a11979_ad214_g24322_gd534.slp` | GOST Magma | `low_ad` | 320 -> 64 | **11,979** | **214** | 24,322 | 11,671 | 672 | 0 | 534 |
| `chaskey8_min_and_a992_ad222_g5952_gd688.slp` | Chaskey | `min_and` | 128 -> 128 | **992** | **222** | 5,952 | 4,960 | 0 | 0 | 688 |
| `chaskey8_low_ad_a8055_ad74_g14992_gd154.slp` | Chaskey | `low_ad` | 128 -> 128 | **8,055** | **74** | 14,992 | 6,937 | 0 | 0 | 154 |
| `chaskey12_min_and_a1488_ad328_g8928_gd1020.slp` | Chaskey | `min_and` | 128 -> 128 | **1,488** | **328** | 8,928 | 7,440 | 0 | 0 | 1020 |
| `chaskey12_low_ad_a11863_ad110_g22176_gd230.slp` | Chaskey | `low_ad` | 128 -> 128 | **11,863** | **110** | 22,176 | 10,313 | 0 | 0 | 230 |
| `qarmav2_64_r9_min_and_a1600_ad60_g10628_gd200.slp` | QARMAv2 | `min_and` | 320 -> 64 | **1,600** | **60** | 10,628 | 7,686 | 1,342 | 0 | 200 |
| `qarmav2_64_r9_min_ad_a1920_ad40_g10948_gd170.slp` | QARMAv2 | `min_ad` | 320 -> 64 | **1,920** | **40** | 10,948 | 7,366 | 1,662 | 0 | 170 |
| `qarmav2_128_r9_min_and_a3200_ad60_g21252_gd200.slp` | QARMAv2 | `min_and` | 640 -> 128 | **3,200** | **60** | 21,252 | 15,317 | 2,735 | 0 | 200 |
| `qarmav2_128_r9_min_ad_a3840_ad40_g21892_gd170.slp` | QARMAv2 | `min_ad` | 640 -> 128 | **3,840** | **40** | 21,892 | 14,677 | 3,375 | 0 | 170 |
| `forkskinny128_256_min_and_a9566_ad145_g52072_gd529.slp` | ForkSkinny | `min_and` | 384 -> 256 | **9,566** | **145** | 52,072 | 34,747 | 7,759 | 0 | 529 |
| `forkskinny128_256_min_ad_a17853_ad98_g58186_gd480.slp` | ForkSkinny | `min_ad` | 384 -> 256 | **17,853** | **98** | 58,186 | 32,862 | 7,471 | 0 | 480 |
| `led64_min_and_min_ad_a2048_ad64_g15838_gd329.slp` | LED | `min_and_min_ad` | 128 -> 64 | **2,048** | **64** | 15,838 | 11,892 | 1,898 | 0 | 329 |
| `led128_min_and_min_ad_a3072_ad96_g23698_gd493.slp` | LED | `min_and_min_ad` | 192 -> 64 | **3,072** | **96** | 23,698 | 17,816 | 2,810 | 0 | 493 |

---

## Intrinsic Algebraic Properties & Exact Component Bounds

### 1. NSA ARADI (16 Rounds, 128-bit Block, 256-bit Key)
- **Idempotence Identity on the 4-bit Toffoli S-Box:** In the specification [1], the 4-bit S-box applies four sequential Toffoli gates (`y2 = x2 ^ (x1 & x3)`, `y0 = x0 ^ (x1 & y2)`, `y1 = x1 ^ (x3 & y0)`, `y3 = x3 ^ (y0 & y2)`), giving `4 AND`, `4 XOR` (`8` gates), `AD = 3`, `GD = 6`. Using $\mathbb{F}_2$ idempotence ($x_1^2 = x_1$), $x_1 \land y_2 = x_1 \land (x_2 \oplus x_1 x_3) = x_1 \land (x_2 \oplus x_3)$, which breaks the serial dependency between the first two AND gates. The resulting S-box uses `4 AND`, `5 XOR` (`9` gates), **`AD = 2`**, `GD = 5` — simultaneously matching the exact algebraic degree-3 lower bound `AD >= 2` and multiplicative complexity `MC = 4`.
- **Full 16-Round Tradeoff:** `aradi_128_256_min_ad` achieves **`2,048` AND** at **`AD = 32`** and `GD = 129` (`14,592` gates), reducing AND-depth by `33.3%` relative to the sequential 4-Toffoli form `aradi_128_256_min_gate` (`2,048` AND, `AD = 48`, `14,080` gates). The entire 256-bit key schedule is `0`-AND linear.

### 2. GOST Magma (RFC 8891 / ISO/IEC 18033-3, 32 Rounds)
- **Exact Multiplicative Complexity of All Eight S-Boxes ($\pi_0, \dots, \pi_7$):** Each of the eight RFC 8891 `id-tc26-gost-28147-param-Z` 4-bit S-boxes has `4`-dimensional nonlinear span $W = \mathrm{span}(y_0, y_1, y_2, y_3)/\mathrm{Aff}$, cubic rank `3`, and a unique degree-`2` component in $W$. By the basis-recovery property of 4-AND circuits ($W$ would equal $\mathrm{span}(m_1, m_2, m_3, m_4)/\mathrm{Aff}$), exhaustive verification over all basis extensions proves $\mathrm{MC}(\pi_i) \ge 5$ for every $i \in \{0, \dots, 7\}$ (consistent with general 4-bit S-box MC theory [11, 12, 13]). Every $\pi_i$ in this release is realized explicitly at **`5 AND`, `AD = 2`**, `GD = 6`, `0 NOT` (`20`–`23` total gates).
- **Full 32-Round Tradeoff:** Combining exact `31`-AND 32-bit ripple-carry adders with the `5`-AND S-boxes yields `magma_min_and` with **`2,272` AND** (`32 * (31 + 40)`) and `11,392` gates (`AD = 839`). Using low-depth 32-bit carry-prefix adders yields `magma_low_ad` with **`AD = 214`** and `GD = 534` (a `3.92x` AND-depth reduction and `4.77x` gate-depth reduction).

### 3. Chaskey-8 & Chaskey-12 (SAC 2014 / ISO/IEC 29192-6)
- Each Chaskey round evaluates four 32-bit modular additions arranged in two parallel stages (`v0 += v1 || v2 += v3`, followed by `v0 += v3 || v2 += v1`) interleaved with bit rotations and XORs (`0` constants, `0 XNOR`, `0 NOT`).
- **Min-AND Circuits:** Using exact `31`-AND 32-bit adders gives `992` AND (`5,952` gates, `AD = 222`) for Chaskey-8 and `1,488` AND (`8,928` gates, `AD = 328`) for Chaskey-12.
- **Low-AD Carry-Prefix Circuits:** Exploiting the skewed per-bit arrival profile induced by the `(5, 8, 13, 7, 16)`-bit rotations, `chaskey8_low_ad` achieves **`AD = 74`** (`GD = 154`, `22` levels below uniform depth-`6` prefix trees) and `chaskey12_low_ad` achieves **`AD = 110`** (`GD = 230`, `34` levels below uniform depth-`6` prefix trees).

### 4. QARMAv2-64 & QARMAv2-128 (`r = 9`, ToSC 2023 / ePrint 2023/929)
- **Exact S-Box Pareto Bounds ($S$ and $S^{-1}$):** Every nonzero linear combination of the four output bits of QARMAv2's general-purpose 4-bit S-box $S$ (and $S^{-1}$) has algebraic degree `3` (zero degree-`2` combinations, cubic rank `4`). Consequently, any 4-AND circuit is impossible ($\mathrm{MC}(S) = \mathrm{MC}(S^{-1}) \ge 5$), and any `AD = 2` circuit requires at least `4` AND gates in layer 2 and at least `2` AND gates in layer 1 (exhaustively confirmed over all `35` rank-`1` quadratic forms), giving $\ge 6$ AND gates at `AD = 2`. Both tight Pareto endpoints are realized explicitly: **`(5 AND, AD = 3)`** (`19`/`20` gates) and **`(6 AND, AD = 2)`** (`20`/`21` gates).
- **Sparse 24-XOR Depth-2 MixColumns Identity:** Writing $T_0 = c_0 \oplus R_2(c_2)$ and $T_1 = c_1 \oplus R_2(c_3)$ reduces each 4-nibble column of QARMAv2's involutory circulant matrix $M_{4,1}$ from `32` XORs to **`24` XORs** at exact depth `2` (matching NIST's `Qarma64--XOR=24` linear-layer count [8]).
- **Full `r = 9` Tradeoff:** `QARMAv2-64` (`128`-bit key, `128`-bit tweak) reaches **`1,600` AND** at `AD = 60` (`10,628` gates) and **`AD = 40`** at `1,920` AND (`10,948` gates, `GD = 170`). `QARMAv2-128` (`256`-bit key, `256`-bit tweak) reaches **`3,200` AND** at `AD = 60` and **`AD = 40`** at `3,840` AND (`GD = 170`).

### 5. ForkSkinny-128-256 (NIST LWC ForkAE, Dual Output `C0 || C1`)
- ForkSkinny-128-256 evaluates `21` shared pre-fork rounds followed by two parallel `27`-round post-fork branches (`C0` on rounds `21..47` and `C1` after XORing the 16-byte branch constant `BC` on rounds `48..74`), totaling `75` SKINNY-128 rounds along a **`48`-round** critical path (`21 + 27`).
- Building on the SKINNY-128 8-bit S-box circuits from VerifyHash Release `#123` [14], `forkskinny128_256_min_and` achieves **`9,566` AND** (`34` AND gates shared across the `C0`/`C1` fork boundary), `AD = 145`, `52,072` gates; `forkskinny128_256_min_ad` uses the inverted-polarity `+2` AD-per-round S-box invariant across rounds `1..74` to achieve **`AD = 98`** (`17,853` AND, `GD = 480`). The 75-round 256-bit tweakey schedule is `0`-AND linear.

### 6. LED-64 & LED-128 (CHES 2011 / ePrint 2012/600)
- **Simultaneously Tight S-Box (`4 AND`, `AD = 2`):** The PRESENT 4-bit S-box used in LED is realized with **`4 AND`, `9 XOR`, `2 XNOR`, `0 NOT`** (`15` gates, **`AD = 2`**, `GD = 5`), simultaneously matching `MC = 4` [11] and the degree-3 depth lower bound `AD = 2`.
- **Linear Diffusion Layer:** Each `16x16` $\mathbb{F}_{16}$ MDS column multiplication (`MixColumnsSerial`, $M^4$) is realized with `56` XOR gates at depth `5` (vs. `108` naive XORs; linear-layer XOR bounds are studied in [15, 16, 17, 18]).
- **Full-Round Circuits:** `LED-64` (`32` rounds) achieves **`2,048` AND** and **`AD = 64`** (`15,838` gates, `GD = 329`); `LED-128` (`48` rounds) achieves **`3,072` AND** and **`AD = 96`** (`23,698` gates, `GD = 493`).

---

## Independent Verification

Run the standalone zero-dependency Python 3 verifier (completes in `< 1s`):

```bash
python3 verify_ciphers.py
```

The verifier independently checks for all `16` circuits:
1. Strict `{AND, XOR, XNOR}` gate basis (`0 NOT` gates) and `0` dead gates.
2. Exact programmatic agreement of `inputs`, `outputs`, `gates`, `and`, `xor`, `xnor`, `not`, `and_depth`, and `gate_depth` with `circuits/index.json`.
3. Official specification Known Answer Tests (KATs) — NSA ARADI (`[GreMW24]`), GOST Magma (`RFC 8891 Appendix A.4`), Chaskey-12 (`chaskey12.c`), QARMAv2-64/128 (`ToSC 2023 Appendix G`), ForkSkinny-128-256 (forward/inverse consistency + reference demo vector), and LED-64/128 (`ePrint 2012/600` all 4 KAT vectors) — plus `128` deterministic random test vectors per circuit.
4. Fail-closed last-gate mutation control (perturbing the last gate of every circuit must trigger mismatch detection).

---

## Bit-Ordering & SLP Format

Each `.slp` file uses 0-indexed input wires `x0..x{N-1}`, gate wires `t0..t{G-1}` with binary operators `AND(a, b)`, `XOR(a, b)`, `XNOR(a, b)`, and explicit output assignments `OUT y0 = ...` through `OUT y{M-1} = ...`. Exact input/output bit ordering for every circuit is recorded in both the `.slp` header and `circuits/index.json`.

---

## References

1. P. Greene, M. Motley, and B. Weeks, *ARADI and LLAMA: Low-Latency Cryptography for Memory Encryption*, IACR Cryptology ePrint Archive, Paper 2024/1240, 2024.
2. V. Dolmatov and D. Degtyarev, *GOST R 34.12-2015: Block Cipher "Magma"*, IETF RFC 8891 (DOI: 10.17487/RFC8891), September 2020; ISO/IEC 18033-3.
3. N. Mouha, B. Mennink, A. Van Herrewege, D. Watanabe, B. Preneel, and I. Verbauwhede, *Chaskey: An Efficient MAC Algorithm for 32-bit Microcontrollers*, SAC 2014, LNCS 8781, pp. 306–323, 2014.
4. N. Mouha, *Chaskey: a MAC Algorithm for Microcontrollers — Status Update and Proposal of Chaskey-12*, IACR Cryptology ePrint Archive, Paper 2015/1182, 2015; ISO/IEC 29192-6.
5. R. Avanzi, S. Banik, O. Dunkelman, M. Eichlseder, S. Ghosh, M. Nageler, and F. Regazzoni, *The QARMAv2 Family of Tweakable Block Ciphers*, IACR Transactions on Symmetric Cryptology (ToSC), vol. 2023, no. 3, pp. 25–73, 2023 (IACR ePrint 2023/929).
6. E. Andreeva, V. Lallemand, A. Purnal, R. Reyhanitabar, A. Roy, and D. Vizár, *Forkcipher: A New Primitive for Authenticated Encryption of Very Short Messages*, ASIACRYPT 2019, LNCS 11922, pp. 153–182, 2019; NIST LWC Round 2 submission *ForkAE*.
7. J. Guo, T. Peyrin, A. Poschmann, and M. Robshaw, *The LED Block Cipher*, CHES 2011, LNCS 6917, pp. 326–341, 2011 (updated specification: IACR ePrint 2012/600).
8. National Institute of Standards and Technology (NIST), *Circuit Complexity Repository*, [github.com/usnistgov/Circuits](https://github.com/usnistgov/Circuits) (`master`, `756` files, checked live `2026-12-14`).
9. N. Smart et al., *'Bristol Fashion' MPC Circuits*, [nigelsmart.github.io/MPC-Circuits](https://nigelsmart.github.io/MPC-Circuits/) (checked live `2026-12-14`).
10. *Crypto Circuit Records*, [github.com/jeckside/crypto-circuit-records](https://github.com/jeckside/crypto-circuit-records) (`main`, `1,055` files, checked live `2026-12-14`).
11. K. Stoffelen, *Optimizing S-Box Implementations for Several Criteria Using SAT Solvers*, FSE 2016, LNCS 9783, pp. 140–160 (IACR ePrint 2016/198).
12. Ç. Çalık, M. S. Turan, and R. Peralta, *The Multiplicative Complexity of 6-variable Boolean Functions*, Cryptography and Communications, vol. 11, pp. 93–107, 2019.
13. L. Lin, M. Wang, and W. Wu, *Optimal Implementations of All 4-bit S-Boxes*, IACR Cryptology ePrint Archive, Paper 2024/565, 2024.
14. VerifyHash, *SKINNY-128 Zero-NOT Boolean Circuits* (Release `#123`), [github.com/verifyhash/skinny128-boolean-circuits](https://github.com/verifyhash/skinny128-boolean-circuits).
15. J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010, LNCS 6049, pp. 178–189, 2010.
16. T. Kranz, G. Leander, K. Stoffelen, and F. Wiemer, *Shorter Linear Straight-Line Programs for MDS Matrices*, IACR ToSC 2017(4), pp. 188–211, 2017.
17. S. Duval and G. Leurent, *MDS Matrices with Lightweight Circuits*, IACR ToSC 2018(2), pp. 48–78, 2018.
18. Z. Xiang, X. Zeng, D. Lin, Z. Bao, and S. Zhang, *Optimizing Implementations of Linear Layers*, ASIACRYPT 2020, LNCS 12491, pp. 529–558, 2020.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T14:22:25Z`
- **Strongest Prior Published Record Checked:** I found no published full-round gate-level Boolean netlist with exact AND count and AND-depth for any of ARADI, GOST Magma, Chaskey-8/12, QARMAv2-64/128 (r=9), ForkSkinny-128-256 or LED-64/128. The closest prior work is component-level: (a) usnistgov/Circuits has a 24-XOR QARMA 16x16 linear layer, which the README cites and only matches; (b) 4-bit S-box multiplicative-complexity and AND-depth optima (Stoffelen FSE 2016 / ePrint 2016/198; Lin-Wang-Wu ePrint 2024/565; ToSC low-AND-depth S-box work), cited except the ToSC paper; (c) the SKINNY-128 S-box circuits from VerifyHash release #123, which the README credits. So this is first-published (greenfield) work at the full-cipher level.
- **Live External Sources Checked:**
  - https://eprint.iacr.org/2024/1240 (ARADI/LLAMA spec, Greene-Motley-Weeks)
  - https://github.com/usnistgov/Circuits (only 16x16 linear layers for QARMA/SKINNY; no full ciphers)
  - https://nigelsmart.github.io/MPC-Circuits/ (Bristol Fashion; none of the six primitives)
  - https://eprint.iacr.org/2016/198 (Stoffelen, S-box MC/depth via SAT; PRESENT S-box MC=4)
  - https://eprint.iacr.org/2024/565 (Lin-Wang-Wu, optimal implementations of all 4-bit S-boxes)
  - https://philosophymindscience.org/index.php/ToSC/article/download/8562/8133 (ToSC: low AND-depth 4-bit S-box implementations for masking)
  - https://eprint.iacr.org/2023/1721.pdf (Zhang-Huang SAT-based S-box circuit optimisation)
  - https://raw.githubusercontent.com/rweather/lightweight-crypto/master/src/individual/ForkAE/internal-forkskinny.c (ForkSkinny-128-256 round constants confirmed: rc low/high nibble, 0x02 at row0 byte2 and row2 byte0, 7-bit RC sequence)
<!-- VERIFYHASH_PRIOR_ART_END -->
