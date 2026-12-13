# W(2,12) > 745559: a 2-colouring of {1..745559} with no monochromatic 12-term arithmetic progression

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25154942.svg)](https://doi.org/10.5281/zenodo.25154942)

## Statement

The van der Waerden number W(2,12) is the least N such that every 2-colouring of {1,...,N}
contains a monochromatic 12-term arithmetic progression. The file
`sequences/w2_12_colouring.txt` holds an explicit 2-colouring of {1,...,745559}
(character i is the colour of the integer i) with no monochromatic 12-term arithmetic
progression. Therefore

    W(2,12) > 745559.

## Comparison with the live prior art

| quantity | prior lower bound | this dataset |
|----------|-------------------|--------------|
| W(2,12)  | > 638,727         | > 745,559    |

Prior value: the published lower bound `W(2,12) > 638,727` (cyclic zipper on prime `p = 29033`,
modulus `2 * 29033`) was established by John Rabung and Mark Lotts, *Improving the Use of Cyclic
Zippers in Finding Lower Bounds for van der Waerden Numbers*, The Electronic Journal of
Combinatorics 19(2) (2012), #P35
(https://www.combinatorics.org/ojs/index.php/eljc/article/view/v19i2p35, DOI: 10.37236/2363),
and appears unchanged as the 2-colour, length-12 entry in Table 1 of Daniel Monroe, *New Lower
Bounds for van der Waerden Numbers Using Distributed Computing*, arXiv:1603.03301v7 (2022)
(https://arxiv.org/abs/1603.03301). Section 4 of Seonbin Kim, *Polychromatic blocks and explicit
lower bounds for multicolour van der Waerden numbers*, arXiv:2610.32000v1 (2026)
(https://arxiv.org/abs/2610.32000) quotes the same `638,727` value without claiming any new
two-colour records. The table of van der Waerden numbers at
https://en.wikipedia.org/wiki/Van_der_Waerden_number lists 2-colour bounds only up to 11 terms.

## Structure of the colouring

Let p = 33889 (a prime with p = 1 mod 4), g = 13 (the least primitive root modulo p) and
n = 2p = 67778. For a residue y modulo p with y != 0 write y = g^i mod p and put

    f(y) = +1 if i mod 4 is 0 or 1,   f(y) = -1 if i mod 4 is 2 or 3,   f(0) = +1.

So f is constant on the four cosets of the subgroup of fourth powers and takes the value +1 on
two neighbouring cosets; it is not a quadratic-residue (Legendre) colouring. For
2 <= x <= 745559 put y = x - 1 and

    c(y) = f(y mod p) * (-1)^y.

The integer x gets colour 1 if c(y) = +1 and colour 0 otherwise; the integer 1 gets colour 0.
Positions 2..745559 are thus eleven periods of a colouring of the cyclic group Z_67778, fitting
within the cyclic-zipper framework of Rabung and Lotts (2012). The colouring cannot be extended
to 745560 in either colour.

## Verification

    python3 verify_vdw_w2_12.py

The verifier uses only the Python standard library. It checks every colour and every common
difference 1..67778 exhaustively with exact integer arithmetic, cross-checks the largest 200
differences by direct enumeration, runs a fail-closed mutation test (planted monochromatic
progressions must all be detected) and confirms that neither colour can be appended at the
right end. It prints `[VERIFY PASS]` (about one minute).

## License

MIT, see `LICENSE`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T13:00:56Z`
- **Strongest Prior Published Record Checked:** W(2,12) > 638,727, from a cyclic zipper on p = 29033 with modulus 58066. Source: J. Rabung & M. Lotts, 'Improving the Use of Cyclic Zippers in Finding Lower Bounds for van der Waerden Numbers', Electron. J. Combin. 19(2) (2012) #P35, DOI 10.37236/2363. The same value appears in D. Monroe, arXiv:1603.03301, Table 1, and is quoted unchanged by S. Kim, arXiv:2610.32000 (2026), §4.
- **Live External Sources Checked:**
  - https://www.combinatorics.org/ojs/index.php/eljc/article/view/v19i2p35 (Rabung & Lotts 2012, EJC 19(2) #P35; table: W(2,12) > 638727 from (29033)Z)
  - https://arxiv.org/abs/1603.03301 (Monroe, Table 1: 2 colours, length 12, >638,727; Table 2: 29,033Z)
  - https://arxiv.org/abs/2610.32000 (Seonbin Kim 2026, Sec. 4: zipped base p=29033 for k=12 giving length 638,727; 'We do not claim any new two-colour records')
  - https://arxiv.org/abs/2608.20824 (Campos, Fox, Schildkraut 2026: asymptotic w(k) >= (1-o(1))k2^{k-1}, which is about 24,576 for k=12, so it does not compete)
  - https://en.wikipedia.org/wiki/Van_der_Waerden_number (2-colour table only lists k=3..11)
  - https://arxiv.org/abs/2102.01543 and https://arxiv.org/abs/1705.09673 (other van der Waerden lower-bound papers; no 2-colour k=12 value above 638,727 found)
<!-- VERIFYHASH_PRIOR_ART_END -->
