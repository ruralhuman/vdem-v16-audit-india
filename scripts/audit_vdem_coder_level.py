import os
import glob
import zipfile
import pandas as pd
import numpy as np

# Auto-detect either unzipped coder-level CSV or ZIP in current directory
CANDIDATES = glob.glob("*Coder*v16*.csv") + glob.glob("*coder*v16*.csv") + glob.glob("*CD*v16*.csv")
ZIP_CANDIDATES = glob.glob("*Coder*v16*.zip") + glob.glob("*coder*v16*.zip")

TARGET_INDICATORS = [
    "v2elfrfair", "v2elembaut", "v2elrgstry", "v2elintim", "v2elpeace",
    "v2mecenefm", "v2meharjrn", "v2meslfcen", "v2mebias", "v2mecrit", "v2merange",
    "v2csreprss", "v2cseeorgs", "v2psbars", "v2psoppaut",
    "v2cltrnslw", "v2clrspct", "v2juhcind", "v2juncind", "v2exrescon"
]

def open_coder_stream():
    if CANDIDATES:
        path = CANDIDATES[0]
        print(f"Reading CSV directly: {path}")
        return open(path, "rb"), None
    if ZIP_CANDIDATES:
        zpath = ZIP_CANDIDATES[0]
        z = zipfile.ZipFile(zpath)
        csv_members = [m for m in z.namelist() if m.lower().endswith(".csv")]
        if not csv_members:
            raise FileNotFoundError(f"No CSV inside {zpath}")
        print(f"Streaming {csv_members[0]} from {zpath}")
        return z.open(csv_members[0]), z
    raise FileNotFoundError(
        "Place V-Dem Coder-Level v16 CSV or ZIP in this directory first.\n"
        "Download from: https://www.v-dem.net/data/the-v-dem-dataset/coder-level-v-dem-v16/"
    )

# 1. Inspect header and auto-detect identifier & target columns
stream, zhandle = open_coder_stream()
header = pd.read_csv(stream, nrows=0).columns.tolist()
stream.close()
if zhandle:
    zhandle.close()

print(f"Total columns in Coder-Level file: {len(header)}")
id_candidates = ["country_name", "country_text_id", "country_id", "year", "historical_date", "coder_id"]
id_cols = [c for c in id_candidates if c in header]

# Capture target indicators plus any matching _confidence or _beta/_reliability columns
var_cols = []
for t in TARGET_INDICATORS:
    for c in header:
        if c == t or c.startswith(f"{t}_"):
            var_cols.append(c)

usecols = sorted(list(set(id_cols + var_cols)))
print(f"ID columns detected: {id_cols}")
print(f"Loading {len(usecols)} columns in chunks (filtering for India, year >= 2012)...")

# 2. Stream in chunks and filter to India (country_id == 39 or country_text_id == 'IND')
stream, zhandle = open_coder_stream()
chunks = []
total_rows = 0
for chunk in pd.read_csv(stream, usecols=usecols, chunksize=100_000, low_memory=False):
    total_rows += len(chunk)
    if "country_id" in chunk.columns:
        mask = chunk["country_id"] == 39
    elif "country_text_id" in chunk.columns:
        mask = chunk["country_text_id"] == "IND"
    else:
        mask = chunk["country_name"] == "India"
    if "year" in chunk.columns:
        mask = mask & (chunk["year"] >= 2012)
    sub = chunk[mask]
    if len(sub):
        chunks.append(sub)
stream.close()
if zhandle:
    zhandle.close()

ind = pd.concat(chunks, ignore_index=True)
if "year" not in ind.columns and "historical_date" in ind.columns:
    ind["year"] = pd.to_datetime(ind["historical_date"]).dt.year
    ind = ind[ind["year"] >= 2012]

print(f"Scanned {total_rows:,} total rows -> Extracted {len(ind):,} India coder-date rows (2012–2025).")
print(f"Unique India coder_ids (2012–2025): {ind['coder_id'].nunique()}")
ind.to_csv("india_coder_level_2012_2025.csv", index=False)

# Deduplicate to one rating per coder-year (last historical_date within each year)
if "historical_date" in ind.columns:
    ind = ind.sort_values("historical_date")
cy = ind.groupby(["coder_id", "year"], as_index=False).last()

# 3. FORENSIC CHECK 1 & 2: Turnover, Attrition & Continuous vs. New-Entrant Coders
print("\n" + "="*80)
print("FORENSIC CHECK 1 & 2: CODER TURNOVER & COHORT EFFECTS (2013/14 vs. 2024/25)")
print("="*80)

cohort_rows = []
for v in [c for c in TARGET_INDICATORS if c in cy.columns]:
    sub = cy[["coder_id", "year", v]].dropna()
    if sub.empty:
        continue
    # Election vars use 2014 vs 2024; annual vars use 2013 vs 2025 (fallback 2024)
    early_yr = 2014 if v.startswith("v2el") and v not in ["v2elembaut", "v2elembcap"] else 2013
    late_yr = 2024 if v.startswith("v2el") and v not in ["v2elembaut", "v2elembcap"] else 2025
    s_early = sub[sub["year"] == early_yr].set_index("coder_id")[v]
    s_late = sub[sub["year"] == late_yr].set_index("coder_id")[v]
    if len(s_late) == 0:
        late_yr = sub["year"].max()
        s_late = sub[sub["year"] == late_yr].set_index("coder_id")[v]

    early_ids, late_ids = set(s_early.index), set(s_late.index)
    stayers = early_ids & late_ids
    leavers = early_ids - late_ids
    entrants = late_ids - early_ids

    cohort_rows.append({
        "indicator": v,
        "early_yr": early_yr, "late_yr": late_yr,
        "n_early": len(early_ids), "n_late": len(late_ids),
        "n_stayers": len(stayers), "n_leavers": len(leavers), "n_entrants": len(entrants),
        "leavers_early_mean": round(s_early.loc[list(leavers)].mean(), 2) if leavers else np.nan,
        "stayers_early_mean": round(s_early.loc[list(stayers)].mean(), 2) if stayers else np.nan,
        "stayers_late_mean": round(s_late.loc[list(stayers)].mean(), 2) if stayers else np.nan,
        "entrants_late_mean": round(s_late.loc[list(entrants)].mean(), 2) if entrants else np.nan,
        "late_raw_sd": round(s_late.std(), 2) if len(s_late) > 1 else np.nan,
        "late_min_max": f"{int(s_late.min())}-{int(s_late.max())}" if len(s_late) else ""
    })

cohort_df = pd.DataFrame(cohort_rows)
print(cohort_df.to_string(index=False))
cohort_df.to_csv("india_coder_turnover_cohort_audit.csv", index=False)

# 4. FORENSIC CHECK 3 & 4: Raw Polarization & Leave-One-Coder-Out (LOCO) Leverage (Latest Year)
print("\n" + "="*80)
print("FORENSIC CHECK 3 & 4: POLARIZATION & SINGLE-CODER (LOCO) LEVERAGE")
print("="*80)

loco_rows = []
for v in ["v2cltrnslw", "v2juhcind", "v2mecenefm", "v2meharjrn", "v2csreprss", "v2elembaut", "v2elfrfair"]:
    if v not in cy.columns:
        continue
    sub = cy[["coder_id", "year", v]].dropna()
    latest_yr = 2024 if v == "v2elfrfair" else sub["year"].max()
    s = sub[sub["year"] == latest_yr].set_index("coder_id")[v]
    if len(s) < 2:
        continue
    full_mean = s.mean()
    # Drop each coder one by one and record max upward/downward shift
    loco_means = [s.drop(cid).mean() for cid in s.index]
    max_shift = max(abs(m - full_mean) for m in loco_means)
    dist = s.value_counts().sort_index().to_dict()
    loco_rows.append({
        "indicator": v, "year": int(latest_yr), "n_coders": len(s),
        "raw_mean": round(full_mean, 3), "raw_sd": round(s.std(), 3),
        "loco_min_mean": round(min(loco_means), 3), "loco_max_mean": round(max(loco_means), 3),
        "max_single_coder_shift": round(max_shift, 3),
        "score_distribution": str({int(k): int(val) for k, val in dist.items()})
    })

loco_df = pd.DataFrame(loco_rows)
print(loco_df.to_string(index=False))
loco_df.to_csv("india_coder_loco_polarization_audit.csv", index=False)

# 5. FORENSIC CHECK 5: Annual Trajectory of Stayers vs. All Coders for Core Media/Election Vars
traj_rows = []
for v in ["v2elfrfair", "v2elembaut", "v2mecenefm", "v2cltrnslw", "v2juhcind"]:
    if v not in cy.columns:
        continue
    sub = cy[["coder_id", "year", v]].dropna()
    early_yr = 2014 if v == "v2elfrfair" else 2013
    late_yr = 2024 if v == "v2elfrfair" else 2025
    stayers = set(sub[sub["year"] == early_yr]["coder_id"]) & set(sub[sub["year"] == late_yr]["coder_id"])
    for yr, grp in sub.groupby("year"):
        st_grp = grp[grp["coder_id"].isin(stayers)]
        traj_rows.append({
            "indicator": v,
            "year": int(yr),
            "n_all": int(len(grp)),
            "all_mean": round(float(grp[v].mean()), 3),
            "n_stayers": int(len(st_grp)),
            "stayers_mean": round(float(st_grp[v].mean()), 3) if len(st_grp) else np.nan,
        })
if traj_rows:
    pd.DataFrame(traj_rows).to_csv("india_coder_stayers_vs_all_trajectory.csv", index=False)

print("\nExported:")
print("  - india_coder_stayers_vs_all_trajectory.csv (annual stayers vs. all-coder means)")
print("  - india_coder_level_2012_2025.csv (raw India extract)")
print("  - india_coder_turnover_cohort_audit.csv (leavers vs. stayers vs. entrants)")
print("  - india_coder_loco_polarization_audit.csv (exact distributions & single-coder leverage)")