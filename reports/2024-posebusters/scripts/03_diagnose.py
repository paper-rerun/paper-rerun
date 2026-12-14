# Post-hoc readings, written after 02_recount.py showed its result. None of them replaces the frozen score
# A: frozen rule
# B: an empty test cell counts as "not run" when the whole column is empty for that method and post-processing
#    (the two flatness columns of every energy-minimised run)
# C: the denominator drops cases whose ligand failed to load (empty cells), as if the figure counted only loaded poses
# D: B and C together
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader((ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline='')))
header = list(rows[0].keys())
TESTS = header[header.index('docked_ligand_successfully_loaded'):header.index('no_volume_clash_with_inorganic_cofactors') + 1]
ids_308 = set((ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split())
claims = json.loads((ROOT / 'claims.json').read_bytes())['claims']


def select(dataset, method, post):
	chosen = []
	for row in rows:
		if row['dataset'] != dataset or row['method'] != method or row['post-processing'] != post:
			continue
		if dataset == 'posebuster' and f"{row['pdb_id']}_{row['ccd_id']}" not in ids_308:
			continue
		chosen.append(row)
	return chosen


def loaded(row):
	return row['docked_ligand_successfully_loaded'] == 'True'


def passes(row, metric, skip_columns):
	if row['rmsd_within_threshold'] != 'True':
		return False
	if metric == 'rmsd':
		return True
	for test in TESTS:
		if test in skip_columns:
			continue
		if row[test] != 'True':
			return False
	return True


def bin_of(row):
	value = float(row['sequence_identity']) * 100.0
	if value <= 30.0:
		return 'id_low'
	if value <= 95.0:
		return 'id_mid'
	return 'id_high'


def in_subset(row, subset):
	if subset == 'all':
		return True
	if subset == 'has_cofactor':
		return row['has_cofactors'] == 'True'
	if subset == 'no_cofactor':
		return row['has_cofactors'] != 'True'
	return bin_of(row) == subset


def score(value, printed, step):
	diff = abs(value - printed)
	if diff <= step / 2 + 1e-9:
		return 'match'
	if diff <= 1.5 * step + 1e-9:
		return 'near'
	return 'miss'


readings = {'A': (False, False), 'B': (True, False), 'C': (False, True), 'D': (True, True)}
tallies = {}
table = []
for claim in claims:
	if claim['kind'] not in ('percent', 'count') or claim['metric'] == 'has_cofactor_share':
		continue
	cases = select(claim['dataset'], claim['method'], claim['post_processing'])
	empty_columns = {test for test in TESTS if all(row[test] == '' for row in cases)}
	line = {'id': claim['id'], 'printed': claim['value']}
	for name, (skip_empty, loaded_only) in readings.items():
		skip = empty_columns if skip_empty else set()
		subset = [row for row in cases if in_subset(row, claim['subset']) and (loaded(row) or not loaded_only)]
		hits = sum(passes(row, claim['metric'], skip) for row in subset)
		if claim['kind'] == 'count':
			result = 'match' if hits == claim['value'] else 'miss'
			line[name] = f'{hits}/{len(subset)} {result}'
		else:
			percent = 100.0 * hits / len(subset)
			result = score(percent, claim['value'], claim['step'])
			line[name] = f'{hits}/{len(subset)}={percent:.3f} {result}'
		tallies.setdefault(name, {'match': 0, 'near': 0, 'miss': 0})[result] += 1
	table.append(line)

# Cofactor share on the 308, on the 428, and on Astex
share = {}
for dataset, keep in (('posebuster', True), ('posebuster', False), ('astex', False)):
	cases = [row for row in rows if row['dataset'] == dataset and row['method'] == 'gold' and row['post-processing'] == 'none'
		and (not keep or f"{row['pdb_id']}_{row['ccd_id']}" in ids_308)]
	hits = sum(row['has_cofactors'] == 'True' for row in cases)
	share[f"{dataset}{'_308' if keep else '_all'}"] = f'{hits}/{len(cases)} = {100.0 * hits / len(cases):.2f}%'

# Failed loads per run
failed = {}
for row in rows:
	if row['method'] in ('vina', 'crystal_structures'):
		continue
	if row['dataset'] == 'posebuster' and f"{row['pdb_id']}_{row['ccd_id']}" not in ids_308:
		continue
	key = f"{row['dataset']}/{row['method']}/{row['post-processing']}"
	failed[key] = failed.get(key, 0) + (not loaded(row))

result = {'tallies': tallies, 'cofactor_share': share, 'failed_loads': failed, 'table': table}
(ROOT / 'runs' / 'diagnose.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
print(json.dumps(tallies))
print(json.dumps(share))
print(json.dumps(failed))
for line in table:
	if len({line[name].split()[-1] for name in readings}) > 1 or line['A'].split()[-1] != 'match':
		print(f"{line['id']:52s} {line['printed']:>6} | A {line['A']:22s} | B {line['B']:22s} | C {line['C']:22s} | D {line['D']}")
