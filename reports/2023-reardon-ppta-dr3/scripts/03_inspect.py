# Prints shapes, types and column names only, no posterior values
# allow_pickle stays off, so an object array raises an error and nothing in it runs
from pathlib import Path

import numpy as np

CHAINS = Path(__file__).resolve().parent.parent / 'data' / 'repo' / 'analysis_codes' / 'data' / 'all' / 'chains'

for path in sorted(CHAINS.rglob('*.npy')):
	try:
		array = np.load(path, mmap_mode='r', allow_pickle=False)
	except ValueError as error:
		print(path.name, 'NOT A PLAIN ARRAY:', error)
		continue
	names_path = path.with_name(path.name.replace('chain_', '', 1).replace('.npy', '_pars.txt'))
	line = f'{path.relative_to(CHAINS).as_posix()} {array.shape} {array.dtype}'
	if names_path.exists():
		names = names_path.read_text(encoding='utf-8').split()
		common = [name for name in names if 'gw' in name or name == 'nmodel']
		line += f' | {len(names)} names, common: {common}'
	print(line)
