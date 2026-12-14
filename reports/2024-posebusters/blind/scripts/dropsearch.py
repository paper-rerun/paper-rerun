"""Exploratory (post-hoc): drop one or two Benchmark cases from every method and count how many printed labels of
Fig 1 Bench, Fig 4, Fig S4 and Fig 5 (none + EM) then match. Reading: D2 (failed loads dropped), empty cells of
loaded rows ignored. Usage: python -I dropsearch.py <results.csv> <ids308.txt> <out.txt>"""
import csv
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, getcontext
from itertools import combinations

getcontext().prec = 40
CSV_PATH, IDS_PATH, OUT = sys.argv[1:4]
rows = list(csv.DictReader(open(CSV_PATH, newline="", encoding="utf-8")))
ids = set(l.strip().upper() for l in open(IDS_PATH, encoding="utf-8") if l.strip())
key = lambda r: (r["pdb_id"] + "_" + r["ccd_id"]).upper()
TESTS = [c for c in rows[0].keys()][7:25]
METHODS = ["gold", "vina", "deepdock", "unimol", "diffdock", "equibind", "tankbind"]

# Per case, per (method, post): status None (not loaded) / 0 / 1 (RMSD) / 2 (RMSD & PB)
status = {}
strata = {}
for r in rows:
	if r["dataset"] != "posebuster" or key(r) not in ids:
		continue
	k = key(r)
	ident = float(r["sequence_identity"]) * 100
	strata[k] = (0 if ident <= 30 else (1 if ident <= 95 else 2), r["has_cofactors"] == "True")
	if r["method"] == "crystal_structures":
		continue
	if r[TESTS[0]] != "True":
		s = None
	elif r["rmsd_within_threshold"] != "True":
		s = 0
	elif any(r[t] == "False" for t in TESTS):
		s = 1
	else:
		s = 2
	status[(k, r["method"], r["post-processing"])] = s

L = lambda s: s.split()
PANELS = [
	("none", None, L("58 60 20 22 38 2.0 16"), L("55 58 5.2 2.0 12 - 3.3")),
	("energy minimization", None, L("56 56 21 29 40 5.4 22"), L("49 49 14 18 35 4.7 13")),
	("none", ("bin", 0), L("53 56 13 21 15 0.0 1.8"), L("49 54 1.8 0.0 0.92 - -")),
	("none", ("bin", 1), L("64 57 21 21 45 1.3 13"), L("58 53 7.9 3.9 11 - 1.3")),
	("none", ("bin", 2), L("60 65 25 23 54 4.1 30"), L("58 65 6.6 2.5 24 - 7.4")),
	("none", ("cof", False), L("58 55 20 26 46 2.5 20"), L("56 54 7.5 2.5 17 - 5.0")),
	("none", ("cof", True), L("59 65 19 18 29 1.4 12"), L("53 63 2.7 1.4 7.5 - 1.4")),
]


def ok(k, n, label):
	d = len(label.split(".")[1]) if "." in label else 0
	v = Decimal(100 * k) / Decimal(n)
	q = Decimal(1).scaleb(-d)
	return str(v.quantize(q, ROUND_HALF_UP)) == label or str(v.quantize(q, ROUND_HALF_EVEN)) == label


def score(dropped):
	hits = 0
	total = 0
	for post, stratum, rmsd_labels, pb_labels in PANELS:
		cases = [c for c in strata if c not in dropped and (stratum is None or
			(stratum[0] == "bin" and strata[c][0] == stratum[1]) or (stratum[0] == "cof" and strata[c][1] == stratum[1]))]
		for i, m in enumerate(METHODS):
			st = [status[(c, m, post)] for c in cases]
			st = [s for s in st if s is not None]
			n = len(st)
			for label, threshold in ((rmsd_labels[i], 1), (pb_labels[i], 2)):
				if label == "-":
					continue
				total += 1
				hits += ok(sum(1 for s in st if s >= threshold), n, label)
	return hits, total


base = score(set())
out = open(OUT, "w", encoding="utf-8")
out.write("no case dropped: %d/%d labels match\n" % base)
singles = sorted(((score({c})[0], c) for c in strata), reverse=True)
out.write("single drops, best 10: %s\n" % singles[:10])
out.write("distribution of single-drop scores: %s\n" % sorted(Counter(s for s, _ in singles).items()))
pair_scores = Counter()
best = []
for a, b in combinations(sorted(strata), 2):
	s = score({a, b})[0]
	pair_scores[s] += 1
	best.append((s, a, b))
best.sort(reverse=True)
out.write("pair drops: distribution %s\n" % sorted(pair_scores.items()))
out.write("best 15 pairs: %s\n" % best[:15])
out.close()
print("done")
