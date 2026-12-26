# Audit Figures & Explainers

**License:** All images in this directory are released under **CC BY-SA 4.0** (attribute Ajay Kumar / mutursprache.de and V-Dem v16, DOI: `10.23696/vdemds26`), provided no third-party non-CC BY-SA 4.0 assets are embedded.

Visual assets used in White Paper I (V-Dem v16 single-release audit) and White Paper II (V-Dem v5–v16 longitudinal audit). For detailed non-expert walkthroughs of the nine quantitative charts, see [`../docs/figure-explainers.md`](../docs/figure-explainers.md) and the release PDF `releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`.

## White Paper I — Methodological Flaw Explainers (`wp1_flaw_01`–`wp1_flaw_14`)

> Note: Captions below are provisional working drafts pending visual verification against each PNG.

* `wp1_flaw_01.png` — **Headline rank over-interpretation:** Treating a single democracy rank as an exact verdict rather than an estimate.
* `wp1_flaw_02.png` — **Thin expert panels:** Low coder counts (`nr`) leave many indicators with little statistical cushion.
* `wp1_flaw_03.png` — **Selective attrition:** Early or more favorable raters leaving can tilt long-term comparisons.
* `wp1_flaw_04.png` — **Bridge vs. local gap:** Regional bridge coders and country-only raters can disagree sharply on levels and trends.
* `wp1_flaw_05.png` — **Rating polarization:** Wide spread across the `0–4` scale undercuts claims of unified expert consensus.
* `wp1_flaw_06.png` — **Multiplicative drag:** Compounding formulas can penalize single-pillar drops more harshly than additive ones.
* `wp1_flaw_07.png` — **Benchmark divergence:** Sharp V-Dem drops can conflict with other governance or administrative indicators.
* `wp1_flaw_08.png` — **Scale & population effects:** Country size and complexity can confound raw cross-national comparisons.
* `wp1_flaw_09.png` — **Overlapping uncertainty bands:** Broad tie neighborhoods weaken claims of clean rank separation.
* `wp1_flaw_10.png` — **Sub-component opacity:** Hidden weights and aggregation choices heavily shape headline scores.
* `wp1_flaw_11.png` — **Baseline sensitivity:** Shifting start or anchor years changes how steep a decline looks.
* `wp1_flaw_12.png` — **Aggregation blind spots:** National averages can flatten uneven institutional or regional conditions.
* `wp1_flaw_13.png` — **Retroactive drift:** Later releases revising past years complicates certainty about historical turns.
* `wp1_flaw_14.png` — **Narrative amplification:** Fragile index shifts often harden into unquestioned headlines and briefs.

## White Paper I — Quantitative Charts

* `wp1_fig1_india_vdem_vs_wgi_coder_deficits.png` — India V-Dem scores vs. WGI alongside coder-deficit indicators.
* `wp1_fig2_partial_residuals_pop_gdp.png` — Partial residuals controlling for population and GDP.
* `wp1_fig3_ranks_85_120_hpd_overlap.png` — Rank comparison across 85–120 with 68% HPD uncertainty overlap.
* `wp1_fig4_bridge_vs_india_only_coders.png` — Comparison of bridge coders vs. India-only coders.
* `wp1_fig5_attrition_bias_and_polarization.png` — Coder attrition bias and polarization diagnostics.
* `wp1_fig6_multiplicative_drag_and_nr.png` — Multiplicative aggregation drag and coder-count (`nr`) context.

## White Paper II — Longitudinal Charts & Six-Panel Explainer

* `wp2_fig1_india_country_year_drift.png` — Cross-version retroactive drift for India country-year series.
* `wp2_fig2_india_component_decomp.png` — Sub-component decomposition of major release transitions.
* `wp2_fig3_india_coder_spread.png` — Cross-version coder-level dispersion for India.
* `wp2_flaws_six_panel_20261224.jpeg` — Six-panel infographic summarizing White Paper II longitudinal patterns.

*File note:* Quantitative charts in this folder are stored as `.png` files; the WP2 six-panel infographic is `.jpeg`.

<!-- WP3_IMAGES_README_START -->
## White Paper III — Global & Ten-Year Democracy Reports Audit Figures (Dec 2026)

| File | Paper | Generator Script | Description |
| :--- | :--- | :--- | :--- |
| `wp3_fig1_global_retroactive_drift.png` | WP3 Fig 1 | `scripts/wp3_make_figures.py` | Regional asymmetry & fixed-year trajectories of global retroactive downward drift across 179 polities (`v5–v16`, sign test $p = 8.24 	imes 10^{-247}$). |
| `wp3_fig2_row_rewrites_and_india.png` | WP3 Fig 2 | `scripts/wp3_make_figures.py` | India's retroactively rewritten `RoW` vintage matrix (`v8–v16`) and the erased DR 2020 global autocracy majority (`354` tier flips / `187` binary flips). |
| `wp3_fig3_copi_sensitivity_dashboard.png` | WP3 Fig 3 | `scripts/wp3_make_figures.py` | Replication of the four Co-PIs' dissent on `v16`: India's `63.1%` share of global democratic population drop & `68% HPD` vs. `95% CI` significance counts. |
| `wp3_fig4_global_coder_neff_and_bridges.png` | WP3 Fig 4 | `scripts/wp3_make_figures.py` | Worldwide effective sample collapse (`92.2%` judicial `Kish N_eff < 5`) and cross-regional active bridge shares across 18 G20 & top-populous nations (`v16`, 824,711 rows). |
| `wp3_fig5_conf_polarization_and_sd_bug.png` | WP3 Fig 5 | `scripts/wp3_make_figures.py` | 10-polity Confidence–Polarization Paradox (`India SD = 1.11` vs. `Sweden 0.10`) and the 6-year upstream CSV Popoviciu SD violation (`v2xdl_delib_sd > 0.50` for `179/179` countries, `v9–v14`). |
| `wp3_fig6_rhetoric_and_defect_timeline.png` | WP3 Fig 6 | `scripts/wp3_make_figures.py` | Ten-year rhetorical escalation (`5.89×` alarmist surge across 295,396 words), 4-stage disclaimer split, and forensic defect matrix (`DR 2017–2026`). |
| `wp3_card_01.png` – `wp3_card_08.png` | WP3 Appendix A | `scripts/wp3_make_appendix_cards.py` | Eight programmatic WP1-style public-explainer infographic plates summarizing Patterns #1–#8 of White Paper III. |
<!-- WP3_IMAGES_README_END -->
