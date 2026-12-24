# C5: the paper prints sd 0.0083, the whole table gives 0.008369, which rounds to 0.0084.
# Does any of the shipped subsets give something that rounds to 0.0083?
import io
import pandas as pd
BASE = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv"
o = io.open(BASE + "/results/gini.txt", "w", encoding="utf-8", newline="\n")
def p(*a): o.write(" ".join(str(x) for x in a) + "\n"); print(*a)

d = pd.read_csv(BASE + "/repo/alpha_aggregated.tsv", sep="\t", low_memory=False)
r = pd.read_csv(BASE + "/repo/alpha-aggregated-rare.tsv", sep="\t", low_memory=False)
nod = d[~d.dataset.str.contains("_dada_")]

def row(label, s):
    p("  %-44s n=%-6d mean=%.6f (-> %.2f)  sd=%.9f (-> %.4f)"
      % (label, len(s), s.mean(), round(s.mean(), 2), s.std(), round(s.std(), 4)))

p("paper prints: mean 0.99, sd 0.0083")
p("")
row("whole aggregated table", d.gini_index)
row("aggregated without the _dada_ folders", nod.gini_index)
row("aggregated, faith present", nod[nod.faith_pd.notna()].gini_index)
row("rarefied table", r.gini_index)
row("rarefied, faith present", r[r.faith_pd.notna()].gini_index)
p("")
p("population sd (ddof=0) of the whole table: %.9f (-> %.4f)"
  % (d.gini_index.std(ddof=0), round(d.gini_index.std(ddof=0), 4)))
o.close()
