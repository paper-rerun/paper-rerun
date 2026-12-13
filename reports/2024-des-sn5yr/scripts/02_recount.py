# Downloads the chains the claims need at tag 1.3 (each checked against its git blob hash), then scores them
import hashlib
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMIT = 'e3493cb3b9505fc1f3f392d887364b50dae21439'
REPOSITORY = 'des-science/DES-SN5YR'
CHAINS = ROOT / 'data' / 'chains'

payload = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(payload).hexdigest() != (ROOT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
claims = json.loads(payload)['primary']

with urllib.request.urlopen(f'https://api.github.com/repos/{REPOSITORY}/git/trees/{COMMIT}?recursive=1', timeout=60) as response:
	tree = {entry['path']: entry for entry in json.load(response)['tree'] if entry['type'] == 'blob'}

wanted = sorted({claim['file'] for claim in claims})
# Secondary reading: the PolyChord SN-only and SN+Planck files next to the emcee ones
wanted += sorted({claim['file'].replace('_emcee.txt', '.txt') for claim in claims if claim['sampler'] == 'emcee'})
manifest = []
for name in wanted:
	entry = tree['5_COSMOLOGY/chains/' + name]
	target = CHAINS / name
	if not target.exists():
		url = f'https://raw.githubusercontent.com/{REPOSITORY}/{COMMIT}/' + urllib.parse.quote(entry['path'])
		with urllib.request.urlopen(url, timeout=300) as response:
			content = response.read()
		target.parent.mkdir(parents=True, exist_ok=True)
		target.write_bytes(content)
	content = target.read_bytes()
	if hashlib.sha1(b'blob %d\0' % len(content) + content).hexdigest() != entry['sha']:
		raise SystemExit(f'hash mismatch: {name}')
	manifest.append({'path': entry['path'], 'bytes': len(content), 'git_blob_sha1': entry['sha']})
(ROOT / 'data' / 'manifest.json').write_text(json.dumps({'commit': COMMIT, 'files': manifest}, indent=1), encoding='utf-8')
print(len(manifest), 'files match their git hash')

cache = {}


def load(name):
	if name not in cache:
		names, rows = None, []
		for line in (CHAINS / name).read_text(encoding='utf-8').splitlines():
			if line.startswith('#'):
				if names is None:
					names = line[1:].split('\t')
				continue
			if line.strip():
				rows.append([float(value) for value in line.split()])
		if any(len(row) != len(names) for row in rows):
			raise SystemExit(f'{name}: ragged rows')
		cache[name] = (names, rows)
	return cache[name]


def column(name, parameter):
	names, rows = load(name)
	if parameter.startswith('derived'):
		m, k = names.index('cosmological_parameters--omega_m'), names.index('cosmological_parameters--omega_k')
		values = [1 - row[m] - row[k] for row in rows]
	else:
		values = [row[names.index(parameter)] for row in rows]
	weights = [row[names.index('weight')] for row in rows] if 'weight' in names else [1.0] * len(rows)
	return values, weights


def quantiles(values, weights, levels=(0.15865, 0.5, 0.84135)):
	"""Weighted quantiles by linear interpolation of the cumulative distribution at sample midpoints"""
	pairs = sorted((value, weight) for value, weight in zip(values, weights) if weight > 0)
	total = sum(weight for _, weight in pairs)
	cumulative, running = [], 0.0
	for _, weight in pairs:
		cumulative.append((running + weight / 2) / total)
		running += weight
	out = []
	for level in levels:
		if level <= cumulative[0]:
			out.append(pairs[0][0])
			continue
		for index in range(1, len(pairs)):
			if cumulative[index] >= level:
				fraction = (level - cumulative[index - 1]) / (cumulative[index] - cumulative[index - 1])
				out.append(pairs[index - 1][0] + fraction * (pairs[index][0] - pairs[index - 1][0]))
				break
		else:
			out.append(pairs[-1][0])
	low, median, high = out
	return [median, high - median, median - low]


rows = []
for claim in claims:
	values, weights = column(claim['file'], claim['parameter'])
	ours = quantiles(values, weights)
	printed = [claim['median'], claim['plus'], claim['minus']]
	misses = [abs(a - b) / step for a, b, step in zip(ours, printed, claim['steps'])]
	worst = max(misses)
	verdict = 'reproduced' if worst <= 0.5 + 1e-9 else 'near miss' if worst <= 2 + 1e-9 else 'not reproduced'
	row = {'id': claim['id'], 'sampler': claim['sampler'], 'printed': printed, 'ours': ours, 'miss_in_steps': misses,
		'verdict': verdict, 'n_rows': len(values), 'effective_weight_rows': sum(1 for w in weights if w > 0)}
	if claim['sampler'] == 'emcee':
		cut = len(values) * 3 // 10
		row['burn30'] = quantiles(values[cut:], weights[cut:])
		blocks = [quantiles(values[i * len(values) // 10:(i + 1) * len(values) // 10], [1.0] * (len(values) // 10)) for i in range(10)]
		row['block_sd'] = [math.sqrt(sum((b[j] - sum(x[j] for x in blocks) / 10) ** 2 for b in blocks) / 9) / math.sqrt(10) for j in range(3)]
		poly = claim['file'].replace('_emcee.txt', '.txt')
		if not claim['parameter'].startswith('derived') or True:
			try:
				pv, pw = column(poly, claim['parameter'])
				row['polychord'] = quantiles(pv, pw)
			except ValueError:
				row['polychord'] = None
	rows.append(row)

counts = {}
for group in ('emcee', 'polychord'):
	counts[group] = {v: sum(r['verdict'] == v and r['sampler'] == group for r in rows) for v in ('reproduced', 'near miss', 'not reproduced')}
counts['all'] = {v: sum(r['verdict'] == v for r in rows) for v in ('reproduced', 'near miss', 'not reproduced')}
(ROOT / 'runs' / 'out' / 'score.json').write_text(json.dumps({'counts': counts, 'rows': rows}, indent=1), encoding='utf-8')
print(json.dumps(counts))
for row in rows:
	fmt = lambda triple: '/'.join(f'{v:.4f}' for v in triple) if triple else '-'
	print(f"{row['verdict']:15} {row['id']:40} printed {fmt(row['printed'])} ours {fmt(row['ours'])} steps {max(row['miss_in_steps']):.2f}"
		+ (f" | burn30 {fmt(row['burn30'])} | mc {fmt(row['block_sd'])} | poly {fmt(row.get('polychord'))}" if row['sampler'] == 'emcee' else f" | n {row['n_rows']}"))
