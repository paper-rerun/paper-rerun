# Reproduces cells 18 and 19 of the authors' figuras.ipynb, which is what wrote corr_lin.tsv.
# The committed cell groups by 'folder'; the shipped table has 34 rows, so it also runs 'dataset'.
import io, json, sys
import pandas as pd
import plotly.express as px

REPO = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/repo"
out = io.open("/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/results/recount.json", "w",
              encoding="utf-8", newline="\n")
log = []

div = pd.read_csv(REPO + "/alpha_aggregated.tsv", sep="\t", low_memory=False)
res = {}
res["rows_in_table"] = int(len(div))
res["unique_sample_ids"] = int(div["sample-id"].nunique())
res["n_folders"] = int(div["folder"].nunique())
res["n_datasets"] = int(div["dataset"].nunique())
res["faith_non_null"] = int(div["faith_pd"].notna().sum())
res["gini_mean"] = float(div["gini_index"].mean())
res["gini_std"] = float(div["gini_index"].std())

rare = pd.read_csv(REPO + "/alpha-aggregated-rare.tsv", sep="\t", low_memory=False)
res["rare_rows"] = int(len(rare))
res["rare_unique_sample_ids"] = int(rare["sample-id"].nunique())

# the 19 metrics as the paper lists them; the notebook's `metrics` list has 18 (dominance is left out)
nb_metrics = ['ace','berger_parker_d','brillouin_d','chao1','enspie','fisher_alpha','gini_index','heip_e',
              'margalef','mcintosh_d','menhinick','faith_pd','observed_features','robbins',
              'pielou_evenness','shannon_entropy','simpson','strong']
res["notebook_metric_list_length"] = len(nb_metrics)
res["dominance_column_present"] = bool("dominance" in div.columns)

def fit(group_col):
    fig = px.scatter(div, x="observed_features", y="singles", color=group_col,
                     trendline_color_override="red", trendline="ols", height=600, width=800)
    r = px.get_trendline_results(fig)
    rows = []
    for i in range(len(r)):
        m = r.px_fit_results.iloc[i]
        rows.append({"trace_group": str(r.iloc[i][group_col]),
                     "r_squared": float(m.rsquared),
                     "pval1": float(m.pvalues[0]), "pval2": float(m.pvalues[1])})
    # the notebook labels the rows with .unique() order instead of the trace order
    uniq = list(div[group_col].unique())
    for i, row in enumerate(rows):
        row["label_the_notebook_would_give"] = str(uniq[i]) if i < len(uniq) else None
    return rows

res["by_folder"] = fit("folder")
res["by_dataset"] = fit("dataset")

# compare the dataset-level fit with the shipped table
# round_trip, or pandas' default converter lands 1 ULP off on six of the 34 values
shipped = pd.read_csv(REPO + "/corr_lin.tsv", sep="\t", index_col=0, float_precision="round_trip")
ours = {r["trace_group"]: r for r in res["by_dataset"]}
# the decimal strings exactly as the file holds them, no float conversion in the way
shipped_text = {}
for line in io.open(REPO + "/corr_lin.tsv", encoding="utf-8").read().splitlines()[1:]:
    f = line.split("\t")
    shipped_text[f[0]] = f[1]
cmp = []
for name, row in shipped.iterrows():
    o = ours.get(name)
    cmp.append({"group": name, "printed_r2": float(row["r_squared"]),
                "printed_r2_text": shipped_text.get(name),
                "our_r2_repr": (None if o is None else repr(o["r_squared"])),
                "our_r2": (None if o is None else o["r_squared"]),
                "printed_pval1": float(row["pval1"]), "printed_pval2": float(row["pval2"]),
                "our_pval1": (None if o is None else o["pval1"]),
                "our_pval2": (None if o is None else o["pval2"])})
res["comparison"] = cmp

r2s = pd.Series([c["our_r2"] for c in cmp if c["our_r2"] is not None])
res["our_r2_describe"] = {k: float(v) for k, v in r2s.describe().items()}

out.write(json.dumps(res, indent=2) + "\n")
out.close()
print("rows", res["rows_in_table"], "folders", res["n_folders"], "datasets", res["n_datasets"])
print("gini", res["gini_mean"], res["gini_std"])
