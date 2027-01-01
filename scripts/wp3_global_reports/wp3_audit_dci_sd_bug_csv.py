#!/usr/bin/env python3
"""
White Paper III - Exact CSV Audit of the 6-Year Deliberative Component SD Bug (v9-v16)
and 4-Stage Disclaimer Precision Sync.
"""

import json
import re
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"


def detect_sep(p: Path) -> str:
    with p.open("r", encoding="utf-8", errors="ignore") as f:
        h = f.readline()
    return ";" if h.count(";") > h.count(",") else ","


def find_cy_csv_for_version(major_v: int) -> Path:
    best = None
    best_score = (-1, -1, -1)
    for p in ARCHIVE_DIR.rglob("*.csv"):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" in low:
            continue
        m = re.search(r"v(\d+(?:\.\d+)?)", f"{p.parent.name}/{p.name}", flags=re.IGNORECASE)
        if not m:
            continue
        parts = m.group(1).split(".")
        maj = int(parts[0])
        minor = int(parts[1]) if len(parts) > 1 else 0
        if maj != major_v:
            continue
        prio = 3 if ("full" in low and "other" in low) else (1 if "core" in low else 2)
        score = (prio, minor, p.stat().st_size)
        if score > best_score:
            best_score = score
            best = p
    return best


def main():
    print("=" * 78)
    print("EXACT CSV AUDIT: 6-YEAR v2xdl_delib_sd CORRUPTION (v8-v16)")
    print("=" * 78)

    rows = []
    for maj in range(8, 17):
        report_yr = maj + 2010
        data_yr = report_yr - 1
        p = find_cy_csv_for_version(maj)
        if p is None:
            continue
        sep = detect_sep(p)
        hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()
        sd_col = "v2xdl_delib_sd" if "v2xdl_delib_sd" in hdr else None
        val_col = "v2xdl_delib" if "v2xdl_delib" in hdr else None
        ldi_sd_col = "v2x_libdem_sd" if "v2x_libdem_sd" in hdr else None
        use = [c for c in ["country_id", "year", val_col, sd_col, ldi_sd_col] if c]
        df = pd.read_csv(p, sep=sep, usecols=use, low_memory=False)
        d = df[df["year"] == data_yr].copy()
        n_tot = int(d[sd_col].notna().sum()) if sd_col else 0
        if sd_col and n_tot > 0:
            s = pd.to_numeric(d[sd_col], errors="coerce").dropna()
            n_gt_050 = int((s > 0.50).sum())
            pct_gt_050 = round(100.0 * n_gt_050 / len(s), 2)
            med_sd = round(float(s.median()), 4)
            mean_sd = round(float(s.mean()), 4)
            min_sd = round(float(s.min()), 4)
            max_sd = round(float(s.max()), 4)
            ind_s = d[pd.to_numeric(d["country_id"], errors="coerce") == 39][sd_col]
            ind_sd = round(float(ind_s.iloc[0]), 4) if len(ind_s) and pd.notna(ind_s.iloc[0]) else np.nan
        else:
            n_gt_050, pct_gt_050, med_sd, mean_sd, min_sd, max_sd, ind_sd = 0, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan

        all_s = pd.to_numeric(df[sd_col], errors="coerce").dropna() if sd_col else pd.Series(dtype=float)
        all_gt_050 = int((all_s > 0.50).sum()) if len(all_s) else 0
        ldi_med = round(float(pd.to_numeric(d[ldi_sd_col], errors="coerce").median()), 4) if ldi_sd_col else np.nan
        rows.append({
            "report_year": report_yr,
            "dataset_version": f"v{maj}",
            "data_year": data_yr,
            "csv_file": p.name,
            "n_countries_sd": n_tot,
            "n_sd_gt_050": n_gt_050,
            "pct_sd_gt_050": pct_gt_050,
            "all_yrs_n_sd": int(len(all_s)),
            "all_yrs_n_sd_gt_050": all_gt_050,
            "all_yrs_pct_sd_gt_050": round(100.0 * all_gt_050 / len(all_s), 2) if len(all_s) else np.nan,
            "median_dci_sd": med_sd,
            "mean_dci_sd": mean_sd,
            "min_dci_sd": min_sd,
            "max_dci_sd": max_sd,
            "india_dci_sd": ind_sd,
            "median_ldi_sd_ref": ldi_med,
        })

    out_df = pd.DataFrame(rows)
    out_df.to_csv(OUT_DIR / "global_v2xdl_delib_sd_bug_v8_v16.csv", index=False)
    print(out_df[["report_year", "dataset_version", "n_countries_sd", "n_sd_gt_050", "pct_sd_gt_050", "median_dci_sd", "min_dci_sd", "max_dci_sd", "india_dci_sd", "median_ldi_sd_ref"]].to_string(index=False))

    # Sync exact 4-stage disclaimer classification into dr_2017_2026_rhetoric_and_structure.csv & defect_matrix.csv
    stage_map = {
        2017: "Stage 0: None",
        2018: "Stage 1a: 'do not necessarily reflect' (Project/Steering)",
        2019: "Stage 1a: 'do not necessarily reflect' (Project/Steering)",
        2020: "Stage 1a: 'do not necessarily reflect' (Project/Steering)",
        2021: "Stage 1a: 'do not necessarily reflect' (Project/Steering)",
        2022: "Stage 1a: 'do not necessarily reflect' (Project/Steering)",
        2023: "Stage 1b: 'signature publication of Institute; do not reflect' (Project/Steering)",
        2024: "Stage 1b: 'signature publication of Institute; do not reflect' (Project/Steering)",
        2025: "Stage 2: 'DISCLAIMER: do not reflect Project, Steering, OR V-Dem Institute'",
        2026: "Stage 2: 'DISCLAIMER: do not reflect Project, Steering, OR V-Dem Institute'",
    }
    for fname in ("dr_2017_2026_rhetoric_and_structure.csv", "dr_2017_2026_defect_matrix.csv"):
        fp = OUT_DIR / fname
        if fp.exists():
            tdf = pd.read_csv(fp)
            tdf["disclaimer_stage"] = tdf["report_year"].map(stage_map)
            if fname == "dr_2017_2026_defect_matrix.csv":
                sd_map = dict(zip(out_df["report_year"], out_df["n_sd_gt_050"]))
                tdf["csv_dci_sd_gt_050_countries"] = tdf["report_year"].map(sd_map).fillna(0).astype(int)
            tdf.to_csv(fp, index=False)
            print(f"Synced 4-stage disclaimer & exact CSV DCI-SD counts in {fname}")


if __name__ == "__main__":
    main()
