# Reproduction report: Community estimate of global glacier mass changes from 2000 to 2023 (GlaMBIE)

**Draft. No blind recount or adversarial review yet. Not published.**

- Paper: The GlaMBIE Team, *Community estimate of global glacier mass changes from 2000 to 2023*, Nature 639, 382-388 (2025), doi:10.1038/s41586-024-08545-z. Open access, CC BY 4.0. Values read from the Nature HTML and its Table 1 page on 2026-12-02.
- Data: GlaMBIE Dataset 1.0.0, doi:10.5904/wgms-glambie-2024-07, `https://wgms.ch/downloads/GlaMBIE_Data_DOI_10.5904_wgms-glambie-2024-07.zip`. 771,652 bytes, sha256 `f2e615a2598229396ab7e262b3a5d66c1b7acce999c93d3c5d3a884418546265` (recorded by us; the WGMS page publishes no checksum). Rights: "Open access under requirement of correct citation", no named licence, so we redistribute none of it.
- Code consulted for the rules: `earthwave/glambie` at tag v1.0.118 (commit 7a7b2321), the version the paper cites through Zenodo 14186227.
- Target: 71 claims, Table 1 (all 19 regions and the global total, three columns) and 11 numbers from the text. Frozen in `claims.json`, SHA-256 `969642161cd8218553b69b722edb55443f7b0e56d427bbb258638bb52985fe6b`, at 2026-12-02T00:36:56-03:00, before the zip was downloaded.
- Verdict: **Not reproduced under the rule we froze, and that says more about our rule than about the paper.** The frozen primary reading multiplied the stored errors by 1.96, because the dataset documentation does not give their confidence level. Every one of those errors then comes out 1.96 times too large: 5 of 71 reproduce, 8 are near misses and 58 are not reproduced. The secondary reading we declared in advance takes the errors as stored. It gives 67 reproduced, 3 near misses and 1 not reproduced, and all of the misses come from the files of two regions or from one sentence of the text. Every central value in the paper except the low-latitudes row comes back from the deposited series.
- Date: 2026-12-02
- Hardware: Ryzen 9 3900X, CPU only. Python standard library, seconds.

## 1. What this run is

GlaMBIE combines 233 regional estimates from four observation methods into one annual series per region
and a global series, and the paper reports the totals. We did not redo the combination. We recomputed the
published numbers from the combined series the team deposited at WGMS, using the aggregation rules in the
Methods and in the code: regional and global rates are means of the annual values, cumulative changes are
sums, rate errors are sqrt(sum of squared annual errors) / number of years (`get_total_trend`), cumulative
errors are sqrt(sum of squared annual errors) (`derivative_to_cumulative`), sea level is Gt / 362.5.
Regions use the hydrological-year files and the global total the calendar-year file, as the Table 1
footnote says.

**Departure from the frozen rule.** The rule said "the 24 annual values 2000 to 2023". The three southern
regions (Southern Andes, New Zealand, Antarctic and subantarctic) have 23 hydrological years, 2000.25 to
2023.25. Before reading any value, from the dates alone, we used all the rows of every regional file. The
global file has exactly 24.

## 2. The error level

The Methods say the equations are written at 1 sigma and every number in the text, figures and tables is
at 1.96 sigma. The dataset documentation lists `combined_gt_errors` as "glacier change error in
Gigatonnes" with no level, and the v1.0.118 code we read applies no 1.96 factor. So we froze 1.96 as the
primary reading and the stored values as the secondary one.

The data settle it. Our errors under the primary reading are exactly 1.96 times the stored ones, and the
stored ones reproduce the printed errors: 387 Gt for the total, 16 Gt/yr for the rate, 23 for each half,
120 for 2023, 1.07 mm for the cumulative sea level. **The deposited error columns are already at the 95%
level.** The documentation should say so. A user who follows the Methods, which present the equations
at 1 sigma, would scale them a second time, as we did.

## 3. Results, reading the errors as stored

Every regional and global centre matches except one region, and every error matches except the two cases
below.

| Claim | Printed | Ours | Verdict |
|---|---|---|---|
| Global total 2000-2023 | -6,542 ± 387 Gt | -6,542.5 ± 387.0 | reproduced |
| Global rate | -273 ± 16 Gt/yr | -272.6 ± 16.1 | reproduced |
| Sea level rate | 0.75 ± 0.04 mm/yr | 0.752 ± 0.045 | reproduced |
| Cumulative sea level, Table 1 | 18.05 ± 1.07 mm | 18.048 ± 1.068 | reproduced |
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

The other 56 regional cells reproduce. `runs/out/score.json` has every cell under both readings.

## 4. What does not come back

**Low latitudes (region 16).** The file gives -0.421 m w.e./yr and -0.850 Gt/yr, about 10% more loss
than the printed -0.38 and -0.8. The printed pair is consistent with itself, and so is ours, so this is
not a unit slip. The region has one data group (DEM differencing with glaciological variability), and its
hydrological and calendar-year files are identical, so neither the year type nor the combination explains
it. The same region accounts for two more differences: the text says 14 of 19 regions lost more in the
second half, and we count 13, because region 16 loses 0.15 Gt/yr less; and the text lists the low
latitudes at -20% of their 2000 mass, where the file gives -22.7%. The global series includes this region
and the global numbers match, but its share is too small to show. The likeliest reading is that Table 1
and the text used an earlier version of this one regional series. We could not test that.

**18.1 ± 0.9 mm.** The Discussion gives the cumulative sea level by 2023 as 18.1 ± 0.9 mm. Table 1 gives
18.05 ± 1.07, and the data give 18.048 ± 1.068. The centre rounds either way; the error differs.

**36 ± 10%.** The centre reproduces (36.3%). We found no propagation that gives ±10: independent errors
on the two half-rates give ±16.8, the difference of the rates over the first rate ±14.0, the second-half
error alone ±9.8, and independent errors at 1 sigma ±8.6. The rule is not stated, and we did not score it.

## 5. Unscored statements

- Shares of the regional loss: Alaska 22.6% (printed 22), Canadian Arctic 20.0% (20), Greenland periphery
  13.1% (13), Southern Andes 9.5% (10).
- Years above 400 Gt of loss: 2019, 2020, 2022 and 2023, four years, all in the last pentad, as printed.
- Regions that slowed down: besides Iceland and Scandinavia, which the text names, the files show Arctic
  Canada north (+6.5 Gt/yr) and south (+2.9), Greenland periphery (+0.3) and the low latitudes (+0.15)
  losing less in the second half. The text names only two, and its count of 14 is consistent with four
  exceptions plus the low latitudes behaving as in the table.
- Relative loss since 2000, against the Table 1 masses: Central Europe -38.8% (printed -39), Caucasus
  -35.5% (-35), New Zealand -29.2% (-29), Asia North -23.1% (-23), Western Canada and USA -22.8% (-23),
  low latitudes -22.7% (-20); global -5.4% ("about 5"). The text says the large regions lost between 2%
  and 12%; Southern Andes gives 12.8% and Antarctic and subantarctic islands 1.5%.

## 6. Secondary readings declared in advance

- Global from the 19 regional hydrological series: -6,449.7 ± 707.6 Gt as the primary-level sum, against
  -6,542.5 from the calendar file. The regional files cover 23 or 24 hydrological years that start up to a
  quarter-year apart, so they do not span the same period; this is a check of the conversion, not a claim.
- Fully correlated annual errors: ±152 Gt/yr on the global rate and ±3,651 Gt on the total, against ±16
  and ±387 printed. The paper's errors assume independent years, as the code does.

## 7. Files

`claims.json`, `claims.sha256`, `claims.frozen_at.txt` (frozen); `scripts/01_claims.py` (freezing),
`02_recount.py` (score), `03_diagnose.py` and `04_unscored.py` (post-hoc, no effect on the score);
`runs/out/score.json`, `runs/out/unscored.json`, `runs/logs/`; `env/versions.txt`. Not redistributed: the
dataset, the article and its table, the authors' code.
