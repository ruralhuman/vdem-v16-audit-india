#!/usr/bin/env python3
"""
White Paper III - Phase 1A (Script 1)
Global Retroactive Drift Audit across all V-Dem polities (v5-v16, 2000-2024).
Outputs compact CSV summaries to outputs/wp3_global_reports/.
"""

import json
import math
import re
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

REGION_MAP = {
    1: "Eastern Europe & Central Asia",
    2: "Latin America & Caribbean",
    3: "MENA",
    4: "Sub-Saharan Africa",
    5: "Western Europe & North America",
    6: "Asia & Pacific",
}


def detect_sep(csv_path: Path) -> str:
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        header = f.readline()
    return ";" if header.count(";") > header.count(",") else ","


def parse_version(path: Path):
    s = f"{path.parent.name}/{path.name}"
    m = re.search(r"v(\d+(?:\.\d+)?)", s, flags=re.IGNORECASE)
    if m:
        ver = m.group(1)
        parts = ver.split(".")
        return (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0), f"v{ver}"
    return None, None


def file_priority(path: Path) -> int:
    s = f"{path.parent.name}/{path.name}".lower()
    if "full" in s and "other" in s:
        return 3
    if "core" in s:
        return 1
    return 2


def discover_cy_files(archive_dir: Path) -> dict:
    candidates = {}
    for p in sorted(archive_dir.rglob("*.csv")):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" in low:
            continue
        vtuple, vlabel = parse_version(p)
        if vtuple is None:
            continue
        prio = file_priority(p)
        size = p.stat().st_size
        prev = candidates.get(vtuple)
        if prev is None or (prio, size) > (prev["prio"], prev["size"]):
            candidates[vtuple] = {
                "vtuple": vtuple,
                "vlabel": vlabel,
                "path": p,
                "prio": prio,
                "size": size,
                "sep": detect_sep(p),
            }
    return dict(sorted(candidates.items()))


def load_cy_slice(info: dict, needed_cols: list) -> pd.DataFrame:
    p = info["path"]
    sep = info["sep"]
    dec = "," if sep == ";" else "."
    hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()
    use = [c for c in needed_cols if c in hdr]
    if "year" not in use or ("country_id" not in use and "country_name" not in use):
        return pd.DataFrame()
    df = pd.read_csv(p, sep=sep, decimal=dec, usecols=use, low_memory=False)
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df = df[(df["year"] >= 2000) & (df["year"] <= 2025)].copy()
    if "country_id" in df.columns:
        df["country_id"] = pd.to_numeric(df["country_id"], errors="coerce")
        df = df.dropna(subset=["country_id"])
        df["country_id"] = df["country_id"].astype(int)
    num_cols = [c for c in use if c not in ("country_name", "country_text_id", "year", "country_id")]
    for c in num_cols:
        if df[c].dtype == object:
            df[c] = df[c].astype(str).str.replace(",", ".", regex=False)
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def two_sided_sign_p(k_neg: int, n: int) -> float:
    if n == 0:
        return float("nan")
    if n <= 1000:
        k = min(k_neg, n - k_neg)
        log_2n = n * math.log(2.0)
        p_tail = 0.0
        for i in range(k + 1):
            log_comb = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
            p_tail += math.exp(log_comb - log_2n)
        return min(1.0, 2.0 * p_tail)
    z = (abs(k_neg - 0.5 * n) - 0.5) / math.sqrt(0.25 * n)
    return math.erfc(z / math.sqrt(2.0))


def main():
    print("=" * 78)
    print("WP3 PHASE 1A - SCRIPT 1: GLOBAL RETROACTIVE DRIFT AUDIT (v5-v16)")
    print("=" * 78)

    cy_files = discover_cy_files(ARCHIVE_DIR)
    print(f"Discovered {len(cy_files)} canonical Country-Year CSV vintages:")
    for vt, info in cy_files.items():
        print(f"  {info['vlabel']:6s} | prio={info['prio']} | sep='{info['sep']}' | {info['path'].name}")

    if (16, 0) not in cy_files:
        raise FileNotFoundError("v16 Country-Year CSV not found in vdem-archive/extracted/")

    base_cols = [
        "country_id", "country_name", "country_text_id", "year",
        "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh",
        "v2x_libdem", "v2x_libdem_codelow", "v2x_libdem_codehigh",
    ]
    v16_extra = ["e_regionpol_6C", "e_wb_pop", "e_pop", "v2x_regime"]

    v16_df = load_cy_slice(cy_files[(16, 0)], base_cols + v16_extra)
    v16_2025 = v16_df[v16_df["year"] == 2025].copy()
    pop_col = "e_wb_pop" if "e_wb_pop" in v16_df.columns else ("e_pop" if "e_pop" in v16_df.columns else None)

    meta_rows = []
    for cid, grp in v16_df.sort_values("year").groupby("country_id"):
        cname = grp["country_name"].dropna().iloc[-1] if grp["country_name"].notna().any() else str(cid)
        ctext = grp["country_text_id"].dropna().iloc[-1] if "country_text_id" in grp and grp["country_text_id"].notna().any() else ""
        reg = grp["e_regionpol_6C"].dropna().iloc[-1] if "e_regionpol_6C" in grp and grp["e_regionpol_6C"].notna().any() else np.nan
        pop = grp[pop_col].dropna().iloc[-1] if (pop_col and grp[pop_col].notna().any()) else np.nan
        reg_2025 = grp.loc[grp["year"] == 2025, "v2x_regime"].iloc[0] if (grp["year"] == 2025).any() and "v2x_regime" in grp else np.nan
        edi_2025 = grp.loc[grp["year"] == 2025, "v2x_polyarchy"].iloc[0] if (grp["year"] == 2025).any() else np.nan
        meta_rows.append({
            "country_id": int(cid),
            "country_name": cname,
            "country_text_id": ctext,
            "region_code": reg,
            "region_name": REGION_MAP.get(int(reg), "Other/Unknown") if pd.notna(reg) else "Other/Unknown",
            "latest_pop": pop,
            "v16_edi_2025": edi_2025,
            "v16_regime_2025": reg_2025,
        })
    meta_df = pd.DataFrame(meta_rows)

    earliest_edi = {}
    earliest_ldi = {}
    v10_df = None
    v8_df = None
    major_series = {}

    for vt, info in cy_files.items():
        if vt >= (16, 0):
            major_series[16] = v16_df
            continue
        df = load_cy_slice(info, base_cols)
        if df.empty:
            continue
        major_series[vt[0]] = df
        if vt == (10, 0):
            v10_df = df.copy()
        if vt == (8, 0):
            v8_df = df.copy()

        if "v2x_polyarchy" in df.columns:
            sub = df[["country_id", "year", "v2x_polyarchy"]].dropna()
            for cid, yr, val in sub.itertuples(index=False):
                key = (int(cid), int(yr))
                if key not in earliest_edi:
                    earliest_edi[key] = (info["vlabel"], float(val))
        if "v2x_libdem" in df.columns:
            sub = df[["country_id", "year", "v2x_libdem"]].dropna()
            for cid, yr, val in sub.itertuples(index=False):
                key = (int(cid), int(yr))
                if key not in earliest_ldi:
                    earliest_ldi[key] = (info["vlabel"], float(val))

    v16_panel = v16_df[(v16_df["year"] >= 2000) & (v16_df["year"] <= 2024)][
        ["country_id", "year", "v2x_polyarchy", "v2x_libdem"]
    ].rename(columns={"v2x_polyarchy": "v16_edi", "v2x_libdem": "v16_ldi"}).copy()

    v16_panel["earliest_edi_v"] = [earliest_edi.get((c, y), (None, np.nan))[0] for c, y in zip(v16_panel["country_id"], v16_panel["year"])]
    v16_panel["earliest_edi"] = [earliest_edi.get((c, y), (None, np.nan))[1] for c, y in zip(v16_panel["country_id"], v16_panel["year"])]
    v16_panel["earliest_ldi_v"] = [earliest_ldi.get((c, y), (None, np.nan))[0] for c, y in zip(v16_panel["country_id"], v16_panel["year"])]
    v16_panel["earliest_ldi"] = [earliest_ldi.get((c, y), (None, np.nan))[1] for c, y in zip(v16_panel["country_id"], v16_panel["year"])]

    if v10_df is not None:
        v10_sub = v10_df[["country_id", "year", "v2x_polyarchy", "v2x_libdem"]].rename(
            columns={"v2x_polyarchy": "v10_edi", "v2x_libdem": "v10_ldi"}
        )
        v16_panel = v16_panel.merge(v10_sub, on=["country_id", "year"], how="left")
    if v8_df is not None:
        v8_sub = v8_df[["country_id", "year", "v2x_polyarchy", "v2x_libdem"]].rename(
            columns={"v2x_polyarchy": "v8_edi", "v2x_libdem": "v8_ldi"}
        )
        v16_panel = v16_panel.merge(v8_sub, on=["country_id", "year"], how="left")

    v16_panel["d_earliest_edi"] = v16_panel["v16_edi"] - v16_panel["earliest_edi"]
    v16_panel["d_earliest_ldi"] = v16_panel["v16_ldi"] - v16_panel["earliest_ldi"]
    v16_panel["d_v10_edi"] = v16_panel["v16_edi"] - v16_panel["v10_edi"]
    v16_panel["d_v10_ldi"] = v16_panel["v16_ldi"] - v16_panel["v10_ldi"]
    v16_panel["d_v8_edi"] = v16_panel["v16_edi"] - v16_panel["v8_edi"]

    active_cids = set(v16_2025["country_id"].unique())
    panel = v16_panel[v16_panel["country_id"].isin(active_cids)].merge(meta_df, on="country_id", how="left")

    c_rows = []
    for cid, grp in panel.groupby("country_id"):
        g_e = grp.dropna(subset=["d_earliest_edi"])
        g_10 = grp[grp["year"] <= 2019].dropna(subset=["d_v10_edi"])
        g_e_ldi = grp.dropna(subset=["d_earliest_ldi"])
        g_10_ldi = grp[grp["year"] <= 2019].dropna(subset=["d_v10_ldi"])
        c_rows.append({
            "country_id": cid,
            "country_name": grp["country_name"].iloc[0],
            "country_text_id": grp["country_text_id"].iloc[0],
            "region_name": grp["region_name"].iloc[0],
            "latest_pop": grp["latest_pop"].iloc[0],
            "v16_edi_2025": grp["v16_edi_2025"].iloc[0],
            "n_yr_earliest": len(g_e),
            "n_neg_earliest": int((g_e["d_earliest_edi"] < 0).sum()),
            "pct_neg_earliest": 100.0 * (g_e["d_earliest_edi"] < 0).mean() if len(g_e) else np.nan,
            "mean_d_earliest_edi": g_e["d_earliest_edi"].mean() if len(g_e) else np.nan,
            "min_d_earliest_edi": g_e["d_earliest_edi"].min() if len(g_e) else np.nan,
            "max_d_earliest_edi": g_e["d_earliest_edi"].max() if len(g_e) else np.nan,
            "mean_d_earliest_ldi": g_e_ldi["d_earliest_ldi"].mean() if len(g_e_ldi) else np.nan,
            "n_yr_v10": len(g_10),
            "n_neg_v10": int((g_10["d_v10_edi"] < 0).sum()),
            "pct_neg_v10": 100.0 * (g_10["d_v10_edi"] < 0).mean() if len(g_10) else np.nan,
            "mean_d_v10_edi": g_10["d_v10_edi"].mean() if len(g_10) else np.nan,
            "mean_d_v10_ldi": g_10_ldi["d_v10_ldi"].mean() if len(g_10_ldi) else np.nan,
        })
    country_df = pd.DataFrame(c_rows).sort_values("mean_d_earliest_edi").reset_index(drop=True)
    country_df["rank_most_downward_earliest"] = np.arange(1, len(country_df) + 1)
    country_df["rank_most_downward_v10"] = country_df["mean_d_v10_edi"].rank(method="min", ascending=True)
    country_df.to_csv(OUT_DIR / "global_retroactive_drift_by_country.csv", index=False)

    yr_rows = []
    for yr, grp in panel.groupby("year"):
        ge = grp.dropna(subset=["d_earliest_edi"])
        g10 = grp.dropna(subset=["d_v10_edi"])
        ind = grp[grp["country_id"] == 39]
        yr_rows.append({
            "year": int(yr),
            "n_countries_earliest": len(ge),
            "global_mean_d_earliest_edi": ge["d_earliest_edi"].mean(),
            "global_median_d_earliest_edi": ge["d_earliest_edi"].median(),
            "global_pct_neg_earliest": 100.0 * (ge["d_earliest_edi"] < 0).mean() if len(ge) else np.nan,
            "global_mean_d_v10_edi": g10["d_v10_edi"].mean() if len(g10) else np.nan,
            "global_median_d_v10_edi": g10["d_v10_edi"].median() if len(g10) else np.nan,
            "global_pct_neg_v10": 100.0 * (g10["d_v10_edi"] < 0).mean() if len(g10) else np.nan,
            "india_d_earliest_edi": ind["d_earliest_edi"].iloc[0] if len(ind) else np.nan,
            "india_d_v10_edi": ind["d_v10_edi"].iloc[0] if len(ind) else np.nan,
        })
    yr_df = pd.DataFrame(yr_rows)
    yr_df.to_csv(OUT_DIR / "global_retroactive_drift_by_year.csv", index=False)

    reg_df = country_df.groupby("region_name", as_index=False).agg(
        n_countries=("country_id", "count"),
        mean_d_earliest_edi=("mean_d_earliest_edi", "mean"),
        median_d_earliest_edi=("mean_d_earliest_edi", "median"),
        pct_countries_net_down_earliest=("mean_d_earliest_edi", lambda s: 100.0 * (s < 0).mean()),
        mean_d_v10_edi=("mean_d_v10_edi", "mean"),
        pct_countries_net_down_v10=("mean_d_v10_edi", lambda s: 100.0 * (s < 0).mean()),
        mean_d_v10_ldi=("mean_d_v10_ldi", "mean"),
    ).sort_values("mean_d_earliest_edi")
    reg_df.to_csv(OUT_DIR / "global_retroactive_drift_by_region.csv", index=False)

    top15_ids = set(country_df.dropna(subset=["latest_pop"]).nlargest(15, "latest_pop")["country_id"])
    country_df["is_top15_pop"] = country_df["country_id"].isin(top15_ids)
    pop_grp = country_df.groupby("is_top15_pop", as_index=False).agg(
        n_countries=("country_id", "count"),
        mean_d_earliest_edi=("mean_d_earliest_edi", "mean"),
        mean_d_v10_edi=("mean_d_v10_edi", "mean"),
        pct_net_down_v10=("mean_d_v10_edi", lambda s: 100.0 * (s < 0).mean()),
    )

    majors_sorted = sorted(k for k in major_series.keys() if k >= 10)
    hpd_records = []
    for anchor_yr in (2014, 2019):
        for i in range(len(majors_sorted) - 1):
            v_prev, v_curr = majors_sorted[i], majors_sorted[i + 1]
            d_prev = major_series[v_prev]
            d_curr = major_series[v_curr]
            req = {"country_id", "year", "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh"}
            if not req.issubset(d_prev.columns) or not {"country_id", "year", "v2x_polyarchy"}.issubset(d_curr.columns):
                continue
            p_sub = d_prev[(d_prev["year"] == anchor_yr) & (d_prev["country_id"].isin(active_cids))][
                ["country_id", "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh"]
            ].rename(columns={"v2x_polyarchy": "prev_val", "v2x_polyarchy_codelow": "prev_lo", "v2x_polyarchy_codehigh": "prev_hi"})
            c_sub = d_curr[(d_curr["year"] == anchor_yr) & (d_curr["country_id"].isin(active_cids))][
                ["country_id", "v2x_polyarchy"]
            ].rename(columns={"v2x_polyarchy": "curr_val"})
            m = p_sub.merge(c_sub, on="country_id").dropna()
            breach = (m["curr_val"] < m["prev_lo"]) | (m["curr_val"] > m["prev_hi"])
            hpd_records.append({
                "anchor_year": anchor_yr,
                "transition": f"v{v_prev}->v{v_curr}",
                "n_countries": len(m),
                "n_breaches_68hpd": int(breach.sum()),
                "pct_breaches": 100.0 * breach.mean() if len(m) else np.nan,
                "mean_step_delta": (m["curr_val"] - m["prev_val"]).mean(),
                "pct_neg_step": 100.0 * ((m["curr_val"] - m["prev_val"]) < 0).mean(),
            })
    hpd_df = pd.DataFrame(hpd_records)
    hpd_df.to_csv(OUT_DIR / "global_hpd_step_breaches_v10_v16.csv", index=False)

    valid_e = panel.dropna(subset=["d_earliest_edi"])
    valid_10 = panel[panel["year"] <= 2019].dropna(subset=["d_v10_edi"])
    cy_neg_e = int((valid_e["d_earliest_edi"] < 0).sum())
    cy_neg_10 = int((valid_10["d_v10_edi"] < 0).sum())
    c_neg_e = int((country_df["mean_d_earliest_edi"] < 0).sum())
    c_neg_10 = int((country_df["mean_d_v10_edi"] < 0).sum())
    all25_neg = country_df[(country_df["n_yr_earliest"] == 25) & (country_df["n_neg_earliest"] == 25)]
    ind_row = country_df[country_df["country_id"] == 39].iloc[0]

    summary = {
        "n_active_countries_v16": int(len(country_df)),
        "cy_earliest_n": int(len(valid_e)),
        "cy_earliest_neg_n": cy_neg_e,
        "cy_earliest_neg_pct": round(100.0 * cy_neg_e / len(valid_e), 2),
        "cy_earliest_mean": round(float(valid_e["d_earliest_edi"].mean()), 5),
        "cy_earliest_median": round(float(valid_e["d_earliest_edi"].median()), 5),
        "cy_earliest_sign_p": two_sided_sign_p(cy_neg_e, len(valid_e)),
        "cy_v10_n": int(len(valid_10)),
        "cy_v10_neg_n": cy_neg_10,
        "cy_v10_neg_pct": round(100.0 * cy_neg_10 / len(valid_10), 2),
        "cy_v10_mean": round(float(valid_10["d_v10_edi"].mean()), 5),
        "cy_v10_median": round(float(valid_10["d_v10_edi"].median()), 5),
        "cy_v10_sign_p": two_sided_sign_p(cy_neg_10, len(valid_10)),
        "countries_net_down_earliest_n": c_neg_e,
        "countries_net_down_earliest_pct": round(100.0 * c_neg_e / len(country_df), 2),
        "countries_net_down_earliest_sign_p": two_sided_sign_p(c_neg_e, len(country_df)),
        "countries_net_down_v10_n": c_neg_10,
        "countries_net_down_v10_pct": round(100.0 * c_neg_10 / len(country_df), 2),
        "countries_net_down_v10_sign_p": two_sided_sign_p(c_neg_10, len(country_df)),
        "sign_test_independence_note": "Lead with country-level sign_p (N=179) rather than country-year sign_p to avoid within-country temporal autocorrelation.",
        "countries_100pct_down_25of25_n": int(len(all25_neg)),
        "countries_100pct_down_25of25_names": all25_neg["country_name"].tolist(),
        "india_mean_d_earliest_edi": round(float(ind_row["mean_d_earliest_edi"]), 5),
        "india_min_d_earliest_edi": round(float(ind_row["min_d_earliest_edi"]), 5),
        "india_rank_most_downward_earliest": int(ind_row["rank_most_downward_earliest"]),
        "india_mean_d_v10_edi": round(float(ind_row["mean_d_v10_edi"]), 5),
        "india_rank_most_downward_v10": int(ind_row["rank_most_downward_v10"]),
        "global_hpd_total_checks": int(hpd_df["n_countries"].sum()),
        "global_hpd_total_breaches": int(hpd_df["n_breaches_68hpd"].sum()),
    }
    (OUT_DIR / "global_retroactive_drift_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n--- GLOBAL RETROACTIVE DRIFT SUMMARY (v5-v16) ---")
    print(f"Country-Years (v16 - earliest, 2000-2024): {cy_neg_e}/{len(valid_e)} negative ({summary['cy_earliest_neg_pct']:.2f}%), mean={summary['cy_earliest_mean']:+.5f}, median={summary['cy_earliest_median']:+.5f}, p={summary['cy_earliest_sign_p']:.2e}")
    print(f"Country-Years (v16 - v10,      2000-2019): {cy_neg_10}/{len(valid_10)} negative ({summary['cy_v10_neg_pct']:.2f}%), mean={summary['cy_v10_mean']:+.5f}, median={summary['cy_v10_median']:+.5f}, p={summary['cy_v10_sign_p']:.2e}")
    print(f"Countries net downward (earliest): {c_neg_e}/{len(country_df)} ({summary['countries_net_down_earliest_pct']:.1f}%), country-level p={summary['countries_net_down_earliest_sign_p']:.2e}")
    print(f"Countries net downward (v16-v10):  {c_neg_10}/{len(country_df)} ({summary['countries_net_down_v10_pct']:.1f}%), country-level p={summary['countries_net_down_v10_sign_p']:.2e}")
    print(f"Countries with 25/25 years negative: {len(all25_neg)} -> {all25_neg['country_name'].tolist()[:15]}")
    print(f"INDIA CHECKSUM: mean(v16-earliest)={ind_row['mean_d_earliest_edi']:+.4f} (rank #{int(ind_row['rank_most_downward_earliest'])}/{len(country_df)} most downward), min={ind_row['min_d_earliest_edi']:+.4f} | mean(v16-v10)={ind_row['mean_d_v10_edi']:+.4f} (rank #{int(ind_row['rank_most_downward_v10'])}/{len(country_df)})")
    print(f"Global 68% HPD single-step breaches (2014 & 2019, v10->v16): {summary['global_hpd_total_breaches']}/{summary['global_hpd_total_checks']}")
    print("\nRegional Breakdown (mean v16 - earliest / mean v16 - v10):")
    print(reg_df.to_string(index=False))
    print("\nTop-15 Populous vs Rest:")
    print(pop_grp.to_string(index=False))
    print("\nTop 10 Most Downwardly Revised Countries (mean v16 - v10, 2000-2019):")
    print(country_df.sort_values("mean_d_v10_edi").head(10)[["country_name", "region_name", "mean_d_v10_edi", "mean_d_earliest_edi", "n_neg_v10", "n_yr_v10"]].to_string(index=False))
    print("\nTop 10 Most Upwardly Revised Countries (mean v16 - v10, 2000-2019):")
    print(country_df.sort_values("mean_d_v10_edi", ascending=False).head(10)[["country_name", "region_name", "mean_d_v10_edi", "mean_d_earliest_edi", "n_neg_v10", "n_yr_v10"]].to_string(index=False))


if __name__ == "__main__":
    main()
