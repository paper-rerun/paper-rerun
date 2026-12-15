# Writes and freezes the claims before any data value is read
# Read before freezing: the paper PDF (ESSD, CC BY 4.0), the triage note of 30/11, issue #20 of
# ClimateIndicator/data (about a sea-level file, not our targets), the headers of the deposited CSVs, their
# time / timebound_lower / timebound_upper / notes columns, and the .metadata.yml of the three headlines
# files. No data value was read. Assessment-Update-2024_GMST_headlines.csv was not opened at all: it may
# hold the assessment itself, which would make the recount circular
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')

claims = []


def add(**fields):
	claims.append(fields)


# Table 6. Four components by four computable columns. Columns (i) are quoted from AR6 and SR1.5, so they
# are not computable from this deposit and are not targets. The estimator is stated in Section 8.2:
# "the best estimate is given as the 0.01 degC-precision mean of the 50th percentiles from each method, and
# the likely range is given as the smallest 0.1 degC precision range that envelops the 5th to 95th
# percentile ranges of each method"
TABLE6 = {
	# component: ((ii) 2010-2019, (iii) 2015-2024, (ii) 2017, (iii) 2024)
	'anthropogenic': ((1.09, 0.9, 1.3), (1.22, 1.0, 1.5), (1.13, 0.9, 1.3), (1.36, 1.1, 1.7)),
	'ghg': ((1.40, 1.0, 1.9), (1.51, 1.0, 2.0), (1.45, 1.0, 1.9), (1.62, 1.1, 2.1)),
	'other_human_forcing': ((-0.30, -0.8, 0.1), (-0.28, -0.8, 0.1), (-0.31, -0.8, 0.1), (-0.26, -0.8, 0.1)),
	'natural': ((0.05, -0.1, 0.2), (0.05, -0.1, 0.2), (0.05, -0.1, 0.2), (0.04, -0.1, 0.2)),
}
COLUMNS = [
	('decade_2010_2019', 'decade', 2015, 'Table 6 (a)(ii), repeat calculation for 2010-2019'),
	('decade_2015_2024', 'decade', 2020, 'Table 6 (a)(iii), updated value for 2015-2024'),
	('single_2017', 'single_year', 2017.5, 'Table 6 (b)(ii), repeat calculation for 2017'),
	('single_2024', 'single_year', 2024.5, 'Table 6 (b)(iii), updated value for 2024'),
]
for component, cells in TABLE6.items():
	for (column, kind, row_label, where), (centre, low, high) in zip(COLUMNS, cells):
		add(id=f't6_{component}_{column}', group='table6', component=component, column=column, row_kind=kind,
			row_label=row_label, centre=centre, range_low=low, range_high=high,
			centre_step=0.01, range_step=0.1, where=where)

# Table 7, the anthropogenic warming rate in degC per decade, same assessment recipe applied to the
# *_GMST_rates.csv files
add(id='t7_rate_2010_2019', group='table7', component='anthropogenic', column='decade_2010_2019',
	row_kind='rate', row_label=2015, centre=0.26, range_low=0.2, range_high=0.4, centre_step=0.01,
	range_step=0.1, where='Table 7 (ii), repeat calculation for 2010-2019')
add(id='t7_rate_2015_2024', group='table7', component='anthropogenic', column='decade_2015_2024',
	row_kind='rate', row_label=2020, centre=0.27, range_low=0.2, range_high=0.4, centre_step=0.01,
	range_step=0.1, where='Table 7 (iii), updated value for 2015-2024')

# Table 5, centres only: the paper says the very likely ranges come from AR6, and the deposited
# decadal/annual files carry no uncertainty columns
for name, series, row_label, centre, where in (
	('t5_gmst_10yr', 'GMST', 2020, 1.24, 'Table 5, global most recent 10 years, to 2015-2024'),
	('t5_land_10yr', 'Land', 2020, 1.79, 'Table 5, land most recent 10 years, to 2015-2024'),
	('t5_ocean_10yr', 'Ocean', 2020, 1.02, 'Table 5, ocean most recent 10 years, to 2015-2024'),
):
	add(id=name, group='table5', series=series, row_kind='decade', row_label=row_label, centre=centre,
		centre_step=0.01, where=where)
add(id='t5_gmst_20yr', group='table5', series='GMST', row_kind='mean_of_years', years=(2005, 2024),
	centre=1.09, centre_step=0.01, where='Table 5, global most recent 20 years, to 2005-2024')

# Section 7 text
add(id='text_decade_difference', group='text', series='GMST', row_kind='decade_difference',
	centre=0.31, centre_step=0.01, where='Section 7.1, the 2015-2024 decade was 0.31 degC warmer than 2005-2014')
add(id='text_2024_annual', group='text', series='GMST', row_kind='annual', row_label=2024.5, centre=1.52,
	centre_step=0.01, where='Section 7.2, 2024 reached 1.52 +- 0.13 degC')
add(id='text_2023_annual', group='text', series='GMST', row_kind='annual', row_label=2023.5, centre=1.44,
	centre_step=0.01, where='Section 7.2, 2023 best estimate 1.44 degC')
add(id='text_2016_gap', group='text', series='GMST', row_kind='annual_difference', years=(2023.5, 2016.5),
	centre=0.16, centre_step=0.01, where='Section 7.2, 2023 beat 2016 by 0.16 degC')

# Emissions: the sum of the five deposited components, averaged over the decade. The +- 5.2 is an
# uncertainty the deposited file cannot give, so only the centre is a target
add(id='emissions_decade', group='emissions', row_kind='mean_of_years', years=(2014, 2023), centre=53.6,
	centre_step=0.1, where='Abstract and Section 2, 53.6 +- 5.2 Gt CO2e per year for 2014-2023')

doc = {
	'paper': 'Forster et al., Indicators of Global Climate Change 2024, Earth Syst. Sci. Data 17, 2641-2680 (2025), doi:10.5194/essd-17-2641-2025, CC BY 4.0',
	'data': {'zenodo': 'https://zenodo.org/records/15639576', 'version': 'v2025.06.11',
		'md5': '620c3673fcfc6dc2113a28e6815423db', 'licence': 'CC BY 4.0',
		'github': 'https://github.com/ClimateIndicator/data, tag v2025.06.11, commit 77a147e1',
		'note': 'v2025.06.25 changes only two sea-level files, which are not targets here'},
	'frozen_rule': {
		'assessment': 'as Section 8.2 states it. Centre: the mean of the p50 of the three methods (Walsh = GWI, Ribes = KCC, Gillett = ROF), rounded to 0.01. Range: the smallest range on a 0.1 grid that covers every method p05 to p95, so floor(min p05 / 0.1) * 0.1 and ceil(max p95 / 0.1) * 0.1',
		'methods': 'Walsh = GWI, Ribes = KCC, Gillett = ROF. Taken from the author lists and the metadata; the Supplement that states it was not available to us',
		'decade_rows': 'the headlines row whose timebound pair is (2010, 2020) for 2010-2019 and (2015, 2025) for 2015-2024',
		'single_year_rows': 'the headlines files hold two rows per single-year label, with the same timebound pair. In Walsh and Gillett the second carries the note "SR15 definition"; Ribes has no notes. PRIMARY: the row marked "SR15 definition", and for Ribes the second occurrence, since Table 6 column (b) is the SR1.5 definition, a 30-year mean centred on the year. SECONDARY, declared here: the first occurrence in all three files',
		'table5': 'decadal_averages.csv, the row whose timebound pair is (2015, 2025), columns GMST, Land and Ocean. The 20-year value is the mean of annual_averages.csv over 2005.5 to 2024.5',
		'decade_difference': 'the 2015-2024 decadal mean minus the 2005-2014 one, both from decadal_averages.csv by their timebound pairs',
		'emissions': 'the sum of the five components of greehouse_gas_emissions_co2eq.csv (the deposited file name is misspelled), averaged over the rows 2014.5 to 2023.5. The file carries no total column',
		'score': 'a centre matches if it rounds to the printed value at its printed precision (|diff| <= step/2 + 1e-9), is near if |diff| <= 1.5 steps, and misses otherwise. A range matches only if both edges match exactly at 0.1 precision',
		'verdict': 'Reproduced if every claim matches; Partially reproduced if at least half match; Not reproduced otherwise. Centres and ranges are counted as separate claims',
		'excluded': 'columns (i) of Tables 6 and 7, which are quoted from AR6 and SR1.5; the very likely ranges of Table 5, which the paper takes from AR6; and the +- 5.2 on the emissions, which the deposited file cannot give',
	},
	'claims': claims,
}
text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
(ROOT / 'claims.json').write_bytes(text.encode('utf-8'))
digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
(ROOT / 'claims.sha256').write_bytes(f'{digest}  claims.json\n'.encode())
(ROOT / 'claims.frozen_at.txt').write_bytes((datetime.datetime.now().astimezone().isoformat(timespec='seconds') + '\n').encode())
groups = {}
for claim in claims:
	groups[claim['group']] = groups.get(claim['group'], 0) + 1
print(len(claims), groups, digest)
