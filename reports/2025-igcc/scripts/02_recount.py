# Recounts every frozen claim from the deposited zip, with the frozen rule
import csv
import hashlib
import io
import json
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / 'data' / 'dl' / 'data.zip'
BASE = 'ClimateIndicator-data-77a147e/data/'
METHODS = ('Walsh', 'Ribes', 'Gillett')

if hashlib.md5(ZIP.read_bytes()).hexdigest() != '620c3673fcfc6dc2113a28e6815423db':
	raise SystemExit('zip md5 differs from Zenodo')
claims_text = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(claims_text).hexdigest() != (ROOT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
frozen = json.loads(claims_text)
claims = frozen['claims']

archive = zipfile.ZipFile(ZIP)


def table(path):
	text = archive.read(BASE + path).decode('utf-8-sig')
	rows = list(csv.reader(io.StringIO(text)))
	header = [cell.strip().lstrip('﻿') for cell in rows[0]]
	return header, [row for row in rows[1:] if any(cell.strip() for cell in row)]


def pick(header, rows, label, kind, sr15):
	"""Rows of the headlines files carry duplicated labels; the frozen rule picks between them."""
	notes = header.index('notes') if 'notes' in header else None
	matching = [row for row in rows if row[0].strip() == str(label)]
	if kind != 'single_year':
		if len(matching) != 1:
			raise SystemExit(f'{len(matching)} rows for {label}')
		return matching[0]
	if len(matching) != 2:
		raise SystemExit(f'{len(matching)} single-year rows for {label}')
	if notes is not None and any('SR15' in row[notes] for row in matching):
		marked = [row for row in matching if 'SR15' in row[notes]]
		return marked[0] if sr15 else [row for row in matching if 'SR15' not in row[notes]][0]
	return matching[1] if sr15 else matching[0]


def assessment(component, label, kind, sr15, rates=False):
	"""Section 8.2: mean of the p50s to 0.01, and the smallest 0.1 range covering every p05 to p95."""
	medians, lows, highs = [], [], []
	for method in METHODS:
		suffix = 'rates' if rates else 'headlines'
		header, rows = table(f'anthropogenic_warming/{method}_GMST_{suffix}.csv')
		row = pick(header, rows, label, 'decade' if rates else kind, sr15)
		medians.append(float(row[header.index(f'{component}_p50')]))
		lows.append(float(row[header.index(f'{component}_p05')]))
		highs.append(float(row[header.index(f'{component}_p95')]))
	centre = round(sum(medians) / len(medians), 2)
	low = math.floor(min(lows) * 10.0 + 1e-9) / 10.0
	high = math.ceil(max(highs) * 10.0 - 1e-9) / 10.0
	return centre, round(low, 1), round(high, 1), medians, min(lows), max(highs)


def temperature(series, kind, label=None, years=None):
	if kind in ('decade', 'decade_difference'):
		header, rows = table('global_mean_temperatures/decadal_averages.csv')
		column = header.index(series)
		by_bounds = {(row[1].strip(), row[2].strip()): float(row[column]) for row in rows}
		if kind == 'decade':
			return by_bounds[('2015', '2025')]
		return by_bounds[('2015', '2025')] - by_bounds[('2005', '2015')]
	header, rows = table('global_mean_temperatures/annual_averages.csv')
	column = header.index(series)
	by_time = {row[0].strip(): float(row[column]) for row in rows}
	if kind == 'annual':
		return by_time[str(label)]
	if kind == 'annual_difference':
		return by_time[str(years[0])] - by_time[str(years[1])]
	chosen = [value for time, value in by_time.items() if years[0] <= float(time) <= years[1] + 1]
	if len(chosen) != years[1] - years[0] + 1:
		raise SystemExit(f'{len(chosen)} years in {years}')
	return sum(chosen) / len(chosen)


def emissions(years):
	header, rows = table('greenhouse_gas_emissions/greehouse_gas_emissions_co2eq.csv')
	components = [header.index(name) for name in ('F-gases', 'N2O', 'CH4', 'CO2-LULUCF', 'CO2-FFI')]
	totals = []
	for row in rows:
		year = float(row[0])
		if years[0] <= year <= years[1] + 1:
			totals.append(sum(float(row[index]) for index in components))
	if len(totals) != years[1] - years[0] + 1:
		raise SystemExit(f'{len(totals)} years of emissions')
	return sum(totals) / len(totals)


def score(value, printed, step):
	diff = abs(value - printed)
	if diff <= step / 2 + 1e-9:
		return 'match'
	if diff <= 1.5 * step + 1e-9:
		return 'near'
	return 'miss'


results = []
for claim in claims:
	entry = dict(claim)
	if claim['group'] in ('table6', 'table7'):
		rates = claim['group'] == 'table7'
		for suffix, sr15 in (('', True), ('_first_row', False)):
			centre, low, high, medians, min_low, max_high = assessment(
				claim['component'], claim['row_label'], claim['row_kind'], sr15, rates)
			entry['centre_got' + suffix] = centre
			entry['range_got' + suffix] = [low, high]
			entry['centre_score' + suffix] = score(centre, claim['centre'], claim['centre_step'])
			entry['range_score' + suffix] = 'match' if (abs(low - claim['range_low']) < 1e-9
				and abs(high - claim['range_high']) < 1e-9) else 'miss'
			entry['medians' + suffix] = [round(value, 4) for value in medians]
			entry['envelope' + suffix] = [round(min_low, 4), round(max_high, 4)]
			if claim['row_kind'] != 'single_year':
				break
		if claim['row_kind'] != 'single_year':
			for suffix in ('_first_row',):
				for field in ('centre_got', 'range_got', 'centre_score', 'range_score', 'medians', 'envelope'):
					entry[field + suffix] = entry[field]
	elif claim['group'] == 'emissions':
		got = emissions(claim['years'])
		entry['centre_got'] = round(got, 4)
		entry['centre_score'] = score(got, claim['centre'], claim['centre_step'])
	else:
		got = temperature(claim.get('series', 'GMST'), claim['row_kind'],
			claim.get('row_label'), claim.get('years'))
		entry['centre_got'] = round(got, 4)
		entry['centre_score'] = score(got, claim['centre'], claim['centre_step'])
	results.append(entry)

tally = {'centre': {'match': 0, 'near': 0, 'miss': 0}, 'range': {'match': 0, 'miss': 0}}
for entry in results:
	tally['centre'][entry['centre_score']] += 1
	if 'range_score' in entry:
		tally['range'][entry['range_score']] += 1
secondary = {'match': 0, 'near': 0, 'miss': 0}
for entry in results:
	secondary[entry.get('centre_score_first_row', entry['centre_score'])] += 1

(ROOT / 'runs').mkdir(exist_ok=True)
(ROOT / 'runs' / 'recount.json').write_text(json.dumps({'tally': tally, 'secondary_centres': secondary,
	'results': results}, indent=1), encoding='utf-8')
print(json.dumps({'tally': tally, 'secondary_centres': secondary}))
for entry in results:
	bad = entry['centre_score'] != 'match' or entry.get('range_score', 'match') != 'match'
	if bad:
		print(f"{entry['id']:38s} printed {entry['centre']:>6}"
			f"{(' [%s to %s]' % (entry['range_low'], entry['range_high'])) if 'range_low' in entry else '':>18}"
			f" | got {entry['centre_got']:>8} {entry['centre_score']:5s}"
			f"{(' %s' % entry['range_got']) if 'range_got' in entry else ''} {entry.get('range_score', '')}")
