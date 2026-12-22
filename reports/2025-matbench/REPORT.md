# Matbench Discovery: recount of Table 1 from the v1.3.1 deposit

**Paper.** J. Riebesell et al., *A framework to evaluate machine learning crystal stability predictions*,
Nat. Mach. Intell. (2025), [doi:10.1038/s42256-025-01055-1](https://doi.org/10.1038/s42256-025-01055-1),
with the correction [doi:10.1038/s42256-025-01117-4](https://doi.org/10.1038/s42256-025-01117-4) of
2025-09-02. Targets were read from the arXiv 2308.14920 PDF, whose Table 1 carries the same 13 models plus
Dummy as the corrected journal table.

**Deposit.** [zenodo.org/records/13750664](https://zenodo.org/records/13750664), v1.3.1, 122.24 MB,
md5 `4bc4fad1d52eef72ab7356306b2b69ae`, CC BY 4.0. GitHub tag v1.3.1; the folders inside the zip say
`c01992a`. The `main` branch was deliberately not used: its ground truth was recomputed
(`2026-11-19-wbm-summary`) after this paper.

**Verdict: Partially reproduced**, 92 of 101 claims, with 3 near and 6 misses. That bare count undersells
what happened. **Ten of the eleven models reproduce all nine of their metrics exactly, 90 of 90**, from F1
and DAF down to R², to the third decimal the paper prints. Every miss falls in one model and one count, and
both have a clean cause.

**Added 2026-12-21:** with the two prediction files the maintainer pointed to after this report, the ORB MPtrj
row and the eqV2 S DeNS row also reproduce, 18 of 18. See the last section.

## What was frozen, and when

101 claims, SHA-256 `1118bbec58a1997262dd5bec4a048b0e5dc2d00c9dbe7012fa4fee49a57b36a8`, frozen
2026-12-15. Eleven models by nine metrics, plus the two counts in the text.

Before freezing we read the paper and, from the zip, only code and structure: `metrics.py`, `preds.py`,
`enums.py`, `__init__.py`, the eleven model YAMLs for their `pred_col` alone, the file listing, and the
header line of the WBM summary. No metric and no prediction value was read, and the leaderboard under
`site/` was never opened, since it holds the computed numbers.

The printed targets are **parsed out of the PDF text layer by the freezing script**, not typed in, so a
transcription slip cannot put a wrong target in the frozen set. The parse was checked against a 320-dpi
render of the same page.

**Out of scope, each for its own reason.** MACE, because our own triage of 30/11 read MACE results before
the targets were frozen, which contaminates it for us. eqV2 S DeNS, because the deposit holds no prediction
file for it. Dummy, because it is a random classifier. GNoME and MatterSim, proprietary and not rows of
Table 1.

One correction to our triage: it recorded that neither eqV2 nor ORB had predictions in the v1.3.1 zip.
**ORB MPtrj does**, at `models/orb/orbff-mptrj-only-v1-20240827.csv.gz`, so it was frozen as a target. Only
eqV2 is genuinely absent.

## The pipeline

Taken from `preds.py` and `metrics.py` as they stand in v1.3.1, read before freezing:

- Truth is `data/wbm/2023-12-13-wbm-summary.csv.gz`; hull distance is
  `e_above_hull_mp2020_corrected_ppd_mp` and DFT formation energy `e_form_per_atom_mp2020_corrected`.
- Each model contributes a predicted formation energy through its own `pred_col`.
- Any row whose predicted formation energy differs from the DFT one by more than 5 eV/atom is set to NA.
- **The joined frame is rounded to 3 decimals before any metric is computed.** This matters, see below.
- Predicted hull distance is true hull distance plus predicted minus DFT formation energy.
- Stable is hull distance ≤ 0. For the classification metrics an NA counts as predicted unstable; for MAE,
  RMSE and R² the NA rows are dropped from both arrays.
- Table 1 is the unique-prototype subset, the rows where `unique_prototype` is true.
- DAF is precision over the prevalence of that subset, which `preds.py` computes from the **unrounded**
  summary.

We reproduced `metrics.py` as written rather than as we would write it, including its Accuracy, which
divides by the length of the NaN-dropped array while taking its TP and TN from the full set. `scikit-learn`
is not installed here, so `r2_score` is the one line it is, `1 − SS_res/SS_tot`. No code from the zip was
imported or run, and the archive was read in memory and never unpacked.

## The ten models that reproduce

Every value below is both printed and recounted. Nine metrics, ten models, ninety numbers, no exceptions.

| Model | F1 | DAF | Prec | Acc | TPR | TNR | MAE | RMSE | R² |
|---|---|---|---|---|---|---|---|---|---|
| SevenNet | 0.724 | 4.252 | 0.650 | 0.904 | 0.818 | 0.919 | 0.048 | 0.092 | 0.750 |
| CHGNet | 0.613 | 3.361 | 0.514 | 0.851 | 0.758 | 0.868 | 0.063 | 0.103 | 0.689 |
| M3GNet | 0.569 | 2.882 | 0.441 | 0.813 | 0.803 | 0.813 | 0.075 | 0.118 | 0.585 |
| ALIGNN | 0.567 | 3.206 | 0.490 | 0.841 | 0.672 | 0.872 | 0.093 | 0.154 | 0.297 |
| MEGNet | 0.510 | 2.959 | 0.452 | 0.826 | 0.585 | 0.870 | 0.130 | 0.206 | −0.248 |
| CGCNN | 0.507 | 2.855 | 0.436 | 0.818 | 0.605 | 0.857 | 0.138 | 0.233 | −0.603 |
| CGCNN+P | 0.500 | 2.563 | 0.392 | 0.786 | 0.693 | 0.803 | 0.113 | 0.182 | 0.019 |
| Wrenformer | 0.466 | 2.256 | 0.345 | 0.745 | 0.719 | 0.750 | 0.110 | 0.186 | −0.018 |
| BOWSR | 0.423 | 1.964 | 0.300 | 0.712 | 0.718 | 0.693 | 0.118 | 0.167 | 0.151 |
| Voronoi RF | 0.333 | 1.579 | 0.241 | 0.668 | 0.535 | 0.692 | 0.148 | 0.212 | −0.329 |

This is as clean as a recount gets, and it holds through the awkward parts: the 5 eV/atom filter removes 1
to 7 rows per model, BOWSR is missing 6,184 predictions outright and M3GNet 353, and the figures still land
on the printed third decimal. The deposit and the code reproduce the published table.

The total count also reproduces exactly: **215,488** unique prototypes.

## The one model that does not: ORB MPtrj

Eight of its nine metrics are off, five past the near band:

| Metric | printed | recounted |
|---|---|---|
| F1 | 0.765 | 0.763 |
| DAF | 4.702 | 4.679 |
| Prec | 0.719 | 0.715 |
| RMSE | 0.091 | 0.094 |
| R² | 0.756 | 0.740 |
| Acc, TNR, MAE | 0.922, 0.941, 0.045 | 0.921, 0.940, 0.046 (near) |
| TPR | 0.817 | 0.817 (match) |

The gaps are small but systematic, which rules out a parsing or joining mistake: the predictions in the
deposit are not quite the ones behind the printed row.

**The dates line up exactly with which rows reproduce.** Sorting every model by the `date_added` in its own
YAML inside the deposit:

| Model | date_added | result |
|---|---|---|
| M3GNet, MEGNet, BOWSR, Wrenformer, Voronoi RF | 2022-09-20 to 2022-11-26 | 9 of 9 |
| CGCNN, CGCNN+P, CHGNet, ALIGNN | 2022-12-28 to 2023-06-02 | 9 of 9 |
| SevenNet | 2024-07-13 | 9 of 9 |
| **ORB MPtrj** | **2024-09-02** | **1 of 9** |

ORB MPtrj is the newest model in the deposit, and it is the only one that fails. Two more things point the
same way. Table 1 gives its Date Added as **2024-10-14**, later than the 2024-09-02 in the deposit's own
YAML and later than v1.3.1 itself; and the prediction file the deposit carries is
`orbff-mptrj-only-v1-20240827.csv.gz`, from 27 August 2024. The row in the published table was evidently
regenerated after the deposit was cut. eqV2 S DeNS, with a Date Added of 2024-10-18, is the other model
from that window, and it has no file in the deposit at all.

So the two newest rows of Table 1 are exactly the two that the cited deposit cannot produce: one is absent,
the other is present only in an earlier version. Nothing here suggests the printed numbers are wrong, only
that the archive the paper cites is not the one those two rows came from.

## The stable count, and a mixed convention inside the code

The paper states 32,942 stable materials of 215,488. The total reproduces; the count comes back as
**33,374**, 432 too many.

The 432 are the materials whose hull distance sits in (0, 0.0005]. `preds.py` rounds the whole frame to 3
decimals before anything else, which pulls them down to exactly 0.000 and so onto the stable side of a
threshold that is itself 0.

What makes this more than our own artefact is that `preds.py` does not apply one convention throughout. It
classifies from the rounded frame, but takes the prevalence that feeds every DAF from the **unrounded**
`df_wbm`. We checked that prevalence: 0.152872, which times 215,488 is 32,942.0, the number the paper
prints. So the count stated in the text and the positives the metrics are computed against are not the same
set, and the DAF of every row divides a precision measured on 33,374 positives by a prevalence measured on
32,942.

The practical effect is small, 1.3 percent of the positives, and it cancels out of our comparison because
both the paper and we go through the same code. But it is worth stating plainly: Table 1's classification
metrics are computed against 33,374 stable materials, not the 32,942 the text reports. Rounding the frame
after classifying, or before computing the prevalence, would make the two agree.

## What the code looks like today

Checked 2026-12-15, after the recount, so none of it touched the frozen rule. The repository has moved a
long way past v1.3.1, and **both of the code points above are already fixed on `main`**.

`preds.py` is gone; the metrics now live in `matbench_discovery/metrics/discovery.py`. The blanket
`.round(3)` is gone with it, replaced by a comment that names the exact problem and an integer-scaled
computation to avoid it:

> WBM reference energies are stored to 1e-6 eV/atom (...). Predicted hull distances are computed on this
> grid in exact arithmetic so stability calls at the threshold are decided by the data.

The mixed convention is gone too: `prevalence` is now `n_total_pos / n_total` from the same counts that
produce precision, rather than from a separately loaded unrounded frame. And `Accuracy` is
`_safe_div(n_true_pos + n_true_neg, n_total)`, so it no longer divides by the length of a NaN-dropped
array. Nothing in this report asks for a change there.

What does not age away is the provenance question. The paper cites v1.3.1, and two rows of its Table 1
cannot be produced from it.

## How to rerun

```
python -I scripts/01_claims.py    # refuses to run once claims.sha256 exists
python -P scripts/02_recount.py   # gates on the zip md5 and the claims hash
python -P scripts/03_diagnose.py  # the two readings above
python -I scripts/04_claims_later_files.py    # freezes the 18 values of the two missing rows
python -P scripts/05_recount_later_files.py   # gates on the zip md5, the claims hash and the git blob hashes
```

`data/dl/mbd.zip` has to be fetched first; `data/README.txt` says where from. Needs pandas and numpy, not
scikit-learn. About a minute of CPU, no GPU. Nothing from the authors or the publisher is redistributed
here.

## Answered

The maintainer replied on 2026-12-16 and closed the issue. Our reading of the dates was right: both rows were added after v1.3.1 was archived, and the Zenodo reference in the paper was never updated, because the benchmark kept growing while the manuscript was under review. The prediction files do exist in the repository at `3b10be1c`.

That pins the ORB mismatch exactly. The file there is `orbff-mptrj-only-v2-20241014.csv.gz`, added in PR #147, and its date is Table 1's Date Added of 2024-10-14 to the day, while the v1.3.1 deposit we recounted from holds `orbff-mptrj-only-v1-20240827.csv.gz`. So the nine metrics we could not reproduce for that row were computed from a later version of the model than the deposit carries, which is why ten of eleven models reproduced exactly and this one did not. eqV2 S DeNS, absent from the deposit altogether, is in the same commit as `eqV2-s-dens-mp.csv.gz` from PR #146.

He also wrote that with the v1.3.1 metrics code these files give all nine printed metrics for both rows. We ran that check on 2026-12-21, next section.

## The two missing rows, added 2026-12-21

We froze the 18 printed values of the ORB MPtrj and eqV2 S DeNS rows (SHA-256
`4f7753fb733510e244fae7e34537c8ea1ee87bdf966e92273c69ebf425384b9f`) before downloading the two files, already
knowing that the maintainer expected them to match. The rule is the frozen one: the truth and the metrics are
still those of v1.3.1, and only the prediction file changes.

**All 18 match**, on the third decimal:

| Model | F1 | DAF | Prec | Acc | TPR | TNR | MAE | RMSE | R² |
|---|---|---|---|---|---|---|---|---|---|
| eqV2 S DeNS | 0.815 | 5.042 | 0.771 | 0.941 | 0.864 | 0.953 | 0.036 | 0.085 | 0.788 |
| ORB MPtrj (v2) | 0.765 | 4.702 | 0.719 | 0.922 | 0.817 | 0.941 | 0.045 | 0.091 | 0.756 |

As a control, the ORB v1 file of the deposit went through the same script and gave the numbers of 2026-12-15
again. The text of the paper also names the model as "orb-mptrj-only-v2", which we had missed.

So 12 of the 13 models in Table 1 reproduce in full, and MACE is the one we did not test. The verdict above
stays as it is, 92 of 101, because it scores the deposit the paper cites. The files are at commit
[`3b10be1c`](https://github.com/janosh/matbench-discovery/tree/3b10be1c997f43682dba495009b77b3cc68af5ec), and
`data/README.txt` has the URLs and checksums.
