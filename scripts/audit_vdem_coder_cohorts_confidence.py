import glob
import zipfile
import pandas as pd
import numpy as np
from scipy import stats

CANDIDATES = glob.glob("*Coder*v16*.csv") + glob.glob("*coder*v16*.csv")
ZIP_CANDIDATES = glob.glob("*Coder*v16*.zip") + glob.glob("*coder*v16*.zip")

TARGET_INDICATORS = [
    "v2elfrfair", "v2elembaut", "v2elrgstry", "v2elintim", "v2elpeace",
    "v2mecenefm", "v2meharjrn", "v2meslfcen", "v2mebias", "v2mecrit", "v2merange",
    "v2csreprss", "v2cseeorgs", "v2psbars", "v2psoppaut",
    "v2cltrnslw", "v2clrspct", "v2juhcind", "v2juncind", "v2exrescon"
]

FOCUS_INDICATORS = ["v2elfrfair", "v2elembaut", "v2mecenefm", "v2cltrnslw", "v2juhcind"]


def open_coder_stream():
    if CANDIDATES:
        return open(CANDIDATES[0], "rb"), None, CANDIDATES[0]
    if ZIP_CANDIDATES:
        z = zipfile.ZipFile(ZIP_CANDIDATES[0])
        csv_members = [m for m in z.namelist() if m.lower().endswith(".csv")]
        if not csv_members:
            raise FileNotFoundError(f"No CSV found inside {ZIP_CANDIDATES[0]}")
        return z.open(csv_members[0]), z, f"{ZIP_CANDIDATES[0]}::{csv_members[0]}"
    raise FileNotFoundError("Place Coder-Level-Dataset-v16.csv (or its ZIP) in this folder.")


def extract_year(series):
    return pd.to_numeric(series.astype(str).str[:4], errors="coerce")


# ------------------------------------------------------------------------------
# STEP 1: Inspect header & detect exact suffix structure (e.g., confidence cols)
# ------------------------------------------------------------------------------
stream, zhandle, src_name = open_coder_stream()
header = pd.read_csv(stream, nrows=0).columns.tolist()
stream.close()
if zhandle:
    zhandle.close()

print(f"Source: {src_name} ({len(header)} columns)")
id_cols = [c for c in ["country_id", "country_text_id", "country_name", "historical_date", "year", "coder_id"] if c in header]

# Show exact matching suffixes for a sample indicator so we verify column names
sample_matches = [c for c in header if c == "v2elfrfair" or c.startswith("v2elfrfair_")]
print(f"Sample indicator columns (v2elfrfair): {sample_matches}")

var_cols = []
conf_map = {}
for t in TARGET_INDICATORS:
    matches = [c for c in header if c == t or c.startswith(f"{t}_")]
    var_cols.extend(matches)
    # Detect confidence column (typically *_conf, *_confidence, or *_c)
    conf_candidates = [c for c in matches if c != t and (c.lower().endswith("_conf") or c.lower().endswith("_confidence"))]
    if conf_candidates:
        conf_map[t] = conf_candidates[0]

print(f"Confidence columns mapped: {len(conf_map)} / {len(TARGET_INDICATORS)} (e.g., {list(conf_map.items())[:3]})")
usecols_india = sorted(list(set(id_cols + var_cols)))

# ------------------------------------------------------------------------------
# STEP 2: Pass 1 — Extract FULL India history (all years) to classify coder cohorts
# ------------------------------------------------------------------------------
print("\nPass 1: Streaming full India history (1900–2025)...")
stream, zhandle, _ = open_coder_stream()
ind_chunks = []
for chunk in pd.read_csv(stream, usecols=usecols_india, chunksize=100_000, low_memory=False):
    mask = (chunk["country_id"] == 39) if "country_id" in chunk.columns else (chunk["country_text_id"] == "IND")
    sub = chunk[mask]
    if len(sub):
        ind_chunks.append(sub)
stream.close()
if zhandle:
    zhandle.close()

ind_all = pd.concat(ind_chunks, ignore_index=True)
if "year" not in ind_all.columns:
    ind_all["year"] = extract_year(ind_all["historical_date"])

# Collapse to one row per coder-year (last historical_date within year)
if "historical_date" in ind_all.columns:
    ind_all = ind_all.sort_values("historical_date")
ind_cy = ind_all.groupby(["coder_id", "year"], as_index=False).last()

# Focus cohort classification on coders active at any point in 2012–2025
active_ids = sorted(ind_cy[ind_cy["year"] >= 2012]["coder_id"].dropna().unique().tolist())
print(f"Total India coder-year rows (all years): {len(ind_cy):,} | Active 2012–2025 unique coders: {len(active_ids)}")

# Classify each active coder's recruitment cohort using pre-2005 coverage
cohort_info = []
for cid in active_ids:
    sub = ind_cy[ind_cy["coder_id"] == cid]
    # Check years where coder actually rated at least one target indicator
    present_targets = [c for c in TARGET_INDICATORS if c in sub.columns]
    rated = sub[sub[present_targets].notna().any(axis=1)]
    yrs = sorted(rated["year"].dropna().astype(int).unique().tolist())
    if not yrs:
        continue
    pre2005 = [y for y in yrs if y < 2005]
    y_2001_2004 = [y for y in yrs if 2001 <= y <= 2004]
    if len(y_2001_2004) >= 2 or len(pre2005) >= 10:
        cohort = "Legacy (Pre-2005)"
    elif len(pre2005) > 0:
        cohort = "Post-2005 (+v10 Anchors)"
    else:
        cohort = "Post-2005 (2005+ Only)"
    cohort_info.append({
        "coder_id": cid,
        "cohort": cohort,
        "min_yr": min(yrs),
        "max_yr": max(yrs),
        "n_yrs_total": len(yrs),
        "n_yrs_pre2005": len(pre2005),
        "coded_2024_2025": max(yrs) >= 2024
    })

coder_profiles = pd.DataFrame(cohort_info)
print("\n=== TEST 1A: INDIA ACTIVE CODER COHORTS (2012–2025) ===")
print(coder_profiles.groupby(["cohort", "coded_2024_2025"]).size().unstack(fill_value=0))

# ------------------------------------------------------------------------------
# STEP 3: Pass 2 — Scan Global IDs to Identify True Bridge vs. Lateral-Only Coders
# ------------------------------------------------------------------------------
print("\nPass 2: Scanning global rows for cross-country bridge/lateral links of India coders...")
global_id_cols = [c for c in ["country_id", "country_text_id", "historical_date", "coder_id"] + FOCUS_INDICATORS if c in header]
active_id_set = set(active_ids)

stream, zhandle, _ = open_coder_stream()
bridge_chunks = []
for chunk in pd.read_csv(stream, usecols=global_id_cols, chunksize=150_000, low_memory=False):
    sub = chunk[chunk["coder_id"].isin(active_id_set)]
    if len(sub):
        bridge_chunks.append(sub)
stream.close()
if zhandle:
    zhandle.close()

global_links = pd.concat(bridge_chunks, ignore_index=True)
global_links["year"] = extract_year(global_links["historical_date"])

bridge_rows = []
for cid in active_ids:
    sub = global_links[(global_links["coder_id"] == cid) & (global_links["country_id"] != 39)]
    focus_present = [c for c in FOCUS_INDICATORS if c in sub.columns]
    sub_focus = sub[sub[focus_present].notna().any(axis=1)] if focus_present else sub
    if sub.empty:
        bridge_rows.append({
            "coder_id": cid, "bridge_type": "India-Only",
            "n_other_countries": 0, "max_other_yrs": 0, "other_countries": "",
            "n_other_countries_focus5": 0, "other_countries_focus5": ""
        })
    else:
        ctry_yrs = sub.groupby("country_text_id")["year"].nunique()
        max_yrs = int(ctry_yrs.max())
        btype = "True Bridge (>=2 yrs)" if max_yrs >= 2 else "Lateral-Only (1 yr)"
        other_list = ", ".join(f"{k}({v}y)" for k, v in ctry_yrs.sort_values(ascending=False).items())
        f_ctry_yrs = sub_focus.groupby("country_text_id")["year"].nunique() if not sub_focus.empty else pd.Series(dtype=int)
        f_other_list = ", ".join(f"{k}({v}y)" for k, v in f_ctry_yrs.sort_values(ascending=False).items())
        bridge_rows.append({
            "coder_id": cid, "bridge_type": btype,
            "n_other_countries": len(ctry_yrs), "max_other_yrs": max_yrs, "other_countries": other_list,
            "n_other_countries_focus5": int(len(f_ctry_yrs)), "other_countries_focus5": f_other_list
        })

bridge_df = pd.DataFrame(bridge_rows)
coder_profiles = coder_profiles.merge(bridge_df, on="coder_id", how="left")
coder_profiles.to_csv("india_coder_profiles_v16.csv", index=False)

print("\n=== TEST 2A: BRIDGE-CODER STATUS OF INDIA CODERS (ACTIVE 2024–25 vs EXITED) ===")
print(coder_profiles.groupby(["bridge_type", "coded_2024_2025"]).size().unstack(fill_value=0))

# Merge cohort & bridge metadata onto India 2012–2025 coder-year ratings
ind_recent = ind_cy[ind_cy["year"] >= 2012].merge(coder_profiles, on="coder_id", how="left")

# ------------------------------------------------------------------------------
# STEP 4: Cohort Comparison (Legacy vs. Post-2005 Recruits) + Bridge Share per Indicator
# ------------------------------------------------------------------------------
print("\n" + "="*90)
print("TEST 1B & 2B: LEGACY vs. POST-2005 RECRUITS & BRIDGE-CODER COVERAGE (2024/2025)")
print("="*90)

summary_rows = []
for v in [c for c in TARGET_INDICATORS if c in ind_recent.columns]:
    late_yr = 2024 if (v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}) else 2025
    sub = ind_recent[(ind_recent["year"] == late_yr) & (ind_recent[v].notna())].copy()
    if sub.empty:
        continue
    leg = sub[sub["cohort"] == "Legacy (Pre-2005)"][v]
    rec = sub[sub["cohort"] != "Legacy (Pre-2005)"][v]
    n_true_bridge = int((sub["bridge_type"] == "True Bridge (>=2 yrs)").sum())
    n_lateral = int((sub["bridge_type"] == "Lateral-Only (1 yr)").sum())
    n_ind_only = int((sub["bridge_type"] == "India-Only").sum())

    summary_rows.append({
        "indicator": v, "yr": late_yr, "n_total": len(sub),
        "n_legacy": len(leg), "legacy_mean": round(leg.mean(), 2) if len(leg) else np.nan,
        "n_post05": len(rec), "post05_mean": round(rec.mean(), 2) if len(rec) else np.nan,
        "gap_leg_minus_rec": round(leg.mean() - rec.mean(), 2) if (len(leg) and len(rec)) else np.nan,
        "true_bridge": n_true_bridge, "lateral_only": n_lateral, "india_only": n_ind_only
    })

summary_df = pd.DataFrame(summary_rows)
print(summary_df.to_string(index=False))
summary_df.to_csv("india_coder_cohort_bridge_summary.csv", index=False)

# ------------------------------------------------------------------------------
# STEP 5: Self-Reported Confidence vs. Extremity Bias (Prior-Weighting Audit)
# ------------------------------------------------------------------------------
print("\n" + "="*90)
print("TEST 3: SELF-REPORTED CONFIDENCE vs. RATING EXTREMITY (2024/2025)")
print("="*90)

conf_rows = []
for v in [c for c in TARGET_INDICATORS if c in conf_map]:
    ccol = conf_map[v]
    late_yr = 2024 if (v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}) else 2025
    sub = ind_recent[(ind_recent["year"] == late_yr)][["coder_id", v, ccol]].dropna()
    if len(sub) < 3:
        continue
    raw_mean = sub[v].mean()
    w_sum = sub[ccol].sum()
    w_mean = (sub[v] * sub[ccol]).sum() / w_sum if w_sum > 0 else np.nan
    rho, pval = stats.spearmanr(sub[v], sub[ccol]) if sub[v].nunique() > 1 and sub[ccol].nunique() > 1 else (np.nan, np.nan)
    high_cut = 2 if v in {"v2merange", "v2mecrit", "v2meslfcen"} else 3
    low_conf = sub[sub[v] <= 1][ccol].mean() if (sub[v] <= 1).any() else np.nan
    high_conf = sub[sub[v] >= high_cut][ccol].mean() if (sub[v] >= high_cut).any() else np.nan
    conf_rows.append({
        "indicator": v, "yr": late_yr, "n": len(sub),
        "raw_mean": round(raw_mean, 3), "conf_weighted_mean": round(w_mean, 3),
        "weight_shift": round(w_mean - raw_mean, 3),
        "conf_mean_0_1": round(low_conf, 1) if pd.notna(low_conf) else np.nan,
        "conf_mean_3_4": round(high_conf, 1) if pd.notna(high_conf) else np.nan,
        "spearman_rho": round(rho, 3) if pd.notna(rho) else np.nan,
        "p_val": round(pval, 4) if pd.notna(pval) else np.nan
    })

conf_df = pd.DataFrame(conf_rows)
if not conf_df.empty:
    print(conf_df.to_string(index=False))
    conf_df.to_csv("india_coder_confidence_audit.csv", index=False)
else:
    print("No confidence columns matched automatically. Check 'Sample indicator columns' printed above.")

# ------------------------------------------------------------------------------
# STEP 6: Individual Anonymized Coder Dossiers for 5 Headline Indicators
# ------------------------------------------------------------------------------
print("\n" + "="*90)
print("TEST 4: INDIVIDUAL CODER DOSSIERS (2013/14 vs. 2024/25, COHORT, BRIDGE & CONFIDENCE)")
print("="*90)

dossier_frames = []
for v in FOCUS_INDICATORS:
    if v not in ind_recent.columns:
        continue
    early_yr = 2014 if (v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}) else 2013
    late_yr = 2024 if (v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}) else 2025
    ccol = conf_map.get(v)

    s_late = ind_recent[(ind_recent["year"] == late_yr) & (ind_recent[v].notna())][
        ["coder_id", "cohort", "bridge_type", "n_other_countries", "other_countries", v] + ([ccol] if ccol else [])
    ].copy()
    s_late = s_late.rename(columns={v: "score_late"})
    if ccol:
        s_late = s_late.rename(columns={ccol: "conf_late"})

    s_early = ind_recent[(ind_recent["year"] == early_yr) & (ind_recent[v].notna())][["coder_id", v]].rename(columns={v: "score_early"})
    merged = s_late.merge(s_early, on="coder_id", how="left")
    merged["delta"] = merged["score_late"] - merged["score_early"]
    merged["indicator"] = v
    merged = merged.sort_values(["score_late", "coder_id"])
    dossier_frames.append(merged)

    print(f"\n--- {v} ({early_yr} -> {late_yr}, n={len(merged)}) ---")
    disp_cols = ["coder_id", "cohort", "bridge_type", "score_early", "score_late", "delta"] + (["conf_late"] if ccol else []) + ["other_countries"]
    print(merged[disp_cols].to_string(index=False))

if dossier_frames:
    pd.concat(dossier_frames, ignore_index=True).to_csv("india_coder_dossiers_focus5.csv", index=False)

print("\nExported:")
print("  - india_coder_profiles_v16.csv")
print("  - india_coder_cohort_bridge_summary.csv")
print("  - india_coder_confidence_audit.csv")
print("  - india_coder_dossiers_focus5.csv")