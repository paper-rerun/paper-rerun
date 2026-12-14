"""Independent cofactor check from the Zenodo zip (read in place, nothing extracted or executed).
A case has a cofactor if a non-water HETATM atom of PDB_CCD_protein.pdb is within 4.0 A of a ligand heavy atom.
Readings: C1 ligand.sdf / C2 ligands.sdf ; H1 all HETATM residues / H2 drop HETATM residues with N, CA and C atoms.
Usage: python -I cofactor.py <data.zip> <results.csv> <ids308.txt> <out.txt>"""
import csv
import sys
import zipfile

ZIP, CSV_PATH, IDS_PATH, OUT = sys.argv[1:5]
CUT2 = 4.0 * 4.0


def sdf_heavy_atoms(text):
	coords = []
	for block in text.split("$$$$"):
		# Drop the line break that follows the $$$$ delimiter
		if block.startswith("\r\n"):
			block = block[2:]
		elif block.startswith("\n"):
			block = block[1:]
		lines = block.splitlines()
		if len(lines) < 4:
			continue
		counts = lines[3]
		if "V3000" in counts:
			inside = False
			for line in lines:
				if "BEGIN ATOM" in line:
					inside = True
					continue
				if "END ATOM" in line:
					inside = False
				if inside and line.startswith("M  V30"):
					parts = line.split()
					element, x, y, z = parts[3], parts[4], parts[5], parts[6]
					if element.upper() not in ("H", "D"):
						coords.append((float(x), float(y), float(z)))
		else:
			n_atoms = int(counts[0:3])
			for line in lines[4:4 + n_atoms]:
				parts = line.split()
				if parts[3].upper() not in ("H", "D"):
					coords.append((float(parts[0]), float(parts[1]), float(parts[2])))
	return coords


def hetatm_residues(text):
	residues = {}
	for line in text.splitlines():
		if not line.startswith("HETATM"):
			continue
		resname = line[17:20].strip()
		if resname in ("HOH", "WAT", "DOD"):
			continue
		res_key = (line[21], line[22:27], resname)
		atom = line[12:16].strip()
		xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
		residues.setdefault(res_key, []).append((atom, xyz))
	return residues


def has_cofactor(lig, residues, drop_aa):
	for res_key, atoms in residues.items():
		names = set(a for a, _ in atoms)
		if drop_aa and {"N", "CA", "C"} <= names:
			continue
		for _, (x, y, z) in atoms:
			for (a, b, c) in lig:
				if (x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 <= CUT2:
					return True, res_key[2]
	return False, None


z = zipfile.ZipFile(ZIP)
names = set(z.namelist())
column = {}
for r in csv.DictReader(open(CSV_PATH, newline="", encoding="utf-8")):
	if r["method"] == "crystal_structures":
		column[(r["dataset"], (r["pdb_id"] + "_" + r["ccd_id"]).upper())] = r["has_cofactors"] == "True"
ids = set(l.strip().upper() for l in open(IDS_PATH, encoding="utf-8") if l.strip())

out = open(OUT, "w", encoding="utf-8")
for dataset, folder in (("astex", "astex_diverse_set"), ("posebuster", "posebusters_benchmark_set")):
	cases = sorted(k for d, k in column if d == dataset)
	results = {}
	for case in cases:
		base = "%s/%s/%s" % (folder, case, case)
		residues = hetatm_residues(z.read(base + "_protein.pdb").decode("utf-8", "replace"))
		lig1 = sdf_heavy_atoms(z.read(base + "_ligand.sdf").decode("utf-8", "replace"))
		lig2 = sdf_heavy_atoms(z.read(base + "_ligands.sdf").decode("utf-8", "replace"))
		results[case] = {(c, h): has_cofactor(lig, residues, h == "H2")
			for c, lig in (("C1", lig1), ("C2", lig2)) for h in ("H1", "H2")}
	subsets = [("all", cases)]
	if dataset == "posebuster":
		subsets.append(("308", [c for c in cases if c in ids]))
	for label, subset in subsets:
		n = len(subset)
		col = sum(column[(dataset, c)] for c in subset)
		out.write("%s %s n=%d has_cofactors column: %d (%.2f%%)\n" % (dataset, label, n, col, 100.0 * col / n))
		for reading in (("C1", "H1"), ("C1", "H2"), ("C2", "H1"), ("C2", "H2")):
			flags = {c: results[c][reading][0] for c in subset}
			hit = sum(flags.values())
			agree = sum(flags[c] == column[(dataset, c)] for c in subset)
			out.write("  %s+%s: %d (%.2f%%), agreement with column %d/%d\n" % (reading[0], reading[1], hit,
				100.0 * hit / n, agree, n))
		disagree = [(c, column[(dataset, c)], results[c][("C1", "H1")][1]) for c in subset
			if results[c][("C1", "H1")][0] != column[(dataset, c)]]
		out.write("  C1+H1 disagreements (case, column, nearest-hit resname): %s\n" % disagree[:40])
out.close()
print("done")
