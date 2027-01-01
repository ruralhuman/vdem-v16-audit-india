import pandas as pd
import numpy as np

CSV_PATH = "V-Dem-CY-Full+Others-v16.csv"

# Core indices, subcomponents, and key Type C & Type A variables
CORE_VARS = [
    "country_name", "country_text_id", "year",
    # High-level indices + uncertainty
    "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh", "v2x_polyarchy_sd",
    "v2x_libdem", "v2x_libdem_codelow", "v2x_libdem_codehigh",
    "v2x_partipdem", "v2x_delibdem", "v2x_egaldem", "v2x_regime",
    # Polyarchy sub-components
    "v2x_api", "v2x_mpi", "v2x_suffr", "v2x_elecoff",
    "v2xel_frefair", "v2x_frassoc_thick", "v2x_freexp_altinf",
    # Liberal sub-components
    "v2x_liberal", "v2xcl_rol", "v2x_jucon", "v2xlg_legcon",
    # High-impact Type C indicators + coder counts (_nr) + dispersion (_sd)
    "v2elfrfair", "v2elfrfair_nr", "v2elfrfair_sd", "v2elfrfair_osp",
    "v2elembaut", "v2elembaut_nr", "v2elembaut_sd",
    "v2elintim", "v2elintim_nr", "v2elpeace", "v2elpeace_nr",
    "v2elrgstry", "v2elrgstry_nr",          # Unconverged in v16
    "v2cltrnslw", "v2cltrnslw_nr",          # Unconverged in v16 (used in RoW!)
    "v2mecenefm", "v2mecenefm_nr", "v2meharjrn", "v2meharjrn_nr",
    "v2csreprss", "v2csreprss_nr", "v2juhcind", "v2juhcind_nr",
    # Objective Type A election outcomes (excluded from v2x_polyarchy)
    "v2eltrnout", "v2elvaptrn", "v2elturnhog", "v2eltvrig", "v2ellostsl"
]

# Read only required columns for fast loading on the 406MB file
header = pd.read_csv(CSV_PATH, nrows=0).columns.tolist()
cols_to_load = [c for c in CORE_VARS if c in header]
df = pd.read_csv(CSV_PATH, usecols=cols_to_load, low_memory=False)

# 1. Global 2025 Rankings & Statistical Tie Band around India
df_2025 = df[df["year"] == 2025].dropna(subset=["v2x_polyarchy"]).copy()
df_2025["edi_rank"] = df_2025["v2x_polyarchy"].rank(ascending=False, method="min")
df_2025["ldi_rank"] = df_2025["v2x_libdem"].rank(ascending=False, method="min")

india_2025 = df_2025[df_2025["country_name"] == "India"].iloc[0]
lo, hi = india_2025["v2x_polyarchy_codelow"], india_2025["v2x_polyarchy_codehigh"]

# Countries whose 68% HPD credible interval overlaps with India's
overlap = df_2025[
    (df_2025["v2x_polyarchy_codehigh"] >= lo) &
    (df_2025["v2x_polyarchy_codelow"] <= hi)
].sort_values("edi_rank")

print(f"\n=== INDIA 2025 SUMMARY ===")
print(f"EDI (v2x_polyarchy): {india_2025['v2x_polyarchy']:.3f} [{lo:.3f}, {hi:.3f}] | Rank: {int(india_2025['edi_rank'])}")
print(f"LDI (v2x_libdem):    {india_2025['v2x_libdem']:.3f} | Rank: {int(india_2025['ldi_rank'])}")
print(f"Regime (v2x_regime): {india_2025['v2x_regime']}")
print(f"Countries statistically indistinguishable from India (68% HPD overlap): {len(overlap) - 1}")
print(f"Overlapping rank span: {int(overlap['edi_rank'].min())} to {int(overlap['edi_rank'].max())}")

# 2. India 2010-2025 Decomposition (Factual vs. Subjective + Coder Counts)
india_ts = df[(df["country_name"] == "India") & (df["year"] >= 2010)].sort_values("year")
india_ts.to_csv("india_2010_2025_audit.csv", index=False)

# 3. Formula Sensitivity Test (2025): What happens without the multiplicative penalty or ^1.585?
df_2025["edi_pure_additive"] = df_2025["v2x_api"]
df_2025["edi_equal_5_weights"] = (
    df_2025[["v2x_suffr", "v2x_elecoff", "v2xel_frefair", "v2x_frassoc_thick", "v2x_freexp_altinf"]].mean(axis=1)
)
df_2025["ldi_no_exp_keep_mult"] = (
    0.25 * df_2025["v2x_polyarchy"]
    + 0.25 * df_2025["v2x_liberal"]
    + 0.5 * df_2025["v2x_polyarchy"] * df_2025["v2x_liberal"]
)
df_2025["ldi_linear_no_exp"] = 0.5 * df_2025["v2x_polyarchy"] + 0.5 * df_2025["v2x_liberal"]

for col in ["v2x_polyarchy", "edi_pure_additive", "edi_equal_5_weights", "v2x_libdem", "ldi_no_exp_keep_mult", "ldi_linear_no_exp"]:
    rank = df_2025[col].rank(ascending=False, method="min")[df_2025["country_name"] == "India"].values[0]
    val = df_2025.loc[df_2025["country_name"] == "India", col].values[0]
    print(f"  {col:22s} -> India Score: {val:.3f} | Global Rank: {int(rank)}")

# 4. Peers Ranked 85-115 for Face-Validity Comparison
peers = df_2025[(df_2025["edi_rank"] >= 85) & (df_2025["edi_rank"] <= 115)].sort_values("edi_rank")
peers[["edi_rank", "country_name", "v2x_polyarchy", "v2x_polyarchy_codelow", "v2x_polyarchy_codehigh",
       "v2x_libdem", "v2xel_frefair", "v2x_freexp_altinf", "v2x_liberal", "v2x_regime", "v2elfrfair_nr"]].to_csv(
    "vdem_2025_peers_85_115.csv", index=False
)
print("\nExported: india_2010_2025_audit.csv and vdem_2025_peers_85_115.csv")