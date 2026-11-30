# Reproduction report: Search for an Isotropic Gravitational-wave Background with the Parkes Pulsar Timing Array

- Paper: D. J. Reardon et al., *Search for an Isotropic Gravitational-wave Background with the Parkes Pulsar Timing Array*, The Astrophysical Journal Letters 951, L6 (2023). DOI 10.3847/2041-8213/acdd02, arXiv:2306.16215. Values were read from the arXiv LaTeX source with comments stripped, not from the journal PDF, which we did not check.
- Data and code: `https://github.com/danielreardon/PPTA-DR3`, commit `fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa`. We downloaded 1,823 files (199.7 MB) and each one matches its git blob hash. The repository states no licence, so we redistribute nothing from it. The arXiv source does not mention GitHub. The README sends readers to the CSIRO data portal for "these and other files", and nobody on our side checked that portal. "Missing" below means missing from the GitHub repository.
- Target: 24 claims (48 printed numbers) from the abstract, text and captions, frozen in `claims.json`, SHA-256 `bf03b5e2cd793b7fa31683214fa5b24dc8d960c2b00df53327e3a833c4be6a13`, at 2026-11-30T10:53:33-03:00, before any chain was downloaded.
- Verdict: **Partially reproduced** under the frozen rule: 15 of 24 claims reproduce, 3 are near misses and 6 do not reproduce. A reading we declared in advance, which drops the first 25% of each full chain, gives 9, 7 and 8, and our rule would call that "Not reproduced" (section 2). A blind recount agrees with our main numbers. The two clearest problems are in the text: the lower error printed for the most recent 6 yr slice does not match that window, in the files or in the paper's own figure, and the printed formula for the number of frequency components gives 27, not 28. Neither one shows that the paper's conclusions are wrong.
- Date: 2026-11-30
- Hardware: Ryzen 9 3900X, CPU only. Our runs used Python 3.12.10 and numpy 2.5.0.

## 1. What this run is

The paper looks for a common-spectrum process and Hellings-Downs (HD) correlations in 30 pulsars. We
did not rerun the inference. We recomputed the published summaries from the authors' deposited chains
and pair densities. This checks the step from samples to printed numbers and says nothing about
whether the sampling was right. It was possible because the authors published their chains,
densities, scrambled skies and scripts.

**The rule, frozen in advance:** median and 16th/84th percentiles of the rows as deposited, with no
burn-in, thinning or reweighting. A number reproduces within half of its last printed step. Up to two
steps is a near miss. An interval needs all three numbers, and its verdict follows the worst one. The
slice claims use the KDE recipe in the deposited script, except that we read percentiles off the
gridded CDF where the script draws 100,000 random values. The pair claims use the authors' likelihood
calculation.

**What had been read before the freeze.** The arXiv source, the repository listing (names and sizes),
the top-level README and `analysis_codes/README`, `common_stationarity_2sliceyr_kde.py`, the first
5.5 kB of `factorLikeGWB.py`, and two pairwise scripts. The header of `01_claims.py` does not name
those two. The session record shows that they were `analyse_correlations_ipta.py` and
`correlations_utils_ipta.py`, opened one minute before the freeze. It shows
`process_correlations_ipta.py` opened 14 minutes after it. That script is the one that computes n_eff
(section 5).

**Limits of the score.** The claims overlap. gamma and alpha share a column, and so do each log10 A
and its A. Three misses (free-index A, alpha and fixed-index A) are conversions of columns that are
also scored directly. The four p-values share the same skies. The score measures agreement with the
printed digits, not statistical agreement, and 15 of 24 is not 24 independent tests. Some verdicts are
close to the limit: alpha misses the near-miss band by 0.06 of a step. `~2` was frozen with a step of
1, so anything from 1.5 to 2.5 passes. `~1.5` has a step of 0.1. With that step, 1.686 would not
reproduce, so the two Bayes factor verdicts should not be compared.

## 2. Results

The last column is the Monte Carlo error of the median, p84 and p16, from 20 contiguous blocks. It
does not change a verdict.

| Claim | Printed | Ours | Verdict | Error |
|---|---|---|---|---|
| Free index, gamma | 3.87 +0.36 -0.36 | 3.869 +0.359 -0.364 | reproduced | 0.018, 0.018, 0.023 |
| Free index, log10 A | -14.50 +0.14 -0.16 | -14.496 +0.138 -0.159 | reproduced | 0.008, 0.009, 0.009 |
| Free index, A (1e-15) | 3.1 +1.3 -0.9 | 3.192 +1.192 -0.978 | near miss | 0.059, 0.092, 0.048 |
| Free index, alpha | -0.45 +0.20 -0.20 | -0.435 +0.182 -0.179 | not reproduced | 0.009, 0.012, 0.009 |
| Fixed index, log10 A (substitute, section 5) | -14.69 +0.05 -0.05 | -14.681 +0.047 -0.054 | near miss | 0.001, 0.002, 0.001 |
| Fixed index, A (1e-15) (substitute, section 5) | 2.04 +0.25 -0.22 | 2.086 +0.238 -0.244 | not reproduced | 0.007, 0.008, 0.006 |
| HD, free index, gamma | 3.87 +0.47 -0.47 | 3.906 +0.483 -0.463 | not reproduced | 0.027, 0.035, 0.037 |
| HD, free index, log10 A | -14.51 +0.18 -0.20 | -14.514 +0.177 -0.196 | reproduced | 0.009, 0.013, 0.014 |
| HD, fixed index, log10 A | -14.68 +0.06 -0.06 | -14.675 +0.060 -0.059 | reproduced | 0.002, 0.002, 0.002 |
| Bayes factor HD/CRN, free index | ~1.5 | 1.846 | not reproduced | section 6 |
| Bayes factor HD/CRN, fixed index | ~2 | 1.686 | reproduced | about 0.06 |
| BayesEphem, gamma | 4.02 +0.81 -0.41 | 4.023 +0.809 -0.407 | reproduced | 0.031, 0.096, 0.034 (too small) |
| BayesEphem, log10 A | -14.56 +0.16 -0.39 | -14.562 +0.163 -0.385 | reproduced | 0.013, 0.013, 0.055 (too small) |
| First 9 yr, 95% limit (1e-15) | 1.2 | 1.187 | reproduced | 0.036 (direct, blind) |
| First 9 yr, percentile of -14.69 | 99.8 | 99.82 | reproduced | 0.16 (direct, blind) |
| Intermediate windows, lowest limit (1e-15) | 1.2 | 1.265 | near miss | 0.046 (direct, blind) |
| Intermediate windows, highest limit (1e-15) | 1.5 | 1.529 | reproduced | 0.044 (direct, blind) |
| Last 6 yr, A (1e-15) | 2.7 +0.8 -0.7 | 2.700 +0.777 -1.654 | not reproduced | section 3 |
| log10 likelihood ratio HD/CRN | 1.1 | 1.136 varied, 1.078 fixed | reproduced | not estimated |
| p, varied amplitude | 0.014 | 0.0137 (137 of 9,999) | reproduced | about 0.0012 |
| p, fixed amplitude | 0.015 | 0.0149 (149 of 9,999) | reproduced | about 0.0012 |
| p, varied, Silverman | 0.018 | 0.0181 (181 of 9,999) | reproduced | about 0.0013 |
| p, fixed, Silverman | 0.012 | 0.0121 (121 of 9,999) | reproduced | about 0.0011 |
| n_eff (smoothed densities, section 5) | 355 | 387.7 | not reproduced | section 5 |

The block errors assume that neighbouring blocks are independent. That fails for BayesEphem: the
review found a correlation of 0.52 (gamma) and 0.56 (log10 A) between neighbouring block medians.
Five blocks give median errors of 0.051 and 0.022, and the blind recount gives 0.041 and 0.019. All of
these are rough. "Direct, blind" errors are the blind recount's, from samples without the KDE. The
p-value errors are binomial and assume independent skies, which these are not.

**Skipping the first 25% (declared in advance).** Six claims that reproduce with every row stop doing
so: free-index gamma and log10 A, HD free-index log10 A and HD fixed-index log10 A become near misses,
and both BayesEphem claims become "not reproduced" (gamma 4.062 +0.765 -0.405, log10 A
-14.577 +0.163 -0.366). The count is 9 reproduced, 7 near misses and 8 not reproduced. All six
BayesEphem numbers match with every row and stop matching after the cut. That suggests, but does not
prove, that burn-in was removed before deposit. We keep the primary rule, which was fixed as the rows
as deposited, but the overall verdict depends on that choice.

**Claims we can't compute from the repository.** The frozen rule says such claims are "listed apart".
The same file also defines substitute calculations for n_eff and for the two fixed-index claims, so it
contradicts itself. The primary score stays as it was run. With n_eff apart it is 15 / 3 / 5 of 23.
With all three apart it is 15 / 2 / 4 of 21. Both are still "Partially reproduced".

**Other declared readings.** `score.json` has the 68% highest-density intervals. Taking the midpoint as
anywhere in the calendar years 2010 to 2012 gives the same limits, 1.265 to 1.529. For n_eff, the
fixed-amplitude and Silverman densities give 385.8 to 387.6. The limits computed directly from the
samples are in section 6.

**Scrambled skies.** For the p-values, we compared the observed ratio we had recomputed with the
authors' stored ratios. The review then recomputed the four Gaussian sets from the deposited skies,
and the blind recount recomputed all eight. Both match the stored values to about 1e-12. Each file has
9,999 values where the text says 10^4, because the script starts saving at the second sky. The
Gaussian counts above do not change with all 10,001 deposited skies.

## 3. The most recent 6 yr slice

The paper gives 2.7 +0.8 -0.7 for "the most recent 6 yr slice". The last deposited 6 yr file covers
MJD 57423 to 59614. Its median and upper error agree, but its lower error is 1.65, or 2.4 times the
printed 0.7. Directly from the samples it is 1.63. Across the five contiguous fifths of the file it
goes from 1.21 to 2.00. The blind recount gets the same numbers and puts the block error of the 16th
percentile at 0.11. The cause is a tail at low amplitude: 7.4% of the samples have log10 A below -16.5.

**The paper's own figure plots this file.** The arXiv source has Figure `log10_A_time_uniformul2` as a
vector PDF. Its line for the last window goes from p2.5 to p97.5. We read it off the PDF as -17.5059
to -14.3490, and our grid calculation on the deposited file gives the same two values. The blind
recount also compared the figure with the files. All 13 windows drawn this way agree with the
deposited files to within about two grid steps (one with our percentile convention). The review also
compared the shape of every violin: the last one differs from its file by an RMS of 0.0009 of its peak
width, and from any of the other six blue 6 yr files by 0.030 to 0.257. This rules out a later swap to
a clearly different file. It does not rule out that the text's number came from an older or separate
calculation.

None of the usual definitions we tried gives 2.7 +0.8 -0.7 from the last window:

| Reading | A (1e-15) |
|---|---|
| frozen rule (authors' KDE and grid) | 2.700 +0.777 -1.654 |
| same, with the 15th percentile that the script stores as `p16` | 2.700 +0.777 -1.888 |
| same KDE, interpolated CDF | 2.644 +0.883 -1.625 |
| directly from the samples | 2.679 +0.732 -1.633 |
| samples with log10 A > -16 | 2.784 +0.670 -0.793 |
| samples with log10 A > -15 | 2.836 +0.656 -0.640 |
| median with the 68% HDI in A | 2.679 +1.071 -0.678 |
| median with the 68% HDI in log10 A | 2.679 +1.207 -0.582 |
| uniform prior in A | 2.971 +0.668 -0.614 |

Our first version of the interpolated row was off by half a grid step. The value here is the review's.
The review also repeated the script's random draws 400 times. The lower error stayed between 1.59 and
1.78 with p16, and between 1.83 and 1.98 with p15. Two contrived readings do give the printed numbers:
cutting the gridded density at one of two exact points (log10 A = -15.941 or -15.914), and mixing the
equal-tailed upper edge with the HDI lower edge. The blind recount tried 15 other definitions and none
matched.

The window that starts two years earlier (MJD 56692 to 58884) gives 2.700 +0.777 -0.732 on the
authors' grid. Directly from the samples it gives 2.750 +0.719 -0.664, which does not round to the
printed values. This is weak evidence. Both windows have the same median and 84th percentile on the
grid, whose points are 6.5% apart, so only the lower error can separate them. We and the blind recount
each found the match after seeing the miss, searching several windows. It could be chance.

**The printed lower error does not describe the 68% interval of the window in the figure. We don't know
how it was obtained.** The low-amplitude tail makes the window's interval wider on the low side. That
does not contradict the paper's view that this slice is consistent with the full data set, and it does
not change its conclusion about variation with time.

## 4. The number of components (N_comp)

The blind recount found this one, and we had missed it. The paper gives
N_comp = floor(T_span / (240 days)) = 28, with T_span = 6605 days. But 6605 / 240 = 27.52, so the
formula gives **27**. The blind recount measured 6604.74 days from the arrival times. For 28, T_span
would have to be at least 6720 days. The deposited code agrees with the formula: for the power-law common process,
`get_crn_model_dict` in `ppta_dr3_utils.py` (line 476) takes `int()` of the array span over 240 days.
With this span, that gives 27.

So the printed formula and the deposited code both give 27, and only the printed 28 differs. We can't
tell how many components the published chains used, because the logs that would record it are not in
the repository, and the code may have changed after the runs. We did not test whether one component
more or less changes the results.

## 5. Numbers that come from missing inputs

**n_eff.** The authors compute it in `process_correlations_ipta.py`, from the raw samples of each pair
(`corr_chains/{i}_fixA.npy`), which are not in the repository. We only have densities smoothed with a
kernel. We froze our calculation before opening that script, so 387.7 does not test their number, but
it stays in the score.

Smoothing explains almost all of the difference. Adding the same variance to every pair evens out the
weights and raises n_eff. Our first attempt simply subtracted the kernel variance. It ignored the
limits at -1 and 1, overcorrected, and gave 286 (fixed) and 273 (varied). Two better estimates remove
the kernel from the cosine coefficients of each density:

| Estimate | Fixed amplitude | Varied amplitude |
|---|---|---|
| Review, post hoc, modes 4 to 6 | 357.1 to 357.8 | 358.0 to 358.8 |
| Blind recount, K = 9 registered in advance | 355.6 | 357.6 |
| Blind recount, K = 7 and 11, post hoc | 355.4 and 355.8 | 357.7 and 356.7 |

The review's method is unstable above mode 6, and the blind recount fits its coefficients differently.
In the review's three synthetic sets, smoothing raised n_eff by 43 to 49, and removing it came within
1 to 3 of the true value. This supports the printed 355, but it is an estimate and not a recount.

The blind recount used the same method on the paper's 0.27, which the paper calls the minimum observed
standard deviation. Its estimate of the smallest 68% half-width is 0.272 to 0.275 for fixed amplitude,
against 0.294 to 0.296 for the smallest standard deviation. So 0.27 looks like a half-width. Without
the raw samples, this stays an estimate.

**Fixed-index log10 A and A.** The paper gets -14.69 ± 0.05 from the factorized likelihood. Our
substitute is the full-array fixed-index chain, which the paper says gives the same amplitude
constraint. It gives -14.681 +0.047 -0.054, a shift of 0.009, or about a fifth of the half-width. The
paper's statement holds within that uncertainty, but we did not recompute the printed value. Its
central value and edges convert exactly to the printed A = 2.04 +0.25 -0.22.

**What the factorized-likelihood figure shows.** The arXiv source has this figure as a vector PDF with
all 30 pulsar histograms and their total. The review and our own separate code (`scripts/09`) read the
total off it. Our reading integrates to 1.000, and the review finds that the product of the 30
histograms matches the total to within 2% in the main bins. Both of us get log10 B = **6.84**, which
agrees with the printed **6.8**. We did not recover 4.8, the value with the lower prior limit at -18.
Changing only that limit gives 6.90 (review). The authors have a separate script for that prior, so
this does not show that 4.8 is wrong.

The same histogram gives an amplitude of -14.653 +0.043 -0.063. Only 27% of its area lies below
-14.682, so its median can't be -14.69. Read half a bin lower, it gives about -14.694, close to the
printed value. **This is a question for the authors, not a finding of error.** The bins are 0.082 wide,
the printed number may come from an unbinned or KDE calculation, and we don't have those inputs. The
full-array chain, at -14.681, lies between the two. The blind recount did not read this figure.

## 6. Smaller differences

Besides the last slice, three misses have no established cause: the free-index Bayes factor,
free-index A and HD gamma.

**alpha.** alpha = (3 - gamma)/2. The caption's gamma = 3.87 ± 0.36 gives -0.435 ± 0.18, and the chain
gives -0.435 +0.182 -0.179. The abstract prints -0.45 ± 0.20, which is exactly what the rounded
3.9 ± 0.4 in the text gives. We noted this before the download, and the blind recount found it too.
Rounding before converting is the simplest explanation, but we can't prove it.

**Free-index A.** The chain gives 3.19, with a block error of 0.06, and 10^-14.50 is 3.16. Both round
to 3.2, and the abstract prints 3.1. Its edges, 2.2 and 4.4, agree with the chain and with the rounded
log10 values. Monte Carlo error could explain the difference if the paper used a different set of
rows, but not if it used these.

**HD gamma.** The chain gives 3.906 against the printed 3.87, a shift of 1.1 to 1.4 block errors. The
same caveat applies. The width and all three log10 A numbers match. None of the subsets and cuts the
blind recount tried explains the difference. One third of the chain gives 3.869, which is ordinary
scatter.

**Bayes factors.** The free-index chain spends 64.9% of its 5,616 rows on HD, with 716 switches
between models. A block bootstrap gives a 95% interval of about 1.62 to 2.11. The review's wider
interval, based on the autocorrelation, is 1.58 to 2.18. Both exclude exactly 1.5, but the paper
prints "~1.5". The blind recount puts the error at 0.15 and calls 1.85 compatible within Monte Carlo
error, under a wider tolerance it had registered. We record a difference, not an error. The computed
values are in the opposite order to the printed ones (1.85 and 1.69, against ~1.5 and ~2). Their
difference is 0.16 ± 0.16, so a swap is possible but not shown. With BayesEphem in both models, the
deposited HD/CRN chain gives 0.667, which slightly favours CRN. None of this changes the paper's
conclusion that the Bayes factors are not significant.

**Slice limits.** The method matters here. The deposited script's grid has points 0.0275 dex (6.5%)
apart.

| Limit (1e-15) | Printed | Script KDE | Samples weighted by A |
|---|---|---|---|
| First 9 yr | 1.2 | 1.187 | 1.133 |
| Lowest intermediate | 1.2 | 1.265 | 1.218 |
| Highest intermediate | 1.5 | 1.529 | 1.480 |

We can't tell which calculation gave the lowest printed limit. The grid alone is not enough: for the
9 yr window, the review estimates that the random draws give the next point down, 1.187, in about 4.5%
of runs. The 6 yr window that also gives 1.265 can land on 1.187 too. The positions of the published
arrows suggest that the figure also used 1.265, but nobody reran the plotting code to check. The
conclusions also give the first 9 yr limit as log10 A < -14.92, which is not in our 24 claims. The
script recipe gives -14.9255, and under our tolerance that would be a near miss.

**The 99.8 percentile.** The value reproduces, but its last digit is weak. Only 7 of the 102,800 rows
are above -14.69, in two short runs with 2 distinct values. The blind recount's direct estimate is
99.86 ± 0.16, and with so few rows that error is itself rough.

**Limits and measurements.** The text says no common process is found in the windows centred between
2010 and 2012. But the script and the figure treat the 9 yr window centred at 2011.6 as a measurement.
The next one, at 2012.6, is also a measurement, and the one at 2013.6 is a limit. Our range uses only
windows flagged as limits, so it leaves out the first two. If they were treated as limits, with a
prior uniform in A, the blind recount gets 1.97e-15 and 2.23e-15, both above the printed 1.5e-15. The
scripts don't say how the flags were chosen. The order of the windows in time does not settle the
difference between the text and the figure.

**Other notes from the blind recount** (we didn't check these ourselves):
- With the Epanechnikov kernel, the varied-amplitude p-values rise to 0.028 (0.274) and 0.024
  (Silverman), and log10 LR falls to 0.79 and 0.88. The fixed-amplitude results stay close to the
  Gaussian ones. The paper prints only the Gaussian results.
- The paper says J1744-1134 has the most different HD support between the two amplitude treatments.
  That holds in the published figure and in three of the four deposited setups. With Gaussian 0.274 it
  ranks 27th of 30, and J1713+0747 is first. No setup matches the figure exactly.
- Both the blind recount and the review compared models with and without BayesEphem in a chain the
  paper's claims don't use. It favours no BayesEphem by 2,418 rows to 22. With only 22 rows, the ratio
  is rough, and it also depends on the prior. It does not contradict the paper's "weak evidence" for
  ephemeris errors, which is about nonzero perturbations.

## 7. The deposit

- **Name lists.** `chain_commonNoise_pl_nocorr_freegam_DE421_BE.npy` and the DE438 one have 277
  columns each (273 parameters plus four sampler columns), but their `_pars.txt` files list 279 names.
  The six extra names are `sat_orb_elements_0` to `_5`. Without them, the list has the same order as
  the matching `_BE_BE2` list. The common gamma and log10 A come first, so they don't change. With the
  file's own list, `nmodel` falls past the last column. With the shorter list, its column goes from
  about -0.5 to 0.5, as expected for one model. None of the 24 claims uses these files.
- **Content.** Neither check found non-finite values in the chains it examined. The blind recount
  checked all 16 of its chain files and also found no constant parameter columns. 15 of the 16 have
  duplicate rows. DE438 has the most: 2,046 of 19,922 rows when only the parameters are compared, with
  an effect of at most 0.002 on the quantiles. The review compares whole rows, including the four
  sampler columns. It counts 938 for DE438 and none in the five chains we score. We got both DE438
  counts with the two definitions. Repeated values are normal in MCMC, and this is not a claim that
  the files are corrupt.
- **Slices.** The text says the spectral index is fixed, but the files are named `freegam`. Commented-out
  code that could have written them keeps free-index samples within 0.1 of gamma = 4.3333. The files
  hold only log10 A, so we can't check which one was used.
- **Scripts.** We confirmed with Python 3.12 that `ppta_dr3_utils.py` fails to compile: `TabError`, line
  152. `commonNoise.py` imports it, so it can't run as deposited in Python 3. The blind recount read
  the other scripts and checked their inputs without running them:
  - `common_stationarity_2sliceyr_kde.py` looks for names that end in `_DE440`, but the slice files end
    in `_DE440_gw_log10_A.npy`, so it finds none. The deposited copy draws the 9 yr reference line at
    1.0e-15. The published figure correctly draws it at 1.19e-15 (1.2e-15 in the caption). So this is
    not exactly the script behind the figure, although the plotted samples match the deposit.
  - `process_correlations_ipta.py` and `factorLikeGWB.py` need inputs that are missing, and so does
    `factorLikeFreespec.py`.
  - In `commonNoise.py`, a single-model run with `BE-BE` would hit an undefined `s3` even with the
    `TabError` fixed. So the deposited single-model `_BE_BE2` chains, including the one behind the
    BayesEphem claims, were not made by this code path as deposited.
  - `analyse_correlations_ipta.py` has all its data inputs.

## 8. The second recount

An independent recount got only the paper, the repository address and the published numbers, in a
separate folder. It was told not to open our files or results. It wrote its own rules
(`blind/PREREG.md`, SHA-256 `cfa9f423d4fdb40ea0f064afd21547a9e1ccb6b2f4cb23f74f06178899e1ad92`, at
2026-11-30T14:15:18Z, 22 minutes after ours). It says that it opened no data before freezing and saw
none of our results. Its starting context did include an index with one line saying that our
reproduction project exists, with nothing about this paper. It did not read every relevant script
before freezing, and it tried to open `positions.json` early by mistake. The file had not been
downloaded yet, so it saw nothing. Its report lists these and its other departures.

Its values agree with ours for every chain, slice and pair result we both computed the same way. Its
verdicts follow different rules and can't be added to ours: for example, it allows for Monte Carlo
error and does not count a miss on a substitute as a failure of the published value. It also
found the last-slice mismatch, the likely rounding of alpha and the problem with the name lists.
N_comp, the 7 rows behind 99.8%, the 2011.6 window, the 0.27 and most of the script problems were
new to us. We checked N_comp, the 7 rows, the 2011.6 flag and the `TabError` with separate code
(`scripts/08`).

We and the two checks are AI-assisted, use the same deposited files and took the same list of
published numbers as a starting point. They are independent of each other in their files and code, but
not in every possible assumption.

## 9. What our own review corrected

An adversarial review read the first draft (`REPORT.draft.md`) and recomputed the main results without
seeing the blind recount. It found 2 blockers and 12 corrections (`REVIEW.md`). It confirmed the
15 / 3 / 6 count. We checked both blockers, the burn-in count and the total histogram with separate
code or the session record. The other results credited to the review are its own.

- **The last slice.** The draft suggested that the deposited file might not be the sample behind the
  printed value. The paper's figure shows that it is the plotted sample, so we removed that suggestion.
- **What had been read.** The review said our claim that the n_eff script had not been read before the
  freeze conflicted with the script header, which is ambiguous. The session record confirms our claim,
  and section 1 now has the details.
- **Missing results.** The draft left out the burn-in reading, the conflict in the rule about claims
  that can't be computed, the overlap between claims, the BayesEphem Bayes factor and what can be read
  from the factorized-likelihood figure.
- **Explanations that were too strong.** The draft said noise explains the HD gamma and the grid
  explains the lowest limit. It also said only one miss was unexplained, and gave an incomplete
  explanation for n_eff. All four are corrected.
- **Numbers and wording.** We corrected the interpolated slice row, the size of the last-slice miss,
  the BayesEphem errors, the range of `nmodel` and the description of the target.

Some sections were added or changed after the review: the blind recount, N_comp, and parts of sections
5 to 7. The review has not read this version.

## 10. Not checked

- The inference itself, whether burn-in or thinning was applied before deposit, and the gamma selection
  for the slices.
- The exact n_eff, the exact value behind 0.27, the 4.8 Bayes factor, and the calculation behind -14.69.
- How the paper got -0.7, the free-index A, the HD gamma and "~1.5".
- The broad-prior run (gamma 4.0, log10 A -14.52), because no deposited chain is identified as it. We
  did not analyse the posteriors in the free-spectrum and spline files.
- The CSIRO data portal and the journal PDF.

## 11. Files

- `claims.json`, `claims.sha256` and `claims.frozen_at.txt`: frozen. `claims.sha256` was first saved with
  a Windows line ending, which broke `sha256sum -c`. We changed only that line ending, and the hash and
  `claims.json` did not change.
- `scripts/00` to `04`: extraction, freezing, download, file structure and score. `scripts/05` to `09`:
  post-hoc checks, which do not change the score. The "linear" rows in `scripts/06` still have the
  half-step error, so use the corrected value in section 3.
- `runs/out/score.json`, `runs/logs/`, `env/versions.txt` and `data/manifest.json` (every file with its
  git hash).
- `REVIEW.md`: the adversarial review. `blind/`: the second recount. Its final report was returned to
  us as text because its tool blocked it from writing the file, so we saved that text unchanged.
- In the public copies of two blind-recount logs, we replaced the Windows account name in file paths
  with `<user>`. Nothing else in them changed.
- The authors' files, the paper source and the paper's figures are not redistributed. Neither is the
  drawing data extracted from the figures. `data/README.txt` explains how to get or rebuild what is
  missing.
