# Monta paper/tabela_2_6_v2.json a partir da extracao pagina a pagina do 07.
# Precisa ser pagina a pagina: no documento inteiro o pdftotext -layout atrasa a coluna
# do HaploGrep2, 1 linha perto do AF381986 e 5 linhas perto do AY882400.
# Roda com: python -I scripts/08_tabela26_json.py
import io, json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINHA = re.compile(r"^(.*?)\s\s+([A-Z]{1,2}\d{5,6})(?:\.\d)?\s+(\S+)\s+(\S+)\s+\[")

linhas = io.open(os.path.join(BASE, "out", "tab26_paginas.txt"), encoding="utf-8", errors="strict")
tabela = {}
for l in linhas:
	m = LINHA.match(l.rstrip())
	if m:
		tabela[m.group(2)] = (m.group(3), m.group(4))

acessos = io.open(os.path.join(BASE, "inputs", "accessions_311.txt"), encoding="utf-8").read().split()
faltando = [a.split(".")[0] for a in acessos if a.split(".")[0] not in tabela]
print("linhas da tabela: %d | dos 311 faltando: %d" % (len(tabela), len(faltando)))
if faltando:
	print("  ", faltando[:20])
io.open(os.path.join(BASE, "paper", "tabela_2_6_v2.json"), "w", encoding="utf-8").write(
	json.dumps(tabela, indent=0, sort_keys=True, ensure_ascii=False)
)
