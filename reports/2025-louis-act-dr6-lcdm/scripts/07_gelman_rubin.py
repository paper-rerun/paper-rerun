"""Post hoc: the paper says R-1 < 0.01 for every run. getdist's R-1 (worst eigenvalue) at each burn-in"""
import glob
import io
import json

from getdist import loadMCSamples

ROOT = "E:/Ciencia/noturno/2025-louis-actdr6/"
CHAINS = ["actbase_lcdm_camb", "planck_lcdm_camb", "w-actbase_lcdm_camb", "p-actbase_lcdm_camb", "p-actbase-l-b_lcdm_camb", "p-actbase-l-b_lcdm_class"]
out = {}
for chain in CHAINS:
	root = glob.glob(ROOT + f"data/chains/x/{chain}/**/{chain}.1.txt", recursive=True)[0][:-len(".1.txt")]
	for burn in (0.0, 0.3, 0.5):
		samples = loadMCSamples(root, settings={"ignore_rows": burn})
		# The six sampled cosmological parameters are the first six columns in every one of these chains
		first_six = samples.paramNames.list()[:6]
		assert [n.lower() for n in first_six][0] in ("ombh2", "omega_b"), first_six
		out[f"{chain} burn {burn}"] = round(float(samples.getGelmanRubin(nparam=6)), 4)
io.open(ROOT + "gelman_rubin.json", "w", newline="\n").write(json.dumps(out, indent=1))
for k, v in out.items():
	print(f"{k:40} R-1 {v}")
