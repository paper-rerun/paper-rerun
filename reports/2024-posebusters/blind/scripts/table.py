"""Merge claims.tsv (pre-registered primary reading) and posthoc.txt section 2 (D2 + empties ignored) into a
markdown table. Usage: python -I table.py <outdir>"""
import sys

OUT = sys.argv[1]
NAME = {"gold": "Gold", "vina": "Vina", "deepdock": "DeepDock", "unimol": "Uni-Mol", "diffdock": "DiffDock",
	"equibind": "EquiBind", "tankbind": "TankBind"}
PANEL_MAP = {
	"Fig1 Astex RMSD": ("Fig1 Astex", "RMSD"), "Fig1 Astex RMSD&PB": ("Fig1 Astex", "PB"),
	"Fig1 Bench RMSD": ("Fig1 Bench (=Fig5 none)", "RMSD"), "Fig1 Bench RMSD&PB": ("Fig1 Bench (=Fig5 none)", "PB"),
	"Fig5 none RMSD": ("Fig1 Bench (=Fig5 none)", "RMSD"), "Fig5 none RMSD&PB": ("Fig1 Bench (=Fig5 none)", "PB"),
	"Fig5 EM RMSD": ("Fig5 EM", "RMSD"), "Fig5 EM RMSD&PB": ("Fig5 EM", "PB"),
	"FigS4 no-cof RMSD": ("FigS4 no-cof", "RMSD"), "FigS4 no-cof RMSD&PB": ("FigS4 no-cof", "PB"),
	"FigS4 has-cof RMSD": ("FigS4 has-cof", "RMSD"), "FigS4 has-cof RMSD&PB": ("FigS4 has-cof", "PB"),
}
for b in ("[0,30]", "(30,95]", "(95,100]"):
	PANEL_MAP["Fig4 %s RMSD" % b] = ("Fig4 %s" % b, "RMSD")
	PANEL_MAP["Fig4 %s RMSD&PB" % b] = ("Fig4 %s" % b, "PB")

alt = {}
section = False
for line in open(OUT + "/posthoc.txt", encoding="utf-8"):
	if line.startswith("== 2."):
		section = True
		continue
	if line.startswith("== 3."):
		break
	parts = line.rstrip("\n").split("\t")
	if section and len(parts) == 7:
		alt[(parts[0], parts[1], parts[2])] = (parts[4], parts[5], parts[6])

rows = [l.rstrip("\n").split("\t") for l in open(OUT + "/claims.tsv", encoding="utf-8")][1:]
with open(OUT + "/claims_table.md", "w", encoding="utf-8") as fh:
	fh.write("| Panel | Method | Printed | Primary k/n | Primary % | Verdict | D2+ignore k/n | % | Verdict |\n")
	fh.write("|---|---|---|---|---|---|---|---|---|\n")
	for panel, method, printed, k, n, pct, verdict, _ in rows:
		a = alt.get((PANEL_MAP[panel][0], method, PANEL_MAP[panel][1]),("-", "-", "unlabelled" if printed == "None" else "-"))
		fh.write("| %s | %s | %s | %s/%s | %s | %s | %s | %s | %s |\n" % (panel, NAME[method],
			"(none)" if printed == "None" else printed, k, n, pct, verdict, a[0], a[1], a[2]))
print("done")
