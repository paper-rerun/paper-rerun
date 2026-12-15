# Post hoc. Only the two Table 7 rate claims missed. Two things are wrong with the frozen rule there, and
# neither is visible before the numbers are read:
#   1. the deposited rates are per year and Table 7 is per decade. No metadata.yml of the three rate files
#      carries a unit field
#   2. the assessment recipe differs. Section 8.2 says mean of the p50s, and Table 7 footnote says
#      "the median approach". Reading A below tests mean, B tests median across methods
import csv
import io
import json
import statistics
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'dl' / 'data.zip')
BASE = 'ClimateIndicator-data-77a147e/data/anthropogenic_warming/'
METHODS = ('Walsh', 'Ribes', 'Gillett')
PRINTED = {2015: (0.26, 0.2, 0.4), 2020: (0.27, 0.2, 0.4)}


def percentiles(label):
	out = {'p05': [], 'p50': [], 'p95': []}
	for method in METHODS:
		text = archive.read(BASE + f'{method}_GMST_rates.csv').decode('utf-8-sig')
		rows = list(csv.reader(io.StringIO(text)))
		header = [cell.strip() for cell in rows[0]]
		row = next(row for row in rows[1:] if row[0].strip() == str(label))
		for key in out:
			# Per year in the deposit, per decade in the paper
			out[key].append(float(row[header.index(f'anthropogenic_{key}')]) * 10.0)
	return out


def envelope(low, high):
	import math
	return round(math.floor(low * 10.0 + 1e-9) / 10.0, 1), round(math.ceil(high * 10.0 - 1e-9) / 10.0, 1)


report = {}
for label, (centre_printed, low_printed, high_printed) in PRINTED.items():
	values = percentiles(label)
	readings = {
		# A: the Section 8.2 recipe, mean of the p50s and the envelope of every method
		'A_mean_and_full_envelope': (round(statistics.fmean(values['p50']), 2),
			*envelope(min(values['p05']), max(values['p95']))),
		# B: the median across methods of each percentile, then the same 0.1 envelope
		'B_median_of_each_percentile': (round(statistics.median(values['p50']), 2),
			*envelope(statistics.median(values['p05']), statistics.median(values['p95']))),
	}
	report[label] = {'printed': [centre_printed, low_printed, high_printed],
		'per_decade': {key: [round(value, 4) for value in series] for key, series in values.items()},
		'readings': {name: list(triple) for name, triple in readings.items()},
		'exact': [name for name, triple in readings.items()
			if list(triple) == [centre_printed, low_printed, high_printed]]}

(ROOT / 'runs' / 'diagnose.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
for label, entry in report.items():
	print(label, 'printed', entry['printed'])
	for name, triple in entry['readings'].items():
		print('   ', name, triple, 'EXACT' if name in entry['exact'] else '')
