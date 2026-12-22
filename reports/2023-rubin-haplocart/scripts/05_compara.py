# Compara HaploCart com HaploGrep2 nas 311 e nas 23, pela regra congelada em claims.json.
# Roda com: python -I scripts/05_compara.py
import io, json, re, sys, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def le_haplocart(caminho):
	saida = {}
	for linha in io.open(caminho, encoding="utf-8", errors="replace"):
		if linha.startswith("#") or not linha.strip():
			continue
		campos = linha.rstrip("\n").split("\t")
		if len(campos) < 2:
			continue
		acesso = campos[0].split("_")[0].split(".")[0]
		saida[acesso] = campos[1].strip()
	return saida


def le_haplogrep(caminho):
	saida = {}
	for linha in io.open(caminho, encoding="utf-8", errors="replace"):
		campos = [c.strip('"') for c in linha.rstrip("\n").split("\t")]
		if not campos or campos[0] in ("SampleID", ""):
			continue
		acesso = campos[0].split(".")[0]
		saida[acesso] = campos[1].strip()
	return saida


def classifica(hc, hg):
	# Regra congelada em 22/12, antes de rodar qualquer coisa
	if hc == hg:
		return "perfeita"
	base_hc = base(hc)
	base_hg = base(hg)
	if base_hc == base_hg:
		return "rotulo"
	curto, longo = sorted([base_hc, base_hg], key=len)
	if longo.startswith(curto) and len(longo) - len(curto) <= 2 and fronteira(curto, longo):
		return "atribuicao"
	return "substancial"


def base(nome):
	# Tira o sufixo de mutacao (+NNNNN) e a anotacao de asterisco inteira (*, *5, *1a)
	return re.sub(r"\*.*$", "", re.split(r"\+", nome)[0]).replace("\u2019", "'")


def fronteira(curto, longo):
	# O nome do haplogrupo alterna letra e numero. Prefixo so vale na fronteira de um
	# desses blocos: L2a1a -> L2a1a2 acrescenta um bloco novo, H1 -> H100 mexe no bloco
	# que ja existia, e H100 nao e filho de H1 no Phylotree
	if not curto:
		return False
	return curto[-1].isdigit() != longo[len(curto)].isdigit()


def roda(nome, esperado):
	hc = le_haplocart(os.path.join(BASE, "out", nome + ".haplocart.tsv"))
	hg = le_haplogrep(os.path.join(BASE, "out", nome + ".haplogrep2.txt"))
	comuns = sorted(set(hc) & set(hg))
	print("%s: %d do HaploCart, %d do HaploGrep2, %d em comum" % (nome, len(hc), len(hg), len(comuns)))
	so_hc = sorted(set(hc) - set(hg))
	so_hg = sorted(set(hg) - set(hc))
	if so_hc:
		print("   so no HaploCart:", so_hc[:10])
	if so_hg:
		print("   so no HaploGrep2:", so_hg[:10])
	contagem = {"perfeita": 0, "rotulo": 0, "atribuicao": 0, "substancial": 0}
	detalhe = []
	for a in comuns:
		cls = classifica(hc[a], hg[a])
		contagem[cls] += 1
		if cls != "perfeita":
			detalhe.append((a, hc[a], hg[a], cls))
	print("   ", contagem)
	io.open(os.path.join(BASE, "out", nome + ".divergencias.tsv"), "w", encoding="utf-8").write(
		"acesso\thaplocart\thaplogrep2\tclasse\n" + "\n".join("\t".join(d) for d in detalhe) + "\n"
	)
	return contagem, detalhe


if __name__ == "__main__":
	claims = json.load(io.open(os.path.join(BASE, "claims.json"), encoding="utf-8"))
	r311 = roda("empirical_311", None)
	r23 = roda("tabelaA_25", None)
	json.dump(
		{"empirical_311": r311[0], "tabelaA_25": r23[0]},
		io.open(os.path.join(BASE, "out", "contagens.json"), "w"),
		indent=2,
	)
