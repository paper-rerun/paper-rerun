# Case-level checks behind the bar fit
# 1) the DiffDock case that is PB-valid in the CSV but not in the figures (mid identity bin, has cofactor)
# 2) the TankBind Astex case of the Fig. 2 waterfall (organic cofactor clash in the CSV, protein clash in the figure)
# 3) how many minimised poses are at risk of failing planarity: within 2 A and passing the other 16 tests after
#    minimisation, but failing a planarity test before it. Assumes minimisation never makes a planar pose non-planar
# 4) planarity failure rates without post-processing, per method
# 5) the tallies with 7QFM_AY3 removed on top of reading D (post hoc, from the bar geometry)
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
rows = list(csv.DictReader((ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline='')))
header = list(rows[0].keys())
TESTS = header[header.index('docked_ligand_successfully_loaded'):header.index('rmsd_within_threshold')]
FLAT = ('aromatic_ring_flatness_passes', 'double_bond_flatness_passes')
ids = set((ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split())
claims = json.loads((ROOT / 'claims.json').read_bytes())['claims']
out = {}

table = {}
for row in rows:
	table.setdefault((row['dataset'], row['pdb_id'] + '_' + row['ccd_id']), {})[(row['method'], row['post-processing'])] = row


def pb_valid(row, skip=()):
	return all(row[t] == 'True' for t in TESTS if t not in skip)


# 1) DiffDock candidates
candidates = []
for (dataset, key), runs in table.items():
	if dataset != 'posebuster' or key not in ids:
		continue
	row = runs[('diffdock', 'none')]
	value = float(row['sequence_identity']) * 100.0
	if 30.0 < value <= 95.0 and row['has_cofactors'] == 'True' and row['rmsd_within_threshold'] == 'True' and pb_valid(row):
		candidates.append({'case': key, 'rmsd': row['rmsd'], 'sequence_identity': row['sequence_identity'],
			'min_run_rmsd_ok': runs[('diffdock', 'energy minimization')]['rmsd_within_threshold'],
			'min_run_pb16': pb_valid(runs[('diffdock', 'energy minimization')], FLAT)})
out['diffdock_mid_hascof_pbvalid'] = candidates

# 2) TankBind Astex waterfall case
waterfall_order = ['docked_ligand_successfully_loaded', 'rmsd_within_threshold'] + [t for t in TESTS if t != 'docked_ligand_successfully_loaded']
odd = []
for (dataset, key), runs in table.items():
	if dataset != 'astex':
		continue
	row = runs[('tankbind', 'none')]
	first_fail = None
	for test in waterfall_order:
		if row[test] != 'True':
			first_fail = test
			break
	if first_fail == 'no_clashes_with_organic_cofactors':
		odd.append({'case': key, 'failed': [t for t in TESTS if row[t] != 'True'], 'has_cofactors': row['has_cofactors']})
out['tankbind_astex_first_fail_organic_cofactor'] = odd

# 3) Planarity risk after minimisation
risk = {}
for method in ('gold', 'vina', 'deepdock', 'unimol', 'diffdock', 'equibind', 'tankbind'):
	at_risk = 0
	counted = 0
	for (dataset, key), runs in table.items():
		if dataset != 'posebuster' or key not in ids:
			continue
		after = runs[(method, 'energy minimization')]
		before = runs[(method, 'none')]
		if after['docked_ligand_successfully_loaded'] != 'True':
			continue
		if after['rmsd_within_threshold'] == 'True' and pb_valid(after, FLAT):
			counted += 1
			if not all(before[t] == 'True' for t in FLAT):
				at_risk += 1
	risk[method] = {'fig5_solid_count_16_tests': counted, 'of_which_failed_planarity_before_minimisation': at_risk}
out['planarity_risk_after_minimisation'] = risk

# 4) Planarity failure rates without post-processing (PoseBusters 308, loaded poses)
rates = {}
for method in ('crystal_structures', 'gold', 'vina', 'deepdock', 'unimol', 'diffdock', 'equibind', 'tankbind'):
	loaded = [runs[(method, 'none')] for (dataset, key), runs in table.items() if dataset == 'posebuster' and key in ids
		and runs[(method, 'none')]['docked_ligand_successfully_loaded'] == 'True']
	entry = {'loaded': len(loaded)}
	for test in FLAT:
		entry[test + '_fail'] = sum(row[test] != 'True' for row in loaded)
		entry[test + '_empty'] = sum(row[test] == '' for row in loaded)
	rates[method] = entry
out['planarity_fail_no_post_processing'] = rates

# Empty cells: are failed loads the only rows with empty test cells?
empty_pattern = {}
for row in rows:
	key = (row['method'], row['post-processing'], row['docked_ligand_successfully_loaded'])
	empties = tuple(t for t in TESTS + ['rmsd_within_threshold', 'rmsd'] if row[t] == '' and t not in FLAT)
	empty_pattern.setdefault(str(key), {}).setdefault(str(len(empties)), 0)
	empty_pattern[str(key)][str(len(empties))] += 1
out['empty_cells_other_than_flatness'] = empty_pattern
values = {}
for row in rows:
	values.setdefault(row['docked_ligand_successfully_loaded'], 0)
	values[row['docked_ligand_successfully_loaded']] += 1
out['loaded_values'] = values

# 5) Tallies with 7QFM_AY3 removed
def score(percent, printed, step):
	diff = abs(percent - printed)
	if diff <= step / 2 + 1e-9:
		return 'match'
	if diff <= 1.5 * step + 1e-9:
		return 'near'
	return 'miss'


def subset_ok(row, subset):
	if subset == 'all':
		return True
	if subset == 'has_cofactor':
		return row['has_cofactors'] == 'True'
	if subset == 'no_cofactor':
		return row['has_cofactors'] != 'True'
	value = float(row['sequence_identity']) * 100.0
	name = 'id_low' if value <= 30.0 else ('id_mid' if value <= 95.0 else 'id_high')
	return name == subset


tally = {}
remaining = []
for reading, drop in (('D', set()), ('D_minus_7QFM', {'7QFM_AY3'})):
	counts = {'match': 0, 'near': 0, 'miss': 0}
	for claim in claims:
		if claim['kind'] not in ('percent', 'count') or claim['metric'] == 'has_cofactor_share':
			continue
		pool = []
		for (dataset, key), runs in table.items():
			if dataset != claim['dataset'] or (dataset == 'posebuster' and (key not in ids or key in drop)):
				continue
			row = runs[(claim['method'], claim['post_processing'])]
			if row['docked_ligand_successfully_loaded'] == 'True' and subset_ok(row, claim['subset']):
				pool.append(row)
		skip = FLAT if claim['post_processing'] == 'energy minimization' else ()
		hits = sum(row['rmsd_within_threshold'] == 'True' and (claim['metric'] == 'rmsd' or pb_valid(row, skip)) for row in pool)
		if claim['kind'] == 'count':
			result = 'match' if hits == claim['value'] else 'miss'
		else:
			result = score(100.0 * hits / len(pool), claim['value'], claim['step'])
		counts[result] += 1
		if reading == 'D_minus_7QFM' and result != 'match':
			remaining.append((claim['id'], claim['value'], hits, len(pool), round(100.0 * hits / len(pool), 3), result))
	tally[reading] = counts
out['tallies'] = tally
out['not_matching_after_D_minus_7QFM'] = remaining

(HERE / 'r04_cases.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
