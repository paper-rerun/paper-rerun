# Writes and freezes the claims before any deposited result is read
#
# Read before freezing: the paper PDF, the triage note of 30/11, and from the v1.3.1 zip only code and
# structure: matbench_discovery/metrics.py, preds.py, enums.py, __init__.py, the eleven model YAMLs (for
# pred_col alone), the file listing and the header line of the WBM summary. No metric and no prediction
# value was read. The leaderboard under site/ was never opened: it holds the computed numbers
#
# The printed values are parsed out of the PDF text layer rather than typed in, so a transcription slip
# cannot put a wrong target in the frozen set. The parse was checked against a render of the same page
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')

METRICS = ('F1', 'DAF', 'Prec', 'Acc', 'TPR', 'TNR', 'MAE', 'RMSE', 'R2')

# Model label in Table 1 -> the prediction file and its pred_col, both taken from preds.py and the YAMLs
MODELS = {
	'ORB MPtrj': ('orb/orbff-mptrj-only-v1-20240827.csv.gz', 'e_form_per_atom_orb'),
	'SevenNet': ('sevennet/2024-07-11-sevennet-preds.csv.gz', 'e_form_per_atom_sevennet'),
	'CHGNet': ('chgnet/2023-12-21-chgnet-0.3.0-wbm-IS2RE.csv.gz', 'e_form_per_atom_chgnet'),
	'M3GNet': ('m3gnet/2023-12-28-m3gnet-wbm-IS2RE.csv.gz', 'e_form_per_atom_m3gnet'),
	'ALIGNN': ('alignn/2023-06-02-alignn-wbm-IS2RE.csv.gz', 'e_form_per_atom_alignn'),
	'MEGNet': ('megnet/2022-11-18-megnet-wbm-IS2RE.csv.gz', 'e_form_per_atom_megnet'),
	'CGCNN': ('cgcnn/2023-01-26-cgcnn-ens=10-wbm-IS2RE.csv.gz', 'e_form_per_atom_mp2020_corrected_pred_ens'),
	'CGCNN+P': ('cgcnn/2023-02-05-cgcnn-perturb=5-wbm-IS2RE.csv.gz', 'e_form_per_atom_cgcnn_pred_ens'),
	'Wrenformer': ('wrenformer/2022-11-15-wrenformer-ens=10-IS2RE-preds.csv.gz', 'e_form_per_atom_wrenformer_pred_ens'),
	'BOWSR': ('bowsr/2023-01-23-bowsr-megnet-wbm-IS2RE.csv.gz', 'e_form_per_atom_bowsr_megnet'),
	'Voronoi RF': ('voronoi_rf/2022-11-27-train-test/e-form-preds-IS2RE.csv.gz', 'e_form_per_atom_voronoi_rf'),
}

# Out of scope, each for its own reason
EXCLUDED = {
	'MACE': 'our own triage of 30/11 read MACE results before the targets were frozen, so it is contaminated for us',
	'eqV2 S DeNS': 'no prediction file in the v1.3.1 deposit',
	'Dummy': 'a random classifier, nothing to reproduce',
	'GNoME': 'proprietary, and not a row of Table 1',
	'MatterSim': 'proprietary, and not a row of Table 1',
	'ORB': 'the plain ORB row is not in Table 1; only ORB MPtrj is',
}

# Pull the table rows out of the PDF text layer. Each row is the label, then the nine metrics in the
# header order, then the training set, which always starts with a digit followed by K
text = (ROOT / 'paper' / 'pages.txt').read_text(encoding='utf-8')
page = text.split('=== page 8')[1].split('Table 1:')[0]
numbers = re.compile(r'-?\d+\.\d{3}')

claims = []
for label, (pred_file, pred_col) in MODELS.items():
	start = page.index('\n' + label + '\n') if '\n' + label + '\n' in page else page.index('\n' + label + ' ')
	chunk = page[start:start + 260]
	found = numbers.findall(chunk)
	if len(found) < len(METRICS):
		raise SystemExit(f'only {len(found)} numbers parsed for {label}')
	for metric, value in zip(METRICS, found):
		claims.append(dict(id=f'{label.replace(" ", "_").replace("+", "p")}_{metric}', group='table1',
			model=label, metric=metric, printed=float(value), step=0.001,
			pred_file=pred_file, pred_col=pred_col,
			where=f'Table 1, row {label}, column {metric}'))

# The two counts in the text, which fix the test set and its prevalence
claims.append(dict(id='count_stable', group='counts', metric='n_stable', printed=32942, step=0,
	where='Section "Data" and Table 1 discussion, 32,942 stable materials'))
claims.append(dict(id='count_total', group='counts', metric='n_total', printed=215488, step=0,
	where='Section "Data" and Table 1 discussion, out of 215,488 unique prototypes'))

doc = {
	'paper': 'Riebesell et al., A framework to evaluate machine learning crystal stability predictions, '
		'Nat. Mach. Intell. (2025), doi:10.1038/s42256-025-01055-1, with the correction '
		'doi:10.1038/s42256-025-01117-4 of 2025-09-02. Targets read from the arXiv 2308.14920 PDF, whose '
		'Table 1 carries the same 13 models plus Dummy as the corrected journal table',
	'data': {'zenodo': 'https://zenodo.org/records/13750664', 'version': 'v1.3.1',
		'md5': '4bc4fad1d52eef72ab7356306b2b69ae', 'licence': 'CC BY 4.0',
		'github': 'https://github.com/janosh/matbench-discovery, tag v1.3.1; the folders inside the zip '
			'say c01992a',
		'note': 'the main branch is NOT used: its ground truth was recomputed (2026-11-19-wbm-summary) '
			'after this paper'},
	'frozen_rule': {
		'pipeline': 'as matbench_discovery/preds.py and metrics.py do it in v1.3.1, read before freezing. '
			'Truth is data/wbm/2023-12-13-wbm-summary.csv.gz. Predicted formation energy comes from each '
			'model file above through its pred_col. Any row whose predicted formation energy differs from '
			'e_form_per_atom_mp2020_corrected by more than 5 eV/atom is set to NA. The joined frame is '
			'rounded to 3 decimals BEFORE any metric is computed. Predicted hull distance is '
			'e_above_hull_mp2020_corrected_ppd_mp + predicted e_form - e_form_per_atom_mp2020_corrected',
		'subset': 'Table 1 is the unique-prototype subset: rows where the WBM summary column '
			'unique_prototype is true. The paper states it as 215,488 materials with unique protostructures',
		'threshold': 'stable is hull distance <= 0 eV/atom (STABILITY_THRESHOLD = 0)',
		'nan': 'for the classification metrics a NA prediction counts as predicted unstable. For MAE, RMSE '
			'and R2 the NA rows are dropped from both arrays, which is what metrics.py does',
		'daf': 'preds.py overwrites the DAF from stable_metrics with Precision divided by the prevalence '
			'of the unique-prototype subset of the WBM summary. We follow that',
		'accuracy': 'metrics.py computes it as (TP + TN) / len(each_true) where each_true has already had '
			'its NA rows dropped, while TP and TN come from the full set. We reproduce it as written, not '
			'as we would write it',
		'rounding': 'every metric is rounded to 3 decimals, as preds.py does',
		'score': 'a value matches if |recounted - printed| <= step/2 (step 0.001), is near if '
			'<= 1.5 steps, and misses otherwise. The two counts must match exactly',
		'verdict': 'Reproduced if every claim matches; Partially reproduced if at least half match; '
			'Not reproduced otherwise',
		'excluded': EXCLUDED,
	},
	'claims': claims,
}
payload = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
(ROOT / 'claims.json').write_bytes(payload.encode('utf-8'))
digest = hashlib.sha256(payload.encode('utf-8')).hexdigest()
(ROOT / 'claims.sha256').write_bytes(f'{digest}  claims.json\n'.encode())
(ROOT / 'claims.frozen_at.txt').write_bytes(
	(datetime.datetime.now().astimezone().isoformat(timespec='seconds') + '\n').encode())
print(len(claims), 'claims,', len(MODELS), 'models x', len(METRICS), 'metrics + 2 counts')
print(digest)
for label in MODELS:
	row = [c['printed'] for c in claims if c.get('model') == label]
	print('  %-12s %s' % (label, row))
