# The vector bars of Fig. 1, 4, 5 and S4 become whole numbers when the PoseBusters denominator is
# 308 - 1 - failed loads (r02). This looks for the one case whose removal explains every bar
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
bars = json.loads((HERE / 'r02_recount.json').read_text(encoding='utf-8'))['bars']

table = {}
for row in rows:
	if row['dataset'] != 'posebuster':
		continue
	table.setdefault(row['pdb_id'] + '_' + row['ccd_id'], {})[(row['method'], row['post-processing'])] = row


def outcome(row, metric, skip):
	if row['rmsd_within_threshold'] != 'True':
		return False
	if metric == 'rmsd':
		return True
	return all(row[t] == 'True' for t in TESTS if t not in skip)


def bin_of(row):
	value = float(row['sequence_identity']) * 100.0
	return 'id_low' if value <= 30.0 else ('id_mid' if value <= 95.0 else 'id_high')


def in_subset(row, subset):
	if subset == 'all':
		return True
	if subset == 'has_cofactor':
		return row['has_cofactors'] == 'True'
	if subset == 'no_cofactor':
		return row['has_cofactors'] != 'True'
	return bin_of(row) == subset


def implied(bar, drop):
	# Bar height times the denominator left after dropping failed loads and the case set "drop"
	pool = []
	for key in ids:
		if key in drop:
			continue
		row = table[key].get((bar['method'], bar['post']))
		if row is None or not in_subset(row, bar['subset']) or row['docked_ligand_successfully_loaded'] != 'True':
			continue
		pool.append(row)
	skip = FLAT if bar['post'] == 'energy minimization' else ()
	hits = sum(outcome(row, bar['metric'], skip) for row in pool)
	return hits, len(pool), bar['bar'] * len(pool) / 100.0


pb_bars = [bar for bar in bars if bar['dataset'] == 'posebuster' and bar['bar'] is not None]


def misfit(drop):
	# Sum of |implied count - nearest integer| plus count differences, over all PoseBusters bars
	total_fraction = 0.0
	count_diffs = []
	for bar in pb_bars:
		hits, n, figure_count = implied(bar, drop)
		total_fraction += abs(figure_count - round(figure_count))
		if round(figure_count) != hits:
			count_diffs.append((bar['figure'], bar['method'], bar['post'][:6], bar['subset'], bar['metric'], hits, round(figure_count), n))
	return total_fraction, count_diffs


base_fraction, base_diffs = misfit(set())
scores = []
for key in sorted(ids):
	fraction, diffs = misfit({key})
	scores.append((len(diffs), round(fraction, 3), key, diffs))
scores.sort()
result = {'no_drop': {'sum_fraction': round(base_fraction, 3), 'count_differences': base_diffs}, 'best_single_drops': []}
for n_diffs, fraction, key, diffs in scores[:5]:
	result['best_single_drops'].append({'case': key, 'n_count_differences': n_diffs, 'sum_fraction': fraction, 'count_differences': diffs})

best = scores[0][2]
profile = {}
for (method, post), row in sorted(table[best].items()):
	profile[f'{method}/{post}'] = {'loaded': row['docked_ligand_successfully_loaded'], 'rmsd': row['rmsd'],
		'rmsd_ok': row['rmsd_within_threshold'], 'pb_valid_16': all(row[t] == 'True' for t in TESTS if t not in FLAT),
		'pb_valid_18': all(row[t] == 'True' for t in TESTS), 'failed_tests': [t for t in TESTS if row[t] != 'True'],
		'sequence_identity': row['sequence_identity'], 'has_cofactors': row['has_cofactors']}
result['best_case_profile'] = profile

# Is the best case duplicated anywhere (same PDB id twice in the list, same ligand in another entry)?
pdb = best.split('_')[0]
result['same_pdb_in_308'] = sorted(key for key in ids if key.split('_')[0] == pdb)
result['same_pdb_in_428'] = sorted(key for key in table if key.split('_')[0] == pdb)

(HERE / 'r03_dropped_case.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
print('no drop: sum of fractional parts', round(base_fraction, 3), 'count differences', len(base_diffs))
for entry in result['best_single_drops']:
	print(entry['case'], entry['n_count_differences'], entry['sum_fraction'])
	for diff in entry['count_differences']:
		print('    ', diff)
print(json.dumps(profile, indent=1))
print(result['same_pdb_in_308'], result['same_pdb_in_428'])
