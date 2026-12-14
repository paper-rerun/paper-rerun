# PREREG: blind recount of PoseBusters (Buttenschoen, Morris, Deane, Chem. Sci. 15, 3130, 2024; arXiv 2308.05777v3)

Written after reading the paper (v3 PDF text layer + rendered figures), the Zenodo description, the zip README and
the posebusters source (HEAD 5fa994f and the paper-era commit 1b265d3, 2023-08-25), and after reading only the CSV
header and the dataset / method / post-processing label columns. No test, RMSD, sequence_identity or has_cofactors
value has been read.

## Inputs (all downloaded by me)
- Paper: arxiv 2308.05777v3, sha256 b18b3357f05eacd6734c01268ae9cecff6dc79d04a949089903710d7ab840d5e
- posebusters_paper_results.csv, md5 a7cbe725e86e412fdfeb3c3e35c566dd (matches Zenodo API)
- posebusters_paper_data.zip, md5 f004ac7c4e68317b5348497d2bb6bee6 (matches Zenodo API)
- 308 list posebusters_pdb_ccd_ids.txt, sha256 a69a7b6b9a5a52531933078ef983e6c069e3a987a1d7a733bd7d72cbe1793de6

Known from labels only: 7695 data rows, 27 columns; astex x 85 and posebuster x 428 for each of
{crystal_structures, deepdock, diffdock, equibind, gold, tankbind, unimol, vina} x {none, energy minimization}
(crystal_structures only `none`). No rows for the Uni-Mol 6/10 A pockets or the alternative Gold sites, so
Figs S21/S22 cannot be checked.

## Column mapping
- Test columns (Table 4, 18 tests, CSV cols 8-25): docked_ligand_successfully_loaded, molecule_passes_rdkit_sanity_check,
  molecular_formula_preserved, molecular_bonds_preserved, sp3_stereochemistry_preserved,
  double_bond_stereochemistry_preserved, bond_lengths_within_bounds, bond_angles_within_bounds, no_internal_clashes,
  aromatic_ring_flatness_passes, double_bond_flatness_passes, energy_ratio_within_threshold, no_clashes_with_protein,
  no_clashes_with_organic_cofactors, no_clashes_with_inorganic_cofactors, no_volume_clash_with_protein,
  no_volume_clash_with_organic_cofactors, no_volume_clash_with_inorganic_cofactors.
- RMSD: rmsd_within_threshold; rmsd (numeric).
- Strata: sequence_identity, has_cofactors.
- Method map: gold=Gold, vina=Vina, deepdock=DeepDock, unimol=Uni-Mol, diffdock=DiffDock, equibind=EquiBind,
  tankbind=TankBind. "No post-processing" = `none`; "With energy minimization" = `energy minimization`.
- Boolean parsing: case-insensitive "true"/"1"/"1.0" = True, "false"/"0"/"0.0" = False, empty / "nan" / "NA" = empty.
  Any other token is logged and treated as empty.

## Readings (primary first; alternatives are pre-registered diagnostics)
- RMSD: **R1 rmsd_within_threshold is True** (code: `rmsd <= 2.0`). R2 rmsd <= 2.0 numeric. R3 rmsd < 2.0.
  Empty = not within (R1/R2/R3 primary); alternative R-excl = row dropped from denominator.
- PB-valid: **P1 all 18 test columns True**. P2 = 17 tests without docked_ligand_successfully_loaded.
  P3 = P1 without the 4 cofactor tests (organic/inorganic distance and volume) (diagnostic only).
- Empty test cells: **E1 empty = fail**. E2 empty = pass (ignored). E3 row with any empty needed cell excluded
  from numerator and denominator.
- Case list: **L1 = 308 ids of the attachment**, matched on `PDB_CCD` = pdb_id + "_" + ccd_id (exact, upper-case
  compared). L2 = all 428 (diagnostic: e.g. pre-revision numbers). Astex: all 85.
- Denominator: **D1 = number of cases in the list / stratum (308, 85, bin size)**. D2 = rows with
  docked_ligand_successfully_loaded True. (E3 gives its own denominator.)
- Identity units: if max(sequence_identity) <= 1.0 the values are fractions and are multiplied by 100; else percent.
- Identity bins: **B1 = figure legend [0,30], (30,95], (95,100]**. B2 = main text [0,30], (30,90], (90,100].
  Values exactly on an edge are listed. Empty identity is reported and excluded from all bins.
- Cofactor: **has_cofactors True** (parsed as above). Share = True / list size.

## Claim groups
1. Fig 1: per method (`none`), RMSD and RMSD&PB-valid, Astex (n=85) and Benchmark (n=308). 28 bars, 27 labels.
2. Section 3.1/3.2 text percentages (same quantities as Fig 1 labels): checked identically.
3. Fig 2: TankBind Astex waterfall counts. Fig S6 (Astex) and Fig S7 (Benchmark) waterfalls, 8 panels each
   including crystal_structures. **W1**: tests in figure order (loaded, RMSD, sanitisation, formula, bonds,
   tetrahedral, double-bond stereo, bond lengths, bond angles, internal clash, aromatic rings, double bonds, energy,
   protein distance, organic distance, inorganic distance, protein volume, organic volume, inorganic volume);
   each case is counted at the first column that is not True (empty = fail). W2: empty = pass (skip).
   Comparison is exact on integer counts. Also the reading examples in the S6/S7 captions.
4. Fig 4: Benchmark by identity bins, 42 bars; denominators = bin sizes.
5. Fig 5: Benchmark `none` vs `energy minimization`, 28 bars, denominators 308.
6. Fig S4: Benchmark by has_cofactors, 28 bars, denominators = stratum sizes.
7. Cofactor share: text "About 45%" and Fig S5 caption "46% ... within 4 A". From has_cofactors (L1 and L2).
   Secondary independent check from the zip: a case has a cofactor if any HETATM atom (non-water) in
   PDB_CCD_protein.pdb lies within 4.0 A of any heavy atom of the ligand. Readings: C1 ligand from
   PDB_CCD_ligand.sdf, C2 from PDB_CCD_ligands.sdf; H1 every HETATM residue counts, H2 HETATM residues that have
   backbone atom names N, CA and C (modified amino acids) are excluded. Primary C1+H1. Distance: Euclidean on PDB/SDF
   coordinates, threshold <= 4.0.
8. Crystal-structure claims (Sections 2.2.2/2.2.3, Fig S14): on crystal_structures rows (Astex 85; Benchmark 308,
   also 428):
   a. bond lengths / angles / internal clash: "all but one" Astex and all Benchmark crystal ligands pass
      (count rows failing any of the three; also each separately);
   b. aromatic-ring and double-bond flatness: all pass;
   c. energy ratio: exactly one rejected in each set;
   d. intermolecular distance: all Astex and all but one Benchmark pass (reading I1 protein distance only;
      I2 any of the three distance tests).
9. Section 3.1: "67 out of the 81 Astex proteins have more than 95 % sequence identity" - only if
   sequence_identity is populated for Astex rows: count > 95 among 85.
10. Data file audit: row counts per run, empty cells per column per run, columns empty for whole runs, duplicates of
    (dataset, method, post-processing, pdb_id, ccd_id), coverage of the 308 list in CSV and zip, documentation
    (Zenodo text, README) vs files.

## Tolerance
Printed labels carry 2 significant digits (e.g. 0.92%, 5.9%, 64%). For each label: p = 100*k/n computed exactly
(fractions). **Match** if p formatted to the label's number of decimals equals the label under round-half-up OR
round-half-even. **Near** if |p - label| <= 1 unit of the label's last digit. Otherwise **mismatch**. For every label
I also list the integer counts k consistent with it at the chosen n. Unlabelled bars: computed value reported, no
verdict. Waterfall and text counts: exact integer equality.

## How a reading is chosen
The primary reading (R1, P1, E1, L1, D1, B1, W1, C1+H1) is reported for every claim. Alternatives are reported next
to it. An alternative is only called "better" if it improves the match count for a whole figure, not one bar, and
the report states how many readings were tried. With k readings tried, a match produced only by a non-primary
reading is flagged as possibly chance (2-digit labels on small n have wide integer windows).
Mismatches are first checked against my own code (parsing, joins, edges), then denominators, empties, column choice,
bin edges, list, rounding and version, before any interpretation.
