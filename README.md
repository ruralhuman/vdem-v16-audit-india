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