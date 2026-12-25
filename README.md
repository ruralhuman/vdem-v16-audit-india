# V-Dem v16 Forensic Methodological Audit (India Stress Test)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)

Open-science replication repository for the methodological audit of the **Varieties of Democracy (V-Dem) v16** release (March 2026; DOI: `10.23696/vdemds26`), using the **Republic of India (`country_id == 39`, `country_text_id = IND`)** as a stress test and providing a gated prompt workflow for cross-model LLM comparison against **Google Gemini 4 Neon**.

* **Companion Article:** [India Ranked #106? Why V-Dem's Democracy Score Fails Basic Measurement Science](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/) (*mutursprache.de*, ISSN `3056-6541`)

* **White Paper II Article:** [When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)](https://mutursprache.de/2026/when-history-keeps-moving-downward-a-cross-version-longitudinal-audit-of-v-dem-v5-v16/) (*mutursprache.de*, ISSN `3056-6541`)

* **Published White Paper I (57-page PDF):** `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` (host/release separately or via GitHub Releases if large)

* **Second White Paper (v5–v16 Longitudinal Audit, Dec 2026):** *When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)* — audits 36 official V-Dem CSV archives (~23.9 GB) across Layers A–C (unidirectional retroactive downward drift, sub-component decomposition, `v9–v16` coder-level churn and `*_conf` reliability, and legacy archive/schema quirks), with a public-explainer companion appendix (`Appendix A`).

## Repository Structure

```text
.
├── README.md                                     # Project overview, setup, and licensing
├── PromptGuide.md                                # Gated 6-prompt cross-model replication guide
├── requirements.txt                              # Python package dependencies
├── SHA256SUMS.txt                                # Release artifact checksum manifest
├── docs/
│   ├── cross-version-india-audit.md              # Cross-version v5-v16 longitudinal audit report
│   └── cross_version_outputs/
│       ├── archive_full_inventory.csv            # 36-CSV archive inventory
│       ├── header_inventory.csv                  # 37-release header & column audit
│       ├── india_anchor_matrix.csv               # 62 anchor-year transition & HPD checks
│       ├── india_component_decomp.csv            # Sub-component decomposition of major jumps
│       └── india_retroactive_drift.csv           # 2000-2025 retroactive drift series
├── scripts/
│   ├── audit_vdem_cross_version_india.py         # Layer A/C cross-version v5-v16 audit script
│   ├── audit_vdem_coder_level_v9_v16.py          # Layer B chunked v9-v16 coder-level audit
│   ├── audit_vdem_v16.py                         # Baseline CY audit, HPD overlap, counterfactuals & peers
│   ├── audit_vdem_v16_deep.py                    # Population-scale correlations, benchmarks & low-coder audit
│   ├── audit_vdem_coder_level.py                 # Chunked coder-level extract, turnover & LOCO leverage
│   ├── audit_vdem_coder_cohorts_confidence.py    # Cohort classification, bridge footprint & confidence audit
│   └── audit_vdem_beta_weights.py                # IRT *_beta reliability weights & focus-5 dossiers
├── outputs/
│   ├── india_coder_level_v9_v16_summary.csv      # v9-v16 coder panel & *_conf summary
│   ├── india_coder_level_yearly_counts.csv       # Yearly India coder-date counts
│   ├── india_coder_level_indicator_spread.csv    # 1789-2025 spread (1789-1799: 2 indicators, v9-v16)
│   ├── india_coder_level_2012_2025.csv           # v16 modern India coder-level extract
│   ├── india_2010_2025_audit.csv                 # 2010-2025 India trajectory audit
│   ├── india_2010_2025_benchmarks.csv            # External benchmark comparisons
│   ├── india_unconverged_v16_audit.csv           # 23 unconverged v16 variables
│   ├── vdem_2025_global_low_coder_audit.csv      # Global nr <= 3 / nr < 5 audit
│   ├── vdem_2025_peers_85_115.csv                # Ranks 85-115 peer table
│   ├── vdem_2025_top15_populous.csv              # Top-15 populous countries export
│   └── layer_c_other_check.csv                   # Legacy archive delimiter & schema check
└── images/
    ├── README.md                                 # Descriptions & provenance for all figures
    ├── wp1_flaw_01.png                           # White Paper I flaw explainer 1
    ├── wp1_flaw_02.png                           # White Paper I flaw explainer 2
    ├── wp1_flaw_03.png                           # White Paper I flaw explainer 3
    ├── wp1_flaw_04.png                           # White Paper I flaw explainer 4
    ├── wp1_flaw_05.png                           # White Paper I flaw explainer 5
    ├── wp1_flaw_06.png                           # White Paper I flaw explainer 6
    ├── wp1_flaw_07.png                           # White Paper I flaw explainer 7
    ├── wp1_flaw_08.png                           # White Paper I flaw explainer 8
    ├── wp1_flaw_09.png                           # White Paper I flaw explainer 9
    ├── wp1_flaw_10.png                           # White Paper I flaw explainer 10
    ├── wp1_flaw_11.png                           # White Paper I flaw explainer 11
    ├── wp1_flaw_12.png                           # White Paper I flaw explainer 12
    ├── wp1_flaw_13.png                           # White Paper I flaw explainer 13
    ├── wp1_flaw_14.png                           # White Paper I flaw explainer 14
    ├── wp1_fig1_india_vdem_vs_wgi_coder_deficits.png # WP1: V-Dem vs. WGI & coder deficits
    ├── wp1_fig2_partial_residuals_pop_gdp.png    # WP1: Partial residuals (pop & GDP)
    ├── wp1_fig3_ranks_85_120_hpd_overlap.png     # WP1: Ranks 85-120 & 68% HPD overlap
    ├── wp1_fig4_bridge_vs_india_only_coders.png  # WP1: Bridge vs. India-only coders
    ├── wp1_fig5_attrition_bias_and_polarization.png # WP1: Attrition bias & polarization
    ├── wp1_fig6_multiplicative_drag_and_nr.png   # WP1: Multiplicative drag & nr context
    ├── wp2_fig1_india_country_year_drift.png     # WP2: Country-year retroactive drift
    ├── wp2_fig2_india_component_decomp.png       # WP2: Sub-component jump decomposition
    ├── wp2_fig3_india_coder_spread.png           # WP2: Coder-level dispersion series
    └── wp2_flaws_six_panel_20261224.jpeg         # White Paper II six-panel infographic
```

> Private local run logs and raw V-Dem archive bundles (`vdem-archive/`) are excluded from Git tracking.

## Visual Gallery

| Figure | Paper | Summary |
| :--- | :--- | :--- |
| ![WP1 Fig 1](images/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png) | WP1 | India V-Dem scores vs. WGI alongside coder-deficit indicators |
| ![WP1 Fig 2](images/wp1_fig2_partial_residuals_pop_gdp.png) | WP1 | Partial residuals controlling for population and GDP |
| ![WP1 Fig 3](images/wp1_fig3_ranks_85_120_hpd_overlap.png) | WP1 | Rank comparison across 85–120 with 68% HPD uncertainty overlap |
| ![WP1 Fig 4](images/wp1_fig4_bridge_vs_india_only_coders.png) | WP1 | Bridge coders vs. India-only coders comparison |
| ![WP1 Fig 5](images/wp1_fig5_attrition_bias_and_polarization.png) | WP1 | Coder attrition bias and polarization diagnostics |
| ![WP1 Fig 6](images/wp1_fig6_multiplicative_drag_and_nr.png) | WP1 | Multiplicative aggregation drag and coder-count (`nr`) context |
| ![WP2 Fig 1](images/wp2_fig1_india_country_year_drift.png) | WP2 | Cross-version retroactive drift for India country-year series |
| ![WP2 Fig 2](images/wp2_fig2_india_component_decomp.png) | WP2 | Sub-component decomposition of major release transitions |
| ![WP2 Fig 3](images/wp2_fig3_india_coder_spread.png) | WP2 | Cross-version coder-level dispersion for India |
| ![WP1 Flaw 01](images/wp1_flaw_01.png) | WP1 | Explainer card for Flaw 1 |
| ![WP1 Flaw 02](images/wp1_flaw_02.png) | WP1 | Explainer card for Flaw 2 |
| ![WP1 Flaw 03](images/wp1_flaw_03.png) | WP1 | Explainer card for Flaw 3 |
| ![WP1 Flaw 04](images/wp1_flaw_04.png) | WP1 | Explainer card for Flaw 4 |
| ![WP1 Flaw 05](images/wp1_flaw_05.png) | WP1 | Explainer card for Flaw 5 |
| ![WP1 Flaw 06](images/wp1_flaw_06.png) | WP1 | Explainer card for Flaw 6 |
| ![WP1 Flaw 07](images/wp1_flaw_07.png) | WP1 | Explainer card for Flaw 7 |
| ![WP1 Flaw 08](images/wp1_flaw_08.png) | WP1 | Explainer card for Flaw 8 |
| ![WP1 Flaw 09](images/wp1_flaw_09.png) | WP1 | Explainer card for Flaw 9 |
| ![WP1 Flaw 10](images/wp1_flaw_10.png) | WP1 | Explainer card for Flaw 10 |
| ![WP1 Flaw 11](images/wp1_flaw_11.png) | WP1 | Explainer card for Flaw 11 |
| ![WP1 Flaw 12](images/wp1_flaw_12.png) | WP1 | Explainer card for Flaw 12 |
| ![WP1 Flaw 13](images/wp1_flaw_13.png) | WP1 | Explainer card for Flaw 13 |
| ![WP1 Flaw 14](images/wp1_flaw_14.png) | WP1 | Explainer card for Flaw 14 |
| ![WP2 Appendix Six-Panel Infographic](images/wp2_flaws_six_panel_20261224.jpeg) | WP2 (Appendix A) | Six-panel infographic summarizing WP2 longitudinal patterns |

## Figure Explainers

Detailed, non-expert explainers for the quantitative figures from White Paper I (V-Dem v16 single-release audit) and White Paper II (V-Dem v5–v16 longitudinal audit), including axis definitions, panel-by-panel readings, and methodological caveats.

### WP1 Fig 1 — `wp1_fig1_india_vdem_vs_wgi_coder_deficits.png` (V-Dem Collapse vs. World Bank WGI & Coder-Count Deficits)

Pairs two side-by-side charts to argue that V-Dem’s steep downgrade of India does not match other major governance benchmarks (Panel A), and that that downgrade happens inside a global system where a large share of countries are rated by very small expert panels (Panel B).

* **Panel A — India’s V-Dem Drop vs. World Bank Governance Scores (2010–2024):** A divergence chart comparing two different scorecards for India over the same 15-year window. On the left axis (`0.30` to `0.75`), V-Dem’s electoral democracy score (`v2x_polyarchy`, dashed orange squares) starts around `0.67` in 2010–2011, drops sharply after 2014, and levels off near `0.38–0.40` in the early 2020s; rule of law (`v2x_rule`, solid red circles) tracks closely around `0.60–0.61` through 2014 before sliding to `~0.41` by 2023–2024. On the right axis (`-0.6` to `+0.6`), World Bank WGI Government Effectiveness (`e_wbgi_gee`, green diamonds) moves in the opposite direction—climbing from roughly `-0.1` in 2010 to `~0.4–0.5` after 2015, dipping slightly around 2021, and staying near `0.4` through 2024. Rule of Law (`e_wbgi_rle`, dark blue triangles) dips modestly from `~0.05` to `~-0.25` around 2021 before rebounding toward `0.0`, and Corruption Control (`e_wbgi_cce`, dotted teal downward triangles) improves from `~-0.45` in 2011–2012 to `~-0.3` in 2023–2024. Because Panel A uses a dual y-axis with two different scales stacked on one plot, visual slopes can be easy to over-interpret unless you check each side’s scale.
* **Panel B — Global 2025 Coder-Count Deficits:** Horizontal bars show the percentage of coded countries in 2025 falling short of V-Dem’s typical coder-count expectations. The combined amber/yellow plus dark-red bar marks countries below the 5-coder assumption (`nr < 5`), and the dark-red segment marks countries crossing a stricter "do not use" / very-thin-panel threshold (`nr <= 3`). High Court Independence (`n = 179`) has the largest deficit at `48.0%` (`11.2%` at `<= 3`), followed by election-subset items such as Electoral Violence (`42.6%`, `21.3%` at `<= 3`) and Vote Buying (`40.4%`, `23.4%` at `<= 3`), while Media Censorship (`36.9%`) and Barriers to Parties (`29.6%`) are lower yet still substantial.

### WP1 Fig 2 — `wp1_fig2_partial_residuals_pop_gdp.png` (Partial Residuals for Population & GDP)

Tests whether a country’s population size is associated with lower V-Dem scores after accounting for GDP per capita. Each dot is a country plotted on residualized axes ("what is left over after subtracting out GDP per capita"): the horizontal axis shows population surprise (further right means larger population than income alone predicts; near `0` means typical for income, like Denmark, Sweden, and Switzerland), and the vertical axis shows V-Dem score surprise (above `0` means higher than expected; below `0` means lower than expected). The red line is the OLS trendline.

* **Panel A — Electoral Violence (`v2elpeace`) vs. Population (`n = 157`):** Shows a clear downward slope (`OLS slope = -0.484`, `HC3 p < 0.0001`, `partial r = -0.388`). Populous countries cluster on the right and mostly below the line, with India far to the right around `-1.1` to `-1.2` and Mexico even lower vertically.
* **Panel B — Electoral Democracy (`v2x_polyarchy`) vs. Population (`n = 171`):** Shows a gentler but statistically detectable downward slope (`OLS slope = -0.070`, `HC3 p = 0.0011`, `partial r = -0.228`). China sits far right and well below the line (`~-0.48`), India sits far right slightly below zero (`~-0.08`), and Brazil stands well above the line (`~+0.27`), showing that population size does not dictate every country’s outcome.
* **Caveats:** Correlation does not prove causation or directional bias on its own (scale effects, media ecosystems, and monitoring logistics can interact), and high-leverage endpoints such as India and China pull strongly on regression lines.

### WP1 Fig 3 — `wp1_fig3_ranks_85_120_hpd_overlap.png` (League-Table Ranks & 68% HPD Overlap)

Illustrates false precision in league tables by plotting V-Dem’s 2025 Electoral Democracy Index (`v2x_polyarchy`, `0.25`–`0.65`) from rank `#85` (Fiji) down to `#120` (Türkiye), with `#106` India highlighted in a rose band and the green dashed line at `0.50` marking the Regimes of the World (RoW) cutoff. Each dot is the point estimate and each horizontal whisker is the 68% Highest Posterior Density (HPD) uncertainty interval; the shaded vertical column (`0.333`–`0.422`) is India’s band around `0.377`. The right-hand bracket shows **25 countries across ranks `#92–#119`** whose 68% intervals overlap India’s band (a 28-rank tie neighborhood). Color groups separate India (dark red), overlapping peers (blue/slate), above-cutoff countries outside India’s band (green), and non-overlapping/tied rows (grey). Overlap does not prove two countries have identical institutions—only that the model cannot cleanly separate them at 68%—and rounded scores produce ties such as `#117` (Gabon, Pakistan) and `#120` (Central African Rep., Comoros, Türkiye).

### WP1 Fig 4 — `wp1_fig4_bridge_vs_india_only_coders.png` (Bridge vs. India-Only Coders)

Compares two V-Dem coder cohorts on five core indicators: **Cross-Country Bridge Coders (South Asia)** (blue-slate, experts who also rate neighboring countries to anchor scales) versus **India-Only Coders (Uncalibrated)** (red-rust).

* **Panel A — Latest Score Level (`0–4` raw mean, 2024/2025):** Bridge coders assign higher raw means than India-only coders on 4 of 5 indicators—High Court Independence (`2.67`, `n=3` vs. `0.50`, `n=2`), Transparent Laws (`3.00`, `n=2` vs. `1.33`, `n=3`), Media Censorship (`2.33`, `n=3` vs. `1.00`, `n=5`), and Election Free & Fair (`3.14`, `n=7` vs. `2.00`, `n=7`)—while rating EMB Autonomy lower (`1.00`, `n=4` vs. `1.57`, `n=7`).
* **Panel B — 10–12 Year Trajectory (Mean Within-Coder Change, `2013/14 → 2024/25`):** Bars left of `0.0` indicate declines among raters present across the window. India-only coders show steeper drops on High Court Independence (`-2.50` vs. `+0.00`), Transparent Laws (`-1.33` vs. `-0.50`), Media Censorship (`-2.40` vs. `-0.67`), and Election Free & Fair (`-1.00` vs. `-0.14`), whereas bridge coders show a steeper drop on EMB Autonomy (`-2.25` vs. `-1.29`).
* **Caveats:** Small subgroup counts (`n = 2` to `7`) mean one or two raters can swing averages, and these are raw expert means prior to IRT calibration, weighting, and anchoring.

### WP1 Fig 5 — `wp1_fig5_attrition_bias_and_polarization.png` (Selective Attrition Bias & Rating Polarization)

Diagnoses both panel turnover and rater disagreement on India’s expert sample.

* **Panel A — Selective Attrition Bias (Exiting vs. Remaining Coders):** Compares raw `0–4` baseline scores (`2013/14`) for coders who exited (green) against those who remained at baseline (slate-blue) and at `2024/25` (rust-red). Across every listed indicator—from Election Free & Fair (`Δ₀ = +0.86`) and EMB Autonomy (`Δ₀ = +0.75`) down to Opposition Autonomy (`Δ₀ = +0.21`)—exiting coders started with higher scores than remaining coders, while remaining coders also moved downward by `2024/25`.
* **Panel B — Raw Expert Rating Polarization (2024–2025):** 100% stacked bars of active India coders across the `0–4` codebook scale (with internal counts) show wide dispersion on Election Free & Fair (`v2elfrfair`, `n=14`), EMB Autonomy (`v2elembaut`, `n=11`), and High Court Independence (`v2juhcind`, `n=5`), contrasted with tighter lower-middle clustering on CSO Repression (`v2csreprss`, `n=8`) and Harassment of Journalists (`v2meharjrn`, `n=8`).
* **Caveats:** Panels show unadjusted ordinal ratings and small `n` counts before IRT estimation, and a positive `Δ₀` documents differential exit rather than proving why coders left (retirement, non-response, or topic shifts).

### WP1 Fig 6 — `wp1_fig6_multiplicative_drag_and_nr.png` (Multiplicative Drag & Coder Attrition `*_nr`)

Connects aggregation-rule sensitivity (Panel A) to shrinking active coder counts (Panel B) for India from 2010 to 2025.

* **Panel A — Multiplicative Drag on EDI (`0–1` scale):** Plots Additive Polyarchy (`v2x_api`, blue circles, `0.631` in 2025—above the `0.50` RoW cutoff), the headline Electoral Democracy Index (`v2x_polyarchy`, red squares with shaded 68% HPD band, `0.377` in 2025), and Multiplicative Polyarchy (`v2x_mpi`, dashed orange triangles, `0.123` in 2025). The headline score sits between the additive cushion and the multiplicative penalty, showing how formula structure amplifies single-dimension drops.
* **Panel B — Expert Coder Attrition (`*_nr`):** Tracks active coder counts against a dotted `5`-coder reference line. EMB Autonomy drops from `21` to `11`, Media Censorship from `18` to `8`, and both Transparent Laws and High Court Independence from `18` down to `5` in 2025.
* **Caveats:** Formula sensitivity shows how classifications depend on aggregation rules rather than proving a formula is invalid, and lower `nr` raises small-sample variance without by itself proving directional bias.

### WP2 Fig 1 — `wp2_fig1_india_country_year_drift.png` (Country-Year Retroactive Drift, 2000–2025)

Plots how much V-Dem’s `v16` release revised India’s historical electoral democracy scores (`v2x_polyarchy`) relative to earlier releases (`v16 − earliest` as a solid blue line, and `v16 − v10` as a dashed orange line). Values below `0.00` mean `v16` is lower than the earlier vintage (downward retroactive revision); values above `0.00` mean upward revision. Most points sit below zero, with `v16 − earliest` reaching a trough around `2016` (`~-0.12`) before narrowing toward `2023–2024`, and `v16 − v10` illustrating how baseline choice shifts the delta in earlier (`2000–2004`) and mid-series (`2010–2011`) years. Latent-variable re-estimation is normal when new coders, anchors, or priors are introduced, and `v16 − earliest` mixes different starting vintages across years.

### WP2 Fig 2 — `wp2_fig2_india_component_decomp.png` (Mean Sub-Component Delta Across Transition Checks)

Horizontal bars show average transition deltas (extending left of `0.00`, indicating net downward average shifts) for `v2x_polyarchy` and its five building blocks. Hard institutional anchors—suffrage (`v2x_suffr`) and elected executive office (`v2x_elecoff`)—have essentially zero visible bar, whereas subjective expert-coded components drive the average drag: freedom of expression and alternative information (`v2x_freexp_altinf`, `~-0.044`) and clean/free-and-fair elections (`v2xel_frefair`, `~-0.041`), pulling `v2x_polyarchy` (`~-0.031`) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, `~-0.007`). Averages can mask opposing year-specific swings, and no error bars are plotted.

### WP2 Fig 3 — `wp2_fig3_india_coder_spread.png` (Coder-Level Inter-Coder Std, Focus Indicators)

Tracks inter-coder disagreement (`Mean Std Dev`) for India from roughly `1789` to `2025` across four focus indicators: `v2csprtcpt` (civil society participation, blue), `v2juhcind` (High Court independence, orange), `v2mecenefm` (media censorship effort, green), and `v2psoppaut` (party/opposition autonomy, red). All four series sit flat at `0.00` before `1900` (reflecting coverage gaps, sparse coding, or pre-panel baselines), move in multi-decade plateaus across much of the 20th century, hit a sharp shared spike around the late 1970s (peaking near `1.7` for `v2psoppaut`), and become more volatile in the 21st century—most visibly as `v2juhcind` dispersion climbs toward `~1.0` in recent years. High spread does not automatically prove a coding error (it can reflect contested events or shifting panels), and small coder counts can amplify spikes.

## Exact Source Version & Data Handling

To ensure everyone tests against the same version of the underlying records without bloating Git history with multi-hundred-MB archives:

1. **V-Dem v16 Country-Year (`Full+Others`):** March 2026 release (`V-Dem-CY-Full+Others-v16.csv`, DOI: `10.23696/vdemds26`).

2. **V-Dem v16 Coder-Level Archive:** March 2026 release (`Coder-Level-Dataset-v16.csv` or `.zip`).

3. **Reference Manuals:** `codebook_v16.pdf`, `methodology_v16.pdf`, `countryunit_v16.pdf`, `Organization_Management_v16.pdf`, `structureofaggregation_v16.pdf`, `cautionary_notes.pdf`, `whats_new.pdf`, and `suggested_citation.pdf`.

4. **Longitudinal Archive (`v5–v16`, Second White Paper):** 36 official CSV files (~23.9 GB) across Core, `Full+Others`, `Other`, and Coder-Level slices maintained outside Git tracking (`vdem-archive/`).

5. **Checksum Pinning & Schema Notes:** After downloading from V-Dem, verify byte-for-byte parity against `SHA256SUMS.txt` and `vdem-archive/SHA256SUMS.txt` (excluding macOS `.DS_Store` and `._*` files). Note that `v11` and `v11.1` India coder-level slices share an identical SHA-256 hash, `Country-Year_V-Dem_CSV_4.zip` unpacks `v5`, and `V-Dem-DS-CY+Others-v6.csv` uses semicolon delimiters (`sep=";"`). `outputs/india_coder_level_indicator_spread.csv` spans `1789–2025` (7,529 rows), with `1789–1799` restricted to `v2csprtcpt` and `v2psoppaut` across `v9.0–v16.0` (11 rows per pair) so flat decade counts are not misread as archive corruption.

## Quick Start

```bash
mkdir -p ~/v-dem-audit && cd ~/v-dem-audit
# Place the V-Dem v16 CSV/ZIP files and reference PDFs here, then copy the repo scripts in.

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 scripts/audit_vdem_v16.py
python3 scripts/audit_vdem_v16_deep.py
python3 scripts/audit_vdem_coder_level.py
python3 scripts/audit_vdem_coder_cohorts_confidence.py
python3 scripts/audit_vdem_beta_weights.py

# Cross-version v5-v16 audit (point to your local archive & outputs)
python3 scripts/audit_vdem_cross_version_india.py \
  --archive-dir ./vdem-archive/extracted \
  --v16-csv ./V-Dem-CY-Full+Others-v16.csv \
  --out-dir ./docs/cross_version_outputs
```

## Cross-Model LLM Benchmarking

See [`PromptGuide.md`](./PromptGuide.md) for the full six-step gated prompt sequence, baseline **Google Gemini 4 Neon** checkpoints, known script edge cases, and a three-layer rubric (script/metric checksums, rank vs. regime-label interpretation, and counterargument handling) for comparing Claude, GPT, open-weight models, or local coding agents. For multi-release drift, decomposition, and `*_conf` summaries, see [`docs/cross-version-india-audit.md`](./docs/cross-version-india-audit.md).

## AI Transparency & Citation

This audit pipeline and white papers were directed, executed locally against official V-Dem files, and verified by **Ajay Kumar** using **Google Gemini 4 Neon** (Google, 2026).

```bibtex
@report{Kumar2026VDemAudit,
  author      = {Kumar, Ajay},
  title       = {Measuring Democracy at Scale or Modeling Expert Consensus? A Forensic Methodological Audit of the Varieties of Democracy (V-Dem) v16 Dataset, Measurement Model, and Expert-Coding Pipeline Using India as a Stress Test},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12},
  url         = {https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/},
  note        = {Open-Science Audit White Paper; licensed under CC BY-SA 4.0; conducted with Google Gemini 4 Neon}
}

@report{Kumar2026VDemWhitePaper2,
  author      = {Kumar, Ajay},
  title       = {When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5--v16)},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12-24},
  url         = {https://mutursprache.de/2026/when-history-keeps-moving-downward-a-cross-version-longitudinal-audit-of-v-dem-v5-v16/},
  note        = {Second White Paper; companion to White Paper I; licensed under CC BY-SA 4.0}
}
```

## License & Attribution

Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**, matching V-Dem's ShareAlike obligation. When adapting or redistributing derivative works, attribute both the V-Dem Institute (Coppedge et al., 2026; DOI: `10.23696/vdemds26`) and Ajay Kumar (2026), note modifications, and keep the CC BY-SA 4.0 license.