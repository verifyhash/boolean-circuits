# Rectilinear drawings of K_53 with 107341 crossings and K_55 with 125195 crossings

This dataset gives two explicit planar point sets with integer coordinates, in general position
(no three points on a line), whose complete straight-line graphs have strictly fewer crossings
than the best upper bounds published so far for the rectilinear crossing numbers of K_53 and K_55.

## Statement

* `graphs/k53_107341.txt`: 53 points; the straight-line drawing of K_53 on them has exactly
  **107341** crossings. Hence the rectilinear crossing number of K_53 is at most 107341.
* `graphs/k55_125195.txt`: 55 points; the straight-line drawing of K_55 on them has exactly
  **125195** crossings. Hence the rectilinear crossing number of K_55 is at most 125195.

Each file has one point per line, as two integers `x y`.

## Comparison with the prior art

| n  | lower bound | records table | Leaps in Bounds | open pull requests | this dataset |
|----|-------------|---------------|-----------------|--------------------|--------------|
| 53 | 107251      | 107343        | 107343          | no entry           | **107341**   |
| 55 | 125087      | 125199        | 125199          | no entry           | **125195**   |

Prior art, all retrieved 2026-12-13T15:11:18Z:

* the records table https://raw.githubusercontent.com/rhyschappell/rcn-records/main/records/TABLE.md
  (column of best attained values);
* https://leapsinbounds.org/constants/rectilinear-crossing-53 and
  https://leapsinbounds.org/constants/rectilinear-crossing-55 (current upper bounds);
* the open pull requests of https://github.com/daniel-munro/leaps-in-bounds/pulls ; the two that
  add rectilinear crossing certificates (numbers 505 and 506) contain no entry for n = 53 or n = 55.

The comparison is against these sources as they stood at the retrieval time only. Both new values
lie strictly above the listed lower bounds, so neither value is claimed to be optimal.

## Verification

```
python3 verify_rectilinear_crossing.py
```

The verifier uses only the Python standard library and exact integer arithmetic. For each file it
checks the number of points, that all points are distinct, that all C(n,3) triples are
non-collinear, counts the crossings directly as properly intersecting pairs of vertex-disjoint
segments, recounts them independently with the left-count identity, and compares the result with
the claimed value and the prior bound. It then runs fail-closed mutation tests: a duplicated
point and an inserted collinear triple must be rejected, moving one point across a line spanned by
two other points must break the equality check, and a claimed value off by one must be rejected.
It prints `[VERIFY PASS]` on success.

## License

MIT, see `LICENSE`.

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-13T15:32:30Z`
- **Strongest Prior Published Record Checked:** n=53: 107343 crossings and n=55: 125199 crossings, from R. Chappell, 'Improved upper bounds for the rectilinear crossing number of K_n', GitHub rhyschappell/rcn-records (2026-08-04), also listed on Leaps in Bounds. Before that: 107347 for n=53 (Fabila-Monroy & López 2014, arXiv:1403.1288) and 125207 for n=55 (Aichholzer table, 2015). Lower bounds are 107251 and 125087 (Ábrego et al., DCG 2012). No public source found with a value of 107341 or less for n=53, or 125195 or less for n=55.
- **Live External Sources Checked:**
  - https://leapsinbounds.org/constants/rectilinear-crossing-53 (best UB 107343, R. Chappell rcn-records 2026-08-04; LB 107251 Ábrego et al. 2012)
  - https://leapsinbounds.org/constants/rectilinear-crossing-55 (best UB 125199, Chappell 2026-08-04; LB 125087)
  - https://raw.githubusercontent.com/rhyschappell/rcn-records/main/records/TABLE.md (rows: 53 | 107251 | 107347 | 107343; 55 | 125087 | 125207 | 125199)
  - https://arxiv.org/abs/1403.1288 (Fabila-Monroy & López 2014, JGAA 18(3): n=53 UB 107347, superseded)
  - https://arxiv.org/abs/1102.5065 (Ábrego, Cetina, Fernández-Merchant, Leaños, Salazar, DCG 48 (2012): lower bounds)
  - https://arxiv.org/pdf/1609.00867 (Updating the number of crossings in rectilinear drawings of K_n)
  - https://www.ist.tugraz.at/staff/aichholzer/research/rp/triangulations/crossing/ (Aichholzer table; timed out, values relayed via LiB/TABLE.md: 107355 for n=53 (2007), 125207 for n=55 (2015))
<!-- VERIFYHASH_PRIOR_ART_END -->
