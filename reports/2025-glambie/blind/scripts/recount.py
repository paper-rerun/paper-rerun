"""Blind recount of GlaMBIE numbers from the WGMS result CSVs (stdlib only).
Usage: python -I recount.py <results_dir> <out_dir>
"""
import csv
import json
import math
import os
import sys

RESULTS_DIR = sys.argv[1]
OUT_DIR = sys.argv[2]
OCEAN_AREA_FACTOR = 362.5  # Gt per mm of sea level

REGION_FILES = ["1_alaska", "2_western_canada_us", "3_arctic_canada_north", "4_arctic_canada_south",
                "5_greenland_periphery", "6_iceland", "7_svalbard", "8_scandinavia", "9_russian_arctic",
                "10_north_asia", "11_central_europe", "12_caucasus_middle_east", "13_central_asia",
                "14_south_asia_west", "15_south_asia_east", "16_low_latitudes", "17_southern_andes",
                "18_new_zealand", "19_antarctic_and_subantarctic"]

# Table 1 as printed (area 2000, mass 2000, mwe rate, err, Gt rate, err, mm, err)
TABLE1 = {
    "1_alaska": (90055, 16497, -0.72, 0.08, -60.8, 6.6, 4.03, 0.44),
    "2_western_canada_us": (14602, 950, -0.68, 0.06, -9.0, 0.9, 0.60, 0.06),
    "3_arctic_canada_north": (105037, 24105, -0.29, 0.02, -30.5, 2.6, 2.02, 0.17),
    "4_arctic_canada_south": (40888, 7648, -0.57, 0.05, -23.1, 2.1, 1.53, 0.14),
    "5_greenland_periphery": (89717, 12525, -0.44, 0.08, -35.1, 7.1, 2.32, 0.47),
    "6_iceland": (11020, 3372, -0.79, 0.11, -8.3, 1.3, 0.55, 0.08),
    "7_svalbard": (34489, 6507, -0.41, 0.04, -13.7, 1.4, 0.91, 0.10),
    "8_scandinavia": (2965, 275, -0.58, 0.03, -1.7, 0.1, 0.11, 0.01),
    "9_russian_arctic": (51633, 11934, -0.32, 0.04, -16.1, 2.1, 1.06, 0.14),
    "10_north_asia": (2493, 137, -0.56, 0.06, -1.3, 0.1, 0.09, 0.01),
    "11_central_europe": (2150, 122, -1.06, 0.04, -2.0, 0.1, 0.13, 0.01),
    "12_caucasus_middle_east": (1286, 50, -0.62, 0.04, -0.7, 0.1, 0.05, 0.00),
    "13_central_asia": (49747, 2946, -0.22, 0.06, -10.4, 2.7, 0.69, 0.18),
    "14_south_asia_west": (33568, 2583, -0.17, 0.05, -5.4, 1.6, 0.36, 0.10),
    "15_south_asia_east": (14942, 816, -0.52, 0.08, -7.3, 1.2, 0.48, 0.08),
    "16_low_latitudes": (2369, 90, -0.38, 0.06, -0.8, 0.1, 0.05, 0.01),
    "17_southern_andes": (29429, 4772, -0.93, 0.22, -26.5, 6.5, 1.68, 0.41),
    "18_new_zealand": (986, 66, -0.96, 0.08, -0.8, 0.1, 0.05, 0.01),
    "19_antarctic_and_subantarctic": (127845, 26336, -0.14, 0.06, -16.9, 8.2, 1.07, 0.52),
    "0_global": (705221, 121728, -0.41, 0.02, -273, 16, 18.05, 1.07),
}


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for raw_row in reader:
            row = {}
            for key, value in raw_row.items():
                try:
                    row[key] = float(value) if value not in ("", None) else float("nan")
                except ValueError:
                    row[key] = value
            rows.append(row)
        return reader.fieldnames, rows


def select_years(rows, first_year, last_year, selection):
    # Y-A: label by start year; Y-B: label by end year
    if selection == "A":
        return [r for r in rows if first_year <= r["start_dates"] < last_year + 1]
    return [r for r in rows if first_year < r["end_dates"] <= last_year + 1]


def aggregate(rows, column):
    values = [r[column] for r in rows]
    errors = [r[column + "_errors"] for r in rows]
    count = len(values)
    total = sum(values)
    total_err_independent = math.sqrt(sum(e * e for e in errors))
    total_err_correlated = sum(errors)
    return {
        "n": count, "total": total, "rate": total / count,
        "total_err_E1": total_err_independent, "rate_err_E1": total_err_independent / count,
        "total_err_E2": total_err_correlated, "rate_err_E2": total_err_correlated / count,
    }


def file_checks(name, fields, rows):
    nonfinite = sum(1 for r in rows for k, v in r.items() if isinstance(v, float) and not math.isfinite(v)
                    and k.startswith("combined"))
    gaps = sum(1 for a, b in zip(rows, rows[1:]) if abs(a["end_dates"] - b["start_dates"]) > 1e-6)
    mwe_to_gt = [abs(r["combined_mwe"] * r["glacier_area"] / 1000 - r["combined_gt"]) for r in rows
                 if "glacier_area" in r and math.isfinite(r.get("combined_mwe", float("nan")))]
    return {
        "file": name, "n_rows": len(rows), "first_start": rows[0]["start_dates"], "last_end": rows[-1]["end_dates"],
        "nonfinite_combined": nonfinite, "gaps": gaps,
        "max_abs_mwe_area_vs_gt": max(mwe_to_gt) if mwe_to_gt else None,
        "columns": fields,
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    out = {"checks": [], "regional": {}, "global": {}}

    # GLOBAL (calendar years)
    global_fields, global_rows = read_rows(os.path.join(RESULTS_DIR, "calendar_years", "0_global.csv"))
    out["checks"].append(file_checks("calendar/0_global", global_fields, global_rows))
    global_full = select_years(global_rows, 2000, 2023, "A")
    out["global"]["full_gt"] = aggregate(global_full, "combined_gt")
    out["global"]["full_mwe"] = aggregate(global_full, "combined_mwe")
    out["global"]["first_half_gt"] = aggregate(select_years(global_rows, 2000, 2011, "A"), "combined_gt")
    out["global"]["second_half_gt"] = aggregate(select_years(global_rows, 2012, 2023, "A"), "combined_gt")
    out["global"]["p2002_2021_gt"] = aggregate(select_years(global_rows, 2002, 2021, "A"), "combined_gt")
    out["global"]["annual"] = [(int(r["start_dates"]), r["combined_gt"], r["combined_gt_errors"],
                                r["combined_mwe"], r["combined_mwe_errors"]) for r in global_full]
    out["global"]["all_rows_span"] = [(r["start_dates"], r["end_dates"]) for r in global_rows]

    # REGIONAL, hydrological and calendar
    calendar_sum = {}
    for region in REGION_FILES:
        hydro_fields, hydro_rows = read_rows(os.path.join(RESULTS_DIR, "hydrological_years", region + ".csv"))
        cal_fields, cal_rows = read_rows(os.path.join(RESULTS_DIR, "calendar_years", region + ".csv"))
        out["checks"].append(file_checks("hydro/" + region, hydro_fields, hydro_rows))
        out["checks"].append(file_checks("calendar/" + region, cal_fields, cal_rows))
        region_out = {}
        for selection in ("A", "B"):
            full = select_years(hydro_rows, 2000, 2023, selection)
            region_out["hydro_" + selection] = {
                "gt": aggregate(full, "combined_gt"), "mwe": aggregate(full, "combined_mwe"),
                "first_gt": aggregate(select_years(hydro_rows, 2000, 2011, selection), "combined_gt"),
                "second_gt": aggregate(select_years(hydro_rows, 2012, 2023, selection), "combined_gt"),
                "first_mwe": aggregate(select_years(hydro_rows, 2000, 2011, selection), "combined_mwe"),
                "second_mwe": aggregate(select_years(hydro_rows, 2012, 2023, selection), "combined_mwe"),
                "area_weighted_mwe_rate": sum(r["combined_gt"] for r in full) * 1000 / sum(r["glacier_area"] for r in full),
                "span": (full[0]["start_dates"], full[-1]["end_dates"]),
                "area_first_row": full[0]["glacier_area"],
            }
        cal_full = select_years(cal_rows, 2000, 2023, "A")
        region_out["calendar"] = {"gt": aggregate(cal_full, "combined_gt"), "mwe": aggregate(cal_full, "combined_mwe"), "first_gt": aggregate(select_years(cal_rows, 2000, 2011, "A"), "combined_gt"), "second_gt": aggregate(select_years(cal_rows, 2012, 2023, "A"), "combined_gt")}
        for r in cal_full:
            key = int(r["start_dates"])
            entry = calendar_sum.setdefault(key, [0.0, 0.0])
            entry[0] += r["combined_gt"]
            entry[1] += r["combined_gt_errors"] ** 2
        out["regional"][region] = region_out

    # global file vs sum of regional calendar files
    out["global"]["sum_of_regions_check"] = [
        (year, gt, calendar_sum[year][0], err, math.sqrt(calendar_sum[year][1]))
        for (year, gt, err, _, _) in out["global"]["annual"]]

    with open(os.path.join(OUT_DIR, "recount.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(out, handle, indent=1)


if __name__ == "__main__":
    main()
