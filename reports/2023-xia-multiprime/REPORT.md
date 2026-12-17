# multiPrime: recount of the supporting tables and the 1000-sequence primer test

**Paper.** H. Xia et al., *MultiPrime: A reliable and efficient tool for targeted next-generation
sequencing*, iMeta 2(4), e143 (2023), [doi:10.1002/imt2.143](https://doi.org/10.1002/imt2.143). Text from
PMC, [PMC10989836](https://pmc.ncbi.nlm.nih.gov/articles/PMC10989836/). Tables from the supporting xlsx
(`IMT2-2-e143-s001.xlsx`). PMC serves it behind a bot check, so a person downloaded it by hand.

**Code and data.** [joybio/multiPrime](https://github.com/joybio/multiPrime) at `4edd9f9` (2023-11-02), MIT.
The paper went online on 2023-10-19. The commit before that, `4f80527` (2023-08-21), has the same code for
every script used here except `scripts/get_multiPrime.py`, which there is a regular file holding only the
text `get_multiPrime_V8.py`. That breaks the pipeline, and `4edd9f9` replaces it with the content of
`get_multiPrime_V8.py`, byte for byte. The 1000 rotavirus A sequences and their alignment are in `test_data/`.

**Verdict: Partially reproduced**, 52 of 55 claims. Every count in Tables S8 and S9 gives back the ratio
printed beside it, and the results text quotes S8 correctly. The abstract doesn't: it gives the
sensitivity as 94% and the specificity as 89%, where the counts give 87% and 94%. The one claim that needs
the tool itself, the 1000-sequence primer test, comes out lower with the repo's own pipeline settings:
94.8% for one primer pair against 98.7%, 98.5% for two against 100%. The headline result, coverage above
96% on 43,016 sequences, can't be rerun at all, since the paper names no accessions for them.

## What was frozen, and when

56 claims, frozen 2026-12-17T16:29:23-03:00, `claims.json` sha256 `e229d65c…dd9e5`. The script reads the
table values straight from the xlsx cells and refuses to run if the PMC XML or the xlsx change.

One thing to say up front. While reading the supplement to pick the claims, we already saw that the abstract's
"sensitivity of 94% and a specificity of 89%" doesn't match Table S8. That claim was frozen like the others,
and the docstring of `scripts/01_claims.py` says so, but it was not checked blind.

## Tables S8 and S9, and the text that quotes them

Table S8 is the 80-specimen confusion matrix: 55 true positives, 8 false negatives, 1 false positive, 16
true negatives. It prints sensitivity 0.8730, specificity 0.9412 and accuracy 0.8875, and the counts give
exactly that.

| | sensitivity | specificity | accuracy | |
|---|---|---|---|---|
| Table S8 counts | 87.3% | 94.1% | 88.75% | |
| Results text | 87% | 94% | 89% | reproduced |
| Abstract | 94% | 89% | | not reproduced |

The 94% in the abstract is the specificity, and the 89% looks like the accuracy. The PMC version we read
on 2026-12-17 still has it, and Crossref lists no correction for the paper.

All 30 rows of Table S9, the per-virus scores, give back their three printed ratios from their four counts,
90 of 90 values. The sentence built on it reproduces too: only Hantaan orthohantavirus and rabies lyssavirus
have no true positive, and every other virus is above 0.95 accuracy. Each S9 row adds up to 63, the
infected specimens, not the 80 of S8. So the per-virus specificity is measured only on infected specimens
that carry some other virus, and the 17 negative specimens are left out. The formulas under the table
don't say so.

## Table S3

19 of the 20 "count (percent)" cells round correctly against the 43,016 input sequences. The exception is
`≧ 41591 (96%)`, the multiPrime core set with one mismatch, which is 96.69%, so it's a truncation, while
`≧ 41161 (96%)` two columns over is 95.69% rounded up. That doesn't change anything the paper says.

## The 1000 rotavirus sequences

The paper says multiPrime's primers covered the 1000 human rotavirus A sequences "with either one primer
pair (98.7%) or two primer pairs (100%), while DegePrime required at least four primers to attain comparable
coverage (97.8%)" (Figure 1D). It doesn't say which settings made that figure. So we ran the repo's own
pipelines on `test_data/1000_fasta.msa`, with the values in `multiPrime.yaml` for the multiPrime arm and in
`multi-DegePrime.yaml` for the DegePrime arm. `scripts/03_rotavirus.py` runs it and `logs/rotavirus_commands.log`
has every command as it ran.

| | one pair | two pairs |
|---|---|---|
| Paper, multiPrime | 98.7% | 100% |
| Ours, multiPrime, pipeline count | 94.8% (948) | 98.5% (985) |
| Ours, DegePrime, pipeline count | 71.0% (710) | |

"Pipeline count" means the coverage `get_multiPrime.py` writes. For two pairs we took the same lists of
sequences each primer misses and kept the best union over the 16 candidate pairs. Our version of that count
gives the number in the file for all 16 single pairs. The ordering the paper reports holds, with multiPrime's
best pair well above DegePrime's. The values don't, and without the settings behind Figure 1D we can't say
whether that's a different setting or a different version of the code. We didn't score the DegePrime "four
primers" part: its arm writes no per-sequence lists to combine.

A plain exact-match check (`scripts/04_pair_coverage.py`, regex on the degenerate primers) gives lower
numbers for both arms, because it ignores the one-mismatch tolerance multiPrime is built on. It doesn't
measure what the paper claims, and we didn't use it for the verdict.

## What can't be rerun

The main comparison of the paper, over 96% and 95% coverage on "43,016 sequences derived from eight different
viruses" against 78% and 69% for DegePrime (Figure 1I, Table S3), uses a set "obtained from the National
Center for Biotechnology Information (NCBI)". The paper, the supplement and the repo give no accession list,
no query and no download date. Influenza A alone is 27,727 of those sequences and grows every month, so a
fresh download wouldn't be the same input. The clinical results (Tables S4 to S9) come from sequencing runs
we don't have, so only their arithmetic is checked here.

## Notes on running it

- On Windows, git checks the repo's symlinks out as small text files. `scripts/multiPrime-core.py` holds the
  text `multiPrime-core_V20.py` and `get_degePrimer.py` holds `get_degePrimer_V6.py`, so we called those
  targets directly.
- The scripts used here are plain Python with numpy and pandas, plus Perl for DegePrime. They ran on Python
  3.10 with numpy 1.24.3 and pandas 1.5.3 (`logs/requirements.lock.txt`), without the conda environment
  the README describes.
- Input checksums: `test_data/1000.fasta` sha256 `419e2f91…5db72`, `test_data/1000_fasta.msa` sha256
  `afec045e…502f4`, both at `4edd9f9`.

## Notes for the authors

Draft issue, not posted:

> **Abstract gives sensitivity 94% / specificity 89%, Table S8 and the results give 87% / 94%**
>
> Hi Junbo, we re-ran the arithmetic of the supporting tables and the 1000-sequence rotavirus test from the repo.
> Tables S8 and S9 are fully consistent: every printed ratio comes back from its counts. But the abstract says
> "a sensitivity of 94% and a specificity of 89%". Table S8 (55 / 8 / 1 / 16) and the results section give
> sensitivity 87%, specificity 94% and accuracy 89%, so the abstract seems to have the labels shifted. Since
> you went through the journal for Figure S2 before (#10), maybe this one could go in the same way.
>
> Two smaller things. Could you share the accession list (or the NCBI query and date) for the 43,016 sequences
> behind Figure 1I and Table S3? Without it the main comparison can't be rerun. And which settings made Figure 1D?
> With `multiPrime.yaml` on `test_data/1000_fasta.msa` at 4edd9f9 we get 94.8% for the best pair and 98.5% for the
> best two, against 98.7% and 100% in the paper.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human before
publication. No number here was typed by hand: each comes from code that ran on this machine, and the scripts,
logs and outputs are in this folder. Method: https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
