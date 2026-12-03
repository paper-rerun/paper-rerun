# The four statements listed as "also checked, unscored" in claims.json
import csv
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'glambie.zip')
RESULTS = 'glambie_results_20240716/'


def column(name, key):
	reader = csv.DictReader(io.StringIO(archive.read(RESULTS + name).decode('utf-8')))
	return [float(row[key]) for row in reader]


regional = {}
starts = {}
differences = {}
for name in archive.namelist():
	if name.startswith(RESULTS + 'hydrological_years/') and name.endswith('.csv'):
		number = int(name.split('/')[-1].split('_')[0])
		regional[number] = column(name.split(RESULTS)[1], 'combined_gt')
		starts[number] = column(name.split(RESULTS)[1], 'start_dates')
total = sum(sum(values) for values in regional.values())
share = {number: 100 * sum(values) / total for number, values in regional.items()}
print('1. Shares of the summed regional loss: Alaska {:.1f}%, Canadian Arctic {:.1f}%, Greenland periphery {:.1f}%, Southern Andes {:.1f}%'.format(
	share[1], share[3] + share[4], share[5], share[17]), '(printed 22, 20, 13, 10)')

increased = []
for number, values in sorted(regional.items()):
	# Split by year as the text does (2000-2011 and 2012-2023); floor(start + 0.3) names a hydrological year
	labels = [int(start + 0.3) for start in starts[number]]
	early = [value for value, year in zip(values, labels) if year <= 2011]
	late = [value for value, year in zip(values, labels) if year >= 2012]
	first, second = sum(early) / len(early), sum(late) / len(late)
	differences[number] = round(second - first, 3)
	if second < first:
		increased.append(number)
print(f'2. Regions losing more in the second half: {len(increased)} of 19 (printed 14), i.e. all but {sorted(set(range(1, 20)) - set(increased))}')
print('   the paper names Iceland (6) and Scandinavia (8) as slowing down; second minus first half, Gt/yr:', differences)

global_gt = column('calendar_years/0_global.csv', 'combined_gt')
years = list(range(2000, 2024))
big = [(year, round(value, 1)) for year, value in zip(years, global_gt) if value < -400]
print('3. Years with a loss above 400 Gt:', big, '(printed: 4 years, all in 2019-2023)')

masses = {}
for line in (ROOT / 'paper' / 'table1.txt').read_text(encoding='utf-8').splitlines():
	cells = [cell.strip() for cell in line.split(' | ')]
	if len(cells) == 7 and cells[0][:2].isdigit():
		masses[int(cells[0][:2])] = float(cells[2].split('±')[0].replace(',', '').replace(' ', '').strip())
relative = {number: 100 * sum(regional[number]) / masses[number] for number in masses}
print('4. Loss since 2000 against the Table 1 mass:', {n: round(v, 1) for n, v in sorted(relative.items())})
print('   printed: Central Europe (11) -39, Caucasus (12) -35, New Zealand (18) -29, Asia North (10) -23, Western Canada (2) -23, low latitudes (16) -20; large regions 2 to 12; global about 5')
print('   global: {:.1f}% of {:.0f} Gt'.format(100 * sum(global_gt) / 121728, 121728))
(ROOT / 'runs' / 'out' / 'unscored.json').write_text(json.dumps({'shares': share, 'increased': increased, 'over_400': big,
	'relative_percent': relative}, indent=1), encoding='utf-8')
