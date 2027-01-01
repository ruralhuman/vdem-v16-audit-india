# Audit Notes & Script Edge Cases

This document records the methodological routing rules, upstream documentation fixes, and defensive guards used across the scripts in `scripts/`.

## Year-Routing Rule (`2024` vs. `2025`)

* **Election-day indicators (`v2el*`, excluding annual EMB items `v2elembaut` and `v2elembcap`):** Routed to `2024` (and `2014` baselines where applicable) in `audit_vdem_coder_level.py`, `audit_vdem_coder_cohorts_confidence.py`, and `audit_vdem_beta_weights.py` so comparisons align with India's 2024 general-election coding window rather than non-election `2025` carry-forwards.
* **EMB autonomy/capacity (`v2elembaut`, `v2elembcap`) and annual indicators:** Routed to `2025` (with `2013` baselines where applicable) because `v2elembaut` follows the annual panel cadence rather than the election-day routing branch.

## Variable Name & Convergence Fixes

* **V-Dem v16 typo correction (`v2psprinks` → `v2psprlnks`):** In `audit_vdem_v16_deep.py`, `UNCONVERGED_V16` normalizes the V-Dem Cautionary Notes typo `v2psprinks` to the actual dataset column name `v2psprlnks` so the variable is not silently dropped during column filtering.

## Defensive Guards & Subsetted Extracts

* **`get_india_year_row()` guard:** In `audit_vdem_v16_deep.py`, baseline lookups for `2013` and `2014` go through `get_india_year_row(ts_df, target_year)` and use a boolean `use_2014_ref` flag so subsetted, truncated, or missing-year CSV extracts log a warning and return `NaN` instead of raising an `IndexError` on `.iloc[0]`.

## Coverage & Schema Quirks

* **`outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` (`1789–2025`):** Contains `5,696` data rows across 8 deduplicated releases (`v9.0–v16.0`, excluding byte-identical `v11.1`) and is **not** empty in the late 1700s—`1789–1799` is limited to `v2csprtcpt` and `v2psoppaut` (11 rows per indicator/version). Flat decade row counts (`180` in `1790–1890`, `390` in `1930–1990`) reflect fixed indicator-by-release grids rather than missing late-18th-century records.
