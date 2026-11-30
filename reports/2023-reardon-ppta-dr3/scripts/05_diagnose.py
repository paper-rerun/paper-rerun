# Post-hoc checks on the claims that missed. Nothing here changes the frozen score
import ast
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CODES = ROOT / 'data' / 'repo' / 'analysis_codes'
CHAINS = CODES / 'data' / 'all' / 'chains'
PAIRWISE = CODES / 'pairwise'


def show(label, values):
	low, median, high = np.percentile(values, [16, 50, 84])
	print(f'  {label}: {median:.4f} +{high - median:.4f} -{median - low:.4f} (n {len(values)})')


def hdi(values, mass=0.68):
	ordered = np.sort(values)
	inside = int(np.ceil(mass * len(ordered)))
	start = int(np.argmin(ordered[inside - 1:] - ordered[:len(ordered) - inside + 1]))
	return ordered[start], ordered[start + inside - 1]


print('1. 6 yr windows against the printed 2.7 +0.8 -0.7')
for path in sorted((CHAINS / 'slice_6yr').glob('*.npy'))[-3:]:
	samples = np.load(path, allow_pickle=False)
	amplitude = 10.0 ** samples * 1e15
	print(' ', path.name[35:46], 'share below 10^-16.5:', round(float((samples < -16.5).mean()), 4))
	show('equal-tailed, A', amplitude)
	show('only log10 A > -16, A', amplitude[samples > -16])
	show('only log10 A > -15, A', amplitude[samples > -15])
	for name, values, convert in (('A', amplitude, lambda x: x), ('log10 A', samples, lambda x: 10 ** x * 1e15)):
		low, high = (convert(edge) for edge in hdi(values))
		print(f'  HDI in {name}: {low:.3f} to {high:.3f}, around the median +{high - np.median(amplitude):.3f} -{np.median(amplitude) - low:.3f}')
	weights = 10.0 ** samples
	order = np.argsort(samples)
	cumulative = np.cumsum(weights[order]) / weights.sum()
	low, median, high = (amplitude[order][np.searchsorted(cumulative, level)] for level in (0.16, 0.5, 0.84))
	print(f'  uniform prior in A: {median:.3f} +{high - median:.3f} -{median - low:.3f}')
	for number, block in enumerate(np.array_split(samples, 5)):
		show(f'fifth {number}, A', 10.0 ** block * 1e15)

print('\n2. Hypermodel chain with free index')
name = 'commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440'
chain = np.load(CHAINS / f'chain_{name}.npy', allow_pickle=False)
names = (CHAINS / f'{name}_pars.txt').read_text(encoding='utf-8').split()
model = chain[:, names.index('nmodel')]
print('  nmodel range', model.min(), model.max())
for group in ('nocorr', 'hd'):
	column = chain[:, names.index(f'gw_pl_{group}_freegam_gamma')]
	show(f'{group} gamma, nmodel > 0.5', column[model > 0.5])
	show(f'{group} gamma, nmodel < 0.5', column[model < 0.5])
	show(f'{group} gamma, all rows', column)
hd_rows = model > 0.5
print('  switches between models:', int((hd_rows[1:] != hd_rows[:-1]).sum()))
random = np.random.default_rng(1)
for blocks in (10, 20, 40):
	parts = [(part.sum(), len(part)) for part in np.array_split(hd_rows, blocks)]
	draws = []
	for _ in range(4000):
		picked = random.integers(0, blocks, blocks)
		hd = sum(parts[i][0] for i in picked)
		draws.append(hd / (sum(parts[i][1] for i in picked) - hd))
	print(f'  block bootstrap of the Bayes factor, {blocks} blocks: 2.5/50/97.5%', np.round(np.percentile(draws, [2.5, 50, 97.5]), 3))
for other in ('commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440_BE_BE2',):
	extra = np.load(CHAINS / f'chain_{other}.npy', allow_pickle=False)
	extra_names = (CHAINS / f'{other}_pars.txt').read_text(encoding='utf-8').split()
	selected = extra[:, extra_names.index('nmodel')] > 0.5
	show('BayesEphem run, HD gamma', extra[selected, extra_names.index('gw_pl_hd_freegam_gamma')])
	print('  BayesEphem run, Bayes factor', round(float(selected.sum() / (~selected).sum()), 3))

print('\n3. n_eff from different widths')
tree = ast.parse((PAIRWISE / 'correlations_utils_ipta.py').read_text(encoding='utf-8'))
pulsars = next(ast.literal_eval(node.value) for node in ast.walk(tree) if isinstance(node, ast.Assign)
	and getattr(node.targets[0], 'id', '') == 'psrnames' and isinstance(node.value, ast.List))
positions = json.loads((PAIRWISE / 'positions.json').read_text())
norms = [np.linalg.norm(positions[name]) for name in pulsars]
print('  pulsars', len(pulsars), 'position norms', min(norms), max(norms))


def effective(widths):
	inverse = np.array(widths) ** -2.0
	return inverse.sum() ** 2 / (inverse ** 2).sum()


for prefix in ('corr_hd_reweight_more1713', 'corr_hd_fixA'):
	for bandwidth in ('0.274', 'silverman'):
		half, deviation = [], []
		for number in range(1, 436):
			with np.load(PAIRWISE / 'corr_chains' / f'{number}_{prefix}_gaussian_{bandwidth}.npz', allow_pickle=False) as stored:
				x, density = stored['arr_1'].squeeze(), stored['arr_0'].squeeze()
			inside = np.abs(x) <= 1
			x, density = x[inside], density[inside]
			cumulative = np.concatenate(([0], np.cumsum((density[1:] + density[:-1]) / 2 * np.diff(x))))
			low, high = np.interp([0.16, 0.84], cumulative / cumulative[-1], x)
			half.append((high - low) / 2)
			mean = np.average(x, weights=density)
			deviation.append(np.sqrt(np.average((x - mean) ** 2, weights=density)))
		half, deviation = np.array(half), np.array(deviation)
		line = f'  {prefix} {bandwidth}: half-width {effective(half):.1f}, sd {effective(deviation):.1f}, half-width range {half.min():.3f} to {half.max():.3f}'
		if bandwidth == '0.274':
			# Rough only: a Gaussian kernel adds its variance, if truncation at +-1 is ignored
			narrower = np.sqrt(np.maximum(half ** 2 - 0.274 ** 2, 1e-6))
			line += f', kernel taken out (rough) {effective(narrower):.1f}, smallest {narrower.min():.3f}'
		print(line)

print('\n4. Name lists that do not fit their chain')
for base in ('commonNoise_pl_nocorr_freegam_DE421_BE', 'commonNoise_pl_nocorr_freegam_DE438_BE'):
	chain = np.load(CHAINS / f'chain_{base}.npy', allow_pickle=False)
	names = (CHAINS / f'{base}_pars.txt').read_text(encoding='utf-8').split()
	reference = (CHAINS / f'{base}_BE2_pars.txt').read_text(encoding='utf-8').split()
	print(' ', base, chain.shape, 'names', len(names), 'unique', len(set(names)))
	print('   in this list and not in BE_BE2:', [n for n in names if n not in reference])
	print('   in BE_BE2 and not in this list:', [n for n in reference if n not in names])
	print('   same order once those are dropped:', [n for n in names if n in reference] == [n for n in reference if n in names])
	for label, listing in (('own list', names), ('BE_BE2 list', reference)):
		for parameter in ('gw_pl_nocorr_freegam_gamma', 'gw_pl_nocorr_freegam_log10_A', 'nmodel'):
			index = listing.index(parameter)
			if index < chain.shape[1]:
				show(f'{label}: {parameter} at column {index}', chain[:, index])
			else:
				print(f'  {label}: {parameter} at column {index}, past the {chain.shape[1]} columns')
