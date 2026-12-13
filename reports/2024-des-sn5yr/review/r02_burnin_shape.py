# Review check: how long each emcee chain takes to reach its stationary log-posterior, and per-walker acceptance
# Run: nice -n 19 python -P review/r02_burnin_shape.py
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
FILES = ['flcdm/flcdm_SN_emcee.txt', 'lcdm/lcdm_SN_emcee.txt', 'fwcdm/fwcdm_SN_emcee.txt', 'fw0wacdm/fw0wacdm_SN_emcee.txt',
	'flcdm/flcdm_SN+planck_emcee.txt', 'lcdm/lcdm_SN+planck_emcee.txt', 'fwcdm/fwcdm_SN+planck_emcee.txt', 'fw0wacdm/fw0wacdm_SN+planck_emcee.txt']

for name in FILES:
	names, walkers = None, None
	with open(CHAINS / name, encoding='utf-8') as handle:
		for line in handle:
			if not line.startswith('#'):
				break
			if names is None:
				names = line[1:].rstrip('\n').split('\t')
			elif line.startswith('#walkers='):
				walkers = int(line.split('=')[1])
	data = np.loadtxt(CHAINS / name, comments='#')
	steps = len(data) // walkers
	block = data.reshape(steps, walkers, len(names))
	post = block[:, :, names.index('post')]
	params = [i for i, n in enumerate(names) if n.startswith('cosmological_parameters--')]
	om = block[:, :, names.index('cosmological_parameters--omega_m')]
	# Stationary level: median log-post of the last half; burn-in ends when the running median of the walkers reaches it minus 1
	level = np.median(post[steps // 2:])
	walker_median = np.median(post, axis=1)
	reached = int(np.argmax(walker_median >= level - 1.0))
	moved = np.any(block[1:, :, params] != block[:-1, :, params], axis=2)
	per_walker_accept = moved.mean(axis=0)
	tenths = [round(float(np.median(post[i * steps // 10:(i + 1) * steps // 10])), 1) for i in range(10)]
	print(f'{name:38} steps {steps:6d} | log-post median by tenth {tenths}')
	print(f'{"":38} median walker log-post reaches stationary level - 1 at step {reached} ({100 * reached / steps:.1f}% of the chain)'
		f' | start spread of omega_m {om[0].std():.4f}, final {om[-1].std():.4f} | acceptance min {per_walker_accept.min():.3f} max {per_walker_accept.max():.3f}')
	if name.startswith('lcdm/lcdm_SN+planck'):
		odd = int(np.argmin(np.median(om[-70:], axis=0)))
		print(f'{"":38} lowest walker {odd}: acceptance {per_walker_accept[odd]:.3f}, omega_m first/last {om[0, odd]:.4f} {om[-1, odd]:.4f}, log-post last {post[-1, odd]:.1f} vs median {np.median(post[-1]):.1f}')
		keep = [w for w in range(walkers) if w != odd]
		sub = om[int(steps * 0.4):, keep]
		half = sub.shape[0] // 2
		parts = np.concatenate([sub[:half], sub[half:2 * half]], axis=1)
		n = parts.shape[0]
		within = parts.var(axis=0, ddof=1).mean()
		between = n * parts.mean(axis=0).var(ddof=1)
		print(f'{"":38} split-Rhat omega_m, last 60%, without that walker: {np.sqrt(((n - 1) / n * within + between / n) / within):.3f}')
		print(f'{"":38} start point of walker 0: ' + ', '.join(f'{names[i].split("--")[1]}={block[0, 0, i]:.4g}' for i in params))
