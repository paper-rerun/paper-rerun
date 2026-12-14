# For the cases where has_cofactors is True but no non-protein HETATM is within 4 A: distance to the other
# instances of the ligand of interest (PDB_CCD_ligands.sdf), and to non-standard residues written as ATOM records
import json
import math
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'zip' / 'posebusters_paper_data.zip')
STANDARD = {'ALA', 'ARG', 'ASN', 'ASP', 'CYS', 'GLN', 'GLU', 'GLY', 'HIS', 'ILE', 'LEU', 'LYS', 'MET', 'PHE', 'PRO', 'SER',
	'THR', 'TRP', 'TYR', 'VAL', 'SEC', 'PYL', 'MSE', 'UNK'}


def molecules(text):
	blocks = text.split('$$$$')
	result = []
	for block in blocks:
		lines = block.strip('\n').splitlines()
		if len(lines) < 4:
			continue
		count = int(lines[3][0:3])
		atoms = []
		for line in lines[4:4 + count]:
			if line[31:34].strip() != 'H':
				atoms.append((float(line[0:10]), float(line[10:20]), float(line[20:30])))
		result.append(atoms)
	return result


out = {}
for key in ('7MFP_Z7P', '7P4C_5OV', '7QHG_T3B', '7R3D_APR', '7R9N_F97', '7JG0_GAR', '7LOU_IFM'):
	folder = f'posebusters_benchmark_set/{key}/{key}'
	ligand = molecules(archive.read(folder + '_ligand.sdf').decode('utf-8', 'replace'))[0]
	copies = molecules(archive.read(folder + '_ligands.sdf').decode('utf-8', 'replace'))
	distances = []
	for copy in copies:
		d = min(math.dist(a, b) for a in ligand for b in copy)
		distances.append(round(d, 2))
	out[key] = {'n_instances_in_ligands_sdf': len(copies), 'min_distance_to_each_instance': sorted(distances)}
# How many of the 308 have a non-standard ATOM residue within 4 A of the ligand heavy atoms
ids = (ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split()
nearest = json.loads((ROOT / 'runs' / 'cofactors.json').read_text(encoding='utf-8'))['nearest']
extra = {}
for key in ids:
	folder = f'posebusters_benchmark_set/{key}/{key}'
	ligand = molecules(archive.read(folder + '_ligand.sdf').decode('utf-8', 'replace'))[0]
	best = math.inf
	names = set()
	for line in archive.read(folder + '_protein.pdb').decode('utf-8', 'replace').splitlines():
		if line[0:6] != 'ATOM  ' or line[17:20].strip() in STANDARD or line[76:78].strip() == 'H':
			continue
		position = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
		d = min(math.dist(position, atom) for atom in ligand)
		if d <= 4.0:
			names.add(line[17:20].strip())
		best = min(best, d)
	if names:
		extra[key] = {'residues_within_4A': sorted(names), 'draft_flag': nearest[key] <= 4.0}
out['nonstandard_ATOM_within_4A'] = extra
out['draft_flag_false_but_ATOM_cofactor_within_4A'] = sorted(k for k, v in extra.items() if not v['draft_flag'])
(HERE / 'r07_ligand_copies.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
