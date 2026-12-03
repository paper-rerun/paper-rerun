# Post-hoc checks on what the as-stored reading leaves unexplained. Nothing here changes the score
import csv
import io
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'glambie.zip')


def rows(name):
	out = []
	for row in csv.DictReader(io.StringIO(archive.read('glambie_results_20240716/' + name).decode('utf-8'))):
		parsed = {}
		for key, value in row.items():
			try:
				parsed[key] = float(value)
			except (TypeError, ValueError):
				pass  # text columns such as the region name, and empty cells
		out.append(parsed)
	return out


def mean_and_error(data, column):
	values = [row[column] for row in data]
	return sum(values) / len(values), math.sqrt(sum(row[column + '_errors'] ** 2 for row in data)) / len(data), sum(values)


print('1. Low latitudes, region 16 (printed: -0.38 +- 0.06 m w.e./yr, -0.8 +- 0.1 Gt/yr, 0.05 +- 0.01 mm)')
for folder in ('hydrological_years', 'calendar_years'):
	data = rows(f'{folder}/16_low_latitudes.csv')
	mwe = mean_and_error(data, 'combined_mwe')
	gt = mean_and_error(data, 'combined_gt')
	print(f'  {folder}: {len(data)} rows, mwe {mwe[0]:.4f} +- {mwe[1]:.4f}, Gt {gt[0]:.4f} +- {gt[1]:.4f}, mm {-gt[2] / 362.5:.4f}')
	print(f"   mean area {sum(r['glacier_area'] for r in data) / len(data):.1f} km2, Gt/area -> {gt[0] * 1e12 / (sum(r['glacier_area'] for r in data) / len(data) * 1e6) / 1e3:.4f} m w.e.")
	groups = sorted({key[:-3] for key in data[0] if key.endswith('_gt') and not key.startswith('combined')})
	for group in groups:
		if all(group + '_gt' in row for row in data):
			g = mean_and_error(data, group + '_gt')
			m = mean_and_error(data, group + '_mwe')
			print(f'   data group {group}: mwe {m[0]:.4f}, Gt {g[0]:.4f}, mm {-g[2] / 362.5:.4f}')

print('\n2. Every region: hydrological against calendar-year files (centre of m w.e./yr and Gt/yr)')
for number in range(1, 20):
	name = next(n for n in archive.namelist() if n.startswith('glambie_results_20240716/hydrological_years/' + str(number) + '_'))
	hydro = rows(name.split('glambie_results_20240716/')[1])
	calendar = rows(name.split('glambie_results_20240716/')[1].replace('hydrological_years', 'calendar_years'))
	h = mean_and_error(hydro, 'combined_mwe')[0], mean_and_error(hydro, 'combined_gt')[0]
	c = mean_and_error(calendar, 'combined_mwe')[0], mean_and_error(calendar, 'combined_gt')[0]
	print(f'  {number:2d}: hydrological {h[0]:.4f} {h[1]:.3f} | calendar {c[0]:.4f} {c[1]:.3f}')

print('\n3. The 36 +- 10% increase')
data = rows('calendar_years/0_global.csv')
first, second = data[:12], data[12:]
a = mean_and_error(first, 'combined_gt')
b = mean_and_error(second, 'combined_gt')
ratio = b[0] / a[0]
print(f'  halves {a[0]:.2f} +- {a[1]:.2f} and {b[0]:.2f} +- {b[1]:.2f}, increase {100 * (ratio - 1):.2f}%')
print(f'  independent relative errors: +- {100 * ratio * math.hypot(a[1] / a[0], b[1] / b[0]):.2f}')
print(f'  difference of the rates over the first rate: +- {100 * math.hypot(a[1], b[1]) / abs(a[0]):.2f}')
print(f'  only the second-half error: +- {100 * b[1] / abs(a[0]):.2f}, only the first: +- {100 * ratio * a[1] / abs(a[0]):.2f}')
print(f'  errors at 1 sigma (stored / 1.96), independent: +- {100 * ratio * math.hypot(a[1] / a[0], b[1] / b[0]) / 1.96:.2f}')

print('\n4. Cumulative sea level, Table 1 (18.05 +- 1.07) against the Discussion (18.1 +- 0.9)')
total = mean_and_error(data, 'combined_gt')
print(f'  {-total[2] / 362.5:.3f} +- {total[1] * len(data) / 362.5:.3f} mm')
