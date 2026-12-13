# Recount every Table 2 cell (parameters and chi2) under the pre-registered readings
# Usage: python -P recount_table2.py <chains_dir> <main_arxiv.tex> <out_dir>
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chainlib

ChainsDir, TexPath, OutDir = sys.argv[1], sys.argv[2], sys.argv[3]
TexText = open(TexPath, encoding="utf-8").read()

Models = {
	"flcdm": {"macro": "flcdm", "params": [("omega_m", "m")]},
	"lcdm": {"macro": "lcdm", "params": [("omega_m", "m"), ("omega_k", "k")]},
	"fwcdm": {"macro": "fwcdm", "params": [("omega_m", "m"), ("w", "w")]},
	"fw0wacdm": {"macro": "fwa", "params": [("omega_m", "m"), ("w", "w"), ("wa", "wa")]},
}
Combos = [
	("SN", "SN", "_SN_emcee.txt", "_SN.txt"),
	("SN+Planck", "SNP", "_SN+planck_emcee.txt", "_SN+planck.txt"),
	("SN+BAO+3x2pt", "SNBpt", "_SN+eBOSS+3x2pt.txt", None),
	("SN+Planck+BAO+3x2pt", "SNPBpt", "_planck+SN+eBOSS+3x2pt.txt", None),
]
PrintedChi2 = {
	("flcdm", "SN"): 1649, ("lcdm", "SN"): 1648, ("fwcdm", "SN"): 1648, ("fw0wacdm", "SN"): 1641,
	("flcdm", "SN+Planck"): 2237, ("lcdm", "SN+Planck"): 2231, ("fwcdm", "SN+Planck"): 2234, ("fw0wacdm", "SN+Planck"): 2231,
	("flcdm", "SN+BAO+3x2pt"): 2194, ("lcdm", "SN+BAO+3x2pt"): 2194, ("fwcdm", "SN+BAO+3x2pt"): 2188, ("fw0wacdm", "SN+BAO+3x2pt"): 2191,
	("flcdm", "SN+Planck+BAO+3x2pt"): 2791, ("lcdm", "SN+Planck+BAO+3x2pt"): 2825, ("fwcdm", "SN+Planck+BAO+3x2pt"): 2785, ("fw0wacdm", "SN+Planck+BAO+3x2pt"): 2782,
}
BurnFractions = [0.0, 0.1, 0.2, 0.3, 0.5]
Estimators = ["E1", "E2", "E3"]
Rng = np.random.default_rng(20261213)

ChainCache = {}


def GetChain(RelativePath):
	if RelativePath not in ChainCache:
		Columns, Meta, Ranges, Data = chainlib.LoadChain(os.path.join(ChainsDir, RelativePath))
		ChainCache[RelativePath] = (Columns, Meta, Ranges, Data)
	return ChainCache[RelativePath]


def InfoNorm(RelativePath):
	InfoPath = os.path.join(ChainsDir, RelativePath.replace(".txt", "_info.txt"))
	if not os.path.exists(InfoPath):
		return 0.0, None
	TotalNorm = 0.0
	for Line in open(InfoPath):
		Parts = Line.split()
		if len(Parts) >= 2 and Parts[0].endswith("_norm"):
			TotalNorm += float(Parts[1])
	return TotalNorm, os.path.basename(InfoPath)


def Verdict(Mine, PrintedStrings, MonteCarloErrors):
	Worst = "EXACT"
	Order = ["EXACT", "MATCH", "NEAR", "MISMATCH"]
	for Index in range(3):
		if PrintedStrings[Index] is None:
			continue
		DecimalCount = chainlib.Decimals(PrintedStrings[Index])
		Unit = 10.0 ** (-DecimalCount)
		Printed = float(PrintedStrings[Index])
		Rounded = float("%.*f" % (DecimalCount, Mine[Index]))
		Difference = abs(Mine[Index] - Printed)
		if abs(Rounded - Printed) < 1e-12:
			Level = "EXACT"
		elif Difference <= Unit * 1.0000001:
			Level = "MATCH"
		elif Difference <= 2 * Unit * 1.0000001 or Difference <= Unit + 2 * MonteCarloErrors[Index]:
			Level = "NEAR"
		else:
			Level = "MISMATCH"
		if Order.index(Level) > Order.index(Worst):
			Worst = Level
	return Worst


def EmceeSteps(Data, Walkers):
	StepCount = Data.shape[0] // Walkers
	return Data[: StepCount * Walkers].reshape(StepCount, Walkers, Data.shape[1])


def MonteCarloSE(Values, Weights, IsEmcee, Walkers, StepCount):
	"""SE for (median, plus, minus) under E1"""
	Replicas = []
	if IsEmcee:
		ByStep = Values.reshape(StepCount, Walkers)
		for Group in np.array_split(np.arange(Walkers), 8):
			GroupValues = ByStep[:, Group].ravel()
			Replicas.append(chainlib.Summarise(GroupValues, np.ones_like(GroupValues), "E1"))
		Replicas = np.array(Replicas)
		return Replicas.std(axis=0, ddof=1) / np.sqrt(len(Replicas))
	for Repeat in range(200):
		Picked = Rng.integers(0, len(Values), len(Values))
		Replicas.append(chainlib.Summarise(Values[Picked], Weights[Picked], "E1"))
	return np.array(Replicas).std(axis=0, ddof=1)


Results = []
Chi2Results = []
for ModelName, ModelInfo in Models.items():
	for ComboName, ComboMacro, PrimarySuffix, AlternativeSuffix in Combos:
		Readings = [("M1", ModelName + "/" + ModelName + PrimarySuffix)]
		if AlternativeSuffix:
			Readings.append(("M2", ModelName + "/" + ModelName + AlternativeSuffix))
		for MapName, RelativePath in Readings:
			Columns, Meta, Ranges, Data = GetChain(RelativePath)
			IsEmcee = Meta.get("sampler", [""])[0] == "emcee"
			Walkers = int(Meta["walkers"][0]) if IsEmcee else None
			ColumnNames = [Name.split("--")[-1] for Name in Columns]
			# chi2 from max likelihood
			if "like" in ColumnNames:
				Likelihood = chainlib.Column(Columns, Data, "like")
			else:
				Likelihood = chainlib.Column(Columns, Data, "post") - chainlib.Column(Columns, Data, "prior")
			Norm, InfoName = InfoNorm(RelativePath)
			Chi2Min = -2.0 * (np.max(Likelihood) - Norm)
			Chi2Results.append({
				"model": ModelName, "combo": ComboName, "map": MapName, "file": RelativePath,
				"chi2_min": Chi2Min, "norm": Norm, "info": InfoName,
				"printed": PrintedChi2[(ModelName, ComboName)],
				"delta": Chi2Min - PrintedChi2[(ModelName, ComboName)],
			})
			Burns = BurnFractions if IsEmcee else [0.0]
			for ParamName, ParamMacro in ModelInfo["params"]:
				MacroName = ParamMacro + ModelInfo["macro"] + ComboMacro
				Printed = chainlib.ParseMacro(TexText, MacroName)
				AllValues = chainlib.Column(Columns, Data, ParamName)
				AllWeights = chainlib.Column(Columns, Data, "weight") if "weight" in ColumnNames else np.ones(len(AllValues))
				for BurnFraction in Burns:
					if IsEmcee:
						ByStep = EmceeSteps(Data, Walkers)
						StartStep = int(round(BurnFraction * ByStep.shape[0]))
						Kept = ByStep[StartStep:]
						ParamIndex = ColumnNames.index(ParamName)
						Values = Kept[:, :, ParamIndex].ravel()
						Weights = np.ones(len(Values))
						StepCount = Kept.shape[0]
					else:
						Values, Weights, StepCount = AllValues, AllWeights, None
					SE = MonteCarloSE(Values, Weights, IsEmcee, Walkers, StepCount) if BurnFraction in (0.0, 0.2) else np.zeros(3)
					for Estimator in Estimators:
						Mine = chainlib.Summarise(Values, Weights, Estimator)
						Results.append({
							"model": ModelName, "combo": ComboName, "param": ParamName, "macro": MacroName,
							"map": MapName, "file": RelativePath, "sampler": "emcee" if IsEmcee else "polychord",
							"burn": BurnFraction, "estimator": Estimator,
							"mine": [float(X) for X in Mine], "mc_se": [float(X) for X in SE],
							"printed": Printed["text"], "printed_strings": Printed["strings"],
							"verdict": Verdict(Mine, Printed["strings"], SE) if Estimator != "E3" or True else None,
						})
			print("done", ModelName, ComboName, MapName, RelativePath)
			sys.stdout.flush()

os.makedirs(OutDir, exist_ok=True)
json.dump({"cells": Results, "chi2": Chi2Results}, open(os.path.join(OutDir, "table2_results.json"), "w"), indent=1)

# Compact table of the answer of record (M1, B0, E1) plus E2 and the best burn-in
Lines = ["| model | combo | param | printed | mine M1 B0 E1 | MC SE (med) | verdict | E2 verdict | M2 E1 | M2 verdict |", "|---|---|---|---|---|---|---|---|---|---|"]


def Format(Mine, Strings):
	Decimals = [chainlib.Decimals(S) + 1 if S else 4 for S in Strings]
	return "%.*f +%.*f -%.*f" % (Decimals[0], Mine[0], Decimals[1], Mine[1], Decimals[2], Mine[2])


for Row in Results:
	if Row["map"] != "M1" or Row["burn"] != 0.0 or Row["estimator"] != "E1":
		continue
	E2Row = [R for R in Results if R["map"] == "M1" and R["burn"] == 0.0 and R["estimator"] == "E2" and R["macro"] == Row["macro"]][0]
	M2Rows = [R for R in Results if R["map"] == "M2" and R["estimator"] == "E1" and R["macro"] == Row["macro"]]
	M2Text = Format(M2Rows[0]["mine"], Row["printed_strings"]) if M2Rows else "-"
	M2Verdict = M2Rows[0]["verdict"] if M2Rows else "-"
	Lines.append("| %s | %s | %s | %s | %s | %.4f | %s | %s | %s | %s |" % (
		Row["model"], Row["combo"], Row["param"], Row["printed"], Format(Row["mine"], Row["printed_strings"]),
		Row["mc_se"][0], Row["verdict"], E2Row["verdict"], M2Text, M2Verdict))
Lines.append("")
Lines.append("| model | combo | map | file | chi2_min mine | printed | delta |")
Lines.append("|---|---|---|---|---|---|---|")
for Row in Chi2Results:
	Lines.append("| %s | %s | %s | %s | %.2f | %d | %+.2f |" % (Row["model"], Row["combo"], Row["map"], Row["file"], Row["chi2_min"], Row["printed"], Row["delta"]))
open(os.path.join(OutDir, "table2_summary.md"), "w").write("\n".join(Lines) + "\n")

# Burn-in sensitivity: count verdicts per (burn, estimator) over emcee cells of M1
Sensitivity = ["", "| burn | estimator | EXACT | MATCH | NEAR | MISMATCH (over M1 emcee cells) |", "|---|---|---|---|---|---|"]
for BurnFraction in BurnFractions:
	for Estimator in ["E1", "E2"]:
		Subset = [R for R in Results if R["map"] == "M1" and R["sampler"] == "emcee" and R["burn"] == BurnFraction and R["estimator"] == Estimator]
		Counts = [sum(1 for R in Subset if R["verdict"] == V) for V in ["EXACT", "MATCH", "NEAR", "MISMATCH"]]
		Sensitivity.append("| %.1f | %s | %d | %d | %d | %d |" % (BurnFraction, Estimator, *Counts))
open(os.path.join(OutDir, "table2_summary.md"), "a").write("\n".join(Sensitivity) + "\n")
print("\n".join(Lines))
print("\n".join(Sensitivity))
