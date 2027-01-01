# Audit Figures & Explainers

**License:** All images in this directory are released under **CC BY-SA 4.0** (attribute Ajay Kumar / mutursprache.de and V-Dem v16, DOI: `10.23696/vdemds26`), provided no third-party non-CC BY-SA 4.0 assets are embedded.

Visual assets used across the V-Dem Audit Trilogy (White Papers I, II & III). For detailed non-expert walkthroughs of all fifteen quantitative charts (and see `../images/cross_study/` for the cross-study editorial plates), see [`../docs/explainers/figure-explainers.md`](../docs/explainers/figure-explainers.md) and the release PDF `releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`.

## White Paper I — Methodological Flaw Explainers (`wp1_flaw_01`–`wp1_flaw_14`)

Verified 14-plate public-explainer series matching White Paper I (`Table 2.1` & `Appendix A`):

* `wp1/wp1_flaw_01.png` — **Flaw #1 · The Empty Judge's Table (`*_nr` Floor Breach):** Up to `48.0%` of countries fall below V-Dem's 5-coder assumption on High Courts and `21.3%–23.4%` of 2025 election countries violate the `≤ 3` "do not use" floor.
* `wp1/wp1_flaw_02.png` — **Flaw #2 · The Restaurant Where Only Critics Stayed (Selective Attrition):** India's active panel shrank `48.2%` (`2013/14–2024/25`); departing coders rated India higher at baseline on `13/20` core indicators (`+0.86` on Elections).
* `wp1/wp1_flaw_03.png` — **Flaw #3 · The "Expert Consensus" That Doesn't Exist (Polarization & LOCO):** Raw ratings span the full `0–4` scale (`2-2-2-2` deadlock on Media Censorship; dropping one anonymous coder swings 5-coder panels up to `±0.50`).
* `wp1/wp1_flaw_04.png` — **Flaw #4 · The "South Asian Silo" (Broken Cross-Regional Calibration):** `7/7` active India bridge coders link exclusively to South Asian neighbors; zero active coders bridge to OECD, European, East Asian, or Latin American peers.
* `wp1/wp1_flaw_05.png` — **Flaw #5 · The Single-Country Echo Chamber (Bridge vs. India-Only Schism):** Bridge coders rate India `+1.14` to `+2.17` higher on `4/5` core indicators (`EMB` autonomy is the lone exception at `-0.57`), while a 3-coder Post-2005 India-Only clique drives harsh scores across multiple pillars.
* `wp1/wp1_flaw_06.png` — **Flaw #6 · The Hidden Volume Knobs (`*_beta` & Kish `N_eff` Collapse):** Unequal IRT weights collapse India's 5 High Court coders to `Kish N_eff = 2.83` (`2` coders = `80.2%` weight) and grant uncalibrated India-Only coders higher mean `*_beta` in `14/20` indicators.
* `wp1/wp1_flaw_07.png` — **Flaw #7 · The English-Only Ivory Tower (Recruitment Homogeneity):** `85%` academics (`75%` PhDs), `81%` English-only, zero South Asian survey languages or Regional Centers, and `100%` withheld Post-Survey Questionnaire (`PSQ`) metadata.
* `wp1/wp1_flaw_08.png` — **Flaw #8 · Unfinished Math (23 Unconverged `v16` Variables):** `23` variables failed Gelman-Rubin convergence—including `v2cltrnslw`, `v2elrgstry`, `v2exdjcbhg`, and `2/3` Egalitarian Democracy pillars—yet feed straight into headline ranks and `RoW`.
* `wp1/wp1_flaw_09.png` — **Flaw #9 · The Blurry Photo Finish (False Precision & 28-Rank Tie Band):** India (`#106`, `0.377 [0.333, 0.422]`) overlaps `25` countries across Ranks `#92–#119` (`68%` HPD; `95%` simulation span `#92–#120`).
* `wp1/wp1_flaw_10.png` — **Flaw #10 · Moving Goalposts, Impossible Math & Sloppy QA:** Static-ruler threshold assumption, hindsight UI revisions, BFA Heywood cases (`>1.00` uniqueness: `v2lgfunds = 3.052`, `v2lginvstp = 2.527`, `v2cafres = 1.175`), and v16 manual slips (`68%` vs. `70%` HPD, ghost Appendix F).
* `wp1/wp1_flaw_11.png` — **Flaw #11 · The Built-In Penalty Against Big Countries (Population-Scale Placebo):** Under unified HC3 OLS controlling for `log10(GDP/cap)` & 6-region FE (`EDI >= 0.35`, `n=107`), absolute-count `v2elpeace` shows partial `r = -0.493` (`p < 0.0001`), while proportionally worded `v2elvotbuy` passes at `α = 0.05` (`r = -0.190, p = 0.068`; GDP-only `r = -0.141, p = 0.152`; note: across all `n=157` polities with 6-region FE, `v2elvotbuy` is `r = -0.160, p = 0.034`).
* `wp1/wp1_flaw_12.png` — **Flaw #12 · The Multiplying Report Card Cliff (`v2x_mpi` & `^1.585`):** Additive Polyarchy (`0.631`) and equal 5-pillar mean (`0.707`) stay above `0.50`, while multiplicative `v2x_mpi` (`0.123`) drags India below the binary "Electoral Autocracy" cliff.
* `wp1/wp1_flaw_13.png` — **Flaw #13 · The Scoreboard That Ignores the Game (Electoral Outcomes & Stale Inputs):** Excludes turnout and India's 2024 coalition seat-share shift (`55.8% → 44.2%`), stitches `158` colonial years into `*_stock`, and bundles stale `v12` school-curriculum inputs.
* `wp1/wp1_flaw_14.png` — **Flaw #14 · When Reality Contradicts the Ranking (Benchmark Divergence & Peers):** Pre-merged legacy World Bank `WGI`, `TI CPI`, Freedom House `PR`, and Lexical Index moved up or held steady (`2013–2024`), while `11/21` higher-ranked peers score lower on Clean Elections.

## White Paper I — Quantitative Charts

* `wp1/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png` — India V-Dem scores vs. WGI alongside coder-deficit indicators.
* `wp1/wp1_fig2_partial_residuals_pop_gdp.png` — Partial residuals controlling for population and GDP.
* `wp1/wp1_fig3_ranks_85_120_hpd_overlap.png` — Rank comparison across 85–120 with 68% HPD uncertainty overlap.
* `wp1/wp1_fig4_bridge_vs_india_only_coders.png` — Comparison of bridge coders vs. India-only coders.
* `wp1/wp1_fig5_attrition_bias_and_polarization.png` — Coder attrition bias and polarization diagnostics.
* `wp1/wp1_fig6_multiplicative_drag_and_nr.png` — Multiplicative aggregation drag and coder-count (`nr`) context.

## White Paper II — Longitudinal Charts & Six-Panel Explainer

* `wp2/wp2_fig1_india_country_year_drift.png` — Cross-version retroactive drift for India country-year series.
* `wp2/wp2_fig2_india_component_decomp.png` — Sub-component decomposition of major release transitions.
* `wp2/wp2_fig3_india_coder_spread.png` — Cross-version coder-level dispersion for India.
* `wp2/wp2_flaws_six_panel_20261224.jpeg` — Six-panel infographic summarizing White Paper II longitudinal patterns.

*File note:* Quantitative charts in this folder are stored as `.png` files; the WP2 six-panel infographic is `.jpeg`.

<!-- WP3_IMAGES_README_START -->
## White Paper III — Global & Ten-Year Democracy Reports Audit Figures (Dec 2026)

| File | Paper | Generator Script | Description |
| :--- | :--- | :--- | :--- |
| `wp3/wp3_fig1_global_retroactive_drift.png` | WP3 Fig 1 | `scripts/wp3_global_reports/wp3_make_figures.py` | Regional asymmetry & fixed-year trajectories of global retroactive downward drift across 179 polities (`v5–v16`, country-level sign test `153/179`, $p = 4.32 \times 10^{-23}$). |
| `wp3/wp3_fig2_row_rewrites_and_india.png` | WP3 Fig 2 | `scripts/wp3_global_reports/wp3_make_figures.py` | India's retroactively rewritten `RoW` vintage matrix (`v8–v16`) and the erased DR 2020 global autocracy majority (`354` tier flips / `187` binary flips). |
| `wp3/wp3_fig3_copi_sensitivity_dashboard.png` | WP3 Fig 3 | `scripts/wp3_global_reports/wp3_make_figures.py` | Replication of the four Co-PIs' dissent on `v16`: India's `63.1%` share of global democratic population drop & `68% HPD` vs. `95% CI` significance counts. |
| `wp3/wp3_fig4_global_coder_neff_and_bridges.png` | WP3 Fig 4 | `scripts/wp3_global_reports/wp3_make_figures.py` | Worldwide effective sample collapse (`92.2%` judicial `Kish N_eff < 5`) and cross-regional active bridge shares across 18 G20 & top-populous nations (`v16`, 824,711 rows). |
| `wp3/wp3_fig5_conf_polarization_and_sd_bug.png` | WP3 Fig 5 | `scripts/wp3_global_reports/wp3_make_figures.py` | 10-polity Confidence–Polarization Paradox (`India SD = 1.11` vs. `Sweden 0.10`) and the 6-year upstream CSV Popoviciu SD violation (`v2xdl_delib_sd > 0.50` for `179/179` countries and `113,523/113,523` all-year cells, `v9–v14`). |
| `wp3/wp3_fig6_rhetoric_and_defect_timeline.png` | WP3 Fig 6 | `scripts/wp3_global_reports/wp3_make_figures.py` | Ten-year rhetorical escalation (`5.89×` alarmist surge across 295,396 words), 4-stage disclaimer split, and forensic defect matrix (`DR 2017–2026`). |
| `wp3/wp3_card_01.png` – `wp3/wp3_card_08.png` | WP3 Appendix A | `scripts/wp3_global_reports/wp3_make_appendix_cards.py` | Eight programmatic WP1-style public-explainer infographic plates summarizing Patterns #1–#8 of White Paper III. |
<!-- WP3_IMAGES_README_END -->
