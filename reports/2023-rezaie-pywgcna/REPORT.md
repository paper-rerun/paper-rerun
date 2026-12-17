# PyWGCNA: recount of the 5xFAD results from the data in the repo

**Paper.** N. Rezaie, F. Reese, A. Mortazavi, *PyWGCNA: a Python package for weighted gene co-expression
network analysis*, Bioinformatics 39(7), btad415 (2023),
[doi:10.1093/bioinformatics/btad415](https://doi.org/10.1093/bioinformatics/btad415). Claims were read from
the PMC full text, [PMC10359619](https://pmc.ncbi.nlm.nih.gov/articles/PMC10359619/), section 3.

**Code and data.** [mortazavilab/PyWGCNA](https://github.com/mortazavilab/PyWGCNA) at `f7d0254`
(2023-06-13, version 1.2.4, the last commit before the paper came out), MIT. The paper says the data are in
`tutorials/5xFAD_paper`. We ran the steps of `tutorials/Quick_Start.ipynb` with its defaults.

**Verdict: Partially reproduced**, 7 of the 8 claims we could test. The eighth, white module enriched in cilium
terms, comes back in full once the genes get their current names: the deposited `geneList` carries old
symbols for 26 of the module's 435 genes. The analysis itself reproduces. What doesn't is running it from the
files the paper points to.

## What was frozen, and when

14 claims, frozen 2026-12-17T14:40:45-03:00 from the PMC XML (sha256 `c56252bd…6eaa2`), before any of our
numbers existed. `claims.json`, sha256 `a503fc4a…8a921`. The recount script refuses to run if either hash
changes.

Eight are about the 5xFAD data and can be tested. Six can't:

- the 3xTg-AD module count and two module sizes (17 modules, dark gray 380 genes, white 434): the bulk
  RNA-seq is on the AD Knowledge Portal, which needs an account. The repo answered the same request in
  issue #60 with a pickle on Zenodo (record 8067256). Loading a pickle runs code, so we didn't;
- the two overlaps between 5xFAD and 3xTg-AD modules, for the same reason;
- runtime against R WGCNA, which needs the ENCODE subsets, 32 cores and 300 GB.

The scoring rules went into `scripts/03_recount.py` before the run finished: module count without grey
(there was no grey module in the end), sizes exact, the age claim as a Pearson of the coral eigengene with
age in months inside 5xFAD, the hippocampus claim as a Pearson of the white eigengene with a 0/1
hippocampus column inside each genotype, and GO through Enrichr's `GO_Biological_Process_2021`, the library
PyWGCNA 1.2.4 uses, at adjusted p < 0.05.

## Results

192 samples, 23,844 genes after the library's own filtering, soft power 9, 17 modules.

| Claim | Paper | Ours | |
|---|---|---|---|
| 5xFAD modules | 17 | 17 | reproduced |
| coral size | 1335 | 1335 | reproduced |
| white size | 435 | 435 | reproduced |
| Cst7, Tyrobp, Trem2 in coral | yes | all three | reproduced |
| coral vs age, 5xFAD only | p < 0.05 | r = 0.437, p = 1.8e-5 | reproduced |
| white vs hippocampus, each genotype | significant | 5xFAD r = 0.515, p = 2.5e-7; WT r = 0.442, p = 3.0e-6 | reproduced |
| coral GO: immune response, neutrophil activation | yes | 568 significant terms, 26 with "immune", 11 with "neutrophil" | reproduced |
| white GO: cilium movement, organization, assembly | yes | 4 significant terms, all extracellular matrix, none about cilia | not reproduced |

Running the pipeline twice gave the same module for every one of the 23,844 genes.

## The white module and the old gene names

The authors left their Enrichr output in the repo (`tutorials/figures/GO/white/`, committed 2023-03-22). Our
four significant terms are there with the same overlaps: extracellular matrix organization 21/300, collagen
fibril organization 11/89 and the two structure organization terms 17/216 and 17/217. But their top term is
cilium movement at 11/52, adjusted p 1.6e-5, and ours is 4/52, adjusted p 0.48.

The seven missing genes are all in our white module, under older names:

| Enrichr / current | in the deposited `geneList` |
|---|---|
| DNAAF4 | Dyx1c1 |
| DNAI2 | Dnaic2 |
| DNAI3 | Wdr63 |
| DNAI4 | Wdr78 |
| ODAD1 | Ccdc114 |
| ODAD2 | Armc4 |
| ODAD4 | Ttc25 |

`Quick_Start.ipynb` doesn't read `5xFAD_paper/geneList`. It fetches the names live from Ensembl BioMart with
`PyWGCNA.getGeneList`, so the authors got 2023 names, and the GO 2021 library uses those. Anyone who takes the
files the paper points at gets the older ones.

`scripts/04_diagnose.py` (post hoc, run after the recount, nothing frozen was touched) renames the same
Ensembl ids with today's BioMart and runs Enrichr again:

| | white, deposited names | white, current names | authors' report |
|---|---|---|---|
| significant terms | 4 | 14 | 15 |
| cilium movement | 4/52, adj p 0.48 | 11/52, adj p 1.6e-5 | 11/52, adj p 1.6e-5 |
| cilium organization | 15/228, adj p 0.054 | 17/228, adj p 0.0022 | |
| cilium assembly | 18/314, adj p 0.058 | 20/314, adj p 0.0036 | |
| authors' top 20 terms with the same overlap | 10 | 20 | |

26 of the 435 white genes and 45 of the 1335 coral genes have a different symbol today. Coral doesn't care,
its immune signal is strong enough either way (571 significant terms with current names, 572 in the
authors' report). White sits near the cutoff, so seven names decide it.

## What the code looks like today

`tutorials/5xFAD_paper/geneList` is unchanged on `main` (`f1d470e`, 2025-02-17), so the finding above still
applies. `getGeneList` on `main` builds its table with `pd.concat`; in 1.2.4 it used `DataFrame.append` row by
row, which is slow on the 78,348 ids BioMart returns but works on the pinned pandas 1.4.4.
`getGeneListGOid` on `main` still uses `DataFrame.append`, which pandas 2 removed.

## How to rerun

1. Clone mortazavilab/PyWGCNA and check out `f7d0254`.
2. Python 3.10 (pandas 1.4.4 and scipy 1.9.1 have no wheels for 3.12), install `requirements.txt` without
   the sphinx theme, then the package with `--no-deps`. Our lock is `logs/requirements.lock.txt`.
3. `scripts/01_claims.py` (needs the PMC XML), `02_run.py`, `03_recount.py`, `04_diagnose.py`. The last two
   call Enrichr and `04` also calls BioMart, so both need network access.

Checksums of the deposited files are in `data/README.txt`. `02_run.py` checks them before it starts.

## Notes for the authors

Draft issue, not posted:

> **`tutorials/5xFAD_paper/geneList` has older gene symbols, and the white module loses its cilium enrichment with it**
>
> Hi, we re-ran the 5xFAD analysis from the paper with PyWGCNA 1.2.4 and the files in `tutorials/5xFAD_paper`.
> Everything we could test matches: 17 modules, coral 1335 genes, white 435, Cst7/Tyrobp/Trem2 in coral,
> coral against age, white against hippocampus, and the coral GO terms.
>
> The one thing that doesn't is white's GO enrichment when the names come from the deposited `geneList`:
> cilium movement drops from 11/52 to 4/52 (adjusted p 1.6e-5 to 0.48). DNAI2, DNAI3, DNAI4, ODAD1, ODAD2,
> ODAD4 and DNAAF4 are in the module, but `geneList` calls them Dnaic2, Wdr63, Wdr78, Ccdc114, Armc4, Ttc25
> and Dyx1c1, so Enrichr doesn't count them. With current BioMart names we get your report back
> (`tutorials/figures/GO/white`, 20 of its top 20 terms with the same overlaps).
>
> Would it be possible to refresh `geneList` from BioMart, or say in the README which Ensembl release it
> comes from? The notebook uses `getGeneList`, so only people starting from the deposited files hit this.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human before
publication. No number here was typed by hand: each comes from code that ran on this machine, and the scripts,
logs and outputs are in this folder. Method: https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
