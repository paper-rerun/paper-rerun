# File and convergence checks for every chain: row counts, layout, finiteness, prior bounds,
# acceptance, tau, drift, split R-hat, PolyChord end markers, _header twins
# Usage: python -P diagnostics.py <out_json> <chains_dir> [<chains_dir> ...]
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chainlib

OutJson = sys.argv[1]
ChainDirs = sys.argv[2:]
CosmoNames = ["omega_m", "omega_k", "w", "wa", "h0", "omega_b", "tau", "n_s", "a_s", "mnu"]

Report = []
for ChainsDir in ChainDirs:
	for FilePath in sorted(glob.glob(os.path.join(ChainsDir, "*", "*.txt")) + glob.glob(os.path.join(ChainsDir, "*.txt"))):
		if FilePath.endswith("_info.txt"):
			continue
		Columns, Meta, Ranges, Data = chainlib.LoadChain(FilePath)
		ColumnNames = [Name.split("--")[-1] for Name in Columns]
		Entry = {"file": os.path.relpath(FilePath, ChainsDir), "dir": ChainsDir, "rows": int(Data.shape[0]), "cols": int(Data.shape[1]),
			"n_columns_named": len(Columns), "sampler": Meta.get("sampler", ["?"])[0], "n_varied": int(Meta.get("n_varied", ["0"])[0])}
		Entry["nonfinite"] = int(np.sum(~np.isfinite(Data)))
		# Values outside header ranges
		OutOfRange = {}
		for FullName, (Low, High) in Ranges.items():
			if FullName in Columns:
				Values = Data[:, Columns.index(FullName)]
				Count = int(np.sum((Values < Low) | (Values > High)))
				if Count:
					OutOfRange[FullName] = Count
			Entry["header_range_" + FullName.split("--")[-1]] = [Low, High]
		Entry["out_of_header_range"] = OutOfRange
		if Entry["sampler"] == "emcee":
			Walkers = int(Meta["walkers"][0])
			Samples = int(Meta["samples"][0])
			Entry["walkers"] = Walkers
			Entry["header_samples"] = Samples
			Entry["expected_rows"] = Walkers * Samples
			Entry["rows_div_walkers"] = Data.shape[0] / Walkers
			Entry["walkers_ge_2x_nvaried"] = Walkers >= 2 * Entry["n_varied"]
			Entry["header_acceptance"] = [float(X) for X in Meta.get("mean_acceptance_fraction", [])]
			StepCount = Data.shape[0] // Walkers
			ByStep = Data[: StepCount * Walkers].reshape(StepCount, Walkers, Data.shape[1])
			FirstParam = Data[:, 0]
			# Layout check: exact repeats at lag W (same walker, next step) vs lag 1
			Entry["repeat_frac_lag1"] = float(np.mean(FirstParam[1:] == FirstParam[:-1]))
			Entry["repeat_frac_lagW"] = float(np.mean(FirstParam[Walkers:] == FirstParam[:-Walkers]))
			# Acceptance per walker: step where any varied column changed
			VariedIndices = [Index for Index, Name in enumerate(ColumnNames) if Name not in ("prior", "post", "like", "weight")]
			Changed = np.any(ByStep[1:, :, :][:, :, VariedIndices] != ByStep[:-1, :, :][:, :, VariedIndices], axis=2)
			PerWalker = Changed.mean(axis=0)
			Entry["acceptance_mean_measured"] = float(PerWalker.mean())
			Entry["acceptance_min_walker"] = float(PerWalker.min())
			Entry["acceptance_max_walker"] = float(PerWalker.max())
			Entry["stuck_walkers_lt_0.05"] = int(np.sum(PerWalker < 0.05))
			if len(Entry["header_acceptance"]) == 2:
				SplitStep = (Data.shape[0] - 0) // Walkers
				FirstRunSteps = Samples
				Entry["acceptance_first_run_measured"] = float(Changed[: FirstRunSteps - 1].mean())
				Entry["acceptance_second_run_measured"] = float(Changed[FirstRunSteps - 1:].mean())
			# Convergence per cosmological parameter
			Per = {}
			for Index, Name in enumerate(ColumnNames):
				if Name not in CosmoNames:
					continue
				Series = ByStep[:, :, Index]
				Tau = chainlib.IntegratedTime(Series)
				Std = Series.std()
				Half = StepCount // 2
				Drift = (np.median(Series[Half:]) - np.median(Series[:Half])) / Std
				# Also tau on second half only (tau estimate less affected by burn-in transient)
				TauSecondHalf = chainlib.IntegratedTime(Series[Half:])
				Per[Name] = {
					"tau": float(Tau), "steps_over_tau": float(StepCount / Tau), "total_over_tau": float(StepCount * Walkers / Tau),
					"tau_second_half": float(TauSecondHalf), "drift_halves_in_std": float(Drift),
					"split_rhat": float(chainlib.SplitRhat(Series)),
					"first10pct_median_minus_rest_in_std": float((np.median(Series[: StepCount // 10]) - np.median(Series[StepCount // 10:])) / Std),
				}
			Entry["params"] = Per
		else:
			Entry["header_nsample"] = [int(X) for X in Meta.get("nsample", [])]
			Entry["log_z"] = [float(X) for X in Meta.get("log_z", [])]
			Entry["log_z_error"] = [float(X) for X in Meta.get("log_z_error", [])]
			Entry["has_end_markers"] = bool(Meta.get("nsample"))
			for Key in ["live_points", "num_repeats", "tolerance"]:
				Entry[Key] = Meta.get(Key, [None])[0]
			if "weight" in ColumnNames:
				Weights = Data[:, ColumnNames.index("weight")]
				Entry["weight_sum"] = float(Weights.sum())
				Entry["n_eff_weights"] = float(Weights.sum() ** 2 / np.sum(Weights ** 2))
				Entry["weight_min"] = float(Weights.min())
				Entry["weight_max"] = float(Weights.max())
				Entry["zero_weight_rows"] = int(np.sum(Weights == 0))
		# _header twin: compare data rows
		TwinPath = FilePath + "_header"
		if os.path.exists(TwinPath):
			TwinColumns, TwinMeta, TwinRanges, TwinData = chainlib.LoadChain(TwinPath)
			Entry["header_twin_same_shape"] = TwinData.shape == Data.shape
			Entry["header_twin_identical_values"] = bool(TwinData.shape == Data.shape and np.array_equal(TwinData, Data))
		Report.append(Entry)
		print("checked", Entry["file"], Entry["rows"])
		sys.stdout.flush()

json.dump(Report, open(OutJson, "w"), indent=1)
