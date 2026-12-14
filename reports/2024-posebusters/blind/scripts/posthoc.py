"""Post-hoc checks (not pre-registered). Usage: python -I posthoc.py <results.csv> <ids308.txt> <outdir>
1. Denominators implied by the printed labels alone (which n make every label of a panel reachable).
2. Combined reading D2 (failed loads dropped) + empty flatness ignored in loaded rows, all figures.
3. Identity values near the bin edges.
4. Energy-minimisation runs: what the flatness gap can do."""
import csv
import sys
from collections import Counter

from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, getcontext

getcontext().prec = 50
CSV_PATH, IDS_PATH, OUT = sys.argv[1:4]


def matches(k, n, label):
	decimals = len(label.split(".")[1]) if "." in label else 0
	value = Decimal(100 * k) / Decimal(n)
	q = Decimal(1).scaleb(-decimals)
	return str(value.quantize(q, ROUND_HALF_UP)) == label or str(value.quantize(q, ROUND_HALF_EVEN)) == label


def feasible(n, label):
	return any(matches(k, n, label) for k in range(n + 1))


P = {
	"Fig1 Astex": "67 58 35 45 72 7.1 59 64 56 11 12 47 1.2 5.9",
	"Fig1 Bench (=Fig5 none)": "58 60 20 22 38 2.0 16 55 58 5.2 2.0 12 3.3",
	"Fig4 [0,30]": "53 56 13 21 15 0.0 1.8 49 54 1.8 0.0 0.92",
	"Fig4 (30,95]": "64 57 21 21 45 1.3 13 58 53 7.9 3.9 11 1.3",
	"Fig4 (95,100]": "60 65 25 23 54 4.1 30 58 65 6.6 2.5 24 7.4",
	"Fig5 EM": "56 56 21 29 40 5.4 22 49 49 14 18 35 4.7 13",
	"FigS4 no-cof": "58 55 20 26 46 2.5 20 56 54 7.5 2.5 17 5.0",
	"FigS4 has-cof": "59 65 19 18 29 1.4 12 53 63 2.7 1.4 7.5 1.4",
}
out = open(OUT + "/posthoc.txt", "w", encoding="utf-8")
out.write("== 1. Panel denominators n (60..450) for which every printed label is reachable by an integer count\n")
for panel, labels in P.items():
	ns = [n for n in range(60, 451) if all(feasible(n, label) for label in labels.split())]
	out.write("%s: %s\n" % (panel, ns))
	# Per-label windows for the large panels
out.write("\nPer-label feasible n in 290..310 for Fig1 Bench labels:\n")
for label in P["Fig1 Bench (=Fig5 none)"].split():
	out.write("  %s: %s\n" % (label, [n for n in range(290, 311) if feasible(n, label)]))
out.write("Per-label feasible n in 110..130 for Fig4 (95,100] labels:\n")
for label in P["Fig4 (95,100]"].split():
	out.write("  %s: %s\n" % (label, [n for n in range(110, 131) if feasible(n, label)]))

# Data
rows = list(csv.DictReader(open(CSV_PATH, newline="", encoding="utf-8")))
ids = set(l.strip().upper() for l in open(IDS_PATH, encoding="utf-8") if l.strip())
key = lambda r: (r["pdb_id"] + "_" + r["ccd_id"]).upper()
TESTS = [
	"docked_ligand_successfully_loaded", "molecule_passes_rdkit_sanity_check", "molecular_formula_preserved",
	"molecular_bonds_preserved", "sp3_stereochemistry_preserved", "double_bond_stereochemistry_preserved",
	"bond_lengths_within_bounds", "bond_angles_within_bounds", "no_internal_clashes",
	"aromatic_ring_flatness_passes", "double_bond_flatness_passes", "energy_ratio_within_threshold",
	"no_clashes_with_protein", "no_clashes_with_organic_cofactors", "no_clashes_with_inorganic_cofactors",
	"no_volume_clash_with_protein", "no_volume_clash_with_organic_cofactors",
	"no_volume_clash_with_inorganic_cofactors",
]
METHODS = ["gold", "vina", "deepdock", "unimol", "diffdock", "equibind", "tankbind"]


def sub(dataset, method, post, cond=None):
	s = [r for r in rows if r["dataset"] == dataset and r["method"] == method and r["post-processing"] == post]
	if dataset == "posebuster":
		s = [r for r in s if key(r) in ids]
	return [r for r in s if cond is None or cond(r)]


def k_n(s, need_pb):
	loaded = [r for r in s if r[TESTS[0]] == "True"]
	k = 0
	for r in loaded:
		if r["rmsd_within_threshold"] != "True":
			continue
		if need_pb and any(r[t] == "False" for t in TESTS):
			continue
		k += 1
	return k, len(loaded)


ident = lambda r: float(r["sequence_identity"]) * 100
panels = {
	"Fig1 Astex": [("astex", "none", None)],
	"Fig1 Bench (=Fig5 none)": [("posebuster", "none", None)],
	"Fig4 [0,30]": [("posebuster", "none", lambda r: ident(r) <= 30)],
	"Fig4 (30,95]": [("posebuster", "none", lambda r: 30 < ident(r) <= 95)],
	"Fig4 (95,100]": [("posebuster", "none", lambda r: ident(r) > 95)],
	"Fig5 EM": [("posebuster", "energy minimization", None)],
	"FigS4 no-cof": [("posebuster", "none", lambda r: r["has_cofactors"] == "False")],
	"FigS4 has-cof": [("posebuster", "none", lambda r: r["has_cofactors"] == "True")],
}
out.write("\n== 2. Reading D2 + empty test cells in loaded rows ignored (only the flatness columns of EM runs are empty)\n")
tally = Counter()
for panel, labels in P.items():
	labels = labels.split()
	dataset, post, cond = panels[panel][0]
	pairs = []
	for need_pb in (False, True):
		for m in METHODS:
			pairs.append((m, need_pb) + k_n(sub(dataset, m, post, cond), need_pb))
	# drop EquiBind PB (unlabelled) and in Fig4 [0,30] also TankBind PB
	labelled = pairs
	if panel not in ("Fig1 Astex", "Fig5 EM"):
		labelled = [p for p in pairs if not (p[1] and p[0] == "equibind")]
	if panel == "Fig4 [0,30]":
		labelled = [p for p in labelled if not (p[1] and p[0] == "tankbind")]
	for (m, pb, k, n), label in zip(labelled, labels):
		ok = matches(k, n, label)
		near = abs(Decimal(100 * k) / Decimal(n) - Decimal(label)) <= Decimal(1).scaleb(
			-(len(label.split(".")[1]) if "." in label else 0))
		v = "match" if ok else ("near" if near else "MISMATCH")
		tally[(panel, v)] += 1
		out.write("%s\t%s\t%s\t%s\t%d/%d\t%.2f\t%s\n" % (panel, m, "PB" if pb else "RMSD", label, k, n, 100.0 * k / n, v))
out.write("tally: %s\n" % sorted(tally.items()))

out.write("\n== 3. Benchmark (308) identity values within 2 points of 30, 90 and 95\n")
crys = sub("posebuster", "crystal_structures", "none")
for edge in (30, 90, 95):
	near_vals = sorted((ident(r), key(r)) for r in crys if abs(ident(r) - edge) <= 2)
	out.write("%d: %s\n" % (edge, ["%s %.4f" % (k, v) for v, k in near_vals]))
out.write("rounded to 1 decimal, cases with 95.0 < id < 95.05 or 94.95..95.0: %s\n" % [key(r) for r in crys
	if 94.95 <= ident(r) < 95.05])

out.write("\n== 4. EM runs: flatness columns empty. Cases that pass every other test with RMSD<=2 (upper bound),\n")
out.write("and the same cases in the 'none' run that fail a flatness test there\n")
for m in METHODS:
	em = {key(r): r for r in sub("posebuster", m, "energy minimization")}
	no = {key(r): r for r in sub("posebuster", m, "none")}
	upper = [k for k, r in em.items() if r[TESTS[0]] == "True" and r["rmsd_within_threshold"] == "True" and
		not any(r[t] == "False" for t in TESTS)]
	flat_fail_none = [k for k in upper if no[k]["aromatic_ring_flatness_passes"] == "False" or
		no[k]["double_bond_flatness_passes"] == "False"]
	loaded = sum(1 for r in em.values() if r[TESTS[0]] == "True")
	out.write("%s: upper bound %d (n loaded %d, %.2f%% ; /308 %.2f%%); of these, flatness failed before EM: %d\n" % (
		m, len(upper), loaded, 100.0 * len(upper) / loaded, 100.0 * len(upper) / 308, len(flat_fail_none)))
	notloaded_em = sorted(k for k, r in em.items() if r[TESTS[0]] != "True")
	out.write("    EM not loaded: %s\n" % notloaded_em)

out.write("\n== 5. Failed loads in 'none' runs (308 subset) and Astex\n")
for d in ("astex", "posebuster"):
	for m in METHODS:
		fl = [key(r) for r in sub(d, m, "none") if r[TESTS[0]] != "True"]
		if fl:
			out.write("%s %s: %s\n" % (d, m, fl))
out.close()
print("done")
