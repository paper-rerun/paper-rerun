# Recounts the ORB MPtrj and eqV2 S DeNS rows of Table 1 from the files at commit 3b10be1c, with the truth and
# the metrics of v1.3.1. The metric functions are the ones in 02_recount.py, copied unchanged
#
# Control: the ORB v1 file of the deposit goes through the same path and has to give the 2026-12-15 numbers
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'later_files'
ZIP = ROOT / 'data' / 'dl' / 'mbd.zip'
BASE = 'janosh-matbench-discovery-c01992a/'
EACH_TRUE = 'e_above_hull_mp2020_corrected_ppd_mp'
E_FORM_DFT = 'e_form_per_atom_mp2020_corrected'
MAX_ERROR = 5.0
THRESHOLD = 0

if hashlib.md5(ZIP.read_bytes()).hexdigest() != '4bc4fad1d52eef72ab7356306b2b69ae':
	raise SystemExit('zip md5 differs from Zenodo')
payload = (OUT / 'claims.json').read_bytes()
if hashlib.sha256(payload).hexdigest() != (OUT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
doc = json.loads(payload)
archive = zipfile.ZipFile(ZIP)


def read_csv_gz(raw):
	return pd.read_csv(io.BytesIO(gzip.decompress(raw)))


def r2_score(true, pred):
	"""sklearn's r2_score, which is not installed here. One line, so no new dependency."""
	residual = ((true - pred) ** 2).sum()
	total = ((true - true.mean()) ** 2).sum()
	return 1 - residual / total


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


def score(value, printed, step):
	if step == 0:
		return 'match' if value == printed else 'miss'
	diff = abs(value - printed)
	if diff <= step / 2 + 1e-12:
		return 'match'
	return 'near' if diff <= 1.5 * step + 1e-12 else 'miss'


df_wbm = read_csv_gz(archive.read(BASE + 'data/wbm/2023-12-13-wbm-summary.csv.gz')).set_index('material_id')
prevalence = (df_wbm.query('unique_prototype')[EACH_TRUE] <= THRESHOLD).mean()


def recount(raw, pred_col):
	df = df_wbm[[EACH_TRUE, E_FORM_DFT]].copy()
	df['pred'] = read_csv_gz(raw).set_index('material_id')[pred_col]
	missing = int(df['pred'].isna().sum())
	bad = (df['pred'] - df[E_FORM_DFT]).abs() > MAX_ERROR
	df.loc[bad, 'pred'] = np.nan
	uniq = df.round(3)[df_wbm['unique_prototype']]
	metrics = stable_metrics(uniq[EACH_TRUE], uniq[EACH_TRUE] + uniq['pred'] - uniq[E_FORM_DFT])
	return metrics, dict(missing=missing, over_threshold=int(bad.sum()))


control, _ = recount(archive.read(BASE + 'models/orb/orbff-mptrj-only-v1-20240827.csv.gz'), 'e_form_per_atom_orb')
before = json.loads((ROOT / 'runs' / 'recount.json').read_text(encoding='utf-8'))['raw']['ORB MPtrj']
for metric, value in before.items():
	if metric == '_counts':
		assert control[metric] == value, metric
	else:
		assert abs(control[metric] - value) < 1e-9, metric
print('control ok: ORB v1 gives the 2026-12-15 numbers')

raw_results, dropped = {}, {}
for label, spec in doc['files'].items():
	raw = (ROOT / 'data' / 'dl_later' / Path(spec['path']).name).read_bytes()
	if hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest() != spec['git_blob']:
		raise SystemExit(f'{label}: file is not the one at the commit')
	raw_results[label], dropped[label] = recount(raw, spec['pred_col'])

results, tally = [], {'match': 0, 'near': 0, 'miss': 0}
for claim in doc['claims']:
	value = round(float(raw_results[claim['model']][claim['metric']]), 3)
	entry = dict(claim, got=value, score=score(value, claim['printed'], claim['step']))
	tally[entry['score']] += 1
	results.append(entry)
	print('%-12s %-5s printed %-6s got %-6s %s' % (claim['model'], claim['metric'], claim['printed'], value, entry['score']))
print(tally, dropped)
(OUT / 'recount.json').write_text(json.dumps({'tally': tally, 'dropped': dropped, 'results': results,
	'raw': {k: {m: (v if m == '_counts' else float(v)) for m, v in r.items()} for k, r in raw_results.items()}},
	indent=1), encoding='utf-8')
