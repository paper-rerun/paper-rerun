# Checks new findings from the blind recount, and the factorized-likelihood lead from the review, with separate code
# Post hoc, so the score does not change
import json
import re
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CODES = ROOT / 'data' / 'repo' / 'analysis_codes'
CHAINS = CODES / 'data' / 'all' / 'chains'

print('1. N_comp')
body = (ROOT / 'paper' / 'body.txt').read_text(encoding='utf-8')
sentence = next(line for line in body.splitlines() if 'N_{\\rm comp}' in line)
start = sentence.index('$N_{\\rm comp}')
print('  paper:', sentence[start:start + 175])
print('  6605 / 240 =', 6605 / 240, '-> floor', 6605 // 240)
for name in ('commonNoise.py', 'ppta_dr3_models.py', 'ppta_dr3_utils.py', 'singlePsrNoise.py'):
	path = CODES / name
	if path.exists():
		for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
			if '240' in line and ('Tspan' in line or 'comp' in line.lower() or 'nfreq' in line.lower()):
				print(f'  {name}:{number}: {line.strip()[:150]}')

print('\n2. Does ppta_dr3_utils.py compile?')
try:
	compile((CODES / 'ppta_dr3_utils.py').read_text(encoding='utf-8'), 'ppta_dr3_utils.py', 'exec')
	print('  yes')
except SyntaxError as error:
	print('  no:', type(error).__name__, error.msg, 'line', error.lineno)

print('\n3. Rows of the first 9 yr window above -14.69')
samples = np.load(sorted((CHAINS / 'slice_9yr').glob('*.npy'))[0], allow_pickle=False)
above = np.flatnonzero(samples >= -14.69)
print('  rows', len(above), 'of', len(samples), 'at', above.tolist(), 'distinct values', len(np.unique(samples[above])))

print('\n4. Windows the script flags as measurements, by midpoint')
for row in json.loads((ROOT / 'runs' / 'out' / 'score.json').read_text())['slices']:
	if 2010 <= row['mid_year'] < 2014:
		print(f"  {row['window']} yr, midpoint {row['mid_year']:.2f}: {'limit' if row['is_limit'] else 'measurement'}")

print('\n5. Factorized likelihood from the vector figure')
raw = (ROOT / 'paper' / 'src' / 'all_factorlike_GWB.pdf').read_bytes()
TOKEN = re.compile(r'(-?\d*\.?\d+) (-?\d*\.?\d+) ([ml])\b|(-?\d*\.?\d+) w\b|\b(S|f|B|n|h)\b')
curves = []
for match in re.finditer(rb'stream\r?\n(.*?)endstream', raw, re.S):
	try:
		text = zlib.decompressobj().decompress(match.group(1)).decode('latin-1')
	except zlib.error:
		continue
	points, width = [], None
	for token in TOKEN.finditer(text):
		if token.group(3) == 'm':
			points = [(float(token.group(1)), float(token.group(2)))]
		elif token.group(3) == 'l':
			points.append((float(token.group(1)), float(token.group(2))))
		elif token.group(4):
			width = float(token.group(4))
		elif token.group(5):
			if len(points) > 4:
				curves.append((width, np.array(points), len(text)))
			points = []
sizes = sorted(((len(points), width) for width, points, _ in curves), reverse=True)
print('  curves with over 4 points:', len(curves), 'largest (points, line width):', sizes[:6])
(ROOT / 'runs' / 'out' / 'factor_curves.json').write_text(json.dumps([
	{'width': width, 'points': points.tolist()} for width, points, _ in curves]), encoding='utf-8')
