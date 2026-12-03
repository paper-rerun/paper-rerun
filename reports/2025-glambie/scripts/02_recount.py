# Recounts the 71 frozen claims from the GlaMBIE result files and scores them with the frozen rule
# Standard library only: the CSVs are read straight from the zip
import csv
import hashlib
import io
import json
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
payload = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(payload).hexdigest() != (ROOT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
claims = json.loads(payload)
OCEAN_AREA = 362.5  # million km2, Methods: Gt / 362.5 gives mm
SIGMA_FACTOR = {'primary_1.96': 1.96, 'secondary_as_stored': 1.0}
archive = zipfile.ZipFile(ROOT / 'data' / 'glambie.zip')
RESULTS = 'glambie_results_20240716/'


def read(folder, region_number):
	names = [name for name in archive.namelist()
		if name.startswith(RESULTS + folder + '/') and name.split('/')[-1].split('_')[0] == str(region_number)]
	if len(names) != 1:
		raise SystemExit(f'{len(names)} files for region {region_number} in {folder}')
	rows = list(csv.DictReader(io.StringIO(archive.read(names[0]).decode('utf-8'))))
	return names[0], [{key: float(value) for key, value in row.items() if key in (
		'start_dates', 'end_dates', 'combined_gt', 'combined_gt_errors', 'combined_mwe', 'combined_mwe_errors', 'glacier_area')} for row in rows]


def years(rows, first, last):
	"""Rows of the years first..last, each row being one year"""
	# A hydrological year can start in the autumn before (1999.75) or in April (2000.25); floor(start + 0.3) names both 2000
	chosen = [row for row in rows if first <= math.floor(row['start_dates'] + 0.3) <= last]
	if len(chosen) != last - first + 1:
		raise SystemExit(f'{len(chosen)} rows for {first}-{last}: {[(r["start_dates"], r["end_dates"]) for r in rows][:3]}')
	return chosen


def summary(rows, column, factor):
	values = [row[column] for row in rows]
	errors = [row[column + '_errors'] * factor for row in rows]
	quadrature = math.sqrt(sum(error ** 2 for error in errors))
	return {'sum': sum(values), 'sum_error': quadrature, 'mean': sum(values) / len(values),
		'mean_error': quadrature / len(values), 'sum_error_correlated': sum(errors),
		'mean_error_correlated': sum(errors) / len(values)}


results = {}
periods = {}
for label, factor in SIGMA_FACTOR.items():
	measured = {}
	files = {}
	for number in range(0, 20):
		folder = 'calendar_years' if number == 0 else 'hydrological_years'
		name, rows = read(folder, number)
		files[number] = (name, [(row['start_dates'], row['end_dates']) for row in rows])
		# Departure from the frozen rule, decided from the dates alone before any value was read: the three southern
		# regions (17, 18, 19) have 23 hydrological years (2000.25 to 2023.25), not 24, so every regional file uses
		# all its rows. The global calendar-year file has exactly the 24 years 2000 to 2023
		whole = years(rows, 2000, 2023) if number == 0 else rows
		if number and not (len(rows) in (23, 24) and rows[0]['start_dates'] >= 1999.75 and rows[-1]['end_dates'] <= 2024.0):
			raise SystemExit(f'unexpected period in region {number}')
		gt = summary(whole, 'combined_gt', factor)
		mwe = summary(whole, 'combined_mwe', factor)
		measured[number] = {
			'gt_per_year': (gt['mean'], gt['mean_error']),
			'mwe_per_year': (mwe['mean'], mwe['mean_error']),
			'mm_cumulative': (-gt['sum'] / OCEAN_AREA, gt['sum_error'] / OCEAN_AREA),
			'cumulative_gt': (gt['sum'], gt['sum_error']),
			'correlated': {'gt_per_year_error': gt['mean_error_correlated'], 'cumulative_gt_error': gt['sum_error_correlated']},
		}
	global_rows = read('calendar_years', 0)[1]
	first = summary(years(global_rows, 2000, 2011), 'combined_gt', factor)
	second = summary(years(global_rows, 2012, 2023), 'combined_gt', factor)
	middle = summary(years(global_rows, 2002, 2021), 'combined_gt', factor)
	last = years(global_rows, 2023, 2023)[0]
	ratio = second['mean'] / first['mean']
	ratio_error = ratio * math.hypot(first['mean_error'] / first['mean'], second['mean_error'] / second['mean'])
	measured['text'] = {
		'gt_per_year_2000_2011': (first['mean'], first['mean_error']),
		'gt_per_year_2012_2023': (second['mean'], second['mean_error']),
		'increase_percent': ((ratio - 1) * 100, ratio_error * 100),
		'gt_2023': (last['combined_gt'], last['combined_gt_errors'] * factor),
		'mm_2023': (-last['combined_gt'] / OCEAN_AREA, last['combined_gt_errors'] * factor / OCEAN_AREA),
		'mm_per_year': (-measured[0]['gt_per_year'][0] / OCEAN_AREA, measured[0]['gt_per_year'][1] / OCEAN_AREA),
		'mm_per_year_2002_2021': (-middle['mean'] / OCEAN_AREA, middle['mean_error'] / OCEAN_AREA),
	}
	# Secondary: the global numbers built from the 19 regional hydrological-year series
	regional_sum = sum(measured[n]['cumulative_gt'][0] for n in range(1, 20))
	regional_error = math.sqrt(sum(measured[n]['cumulative_gt'][1] ** 2 for n in range(1, 20)))
	measured['global_from_regions'] = {'cumulative_gt': (regional_sum, regional_error),
		'gt_per_year': (regional_sum / 24, regional_error / 24),
		'note': 'sum over the hydrological years of each region, 23 or 24 of them, so not the same span as the calendar-year file'}
	results[label] = measured
	periods = files


def lookup(measured, claim):
	if claim['where'] == 'Table 1':
		number = 0 if claim['region'] == 'Global total' else int(claim['region'][:2])
		return measured[number][claim['quantity']]
	quantity = claim['quantity']
	if quantity in measured['text']:
		return measured['text'][quantity]
	return measured[0][quantity]


def score(measured):
	rows = []
	for claim in claims['primary']:
		centre, error = lookup(measured, claim)
		printed_centre = claim['centre']
		# Text claims printed as positive losses or sea-level rates are compared with that sign
		if claim['id'] == 'record_2023_gt':
			printed_centre = -abs(printed_centre)
		miss_centre = abs(centre - printed_centre) / claim['centre_step']
		miss_error = abs(error - claim['error']) / claim['error_step']
		if claim['id'] == 'increase_percent':
			miss_error = 0.0  # frozen rule: only the centre is scored
		worst = max(miss_centre, miss_error)
		verdict = 'reproduced' if worst <= 0.5 + 1e-9 else 'near miss' if worst <= 2 + 1e-9 else 'not reproduced'
		rows.append({'id': claim['id'], 'region': claim['region'], 'quantity': claim['quantity'],
			'printed': [printed_centre, claim['error']], 'ours': [centre, error],
			'miss_in_steps': [miss_centre, miss_error], 'verdict': verdict})
	counts = {verdict: sum(row['verdict'] == verdict for row in rows) for verdict in ('reproduced', 'near miss', 'not reproduced')}
	return counts, rows


output = {}
for label, measured in results.items():
	counts, rows = score(measured)
	output[label] = {'counts': counts, 'rows': rows, 'global_from_regions': measured['global_from_regions'],
		'correlated_global': measured[0]['correlated']}
output['files_and_periods'] = {str(number): {'file': name, 'first': dates[0], 'last': dates[-1], 'rows': len(dates)}
	for number, (name, dates) in periods.items()}
(ROOT / 'runs' / 'out' / 'score.json').write_text(json.dumps(output, indent=1), encoding='utf-8')

for label in SIGMA_FACTOR:
	print(label, output[label]['counts'])
print()
for row in output['primary_1.96']['rows']:
	if row['verdict'] != 'reproduced' or row['region'] == 'Global total':
		print(f"{row['verdict']:15} {row['id']:28} printed {row['printed']} ours {[round(v, 4) for v in row['ours']]} steps {[round(v, 2) for v in row['miss_in_steps']]}")
print('\nsecondary readings', json.dumps({key: output['primary_1.96'][key] for key in ('global_from_regions', 'correlated_global')}))
print('first and last periods', output['files_and_periods']['0'], output['files_and_periods']['1'])
