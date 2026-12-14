# Own recount from the CSV, written without importing the draft's scripts
# 1) every frozen claim under the frozen rule and under the post-hoc readings
# 2) the vector bar heights of r01 against the counts, with the axis fitted on the bars
# 3) the bars that have no label (EquiBind solid bars, TankBind solid in the low bin)
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
rows = list(csv.DictReader((ROOT / 'data' / 'posebusters_paper_results.csv').open(encoding='utf-8', newline='')))
header = list(rows[0].keys())
TESTS = header[header.index('docked_ligand_successfully_loaded'):header.index('rmsd_within_threshold')]
assert len(TESTS) == 18, TESTS
FLAT = ('aromatic_ring_flatness_passes', 'double_bond_flatness_passes')
ids = set((ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt').read_text(encoding='utf-8').split())
assert len(ids) == 308
claims = json.loads((ROOT / 'claims.json').read_bytes())['claims']
bars = json.loads((HERE / 'r01_bars.json').read_text(encoding='utf-8'))


def run(dataset, method, post):
	chosen = []
	for row in rows:
		if row['dataset'] == dataset and row['method'] == method and row['post-processing'] == post:
			if dataset == 'astex' or row['pdb_id'] + '_' + row['ccd_id'] in ids:
				chosen.append(row)
	return chosen


def subset_of(cases, subset, upper=95.0):
	if subset == 'all':
		return cases
	if subset == 'has_cofactor':
		return [row for row in cases if row['has_cofactors'] == 'True']
	if subset == 'no_cofactor':
		return [row for row in cases if row['has_cofactors'] != 'True']
	kept = []
	for row in cases:
		value = float(row['sequence_identity']) * 100.0
		name = 'id_low' if value <= 30.0 else ('id_mid' if value <= upper else 'id_high')
		if name == subset:
			kept.append(row)
	return kept


def good(row, metric, skip=()):
	if row['rmsd_within_threshold'] != 'True':
		return False
	if metric == 'rmsd':
		return True
	for test in TESTS:
		if test not in skip and row[test] != 'True':
			return False
	return True


def score(percent, printed, step):
	diff = abs(percent - printed)
	if diff <= step / 2 + 1e-9:
		return 'match'
	if diff <= 1.5 * step + 1e-9:
		return 'near'
	return 'miss'


METHODS = ['gold', 'vina', 'deepdock', 'unimol', 'diffdock', 'equibind', 'tankbind']
report = {}

# 1) Frozen rule and readings
tallies = {}
for claim in claims:
	if claim['kind'] not in ('percent', 'count'):
		continue
	if claim['metric'] == 'has_cofactor_share':
		continue
	cases = subset_of(run(claim['dataset'], claim['method'], claim['post_processing']), claim['subset'])
	empty = {t for t in TESTS if all(row[t] == '' for row in run(claim['dataset'], claim['method'], claim['post_processing']))}
	for reading, skip, loaded_only in (('A', (), False), ('B', empty, False), ('C', (), True), ('D', empty, True),
			('B_flat_only', FLAT, False)):
		pool = [row for row in cases if not loaded_only or row['docked_ligand_successfully_loaded'] == 'True']
		hits = sum(good(row, claim['metric'], skip) for row in pool)
		if claim['kind'] == 'count':
			result = 'match' if hits == claim['value'] else 'miss'
		else:
			result = score(100.0 * hits / len(pool), claim['value'], claim['step'])
		tallies.setdefault(reading, {'match': 0, 'near': 0, 'miss': 0})[result] += 1
report['tallies_91'] = tallies

# 2) Bars against counts. Fig. 1 left panel: per method, Astex stripe/solid then PB stripe/solid
def counts_for(dataset, post, subset, method, metric, skip=(), loaded_only=False):
	cases = subset_of(run(dataset, method, post), subset)
	pool = [row for row in cases if not loaded_only or row['docked_ligand_successfully_loaded'] == 'True']
	return sum(good(row, metric, skip) for row in pool), len(pool)


def group(bar_list):
	# Bars that share x0 are one striped bar and the solid bar drawn on top (or a second zero-height stripe)
	by_x = {}
	for bar in bar_list:
		by_x.setdefault(bar['x0'], []).append(bar)
	ordered = []
	for x0 in sorted(by_x):
		items = by_x[x0]
		stripe = max(item['percent'] for item in items if not item['solid']) if any(not item['solid'] for item in items) else None
		solid = [item['percent'] for item in items if item['solid']]
		zero_solid = len([item for item in items if not item['solid']]) > 1
		ordered.append((x0, stripe, solid[0] if solid else (0.0 if zero_solid else None)))
	return ordered


layout = {
	'fig1_left': [('astex', 'none', 'all'), ('posebuster', 'none', 'all')],
	'fig4': [('posebuster', 'none', 'id_low'), ('posebuster', 'none', 'id_mid'), ('posebuster', 'none', 'id_high')],
	'fig5': [('posebuster', 'none', 'all'), ('posebuster', 'energy minimization', 'all')],
	'figS4': [('posebuster', 'none', 'no_cofactor'), ('posebuster', 'none', 'has_cofactor')],
}
bar_rows = []
for figure, conditions in layout.items():
	ordered = group(bars[figure])
	assert len(ordered) == 7 * len(conditions), (figure, len(ordered))
	for index, (x0, stripe, solid) in enumerate(ordered):
		method = METHODS[index // len(conditions)]
		dataset, post, subset = conditions[index % len(conditions)]
		empty = FLAT if post == 'energy minimization' else ()
		for metric, height in (('rmsd', stripe), ('rmsd_pb', solid)):
			hits, n = counts_for(dataset, post, subset, method, metric)
			hits_b, _ = counts_for(dataset, post, subset, method, metric, skip=empty)
			hits_d, n_d = counts_for(dataset, post, subset, method, metric, skip=empty, loaded_only=True)
			bar_rows.append({'figure': figure, 'x0': x0, 'method': method, 'dataset': dataset, 'post': post, 'subset': subset,
				'metric': metric, 'bar_raw': height, 'A': [hits, n], 'B': [hits_b, n], 'D': [hits_d, n_d]})

# Fit the axis per page: raw bar percent = a + b * true percent, on bars where A and D agree (no ambiguity)
fits = {}
for page_figures in (('fig1_left', 'fig4', 'fig5'), ('figS4',)):
	points = []
	for item in bar_rows:
		if item['figure'] in page_figures and item['bar_raw'] is not None and item['bar_raw'] > 0.5:
			hits, n = item['A']
			if item['A'] == item['D'] and item['post'] == 'none':
				points.append((100.0 * hits / n, item['bar_raw']))
	mean_x = sum(p[0] for p in points) / len(points)
	mean_y = sum(p[1] for p in points) / len(points)
	slope = sum((p[0] - mean_x) * (p[1] - mean_y) for p in points) / sum((p[0] - mean_x) ** 2 for p in points)
	intercept = mean_y - slope * mean_x
	residuals = sorted(abs(p[1] - (intercept + slope * p[0])) for p in points)
	for figure in page_figures:
		fits[figure] = {'slope': slope, 'intercept': intercept, 'n': len(points), 'median_abs_residual': residuals[len(residuals) // 2],
			'max_abs_residual': residuals[-1]}

for item in bar_rows:
	fit = fits[item['figure']]
	if item['bar_raw'] is None:
		item['bar'] = None
		continue
	# The axis comes from the gridlines (r01), so the fit is only reported, not applied
	item['bar'] = round(item['bar_raw'], 3)
	for reading in ('A', 'B', 'D'):
		hits, n = item[reading]
		item['diff_' + reading] = round(item['bar'] - 100.0 * hits / n, 3)
	# Which integer count over the reading's n is closest to the bar
	hits, n = item['D']
	item['bar_as_count_of_n_D'] = round(item['bar'] * n / 100.0, 2)
	hits, n = item['A']
	item['bar_as_count_of_n_A'] = round(item['bar'] * n / 100.0, 2)
report['axis_fits'] = fits
report['bars'] = bar_rows

(HERE / 'r02_recount.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
print(json.dumps(tallies))
print(json.dumps(fits, indent=1))
for item in bar_rows:
	if item['bar'] is None:
		print(f"{item['figure']:9s} {item['method']:9s} {item['dataset'][:5]} {item['post'][:6]:6s} {item['subset']:12s} {item['metric']:7s} NO BAR  A {item['A']}")
		continue
	print(f"{item['figure']:9s} {item['method']:9s} {item['dataset'][:5]} {item['post'][:6]:6s} {item['subset']:12s} {item['metric']:7s} bar {item['bar']:7.3f}"
		f" | A {item['A'][0]}/{item['A'][1]} d{item['diff_A']:+.2f} | B {item['B'][0]} d{item['diff_B']:+.2f} | D {item['D'][0]}/{item['D'][1]} d{item['diff_D']:+.2f}"
		f" | bar*nA {item['bar_as_count_of_n_A']} bar*nD {item['bar_as_count_of_n_D']}")
