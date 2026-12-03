"""Compare recount.json against the printed numbers under every pre-registered reading.
Usage: python -I compare.py <recount.json> <out_dir>
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import TABLE1, REGION_FILES  # noqa: E402

OCEAN = 362.5
data = json.load(open(sys.argv[1], encoding="utf-8"))
OUT_DIR = sys.argv[2]
lines = []


def verdict(mine, printed, decimals):
    mine_rounded = round(mine, decimals)
    if abs(mine_rounded - printed) < 0.5 * 10 ** -decimals:
        return "MATCH"
    if abs(mine_rounded - printed) <= 1.0001 * 10 ** -decimals:
        return "NEAR"
    return "MISMATCH"


def row(label, printed, decimals, readings):
    # readings: dict name -> value; first one is primary
    parts = []
    for name, value in readings.items():
        parts.append(f"{name}={value:.{decimals + 2}f}[{verdict(value, printed, decimals)}]")
    lines.append(f"{label} | printed {printed} | " + " ".join(parts))


def err_readings(agg, key):
    # key 'total' or 'rate'
    return {"E1C95": agg[key + "_err_E1"], "E1C68": 1.96 * agg[key + "_err_E1"],
            "E2C95": agg[key + "_err_E2"], "E2C68": 1.96 * agg[key + "_err_E2"]}


g = data["global"]
full = g["full_gt"]
lines.append("## 1 Global 2000-2023 (calendar, N=%d)" % full["n"])
row("total Gt", -6542, 0, {"value": full["total"]})
row("total err Gt", 387, 0, err_readings(full, "total"))
row("rate Gt/yr", -273, 0, {"value": full["rate"]})
row("rate err", 16, 0, err_readings(full, "rate"))
row("rate mm/yr", 0.75, 2, {"value": -full["rate"] / OCEAN})
row("rate err mm/yr", 0.04, 2, {k: v / OCEAN for k, v in err_readings(full, "rate").items()})
row("cum mm", 18, 0, {"value": -full["total"] / OCEAN})
row("cum mm (Table1 2dp)", 18.05, 2, {"value": -full["total"] / OCEAN})
row("cum err mm", 1, 0, {k: v / OCEAN for k, v in err_readings(full, "total").items()})
row("cum err mm (Table1 2dp)", 1.07, 2, {k: v / OCEAN for k, v in err_readings(full, "total").items()})
row("Discussion 18.1", 18.1, 1, {"value": -full["total"] / OCEAN})
row("Discussion err 0.9", 0.9, 1, {k: v / OCEAN for k, v in err_readings(full, "total").items()})
gm = g["full_mwe"]
row("global mwe/yr", -0.41, 2, {"value": gm["rate"]})
row("global mwe err", 0.02, 2, err_readings(gm, "rate"))

lines.append("## 2 Halves")
first, second = g["first_half_gt"], g["second_half_gt"]
row("first rate", -231, 0, {"value": first["rate"]})
row("first err", 23, 0, err_readings(first, "rate"))
row("second rate", -314, 0, {"value": second["rate"]})
row("second err", 23, 0, err_readings(second, "rate"))
ratio = second["rate"] / first["rate"]
row("increase %", 36, 0, {"value": (ratio - 1) * 100})
inc_err = {}
for name in ("E1C95", "E1C68", "E2C95", "E2C68"):
    e1 = err_readings(first, "rate")[name]
    e2 = err_readings(second, "rate")[name]
    inc_err[name] = ratio * math.sqrt((e1 / first["rate"]) ** 2 + (e2 / second["rate"]) ** 2) * 100
row("increase err %", 10, 0, inc_err)

lines.append("## 3 Year 2023 and years above 400 Gt")
annual = {a[0]: a for a in g["annual"]}
row("2023 Gt", -548, 0, {"value": annual[2023][1]})
row("2023 err", 120, 0, {"C95": annual[2023][2], "C68": 1.96 * annual[2023][2]})
row("2023 mm", 1.51, 2, {"value": -annual[2023][1] / OCEAN})
row("2023 err mm", 0.33, 2, {"C95": annual[2023][2] / OCEAN, "C68": 1.96 * annual[2023][2] / OCEAN})
lines.append("years < -400 Gt: " + str([(y, round(a[1], 1), round(a[2], 1)) for y, a in sorted(annual.items()) if a[1] < -400]))
largest = sorted(annual.values(), key=lambda a: a[1])[:5]
lines.append("five most negative years: " + str([(a[0], round(a[1], 1)) for a in largest]))

lines.append("## 4 2002-2021")
p = g["p2002_2021_gt"]
row("2002-2021 mm/yr (N=%d)" % p["n"], 0.72, 2, {"value": -p["rate"] / OCEAN})
row("2002-2021 err mm/yr", 0.04, 2, {k: v / OCEAN for k, v in err_readings(p, "rate").items()})

lines.append("## 6 Table 1 (regional, hydrological years) -- selection Y-B (24 NH rows) and Y-A")
reg = data["regional"]
for region in REGION_FILES:
    t = TABLE1[region]
    for sel in ("B", "A"):
        h = reg[region]["hydro_" + sel]
        gt, mwe = h["gt"], h["mwe"]
        tag = f"{region} Y-{sel} N={gt['n']}"
        row(tag + " mwe/yr", t[2], 2, {"S1": mwe["rate"], "S2": h["area_weighted_mwe_rate"]})
        row(tag + " mwe err", t[3], 2, err_readings(mwe, "rate"))
        row(tag + " Gt/yr", t[4], 1, {"value": gt["rate"]})
        row(tag + " Gt err", t[5], 1, err_readings(gt, "rate"))
        row(tag + " cum mm", t[6], 2, {"value": -gt["total"] / OCEAN, "rate*24": -gt["rate"] * 24 / OCEAN})
        row(tag + " cum err mm", t[7], 2, {k: v / OCEAN for k, v in err_readings(gt, "total").items()})
    c = reg[region]["calendar"]
    tag = f"{region} CAL N={c['gt']['n']}"
    row(tag + " mwe/yr", t[2], 2, {"S1": c["mwe"]["rate"]})
    row(tag + " mwe err", t[3], 2, err_readings(c["mwe"], "rate"))
    row(tag + " Gt/yr", t[4], 1, {"value": c["gt"]["rate"]})
    row(tag + " Gt err", t[5], 1, err_readings(c["gt"], "rate"))
    row(tag + " cum mm", t[6], 2, {"value": -c["gt"]["total"] / OCEAN})
    row(tag + " cum err mm", t[7], 2, {k: v / OCEAN for k, v in err_readings(c["gt"], "total").items()})

lines.append("## 7 Shares, halves per region, relative loss")
global_total = full["total"]
for sel in ("B", "A"):
    sum_regional = sum(reg[r]["hydro_" + sel]["gt"]["total"] for r in REGION_FILES)
    lines.append(f"Y-{sel}: sum of regional hydro totals = {sum_regional:.1f} Gt vs global calendar {global_total:.1f}")
shares = {
    "Alaska 22": ["1_alaska"], "Canadian Arctic 20": ["3_arctic_canada_north", "4_arctic_canada_south"],
    "Greenland periphery 13": ["5_greenland_periphery"], "Southern Andes 10": ["17_southern_andes"]}
for label, regions in shares.items():
    printed = float(label.split()[-1])
    hydro = sum(reg[r]["hydro_B"]["gt"]["total"] for r in regions)
    cal = sum(reg[r]["calendar"]["gt"]["total"] for r in regions)
    sum_hydro = sum(reg[r]["hydro_B"]["gt"]["total"] for r in REGION_FILES)
    rate_table = sum(TABLE1[r][4] for r in regions)
    row("share " + label, printed, 0, {"hydroB/global": 100 * hydro / global_total,
                                       "hydroB/sumhydro": 100 * hydro / sum_hydro,
                                       "cal/global": 100 * cal / global_total,
                                       "Table1 rate/273": 100 * rate_table / 273})

for sel in ("B", "A"):
    increased, slowed = [], []
    for r in REGION_FILES:
        h = reg[r]["hydro_" + sel]
        (increased if h["second_gt"]["rate"] < h["first_gt"]["rate"] else slowed).append(
            (r, h["first_gt"]["n"], h["second_gt"]["n"], round(h["first_gt"]["rate"], 2), round(h["second_gt"]["rate"], 2)))
    lines.append(f"Y-{sel}: regions with more loss in 2nd half = {len(increased)}; slowed: {slowed}")
slowed_cal = [(r, round(reg[r]["calendar"]["first_gt"]["rate"], 2), round(reg[r]["calendar"]["second_gt"]["rate"], 2))
              for r in REGION_FILES if reg[r]["calendar"]["second_gt"]["rate"] >= reg[r]["calendar"]["first_gt"]["rate"]]
lines.append(f"CAL: regions with more loss in 2nd half = {19 - len(slowed_cal)}; slowed: {slowed_cal}")

relative = {"11_central_europe": -39, "12_caucasus_middle_east": -35, "18_new_zealand": -29, "10_north_asia": -23,
            "2_western_canada_us": -23, "16_low_latitudes": -20}
for r in REGION_FILES:
    t = TABLE1[r]
    rel_b = 100 * reg[r]["hydro_B"]["gt"]["total"] / t[1]
    rel_cal = 100 * reg[r]["calendar"]["gt"]["total"] / t[1]
    rel_table = 100 * t[4] * 24 / t[1]
    size = "small" if t[0] <= 15000 else "large"
    if r in relative:
        row(f"relative loss {r} ({size})", relative[r], 0, {"hydroB": rel_b, "cal": rel_cal, "Table1x24": rel_table})
    else:
        lines.append(f"relative loss {r} ({size}): hydroB={rel_b:.1f} cal={rel_cal:.1f} Table1x24={rel_table:.1f}")
row("relative loss global", -5, 0, {"value": 100 * global_total / TABLE1["0_global"][1]})

lines.append("## Consistency: global file vs sum of regional calendar files")
worst_change = max(abs(a[1] - a[2]) for a in g["sum_of_regions_check"])
worst_err = max(abs(a[3] - a[4]) for a in g["sum_of_regions_check"])
lines.append(f"max |global - sum regions| = {worst_change:.4f} Gt; max |global err - quadrature| = {worst_err:.4f} Gt")
lines.append("Table 1 regional Gt/yr sum = %.1f; Table 1 mm sum = %.2f" % (
    sum(TABLE1[r][4] for r in REGION_FILES), sum(TABLE1[r][6] for r in REGION_FILES)))

with open(os.path.join(OUT_DIR, "compare.txt"), "w", encoding="utf-8", newline="\n") as handle:
    handle.write("\n".join(lines) + "\n")
print("\n".join(lines))
