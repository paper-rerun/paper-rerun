# Writes and freezes the claims before the data zip is downloaded
# Read before freezing: the article HTML (Nature, CC BY 4.0), Table 1, the triage note of 30/11 (which saw
# file names, three CSV headers and row counts, no values), and the authors' code at tag v1.0.118
# (timeseries_helpers.py, timeseries.py and the processing modules), mainly for the error rules
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')


def number(text):
	return float(text.replace('−', '-').replace(',', '').replace(' ', '').strip())


# Table 1: one row per region plus the global total, as printed on the Nature page
table = []
for line in (ROOT / 'paper' / 'table1.txt').read_text(encoding='utf-8').splitlines():
	cells = [cell.strip() for cell in line.split(' | ')]
	if len(cells) != 7 or cells[0] == 'Region':
		continue
	values = []
	for cell in cells[4:7]:
		centre, error = cell.split('±')
		values.append((number(centre), number(error)))
	table.append({'region': cells[0], 'mwe_per_year': values[0], 'gt_per_year': values[1], 'mm_cumulative': values[2]})
if len(table) != 20:
	raise SystemExit(f'{len(table)} rows in Table 1')


def step(value_text):
	decimals = len(value_text.split('.')[1]) if '.' in value_text else 0
	return 10.0 ** -decimals


raw_cells = {}
for line in (ROOT / 'paper' / 'table1.txt').read_text(encoding='utf-8').splitlines():
	cells = [cell.strip() for cell in line.split(' | ')]
	if len(cells) == 7 and cells[0] != 'Region':
		raw_cells[cells[0]] = cells[4:7]

primary = []
for row in table:
	for column, cell in zip(('mwe_per_year', 'gt_per_year', 'mm_cumulative'), raw_cells[row['region']]):
		centre_text, error_text = (part.replace(' ', '').strip().replace('−', '-').replace(',', '') for part in cell.split('±'))
		primary.append({'id': f"t1_{row['region'][:2].replace(' ', '').lower()}_{column}", 'region': row['region'],
			'quantity': column, 'centre': row[column][0], 'error': row[column][1],
			'centre_step': step(centre_text), 'error_step': step(error_text), 'where': 'Table 1'})

text_claims = [
	('global_total_gt', 'cumulative_gt', -6542, 387, 1, 1, '2000-2023 total, Results'),
	('global_rate_gt', 'gt_per_year', -273, 16, 1, 1, 'abstract and Results'),
	('global_rate_mm', 'mm_per_year', 0.75, 0.04, 0.01, 0.01, 'Results, as a sea-level rate (positive)'),
	('global_cumulative_mm_text', 'mm_cumulative', 18, 1, 1, 1, 'Results, 18 +- 1 mm'),
	('global_by_2023_mm', 'mm_cumulative', 18.1, 0.9, 0.1, 0.1, 'Discussion, 18.1 +- 0.9 mm by 2023'),
	('first_half_rate', 'gt_per_year_2000_2011', -231, 23, 1, 1, 'Results'),
	('second_half_rate', 'gt_per_year_2012_2023', -314, 23, 1, 1, 'Results'),
	('increase_percent', 'increase_percent', 36, 10, 1, 1, 'abstract and Results'),
	('record_2023_gt', 'gt_2023', -548, 120, 1, 1, 'Results, printed as a loss of 548'),
	('record_2023_mm', 'mm_2023', 1.51, 0.33, 0.01, 0.01, 'Results, as a sea-level rate (positive)'),
	('rate_2002_2021_mm', 'mm_per_year_2002_2021', 0.72, 0.04, 0.01, 0.01, 'Results, glaciers 2002-2021'),
]
for name, quantity, centre, error, centre_step, error_step, where in text_claims:
	primary.append({'id': name, 'region': 'Global total', 'quantity': quantity, 'centre': centre, 'error': error,
		'centre_step': centre_step, 'error_step': error_step, 'where': where})

claims = {
	'paper': 'The GlaMBIE Team, Community estimate of global glacier mass changes from 2000 to 2023, Nature 639, 382-388 (2025), doi:10.1038/s41586-024-08545-z',
	'source_of_values': 'the open Nature HTML (CC BY 4.0) and its Table 1 page, read on 2026-12-02',
	'data': {'url': 'https://wgms.ch/downloads/GlaMBIE_Data_DOI_10.5904_wgms-glambie-2024-07.zip',
		'doi': '10.5904/wgms-glambie-2024-07', 'bytes_seen_by_triage': 771652,
		'rights': 'Open access under requirement of correct citation (WGMS page); no CC licence named'},
	'code': {'repository': 'https://github.com/earthwave/glambie', 'tag': 'v1.0.118',
		'commit': '7a7b232102a2697b6ac2de7480f12c142b9ca6c1', 'zenodo': '10.5281/zenodo.14186227'},
	'frozen_rule': {
		'series': 'the combined estimate among observation methods. Regions from the hydrological-year files, the global total from the calendar-year file, as the Table 1 footnote says',
		'rate': 'mean of the 24 annual values 2000 to 2023 (the code uses START_VS_END for trends; for annual steps the sum divided by the number of years is the same thing)',
		'rate_error': 'sqrt(sum of squared annual errors) / number of years, as get_total_trend does with calculate_as_errors',
		'cumulative': 'sum of the annual values; its error is sqrt(sum of squared annual errors), as derivative_to_cumulative does',
		'sea_level': 'mm = -Gt / 362.5, per the Methods',
		'level': 'Methods says equations are 1 sigma and published values 1.96 sigma. If the dataset documentation says its error columns are 1 sigma, we multiply by 1.96; if it says 95%, we do not. This is decided from the documentation files in the zip before any CSV value is opened. If the documentation says nothing, the primary reading multiplies by 1.96, because the v1.0.118 code we read has no 1.96 factor, and the secondary reading does not.',
		'halves': '2000-2011 and 2012-2023, twelve years each, same rules',
		'increase': '(second-half rate / first-half rate - 1) x 100. Its error rule is not stated; we score the centre, and report independent propagation of the two half-rate errors as a secondary reading.',
		'mwe': 'the combined_mwe column with the same mean and error rules',
		'tolerance': 'a number reproduces when it is within half of its last printed step. A claim needs its centre and its error. Up to two steps is a near miss.',
		'verdict': 'Reproduced if all claims reproduce, Not reproduced if fewer than half do, Partially reproduced otherwise',
	},
	'secondary_readings_declared_in_advance': {
		'global_from_regions': 'the global numbers as the sum of the 19 regional hydrological-year series, with errors in quadrature, next to the calendar-year file',
		'correlated_errors': 'rate and cumulative errors with fully correlated annual errors (plain sums), to show how much the independence assumption matters',
		'other_level': 'whichever of the 1 sigma and 1.96 sigma readings the primary does not use',
	},
	'seen_before_freezing': {
		'internal': '18.05 +- 1.07 mm in Table 1 and 18.1 +- 0.9 mm in the Discussion are the same quantity with different errors. One of them may not reproduce. 18 +- 1 mm in Results agrees with Table 1.',
		'triage': 'file names, three CSV headers (column names), row counts (24 rows in the global and Alaska files), 20 files under calendar_years and 19 under hydrological_years. No values.',
	},
	'also_checked_unscored': ['regional shares of global loss (Alaska 22%, Canadian Arctic 20%, Greenland 13%, Southern Andes 10%)',
		'14 of 19 regions lose more in the second half', 'four years above 400 Gt per year in 2019-2023',
		'relative losses since 2000 against the Table 1 masses (Central Europe -39% and others)'],
	'primary': primary,
}
payload = json.dumps(claims, indent=1, ensure_ascii=False).encode('utf-8')
(ROOT / 'claims.json').write_bytes(payload)
(ROOT / 'claims.sha256').write_bytes((hashlib.sha256(payload).hexdigest() + '  claims.json\n').encode('ascii'))
(ROOT / 'claims.frozen_at.txt').write_bytes((datetime.datetime.now().astimezone().isoformat() + '\n').encode('ascii'))
print(len(primary), 'claims frozen', hashlib.sha256(payload).hexdigest())
