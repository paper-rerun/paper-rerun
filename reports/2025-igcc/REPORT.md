# Indicators of Global Climate Change 2024: recount of the attributed-warming and temperature headlines

**Paper.** P. M. Forster et al., *Indicators of Global Climate Change 2024: annual update of key indicators of
the state of the climate system and human influence*, Earth Syst. Sci. Data **17**, 2641–2680 (2025),
[doi:10.5194/essd-17-2641-2025](https://doi.org/10.5194/essd-17-2641-2025), CC BY 4.0.

**Deposit.** [zenodo.org/records/15639576](https://zenodo.org/records/15639576), ClimateIndicator/data
v2025.06.11, md5 `620c3673fcfc6dc2113a28e6815423db`, CC BY 4.0. Same as GitHub tag v2025.06.11, commit
`77a147e1`. Version v2025.06.25 changes only two sea-level files, which are not touched here.

**Verdict: Partially reproduced** under the frozen rule, 41 of 45 claims. Every one of the 32 numbers in
Table 6 comes back exactly, centre and likely range. The two Table 7 rate cells miss, and both misses are
explained below: the deposited rate files are per year where the table is per decade, and the rate
assessment uses a different recipe from the one the paper states for Table 6. Under that corrected reading
all 45 claims match, 36 of them to the digit.

## What was frozen, and when

27 claims, SHA-256 `da23b1ea6887d0240533eef4a966421bb072a53e06991ce3d3dcd9e492d06bba`, frozen
2026-12-15T14:19:54-03:00. Eighteen of them carry a likely range as well as a centre, so 45 numbers are
scored in all. Before freezing we read the paper, the CSV headers, the `time` / `timebound_lower` /
`timebound_upper` / `notes` columns, the three `.metadata.yml` files, and issue
[#20](https://github.com/ClimateIndicator/data/issues/20) of the data repository. No data value was read.
`Assessment-Update-2024_GMST_headlines.csv` was never opened: it may hold the assessment itself, which would
make the recount circular.

Left out on purpose: columns (i) of Tables 6 and 7, which are quoted from AR6 and SR1.5 rather than computed
here; the *very likely* ranges of Table 5, which the paper takes from AR6; and the ± 5.2 on the emissions,
which the deposited file cannot give.

## The estimator

Section 8.2 states it outright, so no inference was needed for Table 6:

> the best estimate is given as the 0.01 °C-precision mean of the 50th percentiles from each method, and the
> likely range is given as the smallest 0.1 °C precision range that envelops the 5th to 95th percentile
> ranges of each method

The three methods are GWI, KCC and ROF. Matching them to the deposited files Walsh, Ribes and Gillett is our
inference, from the author list and the metadata; the Supplement that says so was not available to us. The
match is near-certain given what came back, but it was not verified at source.

## The duplicated rows, resolved before freezing

Each `*_GMST_headlines.csv` holds six rows. Two are decade means, identified by their time bounds: (2010,
2020) for 2010–2019 and (2015, 2025) for 2015–2024. The other four are single-year values, and the labels
2017.5 and 2024.5 each appear twice with identical time bounds. The separating column is `notes`: in Walsh
and Gillett the second of each pair reads "SR15 definition". Ribes has no notes at all.

We froze the SR15-marked row as primary, because Table 6's column (b) is the SR1.5 definition, a 30-year
mean centred on the year, and for Ribes the second occurrence by position. The other reading was declared as
secondary. The choice mattered: under the secondary reading four cells stop matching
(`anthropogenic` 2017 reads 1.15 against 1.13 printed, `other human forcings` 2017 reads −0.29 against
−0.31). So the frozen guess was the right one, and the two rows are not interchangeable.

## Table 6, all sixteen cells

Every centre to 0.01 °C and every range edge to 0.1 °C. The "repeat" columns are (ii), the updated ones
(iii).

| Component | 2010–2019 | 2015–2024 | 2017 | 2024 |
|---|---|---|---|---|
| Anthropogenic | 1.09 [0.9 to 1.3] | 1.22 [1.0 to 1.5] | 1.13 [0.9 to 1.3] | 1.36 [1.1 to 1.7] |
| Well-mixed GHGs | 1.40 [1.0 to 1.9] | 1.51 [1.0 to 2.0] | 1.45 [1.0 to 1.9] | 1.62 [1.1 to 2.1] |
| Other human forcings | −0.30 [−0.8 to 0.1] | −0.28 [−0.8 to 0.1] | −0.31 [−0.8 to 0.1] | −0.26 [−0.8 to 0.1] |
| Natural forcings | 0.05 [−0.1 to 0.2] | 0.05 [−0.1 to 0.2] | 0.05 [−0.1 to 0.2] | 0.04 [−0.1 to 0.2] |

Recounted values are identical to the printed ones in all 32 places. Sixteen ranges, sixteen centres, no
rounding that had to go one way rather than the other.

## Table 5 and the Section 7 text

Nine more claims, all matching. Recounted on the left of the arrow, printed on the right.

- Global, 2015–2024: 1.244 → **1.24**. Land: 1.785 → **1.79**. Ocean: 1.019 → **1.02**.
- Global, 2005–2024, as the mean of the 20 annual values: 1.0871 → **1.09**.
- The decade 2015–2024 minus 2005–2014: 0.314 → **0.31**.
- 2024 annual: 1.523 → **1.52**. 2023: 1.438 → **1.44**. The gap from 2023 to 2016: 0.165 → **0.16**.
- Emissions, the five deposited components summed and averaged over 2014–2023: 53.649 → **53.6** Gt CO₂e per
  year.

The land value 1.785 is the only one that sits on a rounding boundary, and it rounds the way the paper
prints it.

## The two misses

Both are Table 7, the anthropogenic warming rate: printed 0.26 [0.2 to 0.4] for 2010–2019 and
0.27 [0.2 to 0.4] for 2015–2024, recounted 0.03 [0.0 to 0.1] in both cases. Two separate problems, and
neither is visible before the numbers are read.

**The unit.** The deposited rates are per year: Walsh's 2015–2024 p50 is 0.0258. Table 7 is per decade. None
of the three `*_GMST_rates.metadata.yml` files carries a unit field, and none of the three
`data_description` lines mentions one either — they are copies of the headlines description, which is about
temperature levels in °C. A reader has to infer the factor of 10 from the magnitude. Multiplying by 10 fixes
the 2010–2019 centre but not the 2015–2024 one.

**The recipe.** Section 8.2's mean-of-medians is stated for the attribution assessment, and we applied it to
the rates too. It does not reproduce them. Per decade, the three p50s for 2015–2024 are 0.258, 0.27 and
0.42; their mean is 0.32, against 0.27 printed. The Table 7 footnote names the actual recipe in passing —
"the median approach" — and the text says the ROF estimate "is more strongly influenced by residual internal
variability", which is exactly what the 0.42 outlier is. Taking the **median** across methods of each
percentile, then the same 0.1 envelope:

| Period | per-decade p05 / p50 / p95 by method | median reading | printed |
|---|---|---|---|
| 2010–2019 | 0.203, 0.21, 0.17 / 0.254, 0.26, 0.27 / 0.305, 0.31, 0.38 | 0.26 [0.2 to 0.4] | 0.26 [0.2 to 0.4] |
| 2015–2024 | 0.187, 0.22, 0.25 / 0.258, 0.27, 0.42 / 0.314, 0.32, 0.59 | 0.27 [0.2 to 0.4] | 0.27 [0.2 to 0.4] |

Exact on both centres and all four range edges. So Table 7 is reproducible, it just does not follow the
estimator the paper spells out for Table 6, and the difference is announced only in a footnote whose subject
is column (i). A sentence in Section 8.3 saying "median of the three methods" instead of referring to
Sect. S8.5 would close the gap.

## Three smaller things in the deposit

1. The emissions file is named `greehouse_gas_emissions_co2eq.csv` — the "n" is missing from "greenhouse".
   Its own `.metadata.yml` repeats the misspelling in `file_name`, so anything built from the metadata
   inherits it. Harmless once you know, but it breaks the obvious guess at the path.
2. `Gillett_GMST_headlines.metadata.yml` has `last_modified_date: 2025-05-02` and a `data_description` that
   still says "based on obs to Feb 2023". The file carries 2024.5 rows and reproduces this year's Table 6,
   so the description is a leftover from an earlier edition.
3. The rate files disagree on how much they hold: Walsh has 75 rows going back to 1946, while Ribes and
   Gillett have the two assessment rows only. Fine for Table 7, but Fig. 10 shows the rate over time, and
   only one of the three methods is deposited at that resolution.

## What the repository looks like today

Checked 2026-12-15, after the recount, so none of it touched the frozen rule. The repository has moved on
since v2025.06.11: issue [#28](https://github.com/ClimateIndicator/data/issues/28) added a CF-1.9 NetCDF
distribution for IGCC-2025a and [#29](https://github.com/ClimateIndicator/data/issues/29) moved the CSVs
under `data/base/`. Three things follow.

The unit question is answered in the new format, and it confirms the reading above. The CDS file
`temperature-attribution_global_input-datasets_method-gwi_10yr-rate-timeseries_IGCC-2025a.nc` carries
`units = "degC yr-1"`, per year, with `units_metadata = "temperature: difference"`. The "10yr" in the name
is the trailing window, not the unit.

The CSVs lost what metadata they had. There is no `.metadata.yml` anywhere in the tree now, so the files we
read the descriptions from are gone, stale Gillett line and all, and the per-year rates under `data/base/`
state their unit nowhere at all. The NetCDF distribution has it, the CSV one does not.

Two things are unchanged. `greehouse_gas_emissions_co2eq.csv` still carries the misspelling, and the rate
series are still lopsided: Walsh has 76 data rows, Ribes and Gillett two each.

## How to rerun

```
python -I scripts/01_claims.py    # refuses to run once claims.sha256 exists
python -I scripts/02_recount.py   # gates on the zip md5 and the claims hash
python -I scripts/03_diagnose.py  # the two readings of Table 7
```

`data/dl/data.zip` has to be fetched first; `data/README.txt` says where from. Nothing from the authors or
the publisher is redistributed here. Runs on the standard library alone, seconds of CPU.
