# Three things the first pass stated without measuring: the notebook's metric list,
# the 19 names the paper gives, and how long the fit actually takes.
import io, json, re, time, ast
import pandas as pd
import plotly.express as px

BASE = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv"
o = io.open(BASE + "/results/checks.txt", "w", encoding="utf-8", newline="\n")
def p(*a): o.write(" ".join(str(x) for x in a) + "\n"); print(*a)

# the metric list as the notebook itself holds it, parsed out of the .ipynb
nb = json.load(io.open(BASE + "/repo/figuras.ipynb", encoding="utf-8"))
src = "".join(nb["cells"][1]["source"])
m = re.search(r"metrics = (\[[^\]]*\])", src, re.S)
nb_metrics = ast.literal_eval(m.group(1))
p("notebook cell 1 metrics list:", len(nb_metrics), "names")
p("  ", sorted(nb_metrics))

# the 19 the paper names, parsed out of the downloaded full text
txt = io.open(BASE + "/paper/texto.txt", encoding="utf-8").read()
seg = re.search(r"Richness: (.*?)The 19 selected", txt, re.S).group(1)
p("")
p("paper's category listing, verbatim:")
p("  Richness: " + seg.strip())

# which columns of the table carry the paper's 19
paper19 = ['chao1','ace','fisher_alpha','margalef','menhinick','observed_features','robbins',
           'berger_parker_d','dominance','simpson','enspie','gini_index','mcintosh_d','strong',
           'faith_pd','shannon_entropy','brillouin_d','heip_e','pielou_evenness']
d = pd.read_csv(BASE + "/repo/alpha_aggregated.tsv", sep="\t", low_memory=False)
p("")
p("paper's 19 mapped to columns:", len(paper19), "- all present:", all(c in d.columns for c in paper19))
p("missing from the notebook's list:", sorted(set(paper19) - set(nb_metrics)))
p("in the notebook's list but not the paper's 19:", sorted(set(nb_metrics) - set(paper19)))

# where 'dominance' does appear in the notebook
hits = []
for i, c in enumerate(nb["cells"]):
    s = "".join(c["source"])
    if "'dominance'" in s or '"dominance"' in s:
        hits.append(i)
p("")
p("notebook cells that name 'dominance':", hits)

# how long the fit really takes
t0 = time.time()
fig = px.scatter(d, x="observed_features", y="singles", color="dataset", trendline="ols")
r = px.get_trendline_results(fig)
p("")
p("38 OLS fits, wall clock: %.2f s" % (time.time() - t0))
o.close()
