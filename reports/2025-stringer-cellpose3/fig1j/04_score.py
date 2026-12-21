"""Score ap_*.json against the frozen claims.json. Rules are the ones frozen there."""
import hashlib, json
raw = open("claims.json", "rb").read()
assert hashlib.sha256(raw).hexdigest() == "30d499b45f7a4ece9c87d83ec10d8d22419422063ff320332be16e3b5d6ab4e1"
c = json.loads(raw)
files = {"noisy": "noisy_file", "rec": "rec", "seg": "seg", "perseg": "perseg"}
out, ok = [], {"curve": 0, "printed": 0}
n = {"curve": 0, "printed": 0}
for k, f in files.items():
    r = json.load(open(f"ap_{f}.json"))
    assert r["n"] == 68
    for t, p in c["curve"][k].items():
        o = r["mean"][round((float(t) - 0.5) / 0.05)]
        good = abs(o - p) <= 0.01
        n["curve"] += 1; ok["curve"] += good
        out.append(f"curve   {k:7s} IoU {t}  paper {p:.3f}  ours {o:.4f}  diff {o-p:+.4f}  {'ok' if good else 'MISS'}")
    p, o = c["printed_ap50_image_2"][k], r["ap50"][2]
    good = round(o, 2) == p
    n["printed"] += 1; ok["printed"] += good
    out.append(f"printed {k:7s} image 2  paper {p:.2f}   ours {o:.4f}  {'ok' if good else 'MISS'}")
out.append(f"curve {ok['curve']}/{n['curve']}, printed {ok['printed']}/{n['printed']}")
open("score.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
