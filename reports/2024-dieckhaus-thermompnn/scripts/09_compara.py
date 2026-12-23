# Compara as metricas medidas com as claims congeladas, pela regra do claims.json
import io, json, os, statistics as st
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
claims = json.load(io.open(os.path.join(BASE, "claims.json"), encoding="utf-8"))["claims"]
CONJ = {"C1": ("mega_test", "rmse"), "C2": ("mega_test", "pcc"), "C3": ("mega_test", "scc"),
        "C4": ("fireprot_HF", "rmse"), "C5": ("fireprot_HF", "pcc"), "C6": ("fireprot_HF", "scc"),
        "C7": ("ssym_dir", "rmse"), "C8": ("ssym_dir", "pcc"),
        "C9": ("ssym_inv", "rmse"), "C10": ("ssym_inv", "pcc")}
def carrega(tag):
    p = os.path.join(BASE, "out", "metricas_%s.json" % tag)
    return json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else None
tags = ["v1_seed1", "v1_seed2", "v1_seed3", "main"]
m = {t: carrega(t) for t in tags}
# O JSON guarda 0.6 e 1.3, entao repr() perde a casa que o artigo imprime (0.60, 1.30).
# As duas tabelas do artigo imprimem duas casas; C11 e contagem inteira.
CASAS = {"C%d" % i: 2 for i in range(1, 13)}
CASAS["C11"] = 0
def veredito(nosso, impresso, claim):
    d = CASAS[claim]
    r = round(nosso, d)
    passo = 10 ** -d
    dif = round(abs(r - impresso) / passo)
    return r, ("reproduz" if dif == 0 else "perto" if dif == 1 else "nao reproduz")
linhas = ["| claim | onde | metrica | artigo | v1 seed1 | seed2 | seed3 | media v1 | arred. | veredito (media) | por passada | main |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for c in ["C1","C2","C3","C4","C5","C6","C7","C8","C9","C10"]:
    conj, met = CONJ[c]
    vs = [m[t]["conjuntos"][conj][met] for t in tags[:3]]
    media = st.fmean(vs)
    r, v = veredito(media, claims[c]["valor"], c)
    por_seed = [veredito(x, claims[c]["valor"], c)[1] for x in vs]
    mn = m["main"]["conjuntos"][conj][met]
    linhas.append("| %s | %s | %s | %.2f | %.6f | %.6f | %.6f | %.6f | %s | %s | %s | %.6f |" % (
        c, conj, met.upper(), claims[c]["valor"], vs[0], vs[1], vs[2], media, r, v,
        "igual nas tres" if len(set(por_seed)) == 1 else " / ".join(por_seed), mn))
n11 = m["v1_seed1"]["conjuntos"]["ssym_dir"]["n"]
linhas.append("| C11 | ssym_dir | n mutacoes | 342 | %d | %d | %d | %d | %d | %s | igual nas tres | %d |" % (
    n11, n11, n11, n11, n11, "reproduz" if n11 == 342 else "nao reproduz", m["main"]["conjuntos"]["ssym_dir"]["n"]))
b = carrega("baseline_v1")
if b is None:
    linhas.append("| C12 | mega_test (ProteinMPNN) | RMSE | 1.30 | NAO MEDIDA | - | - | - | - | nao medida | - | - |")
else:
    r, v = veredito(b["rmse"], claims["C12"]["valor"], "C12")
    linhas.append("| C12 | mega_test (ProteinMPNN) | RMSE | 1.30 | %.6f | - | - | %.6f | %s | %s | passada unica | - |" % (b["rmse"], b["rmse"], r, v))
# controle de determinismo: duas passadas no main no mesmo conjunto
m2 = carrega("main_seed2")
if m2 is None:
    det = "Controle de determinismo do main: NAO MEDIDO."
else:
    a = m["main"]["conjuntos"]["ssym_dir"]; bb = m2["conjuntos"]["ssym_dir"]
    iguais = all(abs(a[k] - bb[k]) < 1e-9 for k in ("rmse", "pcc", "scc"))
    det = "Controle de determinismo do main em ssym_dir: rmse %.6f vs %.6f, pcc %.6f vs %.6f -> %s" % (
        a["rmse"], bb["rmse"], a["pcc"], bb["pcc"], "identicas" if iguais else "DIFERENTES")
# espalhamento entre as tres passadas da tag
esp = []
for c in ["C1","C2","C3","C4","C5","C6","C7","C8","C9","C10"]:
    conj, met = CONJ[c]
    vs = [m[t]["conjuntos"][conj][met] for t in tags[:3]]
    esp.append("%s %s %s: min %.6f max %.6f amplitude %.6f" % (c, conj, met, min(vs), max(vs), max(vs)-min(vs)))
txt = "\n".join(linhas) + "\n\n" + det + "\n\nEspalhamento das tres passadas em v1.0.0 (augment_eps=0,05):\n" + "\n".join(esp) + "\n"
io.open(os.path.join(BASE, "out", "comparacao.md"), "w", encoding="utf-8", newline="\n").write(txt)
print("escrito")
