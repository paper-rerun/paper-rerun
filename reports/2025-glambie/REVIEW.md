# Adversarial review of REPORT.md (GlaMBIE, Nature 639, 382-388)

Reviewer read: REPORT.md, claims.json (sha256 verified, 9696...fe6b), the paper text and Table 1, the code under `code/`, scripts 01-04, `runs/`, and the zip (sha256 verified, f2e6...6265, 771,652 bytes). Nothing under `2025-glambie-cego` was opened.

Review scripts, written from the paper and the data docs without copying scripts/02-04, all stdlib, run with `nice -n 19 python -I`:

- `review/r01_recount.py` (log `r01_recount.log`): recounts all 71 claims under both readings and diffs against `runs/out/score.json`.
- `review/r02_checks.py` (log `r02_checks.log`): file anomalies, the southern-region departure, region 16 variants, second-half counts, relative losses, the 36 ± 10% and 18.1 ± 0.9 candidates.
- `review/r03_region16_and_shares.py` (log `r03_region16_and_shares.log`): region 16 over 23 years, and the regional shares with different denominators.

The independent recount agrees with score.json to 0.0 on every value and every verdict, under both readings: 67 / 3 / 1 as stored, 5 / 8 / 58 at x1.96. The arithmetic of the draft is sound. What follows are problems in what the draft says about the numbers.

Labels: BLOCKER = a published claim is wrong or unsupported. CORRECTION = wrong, but no conclusion changes. NOTE = worth fixing or adding. [computed] = backed by a review script, [reasoned] = argument only.

---

## BLOCKERS

### B1. Region 16: the "earlier version" hypothesis is unsupported, and a simple period explanation fits all of it [computed]

Sentence (section 4): "The likeliest reading is that Table 1 and the text used an earlier version of this one regional series. We could not test that."

Evidence:
- Summarising the deposited region 16 file over 23 years, 2000.0-2023.0 (dropping the last row, 2023.0-2024.0), reproduces all three Table 1 cells, centre and error, as stored (`r03`):
  - m w.e./yr: -0.3804 ± 0.0582 against -0.38 ± 0.06 (0.04 and 0.18 steps)
  - Gt/yr: -0.7869 ± 0.1364 against -0.8 ± 0.1 (0.13 and 0.36 steps)
  - mm: 0.0499 ± 0.0087 against 0.05 ± 0.01 (0.01 and 0.13 steps)
  - relative loss: -20.1% of 90 Gt against the printed -20%.
  One choice of period matches four printed numbers. Dropping the first year instead (2001-2023) does not (-0.446, -0.903; `r03`).
- A mechanism fits the files. The southern hydrological files end at 2023.25 (23 rows), the northern at 2023.75 (24 rows). The region 16 "hydrological" file is identical to its calendar-year file (`r02`, true on all shared columns) and runs to 2024.0. Any window ending at or before 2023.75 keeps 24 northern, 23 southern and 23 tropical years. In the code, the global aggregation cuts at `end_year + 1` with the comment "plus one to include until the end of the year" (`processing/process_global_results.py` l.47-49), while the regional run uses `desired_time_span=[start_year, end_year]` with no +1 (`process_regional_results.py` l.66). That makes it plausible that the paper's regional series for region 16 ends at 2023.0 while the deposited hydrological file is a copy of the calendar-year file. [reasoned from code; the full pipeline and its configs are not in `code/`, so it was not run]
- The "earlier version" reading is in tension with the global total. A region 16 series with about 10% less loss over 24 years differs by about 2 Gt in cumulative terms. The deposited global total, which includes region 16's 2023 row (-2.30 Gt), matches the printed -6542 at 0.47 steps. Without that row it would be -6540.17, a 1.8-step miss (`r03`). So the draft's line "its share is too small to show" is also wrong: at a 1 Gt step, 2 Gt shows.
- The WGMS landing page (https://wgms.ch/data_glambie/, fetched 2026-12-02) lists a single version, "Release date: 2024-07-16", with no change log. The paper was received on 2024-07-17. No earlier deposited version is available to test against.

What the text should say: "Low latitudes, region 16: summed over all 24 rows of the deposited file (2000.0-2024.0), the row does not reproduce. Over 23 rows (2000.0-2023.0), the same span the three southern regions have, all three cells and the printed -20% reproduce. The deposited hydrological file for this region is identical to its calendar-year file and runs one year longer than the other tropical/southern windows; we think Table 1 used the 23-year series. This explanation is post hoc (we chose the period after seeing the values) and was not part of the frozen rule, so the scored verdict stands." Drop "earlier version".

### B2. "13 vs 14 regions is explained by region 16" is wrong [computed]

Sentence (section 4): "the text says 14 of 19 regions lost more in the second half, and we count 13, because region 16 loses 0.15 Gt/yr less". Also section 5: "its count of 14 is consistent with four exceptions plus the low latitudes behaving as in the table."

Evidence (`r02`, section 4):

| Series | Metric | Regions with more loss in 2012-2023 | Not increased |
|---|---|---|---|
| hydrological | Gt | 13 | 3, 4, 5, 6, 8, 16 |
| hydrological | m w.e. | **14** | 3, 4, 6, 8, 16 |
| calendar | Gt | 13 | 3, 4, 5, 6, 8, 16 |
| calendar | m w.e. | **14** | 3, 4, 6, 8, 16 |

Comparing specific rates (m w.e./yr), which is what the sentence in the paper sits next to, gives exactly 14 from the deposited files. Greenland periphery is the swing region: +0.273 Gt/yr (less loss) but more loss in m w.e. because its area shrinks. Region 16 does not increase under any variant: 24 years (-0.927 → -0.773 Gt/yr; -0.423 → -0.419 m w.e.) or 23 years (-0.927 → -0.634 Gt/yr). So region 16 can't be what turns 13 into 14.

The list of regions that slowed down (section 5) depends on the metric too. In m w.e. it is Arctic Canada north and south, Iceland, Scandinavia and the low latitudes. Greenland drops out.

What the text should say: "Counting by Gt/yr we find 13 of 19; counting by m w.e./yr we find 14, as printed. The text doesn't say which. Region 16 slows down under either count."

### B3. "The deposited error columns are already at the 95% level" is stated as proven, and it isn't [computed + reasoned]

Sentence (section 2, in bold): "**The deposited error columns are already at the 95% level.**" Also the verdict: "Every one of those errors then comes out 1.96 times too large."

What the data prove: the stored errors, propagated with the code's rules, equal the printed errors (67 of 71 claims, and every error except region 16's and the 18.1 ± 0.9). That shows the files and the paper carry the same numbers. It does not show what confidence level those numbers are at.

- The paper's only statement is the Methods line saying equations are at 1σ and results are "reported at the 1.96σ level (that is, 95% confidence interval)". No figure, table or text gives a 1σ value that could be compared against.
- The code under `code/` has no 1.96, no "sigma" and no "confidence" anywhere (`grep -rn -i "1\.96\|sigma\|confidence"`: no hits). Its error paths only sum in quadrature and divide by N (`util/timeseries_helpers.py` l.576).
- By the Methods' own equation, the ensemble-spread term is a standard error, s.d./sqrt(N), which is a 1σ quantity. The combined errors therefore sit at 95% only if the contributors' input errors were reported at 95% and the spread term was scaled somewhere outside `code/`. Neither can be checked from the deposit. The input docs (`GlaMBIE_INPUT_DATASETS_INFO.md`) say only "uncertainties on glacier change", and the WGMS page states no level.
- So "the files store 1σ and the paper printed them as if they were 95%" can't be ruled out from what is deposited. It also can't be shown. Both readings agree that the files and the paper carry the same numbers.

What the text should say: "The deposited error columns are the errors printed in the paper, with no scaling: propagated with the code's rules, they reproduce 67 of 71 claims. The paper calls those errors 95% intervals. We could not confirm the level independently: neither the dataset documentation nor the WGMS page states it, the code we read applies no 1.96 factor, and the spread term in the Methods is a 1σ standard error. A user who reads the Methods' 1σ equations and scales by 1.96, as our frozen rule did, gets errors 1.96 times the published ones. The documentation should state the level." Change "1.96 times too large" to "1.96 times the published errors".

---

## CORRECTIONS

### C1. Headline arithmetic [computed]

- "all of the misses come from the files of two regions or from one sentence of the text": as stored, the four misses are the three region 16 cells and the Discussion's 18.1 ± 0.9. That is **one** region, not two.
- "Every central value in the paper except the low-latitudes row comes back": the centre of 18.1 ± 0.9 misses too (18.048 against 18.1, 0.518 steps; `r01`). And the region 16 Gt centre misses only by 0.0004 steps (-0.85004, 0.5004 steps).
- Section 3, "every error matches except the two cases below": three error cells miss: region 16 m w.e. (0.61 steps), region 16 Gt (0.55), 18.1 ± 0.9 (1.68). If "cases" means one region plus one sentence, say that.
- The secondary reading's verdict under the frozen rule is "Partially reproduced" (67 of 71, not all). The draft never names it. Both readings should carry their rule-based label.

Suggested verdict line: "Not reproduced under the primary reading we froze (5 reproduced, 8 near misses, 58 not reproduced), because the rule's default scaled the stored errors by 1.96. Under the secondary reading declared in advance (errors as stored): Partially reproduced, 67 / 3 / 1. Every miss in that reading comes from region 16 or from the Discussion's 18.1 ± 0.9 mm."

### C2. 18.1 ± 0.9: "The centre rounds either way" is false [computed]

18.048 rounds to 18.0 at one decimal. 18.1 only comes out by rounding twice: 18.048 to the 18.05 printed in Table 1, then to 18.1. The error doesn't come from any rule we tried: 1σ ±0.545, through 2022 ±1.015, rate error × 24 ±1.068, regions in quadrature ±0.996 (`r02` section 6).

Text: "The centre is Table 1's 18.05 rounded again (18.048 itself rounds to 18.0); the ±0.9 matches no propagation we tried."

### C3. 36 ± 10%: "We found no propagation that gives ±10" contradicts the draft's own list [computed]

The draft itself lists "the second-half error alone ±9.8", which rounds to 10. Several simple rules land on 10 (`r02` section 6):
- second-half error / first rate: 9.78
- first-half error / first rate: 9.99
- full-period rate error × √2 / first rate: 9.88
- difference error / second rate: 10.26

Independent propagation of both half-rate errors gives ±16.8. None of these rules is stated.

Text: "Several ad hoc rules give ±10 (for example, one half-rate's error over the first-half rate, 9.8 to 10.0). Independent propagation of both half-rate errors gives ±16.8. The paper doesn't state its rule, so we score the centre only." It is fair, and useful, to note that the printed ±10 is smaller than standard propagation.

### C4. Section 6 compares 1.96-scaled errors against the printed errors [computed]

- "Fully correlated annual errors: ±152 Gt/yr on the global rate and ±3,651 Gt on the total, against ±16 and ±387 printed": 152 and 3,651 come from the primary (×1.96) run in score.json. As stored they are **±77.6 Gt/yr and ±1,862.8 Gt** (152.13/1.96, 3651.09/1.96). The draft's own section 2 says the printed errors match the stored level, so the like-for-like comparison is 77.6 against 16 and 1,863 against 387.
- "-6,449.7 ± 707.6 Gt as the primary-level sum": correctly labelled, but give the stored-level value too: ±361.0 Gt.

### C5. Regional shares: the draft's own Alaska figure doesn't round to the printed one [computed]

Section 5: "Alaska 22.6% (printed 22)", listed as agreement. 22.6 rounds to 23. The draft divides by the sum of regional cumulative losses. The paper speaks of contributions "to global glacier mass loss". With the global rate as denominator, all four reproduce (`r03`):

| Denominator | Alaska | Canadian Arctic | Greenland periphery | Southern Andes |
|---|---|---|---|---|
| Global calendar rate | 22.3 | 19.7 | 12.9 | 9.7 |
| Draft (sum of regional cumulative losses) | 22.6 | 20.0 | 13.1 | 9.5 |

Printed: 22, 20, 13, 10.

Text: use the global rate, or say that Alaska comes out at 23 with the draft's denominator.

### C6. The southern departure is outcome-relevant, and its timing can't be checked [computed + reasoned]

Section 1: "Before reading any value, from the dates alone, we used all the rows of every regional file."

- `start_dates` and `end_dates` are CSV values. The frozen rule for the error level says "before any CSV value is opened". The pre-registration's triage saw row counts only for the global and Alaska files. So the 23-row southern files were found after freezing.
- The record can't show the order of events. `02_recount.py` was last saved at 00:38:10.03 and score.json written at 00:38:10.26. A literal run of the frozen rule exits on the 23-row files (the `years()` check). No earlier run or log survives.
- The departure changes verdicts. Alternatives that respect "24 annual values" (`r02` section 2):
  - calendar-year files for regions 17-19: as stored 59 / 6 / 6 (Southern Andes Gt and mm, New Zealand m w.e., Antarctic Gt and mm fail); ×1.96: 4 / 9 / 58
  - the hydrological series padded to 24 with its mean year: as stored 61 / 7 / 3; ×1.96: 4 / 9 / 58

  The 23-year reading is the one that matches the paper, and the primary verdict is unchanged either way. But the departure moves 6 to 8 cells in the secondary reading.
- "All rows" also kept the 24th row of region 16, which, per B1, the paper seems not to use. A window rule (end date ≤ 2023.75) would have treated all three groups alike.

Text: "Departure from the frozen rule, decided after freezing: the rule said 24 annual values, and the three southern hydrological files have 23. We used all rows of every regional file. We can't document that this was settled before the values were read. It matters: with the calendar-year files for these regions, 8 more cells miss in the secondary reading (59 instead of 67 reproduced); padded to 24 years, 6 more (61). The primary verdict does not change."

### C7. "Frozen ... before the zip was downloaded" [reasoned]

claims.json records a triage that saw the zip's byte count, file names, three CSV headers and two row counts before freezing. The local zip is dated 00:37:06, ten seconds after the freeze, so a copy was seen before this one was saved.

Text: "frozen before any CSV value was read; a triage had seen the file names, three headers and two row counts (see `seen_before_freezing`)."

### C8. Region 16 phrasing [computed]

"-0.421 m w.e./yr and -0.850 Gt/yr, about 10% more loss than the printed -0.38 and -0.8": true for m w.e. (10.7%). For Gt the centre is on the rounding boundary (0.5004 steps), and that cell is a near miss mainly because of its error (0.155 against 0.1, 0.55 steps). "Its share is too small to show": see B1, 2.3 Gt is 1.8 steps of the global total.

### C9. "GlaMBIE combines 233 regional estimates" [computed: grep of nature.txt]

The paper says it analysed 233 regional estimates, of which 195 were used for the combined estimate. Write "233 analysed, 195 combined".

---

## NOTES

- N1 [computed]. Relative losses for small-mass regions are limited by the mass printed to 1 Gt. Caucasus is -35.51% from the files, which rounds to -36, not the printed -35. A mass of 50 ± 0.5 Gt allows 35.2 to 35.9, and the calendar file gives 35.36. The draft lists "-35.5% (-35)" as agreement without saying so.
- N2 [computed]. "between 2% and 12%": neither endpoint matches by rounding. Antarctic and subantarctic is 1.47% (rounds to 1), Southern Andes 12.79% (rounds to 13). Printed rate × 24 gives 1.54 and 13.33, the calendar files 1.62 and 13.22; none gives both. The draft lists the two numbers without saying they disagree. Say "not reproduced, unexplained".
- N3 [computed]. Four of the five "reproduced" cells in the primary reading (Scandinavia mm, Central Europe mm, Caucasus Gt, New Zealand mm) pass only because their errors are a few thousandths and survive doubling. The fifth is the 36% centre, which is scored without its error. Worth one sentence so the "5" isn't read as partial success.
- N4 [reasoned]. `code/` holds only the `glambie` package: no `.git`, no configs, no run scripts. Commit 7a7b2321 and tag v1.0.118 can't be verified locally. "Applies no 1.96 factor" holds for this package only.
- N5 [computed]. Region 16 under the post-hoc 23-year reading (B1): the secondary reading would be 70 of 71 reproduced, and only the 18.1 ± 0.9 would fail. Report it as a post-hoc observation. Do not rescore.
- N6 [reasoned]. Tone. "That says more about our rule than about the paper" is defensible once B3 is reworded. The pre-registered rule guessed the error level wrong, and the misses in the paper's values are small. But the authors share the cause: no level in the dataset docs, and 1σ equations in the Methods. Suggested: "The primary verdict comes from our rule's default on the error level, which the data show to be wrong; it is not a discrepancy in the paper's values." The rest of the draft is fair to the authors.
- N7 [computed]. Dates: result CSVs 2024-07-11, info files 2024-12-03, WGMS release 2024-07-16, paper received 2024-07-17, accepted 2024-12-17. Nothing in the deposit shows a revision of the results after submission.

---

## What held up [computed unless marked]

- Every number in the section 3 table, the logs and score.json: an independent recount matches to 0.0 under both readings, verdicts identical.
- Rule mechanics: tolerance (0.5 step, near miss up to 2), the verdict thresholds, the 1.96 fallback triggered by docs that state no level (confirmed: the three .md files and the WGMS page give none), and the sign handling for 548 Gt.
- Hashes of claims.json and the zip. Zip size 771,652 bytes.
- Global file = sum of the 19 regional calendar files (max difference 1.1e-13 Gt), with errors in quadrature (1.4e-14 Gt). Global area = sum of regional areas.
- File hygiene: no non-finite values, no duplicate or missing years, every row exactly one year, all errors positive, Gt = m w.e. × area × 0.997 / 1000 on every row of every file. Region 16 has only the DEM-differencing-plus-glaciological group; regions 8, 10, 11, 12, 16 and 18 have no altimetry or gravimetry, as the paper says for small regions.
- Region 16 hydrological = calendar file. Years above 400 Gt: 2019, 2020, 2022 and 2023. The 2002-2021 rate: 0.723 ± 0.044.
- The southern regions have 23 hydrological years (2000.25-2023.25), and the 23-year sums are what Table 1 printed. Both alternatives fail.
- Shares (with the global denominator) and relative losses for Central Europe, New Zealand, Asia North and Western Canada.

## What I could not check

- Running the authors' pipeline: configs and run scripts are not in `code/`, so the region 16 window mechanism is inferred, not executed.
- The confidence level of the 233 input datasets, which is what B3 turns on.
- Nature source data files and Extended Data tables: they are file downloads, which need the user's explicit permission and weren't requested of me directly. Not fetched.
- Whether the southern departure was decided before the values were seen: no surviving log.
- The blind recount: deliberately not read.

## Suspicions that turned out wrong

- That the recount had an arithmetic error in the headline numbers: none. Every value matches to machine precision.
- That the hydrological/calendar choice or the data group explains region 16: the draft was right that neither does. The period does.
- That the deposit had hidden anomalies (NaN, duplicated years, a global that isn't the sum of its regions): none.
- That the 23-year southern departure was convenient but wrong: it is the reading that matches the paper.
