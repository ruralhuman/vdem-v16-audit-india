import pandas as pd
import numpy as np
from scipy import stats

ind = pd.read_csv("india_coder_level_2012_2025.csv", low_memory=False)
prof = pd.read_csv("india_coder_profiles_v16.csv")

if "year" not in ind.columns:
    ind["year"] = pd.to_numeric(ind["historical_date"].astype(str).str[:4], errors="coerce")
if "historical_date" in ind.columns:
    ind = ind.sort_values("historical_date")

cy = ind.groupby(["coder_id", "year"], as_index=False).last().merge(prof, on="coder_id", how="left")
beta_cols = [c for c in cy.columns if c.endswith("_beta")]
indicators = [c[:-5] for c in beta_cols if c[:-5] in cy.columns]

print(f"Found {len(indicators)} indicators with *_beta IRT reliability weights.\n")

# 1. Bridge vs. India-Only *_beta summary + correlation between raw score and *_beta
rows = []
def _kish(w: np.ndarray) -> float:
    w = w[np.isfinite(w) & (w > 0)]
    if len(w) == 0:
        return np.nan
    return float((w.sum() ** 2) / np.sum(w ** 2))


for v in sorted(indicators):
    yr = 2024 if (v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}) else 2025
    sub = cy[(cy["year"] == yr) & cy[v].notna() & cy[f"{v}_beta"].notna()].copy()
    if len(sub) < 3:
        continue
    br = sub[sub["bridge_type"].str.startswith("True Bridge", na=False)]
    lat = sub[sub["bridge_type"].str.startswith("Lateral", na=False)]
    io = sub[sub["bridge_type"] == "India-Only"]
    b_arr = pd.to_numeric(sub[f"{v}_beta"], errors="coerce").to_numpy(dtype=float)
    b_pos = b_arr[np.isfinite(b_arr) & (b_arr > 0)]
    b2_pos = b_pos ** 2
    neff_lin = _kish(b_pos)
    neff_sq = _kish(b2_pos)
    top2_lin = float(np.sort(b_pos)[-2:].sum() / b_pos.sum() * 100.0) if len(b_pos) >= 2 else np.nan
    top2_sq = float(np.sort(b2_pos)[-2:].sum() / b2_pos.sum() * 100.0) if len(b2_pos) >= 2 else np.nan
    rho, pval = stats.spearmanr(sub[v], sub[f"{v}_beta"]) if sub[v].nunique() > 1 else (np.nan, np.nan)
    b_wmean = (sub[v] * sub[f"{v}_beta"]).sum() / sub[f"{v}_beta"].sum() if sub[f"{v}_beta"].sum() > 0 else np.nan
    rows.append({
        "indicator": v, "yr": yr, "n": len(sub),
        "n_bridge": int(len(br)), "n_lateral": int(len(lat)), "n_indonly": int(len(io)),
        "raw_mean": round(sub[v].mean(), 2),
        "beta_wmean_proxy": round(b_wmean, 2),
        "kish_neff_beta": round(neff_lin, 2) if pd.notna(neff_lin) else np.nan,
        "kish_neff_beta2": round(neff_sq, 2) if pd.notna(neff_sq) else np.nan,
        "top2_beta_pct": round(top2_lin, 1) if pd.notna(top2_lin) else np.nan,
        "top2_beta2_pct": round(top2_sq, 1) if pd.notna(top2_sq) else np.nan,
        "bridge_beta": round(br[f"{v}_beta"].mean(), 2) if len(br) else np.nan,
        "lateral_beta": round(lat[f"{v}_beta"].mean(), 2) if len(lat) else np.nan,
        "indonly_beta": round(io[f"{v}_beta"].mean(), 2) if len(io) else np.nan,
        "beta_gap_br_io": round(br[f"{v}_beta"].mean() - io[f"{v}_beta"].mean(), 2) if (len(br) and len(io)) else np.nan,
        "rho_score_beta": round(rho, 3) if pd.notna(rho) else np.nan,
        "p_val": round(pval, 4) if pd.notna(pval) else np.nan
    })

summary = pd.DataFrame(rows)
print("=== TEST 5A: IRT RELIABILITY WEIGHTS (*_beta) — BRIDGE vs. INDIA-ONLY (2024/25) ===")
print(summary.to_string(index=False))
summary.to_csv("india_coder_beta_weights_summary.csv", index=False)

# 2. Individual coder *_beta weights on the 5 focus indicators
focus = ["v2elfrfair", "v2elembaut", "v2mecenefm", "v2cltrnslw", "v2juhcind"]
dossier_out = []
print("\n=== TEST 5B: INDIVIDUAL CODER SCORES & IRT *_beta WEIGHTS (FOCUS 5) ===")
for v in focus:
    if f"{v}_beta" not in cy.columns:
        continue
    yr = 2024 if v == "v2elfrfair" else 2025
    sub = cy[(cy["year"] == yr) & cy[v].notna()][
        ["coder_id", "cohort", "bridge_type", v, f"{v}_beta", "other_countries"]
    ].rename(columns={v: "score", f"{v}_beta": "beta"}).sort_values(["score", "beta"], ascending=[True, False])
    sub["indicator"] = v
    dossier_out.append(sub)
    print(f"\n--- {v} ({yr}, n={len(sub)}) ---")
    print(sub[["coder_id", "cohort", "bridge_type", "score", "beta", "other_countries"]].to_string(index=False))

pd.concat(dossier_out, ignore_index=True).to_csv("india_coder_beta_dossiers_focus5.csv", index=False)
print("\nExported: india_coder_beta_weights_summary.csv & india_coder_beta_dossiers_focus5.csv")