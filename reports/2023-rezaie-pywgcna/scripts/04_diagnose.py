"""Post hoc, after the recount. Doesn't touch claims.json or recount.json

The white GO claim failed: 4 significant terms, none about cilia. The module itself matches (435 genes), and the
Enrichr report the authors left in tutorials/figures/GO/white has the ECM terms with the same overlaps as ours,
but cilium movement at 11/52 where we get 4/52. The 7 missing genes are all in our white module under older symbols
(Dnaic2 for DNAI2, Ccdc114 for ODAD1, etc). The deposited geneList is older than the BioMart names the notebook
fetches live. This checks whether naming the same Ensembl ids with current symbols brings the claim back
"""
import csv
import io
import json

import gseapy as gp
import PyWGCNA

OUT = "E:/Ciencia/noturno/2023-pywgcna/work/out/"
genes = list(csv.DictReader(io.open(OUT + "modules.csv", encoding="utf-8")))

# Current symbols for every Ensembl id, the way Quick_Start gets them
current = PyWGCNA.getGeneList(dataset="mmusculus_gene_ensembl", attributes=["ensembl_gene_id", "external_gene_name"],
	maps=["gene_id", "gene_name"])
current_name_by_id = current["gene_name"].dropna().to_dict()
current.to_csv(OUT + "biomart_current.csv")

report = {"biomart_ids": len(current_name_by_id)}
for module_name in ("white", "coral"):
	old_name_by_id = {g[""]: g["gene_name"] for g in genes if g["moduleColors"] == module_name}
	ids = list(old_name_by_id)
	renamed = [i for i in ids if current_name_by_id.get(i, old_name_by_id[i]) != old_name_by_id[i]]
	# An id BioMart no longer knows keeps the deposited symbol
	gene_list = sorted(set(current_name_by_id.get(i, old_name_by_id[i]) for i in ids))
	enrichment = gp.enrichr(gene_list=gene_list, gene_sets=["GO_Biological_Process_2021"], organism="mouse", outdir=None, cutoff=1).results
	enrichment.to_csv(OUT + f"go_{module_name}_current_names.csv", index=False)
	significant = enrichment[enrichment["Adjusted P-value"] < 0.05]
	cilium = significant[significant["Term"].str.lower().str.contains("cili")]
	report[module_name] = {
		"genes": len(ids), "symbols_changed": len(renamed), "significant_terms": int(len(significant)),
		"cilium_terms_significant": cilium[["Term", "Overlap", "Adjusted P-value"]].values.tolist()[:6],
		"top5": significant[["Term", "Overlap", "Adjusted P-value"]].values.tolist()[:5],
	}

io.open(OUT + "diagnose.json", "w", encoding="utf-8", newline="\n").write(json.dumps(report, indent=1, ensure_ascii=False, default=str))
print(json.dumps(report, indent=1, ensure_ascii=False, default=str))
