# Checks scripts/04_cofactors.py against the authors' own Fig. S5 curve (vector layer, page 19)
# and looks at the cases where the draft's flag and the has_cofactors column disagree
import csv
import json
import math
import zipfile
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
out = {}

# 1) The S5 curves: step functions, one step = one complex. Axis from the gridlines
page = fitz.open(ROOT / 'paper' / 'p.pdf')[18]
X0, X_PER_A = 124.55, 27.5
Y0, Y_SPAN = 559.22, 161.47
curves = {}
for drawing in page.get_drawings():
	if drawing['rect'].y0 > 380 and len(drawing['items']) > 50:
		name = 'astex' if drawing['color'][0] < 0.6 else 'posebusters'
		points = []
		for item in drawing['items']:
			points += [item[1], item[2]]
		curves[name] = sorted({(round((p.x - X0) / X_PER_A, 4), round((Y0 - p.y) / Y_SPAN * 100.0, 3)) for p in points})


def curve_at(name, distance):
	value = 0.0
	for x, y in curves[name]:
		if x <= distance + 1e-6:
			value = max(value, y)
	return value


out['s5_curve'] = {}
for distance in (3.5, 4.0, 4.5, 5.0):
	out['s5_curve'][str(distance)] = {'posebusters_percent': curve_at('posebusters', distance),
		'posebusters_cases_of_308': round(curve_at('posebusters', distance) * 308 / 100.0, 2),
		'astex_percent': curve_at('astex', distance), 'astex_cases_of_85': round(curve_at('astex', distance) * 85 / 100.0, 2)}

# 2) Draft distances against the column, and a look inside the disagreeing cases
nearest = json.loads((ROOT / 'runs' / 'cofactors.json').read_text(encoding='utf-8'))['nearest']
rows = {r['pdb_id'] + '_' + r['ccd_id']: r for r in csv.DictReader((ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline=''))
	if r['dataset'] == 'posebuster' and r['method'] == 'gold' and r['post-processing'] == 'none'}
archive = zipfile.ZipFile(ROOT / 'data' / 'zip' / 'posebusters_paper_data.zip')
STANDARD = {'ALA', 'ARG', 'ASN', 'ASP', 'CYS', 'GLN', 'GLU', 'GLY', 'HIS', 'ILE', 'LEU', 'LYS', 'MET', 'PHE', 'PRO', 'SER',
	'THR', 'TRP', 'TYR', 'VAL', 'SEC', 'PYL', 'MSE', 'UNK'}


def ligand_atoms(text, keep_h):
	lines = text.splitlines()
	count = int(lines[3][0:3])
	atoms = []
	for line in lines[4:4 + count]:
		element = line[31:34].strip()
		if element == 'H' and not keep_h:
			continue
		atoms.append((float(line[0:10]), float(line[10:20]), float(line[20:30])))
	return atoms


disagree = []
summary_counts = {'hetatm_records_with_blank_element': 0, 'cases_with_altloc_hetatm': 0, 'cases_with_hetatm_hydrogens': 0,
	'cases_with_nonstandard_ATOM_residues': 0, 'cases_with_modified_residue_HETATM_in_chain': 0}
for key in sorted(nearest):
	folder = f'posebusters_benchmark_set/{key}/{key}'
	pdb_text = archive.read(folder + '_protein.pdb').decode('utf-8', 'replace')
	het_residues = {}
	blank = 0
	altloc = False
	het_h = False
	atom_nonstandard = set()
	for line in pdb_text.splitlines():
		record = line[0:6]
		if record not in ('ATOM  ', 'HETATM'):
			continue
		residue = line[17:20].strip()
		element = line[76:78].strip()
		if record == 'ATOM  ' and residue not in STANDARD:
			atom_nonstandard.add(residue)
		if record == 'HETATM':
			het_residues[residue] = het_residues.get(residue, 0) + 1
			if element == '':
				blank += 1
			if line[16] not in (' ', ''):
				altloc = True
			if element == 'H':
				het_h = True
	summary_counts['hetatm_records_with_blank_element'] += blank
	summary_counts['cases_with_altloc_hetatm'] += altloc
	summary_counts['cases_with_hetatm_hydrogens'] += het_h
	summary_counts['cases_with_nonstandard_ATOM_residues'] += bool(atom_nonstandard)
	if any(name in het_residues for name in ('MSE', 'SEP', 'TPO', 'PTR', 'CSO', 'KCX', 'LLP', 'HYP', 'MLY', 'OCS', 'CME', 'CSD')):
		summary_counts['cases_with_modified_residue_HETATM_in_chain'] += 1
	flag_draft = nearest[key] <= 4.0
	flag_column = rows[key]['has_cofactors'] == 'True'
	if flag_draft != flag_column:
		# Nearest distance per HETATM residue, heavy atoms and with ligand hydrogens
		heavy = ligand_atoms(archive.read(folder + '_ligand.sdf').decode('utf-8', 'replace'), False)
		with_h = ligand_atoms(archive.read(folder + '_ligand.sdf').decode('utf-8', 'replace'), True)
		per_residue = {}
		for line in pdb_text.splitlines():
			if line[0:6] not in ('HETATM', 'ATOM  '):
				continue
			residue = line[17:20].strip()
			if line[0:6] == 'ATOM  ' and residue in STANDARD:
				continue
			position = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
			d_heavy = min(math.dist(position, atom) for atom in heavy)
			d_h = min(math.dist(position, atom) for atom in with_h)
			label = line[0:6].strip() + ':' + residue + ':' + line[76:78].strip()
			best = per_residue.get(label, (math.inf, math.inf))
			per_residue[label] = (min(best[0], d_heavy), min(best[1], d_h))
		closest = sorted(per_residue.items(), key=lambda item: item[1][0])[:4]
		disagree.append({'case': key, 'draft_nearest': round(nearest[key], 3), 'column': rows[key]['has_cofactors'],
			'closest_nonprotein': [(label, round(a, 2), round(b, 2)) for label, (a, b) in closest],
			'nonstandard_ATOM_residues': sorted(atom_nonstandard), 'het_residue_counts': het_residues})
out['parse_checks_over_308'] = summary_counts
out['disagreements'] = disagree
(HERE / 'r06_cofactors.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
