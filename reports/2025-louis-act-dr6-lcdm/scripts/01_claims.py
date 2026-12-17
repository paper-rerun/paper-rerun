"""Freeze the LCDM table of Louis et al. 2025 (ACT DR6) before any chain value is opened

The table is a PDF figure inside the arXiv source (tables/TABLE_LCDM_MAIN_COSMO_250515.pdf), so we read it
with pdftotext -layout. Only rows where every one of the six columns is printed as "value ± error" are kept,
plus sigma8, where only the last column (P-ACT-LB2) is asymmetric. Asymmetric cells come out garbled from
the PDF and are dropped. P-ACT-LB2 has no chain on LAMBDA, so that column is dropped too.

Rule, frozen here:
  - getdist on the published cobaya chains, burn-in as the release says, or 0.3 if it says nothing
  - central value = posterior mean, error = half the width of getdist's 68% two-tail limits
  - each one within 1 unit of the last printed digit
"""
import hashlib
import io
import json
import re
import subprocess
import sys
from datetime import datetime

ROOT = "E:/Ciencia/noturno/2025-louis-actdr6/"
SRC_SHA256 = "d7d6fd801b7fd8cc81de014b63a364da059f9d55a5b3a3a29dd7de847c18d60e"
PDF = ROOT + "data/paper/src/tables/TABLE_LCDM_MAIN_COSMO_250515.pdf"

if hashlib.sha256(open(ROOT + "data/paper/src.tar.gz", "rb").read()).hexdigest() != SRC_SHA256:
	sys.exit("arXiv source changed")
pdf_sha256 = hashlib.sha256(open(PDF, "rb").read()).hexdigest()
text = subprocess.run(["pdftotext", "-layout", PDF, "-"], capture_output=True).stdout.decode("latin-1")  # pdftotext writes the ± as byte 0xB1

COLUMNS = ["ACT", "Planck", "W-ACT", "P-ACT", "P-ACT-LB"]
CHAIN_OF_COLUMN = {"ACT": "actbase_lcdm_camb", "Planck": "planck_lcdm_camb", "W-ACT": "w-actbase_lcdm_camb",
	"P-ACT": "p-actbase_lcdm_camb", "P-ACT-LB": "p-actbase-l-b_lcdm_camb"}

# Row start in the pdftotext output -> parameter, and the factor the table multiplies it by
ROWS = [
	("104MC", "100*theta_MC", 100.0),
	("102bh2", "omegabh2", 100.0),
	("102ch2", "omegach2", 100.0),
	("ns . ", "ns", 1.0),
	("H0 ", "H0", 1.0),
	("m [%]", "Omega_m", 100.0),
	("b [%]", "Omega_b", 100.0),
	("c [%]", "Omega_c", 100.0),
	(" [%] . . . . . . . . 66", "Omega_Lambda", 100.0),
	("102mh2", "omegamh2", 100.0),
	("8 . .", "sigma8", 1.0),
	("S8 ", "S8", 1.0),
	("Age ", "age", 1.0),
	("104 . .", "100*theta_star", 100.0),
	("104YHe", "YHe", 10000.0),
	("1010b", "eta_b", 1e10),
	("z . .", "z_star", 1.0),
	("rs, ", "r_star", 1.0),
	("zd ", "z_drag", 1.0),
	("rd ", "r_drag", 1.0),
]

PAIR = re.compile(r"(-?\d+\.\d+)\s*\u00b1\s*(\d+\.\d+)")
claims = []
lines = text.split("\n")
for prefix, param, factor in ROWS:
	matching = [l for l in lines if l.startswith(prefix)]
	if len(matching) != 1:
		sys.exit(f"row {prefix!r}: {len(matching)} matches")
	pairs = PAIR.findall(matching[0])
	# sigma8 has five symmetric cells then the asymmetric LB2 one; every other kept row has six
	expected = 5 if param == "sigma8" else 6
	if len(pairs) != expected:
		sys.exit(f"row {prefix!r}: {len(pairs)} pairs, expected {expected}")
	for column, (value, error) in zip(COLUMNS, pairs[:5]):
		decimals = len(value.split(".")[1])
		claims.append({"id": f"{column}:{param}", "column": column, "chain": CHAIN_OF_COLUMN[column], "param": param,
			"factor": factor, "printed": value, "printed_error": error, "value": float(value) / factor,
			"error": float(error) / factor, "tolerance": 10 ** -decimals / factor, "source": "Table 2 (tab:lcdm_params)"})

claims_text = json.dumps(claims, indent=1, ensure_ascii=False)
io.open(ROOT + "claims.json", "w", encoding="utf-8", newline="\n").write(claims_text)
sha = hashlib.sha256(claims_text.encode("utf-8")).hexdigest()
io.open(ROOT + "claims.sha256", "w", newline="\n").write(f"{sha}  claims.json\npdf {pdf_sha256}\nsrc {SRC_SHA256}\n")
io.open(ROOT + "claims.frozen_at.txt", "w", newline="\n").write(datetime.now().astimezone().isoformat(timespec="seconds") + "\n")
print(len(claims), "claims, sha256", sha)
