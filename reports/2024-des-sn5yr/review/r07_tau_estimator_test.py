# Review check: the crude tau estimator of scripts/04_burn_scan.py against emcee's recipe on AR(1) series with known tau
# tau_true = (1 + phi) / (1 - phi). Run: nice -n 19 python -P review/r07_tau_estimator_test.py
import numpy as np


def crude_tau(series):
	# Copied logic of scripts/04_burn_scan.py (per walker)
	series = list(series)
	mean = sum(series) / len(series)
	var = sum((x - mean) ** 2 for x in series) / len(series)
	tau, lag = 1.0, 1
	while lag < len(series) // 2:
		stride = max(1, len(series) // 2000)
		idx = range(0, len(series) - lag, stride)
		c = sum((series[i] - mean) * (series[i + lag] - mean) for i in idx) / (len(idx) * var)
		tau += 2 * c
		if lag >= 5 * tau:
			break
		lag += max(1, lag // 10)
	return tau


def emcee_tau(steps_by_walkers, c=5.0):
	acfs = []
	for w in range(steps_by_walkers.shape[1]):
		x = steps_by_walkers[:, w] - steps_by_walkers[:, w].mean()
		n = 1 << (2 * len(x) - 1).bit_length()
		f = np.fft.fft(x, n=n)
		acf = np.fft.ifft(f * np.conjugate(f))[:len(x)].real
		acfs.append(acf / acf[0])
	taus = 2.0 * np.cumsum(np.mean(acfs, axis=0)) - 1.0
	window = np.arange(len(taus)) < c * taus
	return float(taus[np.argmin(window)] if not window.all() else taus[-1])


rng = np.random.default_rng(7)
for phi, steps in ((0.95, 5000), (0.97, 5000), (0.985, 5000), (0.97, 700)):
	walkers = 27
	x = np.zeros((steps, walkers))
	noise = rng.normal(size=(steps, walkers))
	x[0] = noise[0] / np.sqrt(1 - phi ** 2)
	for t in range(1, steps):
		x[t] = phi * x[t - 1] + noise[t]
	crude = np.mean([crude_tau(x[:, w]) for w in range(walkers)])
	print(f'phi {phi} steps {steps}: true tau {(1 + phi) / (1 - phi):6.1f} | crude (04_burn_scan) {crude:6.1f} | emcee recipe {emcee_tau(x):6.1f}')
