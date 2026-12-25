# V-Dem v16 Forensic Methodological Audit (India Stress Test)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)

Open-science replication repository for the methodological audit of the **Varieties of Democracy (V-Dem) v16** release (March 2026; DOI: `10.23696/vdemds26`), using the **Republic of India (`country_id == 39`, `country_text_id = IND`)** as a stress test and providing a gated prompt workflow for cross-model LLM comparison against **Google Gemini 4 Neon**.

* **Published White Paper I (v16 Single-Release Audit, Dec 2026):** [`VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.1.0/VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf)

* **Published White Paper II (v5–v16 Longitudinal Audit, Dec 2026):** [`VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.1.0/VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf)

* **Figure Explainers Companion (11-page PDF & Markdown):** [`VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.2.0/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf)

- **Coder 77283 Diagnostic Appendix (with plain-English explainer):** [`docs/coder-77283-diagnostic-appendix.md`](./docs/coder-77283-diagnostic-appendix.md)

* **Release-tag note:** PDF binaries are attached to `v1.1.0` and `v1.2.0`; if you push `v1.2.1-reconciled`, treat it as a code, errata, and appendix freeze rather than a new PDF build.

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
# Reconcile v5-v16 inventory, HPD scoping, and v11.1 deduplication
python3 scripts/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/reconcile_audit_nuances.py --outputs-dir ./outputs --readme ./README.md
```

## Cross-Model LLM Benchmarking

See [`PromptGuide.md`](./PromptGuide.md) for the full six-step gated prompt sequence, baseline **Google Gemini 4 Neon** checkpoints, known script edge cases, and a three-layer rubric (script/metric checksums, rank vs. regime-label interpretation, and counterargument handling) for comparing Claude, GPT, open-weight models, or local coding agents. For multi-release drift, decomposition, and `*_conf` summaries, see [`docs/cross-version-india-audit.md`](./docs/cross-version-india-audit.md).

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
│   ├── coder-77283-diagnostic-appendix.md        # Reconciled Coder 77283 appendix
│   ├── grok-v16-reconciliation-note.md           # Corrections for Grok v16 .docx files
│   ├── cross_model_checks/
│   │   └── grok/                                 # Secondary Grok cross-check CSVs & note
│   ├── grok-v16-reconciliation-note.md           # Corrections for Grok v16 .docx files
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
│   ├── audit_vdem_beta_weights.py                # IRT *_beta reliability weights & focus-5 dossiers
│   ├── vdem_v5_v16_audit.py                      # Recursive v5-v16 inventory, drift, HPD & beta audit
│   ├── reconcile_audit_nuances.py                # HPD scoping, v11.1 dupe flagging & README policy sync
│   └── update_repo_and_appendices.py             # README tree/command sync & appendix generator
├── outputs/
│   ├── audit_summary.json                        # Raw v5-v16 scan & SHA-256 duplicate log
│   ├── audit_summary_clean.json                  # Deduplicated manifest & v5-baseline summary
│   ├── inventory_manifest.csv                    # Raw 36-member archive inventory
│   ├── inventory_manifest_clean.csv              # Manifest with slice_tier & duplicate_of flags
│   ├── coder_beta_summary.csv                    # Per-coder-version *_beta constancy summary
│   ├── cy_hpd_breaches.csv                       # Consecutive-version HPD breach counts
│   ├── cy_retroactive_drift.csv                  # Overlapping-year drift vs. earliest release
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
    └── README.md                                 # Descriptions & provenance for all figures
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

## Figure Explainers

## WP1 Fig 1 — V-Dem Collapse vs. World Bank WGI & Coder-Count Deficits

![WP1 Fig 1](images/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png)

This figure pairs two side-by-side charts to make a single core argument: **V-Dem’s steep downgrade of India does not match other major governance benchmarks (Panel A), and that downgrade happens inside a global system where a large share of countries are rated by very small expert panels (Panel B).**

### Panel A: India’s V-Dem Drop vs. World Bank Governance Scores (2010–2024)

Think of Panel A as a **divergence chart** comparing two different scorecards for India over the same 15-year window:

* **Left axis ($0.30$ to $0.75$) — V-Dem scores:**
  * **Electoral democracy (`v2x_polyarchy`, dashed orange squares):** Starts high ($\approx 0.67$ in 2010–2011), drops sharply after 2014, and levels off near $\approx 0.38$–$0.40$ in the early 2020s.
  * **Rule of law (`v2x_rule`, solid red circles):** Tracks closely with the orange line—flat around $\approx 0.60$–$0.61$ through 2014, then slides down to $\approx 0.41$ by 2023–2024.
* **Right axis ($-0.6$ to $+0.6$) — World Bank Worldwide Governance Indicators (WGI):**
  * **Government Effectiveness (`e_wbgi_gee`, green diamonds):** Moves in the *opposite* direction—climbing from roughly $-0.1$ in 2010 to around $+0.4$–$0.5$ after 2015, dipping slightly around 2021, and staying elevated ($\approx 0.4$) through 2024.
  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($\approx 0.05$ down to $\approx -0.25$ around 2021) before recovering toward $\approx 0.0$ in 2024—a much shallower, partial reversal than V-Dem’s drop.
  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.45$ in 2011–2012 to around $-0.3$ in 2023–2024.

**Plain-language takeaway:** If India’s state capacity and basic administrative order had collapsed the way V-Dem’s steep lines suggest, you would expect World Bank effectiveness and corruption-control indicators to fall alongside it. Instead, the two measurement systems split sharply after 2014.

> **Reading caveat:** Panel A uses a **dual y-axis**—two different scales stacked on one plot—which makes visual slopes easy to over-interpret unless you check the numbers on each side.

### Panel B: Global 2025 Coder-Count Deficits

Panel B zooms out from India to ask a **sample-size / staffing question** across V-Dem’s 2025 indicators:

* Each horizontal bar shows the **percentage of coded countries in 2025** that fall short of V-Dem’s typical coder-count expectations:
  * **Amber/yellow + dark red total ($n_r < 5$):** Below the “5-coder assumption” often treated as a comfortable baseline in casual readings.
  * **Dark red segment ($n_r \le 3$):** Countries crossing a stricter “do not use” / very-thin-panel threshold (the parenthetical numbers in the labels).
* **Highest-deficit items shown:**
  * **High Court Independence ($n = 179$):** **48.0%** below 5 coders (**11.2%** at 3 or fewer).
  * **Electoral Violence ($n = 47^*$) & Vote Buying ($n = 47^*$):** Roughly **40.4%–42.6%** below 5 coders, with **21.3%–23.4%** at 3 or fewer (the asterisk/dagger notes indicate smaller election-subset denominators or special indicator caveats).
  * **Media Censorship ($n = 179$) & Barriers to Parties ($n = 179$):** Lower than court independence, yet still **36.9%** and **29.6%** below 5 coders.

**Plain-language takeaway:** A headline democracy rank can look like a precise, objective measurement, yet on many core inputs—especially judicial independence and election-specific items—a third to nearly half of countries sit below a 5-coder cushion.

### Summary Explainer

> **What this figure shows:** V-Dem’s sharp downward curve for India after 2014 stands out against more resilient—or rising—World Bank governance scores, while global 2025 data reveals widespread thin-panel staffing across core indicators.
>
> On the left (**Panel A**), India’s V-Dem electoral democracy and rule-of-law scores fall steeply between 2014 and the early 2020s. Over the same period, the World Bank’s Government Effectiveness score rises substantially, Corruption Control edges upward from its early-2010s trough, and World Bank Rule of Law dips much less dramatically before rebounding.
>
> On the right (**Panel B**), horizontal bars show why caution is warranted when treating V-Dem sub-scores as uniformly well-sampled. In 2025, nearly half of coded countries (**48.0%**) fall below a 5-coder threshold on High Court Independence, and roughly three to four in ten fall short across several electoral and institutional measures—including a dark-red subset of countries at three coders or fewer. Together, the two panels argue that divergence from external benchmarks should be read alongside panel-size constraints and scale differences (not as automatic proof of total institutional collapse).

---

## WP1 Fig 2 — Partial Residuals for Population & GDP

![WP1 Fig 2](images/wp1_fig2_partial_residuals_pop_gdp.png)

This figure tests whether a country’s **population size** is associated with lower V-Dem scores *after* accounting for how rich the country is (GDP per capita). In plain terms, it asks: **do bigger countries get penalized on V-Dem scores even when you compare them to countries at the same income level?**

### How to Read Both Charts

Each dot is a country. Both axes use **residuals**—meaning “what is left over after subtracting out GDP per capita”:

* **Horizontal axis (left/right):** *Population surprise.* Dots further to the **right** have much larger populations than you would expect for their income level (e.g., India, China, USA, Indonesia, Brazil). Dots near $0$ are typical for their income (e.g., Denmark, Sweden, Switzerland).
* **Vertical axis (up/down):** *V-Dem score surprise.* Dots **above $0$** score higher than expected for their income; dots **below $0$** score lower than expected.
* **Red trendline:** The overall slope across countries. A downward tilt means larger-than-expected populations tend to line up with lower-than-expected V-Dem scores.

### Panel A: Electoral Violence (`v2elpeace`) vs. Population ($n = 157$)

* **What it measures:** Whether elections are relatively peaceful (higher = less electoral violence/intimidation).
* **The pattern:** A clear downward slope (**slope $= -0.484$**, **partial $r = -0.388$**, **$p < 0.0001$**).
* **Notable outliers:** Small-to-mid European countries (Denmark, Switzerland, Sweden) sit near the center/slightly positive; populous countries (India, USA, Brazil, Nigeria, Indonesia, Mexico) cluster on the right and mostly below the line—with **India** sitting far to the right and around $-1.1$ to $-1.2$ (and Mexico even lower on the vertical axis).

### Panel B: Electoral Democracy (`v2x_polyarchy`) vs. Population ($n = 171$)

* **What it measures:** V-Dem’s headline electoral democracy index.
* **The pattern:** A much gentler, yet still statistically detectable, downward slope (**slope $= -0.070$**, **partial $r = -0.228$**, **$p = 0.0011$**).
* **Notable outliers:** **China** is far to the right and well below the line ($\approx -0.48$), while **Brazil** is well *above* the line ($\approx +0.27$) despite a large population. **India** sits far right and slightly below zero (around $-0.08$).

### Caveats & Summary Explainer

* **Correlation is not proof of causation (or bias):** Even if the slope is statistically significant, a scatter plot alone cannot separate *measurement/scale effects* (e.g., more elections, larger media ecosystems, harder-to-monitor logistics) from *real-world governance differences*.
* **High-leverage endpoints:** A handful of massive countries (especially India on the right in both panels, and China in Panel B) pull strongly on regression lines.

> **What this figure shows:** Even after adjusting for income per capita, more populous countries tend to receive lower V-Dem scores—most noticeably on electoral violence (**Panel A**, partial $r = -0.388$, $p < 0.0001$) and, more modestly, on the headline electoral democracy index (**Panel B**, partial $r = -0.228$, $p = 0.0011$). Each point represents a country’s “leftover” score once GDP per capita is removed, so moving right signals a larger population than income alone would predict and moving down signals a lower V-Dem score than expected. India sits near the far right edge in both panels—markedly below expected electoral-peace levels in Panel A and slightly below the income-adjusted baseline in Panel B—while major exceptions like Brazil (above the line in Panel B) show that population size does not dictate every country’s outcome.

---

## WP1 Fig 3 — League-Table Ranks & 68% HPD Overlap

![WP1 Fig 3](images/wp1_fig3_ranks_85_120_hpd_overlap.png)

This chart makes a simple point about **false precision**: a single headline rank (like **#106**) looks exact, yet once you plot each country’s uncertainty range, India sits inside a wide statistical tie band.

### How to Read the Chart

* **Horizontal axis ($0.25$ to $0.65$):** V-Dem’s 2025 Electoral Democracy Index (`v2x_polyarchy`), where higher scores mean higher estimated electoral democracy.
* **Vertical axis (top to bottom):** Countries ranked from **#85 (Fiji)** down to **#120 (Türkiye)**, with **#106 India** highlighted in a horizontal rose band.
* **Dots and whiskers:** Each dot is the best-estimate score; each horizontal bar is the **68% HPD (Highest Posterior Density) interval**—roughly the plausible range around that estimate given model uncertainty.
* **Shaded vertical column ($0.333$ to $0.422$):** India’s own 68% uncertainty band around its $0.377$ point estimate.
* **Green dashed line ($0.50$):** V-Dem’s "Regimes of the World" (RoW) electoral-democracy cutoff.

### What Stands Out & Caveats

* **Wide overlap band:** The bracket on the right marks **25 countries (ranks #92–#119)** whose 68% intervals overlap India’s band—spanning a 28-rank neighborhood.
* **Color-coded groups:**
  * **Dark red (`#106 India`):** Point estimate $0.377$, interval $[0.333, 0.422]$.
  * **Blue/slate:** Countries whose uncertainty ranges overlap India’s band (including peers like Sierra Leone, Mexico, Indonesia, Philippines, Ukraine, Iraq, and Pakistan).
  * **Green (`#85–#87`):** Countries above the $0.50$ cutoff whose bars sit outside India’s interval.
  * **Grey:** Countries outside India’s interval on either side (some electoral autocracies, plus tied/borderline rows like `#117` and `#120`).
* **Overlap is not proof of equality:** Two uncertainty bars touching does not prove two countries have identical institutions—only that the model cannot cleanly separate them at a 68% confidence/credibility level.
* **Tied rank numbers:** `#117` appears twice (Gabon, Pakistan) and `#120` appears three times (Central African Rep., Comoros, Türkiye), showing how rounded scores compress the bottom of the slice.

> **What this figure shows:** Treating V-Dem’s #106 rank for India as an exact, decisive gap over dozens of neighbors overstates what the data can actually resolve. Each horizontal bar shows a country’s 2025 electoral-democracy estimate and its 68% uncertainty interval (HPD). India’s estimate ($0.377$, band $0.333$–$0.422$) overlaps with **25 countries across ranks #92–#119**, illustrating why league-table positions in the middle of the pack should be read as broad uncertainty neighborhoods rather than razor-sharp rankings.

---

## WP1 Fig 4 — Bridge vs. India-Only Coders

![WP1 Fig 4](images/wp1_fig4_bridge_vs_india_only_coders.png)

This figure compares two groups of V-Dem experts who rated India on five core indicators: **Cross-Country Bridge Coders (South Asia)** (blue-slate bars, experts who also score neighboring countries to anchor scales) versus **India-Only Coders (Uncalibrated)** (red-rust bars, experts focused only on India). The central takeaway is that **who is on the panel—and how long they have been rating—strongly shapes both the level of India's scores and how sharply they appear to fall**.

### Panel A: Latest Score Level ($0$–$4$ Scale, 2024/2025)

Panel A shows average raw expert scores (higher = more democratic/independent/transparent). On **4 of the 5 indicators**, bridge coders rate India substantially higher than India-only coders:

* **High Court Independence ($2013 \to 2025$, $n=5$):** Bridge coders average **2.67** ($n=3$) vs. **0.50** ($n=2$) for India-only coders.
* **Transparent Laws ($2013 \to 2025$, $n=5$):** Bridge coders average **3.00** ($n=2$) vs. **1.33** ($n=3$) for India-only coders.
* **Media Censorship ($2013 \to 2025$, $n=8$):** Bridge coders average **2.33** ($n=3$) vs. **1.00** ($n=5$) for India-only coders.
* **Election Free & Fair ($2014 \to 2024$, $n=14$):** Bridge coders average **3.14** ($n=7$) vs. **2.00** ($n=7$) for India-only coders.
* **EMB Autonomy ($2013 \to 2025$, $n=11$):** The one reversal—bridge coders average **1.00** ($n=4$), lower than **1.57** ($n=7$) for India-only coders.

### Panel B: 10–12 Year Trajectory (Mean Within-Coder Change, $2013/14 \to 2024/25$)

Panel B tracks **average change among coders present across the window** (bars left of $0.0$ mean scores fell):

* **High Court Independence:** Bridge coders show **+0.00** (no net change) vs. **-2.50** for India-only coders.
* **Transparent Laws:** **-0.50** (bridge) vs. **-1.33** (India-only).
* **Media Censorship:** **-0.67** (bridge) vs. **-2.40** (India-only).
* **Election Free & Fair:** **-0.14** (bridge) vs. **-1.00** (India-only).
* **EMB Autonomy:** The reverse again—bridge coders drop **-2.25**, a steeper fall than **-1.29** for India-only coders.

### Caveats & Summary Explainer

* **Very small $n$ counts:** Several bars rest on only 2 to 7 coders per subgroup, so one or two raters can swing averages dramatically.
* **Raw vs. IRT-calibrated scores:** These are *raw* expert means before V-Dem's measurement model weights, anchors, or adjusts for coder reliability.

> **What this figure shows:** Expert assessments of India in V-Dem split sharply depending on whether raters are regional South Asian bridge coders or India-only coders. In **Panel A** (2024/2025 raw $0$–$4$ means), bridge coders assign much higher scores than India-only coders on High Court Independence ($2.67$ vs. $0.50$), Transparent Laws ($3.00$ vs. $1.33$), Media Censorship ($2.33$ vs. $1.00$), and Election Free & Fair ($3.14$ vs. $2.00$), while rating EMB Autonomy lower ($1.00$ vs. $1.57$). In **Panel B** (10–12 year within-coder changes), India-only coders register steep drops on courts ($-2.50$), media ($-2.40$), and elections ($-1.00$), whereas bridge coders show $+0.00$ on courts and $-0.14$ on elections—but a steeper $-2.25$ drop on EMB autonomy. Small sample sizes ($n=2$ to $n=7$ per group) mean these gaps should be read as diagnostic evidence of coder-panel sensitivity rather than a definitive verdict on any single institution.

---

## WP1 Fig 5 — Selective Attrition Bias & Rating Polarization

![WP1 Fig 5](images/wp1_fig5_attrition_bias_and_polarization.png)

This figure pairs two diagnostics about the experts who rate India in V-Dem: **who left the panel over the last decade** (Panel A) and **how sharply the remaining experts disagree with one another** (Panel B).

### Panel A: Selective Attrition Bias (Exiting vs. Remaining Coders)

Think of Panel A as a **survivorship check** on a $0$–$4$ raw rating scale (higher = better/more democratic):

* **Green bar:** Coders who *exited* after the `2013/14` baseline—and started out noticeably more optimistic.
* **Slate-blue bar:** Coders who *remained* on the panel at the `2013/14` baseline.
* **Rust-red bar:** Those same *remaining* coders at the `2024/25` latest reading.
* **$\Delta_0$ label:** The starting gap between exiting and remaining coders at baseline (from **+0.86** on Election Free & Fair and **+0.75** on EMB Autonomy down to **+0.21** on Opposition Autonomy).

### Panel B: Raw Expert Rating Polarization (2024–2025)

Panel B shows **100% stacked bars** of how active India coders split across the $0$–$4$ codebook scale ($0$ = worst in dark red, $4$ = best in dark blue), with internal numbers showing exact coder counts:

* **Wide dispersion on top items:** **Election Free & Fair** (`v2elfrfair`, $n = 14$) spans every rung ($2, 1, 2, 5, 4$); **EMB Autonomy** (`v2elembaut`, $n = 11$) hits all five rungs ($3, 4, 2, 1, 1$); **High Court Independence** (`v2juhcind`, $n = 5$) spans $0$–$3$ ($1, 1, 1, 2$).
* **Tighter clustering at the bottom:** **CSO Repression** (`v2csreprss`, $n = 8$) and **Harassment of Journalists** (`v2meharjrn`, $n = 8$) sit in the lower-middle bands with zero coders at $3$ or $4$.

### Caveats & Summary Explainer

* **Raw counts, not final indices:** Unadjusted ordinal coder ratings and small $n$ counts ($5$–$14$) prior to IRT estimation.
* **Attrition $\ne$ proof of bias alone:** A positive $\Delta_0$ shows differential exit, not *why* coders left (retirement, non-response, or topic shifts).

> **What this figure shows:** India's V-Dem expert panel reflects both **selective attrition** and **wide coder disagreement** on core indicators. In **Panel A**, coders who exited after the `2013/14` baseline consistently started with higher $0$–$4$ scores than remaining coders (gaps from $+0.21$ on Opposition Autonomy to $+0.86$ on Election Free & Fair), while remaining coders also moved downward by `2024/25`. In **Panel B**, active `2024–2025` raters remain strongly polarized on indicators like Election Free & Fair and EMB Autonomy—spanning nearly the full $0$–$4$ scale—whereas CSO Repression and Harassment of Journalists cluster more tightly in the lower-middle bands.

---

## WP1 Fig 6 — Multiplicative Drag & Coder Attrition

![WP1 Fig 6](images/wp1_fig6_multiplicative_drag_and_nr.png)

This figure connects **how V-Dem combines scores** (Panel A) to **how many experts are actually left doing the rating** (Panel B) for India from 2010 to 2025.

### Panel A: Multiplicative Drag on Electoral Democracy (2010–2025)

* **Additive Polyarchy (`v2x_api`, blue circles):** Cushions weak areas; sits at **0.631** in 2025 (above the $0.50$ RoW cutoff).
* **Electoral Democracy (`v2x_polyarchy`, red squares + 68% HPD band):** Hybrid headline index; drops to **0.377** in 2025.
* **Multiplicative Polyarchy (`v2x_mpi`, dashed orange triangles):** Multiplies components so low pillars drag the index sharply; falls to **0.123** in 2025.

### Panel B: Expert Coder Attrition (`*_nr`, 2010–2025)

* **EMB Autonomy (`v2elembaut_nr`, green):** Drops from $21$ (2010) to **11** (2025).
* **Media Censorship (`v2mecenefm_nr`, purple):** Drops from $18$ (2010) to **8** (2025).
* **Transparent Laws (`v2cltrnslw_nr`, red) & High Court Independence (`v2juhcind_nr`, brown):** Both fall from $18$ (2010) down to **5** in 2025.

### Caveats & Summary Explainer

* **Formula vs. reality:** Aggregation sensitivity illustrates how cutoffs depend on math, not that a formula is inherently invalid.
* **Coder count ($n_r$) $\ne$ coder quality:** Lower counts raise variance and small-sample risk without proving directional bias on their own.

> **What this figure shows:** India's 2010–2025 V-Dem trajectory reflects both **aggregation-rule sensitivity** and **shrinking expert panels**. In **Panel A**, V-Dem's headline Electoral Democracy Index ($0.377$ in 2025, inside its 68% uncertainty band) lands between a more forgiving additive index ($0.631$, still above the $0.50$ cutoff) and a harsh multiplicative index ($0.123$). In **Panel B**, active coder counts (`*_nr`) fall steadily across the same period—from $18$–$21$ in 2010 down to $11$ for EMB Autonomy, $8$ for Media Censorship, and $5$ for both Transparent Laws and High Court Independence in 2025.

---

## WP2 Fig 1 — Country-Year Retroactive Drift (2000–2025)

![WP2 Fig 1](images/wp2_fig1_india_country_year_drift.png)

This chart shows **retroactive revision drift**—how much V-Dem’s latest release (`v16`) changed India’s past electoral democracy scores (`v2x_polyarchy`) compared to earlier releases.

### How to Read & What Stands Out

* **Axes & series:** Horizontal axis is historical year ($2000$–$2025$); vertical axis is `v16` minus an earlier release (below $0.00$ = downward revision; above $0.00$ = upward revision). Solid blue is `v16 − earliest`; dashed orange is `v16 − v10`.
* **Mostly downward revisions:** Almost all points sit below zero, with `v16 − earliest` reaching a trough near $-0.12$ around **2016** before rebounding toward $0.00$ in **2023–2024**.
* **Vintage sensitivity:** In `2000–2004`, `v16 − v10` is more negative than `v16 − earliest`, and around `2010–2011` it rises near or slightly above $0.00$.

### Caveats & Summary Explainer

* **IRT re-estimation:** New coders, anchors, or priors can revise historical years without proving bad faith.
* **Changing baselines:** `v16 − earliest` mixes different starting vintages across years.

> **What this figure shows:** Historical scores for India in V-Dem are not frozen in time; later releases frequently revise past years downward. Comparing `v16` against the earliest available release (`v16 − earliest`, blue) shows persistent negative deltas across `2000–2024`, reaching their deepest trough around `2016` before narrowing toward `2023–2024`. Comparing against a single fixed vintage (`v16 − v10`, orange) shows similar mid-to-late-2010s downward pressure while highlighting how sensitive revision deltas are to the chosen reference release.

---

## WP2 Fig 2 — Mean Sub-Component Delta Across Transition Checks

![WP2 Fig 2](images/wp2_fig2_india_component_decomp.png)

This bar chart breaks down **which parts of V-Dem’s electoral-democracy score shifted** across the audited release transitions, with negative bars extending left from $0.00$.

### What Stands Out & Caveats

* **Zero movement on hard institutional facts:** Suffrage (`v2x_suffr`) and elected executive office (`v2x_elecoff`) have no visible bars.
* **Largest drops in expert-judged pillars:** Freedom of expression/information (`v2x_freexp_altinf`, $\approx -0.044$) and clean/free-and-fair elections (`v2xel_frefair`, $\approx -0.041$) lead the downward shift, pulling `v2x_polyarchy` ($\approx -0.031$) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, $\approx -0.007$).
* **Caveats:** Averages can hide opposing year-specific swings, and no error bars are shown.

> **What this figure shows:** When V-Dem’s historical scores for India move across releases, the revisions are concentrated in subjective expert-coded dimensions rather than formal institutional rules. Factual anchors like suffrage (`v2x_suffr`) and elected office (`v2x_elecoff`) show essentially zero average change across the transition checks, while freedom of expression/information (`v2x_freexp_altinf`, $\approx -0.044$) and free-and-fair elections (`v2xel_frefair`, $\approx -0.041$) experience the largest average downward shifts—pulling the headline `v2x_polyarchy` index down ($\approx -0.031$) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, $\approx -0.007$).

---

## WP2 Fig 3 — Inter-Coder Dispersion Over Time

![WP2 Fig 3](images/wp2_fig3_india_coder_spread.png)

This line chart tracks **coder disagreement over time** (`Mean Std Dev`) for India across four focus indicators from roughly `1789` to `2025`: `v2csprtcpt` (blue, civil society participation), `v2juhcind` (orange, High Court independence), `v2mecenefm` (green, media censorship effort), and `v2psoppaut` (red, party/opposition autonomy).

### What Stands Out & Caveats

* **Pre-1900 flat zero:** Reflects coverage gaps, sparse coding, or pre-panel baselines rather than guaranteed unanimity.
* **20th-century plateaus & late-1970s spike:** Multi-decade steps give way to a sharp shared spike around `1975–1980` (peaking near $1.7$ for `v2psoppaut`).
* **Modern divergence:** After 2000, series become more jagged, with `v2juhcind` climbing toward $\approx 1.0$.
* **Caveats:** Disagreement $\ne$ error on its own, and small panels can produce narrow spikes.

> **What this figure shows:** Inter-coder disagreement on India's V-Dem focus indicators has shifted dramatically across eras rather than staying constant. After sitting flat at $0.00$ prior to 1900, the four series move in multi-decade plateaus, hit a sharp shared spike around the late 1970s (peaking near $1.7$ for party/opposition autonomy), and then turn more volatile in the 21st century—most visibly as High Court independence dispersion rises toward $\approx 1.0$ in recent years.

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

<!-- VDEM_BASELINE_POLICY_START -->
## Baseline & Slice Policy

- **Earliest baseline:** `v5` (`V-Dem-DS-CY+Others-v5.csv`) is included alongside `v6–v16` for retroactive drift checks.
- **Slice tiers:** `inventory_manifest_clean.csv` classifies each file into `cy_full_others`, `cy_core`, `cy_other`, or `coder_level`.
- **Deduplication:** Exact SHA-256 duplicates (such as `Coder-Level-Dataset-v11.1.csv` matching `v11.csv`) are flagged with `is_duplicate=True` and excluded from `baseline_eligible` summaries.
<!-- VDEM_BASELINE_POLICY_END -->

<!-- VDEM_ERRATA_2025_V2MECENEFM_START -->
> **Errata (2025 `v2mecenefm` unit & phrasing):** In `india_coder_level_2012_2025.csv`, 2025 `v2mecenefm` contains **16 non-null country-date rows** (`4` each at `0.0, 1.0, 2.0, 3.0`) across **8 unique coders** (paired `YYYY-01-01` / `YYYY-12-31` rows). WP1's `n=8` (`2-2-2-2`) reflects unique coders rather than raw rows, and "zero consensus" is best read as high/uniform dispersion across `0–3` rather than zero statistical information.
<!-- VDEM_ERRATA_2025_V2MECENEFM_END -->
