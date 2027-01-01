#!/usr/bin/env python3
"""
White Paper III - Phase 1A (Script 3)
Quantitative Replication & Extension of the Four Co-PIs' Dissent (Coppedge, Gerring,
Knutsen, Teorell, DR 2024-2026) on V-Dem v16 (2000-2025).
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def find_v16_cy() -> Path:
    for p in ARCHIVE_DIR.rglob("*v16*.csv"):
        if p.name.startswith("._") or "coder" in p.name.lower():
            continue
        if "full" in p.name.lower():
            return p
    raise FileNotFoundError("Could not locate V-Dem-CY-Full+Others-v16.csv under vdem-archive/extracted/")


def weighted_mean(vals: pd.Series, wts: pd.Series) -> float:
    mask = vals.notna() & wts.notna() & (wts > 0)
    if not mask.any():
        return float("nan")
    return float(np.average(vals[mask], weights=wts[mask]))


def main():
    print("\n" + "=" * 78)
    print("WP3 PHASE 1A - SCRIPT 3: CO-PI DISSENT & SENSITIVITY MATRIX (v16)")
    print("=" * 78)

    v16_path = find_v16_cy()
    print(f"Using v16 dataset: {v16_path.name}")

    want = [
        "country_id", "country_name", "country_text_id", "year",
        "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh", "v2x_polyarchy_sd",
        "v2x_api", "v2x_mpi",
        "v2x_libdem", "v2x_libdem_codelow", "v2x_libdem_codehigh", "v2x_libdem_sd",
        "v2xel_frefair", "v2xel_frefair_codelow", "v2xel_frefair_codehigh", "v2xel_frefair_sd",
        "v2x_elecreg", "v2x_regime", "v2x_regime_amb",
        "e_wb_pop", "e_pop", "e_regionpol_6C",
    ]
    hdr = pd.read_csv(v16_path, nrows=0, low_memory=False).columns.tolist()
    use = [c for c in want if c in hdr]
    df = pd.read_csv(v16_path, usecols=use, low_memory=False)
    df = df[(df["year"] >= 2000) & (df["year"] <= 2025)].copy()
    df = df.sort_values(["country_id", "year"]).reset_index(drop=True)

    pop_col = "e_wb_pop" if "e_wb_pop" in df.columns else "e_pop"
    last_native_pop_yr = int(df.dropna(subset=[pop_col])["year"].max())
    df["pop_filled"] = df.groupby("country_id")[pop_col].transform(lambda s: s.ffill().bfill())
    print(f"Population column: {pop_col} (last native year with data: {last_native_pop_yr}; forward-filled through 2025)")

    top4_df = df[df["year"] == 2025].nlargest(4, "pop_filled")[["country_id", "country_name", "pop_filled"]]
    top4_ids = set(top4_df["country_id"].tolist())
    us_id = int(df[df["country_text_id"] == "USA"]["country_id"].iloc[0])
    print("Top-4 most populous polities:", top4_df["country_name"].tolist())

    trend_rows = []
    for yr, grp in df.groupby("year"):
        g_ex_ind = grp[grp["country_id"] != 39]
        g_ex_ind_us = grp[~grp["country_id"].isin({39, us_id})]
        g_ex_top4 = grp[~grp["country_id"].isin(top4_ids)]
        g_elec = grp[grp["v2x_elecreg"] == 1] if "v2x_elecreg" in grp.columns else grp

        tot_pop = grp["pop_filled"].sum()
        dem_pop = grp.loc[grp["v2x_regime"] >= 2, "pop_filled"].sum()
        ed_only_pop = grp.loc[grp["v2x_regime"] == 2, "pop_filled"].sum()
        ld_pop = grp.loc[grp["v2x_regime"] == 3, "pop_filled"].sum()
        ex_ind_tot = g_ex_ind["pop_filled"].sum()
        ex_ind_dem = g_ex_ind.loc[g_ex_ind["v2x_regime"] >= 2, "pop_filled"].sum()

        trend_rows.append({
            "year": int(yr),
            "n_countries": int(grp["v2x_polyarchy"].notna().sum()),
            "edi_eq_mean": grp["v2x_polyarchy"].mean(),
            "edi_pop_all": weighted_mean(grp["v2x_polyarchy"], grp["pop_filled"]),
            "edi_pop_ex_india": weighted_mean(g_ex_ind["v2x_polyarchy"], g_ex_ind["pop_filled"]),
            "edi_pop_ex_india_usa": weighted_mean(g_ex_ind_us["v2x_polyarchy"], g_ex_ind_us["pop_filled"]),
            "edi_pop_ex_top4": weighted_mean(g_ex_top4["v2x_polyarchy"], g_ex_top4["pop_filled"]),
            "ldi_eq_mean": grp["v2x_libdem"].mean(),
            "ldi_pop_all": weighted_mean(grp["v2x_libdem"], grp["pop_filled"]),
            "ldi_pop_ex_india": weighted_mean(g_ex_ind["v2x_libdem"], g_ex_ind["pop_filled"]),
            "frefair_eq_all": grp["v2xel_frefair"].mean(),
            "frefair_eq_elecreg1": g_elec["v2xel_frefair"].mean(),
            "pop_pct_dem_all": 100.0 * dem_pop / tot_pop if tot_pop > 0 else np.nan,
            "pop_pct_ed_all": 100.0 * ed_only_pop / tot_pop if tot_pop > 0 else np.nan,
            "pop_pct_ld_all": 100.0 * ld_pop / tot_pop if tot_pop > 0 else np.nan,
            "pop_pct_dem_ex_india": 100.0 * ex_ind_dem / ex_ind_tot if ex_ind_tot > 0 else np.nan,
            "n_row_ld": int((grp["v2x_regime"] == 3).sum()),
            "n_row_dem": int((grp["v2x_regime"] >= 2).sum()),
            "n_ldi_gt_050": int((grp["v2x_libdem"] > 0.50).sum()),
            "n_edi_gt_050": int((grp["v2x_polyarchy"] > 0.50).sum()),
            "n_api_gt_050": int((grp["v2x_api"] > 0.50).sum()),
        })
    trends_df = pd.DataFrame(trend_rows)
    trends_df.to_csv(OUT_DIR / "copi_pop_weighted_trends.csv", index=False)

    hpd_rows = []
    Z95_SCALE = 1.959963984540054 / 0.994457883209753
    for var in ("v2x_libdem", "v2x_polyarchy", "v2xel_frefair"):
        for y0, y1 in ((2024, 2025), (2015, 2025), (2012, 2025), (2012, 2024)):
            d0 = df[df["year"] == y0][["country_id", var, f"{var}_codelow", f"{var}_codehigh", f"{var}_sd"]].rename(
                columns={var: "v0", f"{var}_codelow": "lo0", f"{var}_codehigh": "hi0", f"{var}_sd": "sd0"}
            )
            d1 = df[df["year"] == y1][["country_id", var, f"{var}_codelow", f"{var}_codehigh", f"{var}_sd"]].rename(
                columns={var: "v1", f"{var}_codelow": "lo1", f"{var}_codehigh": "hi1", f"{var}_sd": "sd1"}
            )
            m = d0.merge(d1, on="country_id").dropna()

            dec68 = (m["hi1"] < m["lo0"]).sum()
            inc68 = (m["lo1"] > m["hi0"]).sum()
            ns68 = len(m) - dec68 - inc68

            # Conservative non-overlapping 95% CIs (~99.4% two-sided under independence)
            lo0_95, hi0_95 = m["v0"] - 1.96 * m["sd0"], m["v0"] + 1.96 * m["sd0"]
            lo1_95, hi1_95 = m["v1"] - 1.96 * m["sd1"], m["v1"] + 1.96 * m["sd1"]
            dec95_sd = (hi1_95 < lo0_95).sum()
            inc95_sd = (lo1_95 > hi0_95).sum()
            ns95_sd = len(m) - dec95_sd - inc95_sd

            # Exact two-sided 95% difference test: |v1 - v0| > 1.96 * sqrt(sd0^2 + sd1^2)
            se_diff = np.sqrt(m["sd0"] ** 2 + m["sd1"] ** 2)
            dec95_diff = ((m["v1"] - m["v0"]) < -1.96 * se_diff).sum()
            inc95_diff = ((m["v1"] - m["v0"]) > 1.96 * se_diff).sum()
            ns95_diff = len(m) - dec95_diff - inc95_diff

            hw0 = (m["hi0"] - m["lo0"]) / 2.0
            hw1 = (m["hi1"] - m["lo1"]) / 2.0
            dec95_sc = ((m["v1"] + Z95_SCALE * hw1) < (m["v0"] - Z95_SCALE * hw0)).sum()
            inc95_sc = ((m["v1"] - Z95_SCALE * hw1) > (m["v0"] + Z95_SCALE * hw0)).sum()
            ns95_sc = len(m) - dec95_sc - inc95_sc

            hpd_rows.append({
                "indicator": var,
                "window": f"{y0}->{y1}",
                "n_countries": int(len(m)),
                "dec_68hpd": int(dec68),
                "inc_68hpd": int(inc68),
                "no_sig_change_68hpd": int(ns68),
                "dec_95_sd_nonoverlap": int(dec95_sd),
                "inc_95_sd_nonoverlap": int(inc95_sd),
                "no_sig_change_95_sd_nonoverlap": int(ns95_sd),
                "dec_95_sd": int(dec95_sd),
                "inc_95_sd": int(inc95_sd),
                "no_sig_change_95_sd": int(ns95_sd),
                "dec_95_diff": int(dec95_diff),
                "inc_95_diff": int(inc95_diff),
                "no_sig_change_95_diff": int(ns95_diff),
                "dec_95_scaled": int(dec95_sc),
                "inc_95_scaled": int(inc95_sc),
                "no_sig_change_95_scaled": int(ns95_sc),
            })
    hpd_df = pd.DataFrame(hpd_rows)
    hpd_df.to_csv(OUT_DIR / "copi_hpd_68_vs_95_audit.csv", index=False)

    d25 = df[df["year"] == 2025].copy()
    ld_min_ldi = float(d25[d25["v2x_regime"] == 3]["v2x_libdem"].min())
    ed_max_ldi = float(d25[d25["v2x_regime"] == 2]["v2x_libdem"].max())
    ed_min_edi = float(d25[d25["v2x_regime"] == 2]["v2x_polyarchy"].min())
    ea_max_edi = float(d25[d25["v2x_regime"] == 1]["v2x_polyarchy"].max())

    anom_ed_gt_ld = d25[(d25["v2x_regime"] == 2) & (d25["v2x_libdem"] > ld_min_ldi)][
        ["country_name", "v2x_regime", "v2x_libdem", "v2x_polyarchy"]
    ].assign(anomaly_type="ED_with_LDI_above_min_LD").sort_values("v2x_libdem", ascending=False)

    anom_ld_lt_ed = d25[(d25["v2x_regime"] == 3) & (d25["v2x_libdem"] < ed_max_ldi)][
        ["country_name", "v2x_regime", "v2x_libdem", "v2x_polyarchy"]
    ].assign(anomaly_type="LD_with_LDI_below_max_ED").sort_values("v2x_libdem", ascending=True)

    anom_ea_gt_ed = d25[(d25["v2x_regime"] == 1) & (d25["v2x_polyarchy"] > ed_min_edi)][
        ["country_name", "v2x_regime", "v2x_libdem", "v2x_polyarchy"]
    ].assign(anomaly_type="EA_with_EDI_above_min_ED").sort_values("v2x_polyarchy", ascending=False)

    anom_all = pd.concat([anom_ed_gt_ld, anom_ld_lt_ed, anom_ea_gt_ed], ignore_index=True)
    anom_all.to_csv(OUT_DIR / "copi_row_anomalies_2025.csv", index=False)

    t12 = trends_df[trends_df["year"] == 2012].iloc[0]
    t25 = trends_df[trends_df["year"] == 2025].iloc[0]
    t15 = trends_df[trends_df["year"] == 2015].iloc[0]

    comp = {
        "edi_eq_2012_to_2025": [round(t12["edi_eq_mean"], 4), round(t25["edi_eq_mean"], 4), round(t25["edi_eq_mean"] - t12["edi_eq_mean"], 4)],
        "edi_pop_all_2012_to_2025": [round(t12["edi_pop_all"], 4), round(t25["edi_pop_all"], 4), round(t25["edi_pop_all"] - t12["edi_pop_all"], 4)],
        "edi_pop_ex_india_2012_to_2025": [round(t12["edi_pop_ex_india"], 4), round(t25["edi_pop_ex_india"], 4), round(t25["edi_pop_ex_india"] - t12["edi_pop_ex_india"], 4)],
        "edi_pop_ex_top4_2012_to_2025": [round(t12["edi_pop_ex_top4"], 4), round(t25["edi_pop_ex_top4"], 4), round(t25["edi_pop_ex_top4"] - t12["edi_pop_ex_top4"], 4)],
        "pop_pct_dem_all_2012_to_2025": [round(t12["pop_pct_dem_all"], 2), round(t25["pop_pct_dem_all"], 2), round(t25["pop_pct_dem_all"] - t12["pop_pct_dem_all"], 2)],
        "pop_pct_dem_ex_india_2012_to_2025": [round(t12["pop_pct_dem_ex_india"], 2), round(t25["pop_pct_dem_ex_india"], 2), round(t25["pop_pct_dem_ex_india"] - t12["pop_pct_dem_ex_india"], 2)],
        "n_row_ld_2012_to_2025": [int(t12["n_row_ld"]), int(t25["n_row_ld"]), round(100.0 * (t25["n_row_ld"] - t12["n_row_ld"]) / t12["n_row_ld"], 1)],
        "n_ldi_gt_050_2012_to_2025": [int(t12["n_ldi_gt_050"]), int(t25["n_ldi_gt_050"]), round(100.0 * (t25["n_ldi_gt_050"] - t12["n_ldi_gt_050"]) / t12["n_ldi_gt_050"], 1)],
        "n_row_dem_2012_to_2025": [int(t12["n_row_dem"]), int(t25["n_row_dem"]), round(100.0 * (t25["n_row_dem"] - t12["n_row_dem"]) / t12["n_row_dem"], 1)],
        "n_api_gt_050_2012_to_2025": [int(t12["n_api_gt_050"]), int(t25["n_api_gt_050"]), round(100.0 * (t25["n_api_gt_050"] - t12["n_api_gt_050"]) / t12["n_api_gt_050"], 1)],
        "frefair_eq_elecreg1_2015_to_2025": [round(t15["frefair_eq_elecreg1"], 4), round(t25["frefair_eq_elecreg1"], 4), round(t25["frefair_eq_elecreg1"] - t15["frefair_eq_elecreg1"], 4)],
        "row_2025_ld_min_ldi": round(ld_min_ldi, 3),
        "row_2025_ed_max_ldi": round(ed_max_ldi, 3),
        "row_2025_n_ed_above_min_ld": int(len(anom_ed_gt_ld)),
        "row_2025_n_ld_below_max_ed": int(len(anom_ld_lt_ed)),
        "row_2025_n_ea_above_min_ed": int(len(anom_ea_gt_ed)),
    }
    (OUT_DIR / "copi_sensitivity_summary.json").write_text(json.dumps(comp, indent=2), encoding="utf-8")

    print("\n--- CO-PI SENSITIVITY SUMMARY (2012 -> 2025 & 2015 -> 2025) ---")
    print(json.dumps(comp, indent=2))
    print("\n--- 68% HPD VS 95% HPD SIGNIFICANCE AUDIT ---")
    print(hpd_df.to_string(index=False))
    print("\n--- 2025 RoW FACE-VALIDITY ANOMALIES (EDs > min LD on LDI) ---")
    print(anom_ed_gt_ld.head(12).to_string(index=False))
    print("\n--- 2025 RoW FACE-VALIDITY ANOMALIES (LDs < max ED on LDI) ---")
    print(anom_ld_lt_ed.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
