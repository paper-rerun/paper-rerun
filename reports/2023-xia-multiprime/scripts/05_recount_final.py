"""Put the table recount and the rotavirus run together under the frozen rules"""
import hashlib
import io
import json
import sys

ROOT = "E:/Ciencia/noturno/2023-multiprime/"
CLAIMS_SHA256 = "e229d65c9152bc15dcde8695aad47ad390f536b312559101e6979bc6617dd9e5"

claims_text = io.open(ROOT + "claims.json", encoding="utf-8").read()
if hashlib.sha256(claims_text.encode("utf-8")).hexdigest() != CLAIMS_SHA256:
	sys.exit("claims.json changed after it was frozen")
claim = {c["id"]: c for c in json.loads(claims_text)}["rotavirus_1000"]

results = json.loads(io.open(ROOT + "recount_tables.json", encoding="utf-8").read())
coverage = json.loads(io.open(ROOT + "work/out/pair_coverage.json", encoding="utf-8").read())

# Frozen rule: best pair and best two pairs within 0.5 percentage points, with the repo's own count.
# The DegePrime "four primers" part has no count the pipeline writes per sequence, so it is not scored
n = coverage["sequences"]
ours = {"one_pair": coverage["mp_pipeline"]["one_pair"] / n, "two_pairs": coverage["mp_pipeline"]["two_pairs"] / n}
ok = all(abs(ours[k] - claim["value"][k]) <= 0.005 for k in ours)
for r in results:
	if r["id"] == "rotavirus_1000":
		r["ours"] = ours
		r["verdict"] = "reproduced" if ok else "not reproduced"

io.open(ROOT + "recount.json", "w", encoding="utf-8", newline="\n").write(json.dumps(results, indent=1, ensure_ascii=False))
tested = [r for r in results if r["verdict"] in ("reproduced", "not reproduced")]
print(sum(r["verdict"] == "reproduced" for r in tested), "of", len(tested), "claims reproduced")
for r in results:
	if r["verdict"] != "reproduced":
		print(r["id"], r["verdict"], r["ours"])
