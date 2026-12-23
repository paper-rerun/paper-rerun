# ThermoMPNN — the benchmark tables, and a baseline that needs a step the code does not ship

- Paper: Dieckhaus, H., Brocidiacono, M., Randolph, N. Z., Kuhlman, B., "Transfer learning to leverage larger datasets for improved prediction of protein stability changes." PNAS 121(6):e2314853121, 2024. DOI: 10.1073/pnas.2314853121, PMCID PMC10861915.
- Code: https://github.com/Kuhlman-Lab/ThermoMPNN (MIT, by the authors). Two worktrees: the paper-era tag `v1.0.0` = `6181eb17ffc953493af849037b4a8c07b3d49ee5` (2023-11-30), and `main` of 2026-12-22 = `370f76ec62bd929f7425e311d8df04a0d094990f`. Both have an empty `git status --porcelain`.
- Weights: `models/thermoMPNN_default.pt`, 38,894,003 bytes, sha256 `af449118ccfb4e34971d802321907ed82a8a035ae80f055bf8fc56009a4a838a`. It is the only published checkpoint, and the file is identical in both worktrees. Every `.pt` was opened with `torch.load(..., weights_only=True)` first, to prove it holds only tensors.
- Data: the four test splits ship in the repository (`data_all/testing/`), so the 1 GB `Processed_K50_dG_datasets.zip` was not needed. Structures from Zenodo 7992926 (Megascale AlphaFold models) and 8169289 (Fireprot), plus 357 PDB entries fetched from `files.rcsb.org` for Ssym. Checksums in `checksums.txt`.
- Target: the ThermoMPNN rows of Table 2 (Megascale test, Fireprot homologue-free) and Table 3 (Ssym direct and inverse), plus the ProteinMPNN baseline of Table 2. Claims C1-C12 are pre-registered in `claims.json` (sha256 `498d08dca2616c08328cda061ea06b3ac348de1dcce7f5e267d8d84e0be2f5a6`, frozen 2026-12-22T19:49:15-03:00, before any inference ran).
- Verdict: Partially reproduced. 4 of 12 claims reproduce, 4 land one unit away in the last printed place, 3 do not, and the twelfth — the ProteinMPNN baseline — cannot be produced by the published code at all, because the unit conversion its own Methods describes is not in either tree.
- Date: 2026-12-23
- Hardware: Ryzen 9 3900X, 64 GB, CPU only, `nice -n 19`. WSL Ubuntu, Python 3.10.22, torch 2.5.1+cpu, torchmetrics 1.9.0.

## What this run is

Inference only, on the one published checkpoint, over the four test sets the repository ships. No training: Table 1 needs three training runs on a GPU, and the GPU on this machine belongs to other work.

The authors' benchmark script hardcodes `'cuda'` in eight places — the five metrics, `mut.ddG` and `model.cuda()` — so we wrote our own loop (`scripts/05_bench.py`) around their dataset classes and their `TransferModelPL`, unmodified, with the same metrics as `thermompnn_benchmarking.py`: torchmetrics, `update` per mutation, one pool per set. The ddG sign conventions are theirs and untouched; the model is loaded with `strict=True`, `.eval()` and `no_grad`.

## What was frozen, and when

`claims.json` carries the twelve claims, the comparison rule, and a written prediction about the code, all before the first inference. The rule: round our value to the places the paper prints, compare for exact equality, *reproduces* on a match, *close* when it differs by one unit of the last place, *does not reproduce* at two or more.

The prediction was that `v1.0.0` gives different numbers on two identical passes and `main` gives identical ones. Both halves came true; the next section says why.

## The finding that changed the plan

In `v1.0.0`, `transfer_model.get_protein_mpnn` builds `ProteinMPNN(...)` without passing `augment_eps`, and the class default is 0.05 (`protein_mpnn_utils.py:1186`). `ProteinFeatures.forward` then applies `X = X + self.augment_eps * torch.randn_like(X)` (`:1128-1129`) **with no `self.training` guard**. Paper-era inference therefore adds 0.05 Å of Gaussian coordinate noise on every pass, and two identical passes give different numbers. `main` builds with `augment_eps=0.0` at the call site; the class default is still 0.05.

Confirmed: the three `v1.0.0` passes differ in every metric. The spread is small on Megascale (0.0013 RMSE over 28,172 mutations) and larger on Ssym (0.013 RMSE, 0.011 PCC over 342).

**One verdict depends on which pass you look at.** C8 (Ssym direct, PCC, paper 0.72): seeds 1 and 2 give 0.7289 and 0.7325, which round to 0.73 (*close*), and seed 3 gives 0.7216, which rounds to 0.72 (*reproduces*). The other nine do not turn on any pass. The headline uses the mean of the three, and that mean was our choice after the fact: the frozen rule says "our value", singular, and asks for three passes only to measure the spread.

The other half of the prediction — that `main`, without the noise, repeats itself — holds more strongly than we wrote it. Two `main` passes over `ssym_dir` with different seeds (1 and 2) produced **byte-identical prediction files**, not merely equal metrics.

## Claim by claim

Mean of the three `v1.0.0` passes. The `main` column is one noise-free pass, as a control.

| claim | set | metric | paper | seed1 | seed2 | seed3 | mean | rounded | verdict | main |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | mega_test | RMSE | 0.71 | 0.717096 | 0.718365 | 0.717134 | 0.717532 | 0.72 | close | 0.717472 |
| C2 | mega_test | PCC | 0.75 | 0.753792 | 0.752623 | 0.753567 | 0.753327 | 0.75 | reproduces | 0.753971 |
| C3 | mega_test | SCC | 0.73 | 0.721894 | 0.721159 | 0.722778 | 0.721944 | 0.72 | close | 0.722459 |
| C4 | fireprot_HF | RMSE | 1.55 | 1.505148 | 1.502839 | 1.503955 | 1.503981 | 1.50 | does not reproduce | 1.501492 |
| C5 | fireprot_HF | PCC | 0.65 | 0.645442 | 0.647063 | 0.646798 | 0.646434 | 0.65 | reproduces | 0.647112 |
| C6 | fireprot_HF | SCC | 0.66 | 0.647705 | 0.649952 | 0.648162 | 0.648606 | 0.65 | close | 0.649062 |
| C7 | ssym_dir | RMSE | 1.12 | 1.091477 | 1.086842 | 1.099890 | 1.092736 | 1.09 | does not reproduce | 1.092386 |
| C8 | ssym_dir | PCC | 0.72 | 0.728854 | 0.732476 | 0.721649 | 0.727660 | 0.73 | close (seed 3 alone reproduces) | 0.728014 |
| C9 | ssym_inv | RMSE | 1.53 | 1.506221 | 1.503847 | 1.509430 | 1.506499 | 1.51 | does not reproduce | 1.503436 |
| C10 | ssym_inv | PCC | 0.60 | 0.599633 | 0.603141 | 0.597602 | 0.600125 | 0.60 | reproduces | 0.602697 |
| C11 | ssym_dir | mutation count | 342 | 342 | 342 | 342 | 342 | 342 | reproduces | 342 |
| C12 | mega_test, ProteinMPNN | RMSE | 1.30 | 3.866848 | — | — | 3.866848 | 3.87 | does not reproduce | — |

Four reproduce (C2, C5, C10, C11), four are one unit away (C1, C3, C6, C8), three do not (C4, C7, C9, all RMSE), and C12 has a section of its own below.

## The pattern in the RMSE

Three of our four RMSE came out **lower** than printed and the Megascale one came out slightly **higher**, while the correlations match or land one unit away:

| set | RMSE paper | ours | PCC paper | ours |
|---|---|---|---|---|
| Megascale | 0.71 | 0.72 | 0.75 | 0.75 |
| Fireprot HF | 1.55 | 1.50 | 0.65 | 0.65 |
| Ssym direct | 1.12 | 1.09 | 0.72 | 0.73 |
| Ssym inverse | 1.53 | 1.51 | 0.60 | 0.60 |

Correlations matching with RMSE displaced is what a change of scale or offset in the prediction looks like: PCC and SCC see neither, RMSE sees both. We did not chase the cause, to keep diagnosis out of the recount.

One hypothesis is already ruled out by the authors themselves. Averaging per protein instead of pooling would do this, and in issue [#10](https://github.com/Kuhlman-Lab/ThermoMPNN/issues/10) the first author says the statistics were computed "across the entire test set in all cases", which is what we did. What remains on the record is that the numbers may come from a checkpoint other than the published one. We cannot settle that with what we have.

We are not the first to see a gap here. Issue [#28](https://github.com/Kuhlman-Lab/ThermoMPNN/issues/28) reports PCC 0.71 and SCC 0.67 on Megascale test and about 0.60 on Fireprot HF from the default weights, which is further off than ours and in the same direction for the correlations. It is unanswered: the first author asked whether it had been resolved and got no reply.

On Ssym the second hypothesis has a foothold in the paper itself. The text says Ssym and S669 were evaluated with the model retrained without homologues, but the asterisk in Table 3 marks only S669, and that checkpoint is not published. We registered that ambiguity in `claims.json` before running, not after seeing the number. The number itself decides nothing, though: the gap between 1.12 and our 1.09 is 0.03 kcal/mol, and a single noisy pass on that set already spans 0.013, with n = 342. It is compatible with the hypothesis and with several others.

## C12: the ProteinMPNN baseline does not come out of the published code

Table 2 prints RMSE 1.30 kcal/mol for ProteinMPNN alone on Megascale, with PCC 0.43 and SCC 0.49; Table 1 prints the same row in triplicate, 1.295 ± 0.008 / 0.43 ± 0.01 / 0.487 ± 0.006. Running the authors' own `ProteinMPNNBaseline` class, unmodified:

| metric | paper | ours |
|---|---|---|
| RMSE | 1.30 | 3.87 |
| PCC | 0.43 | 0.432 |
| SCC | 0.49 | 0.486 |

PCC and SCC match at the printed place. The RMSE comes out almost three times larger, and this is not an error in the paper — it is units. `ProteinMPNNBaseline.forward` returns `-log_probs[position, aa]` directly as ddG (`analysis/thermompnn_benchmarking.py:58-64`), which is log-odds, not kcal/mol. The Methods describes the missing step, in the ablation subsection: the normalized log probabilities are multiplied by −1 and converted to kcal/mol by fitting a linear regression on the Megascale **training** set and applying it. An affine transform leaves PCC and SCC untouched, which is exactly why the correlations match while the RMSE does not.

That step is in neither tree. We searched the whole repository at both commits for `regress`, `lstsq`, `sklearn`, `coef_`, `intercept`, `linregress`, `np.poly`, `.fit(`, `scale`, `kcal` and `calibrat`: no relevant hit, no notebook, no stored constant. The only `.fit(` is Lightning's `trainer.fit`. And in the benchmark script's `main()` the `"Megascale-test"` and `"Fireprot-test"` entries are commented out of the dataset dict, so the published entry point does not even run the baseline on that set.

So the verdict for C12 is: **does not reproduce from the published code**, with the cause identified. The paper's number is coherent with what the paper says it did. Checking it analytically: with a standard deviation of 1.0545 kcal/mol in the experimental ddG of `mega_test` (28,172 points) and PCC 0.432109, the lowest RMSE any affine fit could reach, even fitted on the test set itself, is 1.0545 × sqrt(1 − 0.432109²) = 0.951. The printed 1.295 sits above that floor, which is where a regression fitted on train and applied to test belongs. No mystery is left; missing code is.

One inference of ours, marked as such: Table 3 gives the same baseline RMSE 3.38 on Ssym direct, which is the order of magnitude of raw log-odds. The Methods paragraph is about the ablation study, that is, Table 1. It is tempting to read that as the conversion being applied in Table 2 and not in Table 3, but we did not measure the baseline on Ssym, so it stays a guess.

A last observation that supports the noise finding: Table 1 prints "mean ± SD, three independent seeds during training" and gives ± 0.008 for the baseline row. ProteinMPNN alone is not trained. The only draw left in that row is the 0.05 Å coordinate noise.

## Counts

`mega_test.csv` has 28,312 data rows and the authors' loader hands back 28,172 mutations. The missing 140 are exactly the rows with `mut_type == "wt"`, which `MegaScaleDataset.__init__` separates out of `mut_rows` and uses only to pick up the wild-type sequence (`datasets.py:123-129`). Counted in the CSV: 140 on the nose, and zero rows with insertions, deletions, a `:` or a `-` in `ddG_ML`. No mutation was skipped by our loop on any set (`pulados: 0` in all four). The paper does not print this count, so it is not a claim.

## Splits

Checked against the authors' pickles with a whitelist unpickler, without executing their code: 28 against 28 names on Megascale and 89 against 89 on Fireprot HF, the lists equal (`results/splits.txt`). On Megascale we also checked that the test set touches neither train (239) nor validation (31). On Fireprot HF that overlap check was not done, and homology is exactly what that set is about, so it stays a gap. The Megascale split we ran is ours, rebuilt from the CSV; the Fireprot one is the authors' own, read from their pkl.

## One thing to watch for

The authors read the Ssym PDBs from a local copy (`protddg-bench-master/SSYM/pdbs`) that the repository does not ship, and we fetched current files from `files.rcsb.org` instead. `ddgBenchDataset` maps the position with `resn_list.index(pos)` and has a manual fallback when the `assert` fails, so it is sensitive to gaps and missing residues, which can differ between a revised entry and a 2019 copy. Nothing broke — 342 of 342, zero skipped — but C7 to C10 are the claims that depend on it.

## Out of scope

- Table 1 needs training in triplicate, and training needs a GPU.
- S669: the ThermoMPNN row carries an asterisk (model retrained without homologues, checkpoint not published) and the paper's S669 is filtered down to 420 of 669 variants.
- Figures 2 to 4 and the p53 and myoglobin case studies.

## Harmless, and already fixed

In `protein_mpnn_utils.py:1396` of `v1.0.0`, inside `tied_sample`, there is a `mask_attendE` that is defined nowhere in the file: the function would raise `NameError` if it were called. ThermoMPNN only calls `forward`, so nothing in the paper touches it. Someone else found this before us and reported it as issue [#18](https://github.com/Kuhlman-Lab/ThermoMPNN/issues/18); the first author patched it, and `main` reads `mask_attend` correctly. Recorded only because anyone running the paper's own tag still has it.

## Review

A second independent reading of the code, the claims and this text was done by an agent on Opus before closing, in two passes. The first found six things wrong here, all corrected above: "every RMSE came out lower" (Megascale came out higher), "no verdict depends on the noise" (C8 does), the explanation of the 140 rows, the claim count in the verdict, the missing record that the Ssym PDBs came from the RCSB, and an overlap statement about Fireprot that the script does not test. It also found a bug in `09_compara.py`: the function counting decimal places used `repr(float(...))`, and the JSON stores `1.3`, not `1.30`, so the C12 comparison would have used one place and accepted 1.26 or 1.34 as *reproduces*. Fixed before C12 was measured.

The second pass, after C12 was done, overturned the thesis this report's C12 section had been written on: it said the baseline's scale conversion was not described anywhere, and it is, in the Methods. The section was rewritten. It also found that the "3.87 against 0.72" comparison we had put in mixed log-odds with kcal/mol and overstated the problem; it is out.

Both passes recomputed the metrics independently, in pandas and numpy from the prediction CSVs, and matched our JSONs to six decimals on all four sets.

## Notes for the authors

> **Table 2's ProteinMPNN baseline needs a conversion step that is not in the repository, and paper-era inference was stochastic**
>
> Hello! We re-ran ThermoMPNN's benchmark tables on CPU with the published checkpoint, at tag
> `v1.0.0` and at `main`, using your dataset classes and `TransferModelPL` unmodified. Two things
> we think are worth a line in the README.
>
> The ProteinMPNN baseline row of Table 2 does not come out of the published code. `ProteinMPNNBaseline.forward`
> returns `-log_probs[position, aa]` straight as ddG, so the output is log-odds: we get RMSE 3.87 against the
> printed 1.30, while PCC 0.432 and SCC 0.486 match 0.43 and 0.49. The Methods explains it — the flipped log
> probabilities are converted to kcal/mol by a linear regression fitted on the Megascale training set — and an
> affine transform leaves the correlations alone, which is just what we see. But that regression is in neither
> tree: we searched both commits for `regress`, `lstsq`, `sklearn`, `coef_`, `intercept`, `linregress`, `.fit(`,
> `scale`, `kcal` and `calibrat` and found nothing, and the `"Megascale-test"` entry is commented out of the
> dataset dict in `main()`. Could the fitted coefficients, or the script that produced them, go into the repo?
>
> The second is about `v1.0.0`. `get_protein_mpnn` builds `ProteinMPNN(...)` without `augment_eps`, the class
> default is 0.05, and `ProteinFeatures.forward` applies the noise with no `self.training` guard, so inference
> at the paper's commit adds 0.05 Å to the coordinates on every pass. Three passes over the four test sets
> differ in every metric: 0.0013 RMSE on Megascale, 0.013 on Ssym direct, where it is enough to move the PCC
> across the second decimal (0.7216 to 0.7325 against the printed 0.72). `main` fixes it with `augment_eps=0.0`
> at the call site, and two of our `main` passes with different seeds give byte-identical predictions. Since
> the `v1.0.0` tag is what the paper points at, a note on that tag would save the next person three runs. It
> may also explain the ± 0.008 on the Table 1 baseline row, which has no training seed to vary.
>
> One question, if it is easy. Our RMSE comes out 0.02 to 0.05 below the printed values on Fireprot HF and both
> Ssym sets, while the correlations match, which looks like a scale or offset difference. Pooling is not the
> explanation — issue #10 says the statistics were computed across the entire test set, which is what we did — so
> the question left is the checkpoint: for the Ssym rows of Table 3, was the published `thermoMPNN_default.pt`
> used, or the homologue-free retrain the text mentions? The asterisk marks only S669. Issue #28 may be the same
> thing seen from further away: PCC 0.71 and SCC 0.67 on Megascale test from the default weights, still open.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human
before publication. No number here was typed by hand: each comes from code that ran on this machine, and
the scripts and outputs are in this folder. The per-mutation prediction CSVs are not included, because they
carry the authors' experimental ddG values; `scripts/06_roda_tudo.sh` regenerates them. Method:
https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
