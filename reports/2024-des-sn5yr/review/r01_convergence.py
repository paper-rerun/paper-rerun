# Review check of the emcee chains: row order, autocorrelation time, drift and burn-in
# Read-only on data/chains. Run: nice -n 19 python -P review/r01_convergence.py
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CHAINS = ROOT / 'data' / 'chains'
FILES = ['flcdm/flcdm_SN_emcee.txt', 'lcdm/lcdm_SN_emcee.txt', 'fwcdm/fwcdm_SN_emcee.txt', 'fw0wacdm/fw0wacdm_SN_emcee.txt',
	'flcdm/flcdm_SN+planck_emcee.txt', 'lcdm/lcdm_SN+planck_emcee.txt', 'fwcdm/fwcdm_SN+planck_emcee.txt', 'fw0wacdm/fw0wacdm_SN+planck_emcee.txt']


def load(name):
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
	return names, data, walkers


def autocorr_func(series):
	# Normalised autocorrelation by FFT, as emcee.autocorr.function_1d
	n = 1
	while n < 2 * len(series):
		n *= 2
	centred = series - series.mean()
	spectrum = np.fft.fft(centred, n=n)
	acf = np.fft.ifft(spectrum * np.conjugate(spectrum))[:len(series)].real
	return acf / acf[0]


def integrated_time(chain_steps_by_walkers, c=5.0):
	# emcee 3 recipe: average the ACF over walkers, then Sokal's automatic window with c = 5
	acf = np.mean([autocorr_func(chain_steps_by_walkers[:, w]) for w in range(chain_steps_by_walkers.shape[1])], axis=0)
	taus = 2.0 * np.cumsum(acf) - 1.0
	window = np.arange(len(taus)) < c * taus
	m = np.argmin(window) if not window.all() else len(taus) - 1
	return float(taus[m]), bool(len(chain_steps_by_walkers) > 50 * taus[m])


def split_rhat(chain_steps_by_walkers):
	# Gelman-Rubin on the walkers with each walker split in two halves
	half = chain_steps_by_walkers.shape[0] // 2
	parts = np.concatenate([chain_steps_by_walkers[:half], chain_steps_by_walkers[half:2 * half]], axis=1)
	n = parts.shape[0]
	within = parts.var(axis=0, ddof=1).mean()
	between = n * parts.mean(axis=0).var(ddof=1)
	return float(np.sqrt(((n - 1) / n * within + between / n) / within))


for name in FILES:
	names, data, walkers = load(name)
	rows = len(data)
	steps = rows // walkers
	params = [i for i, n in enumerate(names) if n.startswith('cosmological_parameters--')]
	print(f'\n== {name}: {rows} rows, walkers {walkers}, steps {steps}, rows % walkers = {rows % walkers}')
	# Row order test: emcee rejects ~70% of proposals, so a walker repeats its previous row often
	full = data[:steps * walkers, params]
	same_lag_w = np.mean(np.all(full[walkers:] == full[:-walkers], axis=1))
	same_lag_1 = np.mean(np.all(full[1:] == full[:-1], axis=1))
	# Walker-major alternative: each block of `steps` rows would be one walker
	print(f'   identical row at lag {walkers}: {same_lag_w:.3f}   at lag 1: {same_lag_1:.3f}')
	for index in params:
		column = data[:steps * walkers, index].reshape(steps, walkers)
		label = names[index].split('--')[1]
		tau_all, ok_all = integrated_time(column)
		tau_last_half, _ = integrated_time(column[steps // 2:])
		tau_last_60, _ = integrated_time(column[int(steps * 0.4):])
		rhat_all = split_rhat(column)
		rhat_last = split_rhat(column[int(steps * 0.4):])
		print(f'   {label:8} tau(all) {tau_all:7.1f} steps/tau {steps / tau_all:7.1f} | tau(last 60%) {tau_last_60:7.1f} | tau(last 50%) {tau_last_half:7.1f}'
			f' | split-Rhat all {rhat_all:.3f} last60% {rhat_last:.3f}')
	if name.startswith('lcdm/lcdm_SN+planck'):
		om = data[:steps * walkers, names.index('cosmological_parameters--omega_m')].reshape(steps, walkers)
		ok = data[:steps * walkers, names.index('cosmological_parameters--omega_k')].reshape(steps, walkers)
		print('   omega_m median over all walkers by block of 70 steps:', np.round([np.median(om[i:i + 70]) for i in range(0, steps, 70)], 4).tolist())
		print('   omega_k median by block of 70 steps:', np.round([np.median(ok[i:i + 70]) for i in range(0, steps, 70)], 4).tolist())
		first, last = np.median(om[:70], axis=0), np.median(om[-70:], axis=0)
		print(f'   walkers whose omega_m median rose from first to last 70 steps: {int(np.sum(last > first))} of {walkers}')
		print('   per-walker omega_m median, last 70 steps:', np.round(np.sort(last), 3).tolist())
		print('   spread of walker means, steps 0-9:', round(float(om[:10].std()), 4), ' steps 690-699:', round(float(om[-10:].std()), 4))
		post = data[:steps * walkers, names.index('post')].reshape(steps, walkers)
		print('   median log-post by block of 70 steps:', np.round([np.median(post[i:i + 70]) for i in range(0, steps, 70)], 2).tolist())
		# Acceptance fraction per step (a moved walker changes all varied parameters)
		params_block = data[:steps * walkers, params].reshape(steps, walkers, len(params))
		moved = np.any(params_block[1:] != params_block[:-1], axis=2)
		print(f'   acceptance fraction: {moved.mean():.3f}')
		for cut in (0.0, 0.3, 0.4, 0.5, 0.6, 0.7):
			tail = om[int(steps * cut):].ravel()
			tail_k = ok[int(steps * cut):].ravel()
			q = np.quantile(tail, [0.15865, 0.5, 0.84135])
			qk = np.quantile(tail_k, [0.15865, 0.5, 0.84135])
			print(f'   drop {int(cut * 100):2d}%: omega_m {q[1]:.4f} +{q[2] - q[1]:.4f} -{q[1] - q[0]:.4f}   omega_k {qk[1]:.4f} +{qk[2] - qk[1]:.4f} -{qk[1] - qk[0]:.4f}')
	sys.stdout.flush()
