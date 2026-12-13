# PREREG: blind recount of DES-SN5YR cosmology (arXiv:2401.02929, ApJL 973 L14)

Written after reading the paper source (arXiv v4, with v3 diffed), the repo docs, file listings, the
comment headers and `_info.txt` files, and row/field counts. No chain data row has been opened.
This file is frozen once its sha256 is recorded. Departures go in a separate POST-HOC section of REPORT.md.

## Inputs (pinned)

- Paper: arXiv e-print 2401.02929 v4 (`main_arxiv.tex`), macros lines 77-195. v3 differs only in
  `\klcdmSNP` (v3: +0.010, v4: -0.010) and `\llcdmSN` (v3: 0.55+-0.17, v4: 0.55+-0.10), both
  acknowledged as post-publication corrections in v4.
- Repo: des-science/DES-SN5YR, tag `1.3`, commit e3493cb3b9505fc1f3f392d887364b50dae21439
  (2025-03-27, last commit before `main` switched 5_COSMOLOGY to DES-Dovekie nautilus chains in Nov 2025).
  The Table 2 chain blobs are byte-identical to commit 403c761d11 (2024-04-24). Every file checked
  against its git blob sha1 (all OK, `runs/logs/download_1.3.log`).
- Secondary: commit 478a874dff (2024-04-11), which still held the no-low-z / z<0.85 emcee chains and
  Planck-only chains later deleted. Used only for Table 3 and Planck-only numbers
  (`runs/logs/download_478a874.log`, all blob sha1 OK).

## Paper statements on summarisation (what is being reproduced)

- Sec 4: "median of the marginalized posterior and cumulative 68.27% confidence intervals".
- Table 2 caption: medians, 68.27% integrated uncertainties, "'cumulative' option in ChainConsumer".
- Sec 4: emcee for best fits, PolyChord for tension metrics, except fits including BAO+3x2pt, which use
  PolyChord for both. 5_COSMOLOGY/README: "All the best-fit values presented in Table 2 are measured
  from the emcee chains".
- No burn-in is stated anywhere (paper or README).
- chi2 column: "maximum likelihood of the entire parameter space"; `_info.txt`: chi2 = -2*(like-norm).

## Cell -> file mapping

Primary reading (M1, paper + README):
| Data combination | File (per model m in flcdm, lcdm, fwcdm, fw0wacdm) | Sampler | Weights |
|---|---|---|---|
| DES-SN5YR | `m/m_SN_emcee.txt` | emcee | equal |
| + Planck | `m/m_SN+planck_emcee.txt` | emcee | equal |
| + BAO+3x2pt | `m/m_SN+eBOSS+3x2pt.txt` | PolyChord | `weight` column |
| + Planck + BAO+3x2pt | `m/m_planck+SN+eBOSS+3x2pt.txt` | PolyChord | `weight` column |

Alternative reading (M2): PolyChord files `m/m_SN.txt` and `m/m_SN+planck.txt` for the first two blocks.
Choice rule: M1 is the answer of record. M2 is reported alongside; if M2 matches a cell M1 misses, that is
reported as a post-hoc observation, not a substitute.

## Parameters

Omega_m = `omega_m`; Omega_K = `omega_k`; w0 = `w`; wa = `wa`. Derived: Omega_Lambda = 1 - omega_m - omega_k.

## Estimators (pre-registered candidates)

- E1 (primary): weighted quantiles at 0.5, 0.15865, 0.84135 (68.27% central, cumulative), with
  interpolation on the weighted empirical CDF (midpoint rule). Printed as median, +(q84-q50), -(q50-q16).
- E2: ChainConsumer-like: weighted histogram over [min, max] of the samples with
  bins = clip(int(n_eff/50), 20, 2000), n_eff = (sum w)^2 / sum w^2, Gaussian smoothing sigma = 3 bins, linear interpolation of the cumulative at the same three levels.
  Note: I do not know ChainConsumer's exact binning; E2 is an approximation, used only to bound how much
  a smoothed-histogram CDF can move the result.
- E3 (diagnostic only): mean +- std.
- Symmetric printing: the paper prints "+-x" when the two sides round equal; I compare both sides anyway.

## Burn-in (emcee only; PolyChord has none)

Candidates: B0 = 0 (primary, literal: nothing stated), B10, B20, B30, B50 = fraction of steps dropped
per walker. Row layout assumed step-major: row r = step r//W, walker r%W (W = walkers in header).
Layout check before use: fraction of exactly repeated values at lag W must be far above lag 1.
Choice rule: B0 is the answer of record. Others reported in a sensitivity table. If B0 fails a cell
and some other B passes, I report how many readings were tried (5 burn-ins x 2 estimators x 2 maps
= 20) and treat the match as weak evidence.

## Tolerances / verdicts (parameter cells)

Let u = one unit in the last printed digit.
- EXACT: my value rounds to the printed value (each of median, +err, -err).
- MATCH: every number within 1u.
- NEAR: within 2u, or within 1u + 2x my Monte Carlo SE.
- MISMATCH: otherwise.
MC SE of the median: emcee: split walkers into 8 groups, SE = std(group medians)/sqrt(8);
PolyChord: 200 weighted bootstrap resamples.

## chi2 column

chi2 = -2*(max_like - norm). like = `like` column (PolyChord) or `post - prior` (emcee).
norm = sum of `*_norm` in `_info.txt` for the BAO combos (6038.267 + 36.488), 0 for SN and SN+Planck
(no info file; planck_norm and desy5sn_norm are 0 in the info files).
Tolerance: |delta| <= 1 MATCH (integer rounding), <= 3 NEAR (sampling of the maximum), else MISMATCH.
A sampled maximum can only overestimate chi2_min, so a mine-lower-than-printed result by >1 is notable.
Arithmetic of each chi2/dof ratio and the dof recipe (N_eff=1735 + 615 CMB + 8 BAO + 471 3x2pt
minus number of cosmological parameters) also checked.

## Other numbers checked (all E1, B0, M1 files unless stated)

1. Omega_Lambda, LCDM, SN only: `lcdm/lcdm_SN_emcee.txt`, Omega_L = 1 - Om - Ok per sample.
   Printed v4 0.55+-0.10, v3/published 0.55+-0.17. Also report the naive quadrature
   sqrt(sig_m^2+sig_k^2) as the candidate explanation for 0.17.
2. P(q0 >= 0), LCDM SN only, q0 = Om/2 - OL: fraction of samples. Printed 2e-7 (5.2 sigma).
   With 320000 samples the floor is ~3e-6, so only "consistent / not consistent" can be said.
3. q0 flat: printed -0.530+0.018-0.017. Candidate (a): flat LCDM q0 = 1.5 Om - 1 from `flcdm_SN_emcee`.
   Candidate (b): it is a cosmographic fit (camilleri24) and not computable from the deposit.
4. Q_H(z=0.2) = 0.5[Om(1+z)^3 + (1+3w)(1-Om)(1+z)^(3(1+w))] from `fwcdm_SN_emcee`. Printed -0.340+-0.032.
5. Age H0 t0, flat LCDM SN only (0.921+-0.013), flat w0wa SN only (0.86+-0.02), Planck flat LCDM
   (0.950+-0.007 from `flcdm_planck.txt`, commit 478a874). Radiation neglected (primary); with radiation
   Omega_r h^2 = 4.18e-5 * (1+0.2271*3.046) at h = 0.7 as a sensitivity check. Numerical integral of
   dt = da / (a H(a)).
6. w^Planck (Planck alone, Flat wCDM) = -1.51+0.27-0.18 from `fwcdm/fwcdm_planck.txt` (commit 478a874).
7. Table 3 (Appendix): Om, w, wa medians from `*_SN_nolowz_emcee.txt` and `*_SN_lessthan_z085_emcee.txt`
   (commit 478a874), flcdm/fwcdm/fw0wacdm. Table 3 prints symmetric +- errors, so estimator candidates
   E1 and E3 both pre-registered; verdict by the same tolerance on whichever is stated (report both).
   The Planck-like-prior rows (wfit) and the shift significances (100 sims) are not computable.
   Shift Delta values are also checked as differences of printed numbers (sign convention).
8. Text sigmas ("slightly over 2 sigma", "within 2 sigma", "approximately 2 sigma apart") checked only
   as arithmetic on printed numbers, not recomputed.

## File checks

- Rows vs walkers x samples in header (emcee); rows vs `#nsample` (PolyChord).
- Non-finite values; values outside the header prior ranges; `post` finite.
- Per-walker acceptance (fraction of steps with a change) vs header `mean_acceptance_fraction`; stuck walkers.
- Integrated autocorrelation time tau per parameter (emcee-style: walker-averaged ACF, Sokal window c=5).
  Footnote claim N_samples/tau > 50: primary reading N_samples = steps per walker; also report
  total samples / tau.
- Drift: median of first half vs second half of steps, in units of posterior std; split R-hat across walkers.
- Footnote claim walkers >= 2 x n_varied.
- PolyChord settings vs footnote (live points >= 60, repeats >= 30, tolerance 0.1, LCDM all-combined weaker),
  and presence of the end-of-run `#nsample/#log_z` lines.
- `_header` twin files: data rows identical to the main file (only the column line differs).
- Prior ranges in headers vs Appendix B table.

## Facts already seen in headers before freezing (no data rows involved)

- `lcdm_SN+planck_emcee.txt`: header walkers=27 samples=600, but 18900 rows = 27 x 700; two
  `#mean_acceptance_fraction` lines at file lines 16326 and 19027 (600-step run plus a 100-step resume).
- `lcdm_planck+SN+eBOSS+3x2pt.txt`: no `#nsample`/`#log_z` end lines (every other PolyChord file has them);
  header tolerance = 0.01.
- PolyChord `fw0wacdm_SN+planck.txt` live_points = 30; `DATA_DES5YR_flcdm_polychord.txt` live_points = 50.
- `_info.txt`: desy5sn_n = 1828 in the four SN+eBOSS+3x2pt runs vs 1829 in the four all-combined runs;
  flcdm/fwcdm/lcdm SN+eBOSS+3x2pt headers point to `SNDATA/hubble_diagram.txt`, others to
  `SNDATA/1635/hubble_diagram.txt`.
- Several header prior ranges differ from Appendix B (e.g. fwcdm SN emcee: Om (0,1), w (-2,0.5)).
