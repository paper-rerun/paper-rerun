# Compares the SI waterfalls (Fig. S6 Astex, Fig. S7 PoseBusters) from the PDF text layer with the CSV
# Not frozen claims: a diagnostic of how the figures handle failed loads and the 308 list
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
rows = list(csv.DictReader((ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline='')))
header = list(rows[0].keys())
TESTS = header[header.index('docked_ligand_successfully_loaded'):header.index('rmsd_within_threshold')]
ids = set((ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split())

text = (ROOT / 'paper' / 'pages.txt').read_text(encoding='utf-8')
segment = text[text.index('=== page 20'):text.index('Figure S8:')]
panels = []
numbers = []
for line in segment.split('\n'):
	stripped = line.strip()
	if re.fullmatch(r'-?\d+', stripped):
		numbers.append(int(stripped))
	elif re.match(r'^\([a-h]\) ', stripped):
		panels.append((stripped[4:], numbers[-22:]))
		numbers = []
NAMES = {'Crystal Structures': 'crystal_structures', 'AutoDock Vina': 'vina', 'CCDC Gold': 'gold', 'DeepDock': 'deepdock',
	'DiffDock': 'diffdock', 'EquiBind': 'equibind', 'TankBind': 'tankbind', 'Uni-Mol': 'unimol'}


def waterfall(dataset, method, drop=()):
	cases = [row for row in rows if row['dataset'] == dataset and row['method'] == method and row['post-processing'] == 'none'
		and (dataset == 'astex' or (row['pdb_id'] + '_' + row['ccd_id'] in ids and row['pdb_id'] + '_' + row['ccd_id'] not in drop))]
	steps = [len(cases)]
	standing = cases
	for column in ['docked_ligand_successfully_loaded', 'rmsd_within_threshold']:
		survivors = [row for row in standing if row[column] == 'True']
		steps.append(-(len(standing) - len(survivors)))
		standing = survivors
	steps.append(len(standing))
	for column in TESTS[1:]:
		survivors = [row for row in standing if row[column] == 'True']
		steps.append(-(len(standing) - len(survivors)))
		standing = survivors
	steps.append(len(standing))
	return steps


report = []
for index, (title, printed) in enumerate(panels):
	dataset = 'astex' if index < 8 else 'posebuster'
	method = NAMES[title]
	computed = waterfall(dataset, method)
	computed_drop = waterfall(dataset, method, drop={'7QFM_AY3'})
	report.append({'dataset': dataset, 'method': method, 'printed': printed, 'csv': computed, 'csv_minus_7QFM': computed_drop,
		'diff_positions': [i for i in range(22) if printed[i] != computed[i]],
		'diff_positions_minus_7QFM': [i for i in range(22) if printed[i] != computed_drop[i]]})
(HERE / 'r05_waterfalls.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
LABELS = ['all', 'load', 'rmsd>2', 'rmsd<=2'] + [t.replace('_passes', '') for t in TESTS[1:]] + ['pass']
for entry in report:
	print(entry['dataset'], entry['method'], 'differs at', [LABELS[i] for i in entry['diff_positions']],
		'| minus 7QFM differs at', [LABELS[i] for i in entry['diff_positions_minus_7QFM']])
	if entry['diff_positions']:
		print('   printed', entry['printed'])
		print('   csv    ', entry['csv'])
