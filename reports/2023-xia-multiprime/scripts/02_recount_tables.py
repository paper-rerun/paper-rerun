"""Recount every table claim from the counts printed next to it. No tool run, just arithmetic

Rules as frozen in claims.json. Percent cells are compared with ordinary rounding (half up); whether
a floor would match instead is recorded beside it, not used for the verdict
"""
import hashlib
import io
import json
import math
import sys

ROOT = "E:/Ciencia/noturno/2023-multiprime/"
CLAIMS_SHA256 = "e229d65c9152bc15dcde8695aad47ad390f536b312559101e6979bc6617dd9e5"
INPUT_SEQUENCES = 43016
UNIQUE_SEQUENCES = 42975

claims_text = io.open(ROOT + "claims.json", encoding="utf-8").read()
if hashlib.sha256(claims_text.encode("utf-8")).hexdigest() != CLAIMS_SHA256:
	sys.exit("claims.json changed after it was frozen")
claims = json.loads(claims_text)
by_id = {claim["id"]: claim for claim in claims}
results = []


def round_half_up(x):
	return math.floor(x + 0.5)


# Table S8 confusion matrix: rows are the truth (1 infected, 0 not), columns the call
(true_positive, false_negative), (false_positive, true_negative) = by_id["s8_ratios"]["counts"]["rows_truth_cols_call"]
total = true_positive + false_negative + false_positive + true_negative
s8 = {
	"sensitivity": true_positive / (true_positive + false_negative),
	"specificity": true_negative / (true_negative + false_positive),
	"accuracy": (true_positive + true_negative) / total,
}
printed = by_id["s8_ratios"]["value"]
ok = all(abs(s8[k] - printed[k]) < 1e-9 for k in printed)
results.append({"id": "s8_ratios", "ours": s8, "verdict": "reproduced" if ok else "not reproduced"})

# The two sentences that quote S8
for claim_id in ("abstract_sens_spec", "text_sens_spec_acc"):
	stated = by_id[claim_id]["value"]
	ours = {k: round_half_up(s8[k] * 100) / 100 for k in stated}
	ok = all(abs(ours[k] - stated[k]) < 1e-9 for k in stated)
	results.append({"id": claim_id, "ours": ours, "verdict": "reproduced" if ok else "not reproduced"})

# Table S9, one row per virus, with the formulas printed under the table
s9_rows = [c for c in claims if c["source"] == "Table S9"]
for claim in s9_rows:
	n = claim["counts"]
	positives = n["true_positive"] + n["false_negative"]
	negatives = n["true_negative"] + n["false_positive"]
	ours = {
		"accuracy": (n["true_positive"] + n["true_negative"]) / sum(n.values()),
		"sensitivity": n["true_positive"] / positives if positives else float("nan"),
		"specificity": n["true_negative"] / negatives if negatives else float("nan"),
	}
	ok = all(abs(ours[k] - claim["value"][k]) < 1e-9 for k in claim["value"])
	results.append({"id": claim["id"], "ours": ours, "row_total": sum(n.values()), "verdict": "reproduced" if ok else "not reproduced"})

# "only Hantaan and rabies remained unidentified, all others above 95% accuracy"
stated = by_id["text_unidentified"]["value"]
unidentified = sorted(c["id"] for c in s9_rows if c["counts"]["true_positive"] == 0)
expected = sorted("s9_" + name.lower().replace(" ", "_") for name in stated["unidentified"])
others_below = [c["id"] for c in s9_rows if c["counts"]["true_positive"] > 0 and c["value"]["accuracy"] <= stated["min_accuracy_others"]]
infected_in_s8 = true_positive + false_negative
ok = unidentified == expected and not others_below and infected_in_s8 == 63
results.append({"id": "text_unidentified", "ours": {"unidentified": unidentified, "others_at_or_below_95": others_below,
	"infected_in_s8": infected_in_s8}, "verdict": "reproduced" if ok else "not reproduced"})

# Table S3 percent cells
for claim in (c for c in claims if c["source"] == "Table S3"):
	v = claim["value"]
	share = v["count"] / INPUT_SEQUENCES
	ok = round_half_up(share * 100) == v["percent"]
	results.append({"id": claim["id"], "ours": {"percent_of_43016": round(share * 100, 3),
		"percent_of_42975": round(v["count"] / UNIQUE_SEQUENCES * 100, 3),
		"floor_matches": math.floor(share * 100) == v["percent"]}, "verdict": "reproduced" if ok else "not reproduced"})

for claim_id in ("rotavirus_1000", "headline_43016"):
	results.append({"id": claim_id, "ours": None, "verdict": "pending tool run" if claim_id == "rotavirus_1000" else "not tested"})

io.open(ROOT + "recount_tables.json", "w", encoding="utf-8", newline="\n").write(json.dumps(results, indent=1, ensure_ascii=False))
tested = [r for r in results if r["verdict"] in ("reproduced", "not reproduced")]
print(sum(r["verdict"] == "reproduced" for r in tested), "of", len(tested), "table and text claims reproduced")
for r in results:
	if r["verdict"] != "reproduced":
		print(f"{r['id']:28} {r['verdict']:16} paper={by_id[r['id']]['value']} ours={r['ours']}")
