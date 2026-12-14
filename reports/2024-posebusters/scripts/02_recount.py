# Recounts every frozen claim from the results CSV, with the frozen rule
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / 'data' / 'posebusters_paper_results.csv'
IDS_PATH = ROOT / 'data' / 'posebusters_pdb_ccd_ids_308.txt'

# Refuse to run on files other than the ones the claims name
if hashlib.md5(CSV_PATH.read_bytes()).hexdigest() != 'a7cbe725e86e412fdfeb3c3e35c566dd':
	raise SystemExit('CSV md5 differs from Zenodo')
claims_text = (ROOT / 'claims.json').read_bytes()
if hashlib.sha256(claims_text).hexdigest() != (ROOT / 'claims.sha256').read_text().split()[0]:
	raise SystemExit('claims.json changed after freezing')
claims = json.loads(claims_text)['claims']

rows = list(csv.DictReader(CSV_PATH.open(encoding='utf-8', newline='')))
header = list(rows[0].keys())
TESTS = header[header.index('docked_ligand_successfully_loaded'):header.index('no_volume_clash_with_inorganic_cofactors') + 1]
if len(TESTS) != 18:
	raise SystemExit(f'{len(TESTS)} test columns')

ids_308 = set()
for line in IDS_PATH.read_text(encoding='utf-8').split():
	ids_308.add(line.strip())
if len(ids_308) != 308:
	raise SystemExit(f'{len(ids_308)} ids')

identity_values = [float(row['sequence_identity']) for row in rows if row['sequence_identity'] not in ('', 'nan')]
IDENTITY_SCALE = 100.0 if max(identity_values) <= 1.0 else 1.0


def is_true(text):
	return text.strip() == 'True'


def passes_rmsd(row, secondary=False):
	if secondary:
		try:
			return float(row['rmsd']) <= 2.0
		except ValueError:
			return False
	return is_true(row['rmsd_within_threshold'])


def passes_pb(row):
	for test in TESTS:
		if not is_true(row[test]):
			return False
	return True


def identity_bin(row, upper):
	text = row['sequence_identity']
	if text in ('', 'nan'):
		return None
	value = float(text) * IDENTITY_SCALE
	if value <= 30.0:
		return 'id_low'
	if value <= upper:
		return 'id_mid'
	return 'id_high'


def select(dataset, method, post):
	chosen = []
	for row in rows:
		if row['dataset'] != dataset or row['method'] != method or row['post-processing'] != post:
			continue
		if dataset == 'posebuster' and f"{row['pdb_id']}_{row['ccd_id']}" not in ids_308:
			continue
		chosen.append(row)
	return chosen


def in_subset(row, subset, upper):
	if subset == 'all':
		return True
	if subset == 'has_cofactor':
		return is_true(row['has_cofactors'])
	if subset == 'no_cofactor':
		return not is_true(row['has_cofactors'])
	return identity_bin(row, upper) == subset


def count(cases, metric, secondary_rmsd=False):
	hits = 0
	for row in cases:
		ok = passes_rmsd(row, secondary_rmsd)
		if metric == 'rmsd_pb':
			ok = ok and passes_pb(row)
		hits += ok
	return hits


def score_percent(value, printed, step):
	diff = abs(value - printed)
	if diff <= step / 2 + 1e-9:
		return 'match'
	if diff <= 1.5 * step + 1e-9:
		return 'near'
	return 'miss'


results = []
for claim in claims:
	if claim['kind'] == 'waterfall':
		continue
	if claim['metric'] == 'has_cofactor_share':
		cases = select('posebuster', 'gold', 'none')
		hits = sum(is_true(row['has_cofactors']) for row in cases)
		total = len(cases)
		percent = 100.0 * hits / total
		score = score_percent(percent, claim['value'], claim['step'])
		entry = {**claim, 'hits': hits, 'n': total, 'computed': percent, 'score': score}
		# Same number under every reading, so the secondary columns repeat it
		for label in ('_text_bins', '_rmsd_column'):
			entry['hits' + label], entry['n' + label], entry['computed' + label], entry['score' + label] = hits, total, percent, score
		results.append(entry)
		continue
	cases = select(claim['dataset'], claim['method'], claim['post_processing'])
	entry = dict(claim)
	for label, upper, secondary_rmsd in (('', 95.0, False), ('_text_bins', 90.0, False), ('_rmsd_column', 95.0, True)):
		subset_cases = [row for row in cases if in_subset(row, claim['subset'], upper)]
		hits = count(subset_cases, claim['metric'], secondary_rmsd)
		total = len(subset_cases)
		percent = 100.0 * hits / total if total else float('nan')
		entry['hits' + label] = hits
		entry['n' + label] = total
		entry['computed' + label] = percent
		if claim['kind'] == 'count':
			entry['score' + label] = 'match' if hits == claim['value'] else 'miss'
		else:
			entry['score' + label] = score_percent(percent, claim['value'], claim['step'])
	results.append(entry)

# Fig. 2 waterfall: TankBind on Astex
standing = select('astex', 'tankbind', 'none')
waterfall = []
for claim in claims:
	if claim['kind'] != 'waterfall':
		continue
	column = claim['column']
	survivors = [row for row in standing if is_true(row[column])]
	fails = len(standing) - len(survivors)
	waterfall.append({'id': claim['id'], 'column': column, 'printed': claim['value'], 'computed': fails, 'match': fails == claim['value']})
	standing = survivors

summary = {}
for key in ('score', 'score_text_bins', 'score_rmsd_column'):
	tally = {'match': 0, 'near': 0, 'miss': 0}
	for entry in results:
		tally[entry[key]] += 1
	summary[key] = tally
summary['waterfall_matches'] = sum(entry['match'] for entry in waterfall)
summary['waterfall_total'] = len(waterfall)
summary['identity_scale'] = IDENTITY_SCALE
summary['n_posebuster_rows_per_method'] = len(select('posebuster', 'gold', 'none'))

(ROOT / 'runs').mkdir(exist_ok=True)
(ROOT / 'runs' / 'recount.json').write_text(json.dumps({'summary': summary, 'results': results, 'waterfall': waterfall}, indent=1), encoding='utf-8')

out = sys.stdout
out.write(json.dumps(summary) + '\n')
for entry in results:
	if entry['score'] != 'match' or entry['score_text_bins'] != 'match' or entry['score_rmsd_column'] != 'match':
		out.write(f"{entry['id']:58s} printed {entry['value']:>6} got {entry['computed']:7.3f} ({entry['hits']}/{entry['n']}) {entry['score']}"
			f" | text bins {entry['computed_text_bins']:7.3f} {entry['score_text_bins']} | rmsd col {entry['computed_rmsd_column']:7.3f} {entry['score_rmsd_column']}\n")
for entry in waterfall:
	if not entry['match']:
		out.write(f"waterfall {entry['column']}: printed {entry['printed']} got {entry['computed']}\n")
