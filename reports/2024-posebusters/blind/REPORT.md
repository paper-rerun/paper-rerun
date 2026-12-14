# Blind recount: PoseBusters (Chem. Sci. 15, 3130, 2024; arXiv 2308.05777v3)

## Pre-registration
- `PREREG.md` sha256 `6eff69589d631cd08ee73f95d10e0b945781587b315d71f848f690ccb5d3d524`, frozen 2026-12-14T01:16:30Z. The hash is in `PREREG.sha256` (LF line endings, passes `sha256sum -c`) and the time in `PREREG.timestamp`. It was not edited afterwards.
- Before freezing I read the paper, the Zenodo text, the zip README and the posebusters source. From the CSV I read only the header and the dataset, method and post-processing labels (`scripts/labels.py`).

## Inputs (all downloaded by me)
- Paper v3 PDF: sha256 b18b3357f05eacd6734c01268ae9cecff6dc79d04a949089903710d7ab840d5e.
- CSV: md5 a7cbe725e86e412fdfeb3c3e35c566dd. Zip: md5 f004ac7c4e68317b5348497d2bb6bee6. Both match the Zenodo API.
- 308 list: sha256 a69a7b6b9a5a52531933078ef983e6c069e3a987a1d7a733bd7d72cbe1793de6, 308 unique ids.
- posebusters repo: HEAD 5fa994f. I also read the paper-era commit 1b265d3 (2023-08-25). Nothing was run.

## Readings
**Primary (pre-registered):**
- R1: the RMSD criterion is `rmsd_within_threshold` = True.
- P1: PB-valid means all 18 test columns are True.
- E1: an empty cell counts as a fail.
- L1: the 308 list, matched as PDB_CCD.
- D1: the denominator is every case in the list or stratum (308 or 85).
- B1: identity bins as in the figure legend: [0,30], (30,95], (95,100].
- W1: waterfalls counted sequentially; an empty cell is a fail.

**Alternatives, one change at a time:**
- R2 / R3: rmsd ≤ 2 / rmsd < 2.
- P2: drop the loaded test. P3: drop the 4 cofactor tests.
- E2: empty = pass. E3: drop rows with an empty cell.
- L2: all 428 cases.
- D2: drop failed loads from the denominator.
- B2: the text's bins, with edges at 30 and 90.

That makes 10 readings per figure (`runs/out/readings.tsv`). After the freeze I added one combined reading: D2 plus "empty cells in loaded rows are ignored".

**How the CSV behaves:**
- R1, R2 and R3 give identical results.
- P1 equals P2, because `docked_ligand_successfully_loaded` is never False. A failed load is a fully empty row; there are 85 such rows.
- So "empty" and "failed load" are the same thing everywhere except the flatness columns of the energy-minimisation (EM) runs.

## Summary of verdicts (printed labels; unlabelled bars excluded)
"Near" means within one unit of the printed last digit, which here is always one case off.

| Figure | Labels | Primary: match / near / mismatch | D2 (+ empties ignored): match / near / mismatch |
|---|---|---|---|
| Fig 1 Astex | 14 | 13 / 1 / 0 | 14 / 0 / 0 |
| Fig 1 Benchmark (= Fig 5 "no post-processing") | 13 | 8 / 5 / 0 | 9 / 4 / 0 |
| Fig 4 (identity bins) | 38 | 30 / 6 / 2 | 32 / 6 / 0 |
| Fig 5 with energy minimisation | 14 | 2 / 2 / 10 | 9 / 3 / 2 |
| Fig S4 (cofactor) | 26 | 24 / 1 / 1 | 24 / 1 / 1 |

Waterfalls (exact counts):
- Fig 2 and Fig S6 (Astex): 7 of 8 panels are exact. The TankBind panel is off at 2 positions but ends on the same final count.
- Fig S7 (Benchmark): only 1 of 8 panels is exact (EquiBind).

D2 was pre-registered and improves Fig 1, Fig 4 and Fig 5 as whole figures. By the pre-registered rule, it is the better denominator reading.

## Claims that are not a match under both readings
All other bars match; see `claims_table.md`.

| Panel | Method | Printed | Primary k/n (%) | Verdict | D2 k/n (%) | Verdict |
|---|---|---|---|---|---|---|
| Fig1 Astex RMSD | DeepDock | 35 | 29/85 (34.12) | near | 29/84 (34.52) | match |
| Fig1/Fig5 Bench RMSD | DeepDock | 20 | 60/308 (19.48) | near | same | near |
| Fig1/Fig5 Bench RMSD | EquiBind | 2.0 | 6/308 (1.948) | near | 6/307 (1.954) | match |
| Fig1/Fig5 Bench PB | Uni-Mol | 2.0 | 6/308 (1.948) | near | same | near |
| Fig1/Fig5 Bench PB (text "DiffDock 12 %") | DiffDock | 12 | 39/308 (12.66) | near | 39/307 (12.70) | near |
| Fig1/Fig5 Bench PB | TankBind | 3.3 | 10/308 (3.25) | near | same | near |
| Fig4 (30,95] RMSD / PB | Gold | 64 / 58 | 47/76 (61.8) / 43/76 (56.6) | MISMATCH x2 | 47/74 (63.5) / 43/74 (58.1) | match |
| Fig4 (30,95] PB | DiffDock | 11 | 9/76 (11.84) | near | 9/75 (12.0) | near |
| Fig4 (95,100] RMSD | DeepDock | 25 | 30/123 (24.39) | near | same | near |
| Fig4 (95,100] PB | Gold | 58 | 72/123 (58.5) | near | same | near |
| Fig4 (95,100] PB | DeepDock | 6.6 | 8/123 (6.50) | near | same | near |
| Fig4 (95,100] PB | Uni-Mol | 2.5 | 3/123 (2.44) | near | same | near |
| Fig4 (95,100] PB | TankBind | 7.4 | 9/123 (7.32) | near | same | near |
| Fig5 EM RMSD | Gold / Vina | 56 / 56 | 167/308 (54.2) / 169/308 (54.9) | MISMATCH | 167/299 (55.9) / 169/301 (56.1) | match |
| Fig5 EM RMSD | Uni-Mol / TankBind | 29 / 22 | 87/308 (28.2) / 66/308 (21.4) | near | 87/301 (28.9) / 66/300 (22.0) | match |
| Fig5 EM RMSD | DiffDock | 40 | 122/308 (39.6) | match | 122/300 (40.7) | near |
| Fig5 EM RMSD | EquiBind | 5.4 | 17/308 (5.52) | MISMATCH | 17/299 (5.69) | MISMATCH |
| Fig5 EM PB | all 7 methods | 49 49 14 18 35 4.7 13 | 0/308 each | MISMATCH x7 | 146/299 (48.8), 149/301 (49.5), 42/301 (14.0), 53/301 (17.6), 107/300 (35.7), 15/299 (5.0), 38/300 (12.7) | 4 match; near for Vina and DiffDock; MISMATCH for EquiBind |
| FigS4 no-cofactor RMSD | Uni-Mol | 26 | 41/161 (25.47) | near | same | near |
| FigS4 has-cofactor PB | DiffDock | 7.5 | 12/147 (8.16) | MISMATCH | same | MISMATCH |

**Section 3 text and captions** use the same numbers as the Fig 1 labels and get the same verdicts:
- Astex RMSD (DiffDock 72, TankBind 59, Gold 67, Vina 58, Uni-Mol 45) and Astex PB-valid (Gold 64, Vina 56, DiffDock 47, Uni-Mol 12, DeepDock 11, TankBind 5.9) all match.
- Benchmark: Gold 55, Vina 58 and Uni-Mol RMSD 22 match. DiffDock 12 is near.
- Fig 2 caption "50 (59 %)" and "5 (5.9 %)": match.

**Other claims:**

| Claim | Printed | Recount | Verdict |
|---|---|---|---|
| Fig 2 TankBind Astex waterfall | protein distance −20, organic distance 0, final 5 | protein −19, organic −1, final 5 | 20/22 positions match; final count matches |
| Fig S7 Benchmark waterfalls | | 7 panels differ only at the intermolecular steps: the printed protein-distance step is larger and the organic-cofactor step is 0 | final counts differ: crystal 306 vs 307, Vina 178 vs 179, Gold 167 vs 168, DiffDock 38 vs 39 (printed vs CSV) |
| S6 caption example (Vina, Astex) | 37 RMSD > 2 Å, 1 energy, 47 pass | 36 / 1 / 48; the panel itself prints 36 and 48 | caption disagrees with its own panel and with the data |
| S7 caption example (Vina, Benchmark) | 200 RMSD > 2 Å, 3 protein, 1 organic, 224 pass | 124 RMSD > 2 Å, 2 energy, 2 protein, 1 organic, 179 pass; 308 − 200 − 4 = 104, not 224 | arithmetically impossible |
| S6/S7 caption panel letter | "panel (a)" for Vina | panel (a) is the crystal structures; Vina is (b) | wrong letter |
| Crystal ligands: bond length/angle/clash | all but one Astex, all Benchmark pass | Astex: 1 fails (1JD0_AZM); Benchmark: 0 | match |
| Crystal ligands: flatness | all pass | 0 failures in both sets | match |
| Crystal ligands: energy ratio (also Fig S14) | one rejected per set | Astex 1 (1YGC_905); Benchmark-308: 0; Benchmark-428: 1 (7T0U_E3I, not in the 308) | Astex matches; Benchmark matches only the 428 set |
| Crystal ligands: distance tests | all Astex, all but one Benchmark pass | Astex 0 fail; Benchmark 1 (7T0D_FPP, organic-cofactor distance) | text matches; the S7 crystal panel (2 protein failures) does not |
| Cofactor share, main text | "about 45 %" | `has_cofactors`: 147/308 = 47.7 % (43.7 % on the 428) | not reproduced |
| Cofactor share, Fig S5 | 46 % within 4 Å | recomputed from the zip, 4 readings: 45.1 / 46.1 / 46.4 / 47.4 % | within the spread of my readings; the deposited column says 47.7 % |
| Astex identity | 67 of 81 above 95 % | 67 of 85 | numerator matches; the paper says 81 here and in the Introduction, but 85 in Fig 1, Section 3 and the data |
| Fig 4 bin edges | text: (30,90], (90,100]; legend: 95 | legend bins: 32/38 labels match; text bins: 14/38 | the figure used 95; the text's "90" is wrong |

## Findings, ranked by certainty

### Facts from the files
1. **Two of the 18 PB tests are missing for every energy-minimisation run.**
   - `aromatic_ring_flatness_passes` and `double_bond_flatness_passes` are empty in all 7 EM runs of both datasets (85 and 428 rows each).
   - Read literally ("passes all tests"), every Fig 5 EM PB-valid bar is 0 %.
   - The printed EM bars (49, 49, 14, 18, 35, 4.7, 13) can only be recovered by treating those two tests as passed. From the deposit they are therefore upper bounds.
   - Before minimisation, 7 of the 53 Uni-Mol and 4 of the 38 TankBind poses that end up EM PB-valid had failed flatness. For the other methods, none had.
2. **Failed loads are fully empty rows, never False.**
   - In the 308 'none' runs: Gold 6YRV_PJ8 and 7P2I_MFU, DiffDock 7U0U_FK5, EquiBind 8F4J_PHO. In Astex: DeepDock 1G9V_RQ3.
   - After EM, 7 to 9 cases per method fail to load. Seven of them fail for every method.
   - Dropping failed loads from the denominator (D2) fixes the two Fig 4 Gold mismatches and the Gold and Vina EM RMSD bars. The paper says the denominator is 308.
3. **Some labels are arithmetically unreachable with the stated denominator.** This uses the printed labels only, not my counts.
   - At 2 significant digits, "2.0 %" and "3.3 %" cannot be made from any integer count out of 308.
   - The whole Fig 1 Benchmark panel is reachable only with n = 305, 306 or 307.
   - In Fig 4, the (95,100] labels 4.1 / 6.6 / 7.4 % are reachable only with n = 121 or 122. The CSV has 123 cases in that bin, with no failed loads for those methods.
   - The other two bins are reachable only at exactly 109 and 76, which are the CSV sizes.
4. **The S7 waterfalls do not come from the same test results as the CSV.**
   - In 7 of 8 panels, organic-cofactor clashes appear under protein clashes, and four final counts are one higher in the CSV.
   - Fig 2 shows the same pattern for one Astex case.
   - The S6 and S7 captions match neither their own panels nor the data.
5. **The Benchmark crystal energy claim is stale.** "Only one rejected" is true for the 428 set (7T0U_E3I), but no crystal ligand in the 308 fails the energy ratio.
6. **Fig 4 text edges are wrong.** The text says 90 %, the legend says 95 %, and the data reproduce 95.
7. **Astex count.** The paper says 81 in the Introduction and Section 3.1; the data, Fig 1 and the zip have 85.
8. **Cofactor share.** The column gives 47.7 %. The two texts disagree with each other (45 % vs 46 %). My zip recount agrees with the column on 294 to 301 of the 308 cases, depending on the reading.
9. **Data audit.**
   - 7695 rows = 15 × 85 + 15 × 428, 27 columns, no duplicates.
   - All 308 ids are present, and every run has the same case set. Cofactor and identity values are constant per case. Booleans are clean.
   - The only columns empty for whole runs are the EM flatness columns.
   - The documentation (428 cases plus a pointer to the 308 list) matches the files.
   - The README says protein files contain no ligand of interest, but 7 Benchmark protein files (6 of them in the 308) still hold 1 to 4 HETATM atoms with the ligand's CCD code: 7WUX_6OI, 7NR8_UOE, 8EX2_Q2Q, 5SAK_ZRY, 7RNI_60I, 7Q25_8J9.
   - Astex EM runs are deposited but unused. The data for Figs S21/S22 is not deposited.
10. **Cross-references.**
    - The main text cites "SI Fig S5/S6" for the waterfalls and "S3/S2" for the cofactor analysis. In the SI they are S6/S7 and S4/S5.
    - Figs S18/S19 give a 5 % volume cutoff and S20 gives 20 %, against 7.5 % in Table 4.

### Interpretation (not established by the files)
- Findings 3 and 4 look like figures made from a slightly different results version or case list than the one deposited: Benchmark denominators of 305 to 307, a high-identity bin one or two cases smaller, and waterfalls with extra protein clashes. I can't tell which version from the deposit.
- **Exploratory drop search** (`scripts/dropsearch.py`, post-hoc): I removed one or two Benchmark cases from every method and counted how many of the 91 labels then match.
  - Baseline is 74/91.
  - Dropping the single case 7QFM_AY3 (100 % identity, no cofactor) gives 88/91. That fixes the hi-bin labels, the 2.0 / 3.3 labels and both EquiBind EM bars. The next best single case gives 86, and the best pair gives 85.
  - This was a search over 308 candidates, so treat it as a hint, not evidence.
- **DiffDock single-case story** (post-hoc): Fig 1 DiffDock PB (38 cases), the S7 DiffDock panel (38), Fig S4 has-cofactor (11/147) and the Fig 4 mid bin (8/75) all point to one DiffDock pose that is PB-valid in the CSV but not in the paper's data. Three cases fit: 7QGP_DJ8, 7TM6_GPJ, 7X5N_5M5.
- None of this changes the paper's qualitative conclusions under any reading. Gold and Vina stay far above the DL methods, the DL methods drop on low-identity targets, and EM raises DL PB-validity.
- I don't call any of this an author error. The EM flatness gap and the stale captions are facts about the deposit and the text. The deposit can't say whether the figures were made with flatness data that was later lost.

## Readings tried and chance
- 10 pre-registered one-at-a-time readings, plus 1 combined post-hoc reading, plus the drop search.
- At n = 308, a 2-significant-digit label is matched by only about 3 of the 309 possible counts, so exact matches are informative. Every near miss is one case off.

## Departures from PREREG (post-hoc)
- Added the combined reading "D2 + empty cells in loaded rows ignored". Pre-registered E2 also counted an empty RMSD as a pass, which is meaningless for failed loads.
- Added the label-only denominator feasibility check, the drop search, the DiffDock candidate list, and the scan of protein files for leftover ligand atoms.
- I did not add a cofactor reading that ignores leftover ligand atoms. Those atoms explain 2 or 3 of the disagreements with the `has_cofactors` column.

## Blindness
- I did not open, list or search anything else under `E:\Ciencia`, the paper-rerun repo or site, any maabuu/posebusters GitHub issue, session transcripts, memory files, or any third-party reproduction.
- My session's injected global context includes a memory index with a one-line title about a volunteer "reproduction of papers" project at `E:\Ciencia`. It has no PoseBusters content, and I opened none of it.
- `git fetch --unshallow --tags` downloaded the repo's full history. I read only the redock config, the intermolecular-distance, RMSD and main-module code at 1b265d3, the README and the docs file list.

## Failed or skipped
- Figs S21/S22: no data deposited.
- Figs S8–S20 distributions: the CSV has booleans only (RMSD is the only continuous value).
- "47 of 81 Astex complexes in PDBbind": not computable from the deposit.
- REPORT.md: the write was refused by the harness, so this message is the report.
- Two bugs of my own were found and fixed before these numbers: label misalignment for the EquiBind bars in `posthoc.py` (the first run showed false mismatches), and SDF `$$$$` delimiter parsing in `cofactor.py`.

## Files (all in E:\Ciencia\noturno\2024-posebusters-cego)
- PREREG.md, PREREG.sha256, PREREG.timestamp
- scripts/: recount.py, posthoc.py, dropsearch.py, cofactor.py, table.py, labels.py, pdf_extract.py, pdf_clip.py
- runs/out/: claims.tsv, claims_table.md, readings.tsv, waterfalls.tsv, crystal.txt, audit.txt, posthoc.txt, dropsearch.txt, cofactor.txt, prefreeze_labels.txt, pdf/ (page text and figure renders)
- runs/logs/: recount.log, posthoc.log, dropsearch.log, cofactor.log
- Downloads are in dl/ (paper, zenodo, list, repo).
