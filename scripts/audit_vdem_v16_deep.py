import pandas as pd
import numpy as np
from scipy import stats

CSV_PATH = "V-Dem-CY-Full+Others-v16.csv"

# 1. All 23 unconverged variables listed in v16 Cautionary Notes (fixing V-Dem's typo v2psprinks -> v2psprlnks)
UNCONVERGED_V16 = [
    "v2caautmob", "v2caconmob", "v2caviol", "v2cltrnslw", "v2csgender",
    "v2dlencmps", "v2eldonate", "v2elpaidig", "v2elpdcamp", "v2elpubfin",
    "v2elrgstry", "v2exdjcbhg", "v2exdjdshg", "v2peedueq", "v2pepwrses",
    "v2pscohesv", "v2psprlnks", "v2regoppgroupssize", "v2smforads", "v2smonper",
    "v2x_cspart", "v2xeg_eqaccess", "v2xeg_eqdr"
]

CORE_C_INDICATORS = [
    "v2elfrfair", "v2elembaut", "v2elembcap", "v2elrgstry", "v2elvotbuy",
    "v2elirreg", "v2elintim", "v2elpeace", "v2elmulpar",
    "v2mecenefm", "v2meharjrn", "v2meslfcen", "v2mebias", "v2mecrit", "v2merange",
    "v2csreprss", "v2cseeorgs", "v2psbars", "v2psparban", "v2psoppaut",
    "v2juhcind", "v2juncind", "v2cltrnslw", "v2clrspct"
]

REQUESTED_COLS = [
    "country_name", "country_text_id", "year",
    # Headline V-Dem indices
    "v2x_polyarchy", "v2x_libdem", "v2x_partipdem", "v2x_delibdem", "v2x_egaldem",
    "v2x_electoral_integrity", "v2x_rule", "v2x_regime",
    "v2xel_frefair", "v2x_freexp_altinf", "v2x_frassoc_thick", "v2x_liberal",
    # Population & economic controls
    "e_wb_pop", "e_pop", "e_mipopula", "e_gdppc", "e_area", "e_regionpol_6C",
    # External benchmarks pre-merged in Full+Others
    "e_fh_pr", "e_fh_cl", "e_fh_rol", "e_fh_status",
    "e_wbgi_vae", "e_wbgi_rle", "e_wbgi_gee", "e_wbgi_cce", "e_wbgi_rqe", "e_wbgi_pve",
    "e_polity2", "e_lexical_index", "e_boix_regime", "e_ti_cpi",
    # Unadjusted percentage vars flagged in Cautionary Notes
    "v2mefemjrn", "v2mefemjrn_nr", "v2svstterr", "v2svstterr_nr", "v2clsnlpct", "v2clsnlpct_nr"
]

for v in set(UNCONVERGED_V16 + CORE_C_INDICATORS):
    REQUESTED_COLS.extend([v, f"{v}_nr", f"{v}_sd"])

header = pd.read_csv(CSV_PATH, nrows=0).columns.tolist()
cols_to_load = sorted(list(set(c for c in REQUESTED_COLS if c in header)))
print(f"Loading {len(cols_to_load)} columns from {CSV_PATH}...")
df = pd.read_csv(CSV_PATH, usecols=cols_to_load, low_memory=False)


def get_india_year_row(ts_df, target_year):
    rows = ts_df[ts_df["year"] == target_year]
    if rows.empty:
        print(f"WARNING: No India row found for year {target_year}; skipping baseline lookup.")
        return None
    return rows.iloc[0]


# ==============================================================================
# TEST 1: POPULATION-SCALE PENALTY TEST (Latest available population + 2025 scores)
# ==============================================================================
print("\n" + "="*75)
print("TEST 1: POPULATION-SCALE BIAS (log10 Population vs. Absolute-Count Metrics)")
print("="*75)

# Get latest non-null population per country (e_wb_pop often ends 1-2 years prior to 2025)
pop_col = next((c for c in ["e_wb_pop", "e_pop", "e_mipopula"] if c in df.columns), None)
latest_pop = (
    df.dropna(subset=[pop_col])
      .sort_values("year")
      .groupby("country_name")[[pop_col]]
      .last()
      .rename(columns={pop_col: "latest_pop"})
)

df25 = df[df["year"] == 2025].merge(latest_pop, on="country_name", how="left")
df25["log10_pop"] = np.log10(df25["latest_pop"].replace(0, np.nan))

# Also check latest GDP per capita as a control
if "e_gdppc" in df.columns:
    latest_gdp = (
        df.dropna(subset=["e_gdppc"])
          .sort_values("year")
          .groupby("country_name")[["e_gdppc"]]
          .last()
          .rename(columns={"e_gdppc": "latest_gdppc"})
    )
    df25 = df25.merge(latest_gdp, on="country_name", how="left")

# Test across (A) All 2025 countries, and (B) Countries with v2x_polyarchy >= 0.35 (competitive/electoral systems)
test_metrics = [
    "v2elpeace", "v2elintim", "v2elvotbuy", "v2elirreg",
    "v2xel_frefair", "v2x_polyarchy", "v2x_libdem", "v2x_electoral_integrity"
]
for label, sub in [("ALL 2025 COUNTRIES", df25), ("ELECTORAL/COMPETITIVE (EDI >= 0.35)", df25[df25["v2x_polyarchy"] >= 0.35])]:
    print(f"\n--- Subset: {label} (n={len(sub)}) ---")
    for m in test_metrics:
        if m not in sub.columns:
            continue
        clean = sub[["log10_pop", m]].dropna()
        if len(clean) > 10:
            r, p = stats.pearsonr(clean["log10_pop"], clean[m])
            rho, sp = stats.spearmanr(clean["log10_pop"], clean[m])
            print(f"  {m:24s} | Pearson r = {r:+.3f} (p={p:.4f}) | Spearman rho = {rho:+.3f} (p={sp:.4f}) | n={len(clean)}")

# Top 15 most populous countries in 2025
top15_pop = df25.dropna(subset=["latest_pop", "v2x_polyarchy"]).sort_values("latest_pop", ascending=False).head(15)
top15_pop["edi_rank"] = df25["v2x_polyarchy"].rank(ascending=False, method="min")
if "v2x_electoral_integrity" in df25.columns:
    top15_pop["ei_rank"] = df25["v2x_electoral_integrity"].rank(ascending=False, method="min")
top15_pop.to_csv("vdem_2025_top15_populous.csv", index=False)

# HC3 Robust OLS controlling for log10(GDP/cap) and 6-Region FE
try:
    import statsmodels.formula.api as smf
    ols_rows = []
    df25["log10_gdppc"] = np.log10(pd.to_numeric(df25.get("latest_gdppc"), errors="coerce").replace(0, np.nan))
    if "e_regionpol_6C" in df25.columns:
        for label, sub in [("ALL_2025", df25), ("COMPETITIVE_EDI_GE_035", df25[df25["v2x_polyarchy"] >= 0.35])]:
            for m in test_metrics:
                if m not in sub.columns:
                    continue
                clean = sub[[m, "log10_pop", "log10_gdppc", "e_regionpol_6C"]].dropna()
                if len(clean) < 25:
                    continue
                fit = smf.ols(f"{m} ~ log10_pop + log10_gdppc + C(e_regionpol_6C)", data=clean).fit(cov_type="HC3")
                ry = smf.ols(f"{m} ~ log10_gdppc + C(e_regionpol_6C)", data=clean).fit().resid
                rx = smf.ols("log10_pop ~ log10_gdppc + C(e_regionpol_6C)", data=clean).fit().resid
                pr = float(np.corrcoef(rx, ry)[0, 1])
                ols_rows.append({
                    "subset": label, "metric": m, "n": int(len(clean)),
                    "b_log10pop": round(float(fit.params["log10_pop"]), 5),
                    "se_hc3": round(float(fit.bse["log10_pop"]), 5),
                    "p_hc3": round(float(fit.pvalues["log10_pop"]), 6),
                    "partial_r": round(pr, 4),
                })
        if ols_rows:
            pd.DataFrame(ols_rows).to_csv("vdem_2025_population_ols_hc3.csv", index=False)
            print("\nExported HC3 robust OLS table: vdem_2025_population_ols_hc3.csv")
except Exception as exc:
    print(f"[WARN] Skipped HC3 OLS export: {exc}")

# ==============================================================================
# TEST 2: EXTERNAL BENCHMARK & INTERNAL INDEX DIVERGENCE (INDIA 2010-2025)
# ==============================================================================
print("\n" + "="*75)
print("TEST 2: INDIA BENCHMARK DIVERGENCE (V-Dem vs. WGI, FH, Polity, Lexical & EI)")
print("="*75)

# Check India's global rank in 2025 across ALL headline V-Dem indices (including new Electoral Integrity!)
for idx in ["v2x_polyarchy", "v2x_libdem", "v2x_partipdem", "v2x_delibdem", "v2x_egaldem", "v2x_electoral_integrity", "v2x_rule"]:
    if idx in df25.columns:
        valid = df25.dropna(subset=[idx])
        ranks = valid[idx].rank(ascending=False, method="min")
        if "India" in valid["country_name"].values:
            ind_mask = valid["country_name"] == "India"
            val = valid.loc[ind_mask, idx].values[0]
            rk = int(ranks[ind_mask].values[0])
            print(f"  India 2025 {idx:25s}: {val:.3f} | Rank {rk:3d} / {len(valid)}")

# India 2010-2025 time series across V-Dem and pre-merged external benchmarks
ind_ts = df[(df["country_name"] == "India") & (df["year"] >= 2010)].sort_values("year")
bench_cols = [
    "year", "v2x_polyarchy", "v2x_libdem", "v2x_rule", "v2x_electoral_integrity",
    "e_wbgi_vae", "e_wbgi_rle", "e_wbgi_gee", "e_wbgi_cce", "e_wbgi_rqe",
    "e_fh_pr", "e_fh_cl", "e_fh_status", "e_polity2", "e_lexical_index", "e_ti_cpi"
]
bench_cols = [c for c in bench_cols if c in ind_ts.columns]
print("\nIndia 2010–2025 External Benchmark Comparison:")
print(ind_ts[bench_cols].to_string(index=False))
ind_ts[bench_cols].to_csv("india_2010_2025_benchmarks.csv", index=False)

# ==============================================================================
# TEST 3: UNCONVERGED VARIABLES (INDIA) & GLOBAL LOW-CODER (<=3) VIOLATIONS
# ==============================================================================
print("\n" + "="*75)
print("TEST 3: INDIA'S 23 UNCONVERGED v16 VARIABLES & GLOBAL LOW-CODER AUDIT")
print("="*75)

ind_13 = get_india_year_row(ind_ts, 2013)
ind_14 = get_india_year_row(ind_ts, 2014)

unconv_rows = []
for v in UNCONVERGED_V16:
    if v in ind_ts.columns:
        nr_col = f"{v}_nr"
        sd_col = f"{v}_sd"
        # Use latest non-null year for election-specific vars, preferring the latest
        # actually coded row (non-null *_nr) over carried-forward non-election rows
        sub = ind_ts.dropna(subset=[v])
        sub_nr = sub.dropna(subset=[nr_col]) if nr_col in sub.columns else pd.DataFrame()
        last_row = sub_nr.iloc[-1] if len(sub_nr) else (sub.iloc[-1] if len(sub) else None)
        last_yr = int(last_row["year"]) if last_row is not None else None
        last_val = last_row[v] if last_row is not None else np.nan
        last_nr = last_row[nr_col] if (last_row is not None and nr_col in sub.columns) else np.nan
        last_sd = last_row[sd_col] if (last_row is not None and sd_col in sub.columns) else np.nan

        use_2014_ref = v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"} and ind_14 is not None
        ref_row = ind_14 if use_2014_ref else ind_13
        val_ref = ref_row[v] if (ref_row is not None and pd.notna(ref_row[v])) else np.nan

        unconv_rows.append({
            "variable": v,
            "latest_yr": last_yr,
            "india_ref_yr": 2014 if use_2014_ref else 2013,
            "india_ref_val": round(val_ref, 3) if pd.notna(val_ref) else np.nan,
            "india_latest": round(last_val, 3) if pd.notna(last_val) else np.nan,
            "latest_nr": int(last_nr) if pd.notna(last_nr) else np.nan,
            "latest_sd": round(last_sd, 3) if pd.notna(last_sd) else np.nan,
        })
unconv_df = pd.DataFrame(unconv_rows)
print(unconv_df.to_string(index=False))
unconv_df.to_csv("india_unconverged_v16_audit.csv", index=False)

# Global low-coder violations in 2025 across CORE_C_INDICATORS
print("\nGlobal 2025 Low-Coder Violations (Countries with nr <= 3 or nr < 5 in Core Indicators):")
low_coder_summary = []
for v in CORE_C_INDICATORS:
    nr_col = f"{v}_nr"
    if nr_col in df25.columns:
        valid_nr = df25[nr_col].dropna()
        if len(valid_nr) > 0:
            n_le3 = int((valid_nr <= 3).sum())
            n_lt5 = int((valid_nr < 5).sum())
            low_coder_summary.append({
                "indicator": v, "countries_coded_2025": len(valid_nr),
                "nr_le_3_WARN": n_le3, "pct_le_3": round(n_le3 / len(valid_nr) * 100, 1),
                "nr_lt_5_BELOW_TARGET": n_lt5, "pct_lt_5": round(n_lt5 / len(valid_nr) * 100, 1)
            })
lc_df = pd.DataFrame(low_coder_summary).sort_values("pct_lt_5", ascending=False)
print(lc_df.to_string(index=False))
lc_df.to_csv("vdem_2025_global_low_coder_audit.csv", index=False)

print("\nExported: vdem_2025_top15_populous.csv, india_2010_2025_benchmarks.csv, india_unconverged_v16_audit.csv, vdem_2025_global_low_coder_audit.csv")