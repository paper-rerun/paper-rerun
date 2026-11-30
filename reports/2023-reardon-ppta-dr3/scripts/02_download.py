# Downloads only the files the claims need, at a pinned commit, and checks each git blob hash
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMIT = 'fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa'
REPOSITORY = 'danielreardon/PPTA-DR3'
DESTINATION = ROOT / 'data' / 'repo'

if not (ROOT / 'claims.sha256').exists():
	raise SystemExit('freeze the claims first')

tree_url = f'https://api.github.com/repos/{REPOSITORY}/git/trees/{COMMIT}?recursive=1'
with urllib.request.urlopen(tree_url, timeout=60) as response:
	tree = json.load(response)
if tree['truncated']:
	raise SystemExit('the tree listing is truncated')


def is_needed(path):
	if path.startswith('analysis_codes/data/all/chains/'):
		return '/slice_' in path or 'freespec' not in path and 'orf_spline' not in path
	if path.startswith('analysis_codes/pairwise/corr_chains/'):
		return '_gaussian_' in path
	if path.startswith('analysis_codes/pairwise/'):
		return path.count('/') == 2 and path.endswith(('.py', '.json')) or 'likelihood_ratios' in path
	return path.startswith('analysis_codes/') and path.count('/') == 1 and path.endswith('.py')


wanted = [entry for entry in tree['tree'] if entry['type'] == 'blob' and is_needed(entry['path'])]
print(len(wanted), 'files,', round(sum(entry['size'] for entry in wanted) / 1e6, 1), 'MB', flush=True)

base = DESTINATION.resolve()
manifest = []
for position, entry in enumerate(wanted, 1):
	target = (DESTINATION / entry['path']).resolve()
	# Paths come from a remote listing, so keep them inside our folder
	if base not in target.parents:
		raise SystemExit(f"path outside the data folder: {entry['path']}")
	if target.exists():
		content = target.read_bytes()
	else:
		url = f"https://raw.githubusercontent.com/{REPOSITORY}/{COMMIT}/{urllib.parse.quote(entry['path'])}"
		for attempt in range(3):
			try:
				with urllib.request.urlopen(url, timeout=120) as response:
					content = response.read()
				break
			except OSError as error:
				print('retry', entry['path'], error, flush=True)
		else:
			raise SystemExit(f"could not download {entry['path']}")
	blob_hash = hashlib.sha1(b'blob %d\0' % len(content) + content).hexdigest()
	if blob_hash != entry['sha']:
		raise SystemExit(f"hash mismatch: {entry['path']}")
	target.parent.mkdir(parents=True, exist_ok=True)
	if not target.exists():
		target.write_bytes(content)
	manifest.append({'path': entry['path'], 'bytes': len(content), 'git_blob_sha1': blob_hash})
	if position % 200 == 0:
		print(position, 'done', flush=True)

(ROOT / 'data' / 'manifest.json').write_text(json.dumps({'commit': COMMIT, 'files': manifest}, indent=1), encoding='utf-8')
print('all', len(manifest), 'files match their git hash')
sys.exit(0)
