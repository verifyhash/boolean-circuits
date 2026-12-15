# Short Addition Chains and Low-Operation Algebraic Circuits for Arithmetization-Oriented Primitives (Arion, Neptune, Rescue-Prime)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25218955.svg)](https://doi.org/10.5281/zenodo.25218955)

This release provides **19** verified prime-field addition chains (`.chain`, `0` dead steps) for inverse power-map S-boxes $x \mapsto x^{\alpha^{-1} \bmod (p-1)}$ in **Arion / ArionHash** [1] and **Rescue-Prime / Griffin / Anemoi** [4], together with **9** verified field-independent algebraic straight-line-program (`.aslp`, `0` dead gates, `0` unused inputs) circuits for **Neptune** [2] and **Arion** [1].

All **19** inverse power-map exponents are absent from `additionchains.com` [6] (which already publishes short chains for BN254/BLS12-381 $\mathbb{F}_r$ $5^{-1}, 7^{-1}$, Pallas/Vesta $\mathbb{F}_p$ $5^{-1}$, Stark252 $\mathbb{F}_p$ $3^{-1}$, Goldilocks $7^{-1}$, BabyBear $7^{-1}$, KoalaBear $3^{-1}$, and Mersenne31 $5^{-1}$). Every chain in this release strictly improves upon `mmcloughlin/addchain` (`addchain search`) [5] by **$6$ to $13$ field operations** (**$-167$ operations** saved cumulatively across the 19 chains).

## Key Algebraic Identities

1. **Neptune External S-Box $S'(x_0, x_1)$ — Difference-Reuse & Rescaled Factorizations ([2])**:
   - In Neptune [2], each external S-box pair maps $(x_0, x_1) \in \mathbb{F}_p^2$ to $y_0 = \alpha^2(2x_0 + x_1) + 3\alpha\beta(x_0 - x_1)^2 + \beta\big(\alpha(x_0 - 2x_1) - \beta(x_0 - x_1)^2 + \gamma\big)^2$ and $y_1 = \alpha^2(x_0 + 3x_1) + 4\alpha\beta(x_0 - x_1)^2 + \beta\big(\alpha(x_0 - 2x_1) - \beta(x_0 - x_1)^2 + \gamma\big)^2$.
   - Subtracting the two coordinates reveals the exact algebraic identity $y_0 - y_1 = \alpha\big(\alpha(x_0 - 2x_1) - \beta(x_0 - x_1)^2\big) = \alpha u$, where $u$ is identically the unshifted argument of the second squaring. Setting $d = x_0 - x_1$, $q = (\beta/\alpha) d^2$, $v = x_1 + q$, and $u' = d - v$ yields $y_1 = \alpha^2(d + 4v + \beta(u' + \gamma/\alpha)^2)$ and $y_0 = y_1 + \alpha^2 u'$ (or directly $s_1 = d + 4v + w$, $s_0 = s_1 + u'$, $y_1 = \alpha^2 s_1$, $y_0 = \alpha^2 s_0$).
   - For the standard unit parameters $\alpha = \beta = 1$ used in `HorizenLabs/poseidon2` (`neptune.rs`) [2], `neptune_sbox_prime_unit` reduces linear operations from **13** `{add, sub, dbl}` ops to **8** (**$-38.5\%$**, preserving 2 squarings and 1 constant addition). For arbitrary $(\alpha, \beta, \gamma) \in (\mathbb{F}_p^*)^2 \times \mathbb{F}_p$ with precomputed $(c_1, c_2, c_3) = (\beta/\alpha, \gamma/\alpha, \alpha^2)$, `neptune_sbox_prime_general` cuts constant multiplications from **7** to **4** (**$-42.9\%$**) and `{add, sub, dbl}` ops from **11** to **8** (**$-27.3\%$**).
2. **Neptune $t=8$ External Linear Layer $M_E^{(8)}$ ([2, 3])**:
   - `HorizenLabs/poseidon2` (`neptune.rs` `external_matmul_8`) evaluates two interleaved copies of $\mathrm{circ}(3, 2, 1, 1)$ in **30** `{add, dbl}` operations (22 additions + 8 doublings). Factoring each 4-element block via the 11-operation (9 additions + 2 doublings) $\mathrm{circ}(3, 2, 1, 1)$ butterfly — equivalent up to cyclic shift to the `apply_mat4` $\mathrm{circ}(2, 3, 1, 1)$ circuit in `Plonky3/Plonky3` [3] — gives `neptune_external_matmul_8` in **22** `{add, dbl}` operations (18 additions + 4 doublings, **$-26.7\%$**, 0 field multiplications).
3. **Arion Affine Layer $\mathrm{circ}(1, 2, \dots, n)$ — Recursive Half-Circulant Decomposition ([1])**:
   - For every even dimension $n = 2m$ with $m$ even ($n \in \{4, 8, 16, \dots\}$), setting $a_k = x_k + x_{k+m}$ and $e_k = x_{k+m} - x_k$ splits $y = \mathrm{circ}(1, \dots, 2m)\,x$ over $\mathbb{Z}$ (with **zero** field multiplications and **zero** divisions by 2) into $u = \mathrm{circ}(1, \dots, m)\,a + \frac{m}{2}(\sum a_k)\mathbf{1}_m$ and the signed-prefix negacirculant $d_i = \frac{m}{2}(\sum_{j \ge i} e_j - \sum_{j < i} e_j)$, with $y_i = u_i + d_i$ and $y_{i+m} = u_i - d_i$. Because $\sum a_k$ is already computed inside $\mathrm{circ}(1, \dots, m)$, this gives exact 0-multiplication circuits of **14 ops** (depth 5) for $n=4$, **43 ops** (depth 8) for $n=8$, and **116 ops** (depth 11) for $n=16$ — strictly below unrolled Algorithm 1 recurrences [1] (18 / 49 / 120 ops) as well as naive dense evaluation.
   - For $n = 3$, a direct shared-sum circuit gives `arion_circ_3` in **10 ops** (8 additions + 2 doublings, 0 field multiplications). For $n \in \{5, 6\}$, rewriting $y_0 = \sigma + q$ eliminates one subtraction at $y_1 = q + n x_0$, giving **27** and **34** `{add, sub, dbl}` operations with 0 field multiplications.
4. **Short Prime-Field Addition Chains for Arion GTDS & Complementary ZK Inverse Power Maps ([1, 4, 5])**:
   - For **Arion / ArionHash** [1], all **9** valid Table 1 inverse exponents $e_2 = d_2^{-1} \bmod (r - 1)$ over BN254 ($d_2 \in \{121, 125, 161, 193, 257\}$) and BLS12-381 ($d_2 \in \{125, 161, 193, 257\}$) strictly beat `mmcloughlin/addchain` (`addchain search`) [5] by **6 to 12 operations** each.
   - For **secp256k1 $\mathbb{F}_p$** ($p = 2^{256} - 2^{32} - 977$, $\alpha = 5$), the inverse exponent $e = \texttt{0x666...6665fffffe79}$ contains 55 repeating 4-bit nibbles `0x6` followed by a 24-bit repunit `0xffffff`; reusing the spine identity $c_6 + (c_6 \ll 2) = 2^{24} - 1$ (and $c_1 + (c_1 \ll 2) = 2^4 - 1$) yields `secp256k1_fp_inv5` in **269 operations (`254S + 15M`)** — attaining the exact minimum squaring count $\lfloor \log_2 e \rfloor = 254$ (0 extra squarings) and saving **9 operations** over `mmcloughlin/addchain` (278).

---

## Complete Artifact Inventory & Benchmarks

All metrics below are generated directly from [`circuits/index.json`](circuits/index.json) and verified by [`verify_ao_zk_circuits.py`](verify_ao_zk_circuits.py).

### 1. Arion / ArionHash GTDS Inverse Power-Map Addition Chains (`arXiv:2303.04639` Table 1 [1])

| Chain ID | Field | $d_2$ | Bits | Length $L$ | $S$ | $M$ | `addchain` [5] | $\Delta$ |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `arion_bn254_inv121` | BN254 F_r | 121 | 253 | **296** | 247 | 49 | 302 | **-6** |
| `arion_bn254_inv125` | BN254 F_r | 125 | 251 | **293** | 244 | 49 | 304 | **-11** |
| `arion_bn254_inv161` | BN254 F_r | 161 | 254 | **296** | 248 | 48 | 303 | **-7** |
| `arion_bn254_inv193` | BN254 F_r | 193 | 253 | **295** | 248 | 47 | 304 | **-9** |
| `arion_bn254_inv257` | BN254 F_r | 257 | 254 | **296** | 247 | 49 | 302 | **-6** |
| `arion_bls381_inv125` | BLS12-381 F_r | 125 | 254 | **298** | 246 | 52 | 306 | **-8** |
| `arion_bls381_inv161` | BLS12-381 F_r | 161 | 254 | **298** | 246 | 52 | 305 | **-7** |
| `arion_bls381_inv193` | BLS12-381 F_r | 193 | 252 | **292** | 244 | 48 | 304 | **-12** |
| `arion_bls381_inv257` | BLS12-381 F_r | 257 | 254 | **296** | 247 | 49 | 305 | **-9** |

### 2. Complementary ZK Prime-Field Inverse Power-Map Addition Chains (Rescue-Prime / Griffin / Anemoi [4])

| Chain ID | Field | $\alpha$ | Bits | Length $L$ | $S$ | $M$ | `addchain` [5] | $\Delta$ |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `grumpkin_fr_inv5` | Grumpkin F_r / BN254 F_p | 5 | 253 | **294** | 245 | 49 | 307 | **-13** |
| `grumpkin_fr_inv7` | Grumpkin F_r / BN254 F_p | 7 | 254 | **296** | 250 | 46 | 305 | **-9** |
| `bls12_377_fr_inv11` | BLS12-377 F_r | 11 | 252 | **294** | 247 | 47 | 301 | **-7** |
| `bls12_377_fr_inv17` | BLS12-377 F_r | 17 | 252 | **291** | 247 | 44 | 299 | **-8** |
| `pallas_fp_inv7` | Pallas F_p | 7 | 254 | **284** | 251 | 33 | 296 | **-12** |
| `vesta_fp_inv7` | Vesta F_p | 7 | 254 | **286** | 249 | 37 | 295 | **-9** |
| `babyjubjub_fr_inv7` | BabyJubjub F_r | 7 | 251 | **295** | 242 | 53 | 301 | **-6** |
| `jubjub_fr_inv5` | Jubjub F_r | 5 | 252 | **293** | 242 | 51 | 303 | **-10** |
| `secp256k1_fp_inv5` | secp256k1 F_p | 5 | 255 | **269** | 254 | 15 | 278 | **-9** |
| `secq256k1_fp_inv5` | secq256k1 F_p | 5 | 256 | **291** | 250 | 41 | 300 | **-9** |

### 3. Neptune Algebraic Straight-Line Programs (`ePrint 2021/1695` / `HorizenLabs/poseidon2` [2])

| Circuit ID | Function | `add` | `sub` | `dbl` | Linear Ops | `sqr` | `cmul` | `cadd` | Depth | Published Reference Baseline |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `neptune_sbox_prime_unit` | Neptune external S-box S'(x0, x1) for alpha=beta=1 (ePrint 2021/1695) | 4 | 2 | 2 | **8** | 2 | **0** | 1 | 8 | HorizenLabs/poseidon2 neptune.rs: 2 sqr + 13 {add,sub,dbl} + 1 cadd |
| `neptune_sbox_prime_general` | Neptune external S-box S'(x0, x1) for arbitrary (alpha, beta, gamma) with c1=beta/alpha, c2=gamma/alpha, c3=alpha^2 | 4 | 2 | 2 | **8** | 2 | **4** | 1 | 11 | HorizenLabs/poseidon2 neptune.rs (general): 2 sqr + 7 cmul + 11 {add,sub} + 1 cadd |
| `neptune_external_matmul_8` | Neptune t=8 external linear layer M_E^(8) matching HorizenLabs neptune.rs | 18 | 0 | 4 | **22** | 0 | **0** | 0 | 4 | HorizenLabs/poseidon2 neptune.rs external_matmul_8: 22 add + 8 dbl = 30 linear ops |

### 4. Arion Affine Layer $\mathrm{circ}(1, 2, \dots, n)$ Straight-Line Programs (`arXiv:2303.04639` [1])

| Circuit ID | Width $n$ | `add` | `sub` | `dbl` | Total Ops (0 muls) | Depth | Reference Comparison |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `arion_circ_3` | 3 | 8 | 0 | 2 | **10** | 4 | Unrolled prefix-sum recurrence: 11 ops (0 mul); naive: 6 add + 6 cmul |
| `arion_circ_4` | 4 | 8 | 5 | 1 | **14** | 5 | Unrolled Algorithm 1 recurrence (arXiv:2303.04639): 18 ops (17 w/ prefix elim); naive: 12 add + 12 cmul |
| `arion_circ_5` | 5 | 16 | 3 | 8 | **27** | 13 | Unrolled Algorithm 1 recurrence (arXiv:2303.04639): 28 ops; naive: 20 add + 20 cmul |
| `arion_circ_6` | 6 | 20 | 4 | 10 | **34** | 17 | Unrolled Algorithm 1 recurrence (arXiv:2303.04639): 35 ops; naive: 30 add + 30 cmul |
| `arion_circ_8` | 8 | 20 | 17 | 6 | **43** | 8 | Unrolled Algorithm 1 recurrence (arXiv:2303.04639): 49 ops (48 w/ prefix elim); naive: 56 add + 56 cmul |
| `arion_circ_16` | 16 | 48 | 45 | 23 | **116** | 11 | Unrolled Algorithm 1 recurrence (arXiv:2303.04639): 120 ops (119 w/ prefix elim); naive: 240 add + 240 cmul |

---

## Independent Verification

Run the checksum audit and standalone zero-dependency Python 3 verifier:

```bash
sha256sum -c SHA256SUMS
python3 verify_ao_zk_circuits.py
```

The verifier audits syntax, topological order, 0 dead steps/gates, 0 unused inputs, exact filename and `circuits/index.json` metric agreement, exact exponent identities $a_L = \alpha^{-1} \bmod (p-1)$ with modular field evaluation $(x^{a_L})^\alpha \equiv x \pmod p$ across 16 elements per field, exact algebraic equivalence of all 9 `.aslp` circuits over four prime fields (BN254 $\mathbb{F}_r$, BLS12-381 $\mathbb{F}_r$, Goldilocks, BabyBear) on corners and 128 random vectors each, plus a fail-closed mutation control on every single chain and circuit.

## References

1. A. Roy, M. J. Steiner, and S. Trevisani, *Arion: Arithmetization-Oriented Permutation and Hashing from Generalized Triangular Dynamical Systems*, `arXiv:2303.04639` (IACR Trans. Symmetric Cryptology 2024).
2. L. Grassi, S. Onofri, M. Pedicini, and L. Sozzi, *Invertible Quadratic Non-Linear Layers for MPC-/FHE-/ZK-Friendly Schemes over $\mathbb{F}_{p^n}$* (Neptune), IACR ePrint Archive `2021/1695`; reference implementation `HorizenLabs/poseidon2` (`plain_implementations/src/neptune/neptune.rs`).
3. L. Grassi, D. Khovratovich, and M. Schofnegger, *Poseidon2: A Faster Version of the Poseidon Hash Function*, IACR ePrint Archive `2023/323`; `Plonky3/Plonky3` (`poseidon2/src/external.rs`).
4. A. Szepieniec, T. Ashur, and S. Dhooghe, *Rescue-Prime: a Standard Specification (SoK)*, IACR ePrint Archive `2020/1143`.
5. M. McLoughlin, `mmcloughlin/addchain` (`addchain search`), `https://github.com/mmcloughlin/addchain`.
6. N. Clift, *Addition Chains*, `https://www.additionchains.com` (catalog checked 2026-12-14).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-15T02:11:31Z`
- **Strongest Prior Published Record Checked:** For the chains: mmcloughlin/addchain `addchain search` (https://github.com/mmcloughlin/addchain). I re-ran it locally and got exactly the stated baselines (302,304,303,304,302,306,305,304,305,307,305,301,299,296,295,301,303,278,300). I found no published shorter chain for any of these 19 exponents, and additionchains.com lists different exponents. For Neptune: the HorizenLabs/poseidon2 neptune.rs reference code. Its external_matmul_8 uses 22 add + 8 dbl = 30 ops, which I confirmed. Its external_sbox_prime uses about 13–15 linear ops by my count, against 8 here. For the Arion circ(1..n) layer: the Arion paper's recurrence, about 18/49/120 ops for n=4/8/16. I found no published gate-level netlist with fewer ops for any of these primitives.
- **Live External Sources Checked:**
  - https://www.arxiv.org/pdf/2303.04639 (Arion, Roy-Steiner-Trevisani, ToSC 2024)
  - https://eprint.iacr.org/2026/1842 (Arion updated version, Campa-Roy-Steiner-Trevisani 2026)
  - https://eprint.iacr.org/2021/1695 and https://tosc.iacr.org/index.php/ToSC/article/view/9849 (Neptune, ToSC 2022)
  - https://raw.githubusercontent.com/HorizenLabs/poseidon2/main/plain_implementations/src/neptune/neptune.rs (external_sbox_prime / external_matmul_8 baseline)
  - https://docs.rs/p3-poseidon2/0.5.2/src/p3_poseidon2/external.rs.html (Plonky3 apply_mat4)
  - https://github.com/mmcloughlin/addchain (re-ran addchain search locally on all 19 exponents)
  - https://sources.debian.org/src/addchain/0.4.0-3/doc/results.md
  - https://arxiv.org/pdf/2501.18780 (Gotta Hash 'Em All, ZK hash speedups)
<!-- VERIFYHASH_PRIOR_ART_END -->
