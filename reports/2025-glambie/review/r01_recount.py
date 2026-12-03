# Independent recount for the review. Written from the paper and the data docs, not from scripts/
# Reads the zip and claims.json, writes nothing outside review/
import csv
import io
import json
import math
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
BASE = Path(__file__).resolve().parent.parent
ZIP = zipfile.ZipFile(BASE / 'data' / 'glambie.zip')
RES = 'glambie_results_20240716/'
OCEAN = 362.5


def load(path):
	text = ZIP.read(RES + path).decode('utf-8')
	table = []
	for row in csv.DictReader(io.StringIO(text)):
		parsed = {}
		for key, value in row.items():
			if value is None or value == '':
				parsed[key] = None
				continue
			try:
				parsed[key] = float(value)
			except ValueError:
				parsed[key] = value
		table.append(parsed)
	return table


def file_for(folder, number):
	matches = [n for n in ZIP.namelist() if n.startswith(RES + folder + '/') and n.rsplit('/', 1)[1].startswith(f'{number}_')]
	assert len(matches) == 1, (folder, number, matches)
	return matches[0][len(RES):]


def stats(table, key, scale):
	values = [r[key] for r in table]
	errors = [r[key + '_errors'] * scale for r in table]
	count = len(values)
	quad = math.sqrt(sum(e * e for e in errors))
	return {'n': count, 'mean': sum(values) / count, 'mean_err': quad / count, 'sum': sum(values), 'sum_err': quad}


claims = json.loads((BASE / 'claims.json').read_text(encoding='utf-8'))


def ours(readings_scale, hydro_override=None):
	out = {}
	for number in range(1, 20):
		table = load(file_for('hydrological_years', number)) if hydro_override is None else hydro_override(number)
		gt = stats(table, 'combined_gt', readings_scale)
		mwe = stats(table, 'combined_mwe', readings_scale)
		out[number] = {
			'mwe_per_year': (mwe['mean'], mwe['mean_err']),
			'gt_per_year': (gt['mean'], gt['mean_err']),
			'mm_cumulative': (-gt['sum'] / OCEAN, gt['sum_err'] / OCEAN),
		}
	glob = load('calendar_years/0_global.csv')
	assert [r['start_dates'] for r in glob] == [float(y) for y in range(2000, 2024)]
	gt = stats(glob, 'combined_gt', readings_scale)
	mwe = stats(glob, 'combined_mwe', readings_scale)
	first = stats(glob[:12], 'combined_gt', readings_scale)
	second = stats(glob[12:], 'combined_gt', readings_scale)
	mid = stats(glob[2:22], 'combined_gt', readings_scale)
	last = glob[23]
	out[0] = {'mwe_per_year': (mwe['mean'], mwe['mean_err']), 'gt_per_year': (gt['mean'], gt['mean_err']),
		'mm_cumulative': (-gt['sum'] / OCEAN, gt['sum_err'] / OCEAN)}
	text = {
		'global_total_gt': (gt['sum'], gt['sum_err']),
		'global_rate_gt': (gt['mean'], gt['mean_err']),
		'global_rate_mm': (-gt['mean'] / OCEAN, gt['mean_err'] / OCEAN),
		'global_cumulative_mm_text': (-gt['sum'] / OCEAN, gt['sum_err'] / OCEAN),
		'global_by_2023_mm': (-gt['sum'] / OCEAN, gt['sum_err'] / OCEAN),
		'first_half_rate': (first['mean'], first['mean_err']),
		'second_half_rate': (second['mean'], second['mean_err']),
		'increase_percent': (100 * (second['mean'] / first['mean'] - 1), None),
		'record_2023_gt': (last['combined_gt'], last['combined_gt_errors'] * readings_scale),
		'record_2023_mm': (-last['combined_gt'] / OCEAN, last['combined_gt_errors'] * readings_scale / OCEAN),
		'rate_2002_2021_mm': (-mid['mean'] / OCEAN, mid['mean_err'] / OCEAN),
	}
	return out, text


def judge(value, printed, step):
	return abs(value - printed) / step


def score(scale, hydro_override=None):
	regional, text = ours(scale, hydro_override)
	rows = []
	for c in claims['primary']:
		if c['where'] == 'Table 1':
			number = 0 if c['region'] == 'Global total' else int(c['region'][:2])
			centre, error = regional[number][c['quantity']]
		else:
			centre, error = text[c['id']]
		printed = c['centre']
		# Printed losses in the text are positive numbers; the data have negative Gt
		if c['quantity'] in ('cumulative_gt', 'gt_per_year', 'gt_per_year_2000_2011', 'gt_per_year_2012_2023', 'gt_2023') and printed > 0:
			printed = -printed
		miss_c = judge(centre, printed, c['centre_step'])
		miss_e = 0.0 if error is None else judge(error, c['error'], c['error_step'])
		worst = max(miss_c, miss_e)
		verdict = 'R' if worst <= 0.5 + 1e-9 else ('N' if worst <= 2 + 1e-9 else 'X')
		rows.append((c['id'], printed, c['error'], centre, error, miss_c, miss_e, verdict))
	return rows


if __name__ == '__main__':
	for label, scale in (('as stored', 1.0), ('x1.96', 1.96)):
		rows = score(scale)
		counts = {v: sum(r[-1] == v for r in rows) for v in 'RNX'}
		print(f'== {label}: reproduced {counts["R"]}, near miss {counts["N"]}, not reproduced {counts["X"]}')
		for r in rows:
			if r[-1] != 'R' or label == 'as stored':
				err = 'None' if r[4] is None else f'{r[4]:.4f}'
				print(f'  {r[-1]} {r[0]:28} printed {r[1]} ± {r[2]}  ours {r[3]:.4f} ± {err}  steps c {r[5]:.3f} e {r[6]:.3f}')
	# Compare with the draft's score.json
	draft = json.loads((BASE / 'runs' / 'out' / 'score.json').read_text(encoding='utf-8'))
	for label, key, scale in (('as stored', 'secondary_as_stored', 1.0), ('x1.96', 'primary_1.96', 1.96)):
		mine = {r[0]: r for r in score(scale)}
		worst = 0.0
		for d in draft[key]['rows']:
			m = mine[d['id']]
			worst = max(worst, abs(m[3] - d['ours'][0]))
			if m[4] is not None:
				worst = max(worst, abs(m[4] - d['ours'][1]))
			code = {'reproduced': 'R', 'near miss': 'N', 'not reproduced': 'X'}[d['verdict']]
			if code != m[-1]:
				print('VERDICT DIFFERS', label, d['id'], code, m[-1])
		print(f'{label}: largest numeric difference to score.json {worst:.2e}; draft counts {draft[key]["counts"]}')
