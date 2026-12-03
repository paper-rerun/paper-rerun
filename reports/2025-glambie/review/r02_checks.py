# File anomalies, the southern-region departure, region 16, and the unscored statements
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r01_recount as R

OCEAN = 362.5
NAMES = {int(n.rsplit('/', 1)[1].split('_')[0]): n for n in R.ZIP.namelist() if n.startswith(R.RES + 'hydrological_years/')}


def hydro(number):
	return R.load(R.file_for('hydrological_years', number))


def cal(number):
	return R.load(R.file_for('calendar_years', number))


def mean(values):
	return sum(values) / len(values)


print('1. FILE ANOMALIES')
problems = 0
for folder in ('hydrological_years', 'calendar_years'):
	for number in range(0 if folder == 'calendar_years' else 1, 20):
		table = R.load(R.file_for(folder, number))
		starts = [r['start_dates'] for r in table]
		if len(set(starts)) != len(starts):
			print('  duplicate start', folder, number); problems += 1
		for a, b in zip(table, table[1:]):
			if abs(a['end_dates'] - b['start_dates']) > 1e-9:
				print('  gap/overlap', folder, number, a['end_dates'], b['start_dates']); problems += 1
		for r in table:
			if abs(r['end_dates'] - r['start_dates'] - 1) > 1e-9:
				print('  not annual', folder, number, r['start_dates']); problems += 1
			for key in ('combined_gt', 'combined_gt_errors', 'combined_mwe', 'combined_mwe_errors', 'glacier_area'):
				v = r[key]
				if v is None or not math.isfinite(v):
					print('  non-finite', folder, number, key, r['start_dates']); problems += 1
				elif key.endswith('errors') and v <= 0:
					print('  non-positive error', folder, number, key, r['start_dates'], v); problems += 1
			# Gt = m w.e. x area x 0.997 (water density 997 in the authors' constants)
			implied = r['combined_mwe'] * r['glacier_area'] * 0.997 / 1000
			if abs(implied - r['combined_gt']) > 1e-6 * max(1, abs(r['combined_gt'])):
				print(f'  Gt != mwe*area*0.997 {folder} {number} {r["start_dates"]} {r["combined_gt"]:.5f} vs {implied:.5f}'); problems += 1
print('  problems found:', problems)

# Combined vs data groups: is the combined value a function of the groups present?
print('\n  data groups present per region (hydrological files):')
for number in range(1, 20):
	table = hydro(number)
	groups = sorted({k[:-3] for k in table[0] if k.endswith('_gt') and not k.startswith('combined')})
	present = [g for g in groups if all(r[g + '_gt'] is not None for r in table)]
	partial = [g for g in groups if any(r[g + '_gt'] is not None for r in table) and g not in present]
	print(f'   {number:2d}: full {present} partial {partial}')

# Global calendar file vs the sum of the 19 regional calendar files
glob = cal(0)
regions = {n: cal(n) for n in range(1, 20)}
worst_c = worst_e = 0.0
for i, row in enumerate(glob):
	total = sum(regions[n][i]['combined_gt'] for n in range(1, 20))
	quad = math.sqrt(sum(regions[n][i]['combined_gt_errors'] ** 2 for n in range(1, 20)))
	worst_c = max(worst_c, abs(total - row['combined_gt']))
	worst_e = max(worst_e, abs(quad - row['combined_gt_errors']))
print(f'\n  global calendar = sum of regional calendar files: max |diff| centre {worst_c:.2e} Gt, error-in-quadrature {worst_e:.2e} Gt')
area_diff = max(abs(sum(regions[n][i]['glacier_area'] for n in range(1, 20)) - glob[i]['glacier_area']) for i in range(24))
print(f'  global area = sum of regional areas: max |diff| {area_diff:.3e} km2')

# Region 16: hydrological vs calendar file identical?
h16, c16 = hydro(16), cal(16)
same = all(all(h[k] == c[k] for k in c) for h, c in zip(h16, c16))
print('  region 16 hydrological and calendar files identical on shared columns:', same)

print('\n2. SOUTHERN REGIONS (17, 18, 19): what the departure changes')
for number in (17, 18, 19):
	h = hydro(number)
	c = cal(number)
	gt_h, gt_c = R.stats(h, 'combined_gt', 1), R.stats(c, 'combined_gt', 1)
	mwe_h, mwe_c = R.stats(h, 'combined_mwe', 1), R.stats(c, 'combined_mwe', 1)
	pad_err = math.sqrt(gt_h['sum_err'] ** 2 + mean([r['combined_gt_errors'] for r in h]) ** 2)
	print(f'  {number}: hydro 23 yr  mwe {mwe_h["mean"]:.4f}±{mwe_h["mean_err"]:.4f}  Gt {gt_h["mean"]:.3f}±{gt_h["mean_err"]:.3f}  mm {-gt_h["sum"] / OCEAN:.4f}±{gt_h["sum_err"] / OCEAN:.4f}')
	print(f'      calendar 24 yr mwe {mwe_c["mean"]:.4f}±{mwe_c["mean_err"]:.4f}  Gt {gt_c["mean"]:.3f}±{gt_c["mean_err"]:.3f}  mm {-gt_c["sum"] / OCEAN:.4f}±{gt_c["sum_err"] / OCEAN:.4f}')
	print(f'      hydro padded to 24 with its mean year: Gt rate unchanged {gt_h["mean"]:.3f}, rate error {pad_err / 24:.3f}, mm {-gt_h["mean"] * 24 / OCEAN:.4f}±{pad_err / OCEAN:.4f}')
	print(f'      hydro, rate error divided by 24 instead of 23: {gt_h["sum_err"] / 24:.3f}; mwe {mwe_h["sum_err"] / 24:.4f}')

# Rescore the whole claim set with the calendar files for 17-19
def calendar_for_south(number):
	return cal(number) if number in (17, 18, 19) else hydro(number)


def padded(number):
	table = hydro(number)
	if len(table) == 23:
		extra = {k: table[-1][k] for k in table[-1]}
		for k in ('combined_gt', 'combined_mwe'):
			extra[k] = mean([r[k] for r in table])
			extra[k + '_errors'] = mean([r[k + '_errors'] for r in table])
		table = table + [extra]
	return table


for label, override in (('calendar files for 17-19', calendar_for_south), ('hydro padded to 24 with the mean year', padded)):
	rows = R.score(1.0, override)
	counts = {v: sum(r[-1] == v for r in rows) for v in 'RNX'}
	changed = [(r[0], r[-1], round(r[5], 2), round(r[6], 2)) for r in rows if r[0].startswith(('t1_17', 't1_18', 't1_19')) and r[-1] != 'R']
	print(f'  as stored, {label}: R {counts["R"]} N {counts["N"]} X {counts["X"]}; southern cells not reproduced: {changed}')
	rows = R.score(1.96, override)
	counts = {v: sum(r[-1] == v for r in rows) for v in 'RNX'}
	print(f'  x1.96,     {label}: R {counts["R"]} N {counts["N"]} X {counts["X"]}')

print('\n3. REGION 16')
table = h16
area2000_table1 = 2369.0
gt = [r['combined_gt'] for r in table]
mwe = [r['combined_mwe'] for r in table]
area = [r['glacier_area'] for r in table]
print(f'  area in file: first {area[0]:.1f}, last {area[-1]:.1f}, mean {mean(area):.1f}; Table 1 area 2000 = 2369 ± 118')
print(f'  mean mwe {mean(mwe):.4f}; mean Gt {mean(gt):.4f}; sum Gt {sum(gt):.3f}')
print(f'  mean Gt / (Table 1 area 2000 x 0.997) = {mean(gt) / (area2000_table1 * 0.997 / 1000):.4f} m w.e.')
print(f'  mean Gt / (mean area x 0.997) = {mean(gt) / (mean(area) * 0.997 / 1000):.4f} m w.e.')
print(f'  printed -0.38 m w.e. x mean area x 0.997 = {-0.38 * mean(area) * 0.997 / 1000:.3f} Gt; x Table 1 area = {-0.38 * area2000_table1 * 0.997 / 1000:.3f} Gt')
for first, last in ((2000, 2022), (2001, 2023), (2000, 2020), (2000, 2021), (2003, 2023), (2002, 2023)):
	part = [r for r in table if first <= r['start_dates'] <= last]
	print(f'  period {first}-{last}: mwe {mean([r["combined_mwe"] for r in part]):.4f}, Gt {mean([r["combined_gt"] for r in part]):.4f}')
# What constant shift or scale reproduces the printed row?
print(f'  scale needed on mwe: {-0.38 / mean(mwe):.3f}; printed Gt implies mwe x {-0.8 / mean(gt):.3f} (range {-0.75 / mean(gt):.3f} to {-0.85 / mean(gt):.3f})')
# Printed errors: implied Gt/mwe ratio
print(f'  printed error ratio Gt/mwe 0.1/0.06 = {0.1 / 0.06:.2f} (range {0.095 / 0.065:.2f}-{0.15 / 0.055:.2f}); file {R.stats(table, "combined_gt", 1)["mean_err"] / R.stats(table, "combined_mwe", 1)["mean_err"]:.2f}')
# Implied 1-sigma? stored mwe error / 1.96
print(f'  mean-rate errors as stored: mwe {R.stats(table, "combined_mwe", 1)["mean_err"]:.4f}, Gt {R.stats(table, "combined_gt", 1)["mean_err"]:.4f}')

# Inputs: long-term rates of the region 16 DEM-differencing inputs (m elevation -> m w.e. with 850/997)
print('  inputs, long-term rates (m w.e./yr, ice density 850, water 997):')
for name in R.ZIP.namelist():
	if name.startswith('glambie_input_20240716/16_') and name.endswith('.csv'):
		rows = list(R.csv.DictReader(R.io.StringIO(R.ZIP.read(name).decode('utf-8'))))
		span = float(rows[-1]['end_dates']) - float(rows[0]['start_dates'])
		total = sum(float(r['changes']) for r in rows)
		unit = rows[0]['unit']
		if 'gravimetry' in name:
			continue
		if unit == 'm':
			rate = total / span * 850 / 997
		else:
			inside = [r for r in rows if 2000 <= float(r['start_dates']) < 2024]
			rate = sum(float(r['changes']) for r in inside) / len(inside)
			span = len(inside)
		print(f'    {name.rsplit("/", 1)[1]:70} {unit:4} span {span:6.2f} yr  rate {rate:.3f}')

print('\n4. REGIONS LOSING MORE IN THE SECOND HALF, by definition')


def split(table, key):
	early = [r[key] for r in table if math.floor(r['start_dates'] + 0.3) <= 2011]
	late = [r[key] for r in table if math.floor(r['start_dates'] + 0.3) >= 2012]
	return mean(early), mean(late), len(early), len(late)


for label, loader in (('hydrological', hydro), ('calendar', cal)):
	for key in ('combined_gt', 'combined_mwe'):
		increased = []
		deltas = {}
		for number in range(1, 20):
			a, b, na, nb = split(loader(number), key)
			deltas[number] = round(b - a, 3)
			if b < a:
				increased.append(number)
		print(f'  {label:12} {key:13}: {len(increased)} of 19; not increased {sorted(set(range(1, 20)) - set(increased))}')
		print(f'      second minus first for the exceptions: { {n: deltas[n] for n in sorted(set(range(1, 20)) - set(increased))} }')
# Halves lengths for the southern regions
for number in (17, 18, 19):
	print(f'  region {number} hydrological halves: {split(hydro(number), "combined_gt")[2:]} years')
# Region 16 halves with the printed rate: how much would the first half need to change
a, b, _, _ = split(h16, 'combined_gt')
print(f'  region 16 halves (Gt/yr): first {a:.3f}, second {b:.3f}')
a, b, _, _ = split(h16, 'combined_mwe')
print(f'  region 16 halves (m w.e./yr): first {a:.3f}, second {b:.3f}')

print('\n5. RELATIVE LOSS SINCE 2000 vs Table 1 mass')
masses = {1: 16497, 2: 950, 3: 24105, 4: 7648, 5: 12525, 6: 3372, 7: 6507, 8: 275, 9: 11934, 10: 137, 11: 122, 12: 50,
	13: 2946, 14: 2583, 15: 816, 16: 90, 17: 4772, 18: 66, 19: 26336}
areas = {1: 90055, 2: 14602, 3: 105037, 4: 40888, 5: 89717, 6: 11020, 7: 34489, 8: 2965, 9: 51633, 10: 2493, 11: 2150,
	12: 1286, 13: 49747, 14: 33568, 15: 14942, 16: 2369, 17: 29429, 18: 986, 19: 127845}
printed_rates = {1: -60.8, 2: -9.0, 3: -30.5, 4: -23.1, 5: -35.1, 6: -8.3, 7: -13.7, 8: -1.7, 9: -16.1, 10: -1.3, 11: -2.0,
	12: -0.7, 13: -10.4, 14: -5.4, 15: -7.3, 16: -0.8, 17: -26.5, 18: -0.8, 19: -16.9}
for number in range(1, 20):
	table = hydro(number)
	loss = 100 * sum(r['combined_gt'] for r in table) / masses[number]
	printed_x24 = 100 * printed_rates[number] * 24 / masses[number]
	print(f'  {number:2d} area {"large" if areas[number] > 15000 else "small"}: file {loss:6.2f}%  printed rate x24 {printed_x24:6.2f}%  calendar file {100 * sum(r["combined_gt"] for r in cal(number)) / masses[number]:6.2f}%')

print('\n6. THE 36 ± 10% AND THE 18.1 ± 0.9 mm')
g = cal(0)
f, s = R.stats(g[:12], 'combined_gt', 1), R.stats(g[12:], 'combined_gt', 1)
full = R.stats(g, 'combined_gt', 1)
ratio = s['mean'] / f['mean']
cands = {
	'independent relative errors': 100 * ratio * math.hypot(f['mean_err'] / f['mean'], s['mean_err'] / s['mean']),
	'difference / first rate': 100 * math.hypot(f['mean_err'], s['mean_err']) / abs(f['mean']),
	'difference / second rate': 100 * math.hypot(f['mean_err'], s['mean_err']) / abs(s['mean']),
	'difference / full rate': 100 * math.hypot(f['mean_err'], s['mean_err']) / abs(full['mean']),
	'second-half error / first rate': 100 * s['mean_err'] / abs(f['mean']),
	'first-half error / first rate': 100 * f['mean_err'] / abs(f['mean']),
	'full-period rate error x sqrt2 / first rate': 100 * full['mean_err'] * math.sqrt(2) / abs(f['mean']),
	'independent relative errors / 1.96': 100 * ratio * math.hypot(f['mean_err'] / f['mean'], s['mean_err'] / s['mean']) / 1.96,
	'difference / first rate / 1.96': 100 * math.hypot(f['mean_err'], s['mean_err']) / abs(f['mean']) / 1.96,
	'printed halves 231±23, 314±23, independent': 100 * (314 / 231) * math.hypot(23 / 231, 23 / 314),
}
for k, v in cands.items():
	print(f'  {k:45} ±{v:.2f}  {"-> 10" if abs(v - 10) <= 0.5 else ""}')
print(f'  centre {100 * (ratio - 1):.2f}%; printed halves give {100 * (314 / 231 - 1):.2f}%')
total = -full['sum'] / OCEAN
print(f'  cumulative mm {total:.4f} ± {full["sum_err"] / OCEAN:.4f}; one decimal: {round(total, 1)}; via 18.05: half-up 18.1')
for label, err in (('cumulative error at 1 sigma', full['sum_err'] / 1.96 / OCEAN),
		('through 2022 only', math.sqrt(sum(r['combined_gt_errors'] ** 2 for r in g[:23])) / OCEAN),
		('rate error x 24', full['mean_err'] * 24 / OCEAN),
		('regions summed in quadrature (hydro, as stored)', math.sqrt(sum(R.stats(hydro(n), 'combined_gt', 1)['sum_err'] ** 2 for n in range(1, 20))) / OCEAN),
		('regions linear sum of regional cumulative errors', sum(R.stats(hydro(n), 'combined_gt', 1)['sum_err'] for n in range(1, 20)) / OCEAN)):
	print(f'  18.1 ± 0.9 candidate, {label}: ±{err:.3f}')

print('\n7. YEARS ABOVE 400 Gt LOSS')
print('  ', [(int(r['start_dates']), round(r['combined_gt'], 1), round(r['combined_gt_errors'], 1)) for r in g if r['combined_gt'] < -400])
print('  2023 vs 2022 record:', round(g[23]['combined_gt'] - g[22]['combined_gt'], 1))
