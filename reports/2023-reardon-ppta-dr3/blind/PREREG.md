# Pre-registration: blind recount of Reardon et al. 2023 (arXiv:2306.16215)

Written after reading the LaTeX source (comments stripped) and the authors' scripts, and before opening any .npy, .npz or .json file in the repository.
Seen so far: the repository listing (paths, sizes, blob hashes), the READMEs, the .py files, psrs.dat, and the `*_pars.txt` parameter-name lists.
Repository commit: fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa. Every downloaded file is checked against its git blob hash.

Scripts read in full: both README files, process_correlations_ipta.py, correlations_utils_ipta.py, analyse_correlations_ipta.py, common_stationarity_2sliceyr_kde.py, factorLikeGWB.py, factorLikeFreespec.py, commonNoise.py, ppta_dr3_utils.py, singlePsrNoise_withgwb_fixwhite.py.
Read in part: ppta_dr3_models.py (lines 1-130 and 480-866), the _18priormin and _linear diffs, and the first 120 lines of the _informedprior diff. The other singlePsrNoise variants produce no number checked here and were only syntax-checked.

## Conventions

- Chain columns = names in the pars.txt file, then 4 PTMCMC columns (lnpost, lnlike, acceptance, PT acceptance). Columns are selected by name.
- Burn-in and thinning: none added. The shipped arrays appear to be output of the authors' own burn-in + thinning + concatenation (`get_chain` in ppta_dr3_utils.py: burn max(25%, 10000), then thin by mean autocorrelation length). If the trace check shows otherwise I will say so as post hoc.
- Summary of a parameter (PRIMARY): median with equal-tailed 16th/84th percentiles. This is what the paper says it does.
- SECONDARY summaries, always reported: (a) mean and standard deviation; (b) 68% shortest interval (HDI) around the KDE mode.
- A = 10^(log10 A). Linear amplitudes are summarised by transforming the quantiles, which is the same thing for quantiles. Separately: what you get by transforming the ROUNDED log10 values.
- Monte Carlo error (MCSE): batch means with contiguous batches, for 20 and 50 batches; the larger is used. This applies to each quantile (spread of per-batch quantiles divided by sqrt(batches)). ESS from the initial-positive-sequence autocorrelation time is also reported. File order is taken as chain order; concatenated chains make this approximate.
- Verdicts, for each printed digit group (centre, + error, - error) at its printed precision:
  - MATCH: my value rounds to the printed value.
  - MATCH-MC: it doesn't, but |difference| <= half a unit of the last printed digit + 2 MCSE.
  - NO: otherwise.
  - A symmetric "+-" is compared with both halves separately and with their mean; the mean decides.
- Non-finite rows, constant columns, duplicated rows and values outside the priors are counted before any summary. No row is removed for a primary reading, unless it is non-finite.
- Random seed, where needed: 20261130.

## Numbers

1. **CRN free index, DE440** (gamma 3.87 +- 0.36; log10 A -14.50 +0.14 -0.16). File chain_commonNoise_pl_nocorr_freegam_DE440.npy (expected 2978 x 266 from its size), columns gw_pl_nocorr_freegam_gamma and _log10_A. SECONDARY: the nmodel < 0.5 rows of the freegam_v_pl_hd_freegam_DE440 chain, and the nmodel > 0.5 rows (no BayesEphem) of freegam_v_pl_nocorr_freegam_DE440_BE. In the script, BE is added to model 1, i.e. nmodel < 0.5. Also DE421 and DE438, to see whether the paper's "consistent" holds.
2. **Abstract** A = 3.1 +1.3 -0.9 e-15, alpha = -0.45 +- 0.20. Same chain. alpha = (3 - gamma)/2. Reported both from the chain quantiles and from the rounded printed values: (3.87, 0.36), (3.9, 0.4) and (-14.50 +0.14 -0.16).
3. **gamma = 13/3**: -14.69 +- 0.05; 2.04 +0.25 -0.22 e-15. The paper says this came from the factorised likelihood. Its inputs (`<psr>_log10A_GW_p.npy`, or the single-pulsar _gwb chains) are not in the listing, so the factorised value itself CANNOT be computed. PRIMARY proxy: chain_commonNoise_pl_nocorr_fixgam_DE440.npy (expected 2967 x 265), because the paper says that chain gives "the same amplitude constraint". SECONDARY: the nmodel < 0.5 rows of fixgam_v_pl_hd_fixgam_DE440, and the arithmetic from -14.69 +- 0.05. The fixed index is 4.333 in the scripts (4.33 in singlePsrNoise_withgwb_fixwhite.py).
4. **HD free index**: gamma 3.87 +- 0.47, log10 A -14.51 +0.18 -0.20. No HD-only chain is in the listing. PRIMARY: the nmodel > 0.5 rows of chain_commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440.npy (expected 5616 x 268), hd columns. SECONDARY: ALL rows of the hd columns. This is a WRONG reading: it mixes in off-model samples, which only follow the prior. It is there to diagnose, not to claim a match.
5. **HD gamma = 13/3**: -14.68 +- 0.06. Same approach, with chain_commonNoise_pl_nocorr_fixgam_v_pl_hd_fixgam_DE440.npy (expected 5139 x 266).
6. **Bayes factors** HD/CRN ~1.5 (free) and ~2 (fixed). B = N(nmodel > 0.5) / N(nmodel < 0.5), from the chains in 4 and 5. MCSE by batch means on the model indicator, propagated to B. Because the printed values carry a "~", the tolerance is [1.25, 1.75) and [1.5, 2.5), each widened by 2 MCSE. SECONDARY: B with BayesEphem in both models, from the _BE_BE2 hypermodel chain (no printed value). Also the number of between-model switches.
7. **BayesEphem DE440**: gamma 4.02 +0.81 -0.41, log10 A -14.56 +0.16 -0.39. PRIMARY: chain_commonNoise_pl_nocorr_freegam_DE440_BE_BE2.npy (expected 2433 x 277). It is the only DE440 BayesEphem chain with a single model. SECONDARY: the nmodel < 0.5 rows of freegam_v_pl_nocorr_freegam_DE440_BE, and the nmodel < 0.5 rows of the _BE_BE2 hypermodel chain. Also whether at least one jup_orb_elements_* has a central 95% interval that excludes 0, for DE421, DE438 and DE440 (_BE_BE2 chains).
8. **Time slices.** The script says the files hold log10 A from FREE-index chains, restricted to |gamma - 4.3333| < 0.1. The paper says "fixed at -13/3".
   - Weights: for windows the script flags as upper limits, weight w = 10^(log10 A) (uniform in A). The others keep the log-uniform prior.
   - PRIMARY A (the authors' method): reflect samples at -18 and -11; Gaussian KDE with bandwidth 0.01 x std(reflected set, ddof=1); evaluate on 256 points over [-18, -11]; normalise; multiply by 10^y when flagged; then take discrete-grid quantiles. I use exact weighted grid quantiles instead of 100,000 random draws.
   - PRIMARY B (no KDE): weighted quantiles of the samples themselves, with midpoint weights.
   - Upper limit: 95th percentile. Verdicts use A for the paper's printed values. B is always shown and the two are compared.
   - First 9-yr slice: file 53040-56327. The 99.8 percentile is tested three ways: (i) the script's grid mass at y <= -14.7; (ii) grid mass at y <= -14.69; (iii) the B weighted fraction at log10 A <= -14.69.
   - "Intermediate windows (centred between 2010 and 2012)": centre = start + half length, with start = MJD 53040 + (i-1) x 365.2425, turned into a decimal year. PRIMARY set: upper-limit windows centred in [2010, 2013), both lengths pooled; the minimum and maximum upper limits are compared with 1.2 and 1.5e-15. SECONDARY sets: centres in [2010, 2012]; 6-yr windows only; 9-yr windows only; all flagged windows; all windows centred in [2010, 2013), flagged or not. If one set matches and others don't, I will say how many were tried.
   - Latest 6-yr slice: file 57423-59614, not reweighted. Quantiles 16/50/84 (PRIMARY) and 15/50/84 (the script computes percentile 15 and calls it p16).
   - Also: do the first three 9-yr upper limits lie below 2.04e-15; and the latest 9-yr amplitude, compared with the full-data value. The figure's dashed line: the caption says 1.2e-15, but the script draws -15.0 (1.0e-15). I will read its position in the arXiv figure PDF if it can be extracted.
9. **Pairwise.** Pair i -> (psr_a, psr_b) as in `get_pairs`. Inputs: corr_chains/{i}_corr_hd_{fixA, reweight_more1713}_{gaussian, epa}_{0.274, silverman}.npz (arr_0 = density, arr_1 = grid), positions.json, scrambles_02_ppta.npz, and the likelihood_ratios_*.npy files.
   - Statistic (PRIMARY, the authors' method): interpolate to 256 points over [-0.99, 0.99]; normalise by the sum and the spacing; linearly interpolate at Gamma = HD and at Gamma = 0; sum ln(HD) - ln(0) over the 435 pairs; divide by ln 10. "Varied" = reweight, "fixed" = fixA. The headline value 1.1 is compared with both, for gaussian/0.274.
   - SECONDARY: the same statistic from the original grid with no resampling, and the epa kernel.
   - Scrambles: recompute the statistic for every sky in the npz, for all 8 combinations, from the pair-level files. Compare element by element with the stored arrays (from its size, each holds 9999 values, not 10^4; the script drops the sky with ns = 0). p = fraction of skies with a statistic strictly above the observed one, over 9999. All values are reported. Printed: 0.014 (varied), 0.015 (fixed), and with Silverman 0.018 (varied), 0.012 (fixed), all gaussian. MCSE = sqrt(p(1-p)/N). MATCH if it rounds to the printed 3 decimals. SECONDARY: N = 10000 (with sky 0), and (k+1)/(N+1).
   - Scramble check: the normalised inner product sum(G G') / sqrt(sum G^2 sum G'^2) of the 435 HD values, for every pair of skies and for each sky against the real one. I report the maximum signed and absolute values, and the fraction above 0.2.
   - n_eff = 355: the definition is (sum s^-2)^2 / sum s^-4, with s = (p84 - p16)/2 of each pair's fixA samples. These samples (corr_chains/{i}_fixA.npy) are NOT in the listing, so the exact value CANNOT be recomputed. What I report instead: (a) the definition applied to the stored fixA KDE densities, where smoothing inflates s; (b) an ESTIMATE that removes the known smoothing. Gaussian smoothing plus reflection at +-1 multiplies the k-th cosine coefficient on [-1, 1] by exp(-(k pi h/2)^2 / 2). For fixA gaussian 0.274 I divide by that factor for k <= 9 (factor > 1e-4), rebuild the density, and take s from its 16/84 quantiles, as well as its standard deviation (including the minimum over pairs, against the printed 0.27). I check this method first on simulated samples. Reading (b) counts as supporting evidence, not as a recomputation of 355. Tolerance for (b): +-5. The same for the reweight densities, labelled as a secondary reading.
   - Text claims: the three lowest-support pulsars (J1744-1134, J1603-7202, J1713+0747) contribute positively to HD; J1744-1134 has the largest difference between fixed and varied amplitude.
   - positions.json against RAJ/DECJ in the .par files (ecliptic coordinates converted if needed).

## Other checks

- floor(Tspan / 240 d) with Tspan = 6605 d against the printed N_comp = 28. (Simple arithmetic gives 27.52, i.e. 27. I noticed this while reading, before any data.) The TOA span from the .tim files checks Tspan. Also 14.0 nHz = 2.26 yr = the 8th harmonic; the number of TOAs (~1.2e5); 260 parameters, from the pars files; the number of pulsars in the first 9-yr slice (23) and in the last (30), using MJD cuts and the 240-day span rule (the group-count cuts are approximated); and 16 observations for J1741+1351 (counting distinct days or observation tags).
- Priors, from 3sig/*.json: J1643-1224 red-noise log10 A bounds -15.2 and -11.5, gamma <= 2.3 (99.7%), and the claim that it is the only pulsar with a lower bound >= -17.
- Files: array shape against pars.txt length. From the listed sizes alone, chain_..._DE421_BE.npy and chain_..._DE438_BE.npy divide evenly only as 273 + 4 = 277 columns, but their pars.txt files have 279 names. To be confirmed from the headers.
- Whether the scripts run as shipped. Already found by syntax check, before the data: ppta_dr3_utils.py raises TabError under Python 3 (mixed tabs and spaces, line 152), and commonNoise.py imports it. The slice script looks for directories that aren't in the repository.
- Not computable from the listed files, and not attempted: the factorised-likelihood amplitude and its Savage-Dickey values (6.8 and 4.8), the broad-prior result (4.0 +0.3 -0.3, -14.52), the per-pulsar support figure, and the HD free spectrum.

## Not done

No new PTA inference, no container, and no enterprise installation. Any reading not listed above will be labelled post hoc, and the total number of readings tried will be reported for each number.
