# Reproduction report: Search for an Isotropic Gravitational-wave Background with the Parkes Pulsar Timing Array

**Draft. The blind recount and the adversarial review are still missing. Not published.**

- Paper: D. J. Reardon et al., *Search for an Isotropic Gravitational-wave Background with the Parkes Pulsar Timing Array*, The Astrophysical Journal Letters 951, L6 (2023). DOI 10.3847/2041-8213/acdd02, arXiv:2306.16215. Values were read from the arXiv LaTeX source with comments stripped, not from the journal PDF.
- Data and code: `https://github.com/danielreardon/PPTA-DR3`, commit `fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa`. We downloaded 1,823 files (199.7 MB) and each one matches its git blob hash. The repository states no licence, so we redistribute nothing from it. The paper does not cite this repository.
- Target: 24 numbers from the text and captions, frozen in `claims.json`, SHA-256 `bf03b5e2cd793b7fa31683214fa5b24dc8d960c2b00df53327e3a833c4be6a13`, at 2026-11-30T10:53:33-03:00, before any chain was downloaded.
- Verdict: **Partially reproduced** under the frozen rule: 15 of 24 reproduce, 3 are near misses and 6 do not reproduce. At least three of the nine misses say more about our choice of target than about the paper (sections 4 and 5). One miss is unexplained and is the main open point: the lower error of the most recent 6 yr slice.
- Date: 2026-11-30
- Hardware: Ryzen 9 3900X, CPU only, low priority. Python 3.12.10, numpy 2.5.0.

## 1. What this run is

The paper looks for a common-spectrum process and Hellings-Downs correlations in 30 pulsars. We did
not rerun the inference. We recomputed the published summaries from the authors' deposited chains and
pair densities. This checks the step from samples to printed numbers and says nothing about whether
the sampling was right.

The full-array chains are small. The five we score have between 2,433 and 5,616 rows. For each
percentile of a full-chain claim we give a Monte Carlo error from the spread over 20 contiguous
blocks. It assumes the blocks are close to independent, so it can be too small for chains that mix
slowly. It does not cover the slice claims (section 3 shows fifths of those chains instead).

**The rule, frozen in advance:** median and 16th/84th percentiles of the rows as deposited, with no
burn-in, thinning or reweighting. A number reproduces within half of its last printed step. Up to two
steps is a near miss. An interval needs all three numbers, and its verdict follows the worst one. The
slice claims use the authors' KDE recipe, except that we read the percentiles off the gridded CDF
where their script draws 100,000 random values. The pair claims use their likelihood calculation.

## 2. Results

Error in the last column is the block error of the median, p84 and p16.

| Claim | Printed | Ours | Verdict | Error |
|---|---|---|---|---|
| Free index, gamma | 3.87 +0.36 -0.36 | 3.869 +0.359 -0.364 | reproduced | 0.018, 0.018, 0.023 |
| Free index, log10 A | -14.50 +0.14 -0.16 | -14.496 +0.138 -0.159 | reproduced | 0.008, 0.009, 0.009 |
| Free index, A (1e-15) | 3.1 +1.3 -0.9 | 3.192 +1.192 -0.978 | near miss | 0.059, 0.092, 0.048 |
| Free index, alpha | -0.45 +0.20 -0.20 | -0.435 +0.182 -0.179 | not reproduced | 0.009, 0.012, 0.009 |
| Fixed index, log10 A | -14.69 +0.05 -0.05 | -14.681 +0.047 -0.054 | near miss | 0.001, 0.002, 0.001 |
| Fixed index, A (1e-15) | 2.04 +0.25 -0.22 | 2.086 +0.238 -0.244 | not reproduced | 0.007, 0.008, 0.006 |
| HD, free index, gamma | 3.87 +0.47 -0.47 | 3.906 +0.483 -0.463 | not reproduced | 0.027, 0.035, 0.037 |
| HD, free index, log10 A | -14.51 +0.18 -0.20 | -14.514 +0.177 -0.196 | reproduced | 0.009, 0.013, 0.014 |
| HD, fixed index, log10 A | -14.68 +0.06 -0.06 | -14.675 +0.060 -0.059 | reproduced | 0.002, 0.002, 0.002 |
| Bayes factor HD/CRN, free index | ~1.5 | 1.846 | not reproduced | see section 5 |
| Bayes factor HD/CRN, fixed index | ~2 | 1.686 | reproduced | not computed |
| BayesEphem, gamma | 4.02 +0.81 -0.41 | 4.023 +0.809 -0.407 | reproduced | 0.031, 0.096, 0.034 |
| BayesEphem, log10 A | -14.56 +0.16 -0.39 | -14.562 +0.163 -0.385 | reproduced | 0.013, 0.013, 0.055 |
| First 9 yr, 95% limit (1e-15) | 1.2 | 1.187 | reproduced | not computed |
| First 9 yr, percentile of -14.69 | 99.8 | 99.82 | reproduced | not computed |
| Intermediate windows, lowest limit | 1.2 | 1.265 | near miss | not computed |
| Intermediate windows, highest limit | 1.5 | 1.529 | reproduced | not computed |
| Last 6 yr, A (1e-15) | 2.7 +0.8 -0.7 | 2.700 +0.777 -1.654 | not reproduced | see section 3 |
| log10 likelihood ratio HD/CRN | 1.1 | 1.136 varied, 1.078 fixed | reproduced | none |
| p, varied amplitude | 0.014 | 0.0137 (137 of 9,999) | reproduced | none |
| p, fixed amplitude | 0.015 | 0.0149 (149 of 9,999) | reproduced | none |
| p, varied, Silverman | 0.018 | 0.0181 (181 of 9,999) | reproduced | none |
| p, fixed, Silverman | 0.012 | 0.0121 (121 of 9,999) | reproduced | none |
| n_eff | 355 | 387.7 | not reproduced | see section 4 |

For the p-values we recomputed the observed ratio and compared it with the authors' stored ratios for
the scrambled skies. We did not recompute those ratios. The text says 10^4 skies and the files hold
9,999 values, because the script starts saving at the second sky.

`~2` was frozen with a step of 1, so the rule accepts anything from 1.5 to 2.5. That is much easier to
pass than `~1.5`, frozen with a step of 0.1. The two verdicts should not be compared.

The slice limits depend on the method. Without the KDE, the samples weighted by A give 1.133e-15 for
the first 9 yr. That would round to 1.1, not 1.2. The same direct reading gives 1.218e-15 and
1.480e-15 for the lowest and highest intermediate limits. The authors' 256-point grid has steps of
0.0275 dex, or 6.5% in A.

## 3. The most recent 6 yr slice

The paper gives 2.7 +0.8 -0.7 for "the most recent 6 yr slice". The last deposited 6 yr file covers MJD
57423 to 59614. Its median and upper error agree with the paper, but its lower error is about twice
the printed one:

| Reading | A (1e-15) |
|---|---|
| frozen rule (authors' KDE and grid) | 2.700 +0.777 -1.654 |
| same, using the 15th percentile | 2.700 +0.777 -1.888 |
| same KDE, interpolated CDF | 2.561 +0.856 -1.575 |
| directly from the samples | 2.679 +0.732 -1.633 |
| samples with log10 A > -16 | 2.784 +0.670 -0.793 |
| samples with log10 A > -15 | 2.836 +0.656 -0.640 |
| median with the 68% HDI in A | 2.679 +1.071 -0.678 |
| median with the 68% HDI in log10 A | 2.679 +1.207 -0.582 |
| uniform prior in A | 2.971 +0.668 -0.614 |

The 15th percentile is there because the script stores `np.percentile(draws, 15)` in its variable
`p16`. The posterior has a tail at low amplitude: 7.4% of the samples lie below log10 A = -16.5. Over
five contiguous fifths of the file, the direct lower error ranges from 1.21 to 2.00. None of these
readings gives 2.7 +0.8 -0.7.

The window two places earlier, MJD 56692 to 58884, gives 2.700 +0.777 -0.732 on the authors' grid,
which rounds to the printed numbers. We found it after seeing the miss, by checking the last three
windows, and the grid is coarse. Directly from the samples that window gives 2.750 +0.719 -0.664,
which does not round to them. The match could be chance. **We can't say that the paper used another
window, nor that the number is wrong.** Another possibility is that the deposited file is not the
sample behind the printed value. The authors can check this.

## 4. Targets we chose badly

**n_eff.** The authors compute it in `process_correlations_ipta.py`, from the raw samples of each pair
(`corr_chains/{i}_fixA.npy`). Those files are not in the repository. We only have densities already
smoothed with a kernel, and they give 385 to 388 depending on the kernel and the amplitude treatment.
Smoothing widens every pair, so 387.7 does not test the printed 355. Our frozen rule describes a
calculation that cannot give their number, because we froze it before we had read that script. The
score keeps it as a miss.

**Fixed-index A and log10 A.** The paper gets -14.69 ± 0.05 from the factorized likelihood, and the
per-pulsar files its script reads are not in the repository. We compared it with the full-array
fixed-index chain, because the paper says that one gives "the same amplitude constraint". It gives
-14.681 +0.047 -0.054, a shift of 0.009, about a fifth of the interval half-width. That supports the
sentence, but it does not recompute the printed number. Converting -14.69, -14.64 and -14.74 gives
A = 2.04 +0.25 -0.22, as printed. Our full-array chain gives 2.086, so it cannot settle how the printed A
was obtained.

## 5. Smaller differences

**alpha.** alpha = (3 - gamma)/2. The caption's gamma = 3.87 ± 0.36 gives -0.435 ± 0.18, and the chain
gives -0.435 +0.182 -0.179. The abstract prints -0.45 ± 0.20, which is exactly what the rounded
3.9 ± 0.4 in the text gives. We wrote this down before the download. Rounding before converting is the
simplest explanation, but we can't prove it.

**Free-index A.** The chain gives 3.19 with a block error of 0.06, and 10^-14.50 is 3.16. Both round to
3.2, and the abstract prints 3.1. The difference is under two block errors, so on its own it is weak.
The printed edges, 2.2 and 4.4, match both the chain and the converted caption values.

**HD gamma.** The shift is 0.036 and the block error of the median is 0.027. Noise explains it.

**Bayes factor, free index.** The chain spends 64.9% of its 5,616 rows on HD, with 716 switches between
models. A block bootstrap gives a 95% interval of about 1.62 to 2.11 for 10, 20 or 40 blocks, and 1.5
is outside it. The paper writes "~1.5" and gives no uncertainty. The deposited rows are few and may
be thinned, so we record a difference, not an error.

**Lowest intermediate limit.** 1.265 on the grid against a printed 1.2. The next grid point down is
1.187, and the direct reading is 1.218. The grid step is enough to explain the miss.

## 6. Two name lists that do not fit their chains

Neither chain is used in the 24 claims. `chain_commonNoise_pl_nocorr_freegam_DE421_BE.npy` and the
DE438 one have 277 columns each, but their `_pars.txt` files list 279 names. A full list would have
273, with four sampler columns after them. The six extra names are `sat_orb_elements_0` to `_5`. If
they are dropped, what is left has the same order as the matching `_BE_BE2` list. The common gamma and
log10 A come before them, in columns 264 and 265, so they read the same either way. With the file's
own list, `nmodel` lands past the last column. With the shorter list, the column it points to stays
near zero, as `nmodel` should in a single-model run.

## 7. Out of scope

- The factorized likelihood itself and its Savage-Dickey Bayes factors (6.8 and 4.8), because the
  per-pulsar files are missing.
- The broad-prior run (gamma 4.0, log10 A -14.52), because no chain with a name that identifies it is
  in the repository.
- Values the paper shows only in figures, and the inference itself.
- Whether the slices were sampled with a fixed index. The text says so, but the slice files are named
  `freegam`. The commented-out code that wrote them kept free-index samples within 0.1 of
  gamma = 4.3333. The files hold only amplitudes, so we can't check which one was used.

## 8. Files

`claims.json`, `claims.sha256` and `claims.frozen_at.txt` (frozen); `scripts/00` to `04` (extraction,
freezing, download, structure and score); `scripts/05` and `06` (post-hoc checks, which don't change
the score); `runs/out/score.json`; `runs/logs/`; `env/versions.txt`; `data/manifest.json` (every file
with its git hash). The `claims.sha256` file was first saved with a Windows line ending, which broke
`sha256sum -c`. We later changed only that line ending. The hash and `claims.json` did not change.
