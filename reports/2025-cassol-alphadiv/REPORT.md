# Alpha diversity metrics: the authors' saved regression values reproduce exactly, the sample count does not

- Paper: Ignacio Cassol, Mauro Ibañez, Juan Pablo Bustamante, "Key features and guidelines for the
  application of microbial alpha diversity metrics", Scientific Reports 15:622 (2025).
  DOI 10.1038/s41598-024-77864-y, PMCID PMC11698868.
- Code: https://github.com/mauroibz/alpha-diversities at HEAD
  `d49462c5bf8330ba266f2e1c308b05150d51bed1` (2023-10-09), the only commit series the repository has;
  nothing has been pushed to it since October 2023.
- Data: shipped inside that repository. `alpha_aggregated.tsv`, sha256
  `9caff73f0a2c4c40f517a1b609d9669a71d5c396261e2b624a138bd925d2a7e9`, 5,217 rows and 460 columns.
  `alpha-aggregated-rare.tsv`, sha256
  `14d976637308effef151e15a7b64eed58e2ef46f6fed56ed61a385f3bcdd39ed`, 4,831 rows. Every checksum is in
  `checksums.txt`.
- Target: the 34 R-squared values and 68 p-values of the authors' own `corr_lin.tsv`, which is the OLS
  behind the per-dataset ASV-against-singleton regressions, the eight summary statistics of
  `corr_lin_stats.tsv`, and the counts and the Gini figures the paper prints.
- Verdict: Partially reproduced
- Date: 2026-12-24
- Hardware: Ryzen 9 3900X, 64 GB, CPU only, `nice -n 19`

## What was run

47 claims were written down and frozen before any value of ours was computed (`claims.json`, sha256 in
`claims.sha256`, timestamp in `claims.frozen_at.txt`). Five are printed in the paper: the three counts and
the two Gini figures. The other 42 are not printed anywhere in the paper, which gives no coefficient of its
own; they are the 34 R-squared values the authors saved to `corr_lin.tsv` and the eight summary statistics
of `corr_lin_stats.tsv`.

`scripts/03_recount.py` reimplements cells 18 and 19 of the authors' `figuras.ipynb`, which are the cells
that produced `corr_lin.tsv`. It is not their notebook run as it stands: it fits twice, once grouped by
`folder` the way the committed cell does, and once grouped by `dataset`, which appears nowhere in their
notebooks. The 34 values we checked come from the second fit, for the reason given under "Two problems in
their code" below. Cell numbers throughout are the indices as stored in the `.ipynb`, counting the markdown
cells.

The environment is four of the six versions their `requirements.txt` pins (numpy 1.25.1, pandas 2.0.3,
plotly 5.15.0, scipy 1.11.1) plus statsmodels 0.14.0. The other two pins, matplotlib and seaborn, touch
nothing in those cells.

## The claims

| Claim | Printed | Ours | Verdict |
|---|---|---|---|
| C1, stool samples | 4,596 | no filter we tried reaches it | does not reproduce |
| C2, microbiome projects | 13 | 13, once the two `_dada_` folders are dropped | reproduces |
| C3, alpha diversity metrics | 19 | all 19 are columns in the table | reproduces |
| C4, mean Gini | 0.99 | 0.991259, on the 5,120 rows without `_dada_` | reproduces |
| C5, Gini standard deviation | 0.0083 | 0.008323513, on the same 5,120 rows | reproduces |
| C6-C39, the 34 R-squared | see `corr_lin.tsv` | bit-identical, 34 of 34 | reproduces |
| C40-C47, the 8 statistics | see `corr_lin_stats.tsv` | identical, 8 of 8 | reproduces |

46 of the 47 reproduce. The 68 p-values in the same table also agree, at the five decimals it prints them
to.

The two Gini figures need the subset named, and it is the same subset that gives C2's 13 projects. Over
the whole 5,217-row table the standard deviation is 0.008368857359317194, which rounds to 0.0084 and so
would miss the printed 0.0083 by one unit; dropping the two `_dada_` folders gives 0.008323513, which
rounds to 0.0083. The mean is 0.99 either way. We measured five subsets (`results/gini.txt`) and record
this as reproducing on that subset, not on the table as shipped.

The 34 R-squared are not merely right to the printed digit. The decimal string of every row of
`corr_lin.tsv` is character-for-character equal to the `repr()` of our float, on all 34 rows, so they are
the same float64. `results/recount.json` keeps both sides for that to be checked without a converter in
the way. One aside for anyone re-reading that file: pandas' default float converter is off by 2 ULP on
three of those rows and by 1 ULP on three others, so the comparison has to be made with
`float_precision="round_trip"` or against the text.

## The one that does not reproduce

The paper says the 19 metrics "were calculated for the sequence datasets obtained for a total of 4,596
stool samples included in 13 publicly available human microbiome projects". The table that feeds the
figures has 5,217 rows. We ran fifteen filters over the two shipped tables and none of them lands on
4,596. Thirteen are below; the two left out are redundant, being the deduplication on dataset plus
sample-id (5,054) and the rarefied table with the `_dada_` datasets removed, which is the rarefied table
itself (4,831):

| Filter | Rows |
|---|---|
| the whole table | 5,217 |
| without the two `_dada_` folders | 5,120 |
| without `_dada_`, deduplicated on folder + sample-id | 5,053 |
| without `_dada_`, `faith_pd` present | 5,045 |
| without `_dada_`, all 19 metrics present | 5,045 |
| without `_dada_`, faith present, then deduplicated | 4,978 |
| the rarefied table | 4,831 |
| rarefied, deduplicated on folder + sample-id | 4,768 |
| samples in both tables | 4,766 |
| rarefied, `faith_pd` present | 4,759 |
| rarefied, faith present, then deduplicated | 4,696 |
| in both tables, faith present | 4,694 |
| rarefied, all 19 metrics present | 2,318 |
| **printed in the paper** | **4,596** |

The closest is 4,694, which is 98 too many. We did not try to guess which cut produces 4,596. The paper's
only project-level exclusion is "Projects were excluded if they lacked associated metadata, but not if
there were missing samples reported in the metadata", and its only sample-level one is "Samples identified
as paired-end that only had a single read were removed" - which happens upstream of the aggregated table,
so it yields no criterion we can apply to the rows that are shipped.

This matters because 4,596 is the sample count in the captions of Figure 1 and Figure 2, so the figures
and the number printed under them cannot both come from the shipped table. We cannot tell from the
repository which of the two is the paper's.

## Two problems in their code

**The cell that wrote `corr_lin.tsv` is not the cell that is committed.** Cell 18 groups by
`color='folder'` and cell 19 indexes the result with `diversities.folder.unique()`. Run as committed that
gives one fit per folder: 15 groups in the table as it stands. But `corr_lin.tsv` has 34 rows, named at
the `dataset` level. Grouping by `dataset` gives 38 groups, and we confirmed set-wise that the 34 rows of
their file are exactly those 38 minus the 4 that come from the `_dada_` folders, with an empty symmetric
difference. So the committed notebook does not regenerate the committed file: the switch from `folder` to
`dataset` and the discarding of the DADA2 runs are both missing. The `df.to_csv('corr_lin.tsv', ...)` line
in cell 19 is commented out, which fits.

The two `_dada_` folders are the DADA2 check the paper describes: "All datasets were also processed with
DADA2 to verify its impact on singleton values, but all further tests were performed only on the DEBLUR
results". In passing: the paper says all datasets, and the published table carries that second version for
2 of the 13 folders.

**The `metrics` list in cell 1 holds 18 of the 19 metrics.** `dominance` is missing, the metric the paper
lists in the Dominance category alongside Berger-Parker, Simpson, ENSPIE, Gini, McIntosh and Strong, and
which exists as a column in the table. The effect is narrow, confined to where that list is used: the
`describe()` summary in cell 1 itself and the three figure cells that consume it, 4 (AC03), 6 (AC04) and
29, which the authors also label AC04 but which is a different figure. The metric is named explicitly in
cells 10 and 25, so the dominance figures do include it.

A third, smaller one. `requirements.txt` does not list statsmodels, which plotly's `ols` trendline needs.
We built an environment with exactly what that file asks for and ran the same call cell 18 makes: it
raises `ModuleNotFoundError: No module named 'statsmodels'` at
`plotly/express/trendline_functions/__init__.py` line 43. The log is in `results/clean_env.log`.

## Cost

A 47.86 MiB clone and 18.14 s of wall clock for the 38 OLS fits. Everything else was building the two
environments, almost all of it downloading the pinned versions. Only the checking environment was logged
(`results/clean_env.log`): 9.93 s resolving, 1 min 21 s preparing and 21.26 s installing 17 packages. The
working environment's build was not recorded, so we give no figure for it.

## Gaps

C1 is the only claim we could not settle, and we could not settle it in either direction: we can say no
plain filter over the shipped tables gives 4,596, not that the number is wrong.

The correlation matrices of Supplementary Figures S1a to S1c, the regressions of Figure 2 and the local
polynomial fits of Figure 3 carry their coefficients in the figures rather than in any shipped file, as far
as we can tell from the text - the only mention of a determination coefficient in the paper's prose is
"the determination coefficients (R 2 ) are statistically significant except for three models", with no
value attached. We did not read values off images, so those are untested here. The R-squared we did test
are the linear ASV-against-singleton models the authors saved to disk themselves.

The paper's own processing, from SRA accession to the aggregated table, was not re-run. That is a QIIME 2
pipeline over raw reads, far past "minutes of CPU", and the repository does not ship the raw reads. It does
ship the per-project ASV tables, metadata and SRA accession lists under `datasets/`.

## Notes for the authors

> **4,596 samples in the paper, 5,217 rows in the table, and the cell that wrote corr_lin.tsv is not the
> one committed**
>
> Hello! We re-checked the numbers in `alpha-diversities` against the paper on a home machine, CPU only.
> The arithmetic holds up well: the 34 R-squared in `corr_lin.tsv` and the eight statistics in
> `corr_lin_stats.tsv` come back bit-identical to yours from `alpha_aggregated.tsv`, the 68 p-values agree
> to the five decimals the file prints, and the Gini mean of 0.99 with its 0.0083 standard deviation comes
> out of the table once the two `_dada_` folders are dropped. Three things we could not settle on our own.
>
> The paper says 4,596 stool samples, and Figure 1 and Figure 2 repeat it in their captions, but
> `alpha_aggregated.tsv` has 5,217 rows and `alpha-aggregated-rare.tsv` 4,831. We tried fifteen filters
> over the two: dropping the `_dada_` folders, requiring `faith_pd`, requiring all 19 metrics,
> deduplicating on folder plus sample-id, intersecting the two tables, and combinations of those. The
> closest is 4,694, which is still 98 too many, and the one sample-level exclusion the paper describes,
> the single-read paired-end removal, happens upstream of the shipped table. Could you say which subset of the table the 4,596 is, or ship it?
>
> Second, cells 18 and 19 of `figuras.ipynb` cannot have produced the committed `corr_lin.tsv`. They group
> by `color='folder'`, which gives 15 fits, and index the result with `diversities.folder.unique()`; the
> committed file has 34 rows named at the `dataset` level. Grouping by `dataset` gives 38, and your 34 are
> exactly those 38 minus the four from the `_dada_` folders. Anyone starting from the notebook gets a
> different table. One line in the cell, or a note, would fix it.
>
> Third, and smaller: the `metrics` list in cell 1 has 18 names, missing `dominance`, so the `describe()`
> summary and the three figure cells that use that list cover 18 of the 19 metrics. The column is there,
> and cells 10 and 25 do name the metric, so this looks like an oversight in one list rather than
> anything in the analysis.
>
> Two notes for anyone cloning the repository today. `requirements.txt` has no statsmodels, which plotly's
> `ols` trendline imports, so cell 18 raises `ModuleNotFoundError` in an environment built from that file
> alone. And the `_dada_` rows are still in the aggregated table at HEAD, so even after switching the
> grouping to `dataset` a fresh run fits 38 groups rather than your 34.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human
before publication. No value of ours was typed by hand: each comes from code that ran on this machine, and
the scripts and outputs are in this folder. The authors' data and the paper's full text are not included;
the checksums in `checksums.txt` identify every input, and the paper is open access at
https://europepmc.org/articles/PMC11698868 under CC BY. Method:
https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
