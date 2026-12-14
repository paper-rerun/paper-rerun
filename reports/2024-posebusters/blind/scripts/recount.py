"""Blind recount of PoseBusters (Chem. Sci. 2024) from the Zenodo CSV, following PREREG.md.
Usage: python -I recount.py <results.csv> <ids308.txt> <outdir>
Stdlib only. Writes claims.tsv, waterfalls.tsv, audit.txt, crystal.txt, readings.tsv into outdir."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, getcontext

getcontext().prec = 50

CSV_PATH, IDS_PATH, OUT = sys.argv[1:4]

TESTS = [
	"docked_ligand_successfully_loaded", "molecule_passes_rdkit_sanity_check", "molecular_formula_preserved",
	"molecular_bonds_preserved", "sp3_stereochemistry_preserved", "double_bond_stereochemistry_preserved",
	"bond_lengths_within_bounds", "bond_angles_within_bounds", "no_internal_clashes",
	"aromatic_ring_flatness_passes", "double_bond_flatness_passes", "energy_ratio_within_threshold",
	"no_clashes_with_protein", "no_clashes_with_organic_cofactors", "no_clashes_with_inorganic_cofactors",
	"no_volume_clash_with_protein", "no_volume_clash_with_organic_cofactors",
	"no_volume_clash_with_inorganic_cofactors",
]
COFACTOR_TESTS = TESTS[13:15] + TESTS[16:18]
# Waterfall order of Fig 2 / S6 / S7: loaded, RMSD, then the remaining tests in Table 4 order
WATERFALL = [TESTS[0], "RMSD"] + TESTS[1:]
METHODS = ["gold", "vina", "deepdock", "unimol", "diffdock", "equibind", "tankbind"]
PANELS = ["crystal_structures", "vina", "gold", "deepdock", "diffdock", "equibind", "tankbind", "unimol"]

odd_tokens = Counter()


def parse_bool(text):
	token = text.strip().lower()
	if token in ("true", "1", "1.0"):
		return True
	if token in ("false", "0", "0.0"):
		return False
	if token in ("", "nan", "na", "none", "<na>"):
		return None
	odd_tokens[text] += 1
	return None


def parse_float(text):
	try:
		return float(text)
	except ValueError:
		return None


# Load CSV
with open(CSV_PATH, newline="", encoding="utf-8") as fh:
	reader = csv.DictReader(fh)
	header = reader.fieldnames
	rows = list(reader)

ids308 = set(line.strip().upper() for line in open(IDS_PATH, encoding="utf-8") if line.strip())


def key(row):
	return (row["pdb_id"].strip() + "_" + row["ccd_id"].strip()).upper()


# Group runs
runs = defaultdict(list)
for row in rows:
	runs[(row["dataset"], row["method"], row["post-processing"])].append(row)


def select(dataset, method, post, case_list):
	chosen = runs[(dataset, method, post)]
	if case_list == "L1" and dataset == "posebuster":
		chosen = [r for r in chosen if key(r) in ids308]
	return chosen


def rmsd_ok(row, reading):
	if reading == "R1":
		return parse_bool(row["rmsd_within_threshold"])
	value = parse_float(row["rmsd"]) if row["rmsd"].strip() else None
	if value is None or value != value:
		return None
	return value <= 2.0 if reading == "R2" else value < 2.0


def pb_cells(row, reading):
	tests = TESTS
	if reading == "P2":
		tests = TESTS[1:]
	elif reading == "P3":
		tests = [t for t in TESTS if t not in COFACTOR_TESTS]
	return [parse_bool(row[t]) for t in tests]


def count(sub, rmsd_reading="R1", pb_reading="P1", empty="E1", need_pb=False, denom="D1"):
	"""Returns (k, n) for RMSD (need_pb False) or RMSD & PB-valid (need_pb True)."""
	k = 0
	n = 0
	for row in sub:
		if denom == "D2" and parse_bool(row["docked_ligand_successfully_loaded"]) is not True:
			continue
		cells = [rmsd_ok(row, rmsd_reading)]
		if need_pb:
			cells += pb_cells(row, pb_reading)
		if empty == "E3" and any(c is None for c in cells):
			continue
		n += 1
		if empty == "E2":
			ok = all(c is not False for c in cells)
		else:
			ok = all(c is True for c in cells)
		if ok:
			k += 1
	return k, n


def fmt(k, n, decimals, mode):
	if n == 0:
		return "n/a"
	value = Decimal(100 * k) / Decimal(n)
	quantum = Decimal(1).scaleb(-decimals)
	return str(value.quantize(quantum, rounding=mode))


def verdict(k, n, label):
	if label is None:
		return "unlabelled"
	if n == 0:
		return "n=0"
	decimals = len(label.split(".")[1]) if "." in label else 0
	if fmt(k, n, decimals, ROUND_HALF_UP) == label or fmt(k, n, decimals, ROUND_HALF_EVEN) == label:
		return "match"
	value = Decimal(100 * k) / Decimal(n)
	if abs(value - Decimal(label)) <= Decimal(1).scaleb(-decimals):
		return "near"
	return "MISMATCH"


def consistent_counts(n, label):
	if label is None or n == 0:
		return ""
	return ",".join(str(k) for k in range(n + 1) if verdict(k, n, label) == "match")


# Printed labels, method order gold, vina, deepdock, unimol, diffdock, equibind, tankbind (None = no label)
P = {
	"Fig1 Astex RMSD": "67 58 35 45 72 7.1 59",
	"Fig1 Astex RMSD&PB": "64 56 11 12 47 1.2 5.9",
	"Fig1 Bench RMSD": "58 60 20 22 38 2.0 16",
	"Fig1 Bench RMSD&PB": "55 58 5.2 2.0 12 - 3.3",
	"Fig4 [0,30] RMSD": "53 56 13 21 15 0.0 1.8",
	"Fig4 (30,95] RMSD": "64 57 21 21 45 1.3 13",
	"Fig4 (95,100] RMSD": "60 65 25 23 54 4.1 30",
	"Fig4 [0,30] RMSD&PB": "49 54 1.8 0.0 0.92 - -",
	"Fig4 (30,95] RMSD&PB": "58 53 7.9 3.9 11 - 1.3",
	"Fig4 (95,100] RMSD&PB": "58 65 6.6 2.5 24 - 7.4",
	"Fig5 none RMSD": "58 60 20 22 38 2.0 16",
	"Fig5 none RMSD&PB": "55 58 5.2 2.0 12 - 3.3",
	"Fig5 EM RMSD": "56 56 21 29 40 5.4 22",
	"Fig5 EM RMSD&PB": "49 49 14 18 35 4.7 13",
	"FigS4 no-cof RMSD": "58 55 20 26 46 2.5 20",
	"FigS4 has-cof RMSD": "59 65 19 18 29 1.4 12",
	"FigS4 no-cof RMSD&PB": "56 54 7.5 2.5 17 - 5.0",
	"FigS4 has-cof RMSD&PB": "53 63 2.7 1.4 7.5 - 1.4",
}
PRINTED = {k: [None if x == "-" else x for x in v.split()] for k, v in P.items()}

# Strata
ident_cache = {}


def identity(row):
	value = parse_float(row["sequence_identity"]) if row["sequence_identity"].strip() else None
	if value is None or value != value:
		return None
	return value * IDENT_SCALE


bench_ident = [parse_float(r["sequence_identity"]) for r in runs[("posebuster", "crystal_structures", "none")]
	if r["sequence_identity"].strip()]
bench_ident = [v for v in bench_ident if v == v]
IDENT_SCALE = 100.0 if bench_ident and max(bench_ident) <= 1.0 else 1.0


def in_bin(value, bins, which):
	low_edge, high_edge = bins
	if value is None:
		return False
	if which == 0:
		return 0 <= value <= low_edge
	if which == 1:
		return low_edge < value <= high_edge
	return high_edge < value <= 100.0 + 1e-9


BINS = {"B1": (30.0, 95.0), "B2": (30.0, 90.0)}


def figure_subsets(figure, panel, case_list="L1", bins="B1"):
	"""Yields (method, rows, post) for each bar of a figure panel."""
	for method in METHODS:
		if figure == "Fig1":
			dataset = "astex" if "Astex" in panel else "posebuster"
			yield method, select(dataset, method, "none", case_list)
		elif figure == "Fig5":
			post = "energy minimization" if "EM" in panel else "none"
			yield method, select("posebuster", method, post, case_list)
		elif figure == "Fig4":
			which = 0 if "[0,30]" in panel else (1 if "(30,95]" in panel else 2)
			sub = select("posebuster", method, "none", case_list)
			yield method, [r for r in sub if in_bin(identity(r), BINS[bins], which)]
		elif figure == "FigS4":
			want = "has-cof" in panel
			sub = select("posebuster", method, "none", case_list)
			yield method, [r for r in sub if parse_bool(r["has_cofactors"]) is want]


def evaluate(reading):
	"""reading: dict with R, P, E, L, D, B. Returns list of claim rows."""
	out = []
	for panel, labels in PRINTED.items():
		figure = panel.split()[0]
		need_pb = panel.endswith("&PB")
		subsets = list(figure_subsets(figure, panel, reading["L"], reading["B"]))
		for (method, sub), label in zip(subsets, labels):
			k, n = count(sub, reading["R"], reading["P"], reading["E"], need_pb, reading["D"])
			computed = fmt(k, n, 2, ROUND_HALF_EVEN) if n else "n/a"
			out.append((panel, method, label, k, n, computed, verdict(k, n, label), consistent_counts(n, label)))
	return out


PRIMARY = {"R": "R1", "P": "P1", "E": "E1", "L": "L1", "D": "D1", "B": "B1"}
primary = evaluate(PRIMARY)
with open(OUT + "/claims.tsv", "w", encoding="utf-8") as fh:
	fh.write("panel\tmethod\tprinted\tk\tn\tcomputed_pct\tverdict\tcounts_matching_label\n")
	for line in primary:
		fh.write("\t".join(str(x) for x in line) + "\n")

# Alternative readings, one factor changed at a time
ALTS = [("R", "R2"), ("R", "R3"), ("P", "P2"), ("P", "P3"), ("E", "E2"), ("E", "E3"), ("L", "L2"), ("D", "D2"),
	("B", "B2")]
with open(OUT + "/readings.tsv", "w", encoding="utf-8") as fh:
	fh.write("reading\tfigure\tmatch\tnear\tmismatch\tunlabelled\tchanged_bars\n")
	readings = [("primary", PRIMARY)] + [("%s=%s" % a, dict(PRIMARY, **{a[0]: a[1]})) for a in ALTS]
	base = {(r[0], r[1]): r for r in primary}
	for name, reading in readings:
		result = evaluate(reading)
		for figure in ["Fig1", "Fig4", "Fig5", "FigS4"]:
			sel = [r for r in result if r[0].startswith(figure + " ")]
			c = Counter(r[6] for r in sel)
			changed = [r for r in sel if (r[3], r[4]) != base[(r[0], r[1])][3:5]]
			desc = "; ".join("%s %s %d/%d->%d/%d %s" % (r[0], r[1], base[(r[0], r[1])][3], base[(r[0], r[1])][4],
				r[3], r[4], r[6]) for r in changed)
			fh.write("%s\t%s\t%d\t%d\t%d\t%d\t%s\n" % (name, figure, c["match"], c["near"], c["MISMATCH"],
				c["unlabelled"], desc))


# Waterfalls
def waterfall(sub, empty="E1"):
	counts = Counter()
	for row in sub:
		failed_at = None
		for test in WATERFALL:
			value = rmsd_ok(row, "R1") if test == "RMSD" else parse_bool(row[test])
			bad = (value is not True) if empty == "E1" else (value is False)
			if bad:
				failed_at = test
				break
		counts[failed_at or "PASS"] += 1
	return [len(sub)] + [-counts[t] for t in WATERFALL[:2]] + [len(sub) - counts[WATERFALL[0]] - counts["RMSD"]] + \
		[-counts[t] for t in WATERFALL[2:]] + [counts["PASS"]]


PRINTED_WF = {
	"astex": {
		"crystal_structures": "85 0 0 85 0 0 0 0 0 0 0 -1 0 0 -1 0 0 0 0 0 0 83",
		"vina": "85 0 -36 49 0 0 0 0 0 0 0 0 0 0 -1 0 0 0 0 0 0 48",
		"gold": "85 0 -28 57 0 0 0 0 0 0 0 0 0 0 0 -3 0 0 0 0 0 54",
		"deepdock": "85 -1 -55 29 0 0 0 -7 0 0 0 -5 0 0 -2 -6 0 0 0 0 0 9",
		"diffdock": "85 0 -24 61 0 0 0 0 0 0 0 0 0 0 -1 -19 0 -1 0 0 0 40",
		"equibind": "85 0 -79 6 0 0 0 0 0 0 0 0 0 0 0 -5 0 0 0 0 0 1",
		"tankbind": "85 0 -35 50 0 0 0 -17 -2 0 0 -3 0 0 -3 -20 0 0 0 0 0 5",
		"unimol": "85 0 -47 38 0 0 0 -7 0 -15 -2 0 0 0 0 -4 0 0 0 0 0 10",
	},
	"posebuster": {
		"crystal_structures": "308 0 0 308 0 0 0 0 0 0 0 0 0 0 0 -2 0 0 0 0 0 306",
		"vina": "308 0 -124 184 0 0 0 0 0 0 0 0 0 0 -2 -4 0 0 0 0 0 178",
		"gold": "308 -2 -127 179 0 0 0 0 0 0 0 0 0 0 -1 -11 0 0 0 0 0 167",
		"deepdock": "308 0 -248 60 0 0 0 -6 0 0 0 -5 0 0 -4 -28 0 -1 0 0 0 16",
		"diffdock": "308 -1 -190 117 0 0 0 0 -1 0 0 -3 0 0 -2 -72 0 0 -1 0 0 38",
		"equibind": "308 -1 -301 6 0 0 0 0 0 0 0 0 0 0 0 -6 0 0 0 0 0 0",
		"tankbind": "308 0 -259 49 0 0 0 -13 0 -1 0 -8 0 0 -3 -14 0 0 0 0 0 10",
		"unimol": "308 0 -241 67 0 0 0 -20 0 -15 -9 0 -1 0 0 -16 0 0 0 0 0 6",
	},
}
WF_LABELS = ["All", "Not loaded", "RMSD>2", "RMSD<=2"] + [t for t in WATERFALL[2:]] + ["Pass"]
with open(OUT + "/waterfalls.tsv", "w", encoding="utf-8") as fh:
	fh.write("dataset\tpanel\treading\tequal\tdiff_positions\tprinted\tcomputed\n")
	for dataset in ["astex", "posebuster"]:
		for panel in PANELS:
			printed = [int(x) for x in PRINTED_WF[dataset][panel].split()]
			for case_list in (["L1", "L2"] if dataset == "posebuster" else ["L1"]):
				for empty in ["E1", "E2"]:
					sub = select(dataset, panel, "none", case_list)
					computed = waterfall(sub, empty)
					diffs = [WF_LABELS[i] for i in range(len(printed)) if printed[i] != computed[i]]
					fh.write("%s\t%s\t%s+%s\t%s\t%s\t%s\t%s\n" % (dataset, panel, case_list, empty,
						printed == computed, "|".join(diffs), " ".join(map(str, printed)), " ".join(map(str, computed))))

# Crystal claims, cofactor share, identity on Astex
with open(OUT + "/crystal.txt", "w", encoding="utf-8") as fh:
	for dataset, case_list in [("astex", "L1"), ("posebuster", "L1"), ("posebuster", "L2")]:
		sub = select(dataset, "crystal_structures", "none", case_list)
		fh.write("== %s %s n=%d\n" % (dataset, case_list, len(sub)))
		for name, cols in [
			("8a any of lengths/angles/clash", TESTS[6:9]), ("8a bond lengths", TESTS[6:7]),
			("8a bond angles", TESTS[7:8]), ("8a internal clash", TESTS[8:9]),
			("8b aromatic flatness", TESTS[9:10]), ("8b double bond flatness", TESTS[10:11]),
			("8c energy ratio", TESTS[11:12]), ("8d I1 protein distance", TESTS[12:13]),
			("8d I2 any distance", TESTS[12:15]), ("other: protein volume", TESTS[15:16]),
			("other: organic volume", TESTS[16:17]), ("other: inorganic volume", TESTS[17:18]),
		]:
			fail = [key(r) for r in sub if any(parse_bool(r[c]) is False for c in cols)]
			empty = [key(r) for r in sub if any(parse_bool(r[c]) is None for c in cols)]
			fh.write("%s: fail %d %s | empty %d\n" % (name, len(fail), " ".join(fail), len(empty)))
		cof = [parse_bool(r["has_cofactors"]) for r in sub]
		fh.write("has_cofactors True %d False %d empty %d -> %.2f%%\n" % (cof.count(True), cof.count(False),
			cof.count(None), 100.0 * cof.count(True) / len(sub)))
		ident = [identity(r) for r in sub]
		valid = [v for v in ident if v is not None]
		fh.write("identity: n=%d empty=%d min=%s max=%s scale=%s\n" % (len(valid), ident.count(None),
			min(valid) if valid else None, max(valid) if valid else None, IDENT_SCALE))
		if valid:
			for bins_name, edges in BINS.items():
				sizes = [sum(1 for v in valid if in_bin(v, edges, w)) for w in range(3)]
				fh.write("bins %s sizes %s\n" % (bins_name, sizes))
			for edge in (30.0, 90.0, 95.0, 100.0):
				fh.write("  values exactly at %s: %d\n" % (edge, sum(1 for v in valid if abs(v - edge) < 1e-9)))
			fh.write("  > 95: %d, >= 95: %d\n" % (sum(1 for v in valid if v > 95), sum(1 for v in valid if v >= 95)))

# Audit
with open(OUT + "/audit.txt", "w", encoding="utf-8") as fh:
	fh.write("rows %d, columns %d\n" % (len(rows), len(header)))
	fh.write("odd boolean tokens: %s\n" % dict(odd_tokens))
	dup = Counter((r["dataset"], r["method"], r["post-processing"], key(r)) for r in rows)
	fh.write("duplicate run/case keys: %d\n" % sum(1 for v in dup.values() if v > 1))
	bench_keys = set(key(r) for r in runs[("posebuster", "crystal_structures", "none")])
	fh.write("308 list size %d, found in CSV benchmark keys %d, missing: %s\n" % (len(ids308),
		len(ids308 & bench_keys), sorted(ids308 - bench_keys)))
	fh.write("same case set across runs: %s\n" % all(set(key(r) for r in v) == set(key(r) for r in
		runs[(k[0], "crystal_structures", "none")]) for k, v in runs.items()))
	fh.write("\nEmpty cells per run (L2 = all rows) and per run on the 308 subset; columns empty for whole run marked *\n")
	for (dataset, method, post), sub in sorted(runs.items()):
		for case_list in (["all", "308"] if dataset == "posebuster" else ["all"]):
			s = sub if case_list == "all" else [r for r in sub if key(r) in ids308]
			parts = []
			for col in header[5:]:
				e = sum(1 for r in s if not r[col].strip() or r[col].strip().lower() in ("nan", "na", "<na>"))
				if e:
					parts.append("%s%s=%d" % ("*" if e == len(s) else "", col, e))
			fh.write("%s|%s|%s|%s n=%d: %s\n" % (dataset, method, post, case_list, len(s), ", ".join(parts) or "none"))
	fh.write("\nValue tokens per column (all rows):\n")
	for col in header[5:26]:
		fh.write("%s: %s\n" % (col, dict(Counter(r[col].strip() for r in rows).most_common(6))))
	# has_cofactors / identity consistency across runs of the same case
	incons = 0
	per_case = defaultdict(set)
	for r in rows:
		per_case[(r["dataset"], key(r))].add((r["has_cofactors"], r["sequence_identity"]))
	incons = sum(1 for v in per_case.values() if len(v) > 1)
	fh.write("\ncases whose has_cofactors/sequence_identity differ between runs: %d\n" % incons)
	# rmsd vs rmsd_within_threshold consistency
	disagree = Counter()
	for r in rows:
		a = rmsd_ok(r, "R1")
		b = rmsd_ok(r, "R2")
		if a != b:
			disagree[(r["dataset"], r["method"], r["post-processing"], a, b)] += 1
	fh.write("rows where rmsd_within_threshold != (rmsd<=2): %s\n" % dict(disagree))
	notloaded_but_tests = Counter()
	for r in rows:
		if parse_bool(r[TESTS[0]]) is not True:
			filled = sum(1 for c in TESTS[1:] + ["rmsd_within_threshold"] if parse_bool(r[c]) is not None)
			notloaded_but_tests[(r["dataset"], r["method"], r["post-processing"], r[TESTS[0]], filled)] += 1
	fh.write("not-loaded rows (dataset, method, post, loaded token, #filled test cells): %s\n" % dict(notloaded_but_tests))

print("done")
