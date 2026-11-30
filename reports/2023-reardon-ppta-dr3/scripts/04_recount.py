# Recounts the 24 frozen claims from the deposited files and scores them with the frozen rule
# Only numpy is needed: the KDE below is scipy's gaussian_kde written out, so the authors' bw_method 0.01 applies
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CODES = ROOT / 'data' / 'repo' / 'analysis_codes'
CHAINS = CODES / 'data' / 'all' / 'chains'
PAIRWISE = CODES / 'pairwise'

payload = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(payload).hexdigest() != (ROOT / 'claims.sha256').read_text(encoding='utf-8').split()[0]:
	raise SystemExit('claims.json changed after freezing')
if not (ROOT / 'data' / 'manifest.json').exists():
	raise SystemExit('the download has not finished')
claims = json.loads(payload)['primary']
results = {}
secondary = {}

PERCENTILES = [50, 84, 16]
COMMON_MODEL = {'crn': 'nocorr', 'hd': 'hd'}


def load_chain(file_name):
	"""Returns the chain and its column names, and stops on a width the rule does not allow"""
	chain = np.load(CHAINS / file_name, allow_pickle=False)
	names = (CHAINS / file_name.replace('chain_', '', 1).replace('.npy', '_pars.txt')).read_text(encoding='utf-8').split()
	if chain.shape[1] not in (len(names), len(names) + 4):
		raise SystemExit(f'{file_name}: {chain.shape[1]} columns against {len(names)} names')
	return chain, names


def common_column(chain, names, model, parameter):
	matches = [i for i, name in enumerate(names) if name.startswith(f'gw_pl_{model}_') and name.endswith('_' + parameter)]
	if len(matches) != 1:
		raise SystemExit(f'{len(matches)} columns for {model} {parameter}')
	return chain[:, matches[0]]


def transform(values, quantity):
	if quantity == 'A_1e-15':
		return 10.0 ** values * 1e15
	if quantity == 'alpha':
		return (3.0 - values) / 2.0
	return values


def summarise(values):
	median, upper, lower = np.percentile(values, PERCENTILES)
	blocks = np.array([np.percentile(block, PERCENTILES) for block in np.array_split(values, 20)])
	errors = blocks.std(axis=0, ddof=1) / np.sqrt(len(blocks))
	ordered = np.sort(values)
	inside = int(np.ceil(0.68 * len(ordered)))
	start = int(np.argmin(ordered[inside - 1:] - ordered[:len(ordered) - inside + 1]))
	return {'values': [float(median), float(upper - median), float(median - lower)],
		'batch_error_median_p84_p16': [float(error) for error in errors],
		'hdi68': [float(ordered[start]), float(ordered[start + inside - 1])], 'n': int(len(values))}


# Full chains
for claim in claims:
	if claim['kind'] == 'median_ci68' and claim['file'].endswith('.npy'):
		chain, names = load_chain(claim['file'])
		is_hd = claim['id'].startswith('hd_')
		parameter = 'gamma' if claim['quantity'] in ('gamma', 'alpha') else 'log10_A'
		column = common_column(chain, names, COMMON_MODEL['hd' if is_hd else 'crn'], parameter)
		keep = chain[:, names.index('nmodel')] > 0.5 if is_hd else np.ones(len(chain), dtype=bool)
		values = transform(column, claim['quantity'])
		results[claim['id']] = summarise(values[keep])
		quarter = len(values) // 4
		secondary[claim['id'] + '_burn25'] = summarise(values[quarter:][keep[quarter:]])['values']
	elif claim['kind'] == 'bayes_factor':
		chain, names = load_chain(claim['file'])
		hd_rows = chain[:, names.index('nmodel')] > 0.5
		ratio = [float(part.sum() / (~part).sum()) for part in [hd_rows, hd_rows[len(hd_rows) // 4:]]]
		block_fraction = np.array([block.mean() for block in np.array_split(hd_rows, 20)])
		fraction_error = float(block_fraction.std(ddof=1) / np.sqrt(20))
		results[claim['id']] = {'values': [ratio[0]], 'hd_fraction': float(hd_rows.mean()),
			'hd_fraction_batch_error': fraction_error, 'n': int(len(hd_rows))}
		secondary[claim['id'] + '_burn25'] = ratio[1]

# Time slices
GRID = np.linspace(-18, -11, 256)
FLAGS = {6: [True] * 6 + [False] * 7, 9: [True, True, True, False, False, True, False, False, False, False]}


def slice_density(samples):
	"""gaussian_kde(reflected samples, bw_method=0.01) on the grid"""
	reflected = np.concatenate((2 * -18 - samples, samples, 2 * -11 - samples))
	width = 0.01 * reflected.std(ddof=1)
	density = np.zeros(len(GRID))
	for part in np.array_split(reflected, max(1, len(reflected) // 20000)):
		density += np.exp(-0.5 * ((GRID[:, None] - part[None, :]) / width) ** 2).sum(axis=1)
	return density


def grid_quantile(density, level):
	# First grid point whose CDF reaches the level, which is what percentiles of draws from the grid give
	cumulative = np.cumsum(density) / density.sum()
	return float(GRID[np.searchsorted(cumulative, level)])


def calendar_year(mjd):
	# Julian-year approximation, within a day or two of astropy's decimalyear
	return 2000.0 + (mjd - 51544.5) / 365.25


slices = []
for window, flags in FLAGS.items():
	paths = sorted((CHAINS / f'slice_{window}yr').glob('*.npy'))
	if len(paths) != len(flags):
		raise SystemExit(f'{len(paths)} files for {len(flags)} flags')
	for index, (path, is_limit) in enumerate(zip(paths, flags)):
		samples = np.load(path, allow_pickle=False)
		density = slice_density(samples)
		row = {'window': window, 'index': index, 'file': path.name, 'n': int(len(samples)), 'is_limit': is_limit,
			'mid_year': calendar_year(53040 + index * 365.2425 + window * 365.2425 / 2)}
		if is_limit:
			density = density * 10.0 ** GRID
			row['limit_1e-15'] = 10 ** grid_quantile(density, 0.95) * 1e15
			row['share_below_-14.69'] = float(density[GRID < -14.69].sum() / density.sum() * 100)
			order = np.argsort(samples)
			weights = 10.0 ** samples[order]
			cumulative = np.cumsum(weights) / weights.sum()
			row['direct_limit_1e-15'] = float(10 ** samples[order][np.searchsorted(cumulative, 0.95)] * 1e15)
			row['direct_share_below_-14.69'] = float(weights[samples[order] < -14.69].sum() / weights.sum() * 100)
		else:
			levels = [10 ** grid_quantile(density, level) * 1e15 for level in (0.5, 0.84, 0.16)]
			row['A_1e-15'] = [levels[0], levels[1] - levels[0], levels[0] - levels[2]]
			row['direct_A_1e-15'] = summarise(10.0 ** samples * 1e15)['values']
		slices.append(row)

first_nine = next(row for row in slices if row['window'] == 9 and row['index'] == 0)
last_six = [row for row in slices if row['window'] == 6][-1]
results['slice9_first_ul'] = {'values': [first_nine['limit_1e-15']]}
results['slice9_first_percentile'] = {'values': [first_nine['share_below_-14.69']]}
results['slice6_last_A'] = {'values': last_six['A_1e-15']}
middle = [row for row in slices if row['is_limit'] and 2010.0 <= row['mid_year'] <= 2012.0]
wide = [row for row in slices if row['is_limit'] and 2010.0 <= row['mid_year'] < 2013.0]
results['slices_intermediate_ul_min'] = {'values': [min(row['limit_1e-15'] for row in middle)]}
results['slices_intermediate_ul_max'] = {'values': [max(row['limit_1e-15'] for row in middle)]}
secondary['intermediate_windows_wide'] = [min(row['limit_1e-15'] for row in wide), max(row['limit_1e-15'] for row in wide)]

# Pulsar pairs. The names and their order come from the authors' correlations_utils_ipta.py
utils_source = (PAIRWISE / 'correlations_utils_ipta.py').read_text(encoding='utf-8')
names_block = utils_source[utils_source.index('psrnames = ['):]
pulsars = [part.strip().strip("'") for part in names_block[names_block.index('[') + 1:names_block.index(']')].split(',')]
positions = {name: np.array(value) for name, value in json.loads((PAIRWISE / 'positions.json').read_text()).items()}
pairs = [(pulsars[i], pulsars[j]) for i in range(len(pulsars)) for j in range(i)]
if len(pairs) != 435:
	raise SystemExit(f'{len(pairs)} pairs')
GAMMA_GRID = np.linspace(-0.99, 0.99, 256)


def pair_statistics(prefix, bandwidth):
	log_ratio = 0.0
	half_widths = []
	for number, (first, second) in enumerate(pairs, 1):
		with np.load(PAIRWISE / 'corr_chains' / f'{number}_{prefix}_gaussian_{bandwidth}.npz', allow_pickle=False) as stored:
			density = np.interp(GAMMA_GRID, stored['arr_1'].squeeze(), stored['arr_0'].squeeze())
		cosine = float(np.dot(positions[first], positions[second]))
		x = (1 - cosine) / 2
		expected = 0.5 - x / 4 + 1.5 * x * np.log(x)
		log_ratio += np.log(np.interp(expected, GAMMA_GRID, density) / np.interp(0.0, GAMMA_GRID, density))
		cumulative = np.cumsum(density) / density.sum()
		low, high = np.interp([0.16, 0.84], cumulative, GAMMA_GRID)
		half_widths.append((high - low) / 2)
	inverse_variance = np.array(half_widths) ** -2.0
	return float(log_ratio), float(inverse_variance.sum() ** 2 / (inverse_variance ** 2).sum())


pair_rows = {}
for label, prefix, suffix in (('varied', 'corr_hd_reweight_more1713', '_reweight'), ('fixed', 'corr_hd_fixA', '')):
	for bandwidth in ('0.274', 'silverman'):
		log_ratio, effective_pairs = pair_statistics(prefix, bandwidth)
		scrambles = np.load(PAIRWISE / f'likelihood_ratios_{bandwidth}_scrambles_02_ppta_gaussian{suffix}.npy', allow_pickle=False)
		pair_rows[f'{label}_{bandwidth}'] = {'log10_ratio': log_ratio / np.log(10), 'n_eff': effective_pairs,
			'p': float((scrambles > log_ratio).mean()), 'above': int((scrambles > log_ratio).sum()),
			'n_scrambles': int(len(scrambles)), 'n_not_finite': int((~np.isfinite(scrambles)).sum())}
results['hd_log10_ratio'] = {'values': [pair_rows['varied_0.274']['log10_ratio'], pair_rows['fixed_0.274']['log10_ratio']]}
results['p_varied'] = {'values': [pair_rows['varied_0.274']['p']]}
results['p_fixed'] = {'values': [pair_rows['fixed_0.274']['p']]}
results['p_varied_silverman'] = {'values': [pair_rows['varied_silverman']['p']]}
results['p_fixed_silverman'] = {'values': [pair_rows['fixed_silverman']['p']]}
results['n_eff'] = {'values': [pair_rows['varied_0.274']['n_eff']]}

# Score
rows = []
for claim in claims:
	measured = results[claim['id']]
	if claim['kind'] == 'median_ci68':
		printed = [claim['median'], claim['plus'], claim['minus']]
	else:
		printed = [claim['value']] * len(measured['values'])
	steps = [abs(ours - theirs) / claim['printed_step'] for ours, theirs in zip(measured['values'], printed)]
	worst = max(steps)
	# The tiny margin only absorbs floating point noise at an exact half step
	verdict = 'reproduced' if worst <= 0.5 + 1e-9 else 'near miss' if worst <= 2 + 1e-9 else 'not reproduced'
	rows.append({'id': claim['id'], 'printed': printed, 'ours': measured['values'], 'worst_miss_in_steps': worst,
		'verdict': verdict, 'detail': {key: value for key, value in measured.items() if key != 'values'}})

counts = {verdict: sum(row['verdict'] == verdict for row in rows) for verdict in ('reproduced', 'near miss', 'not reproduced')}
(ROOT / 'runs' / 'out' / 'score.json').write_text(json.dumps({'counts': counts, 'rows': rows, 'secondary': secondary,
	'slices': slices, 'pairs': pair_rows}, indent=1), encoding='utf-8')

print(counts)
for row in rows:
	ours = ' / '.join(f'{value:.5f}' for value in row['ours'])
	errors = row['detail'].get('batch_error_median_p84_p16')
	note = ' | mc ' + ' / '.join(f'{error:.4f}' for error in errors) if errors else ''
	print(f"{row['verdict']:15} {row['id']:28} printed {row['printed']} ours {ours} ({row['worst_miss_in_steps']:.2f} steps){note}")
print('\nsecondary', json.dumps(secondary))
for row in slices:
	print({key: value for key, value in row.items() if key != 'file'})
for label, row in pair_rows.items():
	print(label, row)
