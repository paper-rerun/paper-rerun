# POST-HOC (not pre-registered): LCDM SN+Planck emcee chain, scan burn-in and the 600-step first run
# Usage: python -P posthoc_lcdm_snp.py <lcdm_SN+planck_emcee.txt>
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chainlib

Columns, Meta, Ranges, Data = chainlib.LoadChain(sys.argv[1])
Names = [Name.split("--")[-1] for Name in Columns]
Walkers = 27
ByStep = Data.reshape(-1, Walkers, Data.shape[1])
OmegaMIndex = Names.index("omega_m")
OmegaKIndex = Names.index("omega_k")
print("printed: Om 0.359 +0.014 -0.016 | Ok -0.010 +-0.005")
for Label, StepLimit in [("all 700 steps", 700), ("first run 600 steps", 600)]:
	for BurnSteps in [0, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550]:
		if BurnSteps >= StepLimit - 20:
			continue
		Kept = ByStep[BurnSteps:StepLimit]
		OmegaM = chainlib.Summarise(Kept[:, :, OmegaMIndex].ravel(), np.ones(Kept.shape[0] * Walkers), "E1")
		OmegaK = chainlib.Summarise(Kept[:, :, OmegaKIndex].ravel(), np.ones(Kept.shape[0] * Walkers), "E1")
		print("%-20s burn %3d steps: Om %.4f +%.4f -%.4f | Ok %+.4f +%.4f -%.4f" % (Label, BurnSteps, *OmegaM, *OmegaK))
# Running median per 50-step block, to show the drift
print("block medians (50 steps each): Om / Ok")
for Start in range(0, 700, 50):
	Block = ByStep[Start:Start + 50]
	print("  steps %3d-%3d  %.4f  %+.4f" % (Start, Start + 49, np.median(Block[:, :, OmegaMIndex]), np.median(Block[:, :, OmegaKIndex])))
