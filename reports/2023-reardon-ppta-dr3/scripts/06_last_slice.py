# Post-hoc: do the last three 6 yr windows give 2.7 +0.8 -0.7 under the authors' KDE recipe?
# Their script stores np.percentile(draws, 15) as p16, so both lower percentiles are shown
# The linear column interpolates the grid CDF, which shows how much the coarse grid matters
from pathlib import Path

import numpy as np

CHAINS = Path(__file__).resolve().parent.parent / 'data' / 'repo' / 'analysis_codes' / 'data' / 'all' / 'chains'
GRID = np.linspace(-18, -11, 256)
print('grid step', round(GRID[1] - GRID[0], 4), 'dex, or', round((10 ** (GRID[1] - GRID[0]) - 1) * 100, 1), '% in A')

for path in sorted((CHAINS / 'slice_6yr').glob('*.npy'))[-3:]:
	samples = np.load(path, allow_pickle=False)
	reflected = np.concatenate((2 * -18 - samples, samples, 2 * -11 - samples))
	width = 0.01 * reflected.std(ddof=1)
	density = np.zeros(len(GRID))
	for part in np.array_split(reflected, len(reflected) // 20000):
		density += np.exp(-0.5 * ((GRID[:, None] - part[None, :]) / width) ** 2).sum(axis=1)
	cumulative = np.cumsum(density) / density.sum()
	print(path.name[35:46], 'kernel width', round(width, 4))
	for label, quantile in (('grid', lambda level: GRID[np.searchsorted(cumulative, level)]),
			('linear', lambda level: np.interp(level, cumulative, GRID))):
		p15, p16, p50, p84 = (10 ** quantile(level) * 1e15 for level in (0.15, 0.16, 0.50, 0.84))
		print(f'  {label}: {p50:.3f} +{p84 - p50:.3f} -{p50 - p16:.3f} with p16, -{p50 - p15:.3f} with p15')
