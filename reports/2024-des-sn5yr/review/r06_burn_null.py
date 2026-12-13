# Review check: is a best-of-seven burn-in match surprising? Null test with an independent sampler of the same posteriors:
# the deposited PolyChord SN and SN+Planck files, summarised and rounded to the printed precision, play the role of the printed table.
# Run: nice -n 19 python -P review/r06_burn_null.py
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
claims = [c for c in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary'] if c['sampler'] == 'emcee']
cache = {}


def load(name):
	if name not in cache:
		with open(CHAINS / name, encoding='utf-8') as handle:
			names = handle.readline()[1:].rstrip('\n').split('\t')
		cache[name] = (names, np.loadtxt(CHAINS / name, comments='#'))
	return cache[name]


def values(name, parameter):
	names, data = load(name)
	if parameter.startswith('derived'):
		v = 1 - data[:, names.index('cosmological_parameters--omega_m')] - data[:, names.index('cosmological_parameters--omega_k')]
	else:
		v = data[:, names.index(parameter)]
	w = data[:, names.index('weight')] if 'weight' in names else np.ones(len(v))
	return v, w


def summary(v, w):
	order = np.argsort(v)
	v, w = v[order], w[order]
	cdf = (np.cumsum(w) - w / 2) / w.sum()
	low, mid, high = np.interp([0.15865, 0.5, 0.84135], cdf, v)
	return np.array([mid, high - mid, mid - low])


fractions = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
targets = {'printed': [], 'polychord': []}
for claim in claims:
	steps = np.array(claim['steps'])
	targets['printed'].append(np.array([claim['median'], claim['plus'], claim['minus']]))
	pv, pw = values(claim['file'].replace('_emcee.txt', '.txt'), claim['parameter'])
	targets['polychord'].append(np.round(summary(pv, pw) / steps) * steps)

misses = {key: np.zeros((len(claims), len(fractions))) for key in targets}
for i, claim in enumerate(claims):
	v, w = values(claim['file'], claim['parameter'])
	for j, f in enumerate(fractions):
		cut = int(len(v) * f)
		ours = summary(v[cut:], w[cut:])
		for key in targets:
			misses[key][i, j] = np.max(np.abs(ours - targets[key][i]) / np.array(claim['steps']))
for key in targets:
	within = (misses[key] <= 0.5 + 1e-9).sum(axis=0)
	print(f'{key:10} claims within 0.5 step by fraction {dict(zip([int(f * 100) for f in fractions], within.tolist()))}'
		f' | worst by fraction {np.round(misses[key].max(axis=0), 2).tolist()}')
	print(f'{"":10} median miss by fraction {np.round(np.median(misses[key], axis=0), 2).tolist()}')
