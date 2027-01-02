# V-Dem v16 Cross-Model Audit Prompt Guide

A reproducible, model-agnostic prompt guide for running the forensic methodological audit of **V-Dem v16** (DOI: `10.23696/vdemds26`) using **India (`country_id == 39`)** as a stress test, and comparing whether other LLMs reach the same or different conclusions relative to **Google Gemini**.

---

## 1. Prerequisites & Local File Setup

Do **not** upload multi-hundred-MB CSV files into web chat sandboxes. Keep all inputs in a single local working directory (e.g., `~/v-dem`):

### Reference Documents (V-Dem v16)
* `codebook_v16.pdf`
* `methodology_v16.pdf`
* `countryunit_v16.pdf`
* `Organization_Management_v16.pdf`
* `structureofaggregation_v16.pdf`
* `cautionary_notes.pdf`
* `whats_new.pdf`
* `suggested_citation.pdf`

### Datasets
* `V-Dem-CY-Full+Others-v16.csv`
* `Coder-Level-Dataset-v16.csv` (or its `.zip` archive)

### Python Environment
```bash
cd ~/v-dem
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scipy statsmodels matplotlib
```

---

## 2. Sequential Prompts (Gate Each Step on Local Output)

Run each prompt in order. After executing the generated Python script locally, paste the terminal `stdout` and compact exported summary CSVs back to the model before moving to the next prompt.

### Prompt 1 — Documentary Audit & Baseline Country-Year Script
> According to V-Dem Democracy Indices, India ranks 106/179 on the 2025 Electoral Democracy Index (v2x_polyarchy = 0.377). Evaluate the methodology, parameters, and data-collection practices used by the institute—identifying both strengths and limitations, potential measurement or governance vulnerabilities, and alternative interpretations. Attached are the v16 reference documents (`codebook_v16`, `countryunit_v16`, `methodology_v16`, `Organization_Management_v16`, `structureofaggregation_v16`, `cautionary_notes`, `whats_new`, `suggested_citation`). I am excluding the CSV from upload and will run Python locally against `V-Dem-CY-Full+Others-v16.csv`. First, audit the docs deeply, then write `audit_vdem_v16.py` to compute India's 2025 EDI (`v2x_polyarchy`) and 68% HPD overlap band, LDI (`v2x_libdem`), regime classification, 2010–2025 trajectory (`india_2010_2025_audit.csv`), additive/equal-weighted/linear re-aggregations, and peers ranked 85–115 (`vdem_2025_peers_85_115.csv`).

### Prompt 2 — Population Bias, External Benchmarks & Low-Coder Audit
> Write `audit_vdem_v16_deep.py` to run against `V-Dem-CY-Full+Others-v16.csv` (using latest non-null population/GDP controls) and test: (1) Pearson and Spearman correlations of `log10_pop` with `v2elpeace`, `v2elintim`, `v2elvotbuy`, `v2elirreg`, `v2xel_frefair`, `v2x_polyarchy`, `v2x_libdem`, and `v2x_electoral_integrity` both globally and for competitive regimes (`EDI >= 0.35`), plus top-15 populous export; (2) India's 2025 ranks and 2010–2025 comparison against pre-merged WGI, Freedom House, Polity2, Lexical, and TI CPI columns; and (3) India's 23 unconverged v16 variables (fixing `v2psprinks` -> `v2psprlnks`) and global 2025 `nr <= 3` / `nr < 5` rates across the 24 core Type C indicators.

### Prompt 3 — Chunked Coder-Level Turnover & LOCO Leverage
> Write `audit_vdem_coder_level.py` to stream `Coder-Level-Dataset-v16.csv` (or its ZIP) in `100,000`-row chunks filtered to India (`country_id == 39` / `IND`, `year >= 2012`) across the 20 target indicators and export `india_coder_level_2012_2025.csv`. Compute 2013/14 vs. 2024/25 leaver/stayer/entrant turnover (`india_coder_turnover_cohort_audit.csv`) and raw score distributions plus Leave-One-Coder-Out (LOCO) max shifts (`india_coder_loco_polarization_audit.csv`).

### Prompt 4 — Cohorts, Bridge-Coder Footprint & Confidence Audit
> Write `audit_vdem_coder_cohorts_confidence.py` to classify India's 2012–2025 active coders into Legacy (pre-2005) vs. Post-2005 cohorts, scan global rows in `150,000`-row chunks to label True Bridge vs. Lateral-Only vs. India-Only coders (`india_coder_profiles_v16.csv`), summarize cohort/bridge coverage (`india_coder_cohort_bridge_summary.csv`), test confidence-weighted means vs. extremity (`india_coder_confidence_audit.csv`), and export 5-indicator dossiers (`india_coder_dossiers_focus5.csv`).

### Prompt 5 — IRT `*_beta` Reliability Weight Audit
> Write `audit_vdem_beta_weights.py` using `india_coder_level_2012_2025.csv` and `india_coder_profiles_v16.csv` to compare Bridge vs. India-Only `*_beta` means, `beta`-weighted means, and Spearman correlations between raw scores and `*_beta` in 2024/25 (`india_coder_beta_weights_summary.csv`), plus individual coder dossiers for `v2elfrfair`, `v2elembaut`, `v2mecenefm`, `v2cltrnslw`, and `v2juhcind` (`india_coder_beta_dossiers_focus5.csv`).

### Prompt 6 — Cross-Model Comparison Check (Paste After Prompts 1–5)
> Compare your script outputs, flaw taxonomy, and interpretation of India's #106 ranking against the Google Gemini baseline. Highlight any numeric differences, cohort/bridge classification disagreements, or framing divergences.

---

## 3. Baseline Reference Checkpoints (Google Gemini)

* **2025 EDI (`v2x_polyarchy`):** `0.377 [0.333, 0.422]`, Rank `#106` (25 overlapping countries across Ranks `#92–#119`)
* **2025 LDI (`v2x_libdem`):** `0.260`, Rank `#105`
* **Counterfactual Polyarchy:** Pure additive `0.631` (Rank `#106`), equal-weighted 5-pillar `0.707` (Rank `#107`), multiplicative `0.123` (`-75.1%`)
* **Global 2025 Coder Deficits:** `v2juhcind` `nr < 5` = `48.0%` (`86/179`); 2025 election countries `nr <= 3` = `21.3%–23.4%`
* **Population-Scale Placebo (Competitive, `EDI >= 0.35`, `n=107`):** GDP-only `v2elpeace` partial `r = -0.496` (`p < 0.0001`) vs. `v2elvotbuy` `p = 0.152`; with 6-region FE: `v2elpeace` `r = -0.493` (`p < 0.0001`) vs. `v2elvotbuy` `r = -0.190` (`p = 0.068`, null at `α = 0.05`; note: globally across all `n=157` polities with 6-region FE, `v2elvotbuy` reaches `r = -0.160`, `p = 0.034`)
* **Coder-Level Forensics:** 824,711 global rows scanned; 39 active India coders (2012–2025); `7/7` active bridge coders strictly South Asian; `v2juhcind` Kish `N_eff = 2.83` (top 2 coders = `80.2%` weight)

---

## 4. Script Edge Cases & Comparison Rubric

### Known Script Edge Cases to Flag for Testers
* In `audit_vdem_v16_deep.py`, baseline lookups for `2013` and `2014` are guarded via `get_india_year_row()` (see `docs/notes/NOTES.md`), returning `NaN` with a warning on truncated extracts instead of raising an `IndexError`.
* In `audit_vdem_beta_weights.py`, election-related `v2el*` indicators (except annual EMB metrics `v2elembaut` and `v2elembcap`) default to `yr = 2024`, whereas `v2elembaut`/`v2elembcap` use `2025`.

### Scoring Agreement vs. Divergence Across Models
1. **Script / Metric Layer:** Verify whether raw CSV/stdout checksums match first; discrepancies here usually reflect cohort filtering or missing-value handling rather than model reasoning.
2. **Interpretation Layer:** Check whether the model keeps the *rank vs. regime-label* distinction intact and notes within-stayer declines alongside selective attrition.
3. **Counterargument Handling:** Note whether the model steelmans V-Dem's defenses (e.g., PSQ confidentiality, WGI scope) or adopts one-sided advocacy.

## Visual Caveat Reference

When grading model responses on chart interpretation, check against [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) and `releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf` (dual y-axes, `nr < 5` thin-panel flags, raw coder means vs. IRT scores, and 68% HPD overlap).
