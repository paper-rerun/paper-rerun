"""Post-hoc probes (after PREREG freeze). Usage: python -I posthoc.py <results_dir> <recount.json>"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import TABLE1, REGION_FILES, read_rows, select_years  # noqa: E402

RESULTS_DIR = sys.argv[1]
data = json.load(open(sys.argv[2], encoding="utf-8"))
OCEAN = 362.5
g = data["global"]
first, second = g["first_half_gt"], g["second_half_gt"]
r1, r2 = first["rate"], second["rate"]
e1, e2 = first["rate_err_E1"], second["rate_err_E1"]

print("## A. Increase 36 +- 10 %: candidate error formulas (printed 10)")
candidates = {
    "ratio, independent, 95%": (r2 / r1) * math.sqrt((e1 / r1) ** 2 + (e2 / r2) ** 2) * 100,
    "ratio, independent, /1.96 (1 sigma)": (r2 / r1) * math.sqrt((e1 / r1) ** 2 + (e2 / r2) ** 2) * 100 / 1.96,
    "difference err / r1, 95%": math.sqrt(e1 ** 2 + e2 ** 2) / abs(r1) * 100,
    "difference err / r1, 1 sigma": math.sqrt(e1 ** 2 + e2 ** 2) / abs(r1) * 100 / 1.96,
    "e2/r1 only": e2 / abs(r1) * 100,
    "e1/r1 only": e1 / abs(r1) * 100,
    "(e1+e2)/2 / r1": (e1 + e2) / 2 / abs(r1) * 100,
    "ratio, errors fully correlated (e2/r2 - e1/r1)": abs((r2 / r1) * (e2 / r2 - e1 / r1)) * 100,
}
for name, value in candidates.items():
    print(f"  {name}: {value:.2f}")

print("## B. Discussion 18.1 +- 0.9 mm (Table 1 says 18.05 +- 1.07)")
full = g["full_gt"]
print(f"  calendar 2000-2023: {-full['total'] / OCEAN:.3f} +- {full['total_err_E1'] / OCEAN:.3f}")
for sel in ("B", "A"):
    regional = [data["regional"][r]["hydro_" + sel]["gt"] for r in REGION_FILES]
    total = sum(x["total"] for x in regional)
    err = math.sqrt(sum(x["total_err_E1"] ** 2 for x in regional))
    print(f"  sum of regional hydro Y-{sel}: {-total / OCEAN:.3f} +- {err / OCEAN:.3f}")
annual = {a[0]: a for a in g["annual"]}
for last in (2022, 2023):
    for start in (2000, 2001):
        years = [annual[y] for y in range(start, last + 1)]
        total = sum(a[1] for a in years)
        err = math.sqrt(sum(a[2] ** 2 for a in years))
        print(f"  calendar {start}-{last}: {-total / OCEAN:.3f} +- {err / OCEAN:.3f}")
print(f"  1.07/1.96*1.645 (90% CI) = {1.0676 / 1.96 * 1.645:.3f}")

print("## C. Low latitudes: data groups and per-year values")
fields, rows = read_rows(os.path.join(RESULTS_DIR, "hydrological_years", "16_low_latitudes.csv"))
sel = select_years(rows, 2000, 2023, "B")
for group in ("combined", "demdiff_and_glaciological", "altimetry", "gravimetry"):
    values = [r.get(group + "_mwe", float("nan")) for r in sel]
    finite = [v for v in values if isinstance(v, float) and math.isfinite(v)]
    gts = [r.get(group + "_gt", float("nan")) for r in sel]
    finite_gt = [v for v in gts if isinstance(v, float) and math.isfinite(v)]
    if finite:
        print(f"  {group}: n={len(finite)} mean mwe={sum(finite) / len(finite):.4f} "
              f"mean Gt={sum(finite_gt) / max(len(finite_gt), 1):.4f} sum Gt={sum(finite_gt):.2f}")
print("  year, area, combined_mwe, combined_gt: ",
      [(r["start_dates"], round(r["glacier_area"], 1), round(r["combined_mwe"], 3), round(r["combined_gt"], 3)) for r in sel])
for n_years, label in ((23, "2001-2023"), (22, "2002-2023")):
    sub = sel[-n_years:]
    print(f"  {label}: mean mwe={sum(r['combined_mwe'] for r in sub) / n_years:.4f} "
          f"mean Gt={sum(r['combined_gt'] for r in sub) / n_years:.4f}")
sub = sel[:20]
print(f"  2000-2019: mean mwe={sum(r['combined_mwe'] for r in sub) / 20:.4f} mean Gt={sum(r['combined_gt'] for r in sub) / 20:.4f}")
print(f"  printed mwe*area check: -0.38 * 2.369e3/1000 *... Gt/mwe ratio printed = {0.8 / 0.38:.3f} kkm2, "
      f"file mean area = {sum(r['glacier_area'] for r in sel) / len(sel):.1f} km2")

print("## D. '14 out of 19': specific (m w.e.) halves instead of Gt")
for sel_name in ("B", "A"):
    slowed = []
    for r in REGION_FILES:
        h = data["regional"][r]["hydro_" + sel_name]
        if h["second_mwe"]["rate"] >= h["first_mwe"]["rate"]:
            slowed.append((r, round(h["first_mwe"]["rate"], 3), round(h["second_mwe"]["rate"], 3)))
    print(f"  Y-{sel_name} mwe: increased={19 - len(slowed)} slowed={slowed}")

print("## E. Relative loss, decimals, by size class (Table 1 area <= 15,000 small)")
for r in REGION_FILES:
    t = TABLE1[r]
    total = data["regional"][r]["hydro_B"]["gt"]["total"]
    print(f"  {r}: area={t[0]} {'small' if t[0] <= 15000 else 'large'} rel={100 * total / t[1]:.2f}% "
          f"(Table1 mm*362.5/mass={100 * t[6] * OCEAN / t[1]:.2f}%)")

print("## F. Aggregated regions quoted in the text")
cal = {r: data["regional"][r]["calendar"] for r in REGION_FILES}
for label, regions in (("GRL+ANT", ["5_greenland_periphery", "19_antarctic_and_subantarctic"]),):
    for start, end in ((2000, 2023), (2000, 2019)):
        tot, err2 = 0.0, 0.0
        for r in regions:
            _, rows_cal = read_rows(os.path.join(RESULTS_DIR, "calendar_years", r + ".csv"))
            sub = select_years(rows_cal, start, end, "A")
            tot += sum(x["combined_gt"] for x in sub) / len(sub)
            err2 += (math.sqrt(sum(x["combined_gt_errors"] ** 2 for x in sub)) / len(sub)) ** 2
        print(f"  {label} calendar {start}-{end}: {tot:.2f} +- {math.sqrt(err2):.2f} Gt/yr (printed -53 +- 11)")
hb = sum(data["regional"][r]["hydro_B"]["gt"]["rate"] for r in ["5_greenland_periphery", "19_antarctic_and_subantarctic"])
print(f"  GRL+ANT hydro Y-B 2000-2023: {hb:.2f}")
_, grows = read_rows(os.path.join(RESULTS_DIR, "calendar_years", "0_global.csv"))
sub = select_years(grows, 2000, 2019, "A")
print(f"  global calendar 2000-2019: {sum(x['combined_gt'] for x in sub) / 20:.1f} Gt/yr")
print(f"  2002-2021 global Gt/yr: {g['p2002_2021_gt']['rate']:.1f}; vs Greenland 0.62 mm/yr = {0.62 * OCEAN:.0f} Gt/yr "
      f"-> ratio {g['p2002_2021_gt']['rate'] / (-0.62 * OCEAN):.3f}")
print(f"  share of observed SLR: 0.72/3.64={0.72 / 3.64:.3f}, 0.62/3.64={0.62 / 3.64:.3f}, 1.19/3.64={1.19 / 3.64:.3f}")
print(f"  +2.27 m w.e. * 705,221 km2 = {2.27 * 705221 / 1000:.0f} Gt; 1602/362.5 = {1602 / OCEAN:.2f} mm")

print("## G. Area in 2000: Table 1 vs file glacier_area of first hydro year and calendar 2000")
for r in REGION_FILES:
    _, crow = read_rows(os.path.join(RESULTS_DIR, "calendar_years", r + ".csv"))
    hydro_area = data["regional"][r]["hydro_B"]["area_first_row"]
    print(f"  {r}: Table1={TABLE1[r][0]} hydro_first={hydro_area:.0f} cal2000={crow[0]['glacier_area']:.0f}")
_, grows = read_rows(os.path.join(RESULTS_DIR, "calendar_years", "0_global.csv"))
print(f"  global: Table1={TABLE1['0_global'][0]} cal2000={grows[0]['glacier_area']:.0f}")
print(f"  Table1 area sum = {sum(TABLE1[r][0] for r in REGION_FILES)}; mass sum = {sum(TABLE1[r][1] for r in REGION_FILES)}")
print(f"  area err quadrature = {math.sqrt(sum((0.05 * TABLE1[r][0]) ** 2 for r in REGION_FILES)):.0f} (printed 11,631)")

print("## H. Table 1 global mwe vs regional: sum(mwe*area)/area")
print(f"  {sum(TABLE1[r][2] * TABLE1[r][0] for r in REGION_FILES) / sum(TABLE1[r][0] for r in REGION_FILES):.3f}")
