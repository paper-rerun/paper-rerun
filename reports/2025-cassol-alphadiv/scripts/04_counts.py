# Where does the paper's 4,596 come from? The table has 5,217 rows.
import pandas as pd, io
REPO = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/repo"
d = pd.read_csv(REPO + "/alpha_aggregated.tsv", sep="\t", low_memory=False)
o = io.open("/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/results/counts.txt", "w",
            encoding="utf-8", newline="\n")
def p(*a): o.write(" ".join(str(x) for x in a) + "\n"); print(*a)
p("rows", len(d))
p("")
p("rows per folder:")
for k, v in d.folder.value_counts().sort_index().items():
    p("  %-30s %5d  datasets: %s" % (k, v, sorted(d[d.folder == k].dataset.unique())))
dada = d[d.dataset.str.contains("_dada_")]
p("")
p("rows in the four _dada_ datasets:", len(dada))
p("5217 minus those:", len(d) - len(dada))
nod = d[~d.dataset.str.contains("_dada_")]
p("folders without the dada ones:", nod.folder.nunique(), "datasets:", nod.dataset.nunique())
p("")
p("faith_pd null rows:", int(d.faith_pd.isna().sum()), "-> non-null", int(d.faith_pd.notna().sum()))
p("non-dada and faith non-null:", int(nod.faith_pd.notna().sum()))
o.close()
