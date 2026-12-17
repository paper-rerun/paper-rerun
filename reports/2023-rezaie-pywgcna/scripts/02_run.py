"""Run PyWGCNA 1.2.4 (commit f7d0254) on the 5xFAD data the paper deposited, as its Quick_Start does.

Defaults everywhere, like the notebook. Plots are off (save=False); module-trait numbers come from
the library's own analyseWGCNA. GO enrichment is called the way the library calls it, on the two modules the claims name
"""
import hashlib
import io
import json
import sys

import pandas as pd
import PyWGCNA

DATA = "E:/Ciencia/noturno/2023-pywgcna/work/repo/tutorials/5xFAD_paper/"
OUT = "E:/Ciencia/noturno/2023-pywgcna/work/out/"
EXPECTED = {
	"expressionList.csv": "293b03ee95ff14140e80167c2b76935690794f6f884826d4bdb1cc23a48f7918",
	"sampleInfo.csv": "7c53388cea0a8d422edb2359c1508422ecf358bfdc6ef8ee32c59a90e04934cd",
	"geneList": "e98eef5ff952055cbc0ff55b0762af3b0d3f94dd417818c4ef6ab2b516fe54f0",
}

# Refuse to run on anything other than the deposited files
for file_name, expected_hash in EXPECTED.items():
	actual_hash = hashlib.sha256(open(DATA + file_name, "rb").read()).hexdigest()
	if actual_hash != expected_hash:
		sys.exit(f"{file_name} checksum changed: {actual_hash}")

pyWGCNA_5xFAD = PyWGCNA.WGCNA(name="5xFAD", species="mus musculus", geneExpPath=DATA + "expressionList.csv",
	outputPath=OUT, save=False)
pyWGCNA_5xFAD.preprocess()
pyWGCNA_5xFAD.findModules()
pyWGCNA_5xFAD.updateSampleInfo(path=DATA + "sampleInfo.csv", sep=",")
# Through path=, so the library reads it with the Ensembl id as index. A plain DataFrame keeps a 0..n index,
# the join matches nothing and every gene name comes back empty, which is what our first run did
pyWGCNA_5xFAD.updateGeneInfo(path=DATA + "geneList", sep=" ")
pyWGCNA_5xFAD.analyseWGCNA(show=False)

# Module membership, one row per gene
genes = pyWGCNA_5xFAD.datExpr.var[["moduleColors"]].copy()
genes["gene_name"] = pyWGCNA_5xFAD.datExpr.var.get("gene_name")
genes.to_csv(OUT + "modules.csv")
pyWGCNA_5xFAD.moduleTraitCor.to_csv(OUT + "module_trait_cor.csv")
pyWGCNA_5xFAD.moduleTraitPvalue.to_csv(OUT + "module_trait_p.csv")
pyWGCNA_5xFAD.datExpr.obs.to_csv(OUT + "samples.csv")
pyWGCNA_5xFAD.MEs.to_csv(OUT + "eigengenes.csv")

summary = {
	"n_samples": int(pyWGCNA_5xFAD.datExpr.shape[0]),
	"n_genes": int(pyWGCNA_5xFAD.datExpr.shape[1]),
	"power": int(pyWGCNA_5xFAD.power),
	"module_sizes": genes["moduleColors"].value_counts().to_dict(),
}
io.open(OUT + "summary.json", "w", encoding="utf-8").write(json.dumps(summary, indent=1))
print("modules:", len(summary["module_sizes"]), "power:", summary["power"], "genes:", summary["n_genes"], "samples:", summary["n_samples"])
