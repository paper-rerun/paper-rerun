# Blind recount: GlaMBIE Team, Nature 639, 382-388 (2025)

Folder: `E:\Ciencia\noturno\2025-glambie-cego`. Done 2026-12-03 UTC, CPU only, `nice -n 19`, Python stdlib with `python -I`. I read the repository code but never ran it.

## Bottom line

The public WGMS result files reproduce all of these, with their uncertainties:
- every headline global number;
- 18 of 19 regional rows of Table 1, in all three columns.

The reading that does it was fixed before I opened any CSV: years independent, stored errors already at 95%.

What doesn't reproduce:
- **Low latitudes (Table 1).** The paper's own values for this region agree with each other but not with the file. The likely cause is a different version of that one region.
- **The ±10% on the 36% increase.** Standard propagation gives ±17%.
- **"18.1 ± 0.9 mm" (Discussion).** It conflicts with Table 1's "18.05 ± 1.07".
- **"14 of 19".** It holds only with specific (m w.e.) rates; in Gt it is 13. The text names 2 of the 5 regions that slowed.

## PREREG

- `PREREG.md` sha256 `80444ba536a1fd95338a876f2459677e451c1f5b5e80d14962ec209137339bc7`, frozen 2026-12-03T02:06:26Z.
  - `PREREG.sha256` passes `sha256sum -c`; LF endings.
  - Timestamp is in `PREREG.timestamp`. PREREG was not edited afterwards.
- Inputs:
  - **Data zip:** sha256 `f2e615a2598229396ab7e262b3a5d66c1b7acce999c93d3c5d3a884418546265`, 771,652 bytes, results "final version 2024-07-16".
  - **Code:** Zenodo 10.5281/zenodo.14186227 is release v1.0.118 (2024-11-19). I cloned tag v1.0.118, commit 7a7b232.
  - **Paper:** nature.com HTML.

## Readings tried

- **Year selection, regional:**
  - Y-A: label = start year.
  - Y-B: label = end year, so the NH year "2000" runs Oct 1999 to Sep 2000.
  - By the pre-registered "24 rows" rule, Y-B is primary for NH. The SH files have only 23 rows under both selections.
- **Error combination:**
  - E1: independent, sqrt(sum e²), divided by N for a rate.
  - E2: fully correlated.
- **Confidence level:**
  - C95: stored errors are 95%.
  - C68: stored errors are 1σ, multiplied by 1.96.
- **Specific rate:**
  - S1: mean of the annual m w.e. values.
  - S2: area-weighted.
- Each global number was tested under 4 error readings. Each regional number was tested under 2 selections × 4 error readings, plus a calendar-year variant.
- Primary reading: E1 + C95 (+ Y-B, S1).
  - This is what the code does: `derivative_to_cumulative(calculate_as_errors=True)`, and `get_total_trend` = sqrt(Σe²)/N.
  - A comment in `data_catalogue.py` says the errors are computed at 95%.
- E2 and C68 never matched any number.

## Number table (primary reading)

MATCH = equal at the printed precision. NEAR = off by one unit in the last printed digit.

| # | Quantity | Printed | Mine | Verdict |
|---|---|---|---|---|
| 1 | Global total 2000-2023 | -6,542 ± 387 Gt | -6,542.5 ± 387.0 | MATCH |
| 1 | Global rate | -273 ± 16 Gt/yr | -272.6 ± 16.1 | MATCH |
| 1 | Global rate in sea level | 0.75 ± 0.04 mm/yr | 0.752 ± 0.045 | MATCH |
| 1 | Global cumulative | 18 ± 1 mm (Table 1: 18.05 ± 1.07) | 18.048 ± 1.068 | MATCH |
| 1 | Global specific rate | -0.41 ± 0.02 m w.e./yr | -0.406 ± 0.023 | MATCH |
| 2 | First half (2000-2011) | -231 ± 23 Gt/yr | -230.7 ± 23.1 | MATCH |
| 2 | Second half (2012-2023) | -314 ± 23 Gt/yr | -314.5 ± 22.6 | MATCH |
| 2 | Increase | 36% | 36.3% | MATCH |
| 2 | Increase uncertainty | ±10% | ±16.8% (ratio, independent, 95%) | MISMATCH (F2) |
| 3 | 2023 | -548 ± 120 Gt; 1.51 ± 0.33 mm | -548.0 ± 120.2; 1.512 ± 0.332 | MATCH |
| 3 | Years above 400 Gt of loss | 4, all in 2019-2023 | 2019 (-413), 2020 (-405), 2022 (-460), 2023 (-548) | MATCH |
| 4 | 2002-2021 | 0.72 ± 0.04 mm/yr | 0.723 ± 0.044 | MATCH |
| 5 | Discussion, by 2023 | 18.1 ± 0.9 mm | 18.048 ± 1.068 | value NEAR, error MISMATCH (F3) |
| 6 | Table 1, regions 1-15 and 17-19 (108 numbers: 3 columns × value and error) | as printed | — | all MATCH |
| 6 | Table 1, region 16 Low latitudes | -0.38 ± 0.06 m w.e./yr; -0.8 ± 0.1 Gt/yr; 0.05 ± 0.01 mm | -0.421 ± 0.066; -0.850 ± 0.155; 0.056 ± 0.010 | MISMATCH / NEAR (F1) |
| 6 | Table 1, global row | -0.41 ± 0.02; -273 ± 16; 18.05 ± 1.07 | see rows above | MATCH |
| 6 | Table 1, global area | 705,221 ± 11,631 km² | 705,221 ± 11,632 | MATCH |
| 7 | Shares: Alaska / Canadian Arctic / Greenland periphery | 22 / 20 / 13% | 22.3 / 19.7 / 12.9% | MATCH |
| 7 | Share: Southern Andes | 10% | 9.3% (hydrological total over global); 9.6% (calendar) | NEAR / MATCH |
| 7 | Regions losing more in the second half | 14 of 19 | 13 in Gt; 14 in m w.e. | post-hoc MATCH, m w.e. only (F4) |
| 7 | Relative loss: Central Europe, Caucasus, New Zealand, Asia North, Western Canada and USA | -39, -35, -29, -23, -23% | -38.8, -35.5, -29.2, -23.1, -22.8% | MATCH (Caucasus: NEAR on hydrological years, MATCH on calendar) |
| 7 | Relative loss: Low latitudes | -20% | -22.7% | MISMATCH (same cause as F1) |
| 7 | Relative loss: large regions | 2% to 12% | 1.47% to 12.8% | NEAR at both ends (F5) |
| 7 | Relative loss: global | about 5% | 5.4% | MATCH |
| extra | Greenland periphery + Antarctic periphery | -53 ± 11 Gt/yr | -53.3 ± 11.3 (calendar 2000-2023) | MATCH (post-hoc, 3 variants tried) |
| extra | Shares of observed sea-level rise; 2.27 m w.e. ≈ 1,602 Gt ≈ 4.4 mm | as printed | consistent | MATCH (arithmetic inside the paper) |

How the regional Table 1 numbers are built:
- Source: the hydrological-year files, mean of the annual values.
- NH regions and Low latitudes have 24 years.
- SH regions (17, 18, 19) have 23 years, 2000.25 to 2023.25. Their cumulative mm is the sum of those 23 years.
- Computing it as rate × 24 breaks the match (Southern Andes: 1.76 against 1.68 printed).

## Findings, from most to least certain

**F0 (fact, certain). The headline numbers reproduce.**
- The setup that reproduces them:
  - global = `calendar_years/0_global.csv`, years 2000-2023;
  - regional = `hydrological_years/*.csv`.
- The global file equals the sum of the 19 regional calendar files exactly: changes match to 0.0000 Gt, and the errors equal the quadrature sum.
- The `*_errors` columns are 95% intervals:
  - C68 never matches and C95 matches about 130 numbers.
  - The dataset's .md files don't say this.

**F1 (fact; interpretation likely). Low latitudes in Table 1 doesn't match the file.**
- File: -0.421 m w.e./yr, -0.850 Gt/yr, 20.4 Gt in total, which is 22.7% of the mass in 2000.
- Paper: -0.38, -0.8, 0.05 mm, -20%. These agree with each other: 0.05 × 362.5 / 90 = 20.1%.
- Hydrological and calendar years are the same for this region (Jan-Dec), so year type isn't the cause.
- No column gives -0.38: the combined series equals the demdiff+glaciological group, the only group in this region.
- Other windows don't give it either: 2000-2019 gives -0.425, 2001-2023 gives -0.446.
- My reading: the table probably comes from an earlier processing of region 16. I could not confirm this, so it is not established as an author error. Effect on the global total: under 0.1 Gt/yr.

**F2 (fact; reason unknown). The ±10% on the 36% increase.**
- Ratio propagation with the paper's own half-period errors, independent, at 95%, gives ±16.8%.
- Post-hoc I tried 8 formulas:

  | Formula | Result |
  |---|---|
  | Ratio, 1σ | 8.6 |
  | Difference / first-half rate, 95% | 14.0 |
  | Difference / first-half rate, 1σ | 7.1 |
  | Relative error of the first-half rate alone | 10.0 |
  | Second-half error / first-half rate | 9.8 |
  | Mean of the two errors / first-half rate | 9.9 |
  | Fully correlated | 3.8 |

- The formulas that land near 10 use one half's error only. With 8 tries, that hit could be chance.
- Methods doesn't give the formula. The increase is still significant at ±17%.

**F3 (fact). Discussion "18.1 ± 0.9" vs Table 1 "18.05 ± 1.07".**
- The file gives 18.048 ± 1.068.
- 18.1 comes from rounding the printed 18.05 a second time, half-up. Rounding 18.048 directly gives 18.0.
- ±0.9 equals the 95% error converted to 90% (1.068 / 1.96 × 1.645 = 0.896). Nothing in the text labels it as 90%.
- No other window or sum gives 0.9: the sum of the hydrological regions gives ±0.97 to 1.00, and 2001-2023 gives ±1.02.
- So the paper reports two different uncertainties for the same quantity.

**F4 (fact). "14 of 19".**
- Comparing Gt/yr between the halves gives 13 regions with more loss. This holds for both year selections and for calendar years.
- Comparing m w.e./yr gives 14. Greenland periphery flips because its area shrinks 0.82%/yr: -35.23 vs -34.95 Gt/yr, but -0.44 vs -0.46 m w.e./yr.
- The 5 regions that slowed, in m w.e.:
  - Arctic Canada north;
  - Arctic Canada south;
  - Iceland;
  - Scandinavia;
  - Low latitudes (a near tie: -0.423 vs -0.419, and the same region as F1).
- The text names only Iceland and Scandinavia.
- This match came post-hoc, from the second unit I tried.

**F5 (fact, minor). Relative-loss wording.**
- **Range ends:** Antarctic is 1.47%, which rounds to 1% (the abstract's "2%" inherits this). Southern Andes is 12.8-13.2%, which rounds to 13%, not 12%.
- **South Asia east is left out.** It is small by the paper's own rule (14,942 km²) and lost 21.4%, more than Low latitudes, yet it is not in the list.
- **Small regions outside both statements:** Iceland (5.9%) and Scandinavia (14.4%) are small regions covered by neither statement.

**F6 (fact, minor). Documentation vs files.**
- **Missing confidence level:** the .md files don't state the confidence level of the errors.
- **Uneven row counts:**
  - SH hydrological files have 23 rows (2000.25-2023.25).
  - NH has 24 rows (1999.75-2023.75).
  - The calendar files have 24 rows everywhere, including an SH 2023.0-2024.0 row that no public SH hydrological year covers.
- **Probable cause:** as I read the v1.0.118 shift code (nearest grid point), 23 SH hydrological years would map to calendar years ending at 2023.0. So the public SH hydrological files were probably cut at 2024.0 after processing. This is a guess; I didn't run the code.
- **What follows:**
  - For regions 17-19, Table 1's "2000 to 2023" covers 23 years.
  - The global 2023 value (-548 Gt) includes about -111 Gt of SH calendar-2023 values that can't be traced back to the public hydrological files.
- **Water density:** `combined_gt` = mwe × area × 0.997/1000 in every row. The code uses water at 997 kg/m³; Methods says 1 m w.e. = 1,000 kg/m². The difference is 0.3%, invisible at the printed precision.
- **Data quality:** there are no NaN or inf values in any `combined_*` column, and no gaps.
- **Areas:** the Table 1 areas equal the code's area model at t = 2000.0 (for example Alaska: 86,725 × 1.0384 = 90,055).

**F7. Arithmetic inside the paper is consistent.**
- 6,542 / 362.5 = 18.05.
- 548 / 362.5 = 1.51.
- The regional Gt/yr values sum to -270.4 (hydrological years) against -273 global (calendar years), as the caption warns.
- The masses sum to 121,731 against 121,728 printed (rounding).

## Not checked

- **Mass in 2000:** it is not in the files, so I used the printed values for the relative losses.
- **Observation-method counts (g/D/A/G/H):** not checked.
- **Extended Data tables and figures:**
  - "18% more than Greenland" needs the Greenland value in Gt;
  - "-17 ± 1 small regions vs AR5" and "-203 ± 11 large regions" need the comparison period and set of regions;
  - my first guess for the large regions over 2000-2023 sums to -238.5, so the paper uses a different set or period.
- **Nature Source Data files:** not downloaded.
- **Full pipeline from the inputs:** not rerun. The rules forbid running downloaded code, and reimplementing the pipeline was out of scope.

## Blindness

- I opened nothing under `E:\Ciencia` outside my folder.
- I consulted no reproductions, no paper-rerun material, no transcripts and no memory files.
- Unavoidable exposure: the harness loaded the user's global instruction files and memory index into my context at startup. The index has one line saying a reproduction project exists in E:\Ciencia, with no GlaMBIE results.
- `E:\Ciencia\issues` appears as a working directory; I didn't open it.

## Post-hoc (departures from PREREG)

1. The "24 rows" rule couldn't be met for SH, so I used all 23 rows.
2. Added after seeing the results:
   - the m w.e. variant of "14 of 19";
   - 8 formulas for the ±10%;
   - the candidates for 0.9 mm;
   - the Greenland + Antarctic aggregates;
   - the water-density check;
   - the calendar-year variants.

## Files are in `E:\Ciencia\noturno\2025-glambie-cego\`
- PREREG.md
- PREREG.sha256
- PREREG.timestamp
- scripts\html2text.py
- scripts\recount.py
- scripts\compare.py
- scripts\posthoc.py
- runs\out\recount.json
- runs\out\compare.txt
- runs\out\posthoc.txt
- runs\out\article.txt
- runs\out\table1.txt
- runs\logs\recount.log, compare.log, posthoc.log
- Downloads in dl\ (zip and extraction, paper HTML, code clone, zenodo.json)

The import also left a `scripts\__pycache__` folder in my own folder.
