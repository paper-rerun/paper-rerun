# Reproduction report: PoseBusters docking benchmark

- Paper: Buttenschoen, Morris and Deane, *PoseBusters: AI-based docking methods fail to generate physically valid poses or generalise to novel sequences*, Chemical Science 15, 3130 (2024), doi:10.1039/d3sc04185a. Values read from arXiv 2308.05777v3 (text layer and renders of the figures). The RSC version was not compared.
- Data: Zenodo record 8278563, CC BY 4.0. `posebusters_paper_results.csv` (1,298,703 bytes, md5 `a7cbe725e86e412fdfeb3c3e35c566dd`, matches the record) and `posebusters_paper_data.zip` (md5 `f004ac7c4e68317b5348497d2bb6bee6`, matches). The list of the 308 benchmark cases is not in the record: it comes from the first author's reply on issue #31 (`posebusters_pdb_ccd_ids.txt`, 2,772 bytes, sha256 `a69a7b6b9a5a52531933078ef983e6c069e3a987a1d7a733bd7d72cbe1793de6`, no checksum from the authors).
- Target: 111 claims. 90 bar labels from Fig. 1, 4, 5 and S4, two counts from the text (TankBind on Astex), the cofactor share from Supplementary S7, and the 19 steps of the Fig. 2 waterfall. AutoDock Vina is left out of every target, because the triage saw Vina counts in issue #31. Frozen in `claims.json`, SHA-256 `386baa7cfdf0c30085ea43e664a9235b2beb079122033fa81731c116b31025eb`, at 2026-12-13T22:03:20-03:00. Before freezing we had read the CSV header, the labels of its first three columns, the first character of `sequence_identity` and the values of `has_cofactors`, and no test or RMSD column.
- Verdict: **Partially reproduced.** Of the 92 percent and count claims, 65 reproduce, 17 are near misses and 10 do not under the frozen rule. The waterfall gives 17 of 19. Most misses have one cause: in the energy-minimised runs the two planarity tests were never filled in, so the frozen rule finds no PB-valid pose at all. The deposited results therefore cannot support the Fig. 5 solid bars, which come back only when those two tests are counted as passed. Counting only ligands that loaded, as the figures seem to, brings the tally to 75, 13 and 3. An independent blind recount reached the same tallies and the same finding on the planarity columns, and added several discrepancies inside the paper that we had not checked.
- Date: 2026-12-13, revised 2026-12-14 after the blind recount
- Hardware: Ryzen 9 3900X, CPU only. Python standard library, under a second per script.

## 1. What this run is

We recounted the bar labels from the per-case results the authors deposited. This checks the step from the
results table to the figures, not the docking runs. A case is PB-valid when all 18 test columns of the CSV
are `True` (from `docked_ligand_successfully_loaded` to `no_volume_clash_with_inorganic_cofactors`). A
prediction counts when `rmsd_within_threshold` is `True`, and for the solid bars it must also be PB-valid.
The frozen rule counts an empty cell as a failure and keeps every case in the denominator. The PoseBusters
set is the 308 cases of the ids file (the CSV has 428). Sequence identity bins follow Fig. 4: [0, 30],
(30, 95], (95, 100]. The text says 90 instead of 95, and we ran that as a declared secondary.

## 2. Results

| Reading | Reproduced | Near miss | Not reproduced |
|---|---|---|---|
| Frozen rule | 65 | 17 | 10 |
| Declared secondary: `rmsd` column <= 2.0 instead of `rmsd_within_threshold` | 65 | 17 | 10 |
| Declared secondary: identity bins of the text (90%) | 52 | 18 | 22 |
| Post hoc B: an all-empty test column counts as not run | 67 | 19 | 5 |
| Post hoc C: denominator drops ligands that failed to load | 71 | 12 | 8 |
| Post hoc D: B and C | 75 | 13 | 3 |

A near miss is a value within 1.5 printed steps; at 308 cases one case is 0.32 percentage points, so most
near misses in Fig. 1 are a single case. B, C and D do not count toward the verdict (the cofactor share is
left out of them, so they sum to 91).

By figure, under the frozen rule:

| Source | Reproduced | Near | Not |
|---|---|---|---|
| Fig. 1, Astex and PoseBusters sets, no post-processing (23) | 17 | 6 | 0 |
| Fig. 4, by sequence identity (32) | 24 | 7 | 1 |
| Fig. 5, after energy minimisation (12) | 2 | 3 | 7 |
| Fig. S4, by cofactor (22) | 20 | 1 | 1 |
| Text counts, TankBind on Astex: 50 and 5 of 85 (2) | 2 | 0 | 0 |
| Cofactor share, 46% (1) | 0 | 0 | 1 |

The identity bins of the figure (95%) fit far better than those of the text (90%): 24 against 13 matches in
Fig. 4. The text's "(30 %, 90 %]" looks like a leftover from an earlier binning.

## 3. Findings

**The minimised runs were never tested for planarity.** In all 14 energy-minimisation runs of the CSV (seven
methods, two sets), `aromatic_ring_flatness_passes` and `double_bond_flatness_passes` are empty in every
row. In the runs without post-processing both columns are filled. Under the frozen rule this gives 0% PB-valid
for every method after minimisation, against 4.7% to 49% printed. Skipping the two empty columns gives
Gold 146/308, DeepDock 42, Uni-Mol 53, DiffDock 107, EquiBind 15 and TankBind 38. Of the six solid bars, two
match as they stand (DeepDock, DiffDock) and four match with the load rule below (Gold, DeepDock, Uni-Mol,
TankBind); EquiBind stays one case off under both.

What the deposit shows is that the two tests are absent from every minimised run, so the Fig. 5 solid bars
cannot be checked against it and, read from the deposit alone, they are upper bounds. It does not show how
the figure was made: the figure may well rest on planarity results that the CSV export lost. One explanation
is ruled out. The flatness module is in the first commit of the posebusters repository (`fbe5a34`,
2023-06-02), months before the Zenodo record of 2023-08, so this is not a version in which the tests did not
yet exist.

The size of the effect can be bounded from the runs without post-processing. Among the poses that are
PB-valid after minimisation on the other 16 tests, 7 of the 53 Uni-Mol and 4 of the 38 TankBind poses had
failed planarity before minimisation; for Gold, Vina, DeepDock, DiffDock and EquiBind, none had. If
minimisation never fixed a single ring, Uni-Mol would fall from 53 to 46 poses (17.2% to 14.9%) and TankBind
from 38 to 34. The paper's conclusion, that minimisation lifts the DL methods, survives that worst case. The
point matters anyway for how Fig. 5 is read, because the paper says Uni-Mol "struggles to predict planar
aromatic rings" and Fig. 6 shows a Uni-Mol pose whose rings were "flattened" by the minimisation. The
predicted poses are not deposited (the zip holds only the input structures), so we could not run the two
tests ourselves.

**The figures seem to drop ligands that failed to load.** Gold after minimisation has 167 poses within 2 Å
among 308 cases (54.2%, printed 56%) but 9 of them failed to load; 167/299 = 55.9%. The same rule fixes the
Gold bars in the (30, 95] identity bin (47/74 = 63.5% against printed 64%, 43/74 = 58.1% against 58%) and DeepDock
on Astex (29/84 = 34.5%, printed 35%). In all, the rule turns seven bars into matches and spoils two (DiffDock
and EquiBind after minimisation, within 2 Å), so it is not the whole story. The paper does not say which
denominator it used.
The rule we froze (every case counts, a failed load is a failure) is the one the methods text implies.

**Some printed labels cannot be made from 308 cases at all.** This uses the labels alone, not our counts. At
two significant digits, no whole number of cases out of 308 gives "2.0%" (6 gives 1.9, 7 gives 2.3) or
"3.3%" (10 gives 3.2, 11 gives 3.6). Taking the whole Fig. 1 PoseBusters panel, the 13 labels are jointly
reachable only with 305, 306 or 307 cases. In Fig. 4 the (95, 100] labels 6.6% and 7.4% need 121 or 122
cases, where the CSV bin holds 123 with no failed load for those methods. So at least part of the figures
was not computed over exactly the 308 cases that are deposited today. The blind recount reached this
independently, and found that removing one single case, 7QFM_AY3, lifts its tally from 74 to 88 of 91
labels. That was a search over 308 candidates, so it is a hint about what differs, not evidence of which
case. Issue #26 on the repository records that the 308 set was cut down from 428 during peer review, which
fits figures and deposit resting on slightly different runs or case lists.

**One-case differences remain.** Under reading D, 13 bars stay one case away. DiffDock on the PoseBusters set
has 39 PB-valid poses within 2 Å (12.7%) where the figure prints 12% (37 would give 12.0%). The Fig. 2
waterfall, TankBind on Astex, ends at the same 5 PB-valid poses, but one pose that the figure counts as a
protein clash fails the organic-cofactor clash test in the CSV (19 and 1 against the printed 20 and 0). The
blind recount found the same displacement in 7 of the 8 waterfall panels of Supplementary S7.

**Numbers inside the paper that disagree with each other.** These come from the blind recount; we checked
the first two against the PDF.
- The S7 caption says that of AutoDock Vina's 308 predictions, 200 are not within 2 Å, three clash with the
  protein and one with an organic cofactor, "leaving 224". 308 − 200 − 3 − 1 = 104. The arithmetic only
  works for a set of about 428, so the sentence looks like a leftover from before the final curation.
- The Astex Diverse set is called 81 complexes in the Introduction and in Section 3.1, and 85 in Fig. 1,
  in Section 3 and in the deposited data.
- The S6 and S7 captions name "panel (a)" for AutoDock Vina, where panel (a) is the crystal structures.
- The claim that only one crystal ligand of the benchmark set is rejected on the energy ratio holds for the
  428 set (7T0U_E3I), not for the 308, where none fails.

**Cofactor share.** The `has_cofactors` column marks 147 of the 308 cases (47.7%); S7 prints 46% and the main
text "About 45%". Recomputed from the deposited structures, with the definition of the S4 caption
(non-protein, non-water HETATM within 4.0 Å of a ligand heavy atom), we get 140/308 = 45.5%, and our flag
agrees with the column in 301 of 308 cases. The printed numbers are closer to the structures than to the
column, but the recount is sensitive to the definition: the blind recount tried four readings of the same
caption and got 45.1% to 47.4%, which spans both printed values and the column. Some of the disagreement
comes from the data itself. Seven benchmark protein files still hold one to four atoms of the ligand of
interest, against what the zip README says, and a few cases have cofactor-like residues recorded as ATOM
rather than HETATM. We could not find the definition the column uses.

## 4. How this was checked

An independent blind recount ran in a separate folder, from its own downloads, with its own
pre-registration (`../2024-posebusters-cego`, PREREG sha256
`6eff69589d631cd08ee73f95d10e0b945781587b315d71f848f690ccb5d3d524`, frozen 2026-12-14T01:16:30Z). It was
kept away from this folder and from issue #31. It reached the same verdicts bar by bar, found the planarity
gap on its own, and added the paper-internal discrepancies in Section 3 and the label arithmetic. Where it
and this report differ, it is in counting: it scored the unlabelled bars and AutoDock Vina, which we had
excluded, so its totals per figure are larger.

The adversarial review of this draft was cut short: the tool stopped twice while the finding list was being
written, so there is no `review/REVIEW.md`. The analysis it had run is in `review/` (scripts r01 to r08 and
their JSON). What it computed and we used here: the bound on the planarity effect, the dropped-case search,
the waterfall comparison and the leftover ligand atoms. The claims above that came from either the review
or the blind recount were recomputed here before being written, except the four paper-internal items marked
in Section 3, of which we checked the first two.

## 5. Questions for the authors

1. Were the planarity tests run on the energy-minimised poses? The deposited CSV has both columns empty for
   every minimised run, so Fig. 5's solid bars cannot be checked against it.
2. Which denominator do the figures use for ligands that failed to load?
3. Was the CSV on Zenodo produced from the same run as the figures? Several printed labels are not
   reachable from 308 cases.
4. Could the list of the 308 cases be added to the Zenodo record? Today it lives in an issue attachment.
5. The S7 caption's arithmetic (308 − 200 − 3 − 1 = 224) and the Astex count of 81 against 85 look like
   leftovers from the 428-case stage.

## 6. Files

- `claims.json`, `claims.sha256`, `claims.frozen_at.txt`: the frozen targets and rule.
- `scripts/01_claims.py`: writes the claims from the figure label runs of the PDF text layer.
- `scripts/02_recount.py`: the frozen score (`runs/recount.json`).
- `scripts/03_diagnose.py`: readings B, C and D, written after the score (`runs/diagnose.json`).
- `scripts/04_cofactors.py`: the cofactor share from the deposited structures (`runs/cofactors.json`).
- `data/`: the CSV and the ids file. The 53.7 MB zip is not redistributed; it is on Zenodo with the md5 above.
- `review/`: what the adversarial review computed before it was cut short. No finding list.
- `../2024-posebusters-cego/`: the blind recount, with its own PREREG, scripts and outputs.
