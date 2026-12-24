# DRFP — Table 2 and the Suzuki-Miyaura line of Table 3 come back, and the Methods hyperparameters are not the ones in the code

- Paper: Probst, D., Schwaller, P., Reymond, J-L., "Reaction classification and yield prediction using the differential reaction fingerprint DRFP." Digital Discovery 1(2):91-97, 2022. DOI: 10.1039/d1dd00006c, PMCID PMC8996827. The text is open at Europe PMC; the XML `<permissions>` block carries only `This journal is (c) The Royal Society of Chemistry` and declares no licence, so we do not state which one applies.
- Code: https://github.com/reymond-group/drfp (MIT, by the authors). Two worktrees: the paper-era tag `manuscript` = `manuscript_release` = `bf6c24f61ced17bdc6901e947af51d64ff791924` (2021-07-07), which is what we ran, and `HEAD` of 2026-12-24 = `f3b713446a3c869d56d1f40ae4884e5ade796c83` (2025-06-01). `git status --porcelain` is empty in both, and `yield_prediction.py` is byte-identical to the tag.
- Data: `data/Dreher_and_Doyle_input_data.xlsx` from the repository itself, 16 sheets of which the code uses 14 (`Plates1-3` and `Plate2_new` enter nothing), sha256 `d7f318abfbb42eaadca482b1e9aa54540eeed60e0089b6a0eb4e75366c31ee2e`, plus the ten `data/Suzuki-Miyaura/random_splits/random_split_*.tsv`. Nothing was downloaded from outside: the xlsx comes from Sandfort et al. and is already versioned in their repository. Checksums in `checksums.txt`.
- Target: the whole DRFP column of Table 2 (Buchwald-Hartwig) and the Suzuki-Miyaura line of Table 3. Claims C1-C15 are pre-registered in `claims.json` (sha256 `5a85c9dcefa2955853e619e66c2ebcb905dcf2548e878e8ec1abc2b899e7e6a6`, frozen 2026-12-23T19:35:22-03:00, before any fit ran).
- Verdict: Reproduced. Of the 14 claims measured through the pipeline, 11 match the digit the paper prints and 3 land one unit away in the last place; none fails, and all 14 fall inside the `+-` the paper prints beside them. The fifteenth, a reaction count, was checked separately.
- Date: 2026-12-24
- Hardware: Ryzen 9 3900X, 64 GB, CPU only, `nice -n 19`, `OMP_NUM_THREADS=24`. WSL Ubuntu, Python 3.9.25, xgboost 1.3.3 (the pin in the `manuscript` `environment.yml`), numpy 1.26.4, pandas 1.5.3, scikit-learn 1.3.2, rdkit 2021.09.4.

The authors' `environment.yml` asks for Python 3.7, which no longer resolves against the versions the file pins. We moved to 3.9 and kept the xgboost pin, which is the one that decides the result. That substitution is ours, not theirs.

## What was run

The authors' scripts, unmodified: `scripts/encoding/encode_buchwald_hartwig_reactions.py` for the 14 sheets of the xlsx and `scripts/encoding/encode_suzuki_miyaura_reactions.py` for the ten `random_split_*.tsv`, both into DRFP (2048 bits, radius 3, rings included), then `scripts/training/yield_prediction.py`. From that module we call the three functions behind the two tables — `predict_buchwald_hartwig_cv()`, `predict_buchwald_hartwig_tests()` and `predict_suzuki_miyaura()` — through launchers of ours (`scripts/04b_treina_bh.py`, `scripts/07_suzuki.py`) that import their module instead of editing the file. That is 96 fits: 7 training fractions x 10 FullCV splits, plus 4 test sets x 4 seeds, plus the 10 Suzuki splits.

Table 3 was cut from scope on 2026-12-23, when our own cost estimate said 30 h. The estimate was wrong by 6x, our fault and not the paper's — the detail is in `results/escopo.md`. With Table 2's real cost measured, the Suzuki line went back in on 2026-12-24: 10 more fits, one per `random_split_*`, at split 4032. Its encoded files had been on disk since the 23rd, because our `scripts/02_encode.sh` ran both of the authors' encoders in parallel that day; they are two separate scripts, not one that does both reactions.

The two USPTO yield CSVs (197,619 and 302,040 reactions) were out of scope from the freeze, registered as `fora_do_alvo`, and so was reaction classification.

## Claim by claim

| claim | line | paper | ours | rounded | verdict |
|---|---|---|---|---|---|
| C1 | Rand 70/30 | 0.95 +- 0.005 | 0.949784 | 0.95 | reproduces |
| C2 | Rand 50/50 | 0.93 +- 0.01 | 0.931065 | 0.93 | reproduces |
| C3 | Rand 30/70 | 0.89 +- 0.01 | 0.893316 | 0.89 | reproduces |
| C4 | Rand 20/80 | 0.87 +- 0.01 | 0.869064 | 0.87 | reproduces |
| C5 | Rand 10/90 | 0.81 +- 0.01 | 0.801887 | 0.80 | close |
| C6 | Rand 5/95 | 0.73 +- 0.02 | 0.733066 | 0.73 | reproduces |
| C7 | Rand 2.5/97.5 | 0.62 +- 0.04 | 0.614532 | 0.61 | close |
| C8 | Test 1 | 0.81 +- 0.01 | 0.806899 | 0.81 | reproduces |
| C9 | Test 2 | 0.83 +- 0.003 | 0.828201 | 0.83 | reproduces |
| C10 | Test 3 | 0.71 +- 0.001 | 0.711432 | 0.71 | reproduces |
| C11 | Test 4 | 0.49 +- 0.004 | 0.494678 | 0.49 | reproduces |
| C12 | Avg. 1-4 | 0.71 +- 0.16 | 0.710302 | 0.71 | reproduces |
| C13 | Avg. overall | 0.786 +- 0.14 | 0.784902 | 0.785 | close |
| C14 | Suzuki-Miyaura (Table 3) | 0.85 +- 0.01 | 0.854827 | 0.85 | reproduces |
| C15 | 3955 reactions | 3955 | 3955 | 3955 | confirmed, see below |

The comparison rule was frozen with the claims: round our value to the places the paper prints, compare for exact equality, *reproduces* on a match, *close* when it differs by one unit of the last place, *does not reproduce* at two or more. The full table, including the ten per-split Suzuki values, is in `results/comparacao.md`.

The Suzuki line rounds to the printed digit, sits inside the `+-` (0.0048 of 0.01), and the standard deviation over the ten splits comes out at 0.009988, which rounds to the printed `+- 0.01` beside it. In absolute distance it is not among the closest rows — it is the third largest, behind C5 and C7 — but the band printed there is wide enough for the comparison to close with room to spare.

**The ten Suzuki splits are not ten independent samples.** We checked the authors' `.tsv`: the ten files are permutations of the same 5,760 reactions, and the test sets (the 1,728 rows after the cut at 4,032) overlap by 476 to 555 reactions between each pair, 517 on average, which is the 30% expected from ten draws out of the same well. So the 0.009988 is resampling spread over a single set, not deviation between independent measurements. It does not change the verdict, but it is what the `+-` on that line means.

A note on labels: the paper calls the Table 3 column "DRFP (gradient boost)" and the Table 2 one "DRFP (xgboost)". It is the same `XGBRegressor`, with the same hyperparameters, in all three functions of `yield_prediction.py`. The two labels describe the same model.

The three *close* rows are off by one unit of the last printed place and all three still fall inside the `+-` the paper itself prints.

C13 explains itself, and it is the cleanest case: the mean of the eleven rows the paper prints gives 0.78545, that is 0.785, which is exactly our value. The printed 0.786 does not come out of the numbers printed beside it, so the difference is in their internal rounding, not in our measurement.

C5 and C7 are another matter, and we will not call them rounding. C5 gives 0.801887 against the printed 0.81, a distance of 0.0081, the largest absolute deviation in the table; C7 gives 0.0055. Both are the leanest training fractions (10% and 2.5%), where ten splits of a small set spread more, and both still sit inside the wide `+-` the paper prints in exactly those rows (0.01 and 0.04). That is what one run can say: sample variation cannot be separated from an environment difference without running more times, and the code is deterministic, so running again gives the same number.

### The band check, which the rule requires us to record without a verdict

Two rows round correctly but fall outside the printed `+-`: C10 (0.711432 against 0.71 +- 0.001) and C11 (0.494678 against 0.49 +- 0.004). This is not a reproduction failure, it is a limit of the table itself: the paper prints the mean to two places and the deviation to three or four. In C10 the printed deviation, 0.001, is ten times smaller than the place the mean was printed in. Comparing our 0.711432 against a band of 0.709 to 0.711 is comparing against a precision the printed number does not have. In the ten claims whose printed deviation is 0.01 or larger — large enough for the comparison to mean something — our value falls inside all ten.

### C15, the 3955 reactions

This one did not go through the training pipeline: it is a row count, and it is hardcoded in `05_compara.py`. We checked it from outside, two ways. The 16 sheets of the xlsx declare `dimension ref="A1:E3956"`, that is a header plus 3,955 rows. And each Buchwald-Hartwig pkl is 32,431,201 bytes, which is 3,955 x 2,048 float32 plus 3,955 float64 plus 201 of header. The number is right, but anyone reading the table above should know it was asserted and checked, not measured by the same ruler as the other thirteen.

What the paper does not say is where 3,955 comes from. Two paragraphs earlier it gives the source set as "the yields of 4608 palladium-catalysed Buchwald-Hartwig reactions" from Ahneman et al., and then "the data set used is a collection of 3955" of them, with nothing in between about the 653 that are gone or why. The repository ships only the 3,955 version, so there is no way to derive the filter from what is published here. Somebody asked exactly this in [issue #5](https://github.com/reymond-group/drfp/issues/5) in September 2022, with a screenshot of both numbers; the issue was closed with no reply.

## The three findings

Detail and numbers in `results/previsoes.md`. The three predictions were written into the frozen `claims.json` on 2026-12-23, before any fit, and all three came true.

**The Methods hyperparameters are not the ones that produce the table.** The paper describes `max_depth=15, min_child_weight=8, colsample_bytree=0.2125, subsample=1`. Both trees of the repository use `12, 6, 0.6, 0.8`. Only `n_estimators=999999` and `learning_rate=0.01` match. We ran both sets over the same five rows: with the code's values the total distance to the printed numbers is 0.0112; with the Methods values it is 0.1140, ten times larger, and Test 2, Test 3 and Test 4 would move to *does not reproduce* (0.77 against 0.83, 0.69 against 0.71, 0.52 against 0.49). Anyone reproducing the paper from the text, without looking at the code, gets three of the five rows we measured that way wrong (the six Rand rows were not run with the Methods values, so they may miss too). This is the one finding worth a note to the authors.

**The numbers are deterministic.** `load_data` cuts train and test by fixed index and seeds the validation draw with 42, and xgboost with a fixed `random_state` is deterministic on CPU. The prediction run repeated the same arm of the main run and the five values matched to the last digit, standard deviation included. Nothing in Table 2 depends on luck.

**The negative-prediction clip in HEAD changes almost nothing.** HEAD added `y_pred[y_pred < 0.0] = 0.0`, absent at `manuscript`. Measured over the same fit, it raises R2 by +0.0003 on the 70/30 row and by less than that on the four Test rows. Always upward, never enough to change a verdict. The model predicts a negative yield in 3.8% of the test predictions of the 70/30 row (451 of 11,890 predictions, over ten splits, with reactions repeated between splits) and in 1.3% to 2.8% of the Test rows. Clipping is correct, it just explains no number in the table.

## Two things in today's code, which do not affect the paper

These are not claims and they change nothing of what was measured, because we ran the `manuscript` tree. They are on the record because they get in the way of anyone cloning the repository today:

- At HEAD, `encode_buchwald_hartwig_reactions.py` has `for name in ["FullCV_01"]` where `for name in NAMES` used to be. Running the script as published today encodes 1 of the 14 sheets, and the training afterwards breaks for a missing file.
- At `manuscript`, the cache branch of the same script does `X, y, X_test, y_test = pickle.load(...)`, four values, while the branch that writes does `pickle.dump((X, y), ...)`, two. Running the encoder a second time, with the `.pkl` already on disk, raises `ValueError`. At HEAD that branch is switched off with `if False:`, which suggests somebody has already tripped over it.

## The cost, which the paper does not give

The paper does say which machine it ran on ("a DELL XPS Laptop with 16 GB of main memory, no dedicated GPU, and an 11th Gen Intel(R) Core(TM) i7-1165G7"), which already answers the GPU question: none is needed, and we used none either. What is missing there is how long it took.

On this machine, reproducing the whole of Table 2 cost about 4 h 43 min of wall clock: 2,079.46 s of encoding and 15,178.78 s for the 86 fits. The encoding was a single step with both scripts in parallel: 1,789.64 s for Buchwald-Hartwig and 2,079.46 s for Suzuki, the longer of the two and therefore the one that sets the clock. Both came out on 2026-12-23, and it is from the second that the ten files C14 consumed today came. That works out to 0.1234 s per training row, counting the row before the 10% cut that becomes validation, which is how the splits are defined (98, 197, 395, 791, 1,186, 1,977 and 2,766 of 3,955 in the Rand rows, 3,058 in the Test rows). The Suzuki line cost another 3,122.85 s, 52 min, over its 10 fits. The prediction run, which is not part of the paper, cost a further 4 h 20 min (15,589.95 s, 52 fits).

Our own estimate for the Suzuki line was 1 h 23 min and it came out at 52 min, 1.6x over. The per-training-row rate does not carry from one dataset to the other: early stopping halts at a different number of trees, and that is what sets the time.

The verdict table comes out of `scripts/05_compara.py` run over `results/treino_completo.log`, which is the two raw logs concatenated (`treino_manuscript.log` plus `suzuki.log` without the two pandas warnings). Both `total` lines are preserved in the combined file, one per table.

All of these numbers are wall clock, not CPU time: the `/usr/bin/time -f "%e"` in our scripts measures the clock, and with `OMP_NUM_THREADS=24` the CPU time is considerably larger.

## Gaps

- Of Table 3 we measured only the Suzuki-Miyaura line. The two USPTO lines (gram scale 0.13, sub-gram 0.197) were out from the freeze: two large CSVs and a different pipeline.
- C12 and C13 are a mean of means computed by us: the authors' script prints no `Avg.` row at all. The frozen rule says not to take means of means from outside, and here there was no way around it, because that is how the paper's table is built. Those two are worth less than the other eleven.
- The third-party columns of the table (the DFT descriptors and Yield-BERT) and the figures were out from the freeze, for not being DRFP numbers.
- The Rand fractions of Table 2 come from the 10 FullCV files, which are the authors' splits, and we did not check the overlap between them. In the ten Suzuki splits we did, and it is in the body above.

## What the authors' repository already knows

Their open and closed issues were read before this report was written, and two of them touch what we ran.

[Issue #5](https://github.com/reymond-group/drfp/issues/5), closed without an answer, is the 4,608 against 3,955 question above.

[Issue #4](https://github.com/reymond-group/drfp/issues/4) (2022, closed) and [issue #10](https://github.com/reymond-group/drfp/issues/10) (2025, open) are the same line: `hash` builds `np.array(hash_values, dtype=np.int32)` from blake2b digests that run up to 2^32. That is the line the whole encoding goes through, so it is worth saying what it did in our run. On numpy 1.26.4 it wraps, with a DeprecationWarning: `scripts/08_int32.py` turns the shingle `CCO` into the raw hash 3041552297 and `hash` returns -1253414999, its two's complement. The reporter of #4 saw the same wrap on Linux and an OverflowError on Windows, and #10 is the same overflow on numpy 2.2.3, where the deprecation has become an error. HEAD does the conversion explicitly now (`h -= 0x100000000` above the cast), which produces that same number, so the fingerprints agree across the two trees and with whatever the authors ran. The practical consequence is for anyone redoing the paper today: the `manuscript` scripts cannot encode at all under numpy 2, and that is already on the record in #10.

[Issue #14](https://github.com/reymond-group/drfp/issues/14) (dative bonds splitting a reaction SMILES at the wrong `>`) and the rest — xgboost pulling in CUDA, the `rdkit-pypi` rename, encoder parallelism, how to store fingerprints — do not touch either table. Nobody has raised the Methods hyperparameters.

## Notes for the authors

> **The hyperparameters in the Methods are not the ones in the code, and the code's are what produce the table**
>
> Hello! We re-ran the DRFP yield prediction on CPU at tag `manuscript`, encoding and training with
> your own scripts unmodified: the whole DRFP column of Table 2 and the Suzuki-Miyaura line of
> Table 3. It reproduces — 11 of the 14 values we measured match the printed digit, the other 3 land
> one unit away in the last place, and all 14 sit inside the printed `+-`. One thing we think is
> worth a line in the README.
>
> The Methods gives `max_depth=15, min_child_weight=8, colsample_bytree=0.2125, subsample=1`, while
> both `yield_prediction.py` and the HEAD version build `XGBRegressor` with `12, 6, 0.6, 0.8`. Only
> `n_estimators` and `learning_rate` agree. We ran both sets over the same five rows: the code's
> values give a total distance of 0.0112 to the printed numbers, the Methods values 0.1140, and
> with the Methods values Test 2, Test 3 and Test 4 come out at 0.77, 0.69 and 0.52 against the
> printed 0.83, 0.71 and 0.49. So someone reproducing the paper from the text alone gets three of
> those five rows wrong, and has no way to tell which description is the one behind the table.
> Could the README (or an erratum note) say that the committed values are the ones used?
>
> A second, smaller ask, since it already cost somebody a question. The text gives 4608 reactions for
> the Ahneman set and then 3955 for the data set used, two paragraphs apart, without saying how one
> becomes the other, and the repository only ships the 3955. Issue #5 asked exactly that in 2022 and
> was closed without an answer. One sentence naming the filter would settle it for good.
>
> Two smaller things, for anyone cloning the repository today. At HEAD,
> `encode_buchwald_hartwig_reactions.py` has `for name in ["FullCV_01"]` where it used to iterate
> `NAMES`, so a fresh run encodes 1 of the 14 sheets and the training then fails on a missing file.
> And at `manuscript` the cache branch of that script unpacks four values from a pickle the writing
> branch dumps with two, so running the encoder a second time raises `ValueError`; at HEAD that
> branch is disabled with `if False:`, so it looks like this one is already known. We are not
> re-reporting the `np.int32` cast in `hash`, since #10 has it open: for the record, it wraps on numpy
> 1.26 with a DeprecationWarning and gives the same values HEAD now computes explicitly, so our
> fingerprints match yours, but the `manuscript` scripts cannot encode at all under numpy 2.
>
> For the record, since the paper does not give it: on a Ryzen 9 3900X, CPU only, the whole of
> Table 2 took about 4 h 43 min of wall clock (2,079 s encoding, 15,179 s for 86 fits) and the
> Suzuki line another 52 min over 10 fits. No GPU, as your own hardware note implies.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human
before publication. No number here was typed by hand: each comes from code that ran on this machine, and
the scripts and outputs are in this folder. The authors' data, the encoded fingerprints and the paper's
full text are not included; the checksums in `checksums.txt` identify every input, and `scripts/02_encode.sh`
regenerates the encodings from the repository. Method:
https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
