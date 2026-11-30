# Writes and freezes the claims. Ran before any chain was downloaded
# What had been read by then: the arXiv source, the repository listing (names and sizes), its READMEs,
# common_stationarity_2sliceyr_kde.py, factorLikeGWB.py (first 5.5 kB) and the two pairwise scripts
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')

FREE = 'chain_commonNoise_pl_nocorr_freegam_DE440.npy'
FIXED = 'chain_commonNoise_pl_nocorr_fixgam_DE440.npy'
HD_FREE = 'chain_commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440.npy'
HD_FIXED = 'chain_commonNoise_pl_nocorr_fixgam_v_pl_hd_fixgam_DE440.npy'
EPHEM = 'chain_commonNoise_pl_nocorr_freegam_DE440_BE_BE2.npy'


def interval(name, source, quantity, centre, plus, minus, step, where):
	return {'id': name, 'kind': 'median_ci68', 'file': source, 'quantity': quantity,
		'median': centre, 'plus': plus, 'minus': minus, 'printed_step': step, 'where': where}


def number(name, kind, value, step, where, **extra):
	return {'id': name, 'kind': kind, 'value': value, 'printed_step': step, 'where': where, **extra}


primary = [
	interval('crn_free_gamma', FREE, 'gamma', 3.87, 0.36, 0.36, 0.01, 'Fig. curn_ephems caption'),
	interval('crn_free_log10A', FREE, 'log10_A', -14.50, 0.14, 0.16, 0.01, 'Fig. curn_ephems caption and text'),
	interval('crn_free_A', FREE, 'A_1e-15', 3.1, 1.3, 0.9, 0.1, 'abstract'),
	interval('crn_free_alpha', FREE, 'alpha', -0.45, 0.20, 0.20, 0.01, 'abstract; alpha = (3 - gamma) / 2'),
	interval('crn_fixed_log10A', FIXED, 'log10_A', -14.69, 0.05, 0.05, 0.01,
		'text: the full-PTA fixed-index run recovers the same constraint as the factorized likelihood'),
	interval('crn_fixed_A', FIXED, 'A_1e-15', 2.04, 0.25, 0.22, 0.01, 'abstract, same remark'),
	interval('hd_free_gamma', HD_FREE, 'gamma', 3.87, 0.47, 0.47, 0.01, 'Isotropic GWB section'),
	interval('hd_free_log10A', HD_FREE, 'log10_A', -14.51, 0.18, 0.20, 0.01, 'Isotropic GWB section'),
	interval('hd_fixed_log10A', HD_FIXED, 'log10_A', -14.68, 0.06, 0.06, 0.01, 'Isotropic GWB section'),
	number('bf_hd_free', 'bayes_factor', 1.5, 0.1, 'Isotropic GWB section, printed as ~1.5', file=HD_FREE),
	number('bf_hd_fixed', 'bayes_factor', 2, 1, 'Isotropic GWB section, printed as ~2', file=HD_FIXED),
	interval('ephem_gamma', EPHEM, 'gamma', 4.02, 0.81, 0.41, 0.01, 'Solar system ephemeris section'),
	interval('ephem_log10A', EPHEM, 'log10_A', -14.56, 0.16, 0.39, 0.01, 'Solar system ephemeris section'),
	number('slice9_first_ul', 'slice_upper_limit_1e-15', 1.2, 0.1, 'Time-dependence section', window=9, index=0),
	number('slice9_first_percentile', 'slice_percentile_of_-14.69', 99.8, 0.1, 'Time-dependence section', window=9, index=0),
	number('slices_intermediate_ul_min', 'slice_ul_range_min_1e-15', 1.2, 0.1, 'Time-dependence section'),
	number('slices_intermediate_ul_max', 'slice_ul_range_max_1e-15', 1.5, 0.1, 'Time-dependence section'),
	interval('slice6_last_A', 'slice_6yr, last window', 'A_1e-15', 2.7, 0.8, 0.7, 0.1, 'Time-dependence section'),
	number('hd_log10_ratio', 'pairwise_log10_ratio', 1.1, 0.1, 'Spatial correlations section'),
	number('p_varied', 'pairwise_p', 0.014, 0.001, 'bandwidth 0.274, varied amplitude'),
	number('p_fixed', 'pairwise_p', 0.015, 0.001, 'bandwidth 0.274, fixed amplitude'),
	number('p_varied_silverman', 'pairwise_p', 0.018, 0.001, 'Silverman, varied amplitude'),
	number('p_fixed_silverman', 'pairwise_p', 0.012, 0.001, 'Silverman, fixed amplitude'),
	number('n_eff', 'n_eff', 355, 1, 'end of the spatial correlations section'),
]

claims = {
	'paper': 'Reardon et al., Search for an Isotropic Gravitational-wave Background with the Parkes Pulsar Timing Array, ApJL 951, L6 (2023), arXiv:2306.16215',
	'data': {'repository': 'https://github.com/danielreardon/PPTA-DR3',
		'commit': 'fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa',
		'licence': 'none stated, so nothing from it is redistributed'},
	'source_of_values': 'the LaTeX source of arXiv:2306.16215 with comments stripped, not the journal PDF',
	'frozen_rule': {
		'estimator': 'median and the 16th and 84th percentiles, unweighted. The abstract and one caption say median and 68% credible interval; the text says central 68%.',
		'chain_handling': 'every row as deposited, no burn-in and no thinning',
		'columns': 'names come from the matching _pars.txt. A chain whose width does not match the names, or the names plus the four PTMCMCSampler columns, stops the run.',
		'hypermodel': 'nmodel below 0.5 is the first model in the file name and above 0.5 the second, after checking the order in commonNoise.py. HD posteriors use the rows with HD selected. Bayes factor = HD rows over CRN rows, with no reweighting unless the deposit records one.',
		'slice_upper_limit': 'the recipe in the authors script: reflection at -18 and -11, gaussian_kde with bw_method 0.01, 256-point grid, multiplied by 10^log10A, 95th percentile. Quantiles come from the gridded CDF, with no random draws.',
		'slice_measurement': 'same KDE without the amplitude factor. Median, 16th and 84th percentiles.',
		'slice_percentile': 'share of the reweighted first 9 yr posterior below -14.69',
		'intermediate_windows': 'windows the authors script flags as upper limits and whose midpoint, as that script computes it, lies in calendar years 2010.0 to 2012.0, over both window lengths',
		'pairwise_ratio': 'the authors calculation on the deposited gaussian 0.274 pair PDFs. One printed value stands for both amplitude treatments, so both must round to it.',
		'pairwise_p': 'share of the deposited scramble ratios above our observed ratio, with the matching kernel and bandwidth',
		'n_eff': 'the n_eff equation, with sigma_k half the width of the central 68% interval of the reweighted gaussian 0.274 pair PDFs',
		'tolerance': 'a number reproduces when it is within half of its last printed step. An interval claim needs all three numbers. A worst miss of up to two steps is a near miss and anything above that is not reproduced. A value printed with ~ or <~ is still scored against its digits.',
		'verdict': 'Reproduced if all claims reproduce, Not reproduced if fewer than half do, Partially reproduced otherwise. A claim we cannot compute from the deposit is listed apart and does not count.',
	},
	'secondary_readings_declared_in_advance': {
		'burn_in': 'discard the first 25% of each full chain',
		'monte_carlo_error': 'standard error of the median and percentiles from batch means, 20 contiguous blocks',
		'hdi': '68% highest-density interval next to the equal-tailed one',
		'slice_direct': 'upper limits from the samples weighted by 10^log10A, without a KDE',
		'intermediate_windows_wide': 'the same range with the midpoint taken as anywhere in the calendar years 2010 to 2012',
		'n_eff_fixed_amplitude': 'n_eff from the fixed-amplitude pair PDFs, and from the Silverman ones',
	},
	'seen_before_freezing': {
		'alpha': 'alpha = (3 - gamma) / 2 turns 3.87 +- 0.36 into -0.435 +- 0.18. The abstract prints -0.45 +- 0.20, which is what the rounded 3.9 +- 0.4 gives. We expect this claim to miss and say so now.',
		'slice_gamma': 'the slice files are named freegam, and the commented-out code that wrote them kept free-index samples within 0.1 of 4.3333. The text says the index is fixed. The deposited slice files appear to hold the amplitude only, so this may not be checkable.',
	},
	'out_of_scope': [
		'factorized likelihood: the per-pulsar _log10A_GW_p.npy files its script reads are not in the repository',
		'the Savage-Dickey Bayes factors 6.8 and 4.8, for the same reason',
		'the broad-prior run (gamma 4.0, log10 A -14.52), unless its chain turns up in the deposit',
		'values only shown in figures',
	],
	'primary': primary,
}

payload = json.dumps(claims, indent=1, ensure_ascii=False).encode('utf-8')
(ROOT / 'claims.json').write_bytes(payload)
(ROOT / 'claims.sha256').write_text(hashlib.sha256(payload).hexdigest() + '  claims.json\n', encoding='utf-8')
(ROOT / 'claims.frozen_at.txt').write_text(datetime.datetime.now().astimezone().isoformat() + '\n', encoding='utf-8')
print(len(primary), 'claims frozen', hashlib.sha256(payload).hexdigest())
