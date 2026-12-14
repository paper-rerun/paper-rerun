# Post-hoc: recomputes "has a cofactor within 4 A of the ligand" from the deposited structures
# Cofactor as Figure S4 words it: non-protein, non-ligand HETATM records (water left out) within 4.0 A of any
# ligand heavy atom. Ligand = PDB_CCD_ligand.sdf. The zip is read in memory, nothing is extracted
import csv
import json
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'zip' / 'posebusters_paper_data.zip')
ids_308 = (ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split()
WATER = {'HOH', 'WAT', 'DOD'}


def ligand_heavy_atoms(text):
	lines = text.splitlines()
	counts = lines[3]
	atom_count = int(counts[0:3])
	atoms = []
	for line in lines[4:4 + atom_count]:
		element = line[31:34].strip()
		if element == 'H':
			continue
		atoms.append((float(line[0:10]), float(line[10:20]), float(line[20:30])))
	return atoms


def cofactor_atoms(text, ligand_code):
	atoms = []
	for line in text.splitlines():
		if not line.startswith('HETATM'):
			continue
		residue = line[17:20].strip()
		element = line[76:78].strip()
		if residue in WATER or element == 'H':
			continue
		atoms.append((residue, (float(line[30:38]), float(line[38:46]), float(line[46:54]))))
	return atoms


def nearest(ligand, others):
	best = math.inf
	for _, position in others:
		for atom in ligand:
			distance = math.dist(atom, position)
			if distance < best:
				best = distance
	return best


rows = {f"{row['pdb_id']}_{row['ccd_id']}": row['has_cofactors'] for row in csv.DictReader(
	(ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline=''))
	if row['dataset'] == 'posebuster' and row['method'] == 'gold' and row['post-processing'] == 'none'}

per_case = {}
for key in ids_308:
	folder = f'posebusters_benchmark_set/{key}/{key}'
	ligand = ligand_heavy_atoms(archive.read(folder + '_ligand.sdf').decode('utf-8', 'replace'))
	others = cofactor_atoms(archive.read(folder + '_protein.pdb').decode('utf-8', 'replace'), key.split('_')[1])
	per_case[key] = nearest(ligand, others)

summary = {}
for threshold in (3.5, 4.0, 4.5, 5.0):
	hits = sum(distance <= threshold for distance in per_case.values())
	summary[f'within_{threshold}'] = f'{hits}/308 = {100.0 * hits / 308:.2f}%'
agree = sum((per_case[key] <= 4.0) == (rows[key] == 'True') for key in ids_308)
summary['agrees_with_has_cofactors_at_4A'] = f'{agree}/308'
(ROOT / 'runs' / 'cofactors.json').write_text(json.dumps({'summary': summary, 'nearest': per_case}, indent=1), encoding='utf-8')
print(json.dumps(summary, indent=1))
