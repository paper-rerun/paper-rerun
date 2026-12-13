# Other numbers in the paper that the chains allow: Omega_Lambda, q0, Q_H(0.2), ages, w^Planck, Table 3
# Usage: python -P derived.py <chains_1.3> <chains_478a874> <main_arxiv.tex> <out_json>
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chainlib

ChainsMain, ChainsOld, TexPath, OutJson = sys.argv[1:5]
TexText = open(TexPath, encoding="utf-8").read()
Out = {}


def Emcee(Path, BurnFraction=0.0):
	Columns, Meta, Ranges, Data = chainlib.LoadChain(Path)
	Walkers = int(Meta["walkers"][0])
	StepCount = Data.shape[0] // Walkers
	ByStep = Data[: StepCount * Walkers].reshape(StepCount, Walkers, Data.shape[1])
	Kept = ByStep[int(round(BurnFraction * StepCount)):].reshape(-1, Data.shape[1])
	Names = [Name.split("--")[-1] for Name in Columns]
	return {Name: Kept[:, Index] for Index, Name in enumerate(Names)}


def PolyChord(Path):
	Columns, Meta, Ranges, Data = chainlib.LoadChain(Path)
	Names = [Name.split("--")[-1] for Name in Columns]
	return {Name: Data[:, Index] for Index, Name in enumerate(Names)}


def Summary(Values, Weights=None):
	if Weights is None:
		Weights = np.ones(len(Values))
	return {
		"E1": [float(X) for X in chainlib.Summarise(Values, Weights, "E1")],
		"E3": [float(X) for X in chainlib.Summarise(Values, Weights, "E3")],
	}


def AgeH0T0(OmegaM, W0, Wa, OmegaR=0.0, GridSize=4000):
	"""H0 t0 for flat w0wa (+ optional radiation), integral over s with a = s^2"""
	S = np.linspace(0.0, 1.0, GridSize + 1)[1:]
	Ages = np.empty(len(OmegaM))
	ChunkSize = 2000
	for Start in range(0, len(OmegaM), ChunkSize):
		Om = OmegaM[Start:Start + ChunkSize, None]
		W = W0[Start:Start + ChunkSize, None]
		WA = Wa[Start:Start + ChunkSize, None]
		OR = OmegaR[Start:Start + ChunkSize, None] if np.ndim(OmegaR) else OmegaR
		A = S[None, :] ** 2
		OmegaDE = 1.0 - Om - OR
		DarkEnergy = OmegaDE * A ** (-3.0 * (1.0 + W + WA)) * np.exp(-3.0 * WA * (1.0 - A))
		E = np.sqrt(Om * A ** -3 + OR * A ** -4 + DarkEnergy)
		Integrand = 2.0 / (S[None, :] * E)
		# Trapezoid from s=0 (integrand -> 0) to 1
		Step = S[1] - S[0]
		Ages[Start:Start + ChunkSize] = Step * (np.sum(Integrand, axis=1) - 0.5 * Integrand[:, -1] + 0.5 * 0.0)
	return Ages


def AgeFlatLCDMAnalytic(OmegaM):
	OmegaL = 1.0 - OmegaM
	return 2.0 / (3.0 * np.sqrt(OmegaL)) * np.arcsinh(np.sqrt(OmegaL / OmegaM))


# 1. Omega_Lambda in LCDM, SN only
Chain = Emcee(os.path.join(ChainsMain, "lcdm/lcdm_SN_emcee.txt"))
OmegaL = 1.0 - Chain["omega_m"] - Chain["omega_k"]
SigmaM = chainlib.Summarise(Chain["omega_m"], np.ones(len(OmegaL)), "E3")[1]
SigmaK = chainlib.Summarise(Chain["omega_k"], np.ones(len(OmegaL)), "E3")[1]
Out["omega_lambda_lcdm_SN"] = {"printed_v4": "0.55+-0.10", "printed_v3": "0.55+-0.17", **Summary(OmegaL),
	"naive_quadrature_sigma": float(np.hypot(SigmaM, SigmaK)), "corr_m_k": float(np.corrcoef(Chain["omega_m"], Chain["omega_k"])[0, 1])}
for BurnFraction in [0.2, 0.3]:
	ChainB = Emcee(os.path.join(ChainsMain, "lcdm/lcdm_SN_emcee.txt"), BurnFraction)
	Out["omega_lambda_lcdm_SN"]["E1_burn%d" % int(BurnFraction * 100)] = [float(X) for X in chainlib.Summarise(1 - ChainB["omega_m"] - ChainB["omega_k"], np.ones(len(ChainB["omega_m"])), "E1")]

# 2. q0 = Om/2 - OL in LCDM SN only: probability q0 >= 0
Q0 = Chain["omega_m"] / 2.0 - OmegaL
Out["q0_lcdm_SN"] = {"printed": "P(q0>=0)=2e-7 (5.2 sigma)", "n_samples": int(len(Q0)), "n_q0_ge_0": int(np.sum(Q0 >= 0)),
	"fraction": float(np.mean(Q0 >= 0)), **Summary(Q0), "q0_max": float(Q0.max()),
	"gaussian_sigma_of_zero": float(-np.median(Q0) / chainlib.Summarise(Q0, np.ones(len(Q0)), "E1")[1])}
# Also the PolyChord LCDM SN chain (weights)
ChainP = PolyChord(os.path.join(ChainsMain, "lcdm/lcdm_SN.txt"))
Q0P = ChainP["omega_m"] / 2.0 - (1 - ChainP["omega_m"] - ChainP["omega_k"])
Out["q0_lcdm_SN"]["polychord_weight_frac_q0_ge_0"] = float(np.sum(ChainP["weight"][Q0P >= 0]) / np.sum(ChainP["weight"]))
Out["q0_lcdm_SN"]["polychord_n_q0_ge_0"] = int(np.sum(Q0P >= 0))

# 3. q0 in flat LCDM, SN only, candidate (a): 1.5 Om - 1
ChainF = Emcee(os.path.join(ChainsMain, "flcdm/flcdm_SN_emcee.txt"))
Out["q0_flat_lcdm_SN"] = {"printed": "-0.530^{+0.018}_{-0.017}", **Summary(1.5 * ChainF["omega_m"] - 1.0),
	"flat_frac_q0_ge_0": float(np.mean(1.5 * ChainF["omega_m"] - 1.0 >= 0))}

# 4. Q_H(z=0.2), flat wCDM, SN only
ChainW = Emcee(os.path.join(ChainsMain, "fwcdm/fwcdm_SN_emcee.txt"))
Z = 0.2
QH = 0.5 * (ChainW["omega_m"] * (1 + Z) ** 3 + (1 + 3 * ChainW["w"]) * (1 - ChainW["omega_m"]) * (1 + Z) ** (3 * (1 + ChainW["w"])))
Out["QH_z0.2_fwcdm_SN"] = {"printed": "-0.340+-0.032", **Summary(QH)}
ChainWB = Emcee(os.path.join(ChainsMain, "fwcdm/fwcdm_SN_emcee.txt"), 0.3)
QHB = 0.5 * (ChainWB["omega_m"] * (1 + Z) ** 3 + (1 + 3 * ChainWB["w"]) * (1 - ChainWB["omega_m"]) * (1 + Z) ** (3 * (1 + ChainWB["w"])))
Out["QH_z0.2_fwcdm_SN"]["E1_burn30"] = [float(X) for X in chainlib.Summarise(QHB, np.ones(len(QHB)), "E1")]

# 5. Ages
AgeFlat = AgeFlatLCDMAnalytic(ChainF["omega_m"])
ThinIndex = np.arange(0, len(ChainF["omega_m"]), 40)
NumericCheck = AgeH0T0(ChainF["omega_m"][ThinIndex], -np.ones(len(ThinIndex)), np.zeros(len(ThinIndex)))
OmegaRh2 = 4.18e-5 * (1 + 0.2271 * 3.046)
AgeFlatRad = AgeH0T0(ChainF["omega_m"][ThinIndex], -np.ones(len(ThinIndex)), np.zeros(len(ThinIndex)), OmegaR=OmegaRh2 / 0.7 ** 2)
Out["age_flcdm_SN"] = {"printed": "(0.921+-0.013) t_H", **Summary(AgeFlat),
	"numeric_vs_analytic_maxabs": float(np.max(np.abs(NumericCheck - AgeFlat[ThinIndex]))),
	"with_radiation_E1_thin40": [float(X) for X in chainlib.Summarise(AgeFlatRad, np.ones(len(AgeFlatRad)), "E1")]}
ChainA = Emcee(os.path.join(ChainsMain, "fw0wacdm/fw0wacdm_SN_emcee.txt"))
ThinA = np.arange(0, len(ChainA["omega_m"]), 8)
AgeW0Wa = AgeH0T0(ChainA["omega_m"][ThinA], ChainA["w"][ThinA], ChainA["wa"][ThinA])
Out["age_fw0wacdm_SN"] = {"printed": "(0.86+-0.02) t_H", "thin": 8, **Summary(AgeW0Wa), "nonfinite": int(np.sum(~np.isfinite(AgeW0Wa)))}
ChainPl = PolyChord(os.path.join(ChainsOld, "flcdm/flcdm_planck.txt"))
AgePl = AgeFlatLCDMAnalytic(ChainPl["omega_m"])
OmegaRPl = OmegaRh2 / ChainPl["h0"] ** 2
AgePlRad = AgeH0T0(ChainPl["omega_m"], -np.ones(len(AgePl)), np.zeros(len(AgePl)), OmegaR=OmegaRPl)
Out["age_flcdm_planck"] = {"printed": "(0.950+-0.007) t_H", **Summary(AgePl, ChainPl["weight"]),
	"with_radiation": Summary(AgePlRad, ChainPl["weight"])}
Out["omega_m_flcdm_planck_only"] = {"printed": "0.317+-0.008 (quoted from Planck 2018)", **Summary(ChainPl["omega_m"], ChainPl["weight"])}

# 6. w^Planck, flat wCDM, Planck alone
ChainWP = PolyChord(os.path.join(ChainsOld, "fwcdm/fwcdm_planck.txt"))
Out["w_planck_only"] = {"printed": "-1.51^{+0.27}_{-0.18}", **Summary(ChainWP["w"], ChainWP["weight"]),
	"w_min": float(ChainWP["w"].min()), "w_max": float(ChainWP["w"].max())}

# 7. Table 3
Table3 = {}
for Tag, FileTag in [("NOLOWZ", "nolowz"), ("NOHZ", "lessthan_z085")]:
	for Model, Prefix, Params in [("flcdm", "FLCDM", [("omega_m", "om")]), ("fwcdm", "wCDM", [("omega_m", "om"), ("w", "w")]),
		("fw0wacdm", "waCDM", [("omega_m", "om"), ("w", "w"), ("wa", "wa")])]:
		for BurnFraction in [0.0, 0.3]:
			ChainT = Emcee(os.path.join(ChainsOld, "%s/%s_SN_%s_emcee.txt" % (Model, Model, FileTag)), BurnFraction)
			ChainFull = Emcee(os.path.join(ChainsMain, "%s/%s_SN_emcee.txt" % (Model, Model)), BurnFraction)
			for Param, MacroParam in Params:
				MacroName = Prefix + MacroParam + Tag
				Printed = chainlib.ParseMacro(TexText, MacroName)
				Key = "%s_B%d" % (MacroName, int(BurnFraction * 100))
				SubsetSummary = Summary(ChainT[Param])
				FullSummary = Summary(ChainFull[Param])
				Table3[Key] = {"printed": Printed["text"] if Printed else None, **SubsetSummary,
					"delta_subset_minus_full_E1": SubsetSummary["E1"][0] - FullSummary["E1"][0],
					"delta_subset_minus_full_E3": SubsetSummary["E3"][0] - FullSummary["E3"][0]}
Out["table3"] = Table3
json.dump(Out, open(OutJson, "w"), indent=1)
print(json.dumps(Out, indent=1))
