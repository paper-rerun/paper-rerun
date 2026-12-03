# Region 16 summarised over 2000-2022 (dropping the 2023.0-2024.0 row), scored with the frozen tolerance,
# and the regional shares with two denominators
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r01_recount as R

sys.stdout.reconfigure(encoding='utf-8')
OCEAN = 362.5
table = R.load(R.file_for('hydrological_years', 16))
printed = {'mwe_per_year': (-0.38, 0.06, 0.01), 'gt_per_year': (-0.8, 0.1, 0.1), 'mm_cumulative': (0.05, 0.01, 0.01)}


def verdict(c, e, pc, pe, step):
	worst = max(abs(c - pc) / step, abs(e - pe) / step)
	return f'{"R" if worst <= 0.5 + 1e-9 else "N" if worst <= 2 + 1e-9 else "X"} (centre {abs(c - pc) / step:.2f}, error {abs(e - pe) / step:.2f} steps)'


for label, rows in (('24 rows 2000.0-2024.0 (as the draft)', table), ('23 rows 2000.0-2023.0 (drop calendar 2023)', table[:23]),
		('23 rows 2001.0-2024.0 (drop 2000)', table[1:])):
	gt = R.stats(rows, 'combined_gt', 1.0)
	mwe = R.stats(rows, 'combined_mwe', 1.0)
	ours = {'mwe_per_year': (mwe['mean'], mwe['mean_err']), 'gt_per_year': (gt['mean'], gt['mean_err']),
		'mm_cumulative': (-gt['sum'] / OCEAN, gt['sum_err'] / OCEAN)}
	print(label)
	for key, (pc, pe, step) in printed.items():
		c, e = ours[key]
		print(f'  {key:14} ours {c:.4f} ± {e:.4f}  printed {pc} ± {pe}  -> {verdict(c, e, pc, pe, step)}')
	print(f'  relative loss vs 90 Gt: {100 * gt["sum"] / 90:.1f}% (printed -20%)')
	print(f'  x1.96 errors: mwe {mwe["mean_err"] * 1.96:.4f}, Gt {gt["mean_err"] * 1.96:.4f}, mm {gt["sum_err"] * 1.96 / OCEAN:.4f}')
	first = [r['combined_gt'] for r in rows if r['start_dates'] < 2012]
	second = [r['combined_gt'] for r in rows if r['start_dates'] >= 2012]
	print(f'  halves Gt/yr: {sum(first) / len(first):.3f} ({len(first)} yr), {sum(second) / len(second):.3f} ({len(second)} yr)')

# Global total if region 16's 2023 row were left out of the global series
glob = R.load('calendar_years/0_global.csv')
total = sum(r['combined_gt'] for r in glob)
print(f'\nglobal total {total:.2f}; without region 16 calendar 2023 ({table[23]["combined_gt"]:.2f}): {total - table[23]["combined_gt"]:.2f} (printed -6542)')

# Shares: denominators
regional = {n: R.load(R.file_for('hydrological_years', n)) for n in range(1, 20)}
sums = {n: sum(r['combined_gt'] for r in rows) for n, rows in regional.items()}
rates = {n: s / len(regional[n]) for n, s in sums.items()}
denominators = {
	'sum of regional cumulative (draft)': (sum(sums.values()), sums),
	'sum of regional mean rates': (sum(rates.values()), rates),
	'global calendar rate (-272.6)': (sum(r['combined_gt'] for r in glob) / 24, rates),
}
table1_rates = {1: -60.8, 3: -30.5, 4: -23.1, 5: -35.1, 17: -26.5}
print('\nshares (printed Alaska 22, Canadian Arctic 20, Greenland 13, Southern Andes 10):')
for label, (denominator, numerators) in denominators.items():
	shares = {n: 100 * numerators[n] / denominator for n in numerators}
	print(f'  {label:36} Alaska {shares[1]:.2f}  Can. Arctic {shares[3] + shares[4]:.2f}  Greenland {shares[5]:.2f}  S. Andes {shares[17]:.2f}')
print(f'  Table 1 rates / 273                  Alaska {100 * 60.8 / 273:.2f}  Can. Arctic {100 * 53.6 / 273:.2f}  Greenland {100 * 35.1 / 273:.2f}  S. Andes {100 * 26.5 / 273:.2f}')
