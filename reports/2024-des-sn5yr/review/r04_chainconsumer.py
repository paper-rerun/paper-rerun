# Review check: score every frozen claim with ChainConsumer 0.34.0 'cumulative' (the real code, default smooth=3, no KDE)
# next to an independent weighted-quantile recount, and with 30% / 40% burn-in on the emcee files
# Run: nice -n 19 review/venv/Scripts/python -P review/r04_chainconsumer.py
import hashlib
import json
from pathlib import Path

import numpy as np
from chainconsumer import ChainConsumer

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
payload = (ROOT / 'claims.json').read_bytes()
assert hashlib.sha256(payload).hexdigest() == (ROOT / 'claims.sha256').read_text().split()[0]
claims = json.loads(payload)['primary']
score = {row['id']: row for row in json.loads((ROOT / 'runs' / 'out' / 'score.json').read_text())['rows']}
cache = {}


def load(name):
	if name not in cache:
		with open(CHAINS / name, encoding='utf-8') as handle:
			names = handle.readline()[1:].rstrip('\n').split('\t')
		cache[name] = (names, np.loadtxt(CHAINS / name, comments='#'))
	return cache[name]


def column(name, parameter):
	names, data = load(name)
	if parameter.startswith('derived'):
		values = 1 - data[:, names.index('cosmological_parameters--omega_m')] - data[:, names.index('cosmological_parameters--omega_k')]
	else:
		values = data[:, names.index(parameter)]
	weights = data[:, names.index('weight')] if 'weight' in names else np.ones(len(values))
	return values, weights


def plain_quantiles(values, weights):
	# Independent recount: weighted CDF at sample midpoints, linear interpolation (np.interp)
	order = np.argsort(values, kind='stable')
	v, w = values[order], weights[order]
	keep = w > 0
	v, w = v[keep], w[keep]
	cdf = (np.cumsum(w) - w / 2) / w.sum()
	low, mid, high = np.interp([0.15865, 0.5, 0.84135], cdf, v)
	return [mid, high - mid, mid - low]


def chainconsumer_quantiles(values, weights):
	consumer = ChainConsumer()
	consumer.add_chain(values[:, None], parameters=['x'], weights=weights)
	consumer.configure(statistics='cumulative', summary_area=0.6827)
	low, mid, high = consumer.analysis.get_summary()['x']
	return [mid, high - mid, mid - low]


def judge(ours, claim):
	printed = [claim['median'], claim['plus'], claim['minus']]
	worst = max(abs(a - b) / s for a, b, s in zip(ours, printed, claim['steps']))
	return worst, 'R' if worst <= 0.5 + 1e-9 else 'NM' if worst <= 2 + 1e-9 else 'NR'


tally = {}
print(f"{'claim':40} {'frozen(score.json)':>18} {'recount':>9} {'CC0.34':>14} {'CC burn30':>14} {'CC burn40':>14}")
for claim in claims:
	values, weights = column(claim['file'], claim['parameter'])
	recount = plain_quantiles(values, weights)
	stored = score[claim['id']]
	assert max(abs(a - b) for a, b in zip(recount, stored['ours'])) < 1e-6 * max(1.0, abs(recount[0])), claim['id']
	cells = [judge(stored['ours'], claim), judge(recount, claim), judge(chainconsumer_quantiles(values, weights), claim)]
	if claim['sampler'] == 'emcee':
		for fraction in (0.3, 0.4):
			cut = int(len(values) * fraction)
			cells.append(judge(chainconsumer_quantiles(values[cut:], weights[cut:]), claim))
	else:
		cells += [cells[2], cells[2]]
	for label, cell in zip(('frozen', 'recount', 'cc', 'cc30', 'cc40'), cells):
		tally.setdefault(label, {'R': 0, 'NM': 0, 'NR': 0})[cell[1]] += 1
	print(f"{claim['id']:40} " + ' '.join(f'{w:9.2f} {v:>3}' for w, v in cells))
	cc = chainconsumer_quantiles(values, weights)
	print(f"{'':40}   printed {claim['median']:g} +{claim['plus']:g} -{claim['minus']:g} | CC {cc[0]:.4f} +{cc[1]:.4f} -{cc[2]:.4f} | recount {recount[0]:.4f} +{recount[1]:.4f} -{recount[2]:.4f}")
print(json.dumps(tally))
