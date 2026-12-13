# Review check: fine burn-in scan (0-60% in 1% steps) for the 17 emcee claims with the frozen estimator and ChainConsumer 0.34,
# and the Monte Carlo error of each emcee claim in printed steps from the effective sample size (emcee tau recipe)
# Run: nice -n 19 review/venv/Scripts/python -P review/r05_burn_fine.py
import json
from pathlib import Path

import numpy as np
from chainconsumer import ChainConsumer

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
claims = [c for c in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary'] if c['sampler'] == 'emcee']
cache = {}


def load(name):
	if name not in cache:
		with open(CHAINS / name, encoding='utf-8') as handle:
			names = handle.readline()[1:].rstrip('\n').split('\t')
			walkers = None
			for line in handle:
				if line.startswith('#walkers='):
					walkers = int(line.split('=')[1])
					break
		cache[name] = (names, np.loadtxt(CHAINS / name, comments='#'), walkers)
	return cache[name]


def values_of(claim):
	names, data, walkers = load(claim['file'])
	if claim['parameter'].startswith('derived'):
		return 1 - data[:, names.index('cosmological_parameters--omega_m')] - data[:, names.index('cosmological_parameters--omega_k')], walkers
	return data[:, names.index(claim['parameter'])], walkers


def frozen(values):
	ordered = np.sort(values)
	cdf = (np.arange(len(ordered)) + 0.5) / len(ordered)
	low, mid, high = np.interp([0.15865, 0.5, 0.84135], cdf, ordered)
	return [mid, high - mid, mid - low]


def consumer(values):
	cc = ChainConsumer()
	cc.add_chain(values[:, None], parameters=['x'])
	cc.configure(statistics='cumulative', summary_area=0.6827)
	low, mid, high = cc.analysis.get_summary()['x']
	return [mid, high - mid, mid - low]


def worst(ours, claim):
	return max(abs(a - b) / s for a, b, s in zip(ours, [claim['median'], claim['plus'], claim['minus']], claim['steps']))


def tau_of(steps_by_walkers):
	acfs = []
	for w in range(steps_by_walkers.shape[1]):
		x = steps_by_walkers[:, w] - steps_by_walkers[:, w].mean()
		n = 1 << (2 * len(x) - 1).bit_length()
		f = np.fft.fft(x, n=n)
		acf = np.fft.ifft(f * np.conjugate(f))[:len(x)].real
		acfs.append(acf / acf[0])
	taus = 2.0 * np.cumsum(np.mean(acfs, axis=0)) - 1.0
	window = np.arange(len(taus)) < 5.0 * taus
	return float(taus[np.argmin(window)] if not window.all() else taus[-1])


fractions = [i / 100 for i in range(0, 61)]
table = {'frozen': np.zeros((len(claims), len(fractions))), 'cc': np.zeros((len(claims), len(fractions)))}
for i, claim in enumerate(claims):
	values, walkers = values_of(claim)
	for j, fraction in enumerate(fractions):
		cut = int(len(values) * fraction)
		cut -= cut % walkers
		table['frozen'][i, j] = worst(frozen(values[cut:]), claim)
		table['cc'][i, j] = worst(consumer(values[cut:]), claim)
for label in ('frozen', 'cc'):
	print(f'\n{label}: per burn-in fraction, claims within 0.5 step (of 17) and worst miss')
	line = []
	for j, fraction in enumerate(fractions):
		column = table[label][:, j]
		line.append(f'{int(fraction * 100)}%:{int(np.sum(column <= 0.5 + 1e-9))}/{column.max():.2f}')
	for start in range(0, len(line), 10):
		print('   ' + '  '.join(line[start:start + 10]))
	all_within = [int(f * 100) for j, f in enumerate(fractions) if table[label][:, j].max() <= 0.65]
	print('   fractions where all 17 are within 0.65 step:', all_within)

print('\nMonte Carlo error of each emcee claim with 0% and 40% cut, in printed steps (median, +, -), from n_eff = rows / tau')
rng = np.random.default_rng(20261213)
for claim in claims:
	values, walkers = values_of(claim)
	out = []
	for fraction in (0.0, 0.4):
		steps = len(values) // walkers
		start = int(steps * fraction)
		block = values[:steps * walkers].reshape(steps, walkers)[start:]
		tau = tau_of(block)
		n_eff = block.size / tau
		# Standard error of the three quantiles for n_eff independent draws, by bootstrap of an iid resample of size n_eff
		flat = block.ravel()
		boots = np.array([frozen(rng.choice(flat, size=max(int(n_eff), 10), replace=True)) for _ in range(200)])
		errors = boots.std(axis=0) / np.array(claim['steps'])
		out.append(f'cut {int(fraction * 100):2d}%: tau {tau:6.1f} n_eff {n_eff:7.0f} se {errors[0]:.2f}/{errors[1]:.2f}/{errors[2]:.2f}')
	print(f"{claim['id']:30} " + ' | '.join(out))
