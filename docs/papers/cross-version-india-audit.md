# Cross-Version Longitudinal Audit — India in V-Dem (`v5`–`v16`)

> Companion visual guide: See [`docs/explainers/figure-explainers.md`](../explainers/figure-explainers.md) and `releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf` for non-expert chart walkthroughs, axis caveats, and raw-vs.-IRT notes.

**Repository:** `ruralhuman/vdem-v16-audit-india`
**Unit of analysis:** India (`v2x_polyarchy` and its five constituent sub-components)
**Replication script:** `scripts/wp2_longitudinal/audit_vdem_cross_version_india.py`
**Date:** 2026-12-24
**Companion article:** [When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)](https://mutursprache.de/2026/when-history-keeps-moving-downward-a-cross-version-longitudinal-audit-of-v-dem-v5-v16/)

## 1. Archive & Schema Inventory

Historical Country-Year CSVs (`v5`–`v15`, within the 36-CSV cross-version inventory) were extracted from official V-Dem archive bundles into `vdem-archive/extracted/` and paired with the local `V-Dem-CY-Full+Others-v16.csv` baseline. Standard Country-Year CSVs contained all seven target columns (`country_name`, `year`, `v2x_polyarchy`, `v2x_libdem`, `v2x_partipdem`, `v2x_delibdem`, `v2x_egaldem`); note that `V-Dem-DS-CY+Others-v6.csv` requires semicolon delimiters (`sep=";"`) and European decimal commas (`decimal=","`), while the 9 Coder-Level CSVs intentionally omit aggregate Country-Year index columns (as recorded in `header_inventory.csv`).

* **Archive naming quirk noted:** `Country-Year_V-Dem_CSV_4.zip` extracts `V-Dem-DS-CY-v5.csv` (278.8 MB).

## 2. Key Findings

### A. Retroactive Downward Drift on Fixed Historical Years (`v2x_polyarchy`)

Because V-Dem re-estimates the entire historical time series on each annual release, holding a past year constant isolates **release-to-release revision drift** from contemporaneous events on the ground.

| Anchor Year | Earliest Release (Score / Rank) | `v16` (Score / Rank) | Cumulative Shift (`v16 − earliest`) | Largest Single-Step Drop | Breached Prior 68% HPD? | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **2014** | `v7.0`: `0.6905` (`61/174`) / `v7.1`: `0.6987` (`59/174`) | `0.6170` (`73/179`) | **`-0.0735`** (vs. `v7.0`) / **`-0.0817`** (vs. `v7.1`) | `v12 → v13`: `-0.0430` | `False` | 
| **2019** | `v10`: `0.5070` (`89/179`) | `0.4300` (`105/179`) | **`-0.0770`** | `v10 → v11.1`: `-0.0310` | `False` | 
| **2020** | `v11.1`: `0.4500` (`101/179`) | `0.3900` (`111/179`) | **`-0.0600`** | `v11.1 → v12`: `-0.0350` | `False` | 
| **2022** | `v13`: `0.3990` (`107/179`) | `0.3840` (`110/179`) | **`-0.0150`** | `v13 → v14`: `-0.0140` | `False` | 
| **2024** | `v15`: `0.3980` (`105/179`) | `0.3810` (`107/179`) | **`-0.0170`** | `v15 → v16`: `-0.0170` | `False` | 

**Takeaway:** Every single step-to-step revision remained inside the prior release's 68% HPD uncertainty band (`~0.10–0.14` points wide), yet cumulative point-estimate drift moved India's 2014 rank from `59/174` to `73/179`.

### B. Unidirectional Revision Asymmetry (`2000–2025`)

Comparing `v16` against the earliest available archive release for each overlapping year (`2000–2024`, `n = 25`):

* **Mean delta:** `-0.0453` (fixed-vintage `v16 − v10` control over 2000–2019: `-0.0401`, 19/20 negative)

* **Min delta:** `-0.1244` (**2016**, `0.6484` in `v7.0` → `0.5240` in `v16`)

* **Max delta:** `-0.0030` (**2023**, `0.3770` in `v14.0` → `0.3740` in `v16`)

* **Sign distribution:** **25 of 25** overlapping years revised downward (zero upward revisions).

### C. Sub-Component Decomposition of Three Largest Jumps

| Year & Transition | `v2x_polyarchy` | `v2x_frassoc_thick` | `v2xel_frefair` | `v2x_freexp_altinf` | `v2x_elecoff` | `v2x_suffr` | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| **2014 (`v12 → v13`)** | `-0.0430` | `-0.0190` | **`-0.0530`** | `-0.0290` | `0.0000` | `0.0000` | 
| **2020 (`v11.1 → v12`)** | `-0.0350` | **`+0.0220`** | `-0.0480` | **`-0.0840`** | `0.0000` | `0.0000` | 
| **2024 (`v15 → v16`)** | `-0.0170` | `-0.0230` | **`-0.0240`** | `-0.0160` | `0.0000` | `0.0000` | 

**Takeaway:** Factual/institutional anchors (`v2x_elecoff = 0.9960`, `v2x_suffr = 1.0000`) did not move at all. All retroactive drift originated in the three expert-coded sub-components (`v2xel_frefair`, `v2x_freexp_altinf`, `v2x_frassoc_thick`), including **opposing-sign revisions** in 2020 (`+0.0220` association vs. `-0.0840` media/alt-info).

## 3. Methodological Limitations & Caveats

1. **Vintage confounding in `earliest_v`:** `v16_minus_earliest` compares `v16` against different starting releases (`v5.0` for 2000–2012, `v6.1` for 2013 in WP2's `india_retroactive_drift.csv` [mean `-0.0453`] vs. semicolon-parsed `v6.0` in WP3's `global_retroactive_drift_summary.json` [mean `-0.04553`], `v7.0` for 2014–2016, up to `v15.0` for 2024). The replication script also emits a fixed-vintage `v16_minus_v10` column for common years.

2. **Non-identifiability from Country-Year CSVs alone:** Aggregate CSVs show *which* sub-components moved, not whether the shift came from newly recruited coder panels, threshold/DIF re-estimation, prior changes (`U(-6, 6)` → `N(0, 6)` in `v15 → v16`), or posterior draw aggregation.

3. **HPD check nuance:** `outside_prev_hpd` checks whether the new point estimate falls outside the *prior* release's 68% HPD interval (`lo`, `hi`); it is a shock flag, not a formal equivalence test.

## 4. How to Reproduce & Publish

1. **Run the script from your repository root:**

   ```bash
   python3 scripts/wp2_longitudinal/audit_vdem_cross_version_india.py \
     --archive-dir "$PWD/vdem-archive/extracted" \
     --v16-csv "<path-to-V-Dem-CY-Full+Others-v16.csv>" \
     --out-dir "$PWD/outputs/wp2_longitudinal"
   ```

2. **Commit only the code, report, and small summary CSVs** (keep raw `vdem-archive/` ZIPs/CSVs ignored):

   ```bash
   echo "vdem-archive/" >> .gitignore
   git add .gitignore scripts/wp2_longitudinal/audit_vdem_cross_version_india.py docs/papers/cross-version-india-audit.md outputs/wp2_longitudinal/
   git commit -m "feat: add cross-version India V-Dem audit (v5-v16) script and report"
   git push origin main
   ```

## External Archive Cross-Version Audit (v5–v16, Dec 2026)

- **Archive & Integrity**: 36 CSVs (~23.9 GB) across Core, `Full+Others`, `Other`, and Coder-Level on `<external-archive>`, verified against `vdem-archive/SHA256SUMS.txt` with overlapping sub-releases (`v11`/`v11.1`, `v6`/`v6.1`/`v6.2`, `v7`/`v7.1`) retained in `header_inventory.csv`.
- **Layer A (Country-Year Drift)**: Refreshed `header_inventory.csv` (36 unique CSVs), `india_anchor_matrix.csv` (33 deduplicated rows), `india_component_decomp.csv` (18 rows), and `india_retroactive_drift.csv` (26 rows).
- **Layer B (Coder-Level India, `country_id = 39`, 1789–terminal year)**:
  - `v9` (`2018`): 2,187 rows, 39 unique coders (8.67/yr)
  - `v10` (`2019`): 2,576 rows, 41 unique coders (10.16/yr)
  - `v11` (`2020`): 4,280 rows, 32 unique coders (12.54/yr)
  - `v11.1` (`2020`): 4,280 rows, 32 unique coders (12.54/yr)
  - `v12` (`2021`): 4,430 rows, 32 unique coders (13.07/yr)
  - `v13` (`2022`): 7,211 rows, 47 unique coders (15.99/yr)
  - `v14` (`2023`): 6,786 rows, 40 unique coders (13.80/yr)
  - `v15` (`2024`): 5,547 rows, 40 unique coders (11.15/yr)
  - `v16` (`2025`): 6,434 rows, 40 unique coders (12.93/yr)
  - **Self-reported confidence (`*_conf`)**: Populated across `v9–v16` (`v2csprtcpt_conf;v2juhcind_conf;v2mecenefm_conf;v2psoppaut_conf`, 4 focus indicators). `v11` and `v11.1` share an identical SHA-256 hash.
- **Layer C (`Other` Schemas)**: Inventoried in `outputs/wp2_longitudinal/layer_c_other_check.csv`; flag `V-Dem-DS-CY+Others-v6.csv` for manual schema inspection.
- **Figures**: `images/wp2/wp2_fig1_india_country_year_drift.png`, `images/wp2/wp2_fig2_india_component_decomp.png`, and `images/wp2/wp2_fig3_india_coder_spread.png` generated and verified.

### Coverage & Schema Note: `outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv`
* **Observed span:** `5,696` data rows (5,697 lines) from `1789` to `2025` (`year`) across 8 deduplicated releases (`v9.0`–`v16.0`, excluding duplicate `v11.1`).
* **1789–1799 slice:** Restricted to 2 indicators (`v2csprtcpt`, `v2psoppaut`) across the 8 deduplicated releases (`v9.0`–`v16.0`, excluding byte-identical `v11.1`), with 11 rows per `(indicator, version)` pair.
* **Decade plateaus:** Flat counts reflect fixed indicator-by-release grids (180 rows/decade in `1790–1890`; 390 in `1930–1990`) before expanding in `2000–2019` (555 in 2000s; 715 in 2010s).
