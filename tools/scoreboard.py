"""Builds the data behind the public scoreboard from this repository.

Reads the results table and the Open Tables list in README.md, the status tables in FOLLOWUP.md,
the date of each report, and the package checks of drift_watch.py, and writes one JSON file per
table to scoreboard/. Re-run it after each new report, each answer from authors, or each week.

Usage: python -I scoreboard.py
No dependencies. The package checks need access to pypi.org.
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOLS = Path(__file__).parent
ROOT = TOOLS.parent
OUT = ROOT / "scoreboard"
sys.path.insert(0, str(TOOLS))
import drift_watch  # noqa: E402

# Broad area of each field as the README names it
AREAS = {
	"protein structure": "Biology", "cell biology": "Biology", "genomics": "Biology",
	"protein engineering": "Biology", "protein fitness": "Biology", "protein design": "Biology", "cell imaging": "Biology",
	"plant genomics": "Biology", "gene design": "Biology",
	"drug design": "Biology",
	"cosmology": "Physics", "particle physics": "Physics",
	"materials / chemistry": "Materials and chemistry", "materials": "Materials and chemistry",
	"machine learning": "Computing", "chemistry": "Materials and chemistry",
	"molecular simulation": "Materials and chemistry",
	"weather and climate": "Earth sciences", "gravitational waves": "Physics",
	"neuroscience": "Neuroscience", "glaciers": "Earth sciences",
	"microbiome": "Biology",
}

# The main thing each rerun found, in one category, read from the report
MAIN_ISSUE = {
	"2025-cassol-alphadiv": "No filter over the shipped tables gives the 4,596 samples the paper and its captions print",
	"2022-probst-drfp": "Methods hyperparameters differ from the code, and the code's are what produce the table",
	"2024-dieckhaus-thermompnn": "Table 2 baseline needs a conversion the repository does not ship",
	"2023-rubin-haplocart": "Seven rows of the published per-sample table carry the wrong calls, confirmed by the author",
	"2025-louis-act-dr6-lcdm": "The P-ACT-LB chain on LAMBDA needs burn-in 0.5 to give the abstract's H0, and the release does not say so",
	"2023-xia-multiprime": "Abstract swaps sensitivity and specificity, and the main input set has no accessions",
	"2023-rezaie-pywgcna": "Deposited gene list has older symbols, which hides the cilium enrichment",
	"2025-matbench": "Two newest table rows are not in the cited deposit",
	"2025-igcc": "Rate files have no unit, and the rate uses a recipe the paper states elsewhere",
	"2024-posebusters": "Two tests missing from every minimised run in the deposit",
	"2024-des-sn5yr": "A deposited chain behind one row has not converged",
	"2025-glambie": "Error level not stated in the data documentation",
	"2023-reardon-ppta-dr3": "Numbers differ, cause unknown",
	"2023-afzal-nanograv15-newphysics": "Corrupt block in a deposited chain, and four dropped minus signs",
	"2024-gohil-osl-dynamics": "Group labels swapped in the figure script",
	"2025-kovacs-maceoff": "Released test set differs from the paper counts",
	"2023-agazie-nanograv15": "Reference data offline or deleted",
	"2024-desi-bao-vi": "Code differs from the Methods",
	"2023-krapp-pesto": "Test lists or evaluation commands not published",
	"2023-yuksel-selformer": "Released checkpoints differ from the paper",
	"2024-rasp-weatherbench2": "Code differs from the Methods",
	"2023-abbott-gwtc3-population": "Settings behind one result not published",
	"2023-huang-compleasm": "Reference data re-released",
	"2022-takamoto-pdebench": "Released checkpoints differ from the paper",
	"2026-gilchrist-foldmason": "Reference data offline or deleted",
	"2024-dimitrov-liana-slidetags": "Code differs from the Methods",
	"2022-brout-pantheonplus": "Settings behind one result not published",
	"2022-qu-particle-transformer": "New dependency release breaks results",
	"2023-li-miniprot": "Test lists or evaluation commands not published",
	"2025-ko-matgl": "Numbers differ, cause unknown",
	"2023-notin-proteingym": "Code differs from the Methods",
	"2025-dauparas-ligandmpnn": "Code differs from the Methods",
	"2024-madhavacheril-act-dr6": "New dependency release breaks the code",
	"2023-deng-chgnet": "Test split not published",
	"2025-stringer-cellpose3": "Test sets behind two of the figures not found",
	"2025-zhai-plantcad": "More compute than one home GPU",
	"2025-fallahpour-codontransformer": "Source Data table corrupt on deposit",
	"2025-lefebvre-nellie": "Scoring code penalises the baselines",
	"2023-sicho-drugex": "Table column is not the quantity described",
	"2022-abbott-desy3": "Interval definition in the paper is not the one printed",
}


def table_rows(text, header_start):
	"""Rows of the markdown table whose header line starts with header_start."""
	lines = text.splitlines()
	start = next(i for i, line in enumerate(lines) if line.startswith(header_start))
	rows = []
	for line in lines[start + 2:]:
		if not line.startswith("|"):
			break
		rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
	return rows


def plain(markdown):
	"""Markdown cell -> plain text."""
	return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", markdown).replace("**", "").replace("`", "")


def papers(readme):
	out = []
	for paper, field, verdict, found in table_rows(readme, "| Paper | Field |"):
		match = re.match(r"\[([^\]]+)\]\(reports/([^/]+)/REPORT\.md\),\s*(.+?)\s+(\d{4})(?:\s|$)", paper)
		name, folder, venue, year = match.groups()
		report = (ROOT / "reports" / folder / "REPORT.md").read_text(encoding="utf-8")
		date = re.search(r"^- Date:\s*(\d{4}-\d{2}-\d{2})", report, re.M)
		out.append({
			"paper": name,
			"report": folder,
			"report_url": f"https://github.com/paper-rerun/paper-rerun/blob/main/reports/{folder}/REPORT.md",
			"venue": venue,
			"year": int(year),
			"field": field,
			"area": AREAS.get(field, "Other"),
			"verdict": verdict,
			"main_issue": MAIN_ISSUE.get(folder, ""),
			"finding": plain(found),
			"rerun_date": date.group(1) if date else "",
		})
	return out


def datasets(readme):
	out = []
	section = readme.split("## Open Tables datasets", 1)[1].split("\n## ", 1)[0]
	group = ""
	for line in section.splitlines():
		if line.endswith(":") and not line.startswith("-"):
			group = "Crop trials" if line.startswith("Crop") else "Other fields"
		match = re.match(r"- \[([^\]]+)\]\((https://github\.com/paper-rerun/[^)]+)\): ([\d,]+) ", line)
		if match:
			out.append({"dataset": match.group(1), "url": match.group(2), "group": group,
				"records": int(match.group(3).replace(",", ""))})
	return out


def FollowupStatus(status):
	# A bold word leads the cell once the authors acted ("**fixed**: ... [#6](...)"); a bare link means only posted
	bold = re.match(r"\*\*([^*]+)\*\*", status)
	if bold:
		return bold.group(1)
	if status.startswith("[") or "github.com" in status:
		return "posted"
	return status


def followup(text):
	out = []
	for kind, header in (("Pull request", "| Paper | Repository | Change |"), ("Issue", "| Paper | Repository | What we ask |")):
		for paper, repo, ask, status in table_rows(text, header):
			out.append({"kind": kind, "paper": plain(paper), "repository": plain(repo), "ask": plain(ask),
				"status": FollowupStatus(status)})
	return out


def drift():
	config = json.loads(drift_watch.CONFIG_FILE.read_text(encoding="utf-8"))
	out = []
	for entry in config["packages"]:
		try:
			status, today = drift_watch.check_package(entry)
		except Exception as error:
			status, today = "error", f"check failed: {error}"
		out.append({"report": entry["report"], "package": entry["package"], "finding": entry["finding"],
			"today": today, "status": status})
	return out


def main():
	OUT.mkdir(exist_ok=True)
	readme = (ROOT / "README.md").read_text(encoding="utf-8")
	tables = {
		"papers": papers(readme),
		"datasets": datasets(readme),
		"followup": followup((ROOT / "FOLLOWUP.md").read_text(encoding="utf-8")),
		"drift": drift(),
	}
	for name, rows in tables.items():
		(OUT / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
		print(f"{name}: {len(rows)} rows")
	stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
	(OUT / "built.json").write_text(json.dumps([{"built_at": stamp}]) + "\n", encoding="utf-8")


if __name__ == "__main__":
	main()
