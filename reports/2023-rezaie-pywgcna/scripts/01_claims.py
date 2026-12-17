"""Freeze what the PyWGCNA paper claims, before any of our own numbers exist.

Source: the PMC full text (PMC10359619), section 3. Gated on its checksum so the
claims can't drift from the text they were read from
"""
import datetime
import hashlib
import io
import json
import sys

PAPER_XML = "E:/Ciencia/noturno/2023-pywgcna/data/paper/PMC10359619.xml"
PAPER_SHA256 = "c56252bd5742c5483f212e3f360882f6c70eb12164d8aaea35839e022126eaa2"
OUT = "E:/Ciencia/noturno/2023-pywgcna/"

# Refuse to freeze against a different copy of the paper
paper_hash = hashlib.sha256(open(PAPER_XML, "rb").read()).hexdigest()
if paper_hash != PAPER_SHA256:
	sys.exit(f"paper checksum changed: {paper_hash}")

# Every claim names the sentence it came from. "recountable" says whether the public
# data lets us test it: the 3xTg-AD counts need the AD Knowledge Portal, which asks for a login
claims = [
	{"id": "5x_modules", "value": 17, "rule": "exact",
		"quote": "PyWGCNA recovered 17 gene co-expression modules that are associated with age, genotype, tissue, and sex.",
		"note": "Read as 17 modules in total. If our run gives more modules than 17, the diagnosis checks how many associate with a trait", "recountable": True},
	{"id": "5x_coral_size", "value": 1335, "rule": "exact",
		"quote": "The 5xFAD coral module contains 1335 genes", "recountable": True},
	{"id": "5x_white_size", "value": 435, "rule": "exact",
		"quote": "the 5xFAD white module (435 genes)", "recountable": True},
	{"id": "5x_coral_genes", "value": ["Cst7", "Tyrobp", "Trem2"], "rule": "all present in coral",
		"quote": "This module includes well-known microglial activation genes such as Cst7, Tyrobp, and Trem2.", "recountable": True},
	{"id": "5x_coral_age", "value": "p < 0.05", "rule": "coral eigengene correlates with age within 5xFAD at p < 0.05",
		"quote": "The coral module is strongly correlated with age progression in the 5xFAD genotype (P-value < 0.05)", "recountable": True},
	{"id": "5x_white_hippocampus", "value": "significant", "rule": "white eigengene correlates with tissue = hippocampus at p < 0.05, in both genotypes",
		"quote": "the white module is significantly correlated with the hippocampus in both genotypes", "recountable": True},
	{"id": "5x_coral_go", "value": "immune response, neutrophil activation", "rule": "both themes among the significant GO Biological Process terms (adjusted p < 0.05)",
		"quote": "significantly enriched for GO terms related to immune response and neutrophil activation", "recountable": True},
	{"id": "5x_white_go", "value": "cilium movement, organization, assembly", "rule": "cilium terms among the significant GO Biological Process terms (adjusted p < 0.05)",
		"quote": "enriched in GO terms such as cilium movement, organization, and assembly", "recountable": True},
	{"id": "3x_modules", "value": 17, "rule": "exact",
		"quote": "This analysis yielded 17 modules that are correlated with age or genotype.", "recountable": False},
	{"id": "3x_darkgray_size", "value": 380, "rule": "exact",
		"quote": "The dark gray module (380 genes)", "recountable": False},
	{"id": "3x_white_size", "value": 434, "rule": "exact",
		"quote": "The 3xTg-AD white module (434 genes)", "recountable": False},
	{"id": "overlap_coral_darkgray", "value": "significant", "rule": "Fisher exact p < 0.05",
		"quote": "the 5xFAD coral module and the 3xTg-AD dark gray module significantly overlap one another",
		"note": "Testable only half-way: our 5xFAD modules against the 3xTg-AD modules the authors saved in tutorials/comparison_5xFAD_3xTgAD.p", "recountable": "partial"},
	{"id": "overlap_white_white", "value": "significant", "rule": "Fisher exact p < 0.05",
		"quote": "This module significantly overlaps with the 5xFAD white module",
		"note": "Same as above", "recountable": "partial"},
	{"id": "runtime", "value": "2x faster above 16 000 genes", "rule": "not tested",
		"quote": "PyWGCNA was twice as fast on larger datasets",
		"note": "Needs 32 cores, 300 GB and the ENCODE subsets; out of reach here", "recountable": False},
]

frozen_at = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="seconds")
text = json.dumps(claims, indent=1, ensure_ascii=False)
io.open(OUT + "claims.json", "w", encoding="utf-8", newline="\n").write(text)
claims_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
io.open(OUT + "claims.sha256", "w", encoding="utf-8", newline="\n").write(claims_hash + "\n")
io.open(OUT + "claims.frozen_at.txt", "w", encoding="utf-8", newline="\n").write(frozen_at + "\n")
print(len(claims), "claims frozen", claims_hash, frozen_at)
