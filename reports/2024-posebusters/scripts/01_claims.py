# Writes and freezes the claims before any result column of the CSV is read
# Read before freezing: arXiv 2308.05777v3 (PDF text and renders of Fig. 1, 2, 4, 5 and S4), the triage note
# of 30/11, the CSV header and the labels of its first three columns (dataset, method, post-processing),
# plus the first character of sequence_identity and the values of has_cofactors. No test or RMSD column
# Vina is out of every target: the triage saw Vina counts in issue #31
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / 'claims.sha256').exists():
	raise SystemExit('claims are already frozen')

METHODS = ['gold', 'vina', 'deepdock', 'unimol', 'diffdock', 'equibind', 'tankbind']


def label_step(text):
	decimals = len(text.split('.')[1]) if '.' in text else 0
	return 10.0 ** -decimals


# Each series is the run of bar labels as the PDF text layer gives it, in figure order (Gold to TankBind)
# A missing label is None. Which bar has no label was checked on the render: EquiBind's solid bars are
# unlabelled, and TankBind's solid bar in the [0, 30%] bin too
series = [
	('fig1', 'astex', 'none', None, 'rmsd', ['67', '58', '35', '45', '72', '7.1', '59']),
	('fig1', 'posebuster', 'none', None, 'rmsd', ['58', '60', '20', '22', '38', '2.0', '16']),
	('fig1', 'astex', 'none', None, 'rmsd_pb', ['64', '56', '11', '12', '47', '1.2', '5.9']),
	('fig1', 'posebuster', 'none', None, 'rmsd_pb', ['55', '58', '5.2', '2.0', '12', None, '3.3']),
	('fig4', 'posebuster', 'none', 'id_low', 'rmsd', ['53', '56', '13', '21', '15', '0.0', '1.8']),
	('fig4', 'posebuster', 'none', 'id_mid', 'rmsd', ['64', '57', '21', '21', '45', '1.3', '13']),
	('fig4', 'posebuster', 'none', 'id_high', 'rmsd', ['60', '65', '25', '23', '54', '4.1', '30']),
	('fig4', 'posebuster', 'none', 'id_low', 'rmsd_pb', ['49', '54', '1.8', '0.0', '0.92', None, None]),
	('fig4', 'posebuster', 'none', 'id_mid', 'rmsd_pb', ['58', '53', '7.9', '3.9', '11', None, '1.3']),
	('fig4', 'posebuster', 'none', 'id_high', 'rmsd_pb', ['58', '65', '6.6', '2.5', '24', None, '7.4']),
	('fig5', 'posebuster', 'energy minimization', None, 'rmsd', ['56', '56', '21', '29', '40', '5.4', '22']),
	('fig5', 'posebuster', 'energy minimization', None, 'rmsd_pb', ['49', '49', '14', '18', '35', '4.7', '13']),
	('figS4', 'posebuster', 'none', 'no_cofactor', 'rmsd', ['58', '55', '20', '26', '46', '2.5', '20']),
	('figS4', 'posebuster', 'none', 'has_cofactor', 'rmsd', ['59', '65', '19', '18', '29', '1.4', '12']),
	('figS4', 'posebuster', 'none', 'no_cofactor', 'rmsd_pb', ['56', '54', '7.5', '2.5', '17', None, '5.0']),
	('figS4', 'posebuster', 'none', 'has_cofactor', 'rmsd_pb', ['53', '63', '2.7', '1.4', '7.5', None, '1.4']),
]

claims = []
for figure, dataset, post, subset, metric, labels in series:
	for method, label in zip(METHODS, labels):
		if label is None or method == 'vina':
			continue
		claims.append({'id': f'{figure}_{dataset}_{subset or "all"}_{method}_{metric}', 'kind': 'percent',
			'figure': figure, 'dataset': dataset, 'post_processing': post, 'subset': subset or 'all',
			'method': method, 'metric': metric, 'value': float(label), 'step': label_step(label), 'printed': label + '%'})

# Text claims. Most repeat a Fig. 1 bar, so they are kept apart and not scored twice
text_only = [
	{'id': 'text_tankbind_astex_rmsd_count', 'kind': 'count', 'dataset': 'astex', 'post_processing': 'none', 'subset': 'all',
		'method': 'tankbind', 'metric': 'rmsd', 'value': 50, 'printed': '50 (59 %) predictions have RMSD within 2 A'},
	{'id': 'text_tankbind_astex_pb_count', 'kind': 'count', 'dataset': 'astex', 'post_processing': 'none', 'subset': 'all',
		'method': 'tankbind', 'metric': 'rmsd_pb', 'value': 5, 'printed': '5 (5.9 %) pass all tests'},
	{'id': 'figS_cofactor_share', 'kind': 'percent', 'dataset': 'posebuster', 'subset': 'all', 'metric': 'has_cofactor_share',
		'value': 46.0, 'step': 1.0, 'printed': '46% (Supplementary S7); the main text says "About 45%"'},
]
claims += text_only

# Fig. 2: TankBind on Astex, each test applied as a filter in figure order. The value is how many of the
# predictions still standing fail that test
waterfall = [('docked_ligand_successfully_loaded', 0), ('rmsd_within_threshold', 35),
	('molecule_passes_rdkit_sanity_check', 0), ('molecular_formula_preserved', 0), ('molecular_bonds_preserved', 0),
	('sp3_stereochemistry_preserved', 17), ('double_bond_stereochemistry_preserved', 2), ('bond_lengths_within_bounds', 0),
	('bond_angles_within_bounds', 0), ('no_internal_clashes', 3), ('aromatic_ring_flatness_passes', 0),
	('double_bond_flatness_passes', 0), ('energy_ratio_within_threshold', 3), ('no_clashes_with_protein', 20),
	('no_clashes_with_organic_cofactors', 0), ('no_clashes_with_inorganic_cofactors', 0), ('no_volume_clash_with_protein', 0),
	('no_volume_clash_with_organic_cofactors', 0), ('no_volume_clash_with_inorganic_cofactors', 0)]
for column, fails in waterfall:
	claims.append({'id': f'fig2_tankbind_astex_{column}', 'kind': 'waterfall', 'dataset': 'astex', 'post_processing': 'none',
		'method': 'tankbind', 'column': column, 'value': fails, 'printed': f'-{fails}' if fails else '0'})

doc = {
	'paper': 'Buttenschoen, Morris and Deane, PoseBusters: AI-based docking methods fail to generate physically valid poses or generalise to novel sequences, Chemical Science 15, 3130 (2024), doi:10.1039/d3sc04185a; values read from arXiv 2308.05777v3',
	'data': {'csv': 'https://zenodo.org/records/8278563/files/posebusters_paper_results.csv', 'csv_bytes': 1298703,
		'csv_md5': 'a7cbe725e86e412fdfeb3c3e35c566dd', 'licence': 'CC BY 4.0 (Zenodo record 8278563)',
		'ids308': 'https://github.com/maabuu/posebusters/files/14516485/posebusters_pdb_ccd_ids.txt (author reply on issue #31, 2772 bytes, no checksum from the authors)'},
	'frozen_rule': {
		'key': 'pdb_id + "_" + ccd_id. PoseBusters set = the 308 keys of the ids file; Astex = all 85 rows',
		'pb_valid': 'all 18 test columns True, from docked_ligand_successfully_loaded to no_volume_clash_with_inorganic_cofactors in CSV order. rmsd_within_threshold is not a test. An empty cell or anything but True fails',
		'rmsd': 'rmsd_within_threshold == True (primary). Secondary: the rmsd column <= 2.0, empty fails',
		'rmsd_pb': 'rmsd and pb_valid both hold',
		'denominator': 'every case of the set or subset, also the ones that failed to load',
		'identity_bins': 'sequence_identity as a percent (times 100 if the column maximum is <= 1). Primary bins as Fig. 4: [0, 30], (30, 95], (95, 100]. Secondary: the text bins [0, 30], (30, 90], (90, 100]',
		'cofactor': 'has_cofactors == True',
		'waterfall': 'TankBind, Astex, post-processing none; tests applied in Fig. 2 order, counting the failures among the predictions still standing',
		'score_percent': 'match if the computed percent rounds to the printed label at its printed decimals (|diff| <= step/2 + 1e-9); near if |diff| <= 1.5 steps; miss otherwise',
		'score_count': 'exact match only',
		'verdict': 'Reproduced if all percent and count claims match; Partially reproduced if at least half match; Not reproduced otherwise. Fig. 2 counts are reported apart',
		'excluded': 'AutoDock Vina (seen during triage) and the crystal_structures rows',
	},
	'claims': claims,
}
text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
(ROOT / 'claims.json').write_bytes(text.encode('utf-8'))
digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
(ROOT / 'claims.sha256').write_bytes(f'{digest}  claims.json\n'.encode())
(ROOT / 'claims.frozen_at.txt').write_bytes((datetime.datetime.now().astimezone().isoformat(timespec='seconds') + '\n').encode())
kinds = {}
for claim in claims:
	kinds[claim['kind']] = kinds.get(claim['kind'], 0) + 1
print(len(claims), kinds, digest)
