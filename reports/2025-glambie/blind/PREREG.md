# PREREG: blind recount of GlaMBIE (Nature 639, 382-388, 2025)

Written before any CSV value was opened. Read so far: the article HTML (main text, Methods,
Table 1 page), the zip's two .md files, the zip file list, and the code at tag v1.0.118
(Zenodo 10.5281/zenodo.14186227 resolves to v1.0.118, commit 7a7b232, 2024-11-19).

## Inputs

- Data: `GlaMBIE_Data_DOI_10.5904_wgms-glambie-2024-07.zip`, sha256 f2e615a2...546265, folder
  `glambie_results_20240716/`.
  - `hydrological_years/<n>_<region>.csv`: columns start_dates, end_dates, glacier_area,
    combined_gt, combined_gt_errors, combined_mwe, combined_mwe_errors, plus per data group.
  - `calendar_years/<n>_<region>.csv` and `calendar_years/0_global.csv`: same combined columns.
- Paper-side constants used only where no file holds the value: Table 1 "Mass in 2000 (Gt)"
  (for relative losses), ocean area 362.5e6 km2 (Methods; code constant OCEAN_AREA_IN_KM2).

## Unit conversions

- Sea-level equivalent: mm = -Gt / 362.5 (1 Gt over 3.625e14 m2 of ocean = 1/362.5 mm).
- 1 m w.e. over 1 km2 = 0.001 Gt. Used only as a cross-check of the files.

## Year selection

- Global numbers: `calendar_years/0_global.csv`, rows with start_date >= 2000.0 and
  end_date <= 2024.0 (24 calendar years 2000..2023 expected). Year label = floor(start_date).
- Regional numbers (Table 1 says regional = hydrological years): `hydrological_years/*.csv`.
  Two candidate selections, because a "2000" hydrological year can be read two ways:
  - Y-A: rows with start_date >= 2000 and start_date < 2024 (NH year 2000.75-2001.75 is first).
  - Y-B: rows with end_date > 2000 and end_date <= 2024 (NH year 1999.75-2000.75 is first).
  Primary: whichever gives 24 rows per region; if both do, Y-A is primary (label = start year,
  matching the global calendar file), Y-B reported as alternative.
- Halves: 2000-2011 (12 years) and 2012-2023 (12 years), same selection rule.
- 2002-2021: global calendar years 2002..2021 inclusive (20 years).

## Aggregates

- Total over a period: sum of annual combined_gt.
- Mean rate: total / number of years.
- Specific rate (m w.e./yr): S1 = mean of annual combined_mwe (primary); S2 = total Gt * 1000 /
  sum over years of glacier_area (area-weighted), alternative.
- Cumulative SLE: -total / 362.5.

## Error readings (all pre-registered; all will be reported)

Error combination over years:
- E1 (primary): years independent. Total err = sqrt(sum e_i^2); rate err = that / N.
  This is what the code does (`derivative_to_cumulative(calculate_as_errors=True)`,
  `get_total_trend(calculate_as_errors=True)` = sqrt(sum e^2)/N).
- E2: years fully correlated. Total err = sum e_i; rate err = mean e_i.

Confidence level of stored errors (not stated in the .md files):
- C95 (primary): stored errors are already 95% (code comment in data_catalogue.py: "times 1.96
  as we calculate sigma-2 uncertainties (95%)"; area 5% applied on top). Printed = stored.
- C68: stored errors are 1 sigma; printed = 1.96 x stored.
Choice rule: the primary reading is E1+C95, fixed now. If it fails and another reading matches,
I report the match with the count of readings tried (4 combinations E x C, x 2 year selections
for regional numbers), and call it post-hoc.

Ratios: increase % = (r2/r1 - 1) * 100; error by first-order propagation of independent errors:
err% = (r2/r1) * sqrt((e1/r1)^2 + (e2/r2)^2) * 100, with e1, e2 from the reading in use.

Regional to global error: sqrt(sum regional err^2) (Methods eq.), used as a cross-check of the
global file.

## Numbers and their definitions

1. Global 2000-2023: total Gt (E1/E2), rate Gt/yr, mm/yr = rate/362.5, cumulative mm = total/362.5.
   Printed: -6,542 +- 387 Gt; -273 +- 16 Gt/yr; 0.75 +- 0.04 mm/yr; 18 +- 1 mm.
2. Halves (global calendar): -231 +- 23 and -314 +- 23 Gt/yr; increase 36 +- 10 %.
3. 2023 (global calendar row 2023.0-2024.0): -548 +- 120 Gt; 1.51 +- 0.33 mm.
4. 2002-2021 global rate in mm/yr: 0.72 +- 0.04.
5. 18.1 +- 0.9 mm by 2023. Candidates: (a) same as item 1 cumulative mm with one more digit;
   (b) sum of regional hydrological totals / 362.5 with quadrature of regional errors;
   (c) the C68 reading divided differently. Report whichever (if any) gives 0.9, and flag
   that 0.9 vs 1.07 (from 387 Gt) is an internal inconsistency candidate.
6. Table 1, per region (hydrological years) and global (calendar): specific rate m w.e./yr (S1),
   rate Gt/yr, cumulative SLE mm, each with error under E1+C95 (primary) and the alternatives.
   Also checked: Area in 2000 vs code area model rgi6*(1 + (2000 - ref_year)*change/100)
   (code region constants), and glacier_area in the files for the year containing 2000.
7. - Regional shares: regional total / global total (calendar), and alternative / sum of regional
     hydrological totals. Canadian Arctic = regions 3 + 4.
   - "14 out of 19": count regions whose 2012-2023 mean rate is more negative than 2000-2011.
     Also list the regions that slowed (paper names Iceland and Scandinavia; 19 - 14 = 5 though).
   - Years above 400 Gt loss: global calendar years with combined_gt < -400; paper says 4, all in
     2019-2023.
   - Relative loss since 2000: regional hydrological total / Table 1 Mass in 2000; global =
     global total / 121,728 Gt. Small regions (area <= 15,000 km2) vs large (> 15,000 km2) split
     by Table 1 area.

## Other checks

- Files: number of rows, year coverage per region, NaN/inf, gaps, whether the documented
  columns exist, whether global calendar = sum of 19 regional calendar files (changes) and
  sqrt(sum err^2) (errors), whether combined_gt ~= combined_mwe * glacier_area / 1000.
- Internal consistency of the paper: 273*24 vs 6542; 6542/362.5 vs 18.05; 273/362.5 vs 0.75;
  548/362.5 vs 1.51; Table 1 regional Gt sum vs global; abstract "2% to 39%" vs main text.

## Tolerance

- MATCH: my value, rounded to the printed number of decimals, equals the printed value.
- NEAR: differs by exactly one unit in the last printed digit (rounding / version noise).
- MISMATCH: anything else. Then I look first for a bug of mine (year type, boundaries, N years,
  error propagation, confidence level, rounding, data version) before anything else.
