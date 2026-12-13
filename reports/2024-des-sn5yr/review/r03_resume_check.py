# Review check: which trailing stretch of each emcee chain matches the acceptance fraction cosmosis wrote at the end
# cosmosis writes the ensemble acceptance of the last process only, so a match on the last K steps suggests a resumed run of K steps
# Run: nice -n 19 python -P review/r03_resume_check.py
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
FILES = ['flcdm/flcdm_SN_emcee.txt', 'lcdm/lcdm_SN_emcee.txt', 'fwcdm/fwcdm_SN_emcee.txt', 'fw0wacdm/fw0wacdm_SN_emcee.txt',
	'flcdm/flcdm_SN+planck_emcee.txt', 'lcdm/lcdm_SN+planck_emcee.txt', 'fwcdm/fwcdm_SN+planck_emcee.txt', 'fw0wacdm/fw0wacdm_SN+planck_emcee.txt']

for name in FILES:
	names, walkers, final = None, None, None
	text = (CHAINS / name).read_text(encoding='utf-8').splitlines()
	for line in text:
		if line.startswith('#'):
			if names is None:
				names = line[1:].split('\t')
			elif line.startswith('#walkers='):
				walkers = int(line.split('=')[1])
			elif line.startswith('#mean_acceptance_fraction='):
				final = float(line.split('=')[1])
	data = np.array([[float(v) for v in line.split()] for line in text if line and not line.startswith('#')])
	params = [i for i, n in enumerate(names) if n.startswith('cosmological_parameters--')]
	steps = len(data) // walkers
	block = data[:, params].reshape(steps, walkers, len(params))
	moved = np.any(block[1:] != block[:-1], axis=2)  # moved[t] = walker moved at step t+1
	accepted_per_step = moved.sum(axis=1)
	matches = []
	for k in range(10, steps, 10):
		value = accepted_per_step[-k:].sum() / (k * walkers)
		if abs(value - final) < 5e-10:
			matches.append(k)
	whole = accepted_per_step.sum() / ((steps - 1) * walkers)
	print(f'{name:38} steps {steps:6d} final {final:.6f} whole-file {whole:.6f} | trailing step counts that match exactly: {matches[:6]}')
