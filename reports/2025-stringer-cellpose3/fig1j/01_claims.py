# Freezes the Fig. 1j targets before any AP is computed
# Curves were read pixel by pixel from the publisher's Fig1_HTML.png: y = 1449 is AP 0, y = 933 is AP 0.7
import hashlib, json, datetime
claims = {
	"figure": "Fig. 1j, mean AP over 68 cyto2 test images with Poisson noise",
	"rule_curve": "abs(ours - paper) <= 0.01, the reading precision of the figure",
	"rule_printed": "ours rounds to the printed 2 decimals",
	"curve_y_pixels": {
		"noisy": {"0.5": 1134.5, "0.6": 1176, "0.7": 1237.5},
		"rec": {"0.5": 984, "0.6": 1045, "0.7": 1132.5, "0.8": 1277},
		"seg": {"0.5": 943.5, "0.6": 1001.5, "0.7": 1085, "0.8": 1233},
		"perseg": {"0.5": 947.5, "0.6": 998, "0.7": 1075.5, "0.8": 1221.5},
	},
	"printed_ap50_image_2": {"noisy": 0.53, "rec": 0.81, "seg": 0.85, "perseg": 0.86},
	"not_tested": "Noise2Void, Noise2Self (need training), retrained model cyto2_noisy (not on the model server), noisy at 0.8 (hidden under another curve)",
}
claims["curve"] = {k: {t: round((1449 - y) / 516 * 0.7, 3) for t, y in v.items()} for k, v in claims["curve_y_pixels"].items()}
claims["frozen_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
text = json.dumps(claims, indent=1)
open("fig1j/claims.json", "x", newline="\n").write(text)
print(hashlib.sha256(text.encode()).hexdigest(), claims["frozen_at"]); print(claims["curve"])
