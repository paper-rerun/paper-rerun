# Adversarial review of REPORT.md (DES-SN5YR, arXiv:2401.02929)

Reviewer run of 2026-12-13. Only files under `review/` were written. Nothing outside it was changed, and `scripts/02_recount.py` was not rerun. Scripts and their logs are in this folder (`r01` to `r07`, each with a `.log`). Third-party source read for this review is in `review/ext/` (ChainConsumer 0.34.0 and 1.0.2, the cosmosis emcee sampler, Pippin's `parse_cosmomc.py`, the DES-SN5YR READMEs at commit e3493cb). `review/venv/` holds ChainConsumer 0.34.0 with numpy 1.26.4 and scipy 1.13.1 from PyPI, used only to run its summary code on the deposited chains.

Bottom line: three blockers. The headline verdict is not what the frozen rule gives, the estimator is not ChainConsumer's, and the "only this chain fails N/tau > 50" contrast in section 3 is wrong. The convergence finding itself survives, and on better evidence than the report gives. The 40% burn-in observation is, if anything, undersold.

## Blockers

### B1. The frozen rule gives "Not reproduced", not "Partially reproduced"

Sentence: "Verdict: **Partially reproduced** under the frozen rule (every row, no burn-in): 14 reproduced, 15 near misses, 4 not reproduced."

Evidence: `claims.json`, `frozen_rule.verdict`: "Reproduced if all claims reproduce, Not reproduced if fewer than half do, Partially reproduced otherwise". `frozen_rule.tolerance` defines "reproduce" as within half a printed step on all three numbers. A near miss is a separate category, not a reproduction. `runs/out/score.json` counts: 14 of 33 reproduce. Half of 33 is 16.5, and 14 is fewer than that. Check: `python -I -c "import json; print(json.load(open('runs/out/score.json'))['counts'])"`.

What it should say: "Verdict: **Not reproduced** under the frozen rule (14 of 33 claims within tolerance, fewer than half; 15 near misses, 4 misses)." After that it can give the readings that come out partial: the declared 30% burn-in (19 of 33) and the post-hoc ChainConsumer estimator (20 of 33, see B2). Saying "near misses count as half reproduced" now would mean changing the rule after the fact.

### B2. The frozen estimator is not ChainConsumer's 'cumulative', and the difference changes 9 verdicts

Sentences: report section 1, "The caption gives the estimator: ... ('cumulative' option in ChainConsumer) ... We take the 50th, 15.865th and 84.135th percentiles". `claims.json`, `secondary_readings_declared_in_advance.chainconsumer_kde`: "not attempted: ChainConsumer cumulative on samples is a CDF interpolation, which is what we do".

Evidence (source read, then run): in ChainConsumer 0.34.0 (PyPI 2022-09-04) and 1.0.x (1.0.0 on 2023-10-16, 1.0.3 on 2024-01-22), the versions that fit the October 2023 chains and the January 2024 paper, `get_parameter_summary_cumulative` calls `_get_smoothed_histogram`. `review/ext/cc/v0.34.0/analysis.py` lines 317-344 and 447-452, `helpers.py` lines 5-39, and `review/ext/cc/v1.0.2/analysis.py` lines 278-306 and 409-413 show that function:
- extents at the 1e-5 and 1 - 1e-5 points of a 2000-bin histogram;
- `bins = max(35, floor((N/k)^0.25))`, which is 35 for every file here, times `2 * smooth` with the default `smooth=3`: 210 edges;
- `gaussian_filter(hist, 3, mode="reflect")`, a Gaussian of 3 bins (the default `kde=False`);
- linear interpolation to 10,000 points, `cumsum`, normalise, `interp1d(cs, xs)` at 0.15865, 0.5 and 0.84135.

That is a smoothed-histogram CDF, not a CDF interpolation of the samples. The smoothing widens a Gaussian's interval by about 0.8% (3 bins of about 0.04 sigma each). For an error bar of 0.46 printed as two digits, that is 0.4 of a step.

Run with the real ChainConsumer 0.34.0 on the same files, frozen rule, no burn-in (`review/r04_chainconsumer.py`, log `r04_chainconsumer.log`; my independent recount reproduces score.json to 1e-6 first):

| reading | reproduced | near miss | not reproduced |
|---|---|---|---|
| frozen estimator (score.json) | 14 | 15 | 4 |
| ChainConsumer 0.34.0, no burn-in | 20 | 8 | 5 |
| ChainConsumer, 30% burn-in on emcee | 22 | 10 | 1 |
| ChainConsumer, 40% burn-in on emcee (post-hoc) | 30 | 3 | 0 |

With ChainConsumer the 16 PolyChord claims give 14 reproduced and 2 near misses, not 9 and 7. Six of the seven PolyChord near misses come from the estimator. The w0waCDM BAO+3x2pt w and wa (1.19, 0.72, 1.09, 0.92 steps) become 0.43, 0.25, 0.43, 0.44. One claim goes the other way: fw0wacdm SN-only Omega_M goes from a near miss (1.91) to a miss (2.34). Two ChainConsumer verdicts sit at exactly 0.50 steps (fwcdm SN+BAO+3x2pt Omega_M, called a near miss; flcdm SN+Planck Omega_M, called reproduced), so the boundary is decided by floating-point noise there.

What it should say: the frozen estimator is an unsmoothed sample-CDF interpolation, chosen in the belief that it matched ChainConsumer. It does not. ChainConsumer's default cumulative summary smooths a 209-bin histogram with a 3-bin Gaussian. The frozen score stands as frozen, but the report has to state the mismatch and give the ChainConsumer count as a post-hoc reading. It should drop "the worst at 1.19 steps" as evidence about the PolyChord sections, or explain that this gap is the estimator's. A KDE (`kde=True`) is possible but not the default, and the caption gives no hint of one. I did not run it.

### B3. Section 3: the N/tau contrast is wrong. The tau estimator is biased low, and the paper's N is ambiguous

Sentences: "A crude per-walker estimate of the integrated autocorrelation time of Omega_M gives about 69 steps, so the chain holds about 10 autocorrelation times. The paper says every emcee fit has N/tau > 50; the other seven chains give 78 to 418 by the same estimate."

Evidence:
1. The estimator in `scripts/04_burn_scan.py` adds one `2*c` term per visited lag, but from lag 20 on it skips lags (`lag += lag // 10`). So it sums fewer terms than the window spans and comes out low. On AR(1) series with known tau (`review/r07_tau_estimator_test.py`), true tau 39 gives 29, 66 gives 40, and 132 gives 53. emcee's own recipe (ACF averaged over walkers, Sokal window with c = 5) gives 36, 64 and 97.
2. With emcee's recipe on the deposited chains (`review/r01_convergence.py`), tau(Omega_M) and steps/tau:

| chain | steps | tau(Omega_M) | steps/tau | worst parameter steps/tau |
|---|---|---|---|---|
| lcdm SN+Planck | 700 | 92 | 7.6 | 7.5 (omega_b) |
| flcdm SN+Planck | 7000 | 160 | 44 | 42 |
| fwcdm SN+Planck | 5000 | 133 | 38 | 36 |
| fw0wacdm SN+Planck | 5000 | 180 | 28 | 23 |
| four SN-only chains | 10000 | 28-86 | 116-359 | 116 |

So under the per-walker reading, four of the eight emcee chains fall below 50, not one. Estimates on a chain this short are biased low as well: the AR(1) test with 700 steps returns 35 for a true 66. So 7.6 is an upper bound in practice.
3. The paper's footnote (main_arxiv.tex line 611) says "the number of samples in the chain is greater than 50 times the autocorrelation function". If N means all rows, every chain passes, this one included: 18,900 / 92 = 205. The report cannot say the paper's statement fails for this chain without saying which N it used.

The convergence finding itself holds, and better evidence for it is available (all from `r01`, `r02`, `r03`):
- Row order is walker-interleaved, as assumed. Identical consecutive rows of the same walker (lag 27) make up 0.601 of the rows, which matches 1 minus the 0.399 acceptance. At lag 1 the fraction is exactly 0. A walker-major file would show the reverse.
- Every iteration is written. The cosmosis emcee sampler (`review/ext/cosmosis/emcee_sampler.py`, `execute` and `output_samples`) writes all walkers at every iteration; `nsteps=10` is only the chunk size between writes. With thinning by 10, the lag-27 repeat fraction would be about 0.6^10, or 0.006. So 700 steps are 700 iterations. "samples" in the header is the number of iterations requested per walker (`is_converged` compares `num_samples >= samples`).
- 600 steps plus a 100-step resumed run. The trailing `#mean_acceptance_fraction=0.37` (999 of 2,700) matches exactly the acceptance over the last 100 steps and over no other trailing stretch. The whole-file value is 0.399. cosmosis writes the acceptance of the last process only, and `resume = T` is in the ini. The seven other chains match their whole-file acceptance, so they were single runs.
- The start is far from the posterior. Walkers start in cosmosis's default small ball (Omega_M spread 0.0007), at Omega_K = -0.039 and Omega_M = 0.315. The median log-posterior is -1847 in the first tenth and still rising later: -1093.1, -1091.4, -1090.8, -1090.8, -1090.2, -1090.3, -1090.1, -1090.2. Omega_K drifts from -0.006 to -0.011.
- Split R-hat for Omega_M is 1.78 on the whole chain and 1.97 on the last 60% (1.50 without walker 11, which lags at 0.30). 26 of 27 walkers end higher in Omega_M than they started.

What it should say, for example: "`lcdm/lcdm_SN+planck_emcee.txt` holds 700 iterations of 27 walkers (a 600-step run, as the header says, extended by 100 steps). It starts from a tight ball at Omega_K = -0.04, and its Omega_M median climbs from 0.316 to 0.365 over the file. With emcee's estimator, tau(Omega_M) is about 90 iterations, under 8 tau in total and likely fewer. Split R-hat over the last 60% is about 2. We read it as not converged. The paper's footnote requires N_samples/tau > 50. Counting iterations per walker, this chain and three other SN+Planck chains (28 to 44) fall short. Counting all rows, every chain passes." Drop "78 to 418".

## Corrections

### C1. Omega_Lambda is in Section 4.1.2, not Section 5
"Omega_Lambda = 0.55 ± 0.10 from Section 5" (also `claims.json`, `"where": "Section 5 text"`). The macro `\llcdmSN` is used at main_arxiv.tex line 661, in `\subsubsection{$\Lambda$CDM}` under `\section{Results}` (section 4), and the LaTeX comment on line 114 says "This only appears in 4.1.2 text". Fix: "from Section 4.1.2". The frozen file can keep its typo, but the report should note it.

### C2. "The DES-SN5YR-only chains reproduce at any fraction" is false
`runs/logs/04_burn_scan.log`: with no cut, four SN-only claims are near misses: fwcdm Omega_M 1.47, fw0wacdm Omega_M 1.91, w 0.83, wa 1.54. With 10% removed, three still are: 0.65, 0.83, 0.80. Fix: "the DES-SN5YR-only claims stay within two steps at every fraction and all reproduce at 40%".

### C3. Two declared secondary readings are not reported
`secondary_readings_declared_in_advance` lists `monte_carlo_error` and `polychord_sn`. The report quotes one PolyChord value and never discusses either reading.
- PolyChord SN and SN+Planck against the printed table give 0 reproduced, 6 near misses, 11 misses (`review/r08_polychord_secondary.py`). This should be in the report, because it backs the README: Table 2 matches the emcee files and does not match these PolyChord files.
- Monte Carlo error. The block spread in score.json is inflated by the burn-in transient (flcdm SN+Planck median: 1.26 steps, mostly from the first tenth). An effective-sample-size estimate (`review/r05_burn_fine.py`, n_eff = rows/tau, bootstrap at n_eff) gives standard errors of one printed step or more for several claims: fwcdm SN Omega_M 1.4/1.4/1.9 steps, lcdm SN+Planck Omega_M 2.3/2.3/2.2, fwcdm SN+Planck w 1.6/1.7/1.9, fw0wacdm SN+Planck wa 2.8/3.6/3.9. For those claims the half-step tolerance is finer than the sampling noise of the deposited chains. That noise matters only if the authors used a different chain or a different subset of rows, and a burn-in cut is such a subset. The report should say so next to the four misses. The wa miss (3.25 steps) is inside one MC standard error.

### C4. The README warning is missing from the report, and the paper settles the BAO mapping
The 5_COSMOLOGY README (fetched at e3493cb, `review/ext/cosmo_README.md`) says, under the w0waCDM heading, that Table 2 best fits come from emcee and that the PolyChord chains were "run setting loose converge requirements" and are "potentially less accurate". Read literally, the first half contradicts the BAO+3x2pt sections, which have no emcee file. The paper settles it (line 612): fits that include BAO+3x2pt "are calculated using PolyChord for both best fit and tensions". The report should cite the paper for that mapping, and should say that the four w0waCDM BAO w/wa claims come from chains the README calls loose. Those were four of the seven PolyChord near misses, though B2 shows the gap there is the estimator's.

## Notes

- N1. The 40% burn-in observation is not overstated. If anything it is undersold. A 1% scan (`r05`) puts every one of the 17 claims within 0.65 step only at 38-40%, and the count within half a step peaks at 15/17 at 39-40% with both estimators. Against 10/17 at 30% and 9/17 at 50%, that is a real peak, not a best-of-seven fluke. Null test (`r06`): independent PolyChord summaries of the same posteriors, rounded to the printed precision, get 0 of 17 within half a step at every fraction (median miss about 3 steps). Selecting among seven fractions therefore cannot produce 15/17 unless the printed numbers come from these very emcee files. Caveat: PolyChord SN+Planck files are loose (effective sample size 159 to 1,753), so this null overstates sampler noise somewhat. No default explains 40%. `cosmosis-postprocess` defaults to `burn=0` (`review/ext/cosmosis/postprocess.py` line 72). ChainConsumer 0.34/1.0 has no burn-in in the cumulative path. DES's Pippin cuts 30% of CosmoMC chains (`parse_cosmomc.py` lines 27-28), which is not 40% and not cosmosis. Suggested wording: "a cut near 40% of each emcee file (38-40% on a 1% grid) reproduces 15 of 17 emcee claims with the frozen estimator and 16 with ChainConsumer; no default in cosmosis or ChainConsumer explains it."
- N2. Section 3 should quantify "less settled than its error bars say". Later cuts and the PolyChord chain move Omega_M from 0.359 to 0.362-0.367, about +0.4 sigma, and Omega_K from -0.010 to -0.011/-0.012, toward more curvature, not less (`r01` log; score.json PolyChord -0.0117). Omega_K = -0.010 ± 0.005 is also quoted in the paper's text (line 662), not only in the table. Saying the conclusions rest on flat models is fair; the authors' Omega_K result would, if anything, move away from zero.
- N3. "24 files" covers what was downloaded. At e3493cb the four subfolders hold 35 entries: the 24, eight `_info.txt`, `flcdm_SN_emcee.txt_header` and two `.DS_Store`. A top-level `DATA_DES5YR_flcdm_polychord.txt` with its header also exists (50 live points, ini named `values_lcdm.ini`). Worth one line.
- N4. Disclosure. The pre-freeze header reading showed `samples=600` for this chain against 5,000-10,000 for the others, so its shortness was known when "no burn-in" was frozen. The report should say that explicitly. "Possibly a few rows" in the triage note is vague; say what was or was not seen, or that it is unknown.
- N5. Tone is fair overall. "has not converged" is supported (B3). I would not write "the largest [miss] comes from one chain that has not converged" without adding that the same chain reproduces with a 40% cut.

## What held up (checked)

- `claims.json` hashes to the frozen SHA-256. The 24 chain files match `data/manifest.json` sizes and git blob SHA-1 (recomputed; checked against the manifest, not against GitHub again, because the API rate limit was hit).
- arXiv source date: `main_arxiv.tex` in `src.tar.gz` is dated 2025-07-20, which fits "July 2025".
- Every number in the report's sections 2-4 matches score.json and the logs at the printed rounding: the four misses with their values, 0.347/0.357/0.359, the ten tenth-medians, 0.367 +0.018 -0.017, 19/13/1 at 30%, 0.64 and 15 of 17 at 40%, 13.6, and 1.19.
- An independent recount (numpy, sorted weighted CDF at midpoints) equals score.json for all 33 claims to 1e-6.
- Column mapping. Every claim reads the right column by exact name. The lcdm files carry `omega_k` and no `omega_lambda`, so Omega_Lambda = 1 - Omega_M - Omega_K matches the paper's definition (line 582). No duplicate or case-variant names. PolyChord `weight` is linear, non-negative, and sums to about 1; zero weights are dropped harmlessly. The emcee files have no weight column and are correctly unweighted.
- Choosing emcee over PolyChord for SN and SN+Planck is right: the README says so, and the PolyChord files miss the table badly (C3).
- Walker interleaving, no thinning, and "samples" meaning iterations per walker (B3).

## What I could not check

- Which ChainConsumer version, and which options, the authors actually used. I ran 0.34.0 only. For 1.0.2 I read the code and found the same algorithm with the same defaults, but did not run it. A KDE run was not attempted.
- Whether the authors had a longer lcdm SN+Planck chain than the deposited one.
- The journal version of Table 2.
- The DES-SN5YR repository tree through the API (rate-limited). I used the GitHub web listing and raw files instead.

## Computed versus reasoned

- Computed: B1 counts; B2 table (real ChainConsumer run); B3 tau, R-hat, row-order test, acceptance forensic, log-post trend; the AR(1) test of the estimator; C2 and C3 numbers; N1 fine scan and null test; hash checks.
- Reasoned from source: the ChainConsumer algorithm and defaults in 1.0.x; that cosmosis writes every iteration and what "samples" means; the cosmosis postprocess burn default; the reading that the 0.37 acceptance marks a resumed 100-step run (the exact match is computed, the interpretation is inferred from the cosmosis code); the 0.8% widening estimate.

## Commands

```
cd E:/Ciencia/noturno/2024-des-sn5yr
nice -n 19 python -P review/r01_convergence.py          # row order, tau, R-hat, drift
nice -n 19 python -P review/r02_burnin_shape.py         # log-post burn-in, start ball, lagging walker
nice -n 19 python -P review/r03_resume_check.py         # acceptance forensic: 600 + 100 steps
nice -n 19 review/venv/Scripts/python -P review/r04_chainconsumer.py   # ChainConsumer 0.34 vs frozen estimator
nice -n 19 review/venv/Scripts/python -P review/r05_burn_fine.py       # 1% burn scan, MC errors
nice -n 19 python -P review/r06_burn_null.py            # PolyChord null for the burn-in peak
nice -n 19 python -P review/r07_tau_estimator_test.py   # bias of the 04_burn_scan tau estimator
python -I review/r08_polychord_secondary.py             # declared PolyChord secondary reading
```
