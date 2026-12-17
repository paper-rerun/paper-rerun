# ACT DR6 ΛCDM parameters: recount of Table 2 from the chains on LAMBDA

**Paper.** T. Louis et al. (ACT), *The Atacama Cosmology Telescope: DR6 Power Spectra, Likelihoods and
ΛCDM Parameters*, JCAP (2025), [arXiv:2503.14452](https://arxiv.org/abs/2503.14452). The parameter table
(Table 2, `tab:lcdm_params`) is a PDF figure inside the arXiv source, and we read it from there.

**Data.** The cobaya chains of the ACT DR6.02 release on LAMBDA,
[chains page](https://lambda.gsfc.nasa.gov/product/act/act_dr6.02/act_dr6.02_chains_prod_table.html). We used
five ΛCDM runs with CAMB: `actbase`, `planck`, `w-actbase`, `p-actbase` and `p-actbase-l-b`. These are the
columns ACT, Planck, W-ACT, P-ACT and P-ACT-LB. For the diagnosis we also used the two CLASS runs of P-ACT and
P-ACT-LB. LAMBDA has no chain for the sixth column, P-ACT-LB2 (with DESI DR2).

**Verdict: Partially reproduced**, 50 of 67 testable values under the rule we froze. The misses are not
spread evenly. Of the 20 values in the P-ACT-LB column, which hold the numbers quoted in the abstract, only 4
reproduce: with the usual burn-in of 0.3, the four chains of that run haven't converged, at R-1 = 0.05.
Discard half of each chain instead, and use the posterior standard deviation as the error, and the table
comes back almost whole: 65 of 67, with every central value on the printed digit. The release doesn't say
which burn-in to use. Someone who loads the P-ACT-LB chain the usual way gets H0 = 68.18 ± 0.33, not
68.22 ± 0.36.

## What was frozen, and when

100 values, frozen at 2026-12-17T16:51:14-03:00, before any chain was downloaded. `claims.json` sha256
`4fd02626…354e3`. They come from five columns and 20 rows: every row of Table 2 where all six columns are
printed as "value ± error". Sigma8 is also in, since only its last column is asymmetric. Cells with
asymmetric errors (log 10¹⁰As, τ, z_reio) come out of the PDF garbled, so we left them out.

The frozen rule: getdist on the published chains, burn-in as the release states or 0.3 if it states none,
the posterior mean as the central value and half the width of getdist's 68% two-tail limits as the error.
Both have to be within 1 unit of the last printed digit.

33 of the 100 values have no column in the chains: Ω_b, Ω_c, Ω_m h², S8, the age, η_b, and also Ω_m, Ω_Λ
and r_drag for the Planck column. We could rebuild them from other columns, but that takes assumptions we
didn't freeze (neutrino mass, radiation), so they count as not tested.

## Result under the frozen rule

| column | chain | reproduced | not reproduced | not tested |
|---|---|---|---|---|
| ACT | actbase_lcdm_camb | 13 | 1 | 6 |
| Planck | planck_lcdm_camb | 10 | 1 | 9 |
| W-ACT | w-actbase_lcdm_camb | 14 | 0 | 6 |
| P-ACT | p-actbase_lcdm_camb | 9 | 5 | 6 |
| P-ACT-LB | p-actbase-l-b_lcdm_camb | 4 | 10 | 6 |

Outside P-ACT-LB, all seven misses are 1 to 3 units in the last digit, and five of the seven are in the
error, not the value. In P-ACT-LB the central values move too: H0 68.180 against 68.22, ω_b 2.2548 against
2.256, Ω_m 30.37% against 30.32%.

## What the misses come from

Everything in this section was done after the scores, in separate scripts (`03` to `07`), and doesn't change
the verdict.

**The P-ACT-LB chain needs a longer burn-in.** The four chains of that run, at burn-in 0.3, give H0 means of
68.179, 68.117, 68.172 and 68.253. That's a spread of 0.14, or 0.4σ. getdist's Gelman-Rubin R-1 over the six
sampled cosmological parameters is 0.33 with nothing removed, 0.05 at 0.3 and 0.006 at 0.5. The paper says
every run reached R-1 below 0.01, and the run's own `.progress` file ends at 0.0098. So that holds once the
first half is dropped. The other five runs, including CLASS P-ACT-LB, are below 0.01 at both 0.3 and 0.5.

| P-ACT-LB | printed | CAMB, burn 0.3 | CAMB, burn 0.5 | CLASS, burn 0.3 |
|---|---|---|---|---|
| H0 | 68.22 ± 0.36 | 68.180 ± 0.333 | 68.222 ± 0.355 | 68.217 ± 0.360 |
| 10² ω_b | 2.256 ± 0.011 | 2.2548 ± 0.0102 | 2.2559 ± 0.0108 | 2.2557 ± 0.0106 |
| n_s | 0.9743 ± 0.0034 | 0.97389 ± 0.00346 | 0.97426 ± 0.00334 | 0.97382 ± 0.0033 |
| Ω_m [%] | 30.32 ± 0.48 | 30.375 ± 0.459 | 30.321 ± 0.481 | 30.329 ± 0.485 |
| σ8 | 0.8126 ± 0.0046 | 0.81271 ± 0.00437 | 0.81257 ± 0.00465 | 0.81234 ± 0.00454 |

The errors are half the 68% width. With burn-in 0.5, the CAMB chain gives the abstract's H0 = 68.22 ± 0.36,
and the CLASS chain gives it even at 0.3.

**The error looks like the standard deviation.** With burn-in 0.5, scoring the whole table again leaves 6
misses, all of them errors (`results/recount_burn05.json`). Swap the 68% half-width for getdist's standard
deviation and it's 65 of 67 (`results/recount_burn05_std.json`). The two left are both in the Planck column:
H0 ± 0.622 against 0.61 and σ8 ± 0.00685 against 0.0066. That Planck run is the shortest one, at 36,000
samples after burn-in. With the std but burn-in 0.3 it's 55 of 67, so the burn-in matters more.

We can't say which rule the authors used. The paper says neither. What we can say is that the release gives
back the printed table with burn-in 0.5 and the std, and that with 0.3 the P-ACT-LB column doesn't come back.

## Notes on running it

- LAMBDA's own download scripts (`*_curl.sh`, `*_wget.sh`) call curl with `-k` and wget without certificate
  checks. We didn't use them. The same URLs downloaded fine with TLS verified.
- The chains are cobaya output with `burn_in: 0` in the sampler block, so the files start at the very first
  sample.
- getdist 1.7.7, numpy 2.2.6, scipy 1.15.3 on Python 3.10 (`logs/requirements.lock.txt`). Each column takes a
  few minutes on CPU.

## Notes for the authors

Draft, not sent. The natural place is the release contact on LAMBDA, since the chains aren't in a GitHub
repository:

> **ACT DR6.02 chains: which burn-in reproduces Table 2 of Louis et al. 2025?**
>
> We recounted Table 2 of arXiv:2503.14452 from the ΛCDM chains on LAMBDA, and it comes back nearly whole:
> 65 of 67 values with burn-in 0.5 and the posterior std as the error. With the more usual 0.3, the
> `p-actbase-l-b_lcdm_camb` run gives H0 = 68.18 ± 0.33 instead of the 68.22 ± 0.36 in the abstract. Its four
> chains still disagree by 0.4σ, with R-1 = 0.05 for getdist, and they drop below 0.01 only after discarding
> half. The CLASS run of the same combination is fine at 0.3.
>
> Could the chains page, or a README in the tarballs, state the burn-in (and whether the errors are the std or
> the 68% limits)? Users of the P-ACT-LB chain will otherwise get H0 about 0.1σ low. Separately, the
> `*_curl.sh` scripts use `curl -k`, which skips certificate checks. The files download fine without it.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human before
publication. No number here was typed by hand: each comes from code that ran on this machine, and the scripts,
logs and outputs are in this folder. Method: https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
