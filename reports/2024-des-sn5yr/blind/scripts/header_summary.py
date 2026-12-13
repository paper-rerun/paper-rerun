# Summarise cosmosis comment headers: sampler settings, output name, varied cosmology ranges, priors
# Reads comment lines only (lines starting with '#'), stops at the first data row
# Usage: python -I header_summary.py <file> [<file> ...]
import sys

KeysOfInterest = {
	"runtime": ["sampler", "resume"],
	"polychord": ["live_points", "num_repeats", "tolerance", "boost_posteriors", "fast_fraction"],
	"emcee": ["walkers", "samples", "nsteps", "start_points", "random_start"],
	"output": ["filename"],
	"pipeline": ["values", "priors", "modules"],
}
CosmoKeys = ["omega_m", "omega_k", "w", "wa", "w0", "h0", "omega_b", "tau"]

for FilePath in sys.argv[1:]:
	TopLevel = []
	Section = None
	Block = None
	Found = []
	Columns = ""
	with open(FilePath, "r", errors="replace") as Handle:
		for Line in Handle:
			if not Line.startswith("#"):
				break
			Text = Line.rstrip("\n")
			if Text.startswith("## "):
				Body = Text[3:].strip()
				if Body.startswith("START_OF_"):
					Block = Body[len("START_OF_"):]
					continue
				if Body.startswith("END_OF_"):
					Block = None
					continue
				if Body.startswith("[") and Body.endswith("]"):
					Section = Body[1:-1]
					continue
				if "=" in Body:
					Key, Value = [Part.strip() for Part in Body.split("=", 1)]
					if Block == "PARAMS_INI" and Section in KeysOfInterest and Key in KeysOfInterest[Section]:
						Found.append("%s.%s=%s" % (Section, Key, Value))
					if Block == "VALUES_INI" and Section == "cosmological_parameters" and Key in CosmoKeys:
						Found.append("values.%s=%s" % (Key, Value))
					if Block == "PRIORS_INI":
						Found.append("prior.%s.%s=%s" % (Section, Key, Value))
			elif Text.startswith("#") and not Text.startswith("##"):
				Body = Text[1:]
				if "\t" in Body or Body.startswith("cosmological_parameters"):
					Columns = Body
				elif "=" in Body and not Body.startswith("module_") and not Body.startswith("platform") and not Body.startswith("uuid") and "git_version" not in Body:
					TopLevel.append(Body)
	ShortColumns = [Name.split("--")[-1] for Name in Columns.split("\t")]
	print("=" * 10, FilePath)
	print("  columns(%d): %s" % (len(ShortColumns), " ".join(ShortColumns)))
	print("  meta:", " | ".join(TopLevel))
	print("  ini:", " | ".join(Found))
