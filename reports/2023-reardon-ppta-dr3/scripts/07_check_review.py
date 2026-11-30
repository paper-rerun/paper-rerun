# Checks three findings of the adversarial review with separate code. Post hoc, so the score does not change
# 1. scores the declared 25% burn-in reading with the frozen tolerance
# 2. reads the 95% lines out of the paper's vector figure and compares them with the deposited windows
# 3. reads the factorized-likelihood total out of the paper's vector figure
import json
import re
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / 'paper' / 'src'
CHAINS = ROOT / 'data' / 'repo' / 'analysis_codes' / 'data' / 'all' / 'chains'

print('1. Burn-in reading')
score = json.loads((ROOT / 'runs' / 'out' / 'score.json').read_text())
claims = {claim['id']: claim for claim in json.loads((ROOT / 'claims.json').read_text(encoding='utf-8'))['primary']}
counts = {'reproduced': 0, 'near miss': 0, 'not reproduced': 0}
for row in score['rows']:
	cut = score['secondary'].get(row['id'] + '_burn25')
	values = row['ours'] if cut is None else cut if isinstance(cut, list) else [cut]
	worst = max(abs(a - b) for a, b in zip(values, row['printed'])) / claims[row['id']]['printed_step']
	verdict = 'reproduced' if worst <= 0.5 + 1e-9 else 'near miss' if worst <= 2 + 1e-9 else 'not reproduced'
	counts[verdict] += 1
	if verdict != row['verdict']:
		print(f"  {row['id']}: {row['verdict']} -> {verdict} {np.round(values, 4)}")
print(' ', counts)


def page_streams(path):
	"""Every Flate stream in the PDF that decompresses and draws lines"""
	raw = path.read_bytes()
	for match in re.finditer(rb'stream\r?\n(.*?)endstream', raw, re.S):
		try:
			text = zlib.decompressobj().decompress(match.group(1)).decode('latin-1')
		except zlib.error:
			continue
		if len(re.findall(r' l\n', text)) > 20:
			yield text


NUMBER = r'(-?\d+(?:\.\d+)?)'
print('\n2. Vertical two-point lines in the time-slice figure')
for text in page_streams(PAPER / 'log10_A_time_uniformul2.pdf'):
	lines = re.findall(NUMBER + ' ' + NUMBER + r' m\s+' + NUMBER + ' ' + NUMBER + r' l\s+S', text)
	vertical = [tuple(map(float, line)) for line in lines if abs(float(line[0]) - float(line[2])) < 1e-3 and abs(float(line[1]) - float(line[3])) > 1]
	print('  stream', len(text), 'lines', len(lines), 'vertical', len(vertical))
	for line in vertical:
		print('   x %.3f  y %.3f to %.3f' % (line[0], line[1], line[3]))
	horizontal = [tuple(map(float, line)) for line in lines if abs(float(line[1]) - float(line[3])) < 1e-3]
	print('   horizontal lines y:', sorted({round(line[1], 3) for line in horizontal}))

print('\n   Deposited windows without the limit flag: p2.5 and p97.5 on the authors grid')
GRID = np.linspace(-18, -11, 256)
for window, kept in ((6, range(6, 13)), (9, (3, 4, 6, 7, 8, 9))):
	for index, path in enumerate(sorted((CHAINS / f'slice_{window}yr').glob('*.npy'))):
		if index not in kept:
			continue
		samples = np.load(path, allow_pickle=False)
		reflected = np.concatenate((-36 - samples, samples, -22 - samples))
		width = 0.01 * reflected.std(ddof=1)
		# Bin finely first, which is fast and accurate because the bins are far narrower than the kernel
		heights, edges = np.histogram(reflected, bins=np.arange(-19, -9.999, 0.002))
		centres = (edges[1:] + edges[:-1]) / 2
		density = np.exp(-0.5 * ((GRID[:, None] - centres[None, :]) / width) ** 2) @ heights
		cumulative = np.cumsum(density) / density.sum()
		low, high = (GRID[np.searchsorted(cumulative, level)] for level in (0.025, 0.975))
		print(f'   {window} yr, index {index}: {low:.4f} to {high:.4f}, length {high - low:.4f}')

print('\n3. Long step paths in the factorized-likelihood figure')
for text in page_streams(PAPER / 'all_factorlike_GWB.pdf'):
	paths = re.findall(r'((?:-?[\d.]+ -?[\d.]+ [ml]\s+){100,})', text)
	print('  stream', len(text), 'long paths', len(paths), 'lengths', sorted({path.count('\n') for path in paths}))
