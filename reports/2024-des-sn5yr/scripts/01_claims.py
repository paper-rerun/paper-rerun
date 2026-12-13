# Writes and freezes the claims before any chain value is downloaded
# Read before freezing: the arXiv source (main_arxiv.tex, Table 2 macros and Section 4 with its footnote),
# the 5_COSMOLOGY README at tag 1.3, the repository listing (names and sizes), and the comment headers only
# of eight emcee chains and one PolyChord chain (parameter names, sampler, walkers, samples). No chain row.
# The triage of 30/11 saw the first lines of four chains (flcdm_SN, flcdm_SN_emcee, fwcdm_SN, fw0wacdm_SN)
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')
tex = (ROOT / 'paper' / 'src' / 'main_arxiv.tex').read_text(encoding='utf-8')
macros = dict(re.findall(r'^\\def\\(\w+)\{\$(.*?)\$\}', tex, re.M))


def parse(text):
	"""'0.352\\pm 0.017' or '0.338^{+0.016}_{-0.014}' -> centre, plus, minus and the printed steps"""
	text = text.replace('{-}', '-').replace(' ', '')
	match = re.fullmatch(r'(-?[\d.]+)\\pm(-?[\d.]+)', text)
	if match:
		centre, plus, minus = match.group(1), match.group(2), match.group(2)
	else:
		match = re.fullmatch(r'(-?[\d.]+)\^\{\+([\d.]+)\}_\{-([\d.]+)\}', text)
		if match is None:
			raise SystemExit(f'cannot parse {text}')
		centre, plus, minus = match.groups()
	step = lambda value: 10.0 ** -(len(value.split('.')[1]) if '.' in value else 0)
	return {'median': float(centre), 'plus': float(plus), 'minus': float(minus),
		'steps': [step(centre), step(plus), step(minus)], 'printed': text}


SECTIONS = {'SN': 'SN', 'SNP': 'SN+planck', 'SNBpt': 'SN+eBOSS+3x2pt', 'SNPBpt': 'planck+SN+eBOSS+3x2pt'}
MODELS = {'flcdm': ('flcdm', [('m', 'omega_m')]), 'lcdm': ('lcdm', [('m', 'omega_m'), ('k', 'omega_k')]),
	'fwcdm': ('fwcdm', [('m', 'omega_m'), ('w', 'w')]), 'fwa': ('fw0wacdm', [('m', 'omega_m'), ('w', 'w'), ('wa', 'wa')])}
EMCEE = {'SN', 'SN+planck'}

primary = []
for suffix, combination in SECTIONS.items():
	for key, (folder, parameters) in MODELS.items():
		for prefix, parameter in parameters:
			macro = f'{prefix}{key}{suffix}' if key != 'flcdm' and key != 'lcdm' else f'{prefix}{key}{suffix}'
			name = {'m': 'm', 'k': 'k', 'w': 'w', 'wa': 'wa'}[prefix] + {'flcdm': 'flcdm', 'lcdm': 'lcdm', 'fwcdm': 'fwcdm', 'fwa': 'fwa'}[key] + suffix
			if name not in macros:
				raise SystemExit(f'missing macro {name}')
			claim = parse(macros[name])
			sampler = 'emcee' if combination in EMCEE else 'polychord'
			file_name = f'{folder}/{folder}_{combination}' + ('_emcee' if sampler == 'emcee' else '') + '.txt'
			claim.update({'id': f'{folder}_{combination}_{parameter}', 'macro': name, 'file': file_name,
				'parameter': 'cosmological_parameters--' + parameter, 'sampler': sampler, 'where': 'Table 2'})
			primary.append(claim)

omega_lambda = parse(macros['llcdmSN'])
omega_lambda.update({'id': 'lcdm_SN_omega_lambda', 'macro': 'llcdmSN', 'file': 'lcdm/lcdm_SN_emcee.txt',
	'parameter': 'derived: 1 - omega_m - omega_k', 'sampler': 'emcee', 'where': 'Section 5 text'})
primary.append(omega_lambda)

claims = {
	'paper': 'DES Collaboration, The Dark Energy Survey: Cosmology Results with ~1500 New High-redshift Type Ia Supernovae Using the Full 5 yr Data Set, ApJL 973, L14 (2024), doi:10.3847/2041-8213/ad6f9f, arXiv:2401.02929',
	'source_of_values': 'Table 2 macros in the arXiv LaTeX source (version of July 2025); the journal version was not compared',
	'data': {'repository': 'https://github.com/des-science/DES-SN5YR', 'tag': '1.3',
		'commit': 'e3493cb3b9505fc1f3f392d887364b50dae21439', 'folder': '5_COSMOLOGY/chains',
		'not_main': 'main was switched to the Dovekie release on 2025-11-13'},
	'frozen_rule': {
		'chain': 'emcee files for DES-SN5YR and DES-SN5YR + Planck, as the 5_COSMOLOGY README says Table 2 comes from emcee. The BAO + 3x2pt sections have no emcee file, so their only chain, PolyChord, is used, and those 16 claims are also counted apart',
		'estimator': 'Table 2 caption: median of the marginalized posterior with 68.27% integrated uncertainties, ChainConsumer cumulative. We take the 50th percentile and the 15.865th and 84.135th percentiles, interpolated on the cumulative distribution of the samples, weighted by the weight column in PolyChord files and unweighted in emcee files',
		'burn_in': 'none: every row as deposited. Neither the paper nor the headers state a burn-in',
		'omega_lambda': '1 - omega_m - omega_k per sample of the LCDM SN-only emcee chain, same estimator',
		'tolerance': 'within half of the last printed step, for each of the three numbers. A claim needs all three. Up to two steps is a near miss',
		'verdict': 'Reproduced if all claims reproduce, Not reproduced if fewer than half do, Partially reproduced otherwise',
	},
	'secondary_readings_declared_in_advance': {
		'burn_in_30': 'discard the first 30% of each emcee file',
		'polychord_sn': 'the PolyChord SN-only and SN+Planck files next to the emcee ones, for comparison',
		'monte_carlo_error': 'spread of the three numbers over 10 contiguous blocks',
		'chainconsumer_kde': 'not attempted: ChainConsumer cumulative on samples is a CDF interpolation, which is what we do',
	},
	'seen_before_freezing': {
		'readme': 'the 5_COSMOLOGY README says the PolyChord w0wa chains ran with loose convergence and Table 2 uses emcee',
		'omega_lambda_comment': 'a LaTeX comment next to the 0.55 +- 0.10 macro says an earlier draft gave +-0.17 by ignoring correlations',
		'triage': 'first lines of four chains seen on 30/11 (column names, possibly a few rows)',
	},
	'primary': primary,
}
payload = json.dumps(claims, indent=1, ensure_ascii=False).encode('utf-8')
(ROOT / 'claims.json').write_bytes(payload)
(ROOT / 'claims.sha256').write_bytes((hashlib.sha256(payload).hexdigest() + '  claims.json\n').encode('ascii'))
(ROOT / 'claims.frozen_at.txt').write_bytes((datetime.datetime.now().astimezone().isoformat() + '\n').encode('ascii'))
print(len(primary), 'claims frozen', hashlib.sha256(payload).hexdigest())
for claim in primary:
	print(claim['id'], claim['printed'], claim['sampler'])
