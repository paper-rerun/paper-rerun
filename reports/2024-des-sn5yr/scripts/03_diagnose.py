# Post-hoc: the 30% burn-in score, and the length and drift of each emcee chain. Nothing here changes the score
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
score = json.loads((ROOT / 'runs' / 'out' / 'score.json').read_text())
claims = {c['id']: c for c in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary']}

counts = {'reproduced': 0, 'near miss': 0, 'not reproduced': 0}
for row in score['rows']:
	values = row.get('burn30') or row['ours']
	worst = max(abs(a - b) / s for a, b, s in zip(values, row['printed'], claims[row['id']]['steps']))
	verdict = 'reproduced' if worst <= 0.5 + 1e-9 else 'near miss' if worst <= 2 + 1e-9 else 'not reproduced'
	counts[verdict] += 1
	if verdict != row['verdict']:
		print(f"burn30 changes {row['id']}: {row['verdict']} -> {verdict}")
print('score with 30% burn-in on emcee:', counts)

print('\nemcee files: rows, header walkers/samples, and omega_m median by tenth of the file')
seen = set()
for claim in claims.values():
	if claim['sampler'] != 'emcee' or claim['file'] in seen:
		continue
	seen.add(claim['file'])
	path = ROOT / 'data' / 'chains' / claim['file']
	header = {}
	names, values = None, []
	for line in path.read_text(encoding='utf-8').splitlines():
		if line.startswith('#'):
			if names is None:
				names = line[1:].split('\t')
			elif '=' in line and not line.startswith('##'):
				key, _, value = line[1:].partition('=')
				header[key.strip()] = value.strip()
			continue
		if line.strip():
			values.append(float(line.split()[names.index('cosmological_parameters--omega_m')]))
	tenths = []
	for i in range(10):
		part = sorted(values[i * len(values) // 10:(i + 1) * len(values) // 10])
		tenths.append(round(part[len(part) // 2], 4))
	walkers = int(header.get('walkers', 0) or 0)
	print(f"{claim['file']:38} rows {len(values):7d} walkers {walkers} samples {header.get('samples')} -> steps {len(values) // max(walkers, 1)}")
	print('   medians by tenth:', tenths)
