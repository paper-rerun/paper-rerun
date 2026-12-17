"""Score our run against the frozen claims. Written before the run finished

Decisions taken here, before any of our numbers were seen:
- module count leaves out grey, which WGCNA uses for genes left unassigned, not a module
- "correlated with age in 5xFAD": Pearson of the coral eigengene with age in months, 5xFAD samples only, two-sided
- "correlated with the hippocampus in both genotypes": Pearson of the white eigengene with a hippocampus 0/1 column,
  inside each genotype, two-sided, p < 0.05 in both
- GO: Enrichr, GO_Biological_Process_2021, the library and call PyWGCNA 1.2.4 uses; adjusted p < 0.05
- the two overlap claims are not tested: the 3xTg-AD modules exist only as a pickle in the repo, and loading
  a pickle runs code, so we don't
"""
import hashlib
import io
import json
import sys

import gseapy as gp
import pandas as pd
from scipy import stats

ROOT = "E:/Ciencia/noturno/2023-pywgcna/"
OUT = ROOT + "work/out/"
CLAIMS_SHA256 = "a503fc4a5ea79b8e033c7a2498bec82cb65fc27f7a448e41e31d20a45838a921"

claims_text = io.open(ROOT + "claims.json", encoding="utf-8").read()
if hashlib.sha256(claims_text.encode("utf-8")).hexdigest() != CLAIMS_SHA256:
	sys.exit("claims.json changed after it was frozen")
claims = {claim["id"]: claim for claim in json.loads(claims_text)}

genes = pd.read_csv(OUT + "modules.csv", index_col=0)
samples = pd.read_csv(OUT + "samples.csv", index_col=0)
eigengenes = pd.read_csv(OUT + "eigengenes.csv", index_col=0).loc[samples.index]
module_sizes = genes["moduleColors"].value_counts()
results = []


def record(claim_id, ours, verdict):
	results.append({"id": claim_id, "paper": claims[claim_id]["value"], "ours": ours, "verdict": verdict})


# Module count and sizes
modules_without_grey = [m for m in module_sizes.index if m != "grey"]
record("5x_modules", len(modules_without_grey), "reproduced" if len(modules_without_grey) == 17 else "not reproduced")
for claim_id, module_name in (("5x_coral_size", "coral"), ("5x_white_size", "white")):
	size = int(module_sizes.get(module_name, 0))
	record(claim_id, size, "reproduced" if size == claims[claim_id]["value"] else "not reproduced")

# Named genes inside coral
coral_names = set(genes.loc[genes["moduleColors"] == "coral", "gene_name"].dropna())
present = [g for g in claims["5x_coral_genes"]["value"] if g in coral_names]
record("5x_coral_genes", present, "reproduced" if len(present) == 3 else "not reproduced")

# Coral eigengene against age, 5xFAD only
age_months = samples["Age"].str.replace("mon", "").astype(int)
is_5xfad = samples["Genotype"] == "5xFADHEMI"
if "MEcoral" in eigengenes:
	r, p = stats.pearsonr(eigengenes.loc[is_5xfad, "MEcoral"], age_months[is_5xfad])
	record("5x_coral_age", {"r": round(r, 4), "p": float(p)}, "reproduced" if p < 0.05 else "not reproduced")
else:
	record("5x_coral_age", "no coral module", "not reproduced")

# White eigengene against hippocampus, inside each genotype
if "MEwhite" in eigengenes:
	per_genotype = {}
	for genotype in sorted(samples["Genotype"].unique()):
		inside = samples["Genotype"] == genotype
		is_hippocampus = (samples.loc[inside, "Tissue"] == "Hippocampus").astype(int)
		r, p = stats.pearsonr(eigengenes.loc[inside, "MEwhite"], is_hippocampus)
		per_genotype[genotype] = {"r": round(r, 4), "p": float(p)}
	both = all(v["p"] < 0.05 for v in per_genotype.values())
	record("5x_white_hippocampus", per_genotype, "reproduced" if both else "not reproduced")
else:
	record("5x_white_hippocampus", "no white module", "not reproduced")

# GO enrichment, same library and call as PyWGCNA 1.2.4
for claim_id, module_name, words in (("5x_coral_go", "coral", (("immune",), ("neutrophil",))),
		("5x_white_go", "white", (("cilium",),))):
	gene_list = sorted(set(genes.loc[genes["moduleColors"] == module_name, "gene_name"].dropna()))
	if not gene_list:
		record(claim_id, "no module", "not reproduced")
		continue
	enrichment = gp.enrichr(gene_list=gene_list, gene_sets=["GO_Biological_Process_2021"], organism="mouse",
		outdir=None, cutoff=1).results
	enrichment.to_csv(OUT + f"go_{module_name}.csv", index=False)
	significant = enrichment[enrichment["Adjusted P-value"] < 0.05]["Term"].str.lower()
	found = {w[0]: int(significant.str.contains(w[0]).sum()) for w in words}
	record(claim_id, {"significant_terms": int(len(significant)), "matching": found},
		"reproduced" if all(found.values()) else "not reproduced")

# The claims we said up front we can't test
for claim_id in ("3x_modules", "3x_darkgray_size", "3x_white_size", "runtime", "overlap_coral_darkgray", "overlap_white_white"):
	record(claim_id, None, "not tested")

io.open(ROOT + "recount.json", "w", encoding="utf-8", newline="\n").write(json.dumps(results, indent=1, ensure_ascii=False))
tested = [r for r in results if r["verdict"] != "not tested"]
print(sum(r["verdict"] == "reproduced" for r in tested), "of", len(tested), "tested claims reproduced")
for r in results:
	print(f"{r['id']:24} {r['verdict']:15} paper={r['paper']} ours={r['ours']}")
