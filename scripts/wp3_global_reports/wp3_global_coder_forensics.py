#!/usr/bin/env python3
"""
White Paper III - Phase 1B
Global Coder-Level Forensics across V-Dem v16 (all 179 polities) and v9-v16 (G20 / Benchmark Panel):
  1) Complete 179-country Bridge-Coder Network Isolation (v16, active 2024-2025 coders)
  2) Global Kish Effective Sample Size (N_eff) & Local-vs-Bridge *_beta Audit (v16, 5 core indicators)
  3) Longitudinal Confidence-Polarization Audit across v9-v16 (deduplicated) for 10 Focal Polities
"""

import json
import re
from collections import defaultdict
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

FOCUS_VARS_V16 = [
    ("v2juhcind", 2025),
    ("v2cltrnslw", 2025),
    ("v2mecenefm", 2025),
    ("v2elembaut", 2025),
    ("v2elfrfair", 2024),
]

G20_AND_POP_CODES = {
    "IND", "CHN", "USA", "IDN", "PAK", "NGA", "BRA", "BGD", "RUS", "MEX",
    "ETH", "JPN", "PHL", "EGY", "VNM", "COD", "TUR", "DEU", "FRA", "GBR",
    "ITA", "CAN", "AUS", "KOR", "ZAF", "ARG", "SAU", "SWE", "HUN", "POL",
}

LONGITUDINAL_FOCAL_CODES = {
    "IND", "USA", "BRA", "IDN", "MEX", "DEU", "SWE", "GBR", "TUR", "HUN"
}

LONGITUDINAL_VARS = ["v2csprtcpt", "v2juhcind", "v2mecenefm", "v2psoppaut"]


def detect_sep(csv_path: Path) -> str:
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        header = f.readline()
    return ";" if header.count(";") > header.count(",") else ","


def find_v16_cy() -> Path:
    for p in ARCHIVE_DIR.rglob("*v16*.csv"):
        if p.name.startswith("._") or "coder" in p.name.lower():
            continue
        if "full" in p.name.lower():
            return p
    raise FileNotFoundError("V-Dem-CY-Full+Others-v16.csv not found")


def discover_coder_files(archive_dir: Path) -> dict:
    """Return canonical coder-level CSV per version label (deduplicating v11.1)."""
    found = {}
    for p in sorted(archive_dir.rglob("*.csv")):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" not in low:
            continue
        m = re.search(r"v(\d+(?:\.\d+)?)", f"{p.parent.name}/{p.name}", flags=re.IGNORECASE)
        if not m:
            continue
        ver = m.group(1)
        if ver == "11.1":
            continue  # exact duplicate of v11 verified in WP II
        parts = ver.split(".")
        vt = (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
        if vt not in found or p.stat().st_size > found[vt]["size"]:
            found[vt] = {
                "vtuple": vt,
                "vlabel": f"v{ver}",
                "path": p,
                "sep": detect_sep(p),
                "size": p.stat().st_size,
            }
    return dict(sorted(found.items()))


def load_v16_meta(v16_cy: Path) -> pd.DataFrame:
    hdr = pd.read_csv(v16_cy, nrows=0, low_memory=False).columns.tolist()
    pop_col = "e_wb_pop" if "e_wb_pop" in hdr else "e_pop"
    use = [c for c in ["country_id", "country_name", "country_text_id", "year", "e_regionpol_6C", pop_col, "v2x_polyarchy", "v2x_regime"] if c in hdr]
    df = pd.read_csv(v16_cy, usecols=use, low_memory=False)
    df = df[df["year"] >= 2020].sort_values(["country_id", "year"])
    active_cids = set(df[df["year"] == 2025]["country_id"].dropna().astype(int).unique())
    rows = []
    for cid, grp in df[df["country_id"].isin(active_cids)].groupby("country_id"):
        reg = grp["e_regionpol_6C"].dropna().iloc[-1] if grp["e_regionpol_6C"].notna().any() else np.nan
        pop = grp[pop_col].dropna().iloc[-1] if grp[pop_col].notna().any() else np.nan
        g25 = grp[grp["year"] == 2025]
        rows.append({
            "country_id": int(cid),
            "country_name": grp["country_name"].dropna().iloc[-1],
            "country_text_id": grp["country_text_id"].dropna().iloc[-1],
            "region_code": int(reg) if pd.notna(reg) else -1,
            "region_name": REGION_MAP.get(int(reg), "Other/Unknown") if pd.notna(reg) else "Other/Unknown",
            "latest_pop": float(pop) if pd.notna(pop) else np.nan,
            "v16_edi_2025": float(g25["v2x_polyarchy"].iloc[0]) if len(g25) and pd.notna(g25["v2x_polyarchy"].iloc[0]) else np.nan,
        })
    return pd.DataFrame(rows)


def kish_neff(weights: np.ndarray) -> float:
    w = weights[np.isfinite(weights) & (weights > 0)]
    if len(w) == 0:
        return float("nan")
    s1 = float(np.sum(w))
    s2 = float(np.sum(w * w))
    return (s1 * s1) / s2 if s2 > 0 else float("nan")


def run_v16_global_coder_audit(v16_coder_info: dict, meta_df: pd.DataFrame):
    print("\n" + "=" * 78)
    print("PART 1 & 2: GLOBAL v16 BRIDGE ISOLATION, KISH N_eff & *_beta AUDIT (ALL 179 POLITIES)")
    print("=" * 78)

    p = v16_coder_info["path"]
    sep = v16_coder_info["sep"]
    hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()

    focus_cols = []
    beta_cols = []
    for var, _ in FOCUS_VARS_V16:
        if var in hdr:
            focus_cols.append(var)
        if f"{var}_beta" in hdr:
            beta_cols.append(f"{var}_beta")
    print(f"v16 coder file: {p.name} ({v16_coder_info['size']/1e6:.1f} MB)")
    print(f"Found focus vars: {focus_cols} | beta vars: {beta_cols}")

    date_col = "historical_date" if "historical_date" in hdr else "year"
    usecols = [c for c in ["coder_id", "country_id", date_col] + focus_cols + beta_cols if c in hdr]

    active_cids = set(meta_df["country_id"].tolist())
    cid_to_region = dict(zip(meta_df["country_id"], meta_df["region_code"]))

    # Trackers across entire v16 file:
    # 1) Active 2024-2025 coder-country links (to identify active bridge footprint)
    # 2) All-time coder-country links for any coder active in 2024-2025 (matching WP I bridge definition)
    coder_all_countries = defaultdict(set)
    country_active_coders = defaultdict(set)  # cid -> set(coder_id active in 2024-2025)

    # 3) Per (var, cid, coder_id) keep latest rating & beta in target year (2025 or 2024 for v2elfrfair)
    var_target_year = dict(FOCUS_VARS_V16)
    cell_data = defaultdict(dict)  # (var, cid) -> {coder_id: (val, beta)}

    total_rows = 0
    for chunk in pd.read_csv(p, sep=sep, usecols=usecols, chunksize=200_000, low_memory=False):
        total_rows += len(chunk)
        chunk["country_id"] = pd.to_numeric(chunk["country_id"], errors="coerce")
        chunk["coder_id"] = pd.to_numeric(chunk["coder_id"], errors="coerce")
        chunk = chunk.dropna(subset=["country_id", "coder_id"])
        chunk["country_id"] = chunk["country_id"].astype(int)
        chunk["coder_id"] = chunk["coder_id"].astype(int)

        if date_col == "historical_date":
            chunk["yr"] = pd.to_numeric(chunk[date_col].astype(str).str.slice(0, 4), errors="coerce")
        else:
            chunk["yr"] = pd.to_numeric(chunk[date_col], errors="coerce")
        chunk = chunk.dropna(subset=["yr"])
        chunk["yr"] = chunk["yr"].astype(int)

        # All-time country footprint per coder
        pairs_all = chunk[["coder_id", "country_id"]].drop_duplicates()
        for coder, cid in pairs_all.itertuples(index=False):
            coder_all_countries[int(coder)].add(int(cid))

        # Active 2024-2025 coders per country
        c_act = chunk[(chunk["yr"].isin([2024, 2025])) & (chunk["country_id"].isin(active_cids))]
        if len(c_act):
            for cid, coder in c_act[["country_id", "coder_id"]].drop_duplicates().itertuples(index=False):
                country_active_coders[int(cid)].add(int(coder))

            # Collect focus indicator values & betas for target year
            for var, tyr in FOCUS_VARS_V16:
                if var not in c_act.columns:
                    continue
                bcol = f"{var}_beta"
                sub = c_act[(c_act["yr"] == tyr) & (c_act[var].notna())]
                if not len(sub):
                    continue
                # Deduplicate multiple dates within same year per (cid, coder) taking last non-null
                cols_take = ["country_id", "coder_id", var] + ([bcol] if bcol in sub.columns else [])
                sub_d = sub.sort_values(date_col)[cols_take].drop_duplicates(subset=["country_id", "coder_id"], keep="last")
                if bcol in sub_d.columns:
                    for cid, coder, val, bval in sub_d.itertuples(index=False):
                        cell_data[(var, int(cid))][int(coder)] = (float(val), float(bval) if pd.notna(bval) else np.nan)
                else:
                    for cid, coder, val in sub_d.itertuples(index=False):
                        cell_data[(var, int(cid))][int(coder)] = (float(val), np.nan)

    print(f"Streamed {total_rows:,} rows from v16 coder dataset.")

    # --- PART 1: BRIDGE ISOLATION PER COUNTRY ---
    bridge_rows = []
    for row in meta_df.itertuples(index=False):
        cid = row.country_id
        my_reg = row.region_code
        coders = country_active_coders.get(cid, set())
        n_act = len(coders)
        n_local_only = 0
        n_bridge_any = 0
        n_bridge_same_reg_only = 0
        n_bridge_cross_reg = 0
        n_bridge_west = 0  # bridges to Western Europe & North America (region 5)

        for coder in coders:
            other_cids = coder_all_countries[coder] - {cid}
            if not other_cids:
                n_local_only += 1
            else:
                n_bridge_any += 1
                other_regs = {cid_to_region.get(oc, -1) for oc in other_cids}
                other_regs.discard(-1)
                if any(r != my_reg for r in other_regs):
                    n_bridge_cross_reg += 1
                else:
                    n_bridge_same_reg_only += 1
                if 5 in other_regs and my_reg != 5:
                    n_bridge_west += 1

        bridge_rows.append({
            "country_id": cid,
            "country_name": row.country_name,
            "country_text_id": row.country_text_id,
            "region_name": row.region_name,
            "latest_pop": row.latest_pop,
            "v16_edi_2025": row.v16_edi_2025,
            "n_active_coders_24_25": n_act,
            "n_local_only": n_local_only,
            "n_bridge_any": n_bridge_any,
            "n_bridge_same_reg_only": n_bridge_same_reg_only,
            "n_bridge_cross_reg": n_bridge_cross_reg,
            "n_bridge_to_west": n_bridge_west,
            "pct_bridge_any": 100.0 * n_bridge_any / n_act if n_act else np.nan,
            "pct_bridge_cross_reg": 100.0 * n_bridge_cross_reg / n_act if n_act else np.nan,
            "zero_cross_reg_bridges": (n_bridge_cross_reg == 0) if n_act else True,
        })
    bridge_df = pd.DataFrame(bridge_rows)
    bridge_df.to_csv(OUT_DIR / "global_v16_bridge_isolation_by_country.csv", index=False)

    bridge_reg = bridge_df.groupby("region_name", as_index=False).agg(
        n_countries=("country_id", "count"),
        mean_active_coders=("n_active_coders_24_25", "mean"),
        mean_pct_bridge_any=("pct_bridge_any", "mean"),
        mean_pct_bridge_cross_reg=("pct_bridge_cross_reg", "mean"),
        n_zero_cross_reg=("zero_cross_reg_bridges", "sum"),
        pct_zero_cross_reg=("zero_cross_reg_bridges", lambda s: 100.0 * s.mean()),
    ).sort_values("mean_pct_bridge_cross_reg")
    bridge_reg.to_csv(OUT_DIR / "global_v16_bridge_isolation_by_region.csv", index=False)

    # --- PART 2: KISH N_eff & INVERTED BETA WEIGHTS GLOBALLY ---
    kish_rows = []
    for var, tyr in FOCUS_VARS_V16:
        for row in meta_df.itertuples(index=False):
            cid = row.country_id
            cmap = cell_data.get((var, cid), {})
            if not cmap:
                continue
            vals = np.array([v[0] for v in cmap.values()], dtype=float)
            betas = np.array([v[1] for v in cmap.values()], dtype=float)
            valid_b = betas[np.isfinite(betas) & (betas > 0)]
            nr = len(cmap)
            neff = kish_neff(valid_b)
            valid_b2 = valid_b ** 2
            neff_b2 = kish_neff(valid_b2)
            max_min = float(np.max(valid_b) / np.min(valid_b)) if len(valid_b) >= 2 else np.nan
            s_b = float(np.sum(valid_b)) if len(valid_b) else np.nan
            s_b2 = float(np.sum(valid_b2)) if len(valid_b2) else np.nan
            top2_share = float(np.sum(np.sort(valid_b)[-2:]) / s_b * 100.0) if (len(valid_b) >= 2 and s_b > 0) else np.nan
            top2_share_b2 = float(np.sum(np.sort(valid_b2)[-2:]) / s_b2 * 100.0) if (len(valid_b2) >= 2 and s_b2 > 0) else np.nan

            # Split Local-only vs Bridge betas
            loc_b = [v[1] for coder, v in cmap.items() if len(coder_all_countries[coder] - {cid}) == 0 and np.isfinite(v[1])]
            brg_b = [v[1] for coder, v in cmap.items() if len(coder_all_countries[coder] - {cid}) > 0 and np.isfinite(v[1])]
            loc_mean_b = float(np.mean(loc_b)) if loc_b else np.nan
            brg_mean_b = float(np.mean(brg_b)) if brg_b else np.nan
            loc_gt_brg = bool(loc_mean_b > brg_mean_b) if (np.isfinite(loc_mean_b) and np.isfinite(brg_mean_b)) else None

            kish_rows.append({
                "indicator": var,
                "target_year": tyr,
                "country_id": cid,
                "country_name": row.country_name,
                "country_text_id": row.country_text_id,
                "region_name": row.region_name,
                "nominal_nr": nr,
                "kish_neff": neff,
                "kish_neff_beta2": neff_b2,
                "neff_ratio": neff / nr if (nr > 0 and np.isfinite(neff)) else np.nan,
                "top2_wt_pct_beta2": top2_share_b2,
                "total_neff_beta2_le3": bool(np.isfinite(neff_b2) and neff_b2 <= 3.0),
                "total_neff_beta2_lt5": bool(np.isfinite(neff_b2) and neff_b2 < 5.0),
                "silent_breach_nr_ge5_neff_le3": bool(nr >= 5 and np.isfinite(neff) and neff <= 3.0),
                "total_neff_le3": bool(np.isfinite(neff) and neff <= 3.0),
                "total_neff_lt5": bool(np.isfinite(neff) and neff < 5.0),
                "max_min_beta_ratio": max_min,
                "top2_wt_pct": top2_share,
                "raw_sd": float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0,
                "local_mean_beta": loc_mean_b,
                "bridge_mean_beta": brg_mean_b,
                "local_gt_bridge_beta": loc_gt_brg,
            })
    kish_df = pd.DataFrame(kish_rows)
    kish_df.to_csv(OUT_DIR / "global_v16_kish_neff_all_countries.csv", index=False)

    kish_ind = kish_df.groupby("indicator", as_index=False).agg(
        n_countries=("country_id", "count"),
        median_nominal_nr=("nominal_nr", "median"),
        median_kish_neff=("kish_neff", "median"),
        median_kish_neff_beta2=("kish_neff_beta2", "median"),
        pct_nominal_lt5=("nominal_nr", lambda s: 100.0 * (s < 5).mean()),
        pct_nominal_le3=("nominal_nr", lambda s: 100.0 * (s <= 3).mean()),
        pct_neff_lt5=("total_neff_lt5", lambda s: 100.0 * s.mean()),
        pct_neff_le3=("total_neff_le3", lambda s: 100.0 * s.mean()),
        pct_neff_beta2_lt5=("total_neff_beta2_lt5", lambda s: 100.0 * s.mean()),
        pct_neff_beta2_le3=("total_neff_beta2_le3", lambda s: 100.0 * s.mean()),
        n_silent_breach_nr_ge5_neff_le3=("silent_breach_nr_ge5_neff_le3", "sum"),
        pct_local_gt_bridge_beta=("local_gt_bridge_beta", lambda s: 100.0 * s.dropna().mean() if len(s.dropna()) else np.nan),
    )
    kish_ind.to_csv(OUT_DIR / "global_v16_kish_neff_by_indicator.csv", index=False)

    # G20 + Top-15 Populous Spotlight Table
    g20_bridge = bridge_df[bridge_df["country_text_id"].isin(G20_AND_POP_CODES)].copy()
    # Add High Court (v2juhcind) and Media Censorship (v2mecenefm) Kish N_eff for each G20/Top15 polity
    for var, pfx in (("v2juhcind", "hc"), ("v2mecenefm", "med")):
        sub = kish_df[kish_df["indicator"] == var][["country_id", "nominal_nr", "kish_neff", "top2_wt_pct"]].rename(
            columns={"nominal_nr": f"{pfx}_nr", "kish_neff": f"{pfx}_neff", "top2_wt_pct": f"{pfx}_top2_pct"}
        )
        g20_bridge = g20_bridge.merge(sub, on="country_id", how="left")
    g20_bridge = g20_bridge.sort_values(["pct_bridge_cross_reg", "hc_neff"])
    g20_bridge.to_csv(OUT_DIR / "g20_top15_v16_coder_spotlight.csv", index=False)

    print("\n--- PART 1: BRIDGE-CODER ISOLATION BY REGION (v16, ALL 179 COUNTRIES) ---")
    print(bridge_reg.to_string(index=False))
    print(f"Global countries with ZERO cross-regional active bridge coders: {int(bridge_df['zero_cross_reg_bridges'].sum())}/{len(bridge_df)} ({100.0*bridge_df['zero_cross_reg_bridges'].mean():.1f}%)")

    print("\n--- PART 2: GLOBAL KISH N_eff COLLAPSE BY INDICATOR (v16) ---")
    print(kish_ind.to_string(index=False))

    print("\n--- G20 & TOP-15 POPULOUS CODER SPOTLIGHT (Sorted by Cross-Region Bridge %) ---")
    show_c = ["country_name", "region_name", "n_active_coders_24_25", "n_bridge_any", "n_bridge_cross_reg", "pct_bridge_cross_reg", "hc_nr", "hc_neff", "med_nr", "med_neff"]
    print(g20_bridge[show_c].to_string(index=False))


def run_longitudinal_conf_polarization(coder_files: dict, meta_df: pd.DataFrame):
    print("\n" + "=" * 78)
    print("PART 3: LONGITUDINAL CONFIDENCE-POLARIZATION AUDIT (v9-v16, 10 FOCAL POLITIES)")
    print("=" * 78)

    focal_meta = meta_df[meta_df["country_text_id"].isin(LONGITUDINAL_FOCAL_CODES)].copy()
    focal_cids = set(focal_meta["country_id"].tolist())
    cid_to_code = dict(zip(focal_meta["country_id"], focal_meta["country_text_id"]))
    cid_to_name = dict(zip(focal_meta["country_id"], focal_meta["country_name"]))

    summary_rows = []
    for vt, info in coder_files.items():
        p = info["path"]
        sep = info["sep"]
        vlabel = info["vlabel"]
        hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()
        date_col = "historical_date" if "historical_date" in hdr else "year"
        vars_present = [v for v in LONGITUDINAL_VARS if v in hdr]
        confs_present = [f"{v}_conf" for v in LONGITUDINAL_VARS if f"{v}_conf" in hdr]
        usecols = [c for c in ["coder_id", "country_id", date_col] + vars_present + confs_present if c in hdr]

        # Collect 2015-latest rows for focal countries
        pieces = []
        for chunk in pd.read_csv(p, sep=sep, usecols=usecols, chunksize=250_000, low_memory=False):
            chunk["country_id"] = pd.to_numeric(chunk["country_id"], errors="coerce")
            sub = chunk[chunk["country_id"].isin(focal_cids)].copy()
            if not len(sub):
                continue
            if date_col == "historical_date":
                sub["yr"] = pd.to_numeric(sub[date_col].astype(str).str.slice(0, 4), errors="coerce")
            else:
                sub["yr"] = pd.to_numeric(sub[date_col], errors="coerce")
            sub = sub[sub["yr"] >= 2015]
            if len(sub):
                pieces.append(sub)

        if not pieces:
            continue
        df = pd.concat(pieces, ignore_index=True)
        df["country_id"] = df["country_id"].astype(int)
        df["yr"] = df["yr"].astype(int)
        max_yr = int(df["yr"].max())

        for cid in sorted(focal_cids):
            g = df[df["country_id"] == cid]
            if not len(g):
                continue
            # Unique coders in modern 2015-max_yr window
            n_coders = int(g["coder_id"].nunique())
            # Mean *_conf across 4 focus vars (normalized to 0-1 if stored 0-100)
            conf_vals = []
            for cc in confs_present:
                s = pd.to_numeric(g[cc], errors="coerce").dropna()
                if len(s):
                    conf_vals.append(s.values)
            if conf_vals:
                all_c = np.concatenate(conf_vals)
                if np.nanmedian(all_c) > 1.5:
                    all_c = all_c / 100.0
                conf_mean = float(np.nanmean(all_c))
            else:
                conf_mean = np.nan

            # Mean inter-coder SD across the 4 focus vars in the terminal year of this release
            g_term = g[g["yr"] == max_yr]
            sds = []
            for v in vars_present:
                sv = g_term[["coder_id", v]].dropna().drop_duplicates(subset=["coder_id"], keep="last")[v]
                sv = pd.to_numeric(sv, errors="coerce").dropna()
                if len(sv) >= 2:
                    sds.append(float(sv.std(ddof=1)))
            term_sd_mean = float(np.mean(sds)) if sds else np.nan

            summary_rows.append({
                "version": vlabel,
                "terminal_year": max_yr,
                "country_id": cid,
                "country_text_id": cid_to_code[cid],
                "country_name": cid_to_name[cid],
                "unique_coders_2015plus": n_coders,
                "conf_mean_2015plus": round(conf_mean, 4) if np.isfinite(conf_mean) else np.nan,
                "terminal_yr_mean_intercoder_sd": round(term_sd_mean, 4) if np.isfinite(term_sd_mean) else np.nan,
            })
        print(f"  Processed {vlabel:4s} (terminal_year={max_yr}) across {len(focal_cids)} focal polities.")

    long_df = pd.DataFrame(summary_rows)
    long_df.to_csv(OUT_DIR / "focal10_v9_v16_conf_polarization.csv", index=False)

    # Compact v9 vs v16 delta table
    p_v9 = long_df[long_df["version"] == "v9"].set_index("country_text_id")
    p_v16 = long_df[long_df["version"] == "v16"].set_index("country_text_id")
    comp_rows = []
    for code in sorted(LONGITUDINAL_FOCAL_CODES):
        if code in p_v9.index and code in p_v16.index:
            r9, r16 = p_v9.loc[code], p_v16.loc[code]
            comp_rows.append({
                "country_name": r16["country_name"],
                "coders_v9": int(r9["unique_coders_2015plus"]),
                "coders_v16": int(r16["unique_coders_2015plus"]),
                "conf_v9": r9["conf_mean_2015plus"],
                "conf_v16": r16["conf_mean_2015plus"],
                "d_conf": round(r16["conf_mean_2015plus"] - r9["conf_mean_2015plus"], 4),
                "sd_v9": r9["terminal_yr_mean_intercoder_sd"],
                "sd_v16": r16["terminal_yr_mean_intercoder_sd"],
                "d_sd": round(r16["terminal_yr_mean_intercoder_sd"] - r9["terminal_yr_mean_intercoder_sd"], 4),
            })
    comp_df = pd.DataFrame(comp_rows).sort_values("sd_v16", ascending=False)
    comp_df.to_csv(OUT_DIR / "focal10_v9_vs_v16_conf_sd_delta.csv", index=False)

    print("\n--- PART 3: 10-COUNTRY CONFIDENCE VS POLARIZATION SHIFT (v9 [2018] -> v16 [2025]) ---")
    print(comp_df.to_string(index=False))


def main():
    v16_cy = find_v16_cy()
    meta_df = load_v16_meta(v16_cy)
    coder_files = discover_coder_files(ARCHIVE_DIR)
    print(f"Discovered {len(coder_files)} deduplicated Coder-Level releases: {[v['vlabel'] for v in coder_files.values()]}")

    if (16, 0) not in coder_files:
        raise FileNotFoundError("Coder-Level-Dataset-v16.csv not found!")

    run_v16_global_coder_audit(coder_files[(16, 0)], meta_df)
    print('[INFO] Skipping legacy Part 3; run scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py')


if __name__ == "__main__":
    main()
