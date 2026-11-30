# Reads the total factorized-likelihood histogram from the paper's figure (the 2.0 pt curve). Post hoc
# The axis frame is found from the curve with the full x range, and the integral has to come out at 1,
# which checks the calibration. Axes set by the authors' script: x from -20 to -11, log10 y from -9 to 1
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
curves = json.loads((ROOT / 'runs' / 'out' / 'factor_curves.json').read_text())
for curve in curves:
	curve['points'] = np.array(curve['points'])
total = next(curve['points'] for curve in curves if abs(curve['width'] - 2.0) < 1e-6)
wide = [curve['points'] for curve in curves if len(curve['points']) > 100]
x_low = min(points[:, 0].min() for points in wide)
x_high = max(points[:, 0].max() for points in wide)
print('x range of the long curves', x_low, x_high, '| total', total[:, 0].min(), total[:, 0].max())
print('y values at the frame:', sorted({round(float(points[:, 1].min()), 2) for points in wide})[:4], max(points[:, 1].max() for points in wide))

bin_width = 9 / 110
edges_x = np.linspace(x_low, x_high, 111)
step = edges_x[1] - edges_x[0]
print('bin width in points', round(step, 4), '| total vertices on a bin edge:',
	int(sum(np.min(np.abs(edges_x - x)) < 0.05 for x in total[:, 0])), 'of', len(total))

# One height per bin: the horizontal segments of the step line
heights_points = np.full(110, np.nan)
for (x1, y1), (x2, y2) in zip(total[:-1], total[1:]):
	if abs(y1 - y2) < 0.01 and abs(x1 - x2) > step / 2:
		first = int(round((min(x1, x2) - x_low) / step))
		last = int(round((max(x1, x2) - x_low) / step))
		heights_points[first:last] = y1
print('bins read', int(np.isfinite(heights_points).sum()), 'of 110')
print('raw heights of the top bins (pt):', {round(-20 + (i + 0.5) * bin_width, 3): round(float(heights_points[i]), 3)
	for i in np.argsort(-np.nan_to_num(heights_points))[:7]})
(ROOT / 'runs' / 'out' / 'factor_total_points.json').write_text(json.dumps(heights_points.tolist()))

# The clip rectangle in the PDF gives the axis frame, and its y range spans log10 density from -9 to 1
FRAME_BOTTOM = 39.995981
FRAME_TOP = 338.540751
density = np.nan_to_num(10 ** ((heights_points - FRAME_BOTTOM) / ((FRAME_TOP - FRAME_BOTTOM) / 10) - 9))
edges = np.linspace(-20, -11, 111)
centres = (edges[1:] + edges[:-1]) / 2
mass = density * bin_width
print('integral', mass.sum(), '| mass below -14.6818', mass[edges[1:] <= -14.68].sum())
cumulative = np.concatenate(([0], np.cumsum(mass))) / mass.sum()
rising = np.flatnonzero((cumulative > 1e-6) & (cumulative < 1 - 1e-6))
part = slice(rising[0] - 1, rising[-1] + 2)
low, median, high = np.interp([0.16, 0.5, 0.84], cumulative[part], edges[part])
print(f'median {median:.4f} +{high - median:.4f} -{median - low:.4f} | log10 B {np.log10(1 / 9 / density[centres < -16.5].mean()):.3f}')
