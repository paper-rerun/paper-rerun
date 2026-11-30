# Adversarial review of REPORT.md (Reardon et al. 2023, PPTA-DR3)

Reviewed 2026-11-30. Nothing outside `review/` was changed. The blind-recount folder was not opened.

**Summary.** The arithmetic is right and 15 / 3 / 6 is the correct count under the frozen rule as coded. Two statements must not be published as they stand. Section 3 leaves open that the deposited last-slice file may be the wrong sample, but the paper's own vector figure plots that file. The excuse given for the n_eff miss also conflicts with the project's record of what was read before freezing. There are 12 corrections. The most important one is an omission. The burn-in reading declared in advance gives 9 of 24, which the frozen rule would call "Not reproduced".

Each finding is marked **[computed]**, **[read]** (checked against a source) or **[reasoned]**.

How to rerun: scripts are in `review/scripts/`, output in `review/out/`. Run `OMP_NUM_THREADS=2 nice -n 19 python -P review/scripts/<name>.py`. r1, r4 and r7 need the page streams first. Create `review/out/pdf` and `review/out/pdf2`, then run:
`python -I review/scripts/pdfdump.py paper/src/log10_A_time_uniformul2.pdf review/out/pdf`
`python -I review/scripts/pdfdump.py paper/src/all_factorlike_GWB.pdf review/out/pdf2`
r3 also needs `review/fetch/scrambles_02_ppta.npz`, fetched from the pinned commit. Its git hash matches.

---

## BLOCKER

### B1. Section 3: the paper's own figure shows that the deposited last-slice file is the plotted sample
> "The match could be chance. **We can't say that the paper used another window, nor that the number is wrong.** Another possibility is that the deposited file is not the sample behind the printed value."

**[computed, r1]** `paper/src/log10_A_time_uniformul2.pdf` is already on disk. It is a vector file, created 2023-06-05. Each violin is a 202-point polygon, and each blue window also has a line from p2.5 to p97.5. I calibrated both on the axis ticks and compared them with the deposited files.

| Last three 6 yr windows | Figure, p2.5 / p97.5 (log10 A) | Deposit | RMS difference in violin shape |
|---|---|---|---|
| 56692-58884 | -15.9412 / -14.3490 | -15.9686 / -14.3490 | 0.0013 |
| 57058-59249 | -15.2275 / -14.3765 | -15.2275 / -14.3765 | 0.0018 |
| **57423-59614** | **-17.5059 / -14.3490** | **-17.5059 / -14.3490** | **0.0009** |

- The shape difference uses a peak width of 1. It is at most 0.006 in all 23 windows, and at most 0.002 in the 13 blue ones.
- Against the other six blue 6 yr files, the last published violin differs by 0.030 to 0.257. Its closest wrong match, at 0.030, is 56692-58884.
- All 13 upper ends agree exactly. The lower ends are equal or one grid step apart, as random draws would give.
- In the last violin, 7.38% of the area lies below -16.5. The deposited file with the same smoothing gives 7.42%. The 16th percentile of the violin is 0.963e-15, against 0.964e-15. Matplotlib's smoothing is included in both, so these are not estimates of the true percentile.
- The violin is at MJD mid-year 2019.09. The x position, order and flags agree with the script.

So the file order, label, flag and plotted sample are settled. A 16th percentile near 2.0e-15 does not agree with the last window in the paper's own figure. What we still don't know is how the text got -0.7. It could be another window, an older run, a different interval or a typing error. The figure can't rule out that the text number came from an earlier sample.

**Attempts to get 2.7 +0.8 -0.7 from that file**
- **Random draws [computed, r5].** I repeated the authors' 100,000-draw step 400 times. Every run gave 2.70 +0.78. The lower error was 1.59 to 1.78 with p16 and 1.83 to 1.98 with p15.
- **Other intervals and priors [computed, r5; also their 05 log].** The grid HDI gives 2.700 +1.245 -0.732. The HDIs, the uniform prior in A and the half-bin-corrected CDF (2.644 +0.883 -1.625) all miss. Joining the equal-tailed upper error to the lower edge of the grid HDI gives the printed numbers, but that mixes two conventions.
- **Lower cuts [computed, r6].** Only grid cuts at log10 A = -15.941 and -15.914 gave the triple, out of every grid point up to -14.8. The same cuts applied directly to the samples never gave it. Choosing one after seeing the target is not a reading.
- **Gamma selection.** The files hold only the amplitude, so this can't be tested. It would not change the B1 result, because the figure plots these same samples.
- **File contents [computed, r5].** All values are finite and lie within the prior. Repeated values are normal for MCMC: 32,926 of 348,384 are unique.

**How much the window match means.** Very little.
- 56692-58884 and the last window have the same grid median and p84 (2.700 +0.777). Only the lower error can tell them apart **[computed]**.
- 57058-59249 also gives a lower error of 0.7 (0.687). Any window with no low-amplitude tail gives about that **[computed]**.
- With a median of 2.700, only one grid point (1.968e-15) gives a lower error that rounds to 0.7. Its neighbours give 0.6 and 0.9. As a rough guess, a tail-free window with that median would match about one time in three **[reasoned, not a p-value]**. The window was also found after the miss.
- Only one of the seven blue 6 yr windows matches on the grid. It doesn't match directly from the samples **[computed]**.

**The text should say:** "The last violin in the paper's published figure matches this deposited file (same p2.5 and p97.5, and nearly the same shape). The printed lower error of 0.7 does not agree with the 68% interval of that plotted posterior. None of the standard readings we tried reproduces it. We don't know where 0.7 came from. The window two places earlier gives it on the coarse grid, but not directly from the samples. A window without the low tail would often give about 0.7, so this is weak evidence and not an identification. The median and upper error agree, and we are not saying that the paper's conclusion about time dependence changes." Remove the sentence about the deposited file. Keep the question for the authors.

### B2. Section 4: the statement about what was read before freezing conflicts with the project's record
> "Our frozen rule describes a calculation that cannot give their number, because we froze it before we had read that script."

**[read]** The header of `scripts/01_claims.py` lists what had been read before freezing, and it includes "the two pairwise scripts". The folder has three `.py` files. `correlations_utils_ipta.py` is a helper library, so the natural reading is `analyse_correlations_ipta.py` and `process_correlations_ipta.py`. The second is the script the report says had not been read. The header never names them. That list is also missing from the report and from `seen_before_freezing` in `claims.json`. Local file times can't settle this, because reading a file online leaves no trace there.

**The text should say:** which two files they were, if a contemporary record shows it. If not, remove the "because" clause and write: "Our record says two pairwise scripts were read before freezing but does not name them, so we can't show that this one was unread." Either way, put the full list of what was read in the report.

---

## CORRECTION

### C1. A reading declared in advance is missing, and it would change the overall verdict
> "15 of 24 reproduce, 3 are near misses and 6 do not reproduce."

**[computed, r6]** The count is right, but `claims.json` also declared a reading that drops the first 25% of each full chain. Those values are in `score.json` and never reach the report. Scored with the frozen tolerance, they give **9 reproduced, 7 near misses and 8 not reproduced**. Fewer than half reproduce, so the rule would say "Not reproduced".

| Claim that changes | After the 25% cut | New verdict |
|---|---|---|
| Free-index gamma | 3.860 +0.342 -0.362 | near miss |
| Free-index log10 A | -14.492 +0.137 -0.155 | near miss |
| HD free-index log10 A | -14.514 +0.170 -0.196 | near miss |
| HD fixed-index log10 A | -14.675 +0.057 -0.059 | near miss |
| BayesEphem gamma | 4.062 +0.765 -0.405 | not reproduced |
| BayesEphem log10 A | -14.577 +0.163 -0.366 | not reproduced |

The primary score must not change. All six BayesEphem numbers match with every row and stop matching after the cut. That suggests the burn-in had already been removed, so the cut does it twice **[reasoned]**. Report the result with that explanation. Also report the other declared readings, or say where they are: the HDIs and the wider set of intermediate windows (unchanged, 1.265 to 1.529).

### C2. The n_eff explanation is incomplete, and the closest result was not found
> "Smoothing widens every pair, so 387.7 does not test the printed 355."

Widening every pair does not by itself set the direction or size of the change in n_eff. Adding the same variance to every pair evens out the weights and raises n_eff. The report also leaves out its own rough correction from the 05 log. That gives 286.2 for fixed amplitude and 272.9 for varied, far below 355.

**[computed, r3]** A reflected Gaussian KDE multiplies cosine mode k by exp(-(k pi/2)^2 h^2/2), with h = 0.274. I reversed that for each pair. This ignores second-order reflections and sampling noise.

| Highest mode kept | 4 | 5 | 6 | 7 | 8 | 10 |
|---|---|---|---|---|---|---|
| Fixed amplitude (the authors' run) | 357.1 | 357.1 | 357.8 | 363.2 | 370.6 | 431.9 |
| Varied amplitude | 358.1 | 358.0 | 358.8 | 364.6 | 383.9 | 422.0 |

Modes 4 to 6 are stable. From 7 up the correction amplifies noise, and the reconstructions oscillate below zero in 410 of the 435 fixed-amplitude pairs at mode 8. **[computed, r5]** In three synthetic sets of 435 known densities, smoothing raised n_eff by 43 to 49 (343.8 to 386.4, 333.2 to 378.3, 328.9 to 378.0). The same correction at mode 5 gave 345.7, 336.1 and 330.0, within 1 to 3 of the truth. The fixed-amplitude half-widths start at 0.27 at modes 4 to 6. The paper gives 0.27 as the smallest standard deviation, but my smallest standard deviation is about 0.30.

**The text should say:** "The kernel can explain both the direction and nearly all of the difference. An approximate, post-hoc deconvolution gives 357 to 358 for the fixed-amplitude run, against 355 printed. The result depends on where the series is cut. It does not change the score and is not an exact recount." Mention the rough 286 and 273, and why that method overcorrects.

### C3. The report does not deal with the frozen clause about claims that can't be computed
> "The score keeps it as a miss."

**[read]** The frozen rule says: "A claim we cannot compute from the deposit is listed apart and does not count." The authors' n_eff needs raw samples that are missing. The printed fixed-index A and log10 A come from the factorized likelihood, which the same frozen file lists as out of scope. But the file also defines a substitute calculation for each, so the frozen text contradicts itself.

**[computed, r6]** Listing n_eff apart gives **15 / 3 / 5 of 23**. Listing all three apart gives **15 / 2 / 4 of 21**. Both are still "Partially reproduced". Keep 15 / 3 / 6 as the primary score, because changing it now would be post hoc. Quote the clause, admit the conflict and give both alternatives.

### C4. "One miss is unexplained" is not true
> "One miss is unexplained and is the main open point"

Section 5 gives no cause for the free-index Bayes factor. The free-index A and HD gamma misses have no demonstrated cause either (C5). **Say:** "The last-slice lower error is the largest open point. The free-index Bayes factor, free-index A and HD gamma misses also have no established cause."

### C5. Noise does not explain the HD gamma miss
> "Noise explains it."

**[computed, r2]** The shift is 0.036. The block error is 0.027 to 0.032, depending on the number of blocks. The autocorrelation time is 10.8 selected rows. So the size fits two different finite samples, but a summary of the **same** rows has no Monte Carlo error. All six BayesEphem numbers match despite block errors of up to 0.096, which suggests that the authors summarised these rows, at least for that chain. **Say:** "The shift is 1.1 to 1.4 block errors. That could explain it if the paper used a different set of rows, but not if it used these. We can't tell which." Put the same caveat on free-index A.

### C6. The grid does not explain the lowest intermediate limit
> "The grid step is enough to explain the miss."

**[computed, r1/r5/r6]** The authors' own grid recipe gives 1.265, which rounds to 1.3. For the window that would have to move (54136-56327), the CDF at the point below is 0.94883. Random draws would land there in about 4.5% of runs. All ten arrows in the published figure sit the same 0.35 grid step below the deposited p95 values. Taking that as a drawing offset, the figure also plots 1.265. The offset alone is ambiguous by whole grid steps, but its constant size and the 13 matching blue windows support this reading. **Say:** "The miss is smaller than one grid step, and the direct reading (1.218) rounds to 1.2. The authors' grid recipe normally gives 1.265. We don't know which calculation gave the printed value."

### C7. The Bayes factor paragraph leaves out results already in the project
> "A block bootstrap gives a 95% interval of about 1.62 to 2.11 for 10, 20 or 40 blocks, and 1.5 is outside it."

- **The bootstrap holds up [computed, r2].** The indicator has an autocorrelation time of 8.6 rows, an effective sample size of about 656 and quarters of 1.83, 1.81, 1.96 and 1.79. An interval based on the autocorrelation is wider, 1.58 to 2.18. It still excludes 1.500, narrowly. A value printed as "~1.5" is not necessarily exactly 1.500, so "a difference, not an error" is the right tone.
- **BayesEphem is missing [computed, r2; in their 05 log].** The deposited HD and CRN chain with BayesEphem gives **0.667** (autocorrelation interval 0.57 to 0.78), which slightly favours CRN. I checked that `nmodel > 0.5` means HD there. HD gamma is constrained on those rows and the CRN parameters spread across the prior. The inverse is 1.499. That may be a coincidence and should not be called the source of "~1.5". Report 0.667 as context.
- **The table says "not computed" for the fixed-index Bayes factor.** `score.json` has an HD fraction of 0.6277 with a block error of 0.0083. That is about 0.06 on 1.686 **[computed]**.

### C8. The BayesEphem block errors are probably too small
> "It assumes the blocks are close to independent, so it can be too small for chains that mix slowly."

**[computed, r2]** This caveat applies to two rows in the table, so name them. With 20 blocks, neighbouring block medians have a lag-1 correlation of 0.52 for gamma and 0.56 for log10 A. With five blocks, the median errors are 0.051 and 0.022, not 0.031 and 0.013. Five blocks give a noisy estimate, so 1.7 times is only a guide. The autocorrelation time is about 8 rows. For CRN gamma and log10 A the error is steady from 5 to 40 blocks (0.018 to 0.020 and 0.006 to 0.008). For HD gamma it ranges from 0.027 to 0.032.

### C9. Sections 4 and 7: factorized-likelihood numbers can be read from the arXiv source
> "The factorized likelihood itself and its Savage-Dickey Bayes factors (6.8 and 4.8), because the per-pulsar files are missing."

The `.npy` files are missing, but `paper/src/all_factorlike_GWB.pdf` holds all 30 per-pulsar histograms and the total as vector lines. **[computed, r4/r7]**
- All 31 curves integrate to 0.999 to 1.001. The product of the 30 pulsars matches the published total to within 2% in the four main bins.
- The total gives log10 B = **6.837**. The product gives 6.841. Both print as **6.8**.
- The total does **not** give -14.69 ± 0.05 directly. Interpolating the histogram CDF gives -14.653 +0.043 -0.064. A Gaussian through the three highest bins gives -14.657 ± 0.047. The bin from -14.682 to -14.600 holds 65% of the mass, and 27% lies below it, so the histogram median falls inside that bin.
- The bins are 0.082 dex wide. Reading the CDF at bin centres instead of right edges shifts the median by half a bin, to -14.694 +0.043 -0.063, which is close to the printed value. **This is only a lead.** It does not show how the authors got their number, and a KDE or unbinned calculation could differ.
- I did not recover 4.8. Only changing the lower prior limit to -18 in this histogram gives 6.90. The authors have a separate script for that prior, so this does not show that 4.8 is wrong.

**Say:** the `.npy` files are missing, but the published figure allows an approximate post-hoc reading. Give 6.84. Do not use the -14.65 reading as an error claim without an independent check. The sentence that the full-array chain "supports" the same constraint needs this context, since -14.681 lies between the figure reading and the printed value. Also say that the repository README sends readers to the CSIRO data portal for "these and other files". Neither the project nor this review checked it, so "missing" means missing from the GitHub repository.

### C10. Section 6: `nmodel` does not stay near zero
> "the column it points to stays near zero, as `nmodel` should in a single-model run"

**[computed, r6]** It covers almost all of -0.5 to 0.5 (DE421: -0.49997 to 0.49827, DE438: -0.49776 to 0.49989). The standard deviations are 0.286, and a uniform distribution over that range has 0.289. **Say:** "stays between -0.5 and 0.5, as expected for one model". This still supports the shorter name list. The column counts and the six extra names are correct.

### C11. Section 3: the "interpolated CDF" row is off by half a bin, and "about twice" is too low
> "same KDE, interpolated CDF | 2.561 +0.856 -1.575"
> "its lower error is about twice the printed one"

**[computed, r5]** Script 06 puts each bin's full cumulative mass at the bin centre, which shifts the quantiles down by half a grid step. Placing it at the bin edges gives **2.644 +0.883 -1.625**. The same problem affects that script's "linear" values for the other two windows, which the report does not use. The lower error is 1.654, or 2.4 times 0.7 (1.633, 2.3 times, from the samples). The lack of a match does not change.

### C12. The description of the target is wrong
> "Target: 24 numbers from the text and captions"

**[read/computed, r6]** These are **24 claims containing 48 printed numbers**: 12 intervals with three numbers each, plus 12 single values. Free-index A and alpha come from the abstract, and fixed-index A from the abstract and conclusions. **Say:** "24 claims (48 printed numbers) from the abstract, text and captions".

---

## NOTE

1. **The scrambled skies are in the repository.** "We did not recompute those ratios" is true, but `scrambles_02_ppta.npz` (39.7 MB) is at the pinned commit. **[computed, r3]** I recomputed all four sets. They match the 9,999 stored values to within 1e-12, and the counts are 137, 149, 181 and 121. The file has 10,001 skies. The stored set is skies 1 to 9,999, so "starts saving at the second sky" fits. Including skies 0 and 10,000 changes none of the counts. The report could add this as a post-hoc check.
2. **Error column for the p-values.** "None" is misleading. A binomial error for 137 of 9,999 is about 0.0012, and the skies are not fully independent. The paper prints these values with "≲", so keep it in the table. The Silverman log10 ratios, 1.010 (varied) and 1.188 (fixed), are in `score.json` but not in the report.
3. **Some claims overlap.** Free-index gamma and alpha use one column, and so do free-index log10 A and A. The same is true of fixed-index log10 A and A. Three misses (free-index A, alpha and fixed-index A) are transformations of columns already scored. The four p-values use related densities and the same skies. Say that 15 of 24 does not mean 24 independent tests.
4. **Some verdicts are close to the limits.** Alpha misses the near-miss limit by 0.06 of a step, and its block errors are about one step. HD fixed-index log10 A passes at 0.48 steps and BayesEphem log10 A at 0.47. For BayesEphem, the block errors are far larger than the 0.005 tolerance. The verdict measures agreement with the printed digits, not statistical agreement. If `~2` had used the same 0.1 step as `~1.5`, 1.686 would be "not reproduced". The report already says that these two verdicts can't be compared.
5. **The deposited plotting script is not exactly the version behind the figure.** **[read/computed]** It draws the dashed line at -15.0. The published figure has it at -14.9255, which is 1.187e-15 and fits the caption's rounded 1.2e-15. The sample files still match the figure (B1). Call it "the deposited script", not proof of the authors' final calculation.
6. **An unscored number.** The conclusions give the first 9 yr limit as log10 A < -14.92. The frozen recipe gives -14.9255, which rounds to -14.93, and the direct reading gives -14.946. Under the same tolerance, the recipe would be a near miss at 0.55 steps. Mention it as unscored, next to the method caveat for 1.2 and 1.133.
7. **A BayesEphem model comparison is also in the deposit.** **[computed, r2/r5; read in `commonNoise.py`]** In `..._v_pl_nocorr_freegam_DE440_BE`, 2,418 of 2,440 rows are in model 1, about 110 to 1. Its Jupiter parameters have standard deviations of 0.028 to 0.029, as wide as the prior, so BayesEphem looks inactive there. The other model's 22 rows have 0.011 to 0.027. The code also adds BayesEphem to the first model when the argument is `BE`. That favours the model without BayesEphem, but 22 rows can't give a precise ratio. It is useful context for the paper's "weak evidence for SSE errors", not a contradiction.
8. **Tone.** The report is mostly careful and does not accuse the authors. After B1, describe the last-slice result as a mismatch between a printed error and the paper's figure, not as an error with a known cause. Credit the authors for depositing files that reproduce the figure and the scrambled ratios so closely.

---

## What held up

- **Frozen files [computed].** `sha256sum -c` passes, and the hash matches the report. By local file times, the freeze was at 10:53:33.08 and the first `.npy` arrived at 10:53:35.37. That fits "before any chain was downloaded", but local times are not independent proof. The source time and size stored in the 10:55 `.pyc` match the current `04_recount.py`, and `score.json` was written later, at 11:06. Outside `review/`, no project file is newer than the report. I found no sign of a post-hoc score change. The report discloses the later line-ending edit to `claims.sha256`, but I can't check its earlier bytes. `claims.json` contains the alpha warning.
- **Download [computed].** All 1,823 files (199.68 MB) match a pinned tree listing that I fetched separately. The listing has no licence file, and neither README states a licence. The arXiv `.tex` and `.bbl` contain no "github". I did not check the journal version.
- **Full chains [computed, r2].** My own quantile code matches all 11 full-chain interval claims, and the two Bayes factors match too. The 716 switches and 64.9% HD are correct. In both HD chains that we score, the parameter spreads confirm which side of `nmodel` is HD. `BE_BE2` is the only deposited plain DE440 BayesEphem chain, and it matches all six printed numbers. The five scored chains have no non-finite values or exact duplicate rows. The unscored DE421 and DE438 chains have 16 and 938 duplicate rows.
- **Slices [computed, r1/r5/r6].** A separately coded, binned KDE reproduces the last seven 6 yr windows, the first 9 yr limit, and the 1.265 in both intermediate windows that give it. The published figure independently supports the flags, the order and the limits, apart from the arrow offset in C6. I read the authors' code for reflection, grid, reweighting and `np.percentile(draws, 15)`, and the report describes them correctly. The 2010.0 to 2012.0 rule is applied as written. The wider range adds only one 6 yr window, which also gives 1.529, so neither limit changes. I read the direct limits, percentile, five fifths and truncated readings in the logs and their code, but did not rewrite all of them.
- **Pairs [computed, r3].** The log10 ratios are 1.136 and 1.078. All p-value counts are exact. The direct n_eff values are 387.1 and 386.3, against their 387.7 and 386.7. The small difference comes from using the native density grid and a trapezoid CDF.
- **Conversions and quotes [computed/read].** The alpha arithmetic is right, and -14.69, -14.64 and -14.74 give 2.04 +0.25 -0.22. The caption, text and abstract values are matched to the correct statements, except for the substitutions in C3. The paper does say "the same amplitude constraint", and the context is fair. "Varied" and "fixed" match the `reweight` and `fixA` files. The raw per-pair samples that `process_correlations_ipta.py` reads are not in the pinned tree.
- **Gamma selection [read].** The report describes the mismatch between the text, the `freegam` names and the commented-out cut correctly. It also correctly says that the amplitude files can't settle it.

## Suspicions of mine that were wrong

- I suspected the wrong last-slice file, order or flag, or the missing random draws. The figure and 400 repeats of the draws ruled these out.
- I thought the Bayes factor bootstrap might be far too narrow. The autocorrelation interval is a little wider and still excludes 1.500.
- I suspected that the BayesEphem HD chain had its `nmodel` sides reversed, because its inverse ratio is 1.499. The parameter spreads show that they are not reversed.
- I thought smoothing might move n_eff the wrong way, or not far enough. The synthetic tests and the mode 4 to 6 deconvolution support most of the change.
- I suspected that the stored p-value ratios might not match the deposited skies and densities. They match to within 1e-12.

## What I could not check

- How the authors got -0.7, -14.69, 3.1, the HD gamma of 3.87 or "~1.5".
- n_eff from the raw samples. C2 is an approximate deconvolution.
- The gamma selection in the slices, the sampling, and the thinning or burn-in before deposit.
- The broad-prior run. No deposited chain has a name that identifies it. I did not download or summarise the free-spectrum and ORF spline chains, and I did not extract values from its published figure.
- The 4.8 Savage-Dickey value, the CSIRO portal, the journal PDF, and what was read online before freezing.
- Whether the 0.35-step arrow offset comes entirely from Matplotlib. I did not rerun the figure.

## View of the headline

**15 reproduced, 3 near misses and 6 not reproduced is the correct primary count, and "Partially reproduced" should stay.** Publish it with the 9 / 7 / 8 burn-in result, why that cut probably removes burn-in twice, the two counts that list claims apart (15 / 3 / 5 and 15 / 2 / 4), and a note that the claims overlap. The last-slice mismatch is real in both the deposit and the published figure. The other-window explanation is weak, and the cause is unknown. Fix B1 and B2 before publishing.
