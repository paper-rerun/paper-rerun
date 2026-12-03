# Reproduction report: Community estimate of global glacier mass changes from 2000 to 2023 (GlaMBIE)

- Paper: The GlaMBIE Team, *Community estimate of global glacier mass changes from 2000 to 2023*, Nature 639, 382-388 (2025), doi:10.1038/s41586-024-08545-z. Open access, CC BY 4.0. Values read from the Nature HTML and its Table 1 page on 2026-12-02.
- Data: GlaMBIE Dataset 1.0.0, doi:10.5904/wgms-glambie-2024-07, `https://wgms.ch/downloads/GlaMBIE_Data_DOI_10.5904_wgms-glambie-2024-07.zip`. 771,652 bytes, sha256 `f2e615a2598229396ab7e262b3a5d66c1b7acce999c93d3c5d3a884418546265` (recorded by us and the blind recount; the WGMS page publishes no checksum). Rights: "Open access under requirement of correct citation", no named licence, so we redistribute none of it.
- Code consulted for the rules: `earthwave/glambie` at tag v1.0.118 (commit 7a7b2321), the release the paper cites through Zenodo 14186227. Our copy of the files has no git metadata; the tag was resolved through the GitHub API.
- Target: 71 claims, Table 1 (all 19 regions and the global total, three columns, centre and error) and 11 numbers from the text. Frozen in `claims.json`, SHA-256 `969642161cd8218553b69b722edb55443f7b0e56d427bbb258638bb52985fe6b`, at 2026-12-02T00:36:56-03:00, before any CSV value was read. A triage on 30/11 had seen the zip's file names, three CSV headers and the row counts of two files (`seen_before_freezing` in claims.json).
- Verdict: **Not reproduced under the primary reading we froze** (5 reproduced, 8 near misses, 58 not reproduced), because the rule's default multiplied the stored errors by 1.96. **Under the secondary reading declared in advance, errors as stored: Partially reproduced**, 67 reproduced, 3 near misses, 1 not reproduced. Every miss in that reading comes from one region, the low latitudes, or from one sentence of the Discussion. The primary verdict comes from our rule's default on the error level, not from a discrepancy in the paper's values. An independent blind recount, with its own pre-registration, got the same values.
- Date: 2026-12-02
- Hardware: Ryzen 9 3900X, CPU only. Python standard library, seconds.

## 1. What this run is

GlaMBIE analysed 233 regional estimates of glacier mass change from four observation methods, combined 195 of
them into one annual series per region, and summed the regions into a global series. We did not redo the
combination. We recomputed the published numbers from the combined series the team deposited at WGMS, using
the aggregation rules in the Methods and in the code: regional and global rates are means of the annual
values, cumulative changes are sums, rate errors are sqrt(sum of squared annual errors) / number of years
(`get_total_trend`), cumulative errors are sqrt(sum of squared annual errors) (`derivative_to_cumulative`),
and sea level is Gt / 362.5. Regions use the hydrological-year files and the global total uses the
calendar-year file, as the Table 1 footnote says. The global file equals the sum of the 19 regional
calendar-year files (the blind recount and the review both checked this), and every row satisfies
Gt = m w.e. x area x 0.997, the code using water at 997 kg/m3 where the Methods write 1,000. That 0.3% does
not show at the printed precision.

**Departure from the frozen rule.** The rule said "the 24 annual values 2000 to 2023". The three southern
regions (Southern Andes, New Zealand, Antarctic and subantarctic) have 23 hydrological years, 2000.25 to
2023.25. We used all the rows of every regional file. The session record shows the order: the start and
end dates of every file were listed at 03:37:49 UTC, with no other column printed; the departure was written
at 03:38:01, in a run that failed on a syntax error before printing anything; the first values were printed
at 03:38:09. The dates are themselves CSV columns, so "before any value" means before any mass or error
value. **The departure matters.** With the calendar-year files for those three regions, the secondary
reading gives 59 reproduced instead of 67; padded to 24 years with the mean year, 61. The 23-year reading
is the one that matches the paper, and the primary verdict is the same either way. A rule on the window
(end date up to 2023.75) would have treated every region alike; "all rows" kept a 24th row in region 16
that the paper seems not to use (section 4).

## 2. The error level

The Methods say the equations are written at 1 sigma and every number in the text, figures and tables is at
1.96 sigma. The dataset documentation lists `combined_gt_errors` as "glacier change error in Gigatonnes"
with no level, and the v1.0.118 code we read applies no 1.96 factor. So we froze 1.96 as the primary reading
and the stored values as the secondary one.

The deposited error columns are the errors printed in the paper, with no scaling: propagated with the code's
rules, they reproduce 67 of 71 claims, including 387 Gt for the total, 16 Gt/yr for the rate, 23 for each
half, 120 for 2023 and 1.07 mm for the cumulative sea level. The paper calls those errors 95% intervals. We
could not confirm the level independently: neither the dataset documentation nor the WGMS page states it,
the code applies no 1.96 factor, and the spread term in the Methods is a 1-sigma standard error. What is
established is that files and paper carry the same numbers. A user who reads the Methods' 1-sigma equations
and scales by 1.96, as our frozen rule did, gets errors 1.96 times the published ones. **The documentation
should state the level.**

## 3. Results, reading the errors as stored

| Claim | Printed | Ours | Verdict |
|---|---|---|---|
| Global total 2000-2023 | -6,542 ± 387 Gt | -6,542.5 ± 387.0 | reproduced |
| Global rate | -273 ± 16 Gt/yr | -272.6 ± 16.1 | reproduced |
| Sea level rate | 0.75 ± 0.04 mm/yr | 0.752 ± 0.045 | reproduced |
| Cumulative sea level, Table 1 | 18.05 ± 1.07 mm | 18.048 ± 1.068 | reproduced |
| Cumulative sea level, Results | 18 ± 1 mm | 18.048 ± 1.068 | reproduced |
| Cumulative sea level, Discussion | 18.1 ± 0.9 mm | 18.048 ± 1.068 | near miss |
| First half, 2000-2011 | -231 ± 23 Gt/yr | -230.7 ± 23.1 | reproduced |
| Second half, 2012-2023 | -314 ± 23 Gt/yr | -314.5 ± 22.6 | reproduced |
| Increase | 36 ± 10% | 36.3 (error not scored) | reproduced |
| 2023 | -548 ± 120 Gt | -548.0 ± 120.2 | reproduced |
| 2023 sea level | 1.51 ± 0.33 mm | 1.512 ± 0.331 | reproduced |
| 2002-2021 sea level rate | 0.72 ± 0.04 mm/yr | 0.723 ± 0.044 | reproduced |
| Global m w.e. rate | -0.41 ± 0.02 | -0.406 ± 0.023 | reproduced |
| Low latitudes, m w.e./yr | -0.38 ± 0.06 | -0.421 ± 0.066 | not reproduced |
| Low latitudes, Gt/yr | -0.8 ± 0.1 | -0.850 ± 0.155 | near miss |
| Low latitudes, mm | 0.05 ± 0.01 | 0.056 ± 0.010 | near miss |

The other 55 regional cells reproduce, centre and error. `runs/out/score.json` has every cell under both
readings. Four of the five cells that reproduce under the primary reading pass only because their errors are
small enough that 1.96 times them still rounds to the printed digit.

## 4. What does not come back

**Low latitudes (region 16).** Over all 24 rows of the deposited file, 2000.0 to 2024.0, the file gives
-0.421 m w.e./yr and -0.850 Gt/yr. The Gt centre sits on the rounding boundary (0.5004 steps); that cell
misses mainly on its error, 0.155 against 0.1. The m w.e. centre is 10.7% from the printed -0.38.

Over the first 23 rows, 2000.0 to 2023.0, the same file gives -0.3804 ± 0.058 m w.e./yr, -0.787 ± 0.136
Gt/yr and 0.0499 ± 0.009 mm, and the loss since 2000 comes out at 20.1% of the Table 1 mass. **All three
Table 1 cells and the printed -20% reproduce.** The adversarial review found this, and we checked it with our
own code. In the code, the regional series are cut to `[start_year, end_year]` and the global one to
`end_year + 1`. Region 16's hydrological year runs January to December, so its file is identical to its
calendar-year file and, unlike the other regions, ends at 2024.0. So Table 1 most likely shows 2000 to 2022
for this region, the same 23-year length the southern regions have, while the deposited file adds 2023.
We could not run the pipeline, because its configuration is not in the code we read, so this is the
likeliest explanation, not a proven one. It was found after seeing the values and does not change the
score. If it holds, the secondary reading would be 70 of 71. The global calendar file includes region 16's
2023 (2.3 Gt, 1.8 steps of the printed global total), and the global numbers match with it.

**18.1 ± 0.9 mm.** The Discussion gives the cumulative sea level by 2023 as 18.1 ± 0.9 mm. Table 1 gives
18.05 ± 1.07, and the data give 18.048 ± 1.068. The centre 18.1 comes from rounding Table 1's 18.05 a second
time: 18.048 itself rounds to 18.0. The error 0.9 matches 1.068 converted from 95% to 90% (1.068 / 1.96 x
1.645 = 0.896); the blind recount found this and we checked it. The text does not say that this number is at
90%, so the paper gives two different uncertainties for the same quantity.

**36 ± 10%.** The centre reproduces (36.3%). Independent propagation of the two half-rate errors gives
±16.8. Several simple rules land near 10: one half's error over the first-half rate gives 9.8 to 10.0, and
the full-period error x sqrt(2) over the first rate 9.9. The paper doesn't state its rule, so we scored the
centre only. The printed ±10 is smaller than standard propagation gives; the increase is still clearly
positive at ±17.

## 5. Unscored statements

- **Regions that lose more in the second half.** Counted in m w.e./yr there are 14 of 19, as printed. In
  Gt/yr there are 13: Greenland periphery loses 0.27 Gt/yr less in the second half but more per square
  metre, because its area shrinks. The text doesn't say which unit it counts. Five regions slow down in
  m w.e.: Arctic Canada north, Arctic Canada south, Iceland, Scandinavia and, by 0.004, the low latitudes.
  The text names Iceland and Scandinavia.
- **Shares of global loss**, against the global calendar rate: Alaska 22.3%, Canadian Arctic 19.7%,
  Greenland periphery 12.9%, Southern Andes 9.7%, printed 22, 20, 13 and 10. Dividing by the sum of the
  regional losses instead gives Alaska 22.6%, which would round to 23.
- **Years above 400 Gt of loss:** 2019, 2020, 2022 and 2023, four years in the last pentad, as printed.
- **Relative loss since 2000**, against the Table 1 masses: Central Europe -38.8% (printed -39), Caucasus
  -35.5% (-35; within the rounding of its 50 Gt mass), New Zealand -29.2% (-29), Asia North -23.1% (-23),
  Western Canada and USA -22.8% (-23), low latitudes -22.7% over 24 years and -20.1% over 23 (-20); global
  -5.4% ("about 5"). The text says the large regions lost between 2% and 12%; Antarctic and subantarctic
  islands give 1.5% and Southern Andes 12.8%, so neither end rounds to the printed one. South Asia east, a
  small region by the paper's rule (14,942 km2), lost 21.4% and is not in the list.

## 6. Secondary readings declared in advance

- Global from the 19 regional hydrological series: -6,449.7 ± 361.0 Gt as stored (± 707.6 at 1.96), against
  -6,542.5 from the calendar file. The regional files cover 23 or 24 hydrological years that start up to a
  quarter-year apart, so they do not span the same period. This checks the conversion, not a claim.
- Fully correlated annual errors, as stored: ±77.6 Gt/yr on the global rate and ±1,863 Gt on the total,
  against ±16 and ±387 printed. The paper's errors assume independent years, as the code does.

## 7. The second recount

A blind recount got only the paper, the data and code addresses and the published numbers, in a separate
folder, with instructions not to open our files. It wrote its own pre-registration (`blind/PREREG.md`,
SHA-256 `80444ba536a1fd95338a876f2459677e451c1f5b5e80d14962ec209137339bc7`, at 2026-12-03T02:06:26Z) and
pre-registered every reading of the error level, the year selection and the error combination. It got the
same values for every number we both computed, and the same four disagreements. It found that the "14 of
19" holds in m w.e., and that 0.9 is the 90% conversion. Its starting context included an index line saying
that a reproduction project exists, with nothing about this paper. Its tool refused to write its report, so
it returned the text, and we saved it unchanged in `blind/REPORT.md`.

## 8. What our own review corrected

An adversarial review read the first draft (`REPORT.draft.md`) without seeing the blind recount, recounted
all 71 claims with its own code and matched score.json exactly under both readings. It found three blockers
and nine corrections (`REVIEW.md`).
- The draft explained region 16 as "an earlier version of this series". The period explains all of it.
- The draft said region 16 explained the 13 against 14 regions. The unit does; region 16 slows down either
  way.
- The draft stated as proven that the stored errors are at the 95% level. The data only show that they are
  the printed errors.
- It also corrected the count of regions in the misses, the claim that 18.1 rounds either way, the
  statement that no rule gives ±10, the correlated errors (which the draft gave at 1.96), the Alaska share,
  the effect of the southern departure, the description of what was seen before freezing, the region 16
  wording and the number of combined estimates.

We checked the region 16 explanation, the 14 in m w.e., the 0.896 and the order of the southern departure
ourselves. The rest of the review's numbers are its own.

## 9. Not checked

- The full pipeline from the input datasets, the confidence level of those inputs, and the run configuration
  that would settle region 16's period.
- The Nature source-data files and the Extended Data tables, which would need further downloads.

## 10. Files

`claims.json`, `claims.sha256`, `claims.frozen_at.txt` (frozen); `scripts/01_claims.py` (freezing),
`02_recount.py` (score), `03_diagnose.py` and `04_unscored.py` (post-hoc, no effect on the score);
`runs/out/score.json`, `runs/out/unscored.json`, `runs/logs/`; `env/versions.txt`; `REPORT.draft.md`;
`REVIEW.md` with `review/`; `blind/`. Not redistributed: the dataset, the article and its table, the authors'
code. Note that `04_unscored.py` divides shares by the sum of regional losses; section 5 uses the global rate.
