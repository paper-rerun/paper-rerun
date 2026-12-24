# Candidate filters that could turn the table into the paper's 4,596 samples.
import pandas as pd, io
REPO = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/repo"
d = pd.read_csv(REPO + "/alpha_aggregated.tsv", sep="\t", low_memory=False)
r = pd.read_csv(REPO + "/alpha-aggregated-rare.tsv", sep="\t", low_memory=False)
o = io.open("/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/results/hunt4596.txt", "w",
            encoding="utf-8", newline="\n")
def p(*a): o.write(" ".join(str(x) for x in a) + "\n"); print(*a)

nod = d[~d.dataset.str.contains("_dada_")]
p("aggregated rows                      ", len(d))
p("  minus the two _dada_ folders       ", len(nod))
p("  minus dada, faith_pd not null      ", int(nod.faith_pd.notna().sum()))
p("  minus dada, dedup on folder+sample ", len(nod.drop_duplicates(["folder", "sample-id"])))
p("  minus dada, dedup on dataset+sample", len(nod.drop_duplicates(["dataset", "sample-id"])))
metrics19 = ['ace','berger_parker_d','brillouin_d','chao1','dominance','enspie','fisher_alpha','gini_index',
             'heip_e','margalef','mcintosh_d','menhinick','faith_pd','observed_features','robbins',
             'pielou_evenness','shannon_entropy','simpson','strong']
p("  minus dada, all 19 metrics present ", int(nod[metrics19].notna().all(axis=1).sum()))
p("")
rnod = r[~r.dataset.str.contains("_dada_")] if "dataset" in r.columns else r
p("rarefied rows                        ", len(r))
p("  minus the _dada_ datasets          ", len(rnod))
p("  rarefied, faith_pd not null        ", int(rnod.faith_pd.notna().sum()) if "faith_pd" in rnod.columns else "n/a")
# filters the first pass missed, which land closer than the ones above
rd = rnod.drop_duplicates(["folder", "sample-id"]) if "folder" in rnod.columns else rnod
p("  rarefied, dedup on folder + sample-id", len(rd))
p("  rarefied, faith present, then dedup   ",
  len(rnod[rnod.faith_pd.notna()].drop_duplicates(["folder", "sample-id"])) if "folder" in rnod.columns else "n/a")
p("  rarefied, all 19 metrics present      ", int(rnod[metrics19].notna().all(axis=1).sum()))
p("  minus dada, faith present, then dedup ",
  len(nod[nod.faith_pd.notna()].drop_duplicates(["folder", "sample-id"])))
both = pd.merge(nod[nod.faith_pd.notna()][["folder","sample-id"]].drop_duplicates(),
                rnod[rnod.faith_pd.notna()][["folder","sample-id"]].drop_duplicates(),
                on=["folder","sample-id"])
p("  in both tables, faith present         ", len(both))
p("")
p("rows per folder in the rarefied table:")
if "folder" in r.columns:
    for k, v in r.folder.value_counts().sort_index().items():
        p("  %-30s %5d" % (k, v))
p("")
p("samples in both tables (folder+sample-id):",
  len(pd.merge(nod[["folder","sample-id"]].drop_duplicates(),
               rnod[["folder","sample-id"]].drop_duplicates(), on=["folder","sample-id"])))
o.close()
