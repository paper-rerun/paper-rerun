"""Run both primer design arms on the 1000 rotavirus A sequences the repo ships, commit 4edd9f9.

The paper doesn't spell out how Figure 1D was made, so this follows the repo's own pipelines step for step:
multiPrime.yaml for the multiPrime arm (multiPrime-core.py, which points at V20, then get_multiPrime.py),
multi-DegePrime.yaml for the DegePrime arm (TrimAlignment.pl, DegePrime.pl through run_dege.py, then
get_degePrimer.py, which points at V6). Same alignment for both, the one in test_data.
Every command goes to the log as it ran
"""
import hashlib
import io
import subprocess
import sys
import time

WORK = "E:/Ciencia/noturno/2023-multiprime/work/"
SCRIPTS = WORK + "repo/scripts/"
TEST = WORK + "repo/test_data/"
OUT = WORK + "out/"
PYTHON = WORK + "venv/Scripts/python.exe"
ADAPTOR = "TCTTTCCCTACACGACGCTCTTCCGATCT,TGGAGTTCAGACGTGTGCTCTTCCGATCT"
EXPECTED = {
	"1000.fasta": None,
	"1000_fasta.msa": None,
}
log = io.open(OUT + "rotavirus_commands.log", "w", encoding="utf-8")

# Record what went in, so the report can name it
for file_name in EXPECTED:
	file_hash = hashlib.sha256(open(TEST + file_name, "rb").read()).hexdigest()
	log.write(f"sha256 {file_hash} test_data/{file_name}\n")


def run(command):
	log.write("$ " + " ".join(command) + "\n")
	log.flush()
	start = time.time()
	result = subprocess.run(command, capture_output=True, text=True)
	log.write(result.stdout[-3000:] + result.stderr[-3000:] + f"\n[exit {result.returncode}, {time.time() - start:.1f} s]\n")
	log.flush()
	if result.returncode != 0:
		sys.exit(f"failed: {command[1]}")


# Reference sequences in the pipeline's own format
run([PYTHON, SCRIPTS + "seq_format.py", "-i", TEST + "1000.fasta", "-o", OUT + "1000.tfa"])

# multiPrime arm, multiPrime.yaml values
run([PYTHON, SCRIPTS + "multiPrime-core_V20.py", "-i", TEST + "1000_fasta.msa", "-n", "4", "-d", "10", "-v", "1",
	"-c", "2,3,-1", "-g", "0.2,0.7", "-s", "150", "-l", "18", "-e", "3.6", "-o", OUT + "mp.top.primer.out",
	"-f", "0.7", "-p", "4"])
run([PYTHON, SCRIPTS + "get_multiPrime.py", "-i", OUT + "mp.top.primer.out", "-r", OUT + "1000.tfa", "-f", "0.7",
	"-s", "150,1200", "-g", "0.2,0.7", "-e", "4", "-d", "4", "-a", ADAPTOR, "-m", "0", "-o", OUT + "mp.candidate.primers.txt", "-p", "1"])

# DegePrime arm, multi-DegePrime.yaml values
run(["perl", SCRIPTS + "DEGEPRIME-1.1.0/TrimAlignment.pl", "-i", TEST + "1000_fasta.msa", "-o", OUT + "dp.trim.msa"])
run([PYTHON, SCRIPTS + "run_dege.py", "-i", OUT + "dp.trim.msa", "-s", SCRIPTS, "-d", "10", "-l", "18", "-o", OUT + "dp.top.primer.out"])
run([PYTHON, SCRIPTS + "get_degePrimer_V6.py", "-i", OUT + "dp.top.primer.out", "-r", OUT + "1000.tfa", "-f", "0.5",
	"-s", "150,1200", "-g", "0.2,0.7", "-e", "4", "-d", "4", "-a", ADAPTOR, "-m", "500", "-o", OUT + "dp.candidate.primers.txt"])
log.close()
print("done")
