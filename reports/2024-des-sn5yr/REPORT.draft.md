# Reproduction report: DES-SN5YR cosmology results

**Draft. No blind recount or adversarial review yet. Not published.**

- Paper: DES Collaboration, *The Dark Energy Survey: Cosmology Results with ~1500 New High-redshift Type Ia Supernovae Using the Full 5 yr Data Set*, ApJL 973, L14 (2024), doi:10.3847/2041-8213/ad6f9f, arXiv:2401.02929. Values read from the Table 2 macros of the arXiv LaTeX source (July 2025 version); the journal version was not compared.
- Data: `https://github.com/des-science/DES-SN5YR`, tag 1.3, commit `e3493cb3b9505fc1f3f392d887364b50dae21439`, folder `5_COSMOLOGY/chains`. 24 files, each matching its git blob hash (`data/manifest.json`). The `main` branch was switched to the Dovekie reanalysis on 2025-11-13 and holds other chains. The GitHub repository states no licence; the Zenodo copy of v1.2 is CC BY 4.0. We redistribute none of the chains.
- Target: 33 claims, every cell of Table 2 (four data combinations, four models) and Omega_Lambda = 0.55 ± 0.10 from Section 5. Frozen in `claims.json`, SHA-256 `76c90715a178f1c7ffab666fe779ae51336757933934a47165b1acab2e3440f8`, at 2026-12-13T09:03:56-03:00, before any chain row was downloaded. We had read the chain headers (parameter names, sampler, walkers, samples), and a triage on 30/11 had seen the first lines of four chains.
- Verdict: **Partially reproduced** under the frozen rule (every row, no burn-in): 14 reproduced, 15 near misses, 4 not reproduced. The 16 claims from PolyChord chains (with BAO and 3x2pt) give 9 reproduced and 7 near misses, the worst at 1.19 steps. The 17 emcee claims give 5, 8 and 4. The 30% burn-in reading we declared in advance gives 19, 13 and 1. All four misses sit in the DES-SN5YR + Planck section, and the largest comes from one chain that has not converged (section 3).
- Date: 2026-12-13
- Hardware: Ryzen 9 3900X, CPU only, Python standard library, seconds per chain.

## 1. What this run is

We recomputed the summaries of Table 2 from the chains the collaboration deposited. This checks the step
from samples to printed numbers, not the inference. The caption gives the estimator: "the medians of the
marginalized posterior with 68.27% integrated uncertainties ('cumulative' option in ChainConsumer)". We take
the 50th, 15.865th and 84.135th percentiles, weighted for PolyChord files. The 5_COSMOLOGY README says Table 2
comes from the emcee chains. Those exist for DES-SN5YR alone and with Planck. For the two sections with BAO
and 3x2pt only PolyChord chains are deposited, so we used them and count them apart.

## 2. Results

| Section | Reproduced | Near miss | Not reproduced |
|---|---|---|---|
| DES-SN5YR alone (emcee, 9 claims with Omega_Lambda) | 5 | 4 | 0 |
| DES-SN5YR + Planck (emcee, 8 claims) | 0 | 4 | 4 |
| + BAO and 3x2pt (PolyChord, 8 claims) | 4 | 4 | 0 |
| + Planck + BAO and 3x2pt (PolyChord, 8 claims) | 5 | 3 | 0 |

The four that do not reproduce: LCDM SN+Planck Omega_M (printed 0.359 +0.014 -0.016, ours 0.347 +0.021
-0.030) and Omega_K (-0.010 ± 0.005, ours -0.0078 +0.0072 -0.0058), wCDM SN+Planck w (-0.955 +0.032 -0.037,
ours -0.959 +0.033 -0.038), w0waCDM SN+Planck w_a (-1.17 +0.55 -0.62, ours -1.14 +0.58 -0.61).
`runs/out/score.json` has every claim with its 30% burn-in value, the spread over ten blocks and the
PolyChord value for comparison.

## 3. One chain has not converged

`lcdm/lcdm_SN+planck_emcee.txt` holds 18,900 rows, 27 walkers by 700 steps; its header says 600 samples.
The other emcee chains have 5,000 to 10,000 steps. Its Omega_M median moves through the file: 0.316, 0.318,
0.326, 0.337, 0.348, 0.355, 0.362, 0.364, 0.366, 0.365 by tenth. A crude per-walker estimate of the
integrated autocorrelation time of Omega_M gives about 69 steps, so the chain holds about 10 autocorrelation
times. The paper says every emcee fit has N/tau > 50; the other seven chains give 78 to 418 by the same
estimate. The deposited PolyChord chain for the same fit gives Omega_M = 0.367 +0.018 -0.017.

So the printed LCDM + Planck row rests on a chain that is still drifting, and the number depends on how much
of it is discarded: 0.347 with nothing removed, 0.357 with 30% removed, 0.359 with 40%. This does not change
the paper's conclusions, which rest on the flat models; it means the printed curved-model constraint is less
settled than its error bars say.

## 4. Burn-in

Neither the paper nor the files state a burn-in. After seeing the results we scanned fractions of 0 to 60%
(`scripts/04_burn_scan.py`). With 40% removed, all 17 emcee claims come within 0.64 printed steps, 15 of them
within half a step; with nothing removed the worst is 13.6. The DES-SN5YR-only chains reproduce at any
fraction; the Planck chains need the cut. This suggests the table was made after discarding a large first
part of each chain. It was found after the fact, over seven fractions, and is not scored.

## 5. Files

`claims.json`, `claims.sha256`, `claims.frozen_at.txt` (frozen); `scripts/01_claims.py`, `02_recount.py`
(download and score); `03_diagnose.py` and `04_burn_scan.py` (post-hoc); `runs/out/score.json`, `runs/logs/`;
`data/manifest.json`.
