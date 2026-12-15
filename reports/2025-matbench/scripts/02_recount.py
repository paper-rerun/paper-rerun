# Recounts every frozen claim from the v1.3.1 zip, following matbench_discovery/preds.py and metrics.py
# The zip is read in memory and never unpacked, and no code from it is imported or run
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / 'data' / 'dl' / 'mbd.zip'
BASE = 'janosh-matbench-discovery-c01992a/'
SUMMARY = BASE + 'data/wbm/2023-12-13-wbm-summary.csv.gz'
EACH_TRUE = 'e_above_hull_mp2020_corrected_ppd_mp'
E_FORM_DFT = 'e_form_per_atom_mp2020_corrected'
MAX_ERROR = 5.0
THRESHOLD = 0

digest = hashlib.md5()
with ZIP.open('rb') as handle:
	for block in iter(lambda: handle.read(1 << 20), b''):
		digest.update(block)
if digest.hexdigest() != '4bc4fad1d52eef72ab7356306b2b69ae':
	raise SystemExit('zip md5 differs from Zenodo')
payload = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(payload).hexdigest() != (ROOT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
claims = json.loads(payload)['claims']

archive = zipfile.ZipFile(ZIP)


def read_csv_gz(name, **kwargs):
	return pd.read_csv(io.BytesIO(gzip.decompress(archive.read(name))), **kwargs)


def r2_score(true, pred):
	"""sklearn's r2_score, which is not installed here. One line, so no new dependency."""
	residual = ((true - pred) ** 2).sum()
	total = ((true - true.mean()) ** 2).sum()
	return 1 - residual / total


df_wbm = read_csv_gz(SUMMARY).set_index('material_id')
models = {}
for claim in claims:
	if claim['group'] == 'table1':
		models[claim['model']] = (claim['pred_file'], claim['pred_col'])

# Join every model's predicted formation energy onto the summary, then clean, then round once
df = df_wbm.copy()
dropped = {}
for label, (pred_file, pred_col) in models.items():
	preds = read_csv_gz(BASE + 'models/' + pred_file).set_index('material_id')
	if pred_col not in preds:
		raise SystemExit(f'{pred_col} missing from {pred_file}')
	df[label] = preds[pred_col]
	bad = (df[label] - df[E_FORM_DFT]).abs() > MAX_ERROR
	dropped[label] = dict(over_threshold=int(bad.sum()), missing=int(df[label].isna().sum()))
	df.loc[bad, label] = np.nan
df = df.round(3)

uniq = df[df_wbm['unique_prototype']]
prevalence = (df_wbm.query('unique_prototype')[EACH_TRUE] <= THRESHOLD).mean()
counts = {'n_total': int(len(uniq)), 'n_stable': int((uniq[EACH_TRUE] <= THRESHOLD).sum())}


def stable_metrics(each_true, each_pred):
	actual_pos = each_true <= THRESHOLD
	model_pos = (each_pred <= THRESHOLD) & each_pred.notna()
	model_neg = (each_pred > THRESHOLD) | each_pred.isna()  # NA counts as predicted unstable
	true_pos = int((actual_pos & model_pos).sum())
	false_neg = int((actual_pos & model_neg).sum())
	false_pos = int((~actual_pos & model_pos).sum())
	true_neg = int((~actual_pos & model_neg).sum())

	precision = true_pos / (true_pos + false_pos)
	recall = true_pos / (true_pos + false_neg)
	# Regression metrics drop the NA rows, which is also what shortens the Accuracy denominator below
	keep = each_true.notna() & each_pred.notna()
	true, pred = each_true[keep].to_numpy(), each_pred[keep].to_numpy()
	return {
		'F1': 2 * precision * recall / (precision + recall),
		'DAF': precision / prevalence,
		'Prec': precision,
		'Acc': (true_pos + true_neg) / len(true),
		'TPR': recall,
		'TNR': true_neg / (true_neg + false_pos),
		'MAE': np.abs(true - pred).mean(),
		'RMSE': (((true - pred) ** 2).mean()) ** 0.5,
		'R2': r2_score(true, pred),
		'_counts': dict(TP=true_pos, FN=false_neg, FP=false_pos, TN=true_neg, n_kept=int(keep.sum())),
	}


got = {}
for label in models:
	each_pred = uniq[EACH_TRUE] + uniq[label] - uniq[E_FORM_DFT]
	got[label] = stable_metrics(uniq[EACH_TRUE], each_pred)


def score(value, printed, step):
	if step == 0:
		return 'match' if value == printed else 'miss'
	diff = abs(value - printed)
	if diff <= step / 2 + 1e-12:
		return 'match'
	return 'near' if diff <= 1.5 * step + 1e-12 else 'miss'


results = []
for claim in claims:
	entry = dict(claim)
	if claim['group'] == 'counts':
		entry['got'] = counts[claim['metric']]
	else:
		entry['got'] = round(float(got[claim['model']][claim['metric']]), 3)
	entry['score'] = score(entry['got'], claim['printed'], claim['step'])
	results.append(entry)

tally = {'match': 0, 'near': 0, 'miss': 0}
for entry in results:
	tally[entry['score']] += 1
by_model = {}
for entry in results:
	key = entry.get('model', 'counts')
	by_model.setdefault(key, {'match': 0, 'near': 0, 'miss': 0})[entry['score']] += 1

(ROOT / 'runs').mkdir(exist_ok=True)
(ROOT / 'runs' / 'recount.json').write_text(json.dumps({
	'tally': tally, 'by_model': by_model, 'counts': counts, 'prevalence': float(prevalence),
	'dropped': dropped, 'raw': {k: {m: float(v) for m, v in r.items() if m != '_counts'} | {'_counts': r['_counts']}
		for k, r in got.items()}, 'results': results}, indent=1), encoding='utf-8')

print(json.dumps(tally), '| prevalence %.6f' % prevalence, '| counts', counts)
for label, score_row in by_model.items():
	print('  %-12s %s' % (label, score_row))
print('\nnao bateram:')
for entry in results:
	if entry['score'] != 'match':
		print('  %-22s printed %-9s got %-9s %s' % (entry['id'], entry['printed'], entry['got'], entry['score']))
