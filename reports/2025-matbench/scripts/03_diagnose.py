# Post hoc, for the two things that missed
#
# A. the stable count. The frozen rule rounds the whole frame to 3 decimals before anything else, which is
#    what preds.py does, and then counts 33,374 stable. The paper says 32,942. Reading A below counts on the
#    unrounded summary
# B. ORB MPtrj. Its Table 1 row says Date Added 2024-10-14, after the v1.3.1 deposit was cut. Reading B
#    lines every model's date_added up against whether its row reproduces
import gzip
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
archive = zipfile.ZipFile(ROOT / 'data' / 'dl' / 'mbd.zip')
BASE = 'janosh-matbench-discovery-c01992a/'
EACH_TRUE = 'e_above_hull_mp2020_corrected_ppd_mp'
E_FORM_DFT = 'e_form_per_atom_mp2020_corrected'

summary = pd.read_csv(io.BytesIO(gzip.decompress(
	archive.read(BASE + 'data/wbm/2023-12-13-wbm-summary.csv.gz')))).set_index('material_id')
uniq_raw = summary[summary['unique_prototype']]

report = {'A_stable_count': {
	'printed': 32942,
	'unrounded': int((uniq_raw[EACH_TRUE] <= 0).sum()),
	'rounded_to_3': int((uniq_raw[EACH_TRUE].round(3) <= 0).sum()),
	'prevalence_unrounded': float((uniq_raw[EACH_TRUE] <= 0).mean()),
	'note': 'preds.py takes the prevalence that feeds DAF from the unrounded df_wbm, but classifies from '
		'the frame it has already rounded to 3 decimals. The two disagree by the materials whose hull '
		'distance sits in (0, 0.0005]',
}}
report['A_stable_count']['gap'] = (report['A_stable_count']['rounded_to_3']
	- report['A_stable_count']['unrounded'])

# B: every model's declared date against the deposit and against our recount
recount = json.loads((ROOT / 'runs' / 'recount.json').read_text(encoding='utf-8'))
dates = {}
for name in archive.namelist():
	if name.startswith(BASE + 'models/') and name.endswith(('.yml', '.yaml')):
		text = archive.read(name).decode('utf-8', errors='replace')
		label = date = None
		for line in text.splitlines():
			if line.startswith('model_name:'):
				label = line.split(':', 1)[1].strip().strip('"\'')
			if line.startswith('date_added:'):
				date = line.split(':', 1)[1].split('#')[0].strip().strip('"\'')
		if label and date:
			dates[label] = date

rows = []
for label, scores in recount['by_model'].items():
	if label == 'counts':
		continue
	rows.append({'model': label, 'date_added_yaml': dates.get(label), 'match': scores['match'],
		'near': scores['near'], 'miss': scores['miss']})
rows.sort(key=lambda row: row['date_added_yaml'] or '')
report['B_dates'] = {
	'rows': rows,
	'zenodo_published': '2024-09, v1.3.1',
	'table1_date_added': {'eqV2 S DeNS': '2024-10-18', 'ORB MPtrj': '2024-10-14', 'SevenNet': '2024-07-13'},
	'orb_file_in_deposit': 'models/orb/orbff-mptrj-only-v1-20240827.csv.gz, dated 2024-08-27',
	'note': 'Table 1 gives ORB MPtrj a Date Added of 2024-10-14 and eqV2 one of 2024-10-18, both after the '
		'deposit. eqV2 has no file in it at all, and the ORB MPtrj file it does hold is from 2024-08-27',
}

(ROOT / 'runs' / 'diagnose.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
print('A. contagem de estaveis')
for key, value in report['A_stable_count'].items():
	if key != 'note':
		print('   %-22s %s' % (key, value))
print('\nB. data declarada x recontagem')
for row in rows:
	print('   %-12s %-12s %d match, %d near, %d miss'
		% (row['model'], row['date_added_yaml'], row['match'], row['near'], row['miss']))
