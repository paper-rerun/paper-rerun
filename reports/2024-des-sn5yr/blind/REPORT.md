Writing REPORT.md was refused ("Subagents should return findings as text"), so the full report follows here. Everything else is on disk in `E:\Ciencia\noturno\2024-des-sn5yr-cego`: scripts in `scripts/`, outputs in `runs/out/`, logs in `runs/logs/`, plus `PREREG.md`, `PREREG.sha256` and `PREREG.timestamp`.

# Blind recount: DES-SN5YR (arXiv:2401.02929, ApJL 973 L14)

## Short version
- **Table 2 parameters:** 30 of 32 cells reproduce to within 1–2 units of the last printed digit under the pre-registered reading.
  - That reading is: emcee files for SN and SN+Planck, PolyChord files for the two BAO+3x2pt blocks, weighted median with 0.15865/0.84135 quantiles, no burn-in.
  - With any burn-in between 10% and 50%, the emcee cells agree even more closely.
- **Table 2 chi2:** all 16 values reproduce to within 0.51, using chi2 = -2(max like − norm).
- **The two failures** are both from the ΛCDM SN+Planck emcee chain. Printed Ωm is 0.359; I get 0.347 +0.021 −0.030. Printed ΩK is −0.010±0.005; I get −0.0078 +0.0072 −0.0058.
  - The chain is not converged. It has 700 steps per walker and split R-hat 1.78. Ωm drifts from 0.316 to 0.366 over the run.
  - Dropping about the first 250–300 steps reproduces the printed values (this was a post-hoc scan).
  - The late part of the chain gives ~0.365 and the PolyChord chain gives 0.367 +0.018 −0.017.
- **ΩΛ correction in v4 is right.** The chain gives 0.549 +0.099 −0.103 against the printed 0.55±0.10. The old 0.17 is what you get by adding the Ωm and ΩK errors in quadrature and ignoring their −0.96 correlation (0.171).
- **Table 3 mostly does not reproduce.** I used the subsample emcee chains that were in the repo in April 2024; only 1 of 12 numbers matches.
- **Table 3's Delta columns use opposite sign conventions.** Delta Ωm is subset minus full; every w-type Delta is full minus subset.
- **The convergence footnote (N_samples/τ > 50) depends on how N_samples is counted.** If it counts all walkers together, every chain passes. Counted per walker, as emcee defines it, all 4 SN+Planck chains fall below 50 (7.5 to 42).

## Inputs and pinning
- **Paper:** arXiv source v4, values read from the LaTeX macros (lines 77–195 of `dl/arxiv/x/main_arxiv.tex`).
  - v3 differs only in two macros: `\klcdmSNP` is +0.010 in v3 and −0.010 in v4, and `\llcdmSN` is ±0.17 in v3 and ±0.10 in v4. v4 lists both as post-publication corrections.
- **Repo:** des-science/DES-SN5YR at tag `1.3`, commit `e3493cb3b9505fc1f3f392d887364b50dae21439` (2025-03-27).
  - `main` was rewritten in November 2025 with DES-Dovekie nautilus chains, which belong to a different paper.
  - The Table 2 chain blobs at `1.3` are byte-identical to commit `403c761d11` (2024-04-24).
  - All 36 downloaded files match their git blob sha1 (`runs/logs/download_1.3.log`).
- **Secondary:** commit `478a874dff` (2024-04-11) still had the subsample emcee chains (no-low-z and z<0.85) and the Planck-only chains. They were removed in `403c761d11`. All 11 files I took from it match their blob sha1 (`runs/logs/download_478a874.log`).

## Pre-registration
- `PREREG.md` sha256: `36e33ba94c0298fd13704866db2504baa3a1bf9090b249a05ee4e97de1dc1201`
- Frozen at 2026-12-13T12:19:37Z. `sha256sum -c PREREG.sha256` passes, and the file uses LF line endings.
- I froze it after reading the paper, the repo docs, the comment headers, the `_info.txt` files and the row counts, and before opening any data row. Departures are listed under "Readings tried" below.

## Table 2, every cell
- **Answer of record:** M1 files, burn-in 0, estimator E1 (weighted quantiles).
- **Verdicts:** u is one unit of the last printed digit.
  - EXACT: my value rounds to the printed value.
  - MATCH: within 1u.
  - NEAR: within 2u, or within 1u plus 2 Monte Carlo standard errors.
  - MISMATCH: anything else.
- **B30 column:** the verdict with 30% burn-in, for comparison only. It is not the answer of record.

| Model | Data | Param | Printed | Recount (M1, B0, E1) | Verdict | B30 |
|---|---|---|---|---|---|---|
| FΛCDM | SN | Ωm | 0.352±0.017 | 0.3520 +0.0172 −0.0169 | EXACT | EXACT |
| FΛCDM | SN+P | Ωm | 0.338 +0.016 −0.014 | 0.3375 +0.0163 −0.0143 | MATCH | EXACT |
| FΛCDM | SN+B | Ωm | 0.330 +0.011 −0.010 | 0.3304 +0.0106 −0.0099 | EXACT | – |
| FΛCDM | all | Ωm | 0.315±0.007 | 0.3145 +0.0069 −0.0065 | MATCH | – |
| ΛCDM | SN | Ωm | 0.291 +0.063 −0.065 | 0.2909 +0.0626 −0.0648 | EXACT | EXACT |
| ΛCDM | SN | ΩK | 0.16±0.16 | 0.160 +0.164 −0.159 | EXACT | EXACT |
| ΛCDM | SN+P | Ωm | 0.359 +0.014 −0.016 | 0.3473 +0.0214 −0.0296 | **MISMATCH** | MISMATCH (0.3567 +0.0156 −0.0196) |
| ΛCDM | SN+P | ΩK | −0.010±0.005 | −0.0078 +0.0072 −0.0058 | **MISMATCH** | MATCH |
| ΛCDM | SN+B | Ωm | 0.327 +0.012 −0.011 | 0.3269 +0.0118 −0.0106 | EXACT | – |
| ΛCDM | SN+B | ΩK | 0.030±0.034 | 0.0302 +0.0340 −0.0334 | MATCH | – |
| ΛCDM | all | Ωm | 0.318 +0.011 −0.010 | 0.3184 +0.0109 −0.0096 | EXACT | – |
| ΛCDM | all | ΩK | 0.002 +0.004 −0.003 | 0.0023 +0.0037 −0.0031 | EXACT | – |
| FwCDM | SN | Ωm | 0.264 +0.074 −0.096 | 0.2655 +0.0732 −0.0961 | NEAR | MATCH |
| FwCDM | SN | w | −0.80 +0.14 −0.16 | −0.798 +0.143 −0.160 | EXACT | EXACT |
| FwCDM | SN+P | Ωm | 0.337 +0.013 −0.011 | 0.3368 +0.0136 −0.0117 | MATCH | EXACT |
| FwCDM | SN+P | w | −0.955 +0.032 −0.037 | −0.9591 +0.0333 −0.0377 | NEAR | NEAR |
| FwCDM | SN+B | Ωm | 0.323 +0.011 −0.010 | 0.3228 +0.0105 −0.0097 | EXACT | – |
| FwCDM | SN+B | w | −0.922 +0.035 −0.037 | −0.9219 +0.0343 −0.0370 | MATCH | – |
| FwCDM | all | Ωm | 0.321±0.007 | 0.3205 +0.0066 −0.0066 | EXACT | – |
| FwCDM | all | w | −0.941±0.026 | −0.9406 +0.0256 −0.0257 | EXACT | – |
| Fw0wa | SN | Ωm | 0.495 +0.033 −0.043 | 0.4948 +0.0326 −0.0449 | NEAR | EXACT |
| Fw0wa | SN | w0 | −0.36 +0.36 −0.30 | −0.368 +0.362 −0.304 | MATCH | EXACT |
| Fw0wa | SN | wa | −8.8 +3.7 −4.5 | −8.77 +3.85 −4.53 | NEAR | MATCH |
| Fw0wa | SN+P | Ωm | 0.325 +0.016 −0.012 | 0.3233 +0.0164 −0.0128 | NEAR | MATCH |
| Fw0wa | SN+P | w0 | −0.73±0.11 | −0.737 +0.109 −0.116 | MATCH | EXACT |
| Fw0wa | SN+P | wa | −1.17 +0.55 −0.62 | −1.139 +0.583 −0.611 | NEAR | MATCH |
| Fw0wa | SN+B | Ωm | 0.334±0.012 | 0.3336 +0.0123 −0.0123 | EXACT | – |
| Fw0wa | SN+B | w0 | −0.778 +0.088 −0.080 | −0.7782 +0.0872 −0.0788 | NEAR (1.2u; MC SE 0.001) | – |
| Fw0wa | SN+B | wa | −0.93 +0.46 −0.53 | −0.930 +0.453 −0.529 | MATCH | – |
| Fw0wa | all | Ωm | 0.325±0.008 | 0.3247 +0.0078 −0.0075 | EXACT | – |
| Fw0wa | all | w0 | −0.773 +0.075 −0.067 | −0.7727 +0.0739 −0.0671 | NEAR (1.1u) | – |
| Fw0wa | all | wa | −0.83 +0.33 −0.42 | −0.831 +0.321 −0.418 | MATCH | – |

(P = Planck, B = BAO+3x2pt; "all" = SN+Planck+BAO+3x2pt; "–" = PolyChord cell, no burn-in applies.)

- **Tally at the answer of record:** 13 EXACT, 9 MATCH, 8 NEAR, 2 MISMATCH.
- **Emcee cells only, by burn-in** (EXACT/MATCH/NEAR/MISMATCH, out of 16):

| Burn-in | EXACT | MATCH | NEAR | MISMATCH |
|---|---|---|---|---|
| B0 | 4 | 4 | 6 | 2 |
| B10 | 7 | 5 | 1 | 3 |
| B20 | 6 | 6 | 3 | 1 |
| B30 | 9 | 5 | 1 | 1 |
| B50 | 8 | 5 | 2 | 1 |

- **Why B0 gives NEARs:** the SN+Planck and w0wa chains have a start-up transient. The first 10% of steps sits 0.2–1.0 posterior standard deviations away from the rest.
- **Burn-in used by the authors:** the paper states none. 20–30% fits best, but I chose that after seeing the numbers.
- Full output: `runs/out/table2_summary.md` and `runs/out/table2_results.json`.

### chi2 column
Recount (printed in brackets). Norm is the sum of the `_norm` entries in `_info.txt` (6074.755) for the BAO combinations, 0 otherwise. Likelihood is the `like` column for PolyChord and `post − prior` for emcee.

| Model | SN | SN+Planck | SN+BAO+3x2pt | all |
|---|---|---|---|---|
| FΛCDM | 1649.24 (1649) | 2236.74 (2237) | 2193.68 (2194) | 2790.68 (2791) |
| ΛCDM | 1648.25 (1648) | 2230.49 (2231) | 2194.18 (2194) | 2824.99 (2825) |
| FwCDM | 1647.67 (1648) | 2233.51 (2234) | 2187.51 (2188) | 2785.42 (2785) |
| Fw0wa | 1641.09 (1641) | 2230.64 (2231) | 2191.23 (2191) | 2781.81 (2782) |

- **All 16 MATCH** (largest difference 0.51).
- **Three printed ratios only work from unrounded values.** 1641/1732, 2188/2211 and 2191/2210 rounded give 0.947, 0.990 and 0.991, but the paper prints 0.948, 0.989 and 0.992. My unrounded maxima give exactly the printed ratios (0.94751, 0.98937, 0.99151).
- **The dof recipe fails for one block.** Sec 4.2.1 says dof = 1735 + 615 (CMB) + 8 (BAO) + 471 (3x2pt) minus the number of cosmological parameters. That reproduces 12 of 16 rows.
  - All four SN+BAO+3x2pt rows are one lower than the recipe gives.
  - Those four runs' `_info.txt` files say `desy5sn_n 1828`, while the all-combined runs say 1829.
  - The flcdm, fwcdm and lcdm SN+BAO+3x2pt headers point to `SNDATA/hubble_diagram.txt`; every other run points to `SNDATA/1635/hubble_diagram.txt`.
  - So those runs seem to have used one SN fewer, and the paper does not mention it.

## Other numbers

| Claim | Printed | Recount | Verdict |
|---|---|---|---|
| ΩΛ, ΛCDM, SN (Sec 4.1.2) | v4 0.55±0.10 (v3 0.55±0.17) | 0.549 +0.099 −0.103 | v4 EXACT; v3's 0.17 equals the quadrature sum ignoring corr(Ωm,ΩK) = −0.962 (0.171) |
| P(q0≥0), ΛCDM, SN (Sec 5.1.1) | 2e-7 (5.2σ) | emcee: 0 of 320000 samples; PolyChord: weight 3.1e-9 (520 low-weight points) | Consistent, but emcee cannot resolve 2e-7. PolyChord's tail is ~70× smaller than 2e-7, and tail weights near 1e-9 are fragile |
| q0, flat (Sec 5.1.1) | −0.530 +0.018 −0.017 | flat ΛCDM 1.5Ωm − 1 = −0.472 +0.026 −0.025 | Not reproducible from these chains (the q0 = 1.5Ωm − 1 reading misses); the text cites a cosmographic fit (camilleri24), which cannot be checked here |
| Q_H(z=0.2), FwCDM, SN | −0.340±0.032 | −0.3400 +0.0319 −0.0314 | EXACT |
| H0·t0, FΛCDM, SN (Sec 5.1.3) | 0.921±0.013 | 0.9215 +0.0131 −0.0125 | EXACT |
| H0·t0, Fw0wa, SN | 0.86±0.02 | 0.862 +0.021 −0.016 | MATCH |
| H0·t0, Planck | 0.950±0.007 | 0.943 +0.011 −0.017 from the deposited `flcdm_planck.txt` | MISMATCH with the deposited chain; probably quoted from Planck 2018 |
| Ωm, Planck alone | 0.317±0.008 (cited to Planck 2018) | 0.324 +0.021 −0.013 from the deposited chain | Quoted, not a claim about the deposit |
| w^Planck, FwCDM, Planck alone | −1.51 +0.27 −0.18 | −1.40 +0.24 −0.18 from the deposited `fwcdm_planck.txt` | MISMATCH; the posterior runs into the w = −2 prior edge (lowest sample −1.9997), so its median depends on the prior |

The text's "~2σ" statements are consistent with the printed numbers (I checked these as arithmetic only, as pre-registered).

### Table 3 (Appendix C)
Emcee chains from commit 478a874. Median (E1) and mean ± std (E3) are both shown. A 30% burn-in changes nothing material.

| Row | Printed | Median | Mean ± std | Verdict |
|---|---|---|---|---|
| FΛCDM no-low-z Ωm | 0.330±0.024 | 0.3195 | 0.320±0.023 | MISMATCH (10u) |
| FwCDM no-low-z Ωm | 0.373±0.058 | 0.380 | 0.368±0.056 | MISMATCH |
| FwCDM no-low-z w | −1.34±0.32 | −1.348 +0.317 −0.322 | −1.346±0.304 | MATCH |
| Fw0wa no-low-z Ωm / w0 / wa | 0.460 / −0.58 / −6.9 | 0.494 / −0.48 / −8.6 | 0.486 / −0.45 / −8.8 | MISMATCH |
| FΛCDM z<0.85 Ωm | 0.342±0.017 | 0.3005 | 0.301±0.024 | MISMATCH (41u) |
| FwCDM z<0.85 Ωm / w | 0.139 / −0.66±0.11 | 0.261 / −0.885 | 0.244 / −0.936±0.294 | MISMATCH |
| Fw0wa z<0.85 Ωm / w0 / wa | 0.363 / −0.58±0.18 / −3.7 | 0.422 / −0.65 (+0.63 −0.44) / −3.8 | 0.407 / −0.57±0.57 / −5.1 | MISMATCH (w0 error is 3× larger) |

- **Only 1 of 12 reproduces.**
- **If these chains were the right ones,** the z<0.85 ΔΩm would be −0.051 rather than −0.010. With the paper's own σ(ΔΩm) = 0.005, that is about a 10σ shift.
- **Possible explanation:** Table 3 has symmetric errors and some rows use wfit. That suggests it was made with SNANA's `wfit` rather than these chains, but the paper does not say so. The chains were deposited and then deleted two weeks later, so they may be superseded drafts.
- **Sign convention** (this needs only the printed numbers):
  - ΔΩm is subset minus full: 0.330 − 0.352 = −0.022, and 0.342 − 0.352 = −0.010.
  - Every w-type Δ is full minus subset: Δw = −0.80 − (−1.34) = +0.54 and −0.80 − (−0.66) = −0.14.
  - The same holds for Δw0 (+0.22, +0.22), Δwa (−8.8 − (−6.9) = −1.9, and −5.1) and the CMB rows (−0.942 − (−0.985) = +0.043, and +0.009).
  - The text repeats it ("Δw = 0.54"), and the signed significances (2.3σ, −2.2σ) follow the w convention.

## File and convergence checks
Details are in `runs/out/diagnostics.json`, `header_summary.txt` and `headers.txt`.

1. **Row counts.**
   - Every emcee file has rows = walkers × samples, except `lcdm_SN+planck_emcee.txt`. Its header says 27×600 = 16200, but it has 18900 rows (27×700).
   - That file holds two runs: one `#mean_acceptance_fraction` line after row 16200 (0.336) and another at the end (0.370), i.e. a 100-step resume.
   - Every PolyChord file has rows equal to its `#nsample`, except `lcdm_planck+SN+eBOSS+3x2pt.txt`. That file has no `#nsample`, `#log_z` or `#log_z_error` lines at all.
   - That same file has the lowest effective sample size of the BAO-combination chains: 1756, against 6273–7091 for the others.
2. **Row layout is step-major.** Exact repeats at lag 1 are 0.000 in every file, and at lag W they equal 1 − acceptance. Measured acceptance equals the header value to 4 decimals.
3. **No bad values.** No non-finite values, no samples outside the header prior ranges, no stuck walkers.
4. **The `_header` twin files** carry identical data; only the column line differs (it lacks its `#`).
5. **"Walkers ≥ 2× parameters" holds** for every emcee chain.
6. **N/τ > 50 and convergence** (τ computed emcee-style):

| Chain | Steps/walker | Worst τ | Steps/τ | Total/τ | Split R-hat |
|---|---|---|---|---|---|
| flcdm SN | 10000 | 28 | 359 | 11481 | 1.002 |
| lcdm SN | 10000 | 32 | 316 | 10099 | 1.003 |
| fwcdm SN | 10000 | 51 | 196 | 6269 | 1.005 |
| fw0wacdm SN | 10000 | 86 | 116 | 3725 | 1.042 |
| flcdm SN+P | 7000 | 167 | 42 | 1130 | 1.026 |
| fwcdm SN+P | 5000 | 140 | 36 | 962 | 1.045 |
| fw0wacdm SN+P | 5000 | 218 | 23 | 620 | 1.082 |
| lcdm SN+P | 700 | 93 | 7.5 | 203 | 1.777 |

   - Counted per walker, all four SN+Planck chains fail; counted over all samples, every chain passes.
   - The ΛCDM SN+Planck chain fails any reasonable convergence check:
     - its two halves differ by 1.6 standard deviations;
     - medians over 50-step blocks climb from 0.316 to 0.366 and only level off in about the last 250 steps (`runs/out/posthoc_lcdm_snp.txt`).
7. **PolyChord settings against the footnote** ("minimum 60 live points, 30 repeats, tolerance 0.1"):
   - `fw0wacdm_SN+planck.txt` uses 30 live points and `DATA_DES5YR_flcdm_polychord.txt` uses 50; the rest comply.
   - The footnote says ΛCDM all-combined "accepted a slightly weaker tolerance", but its header says 0.01, which is stricter than 0.1.
   - Together with the missing end-of-run lines, that fits a run stopped before it finished. I cannot confirm this from the file.
8. **README and paper disagree about the BAO cells.** The 5_COSMOLOGY README says all Table 2 best-fit values come from the emcee chains. The paper says BAO+3x2pt fits used PolyChord, and the repo has no emcee files for those 8 cells. The PolyChord files reproduce those cells, which supports the paper.
9. **README folder names don't match tag 1.3.** The README says `wlcdm` and `w0wacdm`; tag 1.3 has `fwcdm` and `fw0wacdm`. The README names match the later Dovekie layout.
10. **Header prior ranges differ from Appendix B in several places.**
    - fwcdm SN emcee uses Ωm (0, 1) and w (−2, 0.5); Appendix B has Ωm (0.1, 0.9) and w (−2, 0).
    - The SN+Planck chains use h (0.5, 0.9); Appendix B has (0.55, 0.91).
    - The older PolyChord chains use other ranges again.
    - None of this moves a Table 2 cell; w^Planck is the exception, as noted above.
11. **The older PolyChord chains have chi2_min about 13 lower than emcee.** This applies to fwcdm and fw0wacdm, SN and SN+Planck: they sample M and h0, point to an older pippin output path, and their chi2_min is 12.4–13.9 lower than emcee's.
    - The same 13.8 offset appears between `DATA_DES5YR_flcdm_polychord.txt` (which samples M) and `flcdm_SN.txt` (which does not), and both give Ωm ≈ 0.35.
    - So the offset looks like a constant from marginalising M analytically versus sampling it (a ln(C/2π)-type term), not different data (`runs/out/old_polychord_check.txt`).
    - It affects no printed number. These are the chains the README says were used for the figures.

## Readings tried, and chance
- **Pre-registered:** 2 file maps × 5 burn-ins × 3 estimators, with the answer of record fixed in advance. With 30 of 32 cells matching at that fixed reading, most of them EXACT, a chance match is not a concern for Table 2.
- **My ChainConsumer approximation (E2) is broken for PolyChord.** It gets only about 30–140 bins, then smooths over 3 bins. Its MISMATCHes on PolyChord cells say nothing about the paper. On emcee cells it agrees with E1.
- **Using the PolyChord files for SN and SN+Planck (M2)** gives MATCH or better in only 3 of 16 cells. Table 2 clearly did not use them, which fits the paper and the README.
- **Post-hoc, not pre-registered:** a burn-in scan of the ΛCDM SN+Planck chain, 12 values on the full 700 steps and 12 on the first 600-step run.
  - Burn-ins of 250–300 steps reproduce both cells; for example, burn 300 gives Ωm 0.3601 +0.0140 −0.0151 and ΩK −0.0101 +0.0047 −0.0043.
  - That is one continuous knob tuned to two numbers, so it is weak evidence about what the authors did. It does show the printed values sit on the drifting part of the chain.

## Findings, ranked by certainty

**Facts (from the files and the printed numbers):**
1. Table 2 reproduces in 30 of 32 parameter cells and 16 of 16 chi2 cells.
2. The ΛCDM SN+Planck emcee chain is not converged. It reproduces the printed 0.359 / −0.010 only with about a 40% burn-in, and its header undercounts its steps (600 vs 700).
3. The v4 ΩΛ correction is right; the old 0.17 is the quadrature sum that ignores the correlation.
4. Table 3's Δ signs are inconsistent between Ωm and the w parameters, and 11 of 12 Table 3 numbers do not reproduce from the April-2024 subsample chains.
5. N/τ > 50 counted per walker fails for the four SN+Planck chains.
6. Smaller items:
   - The ΛCDM all-combined PolyChord file has no end-of-run lines.
   - Two PolyChord chains use fewer live points than the footnote's minimum.
   - The README and the paper disagree about which sampler produced the BAO cells; the files side with the paper.
   - The SN+BAO+3x2pt runs list 1828 SNe, and their dof are one below the stated recipe.

**Interpretation (not proven):**
- The printed ΛCDM SN+Planck Ωm is probably about 0.006 low (roughly half its error bar). The equilibrated part of the chain gives ~0.365 and the independent PolyChord chain gives 0.367.
- Table 3 probably came from wfit or from chains other than the deposited ones.
- The Planck age (0.950) and Ωm (0.317) are probably quoted from Planck 2018. From my memory of Planck's table, 13.797 Gyr × 67.36 / 977.8 = 0.9505, but I did not check that here.
- The flat q0 = −0.530 is probably the cosmographic fit from camilleri24.
- w^Planck may come from a run with a wider prior on w.

None of this is called an author error. The ΛCDM SN+Planck cell comes closest, but a deliberate heavy burn-in that the paper does not mention would also fit the numbers.

## Blindness
- I did not open, list or search anything else under `E:\Ciencia`. I also did not look at the paper-rerun repo or site, session transcripts or third-party reproductions.
- One thing was in my context without my asking: the auto-loaded Claude memory index (MEMORY.md). It has a generic line about article reproductions in `E:\Ciencia` and nothing about this paper. I did not open any memory file.
- The paper's v4 source itself contains a LaTeX comment and an acknowledgement explaining the ΩΛ fix (the error was overestimated because the correlation was ignored). I read that before computing, and it shaped my pre-registered quadrature check.

## Failed or skipped
- **REPORT.md** could not be written (refused, as above); this message is the report.
- **E2** is only an approximation of ChainConsumer; ChainConsumer itself was not available and I ran no downloaded code.
- **Not computable from the deposit:**
  - suspiciousness;
  - the Bayesian evidence differences ΔlnBE (the log_z values are there, but I did not attempt the prior adjustment);
  - the Table 3 Planck-like rows and shift significances;
  - the flat cosmographic q0;
  - the w-bias validation from simulations.
- **Not done:** a diff against arXiv v1 and v2, and any check of the figures.

## Files
- Pre-registration: `E:\Ciencia\noturno\2024-des-sn5yr-cego\PREREG.md`, `PREREG.sha256`, `PREREG.timestamp`
- Scripts in `E:\Ciencia\noturno\2024-des-sn5yr-cego\scripts\`:
  - `download.py`, `headers.py`, `header_summary.py`, `chainlib.py`
  - `recount_table2.py`, `diagnostics.py`, `derived.py`, `posthoc_lcdm_snp.py`
- Outputs in `E:\Ciencia\noturno\2024-des-sn5yr-cego\runs\out\`:
  - `table2_summary.md`, `table2_results.json`, `diagnostics.json`, `derived.json`
  - `posthoc_lcdm_snp.txt`, `old_polychord_check.txt`, `headers.txt`, `header_summary.txt`
- Downloads: `E:\Ciencia\noturno\2024-des-sn5yr-cego\dl\` (arxiv, gh, repo at tag 1.3, repo_478a874)
