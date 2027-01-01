#!/usr/bin/env python3
"""
White Paper III - Phase 1A (Script 2)
Global Regimes of the World (RoW) Retroactive Rewriting Audit (v8-v16).
"""

import json
import re
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ROW_LABELS = {0: "CA", 1: "EA", 2: "ED", 3: "LD"}
ROW_AMB_LABELS = {
    0: "CA", 1: "CA+", 2: "EA-", 3: "EA", 4: "EA+",
    5: "ED-", 6: "ED", 7: "ED+", 8: "LD-", 9: "LD",
}


def detect_sep(csv_path: Path) -> str:
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        header = f.readline()
    return ";" if header.count(";") > header.count(",") else ","


def discover_major_v8_v16(archive_dir: Path) -> dict:
    best = {}
    for p in sorted(archive_dir.rglob("*.csv")):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" in low:
            continue
        m = re.search(r"v(\d+(?:\.\d+)?)", f"{p.parent.name}/{p.name}", flags=re.IGNORECASE)
        if not m:
            continue
        parts = m.group(1).split(".")
        major = int(parts[0])
        minor = int(parts[1]) if len(parts) > 1 else 0
        if major < 8 or major > 16:
            continue
        prio = 3 if ("full" in low and "other" in low) else (1 if "core" in low else 2)
        score = (prio, minor, p.stat().st_size)
        if major not in best or score > best[major]["score"]:
            best[major] = {
                "major": major,
                "vlabel": f"v{m.group(1)}",
                "path": p,
                "sep": detect_sep(p),
                "score": score,
            }
    return dict(sorted(best.items()))


def main():
    print("\n" + "=" * 78)
    print("WP3 PHASE 1A - SCRIPT 2: GLOBAL RoW RETROACTIVE FLIP AUDIT (v8-v16)")
    print("=" * 78)

    vfiles = discover_major_v8_v16(ARCHIVE_DIR)
    for maj, info in vfiles.items():
        print(f"  v{maj:2d} ({info['vlabel']:5s}) -> {info['path'].name}")

    frames = {}
    for maj, info in vfiles.items():
        hdr = pd.read_csv(info["path"], sep=info["sep"], nrows=0, low_memory=False).columns.tolist()
        want = ["country_id", "country_name", "year", "v2x_regime", "v2x_regime_amb", "v2x_polyarchy", "v2x_libdem"]
        use = [c for c in want if c in hdr]
        df = pd.read_csv(info["path"], sep=info["sep"], usecols=use, low_memory=False)
        df = df[(df["year"] >= 2000) & (df["year"] <= 2025)].copy()
        df["country_id"] = pd.to_numeric(df["country_id"], errors="coerce")
        df = df.dropna(subset=["country_id"])
        df["country_id"] = df["country_id"].astype(int)
        df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)
        frames[maj] = df

    v16 = frames[16]
    active_cids = set(v16[v16["year"] == 2025]["country_id"].unique())
    cname_map = v16.sort_values("year").groupby("country_id")["country_name"].last().to_dict()

    ind_rows = []
    for yr in range(2013, 2026):
        row = {"year": yr}
        for maj in range(8, 17):
            df = frames[maj]
            sub = df[(df["country_id"] == 39) & (df["year"] == yr)]
            if len(sub):
                r = sub["v2x_regime"].iloc[0] if "v2x_regime" in sub else np.nan
                ra = sub["v2x_regime_amb"].iloc[0] if "v2x_regime_amb" in sub else np.nan
                lbl = ROW_AMB_LABELS.get(int(ra), ROW_LABELS.get(int(r), "")) if pd.notna(ra) else (ROW_LABELS.get(int(r), "") if pd.notna(r) else "")
                row[f"v{maj}"] = lbl
                row[f"v{maj}_edi"] = round(float(sub["v2x_polyarchy"].iloc[0]), 3) if pd.notna(sub["v2x_polyarchy"].iloc[0]) else np.nan
            else:
                row[f"v{maj}"] = ""
                row[f"v{maj}_edi"] = np.nan
        ind_rows.append(row)
    ind_mat = pd.DataFrame(ind_rows)
    ind_mat.to_csv(OUT_DIR / "india_row_vintage_matrix.csv", index=False)

    india_first_ea = {}
    for maj in range(8, 17):
        df = frames[maj]
        sub = df[(df["country_id"] == 39) & (df["year"] >= 2014) & (df["v2x_regime"] <= 1)]
        india_first_ea[f"v{maj}"] = int(sub["year"].min()) if len(sub) else None

    common_cids = set.intersection(
        *(set(frames[m]["country_id"].dropna().astype(int).unique()) for m in range(8, 17))
    )
    maj_rows = []
    for yr in range(2000, 2026):
        s16 = v16[(v16["year"] == yr) & (v16["v2x_regime"].notna())]
        s16_bal = s16[s16["country_id"].isin(common_cids)]
        d16 = int((s16["v2x_regime"] >= 2).sum())
        a16 = int((s16["v2x_regime"] <= 1).sum())
        ld16 = int((s16["v2x_regime"] == 3).sum())

        contemp_v = yr - 2009
        d_c, a_c, ld_c, v_c = np.nan, np.nan, np.nan, ""
        if contemp_v in frames and "v2x_regime" in frames[contemp_v].columns:
            sc = frames[contemp_v]
            sc = sc[(sc["year"] == yr) & (sc["v2x_regime"].notna())]
            d_c = int((sc["v2x_regime"] >= 2).sum())
            a_c = int((sc["v2x_regime"] <= 1).sum())
            ld_c = int((sc["v2x_regime"] == 3).sum())
            v_c = f"v{contemp_v}"

        s10 = frames[10][(frames[10]["year"] == yr) & (frames[10]["v2x_regime"].notna())]
        s15 = frames[15][(frames[15]["year"] == yr) & (frames[15]["v2x_regime"].notna())]
        s15_bal = s15[s15["country_id"].isin(common_cids)]
        sc_bal = sc[sc["country_id"].isin(common_cids)] if (contemp_v in frames and "v2x_regime" in frames[contemp_v].columns) else pd.DataFrame()
        maj_rows.append({
            "year": yr,
            "contemp_v": v_c,
            "contemp_dem": d_c,
            "contemp_aut": a_c,
            "contemp_ld": ld_c,
            "contemp_aut_majority": bool(a_c > d_c) if pd.notna(a_c) else None,
            "v10_dem": int((s10["v2x_regime"] >= 2).sum()) if len(s10) else np.nan,
            "v10_aut": int((s10["v2x_regime"] <= 1).sum()) if len(s10) else np.nan,
            "v15_dem": int((s15["v2x_regime"] >= 2).sum()) if len(s15) else np.nan,
            "v15_aut": int((s15["v2x_regime"] <= 1).sum()) if len(s15) else np.nan,
            "v16_dem": d16,
            "v16_aut": a16,
            "v16_ld": ld16,
            "v16_aut_majority": bool(a16 > d16),
            "n_balanced_cids": int(len(common_cids)),
            "bal_contemp_dem": int((sc_bal["v2x_regime"] >= 2).sum()) if len(sc_bal) else np.nan,
            "bal_contemp_aut": int((sc_bal["v2x_regime"] <= 1).sum()) if len(sc_bal) else np.nan,
            "bal_v15_dem": int((s15_bal["v2x_regime"] >= 2).sum()) if len(s15_bal) else np.nan,
            "bal_v15_aut": int((s15_bal["v2x_regime"] <= 1).sum()) if len(s15_bal) else np.nan,
            "bal_v16_dem": int((s16_bal["v2x_regime"] >= 2).sum()),
            "bal_v16_aut": int((s16_bal["v2x_regime"] <= 1).sum()),
        })
    maj_df = pd.DataFrame(maj_rows)
    maj_df.to_csv(OUT_DIR / "global_row_majority_history.csv", index=False)

    earliest_row = {}
    for maj in range(8, 16):
        df = frames[maj]
        if "v2x_regime" not in df.columns:
            continue
        sub = df[(df["year"] >= 2000) & (df["year"] <= 2023) & (df["country_id"].isin(active_cids))][
            ["country_id", "year", "v2x_regime"]
        ].dropna()
        for cid, yr, reg in sub.itertuples(index=False):
            key = (int(cid), int(yr))
            if key not in earliest_row:
                earliest_row[key] = (maj, int(reg))

    v16_sub = v16[(v16["year"] >= 2000) & (v16["year"] <= 2023) & (v16["country_id"].isin(active_cids))][
        ["country_id", "year", "v2x_regime"]
    ].dropna()

    flip_events = []
    for cid, yr, reg16 in v16_sub.itertuples(index=False):
        key = (int(cid), int(yr))
        if key not in earliest_row:
            continue
        v0, reg0 = earliest_row[key]
        reg16 = int(reg16)
        if reg0 != reg16:
            bin_flip = (reg0 >= 2) != (reg16 >= 2)
            direction = "downgrade" if reg16 < reg0 else "upgrade"
            flip_events.append({
                "country_id": int(cid),
                "country_name": cname_map.get(int(cid), str(cid)),
                "year": int(yr),
                "earliest_v": f"v{v0}",
                "earliest_row": ROW_LABELS.get(reg0, str(reg0)),
                "v16_row": ROW_LABELS.get(reg16, str(reg16)),
                "delta_tier": reg16 - reg0,
                "direction": direction,
                "binary_dem_aut_flip": bin_flip,
            })
    flips_df = pd.DataFrame(flip_events)
    flips_df.to_csv(OUT_DIR / "global_row_flip_events.csv", index=False)

    by_c = flips_df.groupby(["country_id", "country_name"], as_index=False).agg(
        total_tier_flips=("year", "count"),
        downgrades=("direction", lambda s: int((s == "downgrade").sum())),
        upgrades=("direction", lambda s: int((s == "upgrade").sum())),
        binary_dem_aut_flips=("binary_dem_aut_flip", "sum"),
    )
    bin_down = flips_df[(flips_df["binary_dem_aut_flip"]) & (flips_df["direction"] == "downgrade")].groupby("country_id").size()
    bin_up = flips_df[(flips_df["binary_dem_aut_flip"]) & (flips_df["direction"] == "upgrade")].groupby("country_id").size()
    by_c["binary_dem_to_aut"] = by_c["country_id"].map(bin_down).fillna(0).astype(int)
    by_c["binary_aut_to_dem"] = by_c["country_id"].map(bin_up).fillna(0).astype(int)
    by_c = by_c.sort_values(["binary_dem_aut_flips", "total_tier_flips"], ascending=False)
    by_c.to_csv(OUT_DIR / "global_row_flips_by_country.csv", index=False)

    total_cy_checked = sum(1 for cid, yr, _ in v16_sub.itertuples(index=False) if (int(cid), int(yr)) in earliest_row)
    summary = {
        "india_first_post2013_ea_year_by_vintage": india_first_ea,
        "total_country_years_checked_2000_2023": int(total_cy_checked),
        "total_tier_flips": int(len(flips_df)),
        "pct_cy_tier_flipped": round(100.0 * len(flips_df) / total_cy_checked, 2),
        "tier_downgrades": int((flips_df["direction"] == "downgrade").sum()),
        "tier_upgrades": int((flips_df["direction"] == "upgrade").sum()),
        "binary_dem_aut_flips_total": int(flips_df["binary_dem_aut_flip"].sum()),
        "binary_dem_to_aut_flips": int(((flips_df["binary_dem_aut_flip"]) & (flips_df["direction"] == "downgrade")).sum()),
        "binary_aut_to_dem_flips": int(((flips_df["binary_dem_aut_flip"]) & (flips_df["direction"] == "upgrade")).sum()),
        "unique_countries_with_any_flip": int(flips_df["country_id"].nunique()),
        "unique_countries_with_binary_flip": int(flips_df[flips_df["binary_dem_aut_flip"]]["country_id"].nunique()),
        "n_balanced_panel_countries_v8_v16": int(len(common_cids)),
        "flips_2024_v15_to_v16_n": int(
            frames[15][frames[15]["year"] == 2024][["country_id", "v2x_regime"]]
            .merge(v16[v16["year"] == 2024][["country_id", "v2x_regime"]], on="country_id", suffixes=("_15", "_16"))
            .dropna()
            .pipe(lambda m: (m["v2x_regime_15"] != m["v2x_regime_16"]).sum())
        ),
    }
    (OUT_DIR / "global_row_flips_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n--- INDIA RoW VINTAGE MATRIX (2014-2025, v8-v16) ---")
    cols_show = ["year"] + [f"v{m}" for m in range(8, 17)]
    print(ind_mat[ind_mat["year"] >= 2014][cols_show].to_string(index=False))
    print("India first post-2013 EA year by release:", india_first_ea)

    print("\n--- GLOBAL AUTOCRACY MAJORITY HISTORY (2017-2025, Contemporaneous vs v15 vs v16) ---")
    print(maj_df[maj_df["year"] >= 2017][
        ["year", "contemp_v", "contemp_dem", "contemp_aut", "v10_dem", "v10_aut", "v15_dem", "v15_aut", "v16_dem", "v16_aut"]
    ].to_string(index=False))

    print("\n--- GLOBAL RETROACTIVE RoW FLIPS SUMMARY (2000-2023, earliest v8-v15 vs v16) ---")
    print(json.dumps(summary, indent=2))
    print("\nTop 12 Countries by Binary Democracy<->Autocracy Retroactive Flips:")
    print(by_c.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
