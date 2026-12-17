"""Post hoc: 02_recount.py with burn-in 0.5 instead of the frozen 0.3. Verdicts here are diagnostic only

Frozen rule (01_claims.py): getdist, burn-in 0.3 (the release states none, burn_in is 0 in the yaml),
mean and half the 68% two-tail width, each within 1 unit of the last printed digit.

Parameters that are not a column of the chain (Omega_b, Omega_c, omegamh2, S8,
age, eta_b, and Omega_m, Omega_Lambda, r_drag for Planck) are not tested here. Rebuilding them needs assumptions we did not freeze
"""
import glob
import hashlib
import io
import json
import sys

from getdist import loadMCSamples

ROOT = "E:/Ciencia/noturno/2025-louis-actdr6/"
CLAIMS_SHA256 = "4fd0262667eaf697d2a8875ffaa2f1ed5052f6831761b27cbc6fe9ba258354e3"
BURN_IN = 0.5

claims_text = io.open(ROOT + "claims.json", encoding="utf-8").read()
if hashlib.sha256(claims_text.encode("utf-8")).hexdigest() != CLAIMS_SHA256:
	sys.exit("claims.json changed after it was frozen")
claims = json.loads(claims_text)

# Table parameter -> chain column, and the factor that turns the chain value into the claim's unit
CHAIN_COLUMN = {"100*theta_MC": ("cosmomc_theta", 100.0), "omegabh2": ("ombh2", 1.0), "omegach2": ("omch2", 1.0),
	"ns": ("ns", 1.0), "H0": ("H0", 1.0), "sigma8": ("sigma8", 1.0), "100*theta_star": ("thetastar", 1.0),
	"YHe": ("YHe", 1.0), "z_star": ("zstar", 1.0), "r_star": ("rstar", 1.0), "z_drag": ("zdrag", 1.0),
	"r_drag": ("rdrag", 1.0), "Omega_m": ("omegam", 1.0), "Omega_Lambda": ("omega_de", 1.0)}

stats_of_chain = {}
for chain in sorted(set(c["chain"] for c in claims)):
	root = glob.glob(ROOT + f"data/chains/x/{chain}/**/{chain}.1.txt", recursive=True)[0][:-len(".1.txt")]
	samples = loadMCSamples(root, settings={"ignore_rows": BURN_IN})
	stats_of_chain[chain] = (samples, samples.getMargeStats(), samples.paramNames.list())

results = []
for c in claims:
	samples, marge, names = stats_of_chain[c["chain"]]
	if c["param"] not in CHAIN_COLUMN or CHAIN_COLUMN[c["param"]][0] not in names:
		results.append({**c, "verdict": "not tested", "why": "not a column of the chain"})
		continue
	column, factor = CHAIN_COLUMN[c["param"]]
	p = marge.parWithName(column)
	limit = p.limits[0]
	mean = p.mean * factor
	half_width = (limit.upper - limit.lower) / 2 * factor
	ok = abs(mean - c["value"]) <= c["tolerance"] * 1.0000001 and abs(half_width - c["error"]) <= c["tolerance"] * 1.0000001
	results.append({**c, "column_in_chain": column, "ours_mean": mean, "ours_error": half_width,
		"verdict": "reproduced" if ok else "not reproduced"})

io.open(ROOT + "recount_burn05.json", "w", encoding="utf-8", newline="\n").write(json.dumps(results, indent=1))
tested = [r for r in results if r["verdict"] != "not tested"]
print(sum(r["verdict"] == "reproduced" for r in tested), "of", len(tested), "tested reproduced;", len(results) - len(tested), "not tested")
for chain, (samples, marge, names) in stats_of_chain.items():
	print(chain, "samples after burn-in", samples.numrows, "weight", round(samples.norm, 1))
for r in tested:
	if r["verdict"] != "reproduced":
		print(f"  {r['id']:26} printed {r['printed']} ± {r['printed_error']}  ours {r['ours_mean'] * r['factor']:.6g} ± {r['ours_error'] * r['factor']:.4g}")
