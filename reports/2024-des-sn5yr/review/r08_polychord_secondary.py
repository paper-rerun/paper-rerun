# Review check: the declared polychord_sn secondary reading scored against the printed table, from score.json
# Run: python -I review/r08_polychord_secondary.py
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
score = json.loads((ROOT / 'runs' / 'out' / 'score.json').read_text())
claims = {c['id']: c for c in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary']}
tally = {'R': 0, 'NM': 0, 'NR': 0}
for row in score['rows']:
	if row['sampler'] != 'emcee' or not row.get('polychord'):
		continue
	worst = max(abs(a - b) / s for a, b, s in zip(row['polychord'], row['printed'], claims[row['id']]['steps']))
	verdict = 'R' if worst <= 0.5 + 1e-9 else 'NM' if worst <= 2 + 1e-9 else 'NR'
	tally[verdict] += 1
	print(f"{row['id']:32} polychord worst {worst:6.2f} {verdict}")
print(tally)
