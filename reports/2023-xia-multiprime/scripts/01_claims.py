"""Freeze what the multiPrime paper claims, before any recount.

Sources, each gated on its checksum: the PMC full text (abstract and section text) and the supporting
xlsx, which the PMC page only serves through a bot check, so Filipe downloaded it by hand.
Table values are read straight from the xlsx cells, nothing typed.

Disclosed up front: reading the supplement to choose the claims, we already saw that the abstract's
"sensitivity of 94% and a specificity of 89%" does not match Table S8 or the results text. That claim
is frozen like the others, but it was not checked blind
"""
import datetime
import hashlib
import html
import io
import json
import re
import sys
import zipfile

ROOT = "E:/Ciencia/noturno/2023-multiprime/"
SOURCES = {
	"data/paper/PMC10989836.xml": "fe5ed385897a0a75d2b675e61b6c1c631e36486effb97799975cd93035b8911e",
	"data/supp/IMT2-2-e143-s001.xlsx": "5a4b71088ff765368b9b7c6bdfaacf837d6aa7baaef0961999701f833d4ff889",
}

# Refuse to freeze against other copies of the sources
for path, expected_hash in SOURCES.items():
	actual_hash = hashlib.sha256(open(ROOT + path, "rb").read()).hexdigest()
	if actual_hash != expected_hash:
		sys.exit(f"{path} checksum changed: {actual_hash}")


def read_sheets(xlsx_path):
	# Plain zip and regex, so no spreadsheet library decides how cells are read
	workbook = zipfile.ZipFile(xlsx_path)
	shared = [html.unescape(re.sub(r"<[^>]+>", "", s)) for s in
		re.findall(r"<si>(.*?)</si>", workbook.read("xl/sharedStrings.xml").decode("utf-8"), re.S)]
	relations = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', workbook.read("xl/_rels/workbook.xml.rels").decode("utf-8")))
	sheets = {}
	for name, relation_id in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', workbook.read("xl/workbook.xml").decode("utf-8")):
		xml = workbook.read("xl/" + relations[relation_id].lstrip("/").replace("xl/", "")).decode("utf-8")
		rows = []
		for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
			cells = []
			for attributes, inner in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", row, re.S):
				value = re.search(r"<v>(.*?)</v>", inner or "")
				value = value.group(1) if value else ""
				if 't="s"' in attributes and value:
					value = shared[int(value)]
				cells.append(value.strip())
			rows.append(cells)
		sheets[name.strip()] = rows
	return sheets


sheets = read_sheets(ROOT + "data/supp/IMT2-2-e143-s001.xlsx")
claims = []

# Abstract and results text, quoted exactly
claims.append({"id": "abstract_sens_spec", "source": "abstract",
	"quote": "The subsequent sequencing outcomes from these primers indicated a sensitivity of 94% and a specificity of 89%.",
	"value": {"sensitivity": 0.94, "specificity": 0.89}, "rule": "equal to Table S8 counts after rounding to whole percent",
	"note": "seen not to match before freezing, see docstring"})
claims.append({"id": "text_sens_spec_acc", "source": "results, 80 clinical specimens",
	"quote": "The primer set yielded a sensitivity of 87%, a specificity of 94%, and an accuracy of 89% (Supporting Information: Table S8).",
	"value": {"sensitivity": 0.87, "specificity": 0.94, "accuracy": 0.89}, "rule": "equal to Table S8 counts after rounding to whole percent"})
claims.append({"id": "text_unidentified", "source": "results",
	"quote": "Among the 63 infected specimens, only Hantaan orthohantavirus and rabies lyssavirus remained unidentified, while all other viruses were correctly identified with an accuracy score exceeding 95% (Supporting Information: Table S9).",
	"value": {"unidentified": ["Hantaan orthohantavirus", "Rabies lyssavirus"], "min_accuracy_others": 0.95},
	"rule": "true positive = 0 only for those two rows of S9; accuracy above 0.95 for every other row"})

# Table S8: confusion counts and the three printed ratios
s8 = sheets["Table S8"]
printed_s8 = {row[0].lower(): float(row[1]) for row in s8 if row and row[0] in ("Accuracy", "Sensitivity", "Specificity")}
matrix = [row for row in s8 if row and row[0] in ("1", "0")]
claims.append({"id": "s8_ratios", "source": "Table S8", "value": printed_s8,
	"counts": {"rows_truth_cols_call": [[int(v) for v in r[1:3]] for r in matrix]},
	"rule": "each printed ratio equals the one computed from the counts, to 1e-9"})

# Table S9: per virus counts and printed ratios
s9 = sheets["Table S9"]
header = s9[1]
for row in s9[2:]:
	if len(row) < 8 or not row[1].isdigit():
		continue
	claims.append({"id": "s9_" + re.sub(r"[^a-z0-9]+", "_", row[0].lower()).strip("_"), "source": "Table S9",
		"value": {k.lower().replace(" ", "_"): float(v) for k, v in zip(header[5:8], row[5:8])},
		"counts": {k.lower().replace(" ", "_"): int(v) for k, v in zip(header[1:5], row[1:5])},
		"rule": "each printed ratio equals the one computed from the counts with the formulas under the table, to 1e-9"})

# Table S3: every "count (percent)" cell against the input size
for row in sheets["Table S3"]:
	for column, cell in enumerate(row[1:], start=1):
		match = re.match(r"^\s*(≧\s*)?(\d+)\s*\((\d+)%\)\s*$", cell)
		if match:
			claims.append({"id": f"s3_{len(claims)}", "source": "Table S3",
				"value": {"row": row[0], "column": sheets["Table S3"][1][column] + f" #{column}", "count": int(match.group(2)),
					"percent": int(match.group(3)), "at_least": bool(match.group(1))},
				"rule": "count / 43016 rounds to the printed percent (also reported against the 42975 unique)"})

# The one claim that needs the tool itself
claims.append({"id": "rotavirus_1000", "source": "results, Figure 1D",
	"quote": "The results showed that the multiPrime primer design module yielded higher-coverage primers with either one primer pair (98.7%) or two primer pairs (100%), while DegePrime required at least four primers to attain comparable coverage (97.8%).",
	"value": {"one_pair": 0.987, "two_pairs": 1.0, "degeprime_four_primers": 0.978},
	"rule": "coverage of the best pair and best two pairs on test_data/1000.fasta within 0.5 percentage points",
	"note": "procedure for this panel is not spelled out; the rerun follows the repo's own coverage scripts and says so"})

# The headline claim, which cannot be rerun
claims.append({"id": "headline_43016", "source": "results and Table S3",
	"quote": "The primer set designed by multiPrime achieved a coverage of over 96% and 95%, with different parameters, significantly higher than that achieved by the DegePrime modified version (78% and 69%, respectively)",
	"value": None, "rule": "not tested: the 43,016 sequences were taken from NCBI with no accession list or date"})

frozen_at = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec="seconds")
text = json.dumps(claims, indent=1, ensure_ascii=False)
io.open(ROOT + "claims.json", "w", encoding="utf-8", newline="\n").write(text)
claims_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
io.open(ROOT + "claims.sha256", "w", encoding="utf-8", newline="\n").write(claims_hash + "\n")
io.open(ROOT + "claims.frozen_at.txt", "w", encoding="utf-8", newline="\n").write(frozen_at + "\n")
counts = {}
for claim in claims:
	counts[claim["source"]] = counts.get(claim["source"], 0) + 1
print(len(claims), "claims frozen", claims_hash, frozen_at)
print(counts)
