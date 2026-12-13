# Shared helpers: load cosmosis chains, weighted quantiles, emcee diagnostics
# Imported by the recount scripts. numpy only
import re

import numpy as np

LowerLevel = 0.5 - 0.6827 / 2.0
UpperLevel = 0.5 + 0.6827 / 2.0


def ReadHeader(FilePath):
	"""Return column names, top-level meta dict, values-ini ranges, from comment lines only"""
	Columns = None
	Meta = {}
	ValueRanges = {}
	Block = None
	Section = None
	with open(FilePath, "r", errors="replace") as Handle:
		for LineNumber, Line in enumerate(Handle):
			Text = Line.rstrip("\n")
			# Column line can be with or without '#'
			if LineNumber == 0:
				Candidate = Text.lstrip("#")
				if "--" in Candidate or "\t" in Candidate:
					Columns = [Name.strip() for Name in Candidate.split("\t") if Name.strip()]
					continue
			if not Text.startswith("#"):
				continue
			if Text.startswith("## "):
				Body = Text[3:].strip()
				if Body.startswith("START_OF_"):
					Block = Body[len("START_OF_"):]
				elif Body.startswith("END_OF_"):
					Block = None
				elif Body.startswith("[") and Body.endswith("]"):
					Section = Body[1:-1]
				elif "=" in Body and Block == "VALUES_INI":
					Key, Value = [Part.strip() for Part in Body.split("=", 1)]
					Numbers = Value.split()
					if len(Numbers) == 3:
						ValueRanges["%s--%s" % (Section, Key)] = (float(Numbers[0]), float(Numbers[2]))
			elif "=" in Text:
				Key, Value = Text[1:].split("=", 1)
				Meta.setdefault(Key.strip(), []).append(Value.strip())
	return Columns, Meta, ValueRanges


def LoadChain(FilePath):
	Columns, Meta, ValueRanges = ReadHeader(FilePath)
	Data = np.loadtxt(FilePath, comments="#", skiprows=0 if open(FilePath).read(1) == "#" else 1)
	if Data.ndim == 1:
		Data = Data[:, None]
	return Columns, Meta, ValueRanges, Data


def Column(Columns, Data, ShortName):
	"""Find a column by its short name (after '--'), exact match"""
	Matches = [Index for Index, Name in enumerate(Columns) if Name.split("--")[-1] == ShortName]
	if len(Matches) != 1:
		raise KeyError("%s matches %d columns" % (ShortName, len(Matches)))
	return Data[:, Matches[0]]


def WeightedQuantiles(Values, Weights, Levels):
	"""E1: weighted empirical CDF with midpoint rule, linear interpolation"""
	Order = np.argsort(Values)
	SortedValues = Values[Order]
	SortedWeights = Weights[Order]
	CumulativeWeights = (np.cumsum(SortedWeights) - 0.5 * SortedWeights) / np.sum(SortedWeights)
	return np.interp(Levels, CumulativeWeights, SortedValues)


def GaussianSmooth(Histogram, SigmaBins):
	HalfWidth = int(4 * SigmaBins + 0.5)
	Offsets = np.arange(-HalfWidth, HalfWidth + 1)
	Kernel = np.exp(-0.5 * (Offsets / SigmaBins) ** 2)
	Kernel /= Kernel.sum()
	# Reflect padding like scipy mode='reflect'
	Padded = np.concatenate([Histogram[:HalfWidth][::-1], Histogram, Histogram[-HalfWidth:][::-1]])
	return np.convolve(Padded, Kernel, mode="valid")


def SmoothedHistogramQuantiles(Values, Weights, Levels):
	"""E2: ChainConsumer-like smoothed histogram CDF (approximation, see PREREG)"""
	EffectiveCount = np.sum(Weights) ** 2 / np.sum(Weights ** 2)
	BinCount = int(np.clip(int(EffectiveCount / 50), 20, 2000))
	Histogram, Edges = np.histogram(Values, bins=BinCount, weights=Weights)
	Smoothed = GaussianSmooth(Histogram.astype(float), 3.0)
	Cumulative = np.concatenate([[0.0], np.cumsum(Smoothed)])
	Cumulative /= Cumulative[-1]
	return np.interp(Levels, Cumulative, Edges)


def Summarise(Values, Weights, Estimator):
	"""Return (median, plus, minus)"""
	if Estimator == "E1":
		Low, Mid, High = WeightedQuantiles(Values, Weights, [LowerLevel, 0.5, UpperLevel])
	elif Estimator == "E2":
		Low, Mid, High = SmoothedHistogramQuantiles(Values, Weights, [LowerLevel, 0.5, UpperLevel])
	elif Estimator == "E3":
		Mean = np.average(Values, weights=Weights)
		Std = np.sqrt(np.average((Values - Mean) ** 2, weights=Weights))
		return Mean, Std, Std
	else:
		raise ValueError(Estimator)
	return Mid, High - Mid, Mid - Low


def AutocorrelationFunction(Series):
	Length = len(Series)
	FftLength = 1
	while FftLength < 2 * Length:
		FftLength *= 2
	Centered = Series - np.mean(Series)
	Transform = np.fft.fft(Centered, n=FftLength)
	Acf = np.fft.ifft(Transform * np.conjugate(Transform))[:Length].real
	if Acf[0] == 0:
		return np.zeros(Length)
	return Acf / Acf[0]


def IntegratedTime(StepsByWalkers, WindowConstant=5.0):
	"""emcee-style tau: mean ACF over walkers, Sokal automatic window"""
	StepCount, WalkerCount = StepsByWalkers.shape
	MeanAcf = np.zeros(StepCount)
	for WalkerIndex in range(WalkerCount):
		MeanAcf += AutocorrelationFunction(StepsByWalkers[:, WalkerIndex])
	MeanAcf /= WalkerCount
	Taus = 2.0 * np.cumsum(MeanAcf) - 1.0
	WindowMask = np.arange(len(Taus)) < WindowConstant * Taus
	Window = np.argmin(WindowMask) if np.any(~WindowMask) else len(Taus) - 1
	return Taus[Window]


def SplitRhat(StepsByWalkers):
	StepCount = StepsByWalkers.shape[0] // 2 * 2
	Half = StepCount // 2
	Chains = np.concatenate([StepsByWalkers[:Half], StepsByWalkers[Half:StepCount]], axis=1)
	ChainMeans = Chains.mean(axis=0)
	WithinVariance = Chains.var(axis=0, ddof=1).mean()
	BetweenVariance = Half * ChainMeans.var(ddof=1)
	PooledVariance = (Half - 1) / Half * WithinVariance + BetweenVariance / Half
	return np.sqrt(PooledVariance / WithinVariance)


def ParseMacro(TexText, MacroName):
	"""Parse a $...$ macro body. Returns dict with value/plus/minus floats and their printed strings, or None"""
	Match = re.search(r"\\def\\" + MacroName + r"\{\$(.*?)\$\}", TexText)
	if not Match:
		return None
	Body = Match.group(1).replace("{-}", "-").replace(" ", "")
	Patterns = [
		(r"([-+]?[\d.]+)\\pm([\d.]+)", "sym"),
		(r"([-+]?[\d.]+)\^\{\+([\d.]+)\}_\{-([\d.]+)\}", "asym"),
		(r"([-+]?[\d.]+)", "plain"),
	]
	for Pattern, Kind in Patterns:
		Found = re.fullmatch(Pattern, Body)
		if not Found:
			continue
		Groups = list(Found.groups())
		if Kind == "sym":
			Groups = [Groups[0], Groups[1], Groups[1]]
		if Kind == "plain":
			Groups = [Groups[0], None, None]
		return {"text": Body, "strings": Groups, "values": [float(G) if G is not None else None for G in Groups]}
	return None


def Decimals(NumberText):
	return len(NumberText.split(".")[1]) if "." in NumberText else 0
