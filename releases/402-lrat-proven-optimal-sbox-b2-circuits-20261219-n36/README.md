# LRAT-Proven Exact Optimal B2 Boolean Circuits for 36 Cryptographic S-Boxes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25417239.svg)](https://doi.org/10.5281/zenodo.25417239)

## Summary

This release provides **36 machine-verified permanent optimality certificates** in the standard **`B2` 2-input Boolean gate basis** (all 10 non-degenerate 2-input Boolean operators: `AND`, `OR`, `XOR`, `XNOR`, `NAND`, `NOR`, `ANDN1`, `ANDN2`, `ORN1`, `ORN2`; no free output inversions; bit convention `LSB = x0`).

Each entry consists of:
1. An explicit `k`-gate straight-line program (`.slp`) exhaustively verified on all `2^n` inputs, and
2. A machine-checkable **LRAT UNSAT proof** (`.cnf.gz` + `.lrat.gz`) proving that **no** `B2` circuit of `k - 1` gates exists within the stated depth scope.

| Identifier | Standard S-Box Specification | Size | Exact `B2` Gates | Proven Scope | LRAT UNSAT Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `abs_diff2x2_unbounded` | Exact 2-bit absolute difference |a-b| | `4x2` | **`5`** (depth `3`) | unbounded depth | `1,144` steps |
| `add2x2_d3` | Exact 2-bit + 2-bit -> 3-bit unsigned binary adder | `4x3` | **`7`** (depth `3`) | depth <= 3 | `14,960` steps |
| `add2x2_unbounded` | Exact 2-bit + 2-bit -> 3-bit unsigned binary adder | `4x3` | **`7`** (depth `4`) | unbounded depth | `14,857` steps |
| `baksheesh_s4_inv_unbounded` | ePrint 2023/750 BAKSHEESH 4-bit S-box inverse | `4x4` | **`10`** (depth `8`) | unbounded depth | `399,868` steps |
| `baksheesh_s4_unbounded` | ePrint 2023/750 BAKSHEESH 4-bit S-box | `4x4` | **`10`** (depth `7`) | unbounded depth | `642,755` steps |
| `cmp2_eq_unbounded` | Exact 2-bit equality comparator a == b | `4x1` | **`3`** (depth `2`) | unbounded depth | `60` steps |
| `cmp2_lt_unbounded` | Exact 2-bit unsigned comparator a < b | `4x1` | **`5`** (depth `3`) | unbounded depth | `1,794` steps |
| `fa3x2_d3` | Exact 3-bit to 2-bit binary full adder (y0=sum, y1=carry) | `3x2` | **`5`** (depth `3`) | depth <= 3 | `582` steps |
| `fa3x2_unbounded` | Exact 3-bit to 2-bit binary full adder (y0=sum, y1=carry) | `3x2` | **`5`** (depth `3`) | unbounded depth | `500` steps |
| `gf4_mul_d3` | Exact GF(2^2) tower-field multiplier mod x^2+x+1 (AES/SM4 composite-field core) | `4x2` | **`7`** (depth `3`) | depth <= 3 | `10,820` steps |
| `gf4_mul_unbounded` | Exact GF(2^2) tower-field multiplier mod x^2+x+1 (AES/SM4 composite-field core) | `4x2` | **`7`** (depth `3`) | unbounded depth | `22,859` steps |
| `gf8_inv_0x0b_d2` | GF(2^3) inversion mod x^3+x+1 (0x0b), 0->0 | `3x3` | **`6`** (depth `2`) | depth <= 2 | `629` steps |
| `gf8_inv_0x0b_unbounded` | GF(2^3) inversion mod x^3+x+1 (0x0b), 0->0 | `3x3` | **`6`** (depth `6`) | unbounded depth | `1,367` steps |
| `gf8_inv_0x0d_unbounded` | GF(2^3) inversion mod x^3+x^2+1 (0x0d), 0->0 | `3x3` | **`7`** (depth `7`) | unbounded depth | `4,084` steps |
| `lblock_s2_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S2 inverse | `4x4` | **`10`** (depth `8`) | unbounded depth | `569,057` steps |
| `lblock_s3_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S3 inverse | `4x4` | **`10`** (depth `9`) | unbounded depth | `673,999` steps |
| `lblock_s4_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S4 inverse | `4x4` | **`10`** (depth `10`) | unbounded depth | `661,276` steps |
| `lblock_s5_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S5 inverse | `4x4` | **`10`** (depth `6`) | unbounded depth | `613,100` steps |
| `lblock_s6_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S6 inverse | `4x4` | **`10`** (depth `6`) | unbounded depth | `724,963` steps |
| `lblock_s7_inv_unbounded` | ACNS 2011 LBlock 4-bit S-box S7 inverse | `4x4` | **`10`** (depth `10`) | unbounded depth | `665,791` steps |
| `lblock_s8_inv_unbounded` | ACNS 2011 LBlock key-schedule 4-bit S-box S8 inverse | `4x4` | **`10`** (depth `7`) | unbounded depth | `598,605` steps |
| `lblock_s8_unbounded` | ACNS 2011 LBlock key-schedule 4-bit S-box S8 | `4x4` | **`10`** (depth `7`) | unbounded depth | `429,530` steps |
| `lblock_s9_inv_unbounded` | ACNS 2011 LBlock key-schedule 4-bit S-box S9 inverse | `4x4` | **`10`** (depth `8`) | unbounded depth | `575,379` steps |
| `lblock_s9_unbounded` | ACNS 2011 LBlock key-schedule 4-bit S-box S9 | `4x4` | **`10`** (depth `7`) | unbounded depth | `275,822` steps |
| `maj3_unbounded` | Exact 3-input Majority function MAJ3 | `3x1` | **`4`** (depth `3`) | unbounded depth | `221` steps |
| `max2x2_unbounded` | Exact 2-bit unsigned maximum max(a,b) | `4x2` | **`6`** (depth `3`) | unbounded depth | `7,284` steps |
| `min2x2_unbounded` | Exact 2-bit unsigned minimum min(a,b) | `4x2` | **`6`** (depth `3`) | unbounded depth | `8,435` steps |
| `mod3_4bit_unbounded` | Exact 4-bit modulo-3 reduction x mod 3 | `4x2` | **`9`** (depth `8`) | unbounded depth | `660,956` steps |
| `mul2x2_d2` | Exact 2-bit x 2-bit -> 4-bit unsigned binary multiplier | `4x4` | **`7`** (depth `2`) | depth <= 2 | `3,704` steps |
| `mul2x2_d3` | Exact 2-bit x 2-bit -> 4-bit unsigned binary multiplier | `4x4` | **`7`** (depth `3`) | depth <= 3 | `6,687` steps |
| `mul2x2_unbounded` | Exact 2-bit x 2-bit -> 4-bit unsigned binary multiplier | `4x4` | **`7`** (depth `3`) | unbounded depth | `8,680` steps |
| `mux2to1_d2` | Exact 2-to-1 multiplexer sel?a:b | `3x1` | **`3`** (depth `2`) | depth <= 2 | `50` steps |
| `mux2to1_unbounded` | Exact 2-to-1 multiplexer sel?a:b | `3x1` | **`3`** (depth `2`) | unbounded depth | `50` steps |
| `popcnt4_d3` | Exact 4-bit population count (Hamming weight -> 3-bit unsigned) | `4x3` | **`9`** (depth `3`) | depth <= 3 | `109,248` steps |
| `popcnt4_unbounded` | Exact 4-bit population count (Hamming weight -> 3-bit unsigned) | `4x3` | **`9`** (depth `7`) | unbounded depth | `478,401` steps |
| `sub2x2_unbounded` | Exact 2-bit unsigned subtractor a-b (3-bit 2s complement) | `4x3` | **`7`** (depth `6`) | unbounded depth | `15,689` steps |

## Verification

Run the standalone zero-dependency Python 3 verifier included in this release:

```bash
python3 verify_sbox_b2_lrat.py
sha256sum -c SHA256SUMS
```

## License

MIT License. Copyright (c) 2026 VerifyHash.
