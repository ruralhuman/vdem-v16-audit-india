# V-Dem v16 Forensic Methodological Audit (India Stress Test)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)

Open-science replication repository for the methodological audit of the **Varieties of Democracy (V-Dem) v16** release (March 2026; DOI: `10.23696/vdemds26`), using the **Republic of India (`country_id == 39`, `country_text_id = IND`)** as a stress test and providing a gated prompt workflow for cross-model LLM comparison against **Google Gemini 4 Neon**.

* **Companion Article:** [India Ranked #106? Why V-Dem's Democracy Score Fails Basic Measurement Science](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/) (*mutursprache.de*, ISSN `3056-6541`)

* **White Paper II Article:** [When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)](https://mutursprache.de/2026/when-history-keeps-moving-downward-a-cross-version-longitudinal-audit-of-v-dem-v5-v16/) (*mutursprache.de*, ISSN `3056-6541`)

* **Published White Paper I (57-page PDF):** `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` (host/release separately or via GitHub Releases if large)

* **Second White Paper (v5–v16 Longitudinal Audit, Dec 2026):** *When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)* — audits 36 official V-Dem CSV archives (~23.9 GB) across Layers A–C (unidirectional retroactive downward drift, sub-component decomposition, `v9–v16` coder-level churn and `*_conf` reliability, and legacy archive/schema quirks), with a public-explainer companion appendix (`Appendix A`).

* **Figure Explainers Companion (11-page PDF & Markdown):** [`VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.2.0) (release `v1.2.0`, checksummed in `RELEASE_SHA256SUMS.txt`) and [`docs/figure-explainers.md`](./docs/figure-explainers.md) — non-expert walkthroughs, caveats, and raw-vs.-IRT notes for all nine WP1/WP2 quantitative figures.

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

## Figure Explainers

Companion Markdown source: [`docs/figure-explainers.md`](./docs/figure-explainers.md) | Release PDF: `releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`.

Detailed, non-expert walkthroughs for every quantitative figure from White Paper I (V-Dem v16 single-release audit) and White Paper II (V-Dem v5–v16 longitudinal audit). Each entry embeds the figure inline, translates the variable codes and statistical axes into plain language, explains how the visual patterns fit together, and flags the limits of what the chart can prove.

### WP1 Fig 1 — V-Dem Collapse vs. World Bank WGI & Coder-Count Deficits

![WP1 Fig 1](images/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png)

This two-panel figure puts India’s post-2014 V-Dem downgrade in context by asking two questions: (1) do other major international governance scorecards show the same collapse (Panel A), and (2) how thinly staffed are V-Dem’s expert panels globally on the indicators that feed into those scores (Panel B)?

* **Panel A — India’s V-Dem Drop vs. World Bank Governance Scores (2010–2024):** A dual-axis divergence plot comparing two different measurement traditions over 15 years. On the **left axis (`0.30`–`0.75`)**, V-Dem’s Electoral Democracy Index (`v2x_polyarchy`, dashed orange squares) starts around `0.67` in 2010–2011, falls steeply after 2014, and settles near `0.38–0.40` in the early 2020s; V-Dem’s Rule of Law index (`v2x_rule`, solid red circles) tracks closely around `0.60–0.61` through 2014 before sliding to roughly `0.41` in 2023–2024. On the **right axis (`-0.6` to `+0.6`)**, World Bank Worldwide Governance Indicators (WGI) move differently: Government Effectiveness (`e_wbgi_gee`, green diamonds) rises from roughly `-0.1` in 2010 to `~0.4–0.5` after 2015, dips modestly around 2021, and stays near `0.4` through 2024; Rule of Law (`e_wbgi_rle`, dark blue triangles) drops from `~0.05` to `~-0.25` around 2021 before rebounding toward `0.0`; and Corruption Control (`e_wbgi_cce`, dotted teal downward triangles) improves from `~-0.45` in 2011–2012 to `~-0.3` in 2023–2024. If India’s state administration and basic legal order had undergone a total breakdown matching V-Dem’s steepest slopes, you would expect broader divergence downward across all three World Bank series.
* **Panel B — Global 2025 Coder-Count Deficits:** Horizontal bars show the percentage of coded countries in 2025 that fall below V-Dem’s typical coder-count expectations (`nr`). The full bar (amber/yellow plus dark red) shows countries below the 5-coder assumption (`nr < 5`); the dark-red segment isolates countries at or below the stricter 3-coder "do not use" / thin-panel warning threshold (`nr <= 3`). High Court Independence (`n = 179`) has the largest shortfall at `48.0%` (`11.2%` at `<= 3`), followed by election-subset items such as Electoral Violence (`42.6%`, `21.3%` at `<= 3`) and Vote Buying (`40.4%`, `23.4%` at `<= 3`), with Media Censorship (`36.9%`) and Barriers to Parties (`29.6%`) also affecting roughly a third of countries.
* **How to read carefully & caveats:** Panel A stacks two unrelated scales on a single plot, which can exaggerate visual angles if a reader compares line steepness rather than ticks on each axis. Panel B shows staffing risk, not proof that every low-`nr` score is wrong.

### WP1 Fig 2 — Partial Residuals for Population & GDP

![WP1 Fig 2](images/wp1_fig2_partial_residuals_pop_gdp.png)

This pair of scatterplots tests whether country size is associated with lower V-Dem scores *after* mathematically subtracting out differences in income per capita (`log10 GDP/capita`). In plain terms, both axes measure "surprises" relative to GDP per capita: moving **right** means a country has a larger population than its income level would predict (whereas countries near `0`, such as Denmark, Sweden, and Switzerland, are typical for their income), and moving **down** means a lower V-Dem score than expected. The red line is the ordinary least squares (OLS) trendline.

* **Panel A — Electoral Violence (`v2elpeace`) vs. Population (`n = 157`):** Exhibits a pronounced downward slope (`OLS slope = -0.484`, `HC3 p < 0.0001`, `partial r = -0.388`). Large-population countries cluster on the right and mostly below the line, with India far to the right around `-1.1` to `-1.2` and Mexico lower still on the vertical axis.
* **Panel B — Electoral Democracy (`v2x_polyarchy`) vs. Population (`n = 171`):** Exhibits a gentler but still statistically significant negative slope (`OLS slope = -0.070`, `HC3 p = 0.0011`, `partial r = -0.228`). China sits far right and deeply below the line (`~-0.48`), India sits far right just below zero (`~-0.08`), and Brazil sits well above the line (`~+0.27`), demonstrating that population size does not lock every large country into the same outcome.
* **How to read carefully & caveats:** A negative partial correlation does not by itself separate scale-related measurement effects (more elections, larger media ecosystems, harder logistics) from real governance differences, and extreme right-edge points (India and China) carry heavy leverage on regression slopes.

### WP1 Fig 3 — League-Table Ranks & 68% HPD Overlap

![WP1 Fig 3](images/wp1_fig3_ranks_85_120_hpd_overlap.png)

This forest plot demonstrates **false precision** in single-number democracy rankings by zooming into ranks `#85` (Fiji) through `#120` (Türkiye) on V-Dem’s 2025 Electoral Democracy Index (`v2x_polyarchy`, `0.25`–`0.65`). Each dot is a country’s point estimate; each horizontal whisker is its 68% Highest Posterior Density (HPD) credible interval (the plausible range under V-Dem’s posterior uncertainty); the vertical green dashed line at `0.50` marks V-Dem’s Regimes of the World (RoW) electoral-democracy cutoff; and the shaded rose column (`0.333`–`0.422`) marks India’s band around `#106` (`0.377`).

* **28-rank statistical tie neighborhood:** The bracket on the right highlights **25 countries across ranks `#92–#119`** whose 68% intervals overlap India’s band. In everyday terms, treating `#106` as a decisive gap over dozens of neighbors overstates what the model can separate.
* **Color coding & ties:** Dark red marks India; blue/slate marks countries overlapping India’s 68% interval; green marks countries above `0.50` outside India’s band; grey marks non-overlapping or tied rows. Rounded scores also produce explicit ties such as `#117` (Gabon, Pakistan) and `#120` (Central African Rep., Comoros, Türkiye).
* **How to read carefully & caveats:** Overlapping 68% intervals mean two countries are not cleanly distinguishable at that credibility level—not that their institutions are identical.

### WP1 Fig 4 — Bridge vs. India-Only Coders

![WP1 Fig 4](images/wp1_fig4_bridge_vs_india_only_coders.png)

This comparison splits V-Dem’s India raters into two cohorts: **Cross-Country Bridge Coders (South Asia)** (blue-slate, experts who also score neighboring countries to help anchor scales) and **India-Only Coders (Uncalibrated)** (red-rust). It shows that *who* is in the panel—and how their ratings change—materially shapes both levels and trends.

* **Panel A — Latest Score Level (`0–4` raw mean, 2024/2025):** On 4 of the 5 core indicators, bridge coders report substantially higher raw averages than India-only coders: High Court Independence (`2.67`, `n=3` vs. `0.50`, `n=2`), Transparent Laws (`3.00`, `n=2` vs. `1.33`, `n=3`), Media Censorship (`2.33`, `n=3` vs. `1.00`, `n=5`), and Election Free & Fair (`3.14`, `n=7` vs. `2.00`, `n=7`). The lone exception is Election Management Body (EMB) Autonomy, where bridge coders average lower (`1.00`, `n=4` vs. `1.57`, `n=7`).
* **Panel B — 10–12 Year Trajectory (Mean Within-Coder Change, `2013/14 → 2024/25`):** Bars left of `0.0` show net declines among experts present across the window. India-only coders record much steeper drops on High Court Independence (`-2.50` vs. `+0.00`), Transparent Laws (`-1.33` vs. `-0.50`), Media Censorship (`-2.40` vs. `-0.67`), and Election Free & Fair (`-1.00` vs. `-0.14`), whereas bridge coders record a steeper drop on EMB Autonomy (`-2.25` vs. `-1.29`).
* **How to read carefully & caveats:** Subgroup counts are tiny (`n = 2` to `7`), so one or two raters can swing a bar, and these are raw expert means before V-Dem’s Item Response Theory (IRT) calibration, weighting, and anchoring.

### WP1 Fig 5 — Selective Attrition Bias & Rating Polarization

![WP1 Fig 5](images/wp1_fig5_attrition_bias_and_polarization.png)

This figure pairs a survivorship check on who left the India expert panel (Panel A) with a snapshot of how sharply active experts disagree with one another (Panel B).

* **Panel A — Selective Attrition Bias (Exiting vs. Remaining Coders):** Compares raw `0–4` baseline ratings (`2013/14`) for coders who later exited (green) against those who remained at baseline (slate-blue) and at `2024/25` (rust-red). Across every indicator listed—from Election Free & Fair (`Δ₀ = +0.86`) and EMB Autonomy (`Δ₀ = +0.75`) down to Opposition Autonomy (`Δ₀ = +0.21`)—departing coders started with more favorable baseline scores than stayers, while stayers’ scores also fell by `2024/25`.
* **Panel B — Raw Expert Rating Polarization (2024–2025):** 100% stacked bars show how active India coders distribute across the `0–4` codebook scale (`0` = worst in dark red, `4` = best in dark blue), with internal numbers giving exact coder counts. Election Free & Fair (`v2elfrfair`, `n=14`) and EMB Autonomy (`v2elembaut`, `n=11`) span the entire `0–4` range, and High Court Independence (`v2juhcind`, `n=5`) spans `0–3`, whereas CSO Repression (`v2csreprss`, `n=8`) and Harassment of Journalists (`v2meharjrn`, `n=8`) cluster more tightly in the lower-middle bands.
* **How to read carefully & caveats:** These panels display unadjusted ordinal ratings and small `n` counts prior to IRT modeling; a positive `Δ₀` documents differential exit rather than proving why raters left (retirement, non-response, or topic shifts).

### WP1 Fig 6 — Multiplicative Drag & Coder Attrition (`*_nr`)

![WP1 Fig 6](images/wp1_fig6_multiplicative_drag_and_nr.png)

This figure links **formula sensitivity** (Panel A) to **shrinking expert counts** (Panel B) across India’s 2010–2025 trajectory.

* **Panel A — Multiplicative Drag on EDI (`0–1` scale):** Compares three aggregation rules against the `0.50` RoW electoral-democracy cutoff: Additive Polyarchy (`v2x_api`, blue circles, `0.631` in 2025—still above `0.50` because strengths cushion weaknesses), V-Dem’s headline Electoral Democracy Index (`v2x_polyarchy`, red squares with shaded 68% HPD band, `0.377` in 2025), and Multiplicative Polyarchy (`v2x_mpi`, dashed orange triangles, `0.123` in 2025—where multiplying components lets a weak pillar drag down the whole index).
* **Panel B — Expert Coder Attrition (`*_nr`):** Tracks active coder counts against a dotted `5`-coder reference line. EMB Autonomy declines from `21` (2010) to `11` (2025), Media Censorship from `18` to `8`, and both Transparent Laws and High Court Independence from `18` down to `5` in 2025.
* **How to read carefully & caveats:** Formula sensitivity shows how classifications depend on aggregation math rather than proving a formula is invalid; lower `nr` increases small-sample variance without by itself proving directional bias.

### WP2 Fig 1 — Country-Year Retroactive Drift (2000–2025)

![WP2 Fig 1](images/wp2_fig1_india_country_year_drift.png)

This chart answers a basic archival question: when V-Dem publishes a new release, do historical scores for past years stay put? It plots `v16` minus earlier releases for India’s electoral democracy score (`v2x_polyarchy`) across historical years `2000–2025`.

* **Series & sign convention:** Values below `0.00` mean `v16` revised that historical year *downward*; values above `0.00` mean *upward*. The solid blue line (`v16 − earliest`) compares `v16` against the oldest release covering each year; the dashed orange line (`v16 − v10`) compares `v16` against a fixed `v10` vintage where available.
* **Trajectory & vintage effects:** Almost all points sit below zero, with `v16 − earliest` hitting a trough around `2016` (`~-0.12`) before narrowing toward `2023–2024`. In `2000–2004`, `v16 − v10` is more negative than `v16 − earliest`, and around `2010–2011` it rises near or slightly above `0.00` before dipping again.
* **How to read carefully & caveats:** Latent-variable models routinely re-estimate history when new coders, anchors, or priors arrive, and `v16 − earliest` mixes different starting vintages across years.

### WP2 Fig 2 — Mean Sub-Component Delta Across Transition Checks

![WP2 Fig 2](images/wp2_fig2_india_component_decomp.png)

This horizontal bar chart decomposes *which* parts of India’s electoral-democracy score shifted across the audited release transitions, showing average deltas extending left of `0.00` (net downward average revisions).

* **Institutional anchors vs. expert-coded pillars:** Hard institutional variables—suffrage (`v2x_suffr`) and elected executive office (`v2x_elecoff`)—show essentially zero average shift. By contrast, subjective expert-coded components carry the largest average downward deltas: freedom of expression and alternative information (`v2x_freexp_altinf`, `~-0.044`) and clean/free-and-fair elections (`v2xel_frefair`, `~-0.041`), pulling the composite `v2x_polyarchy` score down (`~-0.031`) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, `~-0.007`).
* **How to read carefully & caveats:** Transition averages can mask opposing swings in specific years (for instance, one sub-component rising while another falls), and no error bars are shown.

### WP2 Fig 3 — Inter-Coder Dispersion Over Time

![WP2 Fig 3](images/wp2_fig3_india_coder_spread.png)

This long-horizon line chart tracks **inter-coder disagreement** (`Mean Std Dev`) for India from roughly `1789` to `2025` across four focus indicators: civil society participation (`v2csprtcpt`, blue), High Court independence (`v2juhcind`, orange), media censorship effort (`v2mecenefm`, green), and party/opposition autonomy (`v2psoppaut`, red).

* **Eras & inflection points:** All four lines sit flat at `0.00` prior to `1900` (reflecting coverage gaps, sparse coding, or pre-panel baselines), step through multi-decade plateaus in the 20th century, spike sharply together around the late 1970s (peaking near `1.7` for `v2psoppaut`), and become more volatile in the 21st century—most visibly as `v2juhcind` dispersion climbs toward `~1.0` in recent years.
* **How to read carefully & caveats:** High spread is not automatically a coding mistake—it can reflect contested historical periods or shifting panels—and small coder counts can amplify spikes.

## Repository Structure

```text
.
├── README.md                                     # Project overview, setup, and licensing
├── CITATION.cff                                  # Citation metadata manifest
├── PromptGuide.md                                # Gated 6-prompt cross-model replication guide
├── requirements.txt                              # Python package dependencies
├── SHA256SUMS.txt                                # Release artifact checksum manifest
├── releases/
│   ├── RELEASE_SHA256SUMS.txt                    # Release PDF checksum manifest
│   ├── VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf
│   ├── VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf
│   └── VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf
├── docs/
│   ├── cross-version-india-audit.md              # Cross-version v5-v16 longitudinal audit report
│   ├── figure-explainers.md                      # Companion Markdown figure explainers
│   ├── NOTES.md                                  # Workspace & build notes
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

## Visual Gallery

For detailed non-expert walkthroughs and inline embeds of the WP1 and WP2 quantitative charts, see [Figure Explainers](#figure-explainers).

> Note: The WP1 flaw-card captions below are provisional working drafts pending visual verification against each PNG in `images/`.

| Figure | Paper | Caption |
| :--- | :--- | :--- |
| ![WP1 Flaw 01](images/wp1_flaw_01.png) | WP1 | **Headline rank over-interpretation:** Treating a single democracy rank as an exact verdict rather than an estimate. |
| ![WP1 Flaw 02](images/wp1_flaw_02.png) | WP1 | **Thin expert panels:** Low coder counts (`nr`) leave many indicators with little statistical cushion. |
| ![WP1 Flaw 03](images/wp1_flaw_03.png) | WP1 | **Selective attrition:** Early or more favorable raters leaving can tilt long-term comparisons. |
| ![WP1 Flaw 04](images/wp1_flaw_04.png) | WP1 | **Bridge vs. local gap:** Regional bridge coders and country-only raters can disagree sharply on levels and trends. |
| ![WP1 Flaw 05](images/wp1_flaw_05.png) | WP1 | **Rating polarization:** Wide spread across the `0–4` scale undercuts claims of unified expert consensus. |
| ![WP1 Flaw 06](images/wp1_flaw_06.png) | WP1 | **Multiplicative drag:** Compounding formulas can penalize single-pillar drops more harshly than additive ones. |
| ![WP1 Flaw 07](images/wp1_flaw_07.png) | WP1 | **Benchmark divergence:** Sharp V-Dem drops can conflict with other governance or administrative indicators. |
| ![WP1 Flaw 08](images/wp1_flaw_08.png) | WP1 | **Scale & population effects:** Country size and complexity can confound raw cross-national comparisons. |
| ![WP1 Flaw 09](images/wp1_flaw_09.png) | WP1 | **Overlapping uncertainty bands:** Broad tie neighborhoods weaken claims of clean rank separation. |
| ![WP1 Flaw 10](images/wp1_flaw_10.png) | WP1 | **Sub-component opacity:** Hidden weights and aggregation choices heavily shape headline scores. |
| ![WP1 Flaw 11](images/wp1_flaw_11.png) | WP1 | **Baseline sensitivity:** Shifting start or anchor years changes how steep a decline looks. |
| ![WP1 Flaw 12](images/wp1_flaw_12.png) | WP1 | **Aggregation blind spots:** National averages can flatten uneven institutional or regional conditions. |
| ![WP1 Flaw 13](images/wp1_flaw_13.png) | WP1 | **Retroactive drift:** Later releases revising past years complicates certainty about historical turns. |
| ![WP1 Flaw 14](images/wp1_flaw_14.png) | WP1 | **Narrative amplification:** Fragile index shifts often harden into unquestioned headlines and briefs. |
| ![WP2 Appendix Six-Panel Infographic](images/wp2_flaws_six_panel_20261224.jpeg) | WP2 (Appendix A) | Six-panel infographic summarizing WP2 longitudinal patterns |