# Freezes the 18 values of the two Table 1 rows the v1.3.1 deposit can't produce, before the files the
# maintainer pointed to in issue #436 are downloaded. The rule is the one in claims.json, unchanged
#
# Known before freezing: the maintainer says both rows come back in full with these files. No metric was
# computed and no prediction was read
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'later_files'
OUT.mkdir(exist_ok=True)
if (OUT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')

METRICS = ('F1', 'DAF', 'Prec', 'Acc', 'TPR', 'TNR', 'MAE', 'RMSE', 'R2')
# Path, pred_col from the YAML and git blob hash, all at commit 3b10be1c
MODELS = {
	'ORB MPtrj': ('models/orb/orbff-mptrj-only-v2-20241014.csv.gz', 'e_form_per_atom_orb',
		'0180cc0d6e3d9fe1693af31cdda9e33c92cfd99c'),
	'eqV2 S DeNS': ('models/eqV2/eqV2-s-dens-mp.csv.gz', 'e_form_per_atom_eqV2-31M-dens-MP-p5',
		'ea3a545bc173d1ff4ed3fc6388e0b8595bfd0e4e'),
}

# Table 1 only: the supplement repeats some labels in other tables
text = (ROOT / 'paper' / 'p.txt').read_text(encoding='utf-8', errors='replace')
table = text.split('Table 1:')[0].splitlines()
claims = []
for label, (path, pred_col, blob) in MODELS.items():
	rows = [line for line in table if re.match(re.escape(label) + r' \d\.\d{3} ', line)]
	if len(rows) != 1:
		raise SystemExit(f'{len(rows)} rows for {label}')
	found = re.findall(r'-?\d+\.\d{3}', rows[0])[:len(METRICS)]
	for metric, value in zip(METRICS, found, strict=True):
		claims.append(dict(id=f'{label.replace(" ", "_")}_{metric}', model=label, metric=metric,
			printed=float(value), step=0.001))

# The ORB row was frozen on 2026-12-15 too, and the two readings have to agree
first = {c['id']: c['printed'] for c in json.loads((ROOT / 'claims.json').read_bytes())['claims']}
for claim in claims:
	if claim['model'] == 'ORB MPtrj' and first[claim['id']] != claim['printed']:
		raise SystemExit(f'{claim["id"]} differs from the first freeze')

doc = {
	'rule': 'as frozen_rule in claims.json (sha256 1118bbec...), v1.3.1 truth and metrics, only the prediction file changes',
	'commit': '3b10be1c997f43682dba495009b77b3cc68af5ec',
	'files': {k: dict(path=p, pred_col=c, git_blob=b) for k, (p, c, b) in MODELS.items()},
	'claims': claims,
}
payload = (json.dumps(doc, indent=1) + '\n').encode()
digest = hashlib.sha256(payload).hexdigest()
(OUT / 'claims.json').write_bytes(payload)
(OUT / 'claims.sha256').write_bytes(f'{digest}  claims.json\n'.encode())
now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
(OUT / 'claims.frozen_at.txt').write_bytes((now + '\n').encode())
print(len(claims), digest, now)
for label in MODELS:
	print(label, [c['printed'] for c in claims if c['model'] == label])
