# Post-hoc: worst miss (in printed steps) of each emcee claim for burn-in fractions 0 to 60%
# Also a crude integrated autocorrelation time of omega_m per walker, against the paper's N/tau > 50
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
claims = [c for c in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary'] if c['sampler'] == 'emcee']
FRACTIONS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
cache = {}


def load(name):
	if name not in cache:
		names, rows, walkers = None, [], 1
		for line in (ROOT / 'data' / 'chains' / name).read_text(encoding='utf-8').splitlines():
			if line.startswith('#'):
				if names is None:
					names = line[1:].split('\t')
				elif line.startswith('#walkers='):
					walkers = int(line.split('=')[1])
				continue
			if line.strip():
				rows.append([float(v) for v in line.split()])
		cache[name] = (names, rows, walkers)
	return cache[name]


def quantiles(values):
	ordered = sorted(values)
	n = len(ordered)
	def at(level):
		position = level * n - 0.5
		low = max(0, min(n - 1, math.floor(position)))
		high = min(n - 1, low + 1)
		return ordered[low] + (position - low) * (ordered[high] - ordered[low]) if high != low else ordered[low]
	median = at(0.5)
	return [median, at(0.84135) - median, median - at(0.15865)]


print('claim'.ljust(36), ' '.join(f'{int(f * 100):>5}%' for f in FRACTIONS))
for claim in claims:
	names, rows, _ = load(claim['file'])
	if claim['parameter'].startswith('derived'):
		m, k = names.index('cosmological_parameters--omega_m'), names.index('cosmological_parameters--omega_k')
		values = [1 - r[m] - r[k] for r in rows]
	else:
		values = [r[names.index(claim['parameter'])] for r in rows]
	printed = [claim['median'], claim['plus'], claim['minus']]
	misses = []
	for fraction in FRACTIONS:
		ours = quantiles(values[int(len(values) * fraction):])
		misses.append(max(abs(a - b) / s for a, b, s in zip(ours, printed, claim['steps'])))
	print(claim['id'].ljust(36), ' '.join(f'{m:6.2f}' for m in misses))

print('\nomega_m autocorrelation per walker (rows are interleaved by walker, as cosmosis writes emcee output)')
for name in sorted({c['file'] for c in claims}):
	names, rows, walkers = load(name)
	column = [r[names.index('cosmological_parameters--omega_m')] for r in rows]
	steps = len(column) // walkers
	taus = []
	for w in range(walkers):
		series = column[w::walkers][:steps]
		mean = sum(series) / len(series)
		var = sum((x - mean) ** 2 for x in series) / len(series)
		tau, lag = 1.0, 1
		while lag < len(series) // 2:
			c = sum((series[i] - mean) * (series[i + lag] - mean) for i in range(0, len(series) - lag, max(1, len(series) // 2000))) / (len(range(0, len(series) - lag, max(1, len(series) // 2000))) * var)
			tau += 2 * c
			if lag >= 5 * tau:
				break
			lag += max(1, lag // 10)
		taus.append(tau)
	mean_tau = sum(taus) / len(taus)
	print(f'{name:38} steps {steps:6d}  mean tau about {mean_tau:7.1f}  steps/tau {steps / mean_tau:7.1f}')
