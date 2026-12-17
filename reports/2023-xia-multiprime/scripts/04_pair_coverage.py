"""Coverage of one and two primer pairs on the 1000 rotavirus sequences, two ways

1. The pipeline's own count (what the frozen rule names): a sequence is lost by a pair if it sits in the
   gap or non-coverage lists that multiPrime-core wrote for the forward or reverse position, the same union
   get_multiPrime.py takes. Two pairs lose only what both lose. Only the multiPrime arm writes those lists.
2. Our own check, same for both arms: a pair covers a sequence when the degenerate forward primer and the
   reverse complement of the reverse primer both occur in it with no mismatch. Plain regex, so it can't
   share a bug with the authors' counting
"""
import io
import itertools
import json
import re

OUT = "E:/Ciencia/noturno/2023-multiprime/work/out/"
IUPAC = {"A": "A", "C": "C", "G": "G", "T": "T", "R": "[AG]", "Y": "[CT]", "S": "[CG]", "W": "[AT]", "K": "[GT]",
	"M": "[AC]", "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]", "N": "[ACGT]"}
COMPLEMENT = str.maketrans("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN")


def read_fasta(path):
	sequences = {}
	name = None
	for line in io.open(path, encoding="utf-8"):
		line = line.strip()
		if line.startswith(">"):
			name = line
			sequences[name] = []
		elif name:
			sequences[name].append(line.upper())
	return {k: "".join(v) for k, v in sequences.items()}


def read_pairs(arm):
	fields = io.open(OUT + f"{arm}.candidate.primers.txt", encoding="utf-8").read().strip().split("\t")[1:]
	return [{"F": fields[i], "R": fields[i + 1], "count": int(fields[i + 3]), "span": fields[i + 4]} for i in range(0, len(fields), 5)]


def best_of(pairs, covered):
	# covered(pair) -> set of sequence names; best single pair and best union of two
	sets = [covered(p) for p in pairs]
	one = max(range(len(pairs)), key=lambda i: len(sets[i]))
	two = max(itertools.combinations(range(len(pairs)), 2), key=lambda ij: len(sets[ij[0]] | sets[ij[1]]))
	return {"one_pair": len(sets[one]), "one_pair_primers": [pairs[one]["F"], pairs[one]["R"]],
		"two_pairs": len(sets[two[0]] | sets[two[1]]), "two_pairs_primers": [[pairs[i]["F"], pairs[i]["R"]] for i in two]}


sequences = read_fasta(OUT + "1000.tfa")
names = set(sequences)
report = {"sequences": len(sequences)}

# 1. Pipeline count, multiPrime arm
gap = json.load(open(OUT + "mp.top.primer.out.gap_seq_id_json"))
non_cover = json.load(open(OUT + "mp.top.primer.out.non_coverage_seq_id_json"))


def pipeline_covered(pair):
	start, stop = pair["span"].split(":")
	# get_multiPrime keys the reverse primer by the start of its window, 18 bases before the product end
	stop_key = str(int(stop) - 18 + 1) if str(int(stop) - 18 + 1) in non_cover else stop
	lost = set()
	for ids in dict(gap.get(start, {})).values():
		lost |= set(ids)
	for ids in dict(non_cover[start][0]).values():
		lost |= set(ids)
	for ids in dict(gap.get(stop_key, {})).values():
		lost |= set(ids)
	for ids in dict(non_cover[stop_key][1]).values():
		lost |= set(ids)
	return names - lost


mp_pairs = read_pairs("mp")
check = [(p["count"], len(pipeline_covered(p))) for p in mp_pairs]
report["mp_pipeline_count_matches_file"] = all(a == b for a, b in check)
report["mp_pipeline"] = best_of(mp_pairs, pipeline_covered)


# 2. Exact-match check, both arms
def exact_covered(pair):
	forward = re.compile("".join(IUPAC[b] for b in pair["F"]))
	reverse = re.compile("".join(IUPAC[b] for b in pair["R"].translate(COMPLEMENT)[::-1]))
	return {n for n, s in sequences.items() if forward.search(s) and reverse.search(s)}


for arm in ("mp", "dp"):
	pairs = read_pairs(arm)
	report[f"{arm}_pairs"] = len(pairs)
	report[f"{arm}_exact"] = best_of(pairs, exact_covered)

io.open(OUT + "pair_coverage.json", "w", encoding="utf-8").write(json.dumps(report, indent=1))
print(json.dumps(report, indent=1))
