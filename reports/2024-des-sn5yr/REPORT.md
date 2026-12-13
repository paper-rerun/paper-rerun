# Reproduction report: DES-SN5YR cosmology results

- Paper: DES Collaboration, *The Dark Energy Survey: Cosmology Results with ~1500 New High-redshift Type Ia Supernovae Using the Full 5 yr Data Set*, ApJL 973, L14 (2024), doi:10.3847/2041-8213/ad6f9f, arXiv:2401.02929. Values read from the Table 2 macros of the arXiv LaTeX source (v4, July 2025). The journal version was not compared. v4 corrects two macros from v3: the ΛCDM SN+Planck Omega_K sign and the Omega_Lambda error.
- Data: `https://github.com/des-science/DES-SN5YR`, tag 1.3, commit `e3493cb3b9505fc1f3f392d887364b50dae21439`, folder `5_COSMOLOGY/chains`. We downloaded 24 of the folder's files, each matching its git blob hash (`data/manifest.json`). The Table 2 chains are byte-identical to the April 2024 commit `403c761d11` (blind recount). The `main` branch was switched to the Dovekie reanalysis on 2025-11-13 and holds other chains. The GitHub repository states no licence; the Zenodo copy of v1.2 is CC BY 4.0. We redistribute none of the chains.
- Target: 33 claims, every cell of Table 2 (four data combinations, four models) and Omega_Lambda = 0.55 ± 0.10 from Section 4.1.2. Frozen in `claims.json`, SHA-256 `76c90715a178f1c7ffab666fe779ae51336757933934a47165b1acab2e3440f8`, at 2026-12-13T09:03:56-03:00, before any chain row was downloaded. Before freezing we had read the chain headers: parameter names, sampler, walkers and samples, including `samples=600` in the ΛCDM SN+Planck file. A triage on 30/11 had seen the first lines of four chains.
- Verdict: **Not reproduced under the rule we froze**, because 14 of 33 claims reproduce, 15 are near misses and 4 do not, and the rule calls fewer than half "Not reproduced". Our estimator was the wrong one, though. Run through ChainConsumer 0.34.0 itself (post hoc), the same files give 20, 8 and 5. Every cell comes within 0.55 printed steps once about 40% of each emcee chain is discarded, which the paper does not mention. One emcee chain, ΛCDM with Planck, has not converged, and the printed values for that row depend on how much of it is discarded. A blind recount reached the same values and the same chain finding.
- Date: 2026-12-13
- Hardware: Ryzen 9 3900X, CPU only. Python standard library for our run, seconds per chain.

## 1. What this run is

We recomputed the summaries of Table 2 from the chains the collaboration deposited. This checks the step
from samples to printed numbers, not the inference. The caption gives the estimator: "the medians of the
marginalized posterior with 68.27% integrated uncertainties ('cumulative' option in ChainConsumer)". The
5_COSMOLOGY README says Table 2 comes from the emcee chains. It also warns that the PolyChord chains "were run
setting loose converge requirements". Emcee files exist only for DES-SN5YR alone and with Planck. For the two
sections with BAO and 3x2pt, the paper (Section 4) says PolyChord was used, and only PolyChord chains are
deposited, so we used those. The README, read literally, says otherwise.

**The estimator we froze is not ChainConsumer's.** We took weighted percentiles interpolated on the CDF of
the samples. ChainConsumer 0.34.0 and 1.0.x, the versions current when the chains and the paper were made,
first build a histogram of about 200 bins, smooth it with a 3-bin Gaussian and interpolate it. The adversarial
review installed ChainConsumer 0.34.0 in a separate environment and ran it on the same files. We report both,
and score only the frozen one.

## 2. Results

| Reading | Reproduced | Near miss | Not reproduced |
|---|---|---|---|
| Frozen rule: our estimator, no burn-in | 14 | 15 | 4 |
| Declared in advance: our estimator, 30% burn-in on emcee | 19 | 13 | 1 |
| Post hoc: ChainConsumer 0.34.0, no burn-in | 20 | 8 | 5 |
| Post hoc: ChainConsumer 0.34.0, 40% burn-in on emcee | 30 | 3 | 0 |

Under the frozen rule, the 16 PolyChord claims (with BAO and 3x2pt) give 9, 7 and 0, worst 1.19 steps. With
ChainConsumer they give 14, 2 and 0. Their near misses came mostly from our estimator. The 17 emcee claims
give 5, 8 and 4 under the frozen rule. The four that do not reproduce are all in the SN + Planck section:
ΛCDM Omega_M (printed 0.359 +0.014 -0.016, ours 0.347 +0.021 -0.030), ΛCDM Omega_K (-0.010 ± 0.005, ours
-0.0078 +0.0072 -0.0058), wCDM w (-0.955 +0.032 -0.037, ours -0.959 +0.033 -0.038) and w0waCDM w_a (-1.17
+0.55 -0.62, ours -1.14 +0.58 -0.61).

The Monte Carlo error matters here. From the effective sample size, the error on several emcee claims is
above one printed step. On w_a in the SN + Planck w0waCDM fit it is 2.8 to 3.9 steps, so that miss (3.25
steps) is within the noise of the chain. Omega_M in the SN-only w0waCDM fit passes from near miss (1.91) to
miss (2.34) under ChainConsumer; at that size, the noise decides.

The PolyChord files for DES-SN5YR alone and with Planck, which sit next to the emcee ones, give 0, 6 and 11
against the table. That confirms that Table 2 did not use them for those sections.

**Omega_Lambda.** The chain gives 0.549 +0.099 -0.103, against the printed 0.55 ± 0.10, so it reproduces.
The blind recount notes that v3 printed ±0.17, which is the quadrature sum of the Omega_M and Omega_K errors
ignoring their correlation of -0.96. v4 corrected it, as a LaTeX comment in the source says.

## 3. One chain has not converged

`lcdm/lcdm_SN+planck_emcee.txt` holds 18,900 rows: 27 walkers by 700 steps. Its header says 600 samples.
There are two `mean_acceptance_fraction` lines, one after 16,200 rows (600 steps) and one at the end, whose
value (0.370) matches the acceptance of the last 100 steps alone. So the file is a 600-step run extended by a
100-step resume. The other seven emcee chains are single runs of 5,000 to 10,000 steps. Rows are ordered step
by step, with one row per walker: identical rows at lag 27 make up 0.601 of the file, which is 1 minus the
acceptance (0.399), and there are none at lag 1. In cosmosis every iteration is written, so 700 rows per
walker are 700 iterations.

The chain is still moving. The walkers start in a tight ball at Omega_K = -0.039. The Omega_M median by
tenth of the file is 0.316, 0.318, 0.326, 0.337, 0.348, 0.355, 0.362, 0.364, 0.366, 0.365. The log-posterior
is still rising after 30% of the chain. The split R-hat of Omega_M is 1.78 over the whole chain (blind
recount) and about 2 over the last 60% (review). The deposited PolyChord chain for the same fit gives Omega_M
= 0.367 +0.018 -0.017.

The printed row depends on how much of the chain is discarded: Omega_M is 0.347 with nothing removed, 0.357
with 30% and 0.359 with 40%. Discarding about the first 250 to 300 steps reproduces both printed values.
Without the drift, Omega_M would likely be about 0.003 to 0.008 higher (up to half its error bar), and Omega_K
more negative, not closer to zero. This does not touch the paper's conclusions, which rest on the flat models.
It means the printed curved-model constraint with Planck is less settled than its error bars say.

**On N/tau > 50.** The paper says each emcee fit has more than 50 samples per autocorrelation time. With the
emcee recipe for tau, this chain has tau = 92 and 7.6 tau per walker. The other three SN + Planck chains have
23 to 44 tau per walker, on their worst parameter. The four SN-only chains have 116 to 359. Counted over all
walkers together, every chain passes, this one included (18,900 / 92 = 205). The paper does not say which
count it means. Our first draft used a crude estimator that underestimated tau. The review measured the bias
on simulated series: true values of 66 and 132 came out as 40 and 53. We dropped that draft's comparison.

## 4. Burn-in

Neither the paper nor the files state a burn-in. ChainConsumer has none, and `cosmosis-postprocess` defaults
to none. After seeing the results, the review scanned 0% to 60% in steps of 1%. All 17 emcee claims come
within 0.65 steps only between 38% and 40%, with 15 of 17 within half a step at best, against 10 at 30% and
9 at 50%. As a null test, the independent PolyChord summaries reproduce 0 of the 17 at any fraction, so
picking the best fraction does not by itself produce the match. It is likely that the table was made from
these files after discarding about 40% of each emcee chain. That is post hoc and is not scored.

## 5. Other points the blind recount found

We checked the first two ourselves. The others are the blind recount's.

- **Table 3 uses opposite sign conventions in its Delta columns.** Delta Omega_M is subset minus full
  (0.330 - 0.352 = -0.022). Delta w is full minus subset (-0.80 - (-1.34) = +0.54), and so are Delta w_0,
  Delta w_a and the CMB rows. Only the printed numbers are needed to see it.
- **The SN + BAO + 3x2pt runs used 1828 supernovae.** Their four `_info.txt` files say `desy5sn_n 1828`, and
  the four runs that add Planck say 1829. Three of the four SN + BAO + 3x2pt headers point to
  `SNDATA/hubble_diagram.txt`, and every other run to `SNDATA/1635/hubble_diagram.txt`. The chi2/dof column
  matches this: those four rows have one degree of freedom fewer than the Section 4.2.1 recipe gives. The
  paper does not mention it.
- **The chi2 column reproduces** in all 16 cells, within 0.51.
- **Table 3 does not reproduce** from the subsample emcee chains that were in the repository in April 2024
  (1 of 12 numbers). Those chains were removed two weeks later and may be superseded drafts.
- **Two PolyChord chains use fewer live points** than the footnote's minimum of 60: 30 in
  `fw0wacdm_SN+planck.txt` and 50 in `DATA_DES5YR_flcdm_polychord.txt`. The ΛCDM all-combined file has no
  end-of-run lines, and the tolerance in its header is stricter than the footnote describes.
- **Some numbers are not from these chains.** The deposited Planck-only chains do not give the age
  H0 t0 = 0.950 or w = -1.51; those are probably quoted from Planck 2018 or from a run with a wider w prior.
  The flat q0 = -0.530 comes from a cosmographic fit we cannot check here.

## 6. Second recount and review

The blind recount got only the paper, the repository address and the instruction to check Table 2, in a
separate folder. It wrote its own pre-registration (`blind/PREREG.md`, SHA-256
`36e33ba94c0298fd13704866db2504baa3a1bf9090b249a05ee4e97de1dc1201`, at 2026-12-13T12:19:37Z) before opening any
data row. It used its own verdict scale, so its tally (30 of 32 cells within one or two digits, 2 mismatches,
both in the ΛCDM SN + Planck row) is not comparable with ours. Its values agree with ours where both used the
same reading. Its tool refused to write its report, so we saved the returned text unchanged in
`blind/REPORT.md`.

An adversarial review read our draft without seeing the blind recount. It found three blockers: the draft
called the result "Partially reproduced", against the frozen rule; it claimed to use ChainConsumer's
estimator, which it did not; and its tau estimator was biased. It also made four corrections: the section of
Omega_Lambda; the claim that the SN-only chains reproduce at any burn-in, which was wrong at 0%; two secondary
readings declared in advance and left out of the draft; and the README's warning about the PolyChord chains.
It confirmed the chain finding with better evidence: the resume, the row order, the start point and the
R-hat. Its review is in `REVIEW.md`.

## 7. Not checked

- The journal version of Table 2, and which ChainConsumer version and options the authors used.
- Whether the authors had a longer ΛCDM + Planck chain than the one deposited.
- Bayesian evidences, the suspiciousness statistic, and the simulation tests.

## 8. Files

`claims.json`, `claims.sha256`, `claims.frozen_at.txt` (frozen); `scripts/01_claims.py`, `02_recount.py`
(download and score); `03_diagnose.py` and `04_burn_scan.py` (post hoc; the tau estimate in 04 is the biased
one, section 3); `runs/out/score.json`, `runs/logs/`; `data/manifest.json`; `REPORT.draft.md`; `REVIEW.md` with
`review/` scripts and logs; `blind/`.
