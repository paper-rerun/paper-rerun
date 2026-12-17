"""Post hoc, after 02_recount.py: do the misses move with burn-in, the error statistic, or the chain?

Nothing here changes the frozen verdicts. For each miss we print mean, std and half the 68% two-tail width
at burn-in 0, 0.3 and 0.5, and the spread of the mean between the four chains of the run
"""
import glob
import io
import json
import sys

import numpy as np
from getdist import loadMCSamples

ROOT = "E:/Ciencia/noturno/2025-louis-actdr6/"
sys.stdout.reconfigure(encoding="utf-8")
results = json.loads(io.open(ROOT + "recount.json", encoding="utf-8").read())
misses = [r for r in results if r["verdict"] == "not reproduced"]
chains = sorted(set(r["chain"] for r in misses))

out = {}
for chain in chains:
	root = glob.glob(ROOT + f"data/chains/x/{chain}/**/{chain}.1.txt", recursive=True)[0][:-len(".1.txt")]
	for burn in (0.0, 0.3, 0.5):
		samples = loadMCSamples(root, settings={"ignore_rows": burn})
		marge = samples.getMargeStats()
		for r in [m for m in misses if m["chain"] == chain]:
			p = marge.parWithName(r["column_in_chain"])
			f = 100.0 if r["param"] == "100*theta_MC" else 1.0
			scale = r["factor"]
			out.setdefault(r["id"], {"printed": f"{r['printed']} ± {r['printed_error']}"})[f"{chain} burn {burn}"] = (
				f"{p.mean * f * scale:.5g} std {p.err * f * scale:.3g} half68 {(p.limits[0].upper - p.limits[0].lower) / 2 * f * scale:.3g}")
		if burn == 0.3:
			# Spread of the mean between the separate chain files
			for r in [m for m in misses if m["chain"] == chain]:
				idx = samples.paramNames.numberOfName(r["column_in_chain"])
				f = 100.0 if r["param"] == "100*theta_MC" else 1.0
				per = []
				for single in samples.getSeparateChains():
					per.append(np.average(single.samples[:, idx], weights=single.weights) * f * r["factor"])
				out[r["id"]][f"{chain} per-chain means"] = " ".join(f"{v:.5g}" for v in per)

# The same runs with CLASS instead of CAMB, also on LAMBDA. Names differ, so map the ones both have
CLASS_NAME = {"ombh2": "omega_b", "omch2": "omega_cdm", "ns": "n_s", "H0": "H0", "sigma8": "sigma8", "YHe": "YHe",
	"omegam": "Omega_m", "omega_de": None, "rdrag": "rs_drag"}
for chain in ("p-actbase_lcdm_class", "p-actbase-l-b_lcdm_class"):
	root = glob.glob(ROOT + f"data/chains/x/{chain}/**/{chain}.1.txt", recursive=True)[0][:-len(".1.txt")]
	marge = loadMCSamples(root, settings={"ignore_rows": 0.3}).getMargeStats()
	for r in [m for m in misses if m["chain"] == chain.replace("_class", "_camb")]:
		name = CLASS_NAME.get(r["column_in_chain"])
		if name is None:
			continue
		p = marge.parWithName(name)
		out[r["id"]][f"{chain} burn 0.3"] = f"{p.mean * r['factor']:.5g} half68 {(p.limits[0].upper - p.limits[0].lower) / 2 * r['factor']:.3g}"

io.open(ROOT + "diagnose.json", "w", encoding="utf-8", newline="\n").write(json.dumps(out, indent=1, ensure_ascii=False))
for k, v in out.items():
	print(k)
	for a, b in v.items():
		print("   ", a, ":", b)
