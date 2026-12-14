# Summary of the bar geometry test: for every bar of Fig. 1, 4, 5 and S4, the figure count implied by its height
# under (a) the frozen denominator (all cases), (b) reading D (loaded only), (c) D without 7QFM_AY3.
# Reports how far each implied count is from a whole number and how many differ from the CSV count
import json
import runpy
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
saved = sys.stdout
sys.stdout = io.StringIO()
r03 = runpy.run_path(str(HERE / 'r03_dropped_case.py'))
sys.stdout = saved
bars = json.loads((HERE / 'r02_recount.json').read_text(encoding='utf-8'))['bars']

summary = {}
for name, drop, loaded_only in (('frozen_all_cases', set(), False), ('D_loaded_only', set(), True), ('D_minus_7QFM_AY3', {'7QFM_AY3'}, True)):
	worst = 0.0
	total = 0
	differ = []
	for bar in bars:
		if bar['bar'] is None:
			continue
		if bar['dataset'] == 'astex':
			hits, n = bar['D'] if loaded_only else bar['A']
			if bar['post'] == 'energy minimization':
				hits, n = bar['D'] if loaded_only else bar['B']
		else:
			if loaded_only:
				hits, n, _ = r03['implied'](bar, drop)
			else:
				hits, n = bar['B'] if bar['post'] == 'energy minimization' else bar['A']
		figure_count = bar['bar'] * n / 100.0
		fraction = abs(figure_count - round(figure_count))
		worst = max(worst, fraction)
		total += 1
		if round(figure_count) != hits:
			differ.append([bar['figure'], bar['method'], bar['post'], bar['subset'], bar['metric'], hits, round(figure_count, 2), n])
	summary[name] = {'bars': total, 'max_distance_from_whole_number': round(worst, 3), 'bars_whose_count_differs_from_csv': len(differ), 'differences': differ}
(HERE / 'r08_bar_summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
for name, entry in summary.items():
	print(name, entry['bars'], 'max frac', entry['max_distance_from_whole_number'], 'differ', entry['bars_whose_count_differs_from_csv'])
	for diff in entry['differences']:
		print('   ', diff)
