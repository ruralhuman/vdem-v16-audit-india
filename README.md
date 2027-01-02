# V-Dem Forensic Methodological Audit Trilogy (v5–v16 & 2017–2026 Democracy Reports)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)
[![Release](https://img.shields.io/badge/Release-v1.4.0-1b365d.svg)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0)

Open-science replication repository for the three-part methodological audit of the **Varieties of Democracy (V-Dem)** measurement pipeline (`v5–v16`, DOI: `10.23696/vdemds26`) and **all ten V-Dem Annual Democracy Reports (2017–2026)**, moving from a single-vintage stress test on the **Republic of India (`country_id == 39`, `IND`)** (White Paper I) to a twelve-release longitudinal archive audit (White Paper II) and a 179-country global and publication-layer audit (White Paper III). Also includes a gated prompt workflow for cross-model LLM benchmarking against **Google Gemini**.

## Published White Papers & Companion Releases (`v1.4.0`)

All compiled publication PDFs (10 PDFs total spanning White Papers I–III, the 34-page 10-Year Forensic Companion, Plain-English Visual Explainers, and the 1-page V-Dem Errata Memo) and their cryptographic checksum manifest (`RELEASE_SHA256SUMS.txt`) are bundled under GitHub Release **[`v1.4.0`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0)** (PDF binaries are kept out of Git history via `.gitignore`):

| Document | Scope | Release PDF (`v1.4.0`) | Markdown / HTML Companion |
| :--- | :--- | :--- | :--- |
| **White Paper I** | Single-vintage `v16` forensic audit (India stress test; 6 figures + 14 Appendix A cards) | [`VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf) | [`docs/notes/coder-77283-diagnostic-appendix.md`](./docs/notes/coder-77283-diagnostic-appendix.md) |
| **White Paper II** | Twelve-release longitudinal audit (`v5–v16`, 36 CSVs / 23.9 GB; Page 8 repaired in `v1.3.0`) | [`VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf) | [`docs/papers/cross-version-india-audit.md`](./docs/papers/cross-version-india-audit.md) |
| **White Paper III** | 179-country global audit (`v5–v16`) & 10-year Democracy Reports forensics (`2017–2026`; 6 figures + 8 Appendix A cards) | [`VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf) | [`docs/papers/wp3-democracy-reports-global-audit.md`](./docs/papers/wp3-democracy-reports-global-audit.md) |
| **WP1–WP2 Figure Explainers** | Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (12 pages) | [`VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf) | [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |
| **WP3 Figure Explainers** | Non-expert walkthrough for WP3 Figs 1–6 (7 pages) | [`VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf) | [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md#wp3-fig-1--global-retroactive-downward-drift-v5v16-179-polities) |
| **8-Page Visual Explainer Summary** | Concise plain-English illustrated synthesis of White Papers I–III (8 pages) | [`VDem_India_Trilogy_Visual_Explainer_8pp.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_India_Trilogy_Visual_Explainer_8pp.pdf) | [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |
| **Full Visual Explainer Guide** | Non-expert illustrated synthesis of White Papers I–III (18 pages, 14 charts, analogies & glossary) | [`VDem_India_Trilogy_Visual_Explainer_Full.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_India_Trilogy_Visual_Explainer_Full.pdf) | [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |
| **10-Year Democracy Reports Forensic Companion** | Standalone publication-layer audit of DR 2017–2026 (34 pages, 6 figures + inline guides, 8 Appendix A visual cards, 43-rule / 71-hit verbatim Appendix B) | [`VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf) | [`docs/papers/dr-forensic-companion-v1.4.0.html`](docs/papers/dr-forensic-companion-v1.4.0.html) |
| **10-Year Reports Plain-English Figure & Visual Explainers** | Non-expert illustrated guide to all 6 forensic charts &amp; 8 pattern cards with everyday analogies | [`VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf) | [`docs/explainers/dr-forensic-companion-explainers.md`](docs/explainers/dr-forensic-companion-explainers.md) |
| **Formal Technical Errata &amp; Pre-DR 2027 Inquiry** | Strictly factual 1-page errata memo to V-Dem editorial team &amp; 4 Co-PIs (8 machine-verifiable bugs) | [`VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf) | [`docs/errata/VDem_Formal_Errata_Technical_Inquiry_v1.4.0.md`](docs/errata/VDem_Formal_Errata_Technical_Inquiry_v1.4.0.md) |

* **Release Checksums:** Download [`RELEASE_SHA256SUMS.txt`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/RELEASE_SHA256SUMS.txt) and verify locally with `shasum -a 256 -c RELEASE_SHA256SUMS.txt` (see [`docs/releases/RELEASE_NOTES_v1.4.0.md`](./docs/releases/RELEASE_NOTES_v1.4.0.md) and [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](./docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md) for full release notes and errata).

## Exact Source Versions & Data Handling

To keep Git history lightweight while preserving byte-for-byte reproducibility, raw V-Dem datasets and PDFs are kept outside Git tracking (`vdem-archive/`):

1. **V-Dem v16 Country-Year (`Full+Others`):** March 2026 release (`V-Dem-CY-Full+Others-v16.csv`, DOI: `10.23696/vdemds26`).
2. **V-Dem v16 Coder-Level Archive:** March 2026 release (`Coder-Level-Dataset-v16.csv`, 824,711 global rows).
3. **V-Dem v16 Reference Manuals:** `codebook_v16.pdf`, `methodology_v16.pdf`, `countryunit_v16.pdf`, `Organization_Management_v16.pdf`, `structureofaggregation_v16.pdf`, `cautionary_notes.pdf`, `whats_new.pdf`, and `suggested_citation.pdf`.
4. **Longitudinal Archive (`v5–v16`, White Papers II & III):** 36 official CSV files (~23.9 GB) across Core, `Full+Others`, `Other`, and Coder-Level slices (`v9–v16`, ~14.9 GB) stored locally under `vdem-archive/extracted/`.
5. **Ten Annual Democracy Reports (`2017–2026`, White Paper III):** All ten flagship V-Dem Democracy Report PDFs (`620` pages, `295,396` words) cross-examined directly against V-Dem's archived Country-Year CSVs (`v7–v16`).
6. **Checksum Pinning & Legacy Schema Notes:** Verify tracked repository artifacts against [`SHA256SUMS.txt`](./SHA256SUMS.txt) (`shasum -a 256 -c SHA256SUMS.txt`). Note that `v11` and `v11.1` coder-level slices share an identical SHA-256 hash, `Country-Year_V-Dem_CSV_4.zip` unpacks `v5`, and `V-Dem-DS-CY+Others-v6.csv` uses both semicolon delimiters (`sep=";"`) and European decimal commas (`decimal=","`). `outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` spans `1789–2025` (`5,696` data rows across 8 deduplicated releases `v9.0–v16.0`, excluding duplicate `v11.1`), with `1789–1799` restricted to `v2csprtcpt` and `v2psoppaut` (11 rows per pair).

> **Full PDF Provenance & Checksums:** See [`docs/notes/SOURCE_DOCUMENTS.md`](./docs/notes/SOURCE_DOCUMENTS.md) and [`docs/notes/source_documents_manifest.csv`](./docs/notes/source_documents_manifest.csv) for exact page counts, official V-Dem URLs, and SHA-256 digests of all audited V-Dem methodology manuals and Democracy Report PDFs.

## Quick Start

> **Full Developer Runbook:** For step-by-step sequential commands, local `vdem-archive/` layout, expected runtimes, and exact verification checkpoints across all three white papers, see **[`REPLICATION.md`](./REPLICATION.md)**.

```bash
git clone https://github.com/ruralhuman/vdem-v16-audit-india.git
cd vdem-v16-audit-india
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### White Paper I — Single-Vintage `v16` India Audit

Place (or symlink) `V-Dem-CY-Full+Others-v16.csv` and `Coder-Level-Dataset-v16.csv` directly in the repository working directory (`.`), where these five WP1 scripts read inputs and write CSV outputs, then run:

```bash
python3 scripts/wp1_v16_india/audit_vdem_v16.py
python3 scripts/wp1_v16_india/audit_vdem_v16_deep.py
python3 scripts/wp1_v16_india/audit_vdem_coder_level.py
python3 scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py
python3 scripts/wp1_v16_india/audit_vdem_beta_weights.py
```

### White Paper II — Cross-Version `v5–v16` Longitudinal India Audit

```bash
python3 scripts/wp2_longitudinal/audit_vdem_cross_version_india.py   --archive-dir ./vdem-archive/extracted   --v16-csv ./vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv   --out-dir ./outputs/wp2_longitudinal
python3 scripts/wp2_longitudinal/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/wp2_longitudinal/reconcile_audit_nuances.py --outputs-dir ./outputs --readme ./README.md
```

### White Paper III — 179-Country Global & 10-Year Democracy Reports Audit

```bash
python3 scripts/wp3_global_reports/wp3_global_retroactive_drift.py
python3 scripts/wp3_global_reports/wp3_row_vintage_flips.py
python3 scripts/wp3_global_reports/wp3_copi_sensitivity_matrix.py
python3 scripts/wp3_global_reports/wp3_global_coder_forensics.py
python3 scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py
python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py
python3 scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py
python3 scripts/wp3_global_reports/wp3_make_figures.py
python3 scripts/wp3_global_reports/wp3_make_appendix_cards.py
```

### Ten-Year Democracy Reports Forensic Companion (`v1.4.0` — `scripts/dr_forensics/`)

```bash
python3 scripts/dr_forensics/01_index_reports.py
python3 scripts/dr_forensics/02_forensic_qa_audit.py
python3 scripts/dr_forensics/03_india_and_rhetoric_audit.py
python3 scripts/dr_forensics/04_compile_paper_assets.py
python3 scripts/dr_forensics/05_build_figures_and_manuscript.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
  python3 scripts/dr_forensics/05b_make_explainer_cards.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
  python3 scripts/dr_forensics/06_build_manuscript_pdf_weasyprint.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
  python3 scripts/builders/build_dr_forensics_explainer_pdf.py
```

## Cross-Model LLM Benchmarking

See [`PromptGuide.md`](./PromptGuide.md) for the full six-step gated prompt sequence, baseline **Google Gemini** checkpoints, known script edge cases, and a three-layer comparison rubric (script/metric checksums, rank vs. regime-label interpretation, and counterargument handling) for comparing Claude, GPT, open-weight models, or local coding agents.

## Repository Structure

```text
vdem-github-repo/
├── README.md                                     # Visual index, figure explainers & quick-start guide
├── REPLICATION.md                                # Full end-to-end replication protocol
├── CITATION.cff                                  # Citation metadata manifest (Trilogy v1.4.0)
├── SHA256SUMS.txt                                # Verified cryptographic checksums of all tracked files
├── PromptGuide.md                                # Cross-model LLM audit protocol
├── requirements.txt                              # Python dependencies
├── docs/
│   ├── papers/                                   # Markdown & standalone HTML paper companions (WP2, WP3, 10-Yr Companion)
│   ├── explainers/                               # Plain-English figure & visual explainers (WP1–WP3 & 10-Yr Companion)
│   ├── errata/                                   # Formal 1-page V-Dem Errata & Technical Inquiry (MD + HTML)
│   ├── releases/                                 # RELEASE_NOTES_v1.*.md, PATCH_LOG_* & PATCH_ERRATA_*
│   └── notes/                                    # SOURCE_DOCUMENTS.md, coder-77283 diagnostic, grok note, NOTES.md
├── scripts/
│   ├── wp1_v16_india/                            # White Paper I v16 snapshot, coder-level & figure/card scripts
│   ├── wp2_longitudinal/                         # White Paper II v5–v16 longitudinal drift & figure scripts
│   ├── wp3_global_reports/                       # White Paper III 179-country global & report forensics scripts
│   ├── dr_forensics/                             # Ten-Year Forensic Companion pipeline (01–06 + 05b card builder)
│   ├── cross_study/                              # Cross-study WGI / Fitch SRM / SCM synthesis (Tests 1–3)
│   ├── builders/                                 # Publication PDF/HTML builders (WP1–WP3 & Visual Explainers)
│   └── maintenance/                              # Archived historical cleanup/patch scripts (v1.3.5–v1.3.6)
├── outputs/
│   ├── wp1_v16_india/                            # White Paper I verified CSVs & JSONs
│   ├── wp2_longitudinal/                         # White Paper II verified CSVs & JSONs
│   ├── wp3_global_reports/                       # White Paper III global audit CSVs & JSONs
│   ├── dr_forensics/                             # Ten-Year Forensic Companion CSVs + latex/ (.tex & .bib)
│   └── cross_study/                              # Cross-study sovereign-credit & SCM CSVs/JSONs
├── images/
│   ├── README.md                                 # Visual gallery index
│   ├── covers/                                   # Cover artwork
│   ├── wp1/                                      # WP1 figures (1–6) & Appendix A flaw cards (01–14)
│   ├── wp2/                                      # WP2 longitudinal figures (1–3) & 6-panel poster
│   ├── wp3/                                      # WP3 global figures (1–6) & Appendix A cards (01–08)
│   ├── dr_forensics/                             # Ten-Year Forensic Companion figures (1–6) & cards (01–08)
│   └── cross_study/                              # Cross-study synthesis visual plates
└── releases/                                     # (gitignored) Compiled release PDFs, ODT & RELEASE_SHA256SUMS.txt
```

> Raw V-Dem archives (`vdem-archive/`), local PDF build helpers (`local_build/`), raw terminal logs (`outputs/wp3_global_reports/*.txt`), and compiled PDF binaries (`releases/`) are excluded from Git tracking via `.gitignore`; all compiled PDFs are distributed directly via [GitHub Releases (`v1.4.0`)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0).

## Figure Explainers

Non-expert walkthroughs for all **21 quantitative figures** across White Papers I–III (`15` charts) and the **10-Year Democracy Reports Forensic Companion** (`6` charts)—also available as standalone PDFs under [`v1.4.0`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0), in [`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md), and in [`docs/explainers/dr-forensic-companion-explainers.md`](./docs/explainers/dr-forensic-companion-explainers.md).

### WP1 Fig 1 — Multiplicative Drag & Coder Attrition

![WP1 Fig 1](images/wp1/wp1_fig6_multiplicative_drag_and_nr.png)

This figure connects **how V-Dem combines scores** (Panel A) to **how many experts are actually left doing the rating** (Panel B) for India from 2010 to 2025.

#### Panel A: Multiplicative Drag on Electoral Democracy (2010–2025)

* **Additive Polyarchy (`v2x_api`, blue circles):** Cushions weak areas; sits at **0.631** in 2025 (above the $0.50$ RoW cutoff).
* **Electoral Democracy (`v2x_polyarchy`, red squares + 68% HPD band):** Hybrid headline index; drops to **0.377** in 2025.
* **Multiplicative Polyarchy (`v2x_mpi`, dashed orange triangles):** Multiplies components so low pillars drag the index sharply; falls to **0.123** in 2025.

#### Panel B: Expert Coder Attrition (`*_nr`, 2010–2025)

* **EMB Autonomy (`v2elembaut_nr`, green):** Drops from $21$ (2010) to **11** (2025).
* **Media Censorship (`v2mecenefm_nr`, purple):** Drops from $18$ (2010) to **8** (2025).
* **Transparent Laws (`v2cltrnslw_nr`, red) & High Court Independence (`v2juhcind_nr`, brown):** Both fall from $18$ (2010) down to **5** in 2025.

#### Caveats & Summary Explainer

* **Formula vs. reality:** Aggregation sensitivity illustrates how cutoffs depend on math, not that a formula is inherently invalid.
* **Coder count ($n_r$) $\ne$ coder quality:** Lower counts raise variance and small-sample risk without proving directional bias on their own.

> **What this figure shows:** India's 2010–2025 V-Dem trajectory reflects both **aggregation-rule sensitivity** and **shrinking expert panels**. In **Panel A**, V-Dem's headline Electoral Democracy Index ($0.377$ in 2025, inside its 68% uncertainty band) lands between a more forgiving additive index ($0.631$, still above the $0.50$ cutoff) and a harsh multiplicative index ($0.123$). In **Panel B**, active coder counts (`*_nr`) fall steadily across the same period—from $18$–$21$ in 2010 down to $11$ for EMB Autonomy, $8$ for Media Censorship, and $5$ for both Transparent Laws and High Court Independence in 2025.

---

---

### WP1 Fig 2 — Selective Attrition Bias & Rating Polarization

![WP1 Fig 2](images/wp1/wp1_fig5_attrition_bias_and_polarization.png)

This figure pairs two diagnostics about the experts who rate India in V-Dem: **who left the panel over the last decade** (Panel A) and **how sharply the remaining experts disagree with one another** (Panel B).

#### Panel A: Selective Attrition Bias (Exiting vs. Remaining Coders)

Think of Panel A as a **survivorship check** on a $0$–$4$ raw rating scale (higher = better/more democratic):

* **Green bar:** Coders who *exited* after the `2013/14` baseline—and started out noticeably more optimistic.
* **Slate-blue bar:** Coders who *remained* on the panel at the `2013/14` baseline.
* **Rust-red bar:** Those same *remaining* coders at the `2024/25` latest reading.
* **$\Delta_0$ label:** The starting gap between exiting and remaining coders at baseline (from **+0.86** on Election Free & Fair and **+0.75** on EMB Autonomy down to **+0.21** on Opposition Autonomy).

#### Panel B: Raw Expert Rating Polarization (2024–2025)

Panel B shows **100% stacked bars** of how active India coders split across the $0$–$4$ codebook scale ($0$ = worst in dark red, $4$ = best in dark blue), with internal numbers showing exact coder counts:

* **Wide dispersion on top items:** **Election Free & Fair** (`v2elfrfair`, $n = 14$) spans every rung ($2, 1, 2, 5, 4$); **EMB Autonomy** (`v2elembaut`, $n = 11$) hits all five rungs ($3, 4, 2, 1, 1$); **High Court Independence** (`v2juhcind`, $n = 5$) spans $0$–$3$ ($1, 1, 1, 2$).
* **Tighter clustering at the bottom:** **CSO Repression** (`v2csreprss`, $n = 8$) and **Harassment of Journalists** (`v2meharjrn`, $n = 8$) sit in the lower-middle bands with zero coders at $3$ or $4$.

#### Caveats & Summary Explainer

* **Raw counts, not final indices:** Unadjusted ordinal coder ratings and small $n$ counts ($5$–$14$) prior to IRT estimation.
* **Attrition $\ne$ proof of bias alone:** A positive $\Delta_0$ shows differential exit, not *why* coders left (retirement, non-response, or topic shifts).

> **What this figure shows:** India's V-Dem expert panel reflects both **selective attrition** and **wide coder disagreement** on core indicators. In **Panel A**, coders who exited after the `2013/14` baseline consistently started with higher $0$–$4$ scores than remaining coders (gaps from $+0.21$ on Opposition Autonomy to $+0.86$ on Election Free & Fair), while remaining coders also moved downward by `2024/25`. In **Panel B**, active `2024–2025` raters remain strongly polarized on indicators like Election Free & Fair and EMB Autonomy—spanning nearly the full $0$–$4$ scale—whereas CSO Repression and Harassment of Journalists cluster more tightly in the lower-middle bands.

---

---

### WP1 Fig 3 — Bridge vs. India-Only Coders

![WP1 Fig 3](images/wp1/wp1_fig4_bridge_vs_india_only_coders.png)

This figure compares two groups of V-Dem experts who rated India on five core indicators: **Cross-Country Bridge Coders (South Asia)** (blue-slate bars, experts who also score neighboring countries to anchor scales) versus **India-Only Coders (Uncalibrated)** (red-rust bars, experts focused only on India). The central takeaway is that **who is on the panel—and how long they have been rating—strongly shapes both the level of India's scores and how sharply they appear to fall**.

#### Panel A: Latest Score Level ($0$–$4$ Scale, 2024/2025)

Panel A shows average raw expert scores (higher = more democratic/independent/transparent). On **4 of the 5 indicators**, bridge coders rate India substantially higher than India-only coders:

* **High Court Independence ($2013 \to 2025$, $n=5$):** Bridge coders average **2.67** ($n=3$) vs. **0.50** ($n=2$) for India-only coders.
* **Transparent Laws ($2013 \to 2025$, $n=5$):** Bridge coders average **3.00** ($n=2$) vs. **1.33** ($n=3$) for India-only coders.
* **Media Censorship ($2013 \to 2025$, $n=8$):** Bridge coders average **2.33** ($n=3$) vs. **1.00** ($n=5$) for India-only coders.
* **Election Free & Fair ($2014 \to 2024$, $n=14$):** Bridge coders average **3.14** ($n=7$) vs. **2.00** ($n=7$) for India-only coders.
* **EMB Autonomy ($2013 \to 2025$, $n=11$):** The one reversal—bridge coders average **1.00** ($n=4$), lower than **1.57** ($n=7$) for India-only coders.

#### Panel B: 10–12 Year Trajectory (Mean Within-Coder Change, $2013/14 \to 2024/25$)

Panel B tracks **average change among coders present across the window** (bars left of $0.0$ mean scores fell):

* **High Court Independence:** Bridge coders show **+0.00** (no net change) vs. **-2.50** for India-only coders.
* **Transparent Laws:** **-0.50** (bridge) vs. **-1.33** (India-only).
* **Media Censorship:** **-0.67** (bridge) vs. **-2.40** (India-only).
* **Election Free & Fair:** **-0.14** (bridge) vs. **-1.00** (India-only).
* **EMB Autonomy:** The reverse again—bridge coders drop **-2.25**, a steeper fall than **-1.29** for India-only coders.

#### Caveats & Summary Explainer

* **Very small $n$ counts:** Several bars rest on only 2 to 7 coders per subgroup, so one or two raters can swing averages dramatically.
* **Raw vs. IRT-calibrated scores:** These are *raw* expert means before V-Dem's measurement model weights, anchors, or adjusts for coder reliability.

> **What this figure shows:** Expert assessments of India in V-Dem split sharply depending on whether raters are regional South Asian bridge coders or India-only coders. In **Panel A** (2024/2025 raw $0$–$4$ means), bridge coders assign much higher scores than India-only coders on High Court Independence ($2.67$ vs. $0.50$), Transparent Laws ($3.00$ vs. $1.33$), Media Censorship ($2.33$ vs. $1.00$), and Election Free & Fair ($3.14$ vs. $2.00$), while rating EMB Autonomy lower ($1.00$ vs. $1.57$). In **Panel B** (10–12 year within-coder changes), India-only coders register steep drops on courts ($-2.50$), media ($-2.40$), and elections ($-1.00$), whereas bridge coders show $+0.00$ on courts and $-0.14$ on elections—but a steeper $-2.25$ drop on EMB autonomy. Small sample sizes ($n=2$ to $n=7$ per group) mean these gaps should be read as diagnostic evidence of coder-panel sensitivity rather than a definitive verdict on any single institution.

---

---

### WP1 Fig 4 — League-Table Ranks & 68% HPD Overlap

![WP1 Fig 4](images/wp1/wp1_fig3_ranks_85_120_hpd_overlap.png)

This chart makes a simple point about **false precision**: a single headline rank (like **#106**) looks exact, yet once you plot each country’s uncertainty range, India sits inside a wide statistical tie band.

#### How to Read the Chart

* **Horizontal axis ($0.25$ to $0.65$):** V-Dem’s 2025 Electoral Democracy Index (`v2x_polyarchy`), where higher scores mean higher estimated electoral democracy.
* **Vertical axis (top to bottom):** Countries ranked from **#85 (Fiji)** down to **#120 (Türkiye)**, with **#106 India** highlighted in a horizontal rose band.
* **Dots and whiskers:** Each dot is the best-estimate score; each horizontal bar is the **68% HPD (Highest Posterior Density) interval**—roughly the plausible range around that estimate given model uncertainty.
* **Shaded vertical column ($0.333$ to $0.422$):** India’s own 68% uncertainty band around its $0.377$ point estimate.
* **Green dashed line ($0.50$):** V-Dem’s "Regimes of the World" (RoW) electoral-democracy cutoff.

#### What Stands Out & Caveats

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

---

### WP1 Fig 5 — Partial Residuals for Population & GDP

![WP1 Fig 5](images/wp1/wp1_fig2_partial_residuals_pop_gdp.png)

This figure tests whether a country’s **population size** is associated with lower V-Dem scores *after* accounting for how rich the country is (GDP per capita). In plain terms, it asks: **do bigger countries get penalized on V-Dem scores even when you compare them to countries at the same income level?**

#### How to Read Both Charts

Each dot is a country. Both axes use **residuals**—meaning “what is left over after subtracting out GDP per capita”:

* **Horizontal axis (left/right):** *Population surprise.* Dots further to the **right** have much larger populations than you would expect for their income level (e.g., India, China, USA, Indonesia, Brazil). Dots near $0$ are typical for their income (e.g., Denmark, Sweden, Switzerland).
* **Vertical axis (up/down):** *V-Dem score surprise.* Dots **above $0$** score higher than expected for their income; dots **below $0$** score lower than expected.
* **Red trendline:** The overall slope across countries. A downward tilt means larger-than-expected populations tend to line up with lower-than-expected V-Dem scores.

#### Panel A: Electoral Violence (`v2elpeace`) vs. Population ($n = 157$)

* **What it measures:** Whether elections are relatively peaceful (higher = less electoral violence/intimidation).
* **The pattern:** A clear downward slope (**slope $= -0.484$**, **partial $r = -0.388$**, **$p < 0.0001$**).
* **Notable outliers:** Small-to-mid European countries (Denmark, Switzerland, Sweden) sit near the center/slightly positive; populous countries (India, USA, Brazil, Nigeria, Indonesia, Mexico) cluster on the right and mostly below the line—with **India** sitting far to the right and around $-1.1$ to $-1.2$ (and Mexico even lower on the vertical axis).

#### Panel B: Electoral Democracy (`v2x_polyarchy`) vs. Population ($n = 171$)

* **What it measures:** V-Dem’s headline electoral democracy index.
* **The pattern:** A much gentler, yet still statistically detectable, downward slope (**slope $= -0.070$**, **partial $r = -0.228$**, **$p = 0.0011$**).
* **Notable outliers:** **China** is far to the right and well below the line ($\approx -0.48$), while **Brazil** is well *above* the line ($\approx +0.27$) despite a large population. **India** sits far right and slightly below zero (around $-0.08$).

#### Caveats & Summary Explainer

* **Correlation is not proof of causation (or bias):** Even if the slope is statistically significant, a scatter plot alone cannot separate *measurement/scale effects* (e.g., more elections, larger media ecosystems, harder-to-monitor logistics) from *real-world governance differences*.
* **High-leverage endpoints:** A handful of massive countries (especially India on the right in both panels, and China in Panel B) pull strongly on regression lines.

> **What this figure shows:** Even after adjusting for income per capita, more populous countries tend to receive lower V-Dem scores—most noticeably on electoral violence (**Panel A**, partial $r = -0.388$, $p < 0.0001$) and, more modestly, on the headline electoral democracy index (**Panel B**, partial $r = -0.228$, $p = 0.0011$). Each point represents a country’s “leftover” score once GDP per capita is removed, so moving right signals a larger population than income alone would predict and moving down signals a lower V-Dem score than expected. India sits near the far right edge in both panels—markedly below expected electoral-peace levels in Panel A and slightly below the income-adjusted baseline in Panel B—while major exceptions like Brazil (above the line in Panel B) show that population size does not dictate every country’s outcome.

---

---

### WP1 Fig 6 — V-Dem Collapse vs. World Bank WGI & Coder-Count Deficits

![WP1 Fig 6](images/wp1/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png)

This figure pairs two side-by-side charts to make a single core argument: **V-Dem’s steep downgrade of India does not match other major governance benchmarks (Panel A), and that downgrade happens inside a global system where a large share of countries are rated by very small expert panels (Panel B).**

#### Panel A: India’s V-Dem Drop vs. World Bank Governance Scores (2010–2024)

Think of Panel A as a **divergence chart** comparing two different scorecards for India over the same 15-year window:

* **Left axis ($0.30$ to $0.75$) — V-Dem scores:**
  * **Electoral democracy (`v2x_polyarchy`, dashed orange squares):** Starts high ($\approx 0.67$ in 2010–2011), drops sharply after 2014, and levels off near $\approx 0.38$–$0.40$ in the early 2020s.
  * **Rule of law (`v2x_rule`, solid red circles):** Tracks closely with the orange line—flat around $\approx 0.60$–$0.61$ through 2014, then slides down to $\approx 0.41$ by 2023–2024.
* **Right axis ($-0.6$ to $+0.6$) — World Bank Worldwide Governance Indicators (WGI):**
  * **Government Effectiveness (`e_wbgi_gee`, green diamonds):** Moves in the *opposite* direction—climbing from roughly $-0.1$ in 2010 to around $+0.4$–$0.5$ after 2015, dipping slightly around 2021, and staying elevated ($\approx 0.4$) through 2024.
  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($+0.063$ in 2010 down to $-0.184$ in 2021) before recovering to $-0.039$ in 2024—a much shallower, partial reversal than V-Dem’s drop.
  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.50$ (`-0.491` in 2011; `-0.503` in 2012) to `-0.295` in 2024.

**Plain-language takeaway:** If India’s state capacity and basic administrative order had collapsed the way V-Dem’s steep lines suggest, you would expect World Bank effectiveness and corruption-control indicators to fall alongside it. Instead, the two measurement systems split sharply after 2014.

> **Reading caveat:** Panel A uses a **dual y-axis**—two different scales stacked on one plot—which makes visual slopes easy to over-interpret unless you check the numbers on each side.

#### Panel B: Global 2025 Coder-Count Deficits

Panel B zooms out from India to ask a **sample-size / staffing question** across V-Dem’s 2025 indicators:

* Each horizontal bar shows the **percentage of coded countries in 2025** that fall short of V-Dem’s typical coder-count expectations:
  * **Amber/yellow + dark red total ($n_r < 5$):** Below the “5-coder assumption” often treated as a comfortable baseline in casual readings.
  * **Dark red segment ($n_r \le 3$):** Countries crossing a stricter “do not use” / very-thin-panel threshold (the parenthetical numbers in the labels).
* **Highest-deficit items shown:**
  * **High Court Independence ($n = 179$):** **48.0%** below 5 coders (**11.2%** at 3 or fewer).
  * **Electoral Violence ($n = 47^*$) & Vote Buying ($n = 47^*$):** Roughly **40.4%–42.6%** below 5 coders, with **21.3%–23.4%** at 3 or fewer (the asterisk/dagger notes indicate smaller election-subset denominators or special indicator caveats).
  * **Media Censorship ($n = 179$) & Barriers to Parties ($n = 179$):** Lower than court independence, yet still **36.9%** and **29.6%** below 5 coders.

**Plain-language takeaway:** A headline democracy rank can look like a precise, objective measurement, yet on many core inputs—especially judicial independence and election-specific items—a third to nearly half of countries sit below a 5-coder cushion.

#### Summary Explainer

> **What this figure shows:** V-Dem’s sharp downward curve for India after 2014 stands out against more resilient—or rising—World Bank governance scores, while global 2025 data reveals widespread thin-panel staffing across core indicators.
>
> On the left (**Panel A**), India’s V-Dem electoral democracy and rule-of-law scores fall steeply between 2014 and the early 2020s. Over the same period, the World Bank’s Government Effectiveness score rises substantially, Corruption Control edges upward from its early-2010s trough, and World Bank Rule of Law dips much less dramatically before rebounding.
>
> On the right (**Panel B**), horizontal bars show why caution is warranted when treating V-Dem sub-scores as uniformly well-sampled. In 2025, nearly half of coded countries (**48.0%**) fall below a 5-coder threshold on High Court Independence, and roughly three to four in ten fall short across several electoral and institutional measures—including a dark-red subset of countries at three coders or fewer. Together, the two panels argue that divergence from external benchmarks should be read alongside panel-size constraints and scale differences (not as automatic proof of total institutional collapse).

---

---

### WP2 Fig 1 — Country-Year Retroactive Drift (2000–2025)

![WP2 Fig 1](images/wp2/wp2_fig1_india_country_year_drift.png)

This chart shows **retroactive revision drift**—how much V-Dem’s latest release (`v16`) changed India’s past electoral democracy scores (`v2x_polyarchy`) compared to earlier releases.

#### How to Read & What Stands Out

* **Axes & series:** Horizontal axis is historical year ($2000$–$2025$); vertical axis is `v16` minus an earlier release (below $0.00$ = downward revision; above $0.00$ = upward revision). Solid crimson is `v16 − earliest`; dashed navy is `v16 − v10`.
* **Mostly downward revisions:** Almost all points sit below zero, with `v16 − earliest` reaching a trough near $-0.12$ around **2016** before rebounding toward $0.00$ in **2023–2024**.
* **Vintage sensitivity:** In `2000–2004`, `v16 − v10` is more negative than `v16 − earliest`, and around `2010–2011` it rises near or slightly above $0.00$.

#### Caveats & Summary Explainer

* **IRT re-estimation:** New coders, anchors, or priors can revise historical years without proving bad faith.
* **Changing baselines:** `v16 − earliest` mixes different starting vintages across years.

> **What this figure shows:** Historical scores for India in V-Dem are not frozen in time; later releases frequently revise past years downward. Comparing `v16` against the earliest available release (`v16 − earliest`, crimson) shows persistent negative deltas across `2000–2024`, reaching their deepest trough around `2016` before narrowing toward `2023–2024`. Comparing against a single fixed vintage (`v16 − v10`, navy) shows similar mid-to-late-2010s downward pressure while highlighting how sensitive revision deltas are to the chosen reference release.

---

### WP2 Fig 2 — Mean Sub-Component Delta Across Transition Checks

![WP2 Fig 2](images/wp2/wp2_fig2_india_component_decomp.png)

This bar chart breaks down **which parts of V-Dem’s electoral-democracy score shifted** across the audited release transitions, with negative bars extending left from $0.00$.

#### What Stands Out & Caveats

* **Zero movement on hard institutional facts:** Suffrage (`v2x_suffr`) and elected executive office (`v2x_elecoff`) have no visible bars.
* **Largest drops in expert-judged pillars:** Freedom of expression/information (`v2x_freexp_altinf`, $\approx -0.043$) and clean/free-and-fair elections (`v2xel_frefair`, $\approx -0.042$) lead the downward shift, pulling `v2x_polyarchy` ($\approx -0.032$) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, $\approx -0.007$).
* **Caveats:** Averages can hide opposing year-specific swings, and no error bars are shown.

> **What this figure shows:** When V-Dem’s historical scores for India move across releases, the revisions are concentrated in subjective expert-coded dimensions rather than formal institutional rules. Factual anchors like suffrage (`v2x_suffr`) and elected office (`v2x_elecoff`) show essentially zero average change across the transition checks, while freedom of expression/information (`v2x_freexp_altinf`, $\approx -0.043$) and free-and-fair elections (`v2xel_frefair`, $\approx -0.042$) experience the largest average downward shifts—pulling the headline `v2x_polyarchy` index down ($\approx -0.032$) alongside a smaller average shift in freedom of association (`v2x_frassoc_thick`, $\approx -0.007$).

---

### WP2 Fig 3 — Inter-Coder Dispersion Over Time

![WP2 Fig 3](images/wp2/wp2_fig3_india_coder_spread.png)

This line chart tracks **coder disagreement over time** (`Inter-Coder Std. Dev.`, raw `0–4` scale) for India across four focus indicators in the deduplicated `v16` coder archive (`1900–2025`): `v2csprtcpt` (civil society participation), `v2juhcind` (High Court independence), `v2mecenefm` (media censorship), and `v2psoppaut` (opposition autonomy).

#### What Stands Out & Caveats

* **Emergency-era spike:** Multi-decade plateaus give way to a sharp shared spike during `1975–1977` (peaking near `1.73–1.77` for `v2psoppaut` and `v2mecenefm`).
* **Post-2014 divergence:** `v2juhcind` climbs near `1.30` and `v2mecenefm` reaches `1.20–1.40` by `2024–2025`.
* **Caveats:** Disagreement $\ne$ error on its own, and small panels can produce narrow spikes.

> **What this figure shows:** Inter-coder disagreement on India's V-Dem focus indicators has shifted across historical regimes, with a sharp 1975–1977 spike and renewed post-2014 dispersion.

### WP3 Fig 1 — Global Retroactive Downward Drift (`v5–v16`, 179 Polities)

![WP3 Fig 1](images/wp3/wp3_fig1_global_retroactive_drift.png)

This figure scales White Paper II's longitudinal drift test from India to **all 179 contemporary polities** across 16 official V-Dem Country-Year vintages (`v5`–`v16`). It asks: **did V-Dem revise only India downward across software releases, or did the entire planet shift—and was that shift symmetric across regions?**

#### Panel A: Regional Asymmetry in Retroactive Drift (179 Polities)

* **Dark navy bars (`v16 − earliest`, 2000–2024):** Average revision delta between each calendar year's earliest archive release and `v16`, with the share of countries revised net downward in parentheses.
* **Crimson bars (`v16 − v10` fixed control, 2000–2019):** Removes vintage confounding by holding the baseline strictly at `v10`.
* **The East–West asymmetry:** **Western Europe & North America** behaves symmetrically under the fixed `v10` control—**50.0%** negative, mean `−0.001` on EDI (and `+0.002` positive on LDI; Switzerland and Denmark recorded `0/20` negative years). By contrast, **Sub-Saharan Africa (88%)**, **MENA (86%)**, and **Eastern Europe & Central Asia (80%)** moved heavily downward.

#### Panel B: Fixed-Year Revision Trajectories (Global vs. India)

* **Global averages stay below zero across every calendar year:** Treating nations independently, **153 of 179 countries (85.5%, country-level sign test p = 4.32 × 10⁻²³; fixed `v10`: 136/179, p = 1.91 × 10⁻¹²)** moved net downward, alongside **3,349 of 4,457 country-years (75.1%)** revised downward against earliest release ($p = 8.24 \times 10^{-247}$) and **68.3%** against fixed `v10` ($p = 2.39 \times 10^{-105}$).
* **India tracks below the global average:** India's `v16 − earliest` curve (crimson triangles) sits negative in **25 of 25 years**, reaching its deepest trough (`−0.1244`) on fixed calendar year `2016` versus `v7.0`.

#### Caveats & Summary Explainer

* **Bayesian re-estimation vs. symmetry:** Updating latent-variable models with new bridge coders or priors (`U(-6,6) → N(0,6)`) naturally produces revisions, yet unbiased updating should center near zero globally—not stay symmetric in Western democracies while drifting systematically downward across the Global South and 14 of Earth's 15 most populous states (`93.3%`).

> **What this figure shows:** Retroactive downward drift in V-Dem (`v5`–`v16`) is a **global yet regionally asymmetric** phenomenon. While Western Europe and North America updated symmetrically around zero against fixed `v10`, non-Western regions and mega-populous states shifted predominantly downward—confirming that historical baselines depend materially on which dataset release a researcher downloads.

---

### WP3 Fig 2 — Retroactive Regime Rewriting (`RoW`, `v8–v16`) & Erased Autocracy Majority

![WP3 Fig 2](images/wp3/wp3_fig2_row_rewrites_and_india.png)

This chart illustrates what happens when small, silent retroactive score revisions cross V-Dem's crisp **Regimes of the World (`RoW`)** cutoffs: historical democracy/autocracy labels rewrite themselves across editions.

#### Panel A: India's Retroactively Rewritten Regime History (`v8–v16`)

* **Rows = fixed calendar years (`2014–2025`); columns = V-Dem dataset releases (`v8` to `v16`).**
* **Reading across any fixed row shows history moving:** Calendar years `2017` and `2018` were contemporaneously rated solid green **`ED`** (Electoral Democracy) in `v8` and `v9`, then slid into light green **`ED−`**, and finally flipped to amber **`EA+`** (Electoral Autocracy) starting in `v13`. Calendar year `2019` shifted from **`ED−`** (`v10`) → **`EA+`** (`v11–v12`) → solid crimson **`EA`** (`v13–v16`).

#### Panel B: The Erased Autocracy Majority (`Autocracies − Democracies`)

* **Values above `0` (pink zone):** Autocracies outnumber democracies globally. **Values below `0` (teal zone):** Democracies outnumber autocracies.
* **The self-erasing headline:** The solid crimson line shows **contemporaneous** release counts—spiking to **`+5` (`92` Aut vs. `87` Dem)** in `2019` (DR 2020's headline *"first time since 2001"*) and **`+1` (`90` vs. `89`)** in `2021`. The dashed amber (`v15`) and dotted navy (`v16`) lines show how V-Dem retroactively rewrote both years back below zero (`−7` and `−5`), allowing DR 2025 to re-announce `2024` (`91` vs. `88`) as *"the first time in over 20 years."*

#### Caveats & Summary Explainer

* **Crisp boundary fragility:** Many retroactive flips happen near borderline `ED− / EA+` thresholds where small posterior shifts cross a binary cutoff without reflecting new historical facts.

> **What this figure shows:** Across `v8`–`v16` (`2000–2023`), **354 country-years (`8.27%`)** flipped `RoW` tier across **82 countries (`45.8%`)**, including **187 binary Democracy ↔ Autocracy flips** across **49 countries (`27.4%`)**. Without vintage freezes or errata logs, landmark global milestones and single-country breakdown dates shift retroactively across editions.

---

### WP3 Fig 3 — Replicating the Four Co-PIs' Dissent on V-Dem `v16`

![WP3 Fig 3](images/wp3/wp3_fig3_copi_sensitivity_dashboard.png)

Between 2024 and 2026, **four of V-Dem's five Principal Investigators** (Coppedge, Gerring, Knutsen, & Teorell) published dissenting commentaries in the back of the Democracy Reports. This figure replicates two of their core statistical arguments directly on `v16`.

#### Panel A: "The India Effect" on Global Democratic Population Share

* **Solid crimson line (All 179 polities):** Plunges sharply in `2017` when `v16` reclassifies India (~18% of humanity) into Electoral Autocracy—driving a **`−25.74` percentage-point** drop from `52.2%` (`2012`) to `26.4%` (`2025`).
* **Dashed navy line (Excluding India):** Moves much more gently from `41.7%` to `32.2%` (**`−9.51` pp**)—proving India alone accounts for **`63.1%`** of the headline population-weighted decline.

#### Panel B: `68% HPD` (~1 SD) vs. `95% CI` (`1.96 SD`) Significance Counts

* **Crimson bars (V-Dem Report standard, 68% HPD):** Flags `52` LDI declines and `51` EDI declines over `2015→2025`, plus `3` LDI declines in `2024→2025`.
* **Teal bars (Exact two-sided 95% difference test):** Cuts 10-year LDI declines by **`32.7%`** (`52 → 35`, leaving `133/179` or `74.3%` unchanged), EDI by **`35.3%`** (`51 → 33`), Clean Elections (`23 → 16`), and 1-year LDI (`3 → 2`).
* **Navy bars (Conservative non-overlapping 95% CIs):** Cuts 10-year LDI declines by **`53.8%`** (`52 → 24`, leaving **`148/179` or `82.7%`** unchanged), cuts 10-year EDI declines by **`56.9%`** (`51 → 22`), and eliminates **`100%`** of 1-year LDI declines (`0/179` in `2024→2025`).

#### Caveats & Summary Explainer

* **Neither view is "illegal"—both must be shown:** Population weighting answers *"how many people live in democracies?"* while equal weighting answers *"how is the average country trending?"* Showing only a population-weighted 68% headline without the ex-India sensitivity check and 95% bounds magnifies volatility.

> **What this figure shows:** Two analytical choices—population weighting dominated by India (`63.1%` of the drop) and using a loose `68%` (~1 SD) significance bar instead of the standard `95%` threshold—drive the majority of the headline global collapse reported in V-Dem's annual briefs.

---

### WP3 Fig 4 — Global Effective Sample Collapse (`Kish N_eff`) & Cross-Regional Bridge Silos (`v16`)

![WP3 Fig 4](images/wp3/wp3_fig4_global_coder_neff_and_bridges.png)

White Paper I demonstrated that India's 5 High Court coders collapse to `2.83` effective judges under IRT weighting and that India sits inside a regional South Asian bridge silo. Streaming all **824,711 global rows** of `Coder-Level-Dataset-v16.csv` tests whether both defects are worldwide.

#### Panel A: Nominal `nr` vs. Effective `Kish N_eff` Across All 179 Countries

* **Grey bars (`Nominal nr < 5`):** Countries visibly below V-Dem's 5-coder assumption (e.g., `48.0%` on High Court Independence).
* **Amber + Crimson bars (`Kish N_eff < 5` and `≤ 3`):** Once unequal IRT `*_beta` weights are accounted for, **`92.2%`** of all countries fall below `5` effective coders on High Courts (**`30.2%`** breach V-Dem's `≤ 3` "do not use" floor, including Sweden `2.85` and Australia `2.86`), **`86.6%`** on Media Censorship (`17` silent breaches passing nominal `nr ≥ 5` yet collapsing `≤ 3`), and **`83.8%`** on unconverged Transparent Laws. *(Under IRT Fisher-information `β²` weights, High Court Kish N_eff < 5 reaches **`99.4%`** (`178/179`; `64.8% ≤ 3`; India `2.10`).)*

#### Panel B: Cross-Regional Active Bridge Coders Across 18 G20 & Populous Polities

* **Horizontal bars:** Share of active `2024–2025` country experts who also code at least one country *outside* their home world region.
* **Stark calibration divide:** **58 of 179 polities globally (`32.4%`)** have zero cross-regional active bridges—including **India (`0/21`), Vietnam (`0/10`), Canada (`0/7`, zero bridges of any kind), Philippines (`0/8`), and South Korea (`0/14`)**—versus **USA (`52.2%`, `12/23`), France (`36.4%`), Italy (`30.8%`), China (`25.0%`), and Germany (`18.8%`)**.

#### Caveats & Summary Explainer

* **Indirect calibration chains:** A `0%` cross-regional bridge rate does not mean a country is completely disconnected from the global IRT network—it means cross-regional comparisons rely entirely on multi-hop indirect chains through neighboring countries rather than direct comparative anchors.

> **What this figure shows:** Nominal coder counts (`*_nr`) hide a worldwide effective-sample collapse affecting 8 to 9 in 10 countries on core judicial and media indicators, while one-third of all ranked polities lack a single active cross-regional bridge coder.

---

### WP3 Fig 5 — Cross-National Coder Polarization (`v16`) & The 6-Year Upstream CSV SD Bug (`v9–v14`)

![WP3 Fig 5](images/wp3/wp3_fig5_conf_polarization_and_sd_bug.png)

This dual-panel chart pairs a ten-country benchmark of expert disagreement against an upstream mathematical bug embedded inside V-Dem's official archived CSVs for six consecutive years.

#### Panel A: Confidence–Polarization Paradox Across 10 Benchmark Polities (`v16`)

* **Horizontal axis (`*_conf`, 0–1):** Mean self-reported expert confidence clusters tightly between `0.81` and `0.90` for all ten nations.
* **Vertical axis (`2025` inter-coder SD across 4 core raw indicators):** **India (`1.11`)**, **USA (`0.96`)**, and **Mexico (`0.91`)** sit at the top—meaning India's panel disagreement is **`10.86×` Sweden's (`0.10`)** and **`4.88×` Germany's (`0.23`)** despite virtually identical `~0.89–0.90` self-reported certainty.

#### Panel B: Six-Year Corrupted `v2xdl_delib_sd` in Official CSVs (`v9–v16`)

* **Horizontal dashed line (`0.50`):** **Popoviciu's mathematical upper bound**—no variable bounded on `[0, 1]` can ever have a standard deviation above `0.500`.
* **Crimson bars (`v9`–`v14`, DR 2019–2024):** Official archived CSVs shipped `v2xdl_delib_sd` with a global median of **`0.632–0.633`** (`0.596–0.666` across **`179/179` countries**, `113,523` all-year impossible cells (`1,074` terminal-year)) while LDI SD (navy line) stayed normal at `~0.044`.
* **Teal bars (`v15`–`v16`):** Silently fixed to `0.103–0.104` (`0/179 > 0.50`) with zero published errata.

#### Caveats & Summary Explainer

* **Disagreement vs. quality-control failure:** Panel A reflects polarized expert judgments across contested polities (requiring dispersion disclosure alongside point estimates), whereas Panel B is a strictly objective mathematical violation proving the absence of automated pre-release bounds validation in V-Dem's CSV pipeline.

> **What this figure shows:** Self-reported expert confidence does not separate tight Nordic consensus from 11× higher polarization in India, the USA, and Mexico—while an undetected upstream CSV bug shipped mathematically impossible standard deviations (`> 0.50` on `[0, 1]`) for 100% of countries across six consecutive releases.

---

### WP3 Fig 6 — Rhetorical Escalation, Institutional Distancing & Ten-Year Defect Matrix (`DR 2017–2026`)

![WP3 Fig 6](images/wp3/wp3_fig6_rhetoric_and_defect_timeline.png)

This figure summarizes the automated forensic text audit of all **10 V-Dem Annual Democracy Reports** (`2017–2026`; `620` pages, `295,396` words).

#### Panel A: Rhetorical Escalation & Four-Stage Disclaimer Distancing

* **Solid crimson line (Alarmist lexicon per 10,000 words):** Climbs **`5.89×`** from `21.3` (`2017`) and `29.5` (`2018`) to **`125.6` (`2025`)** and **`114.2` (`2026`)**.
* **Dashed navy line (Statistical uncertainty lexicon per 10,000 words):** Stays flat near `9.4–13.1`, pushing the **Alarm-to-Uncertainty Ratio** from `2.25×` (`2017–2018`) to `10.04×` (`2025–2026`).
* **Shaded background bands:** Mark the four-stage escalation of front-cover disclaimers—from `Stage 0` (none in `2017`) to `Stage 2` (`2025–2026`), which distances the Democracy Report from **the V-Dem Institute itself**.

#### Panel B: Ten-Year Forensic Audit Matrix (`DR 2017–2026`)

* **Crimson `×` cells:** Verified recurring defects by edition—including the 6-year corrupted DCI SD (`2019–2024`), 8-year `69 vs. 71` LDI diagram mismatch (`2018–2025`), 3 Indian statutory errors (`2018`, `2021`, `2024`), activist Substack/tracker citations, and DR 2026's deletion of the Methodology section alongside its `0.005%` 100× decimal error and Table 5 copy-paste bug.
* **Navy `D` cells (`2024–2026`):** Formal back-page dissenting commentaries by four of V-Dem's five Principal Investigators.

#### Caveats & Summary Explainer

* **Lexicon counting vs. editorial judgment:** Keyword density is a transparent, reproducible proxy rather than a substitute for close reading; its significance lies in converging with the Co-PIs' own verbatim criticism of *"inflated language"* (DR 2026, p. 42) and verifiable arithmetic/table defects.

> **What this figure shows:** Over ten annual editions, V-Dem's flagship Democracy Reports grew nearly six times more alarmist in vocabulary while uncertainty disclosure stayed flat, editorial QA errors persisted across years, the Methodology section was dropped in 2026, and four of five Principal Investigators broke publicly with the reports' framing.

### 10-Year Democracy Reports Forensic Companion (`DR 2017–2026`)

> Full standalone guide (with all 8 infographic pattern cards): [`docs/explainers/dr-forensic-companion-explainers.md`](./docs/explainers/dr-forensic-companion-explainers.md) · PDF: [`VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf)

#### DR Fig 1 — Ten-Year Rhetorical Escalation, India Focus, & Verified QA Defect Density (`DR 2017–2026`)

![DR Fig 1](images/dr_forensics/fig1_rhetoric_and_defects.png)

* **Everyday Analogy — The Smoke Alarm Sensitivity Knob:** Imagine a building whose fire alarm goes off six times louder every year—not because six times as many rooms caught fire, but because someone kept turning the sensitivity dial higher while skipping the annual battery and wiring inspection. Panel A tracks how loud the siren got; Panel B tracks the wiring errors piling up in the manual.
* **How to Read This Chart:** Panel A tracks three series across ten annual reports (`2017–2026`): dark navy bars measure headline crisis vocabulary per 10,000 words, the dashed amber line strips out running headers and technical stems (`autocratiz*`/`backslid*`) to isolate pure evaluative drama, and the crimson diamond line shows the ratio of crisis words to statistical uncertainty words. The shaded gray zone marks `2024–2026`, when four of V-Dem's five Principal Investigators began publishing formal dissenting notes (with the Lindberg exit callout clear of the legend). Panel B pairs India/Indian mentions (`328` total) against programmatically verified QA defect hits (`71` hits across `43` rules).
* **What It Really Means & Why It Matters:** In `2017`, V-Dem's own report warned that alarmist claims of democratic collapse were unwarranted (`18.4` crisis words per 10k; ratio `2.43×`). By `2025–2026`, crisis density surged more than sixfold (`112.3` and `97.9` per 10k; ratio `11.83×`)—pure evaluative drama still jumped `1.78×`—at the exact moment verified QA failures peaked in DR 2026 (`15` hits).

---

#### DR Fig 2 — Six-Year Popoviciu Bound Violation & Mixed Separators in Master Tables (`DR 2017–2026`)

![DR Fig 2](images/dr_forensics/fig2_popoviciu_six_year_bug.png)

* **Everyday Analogy — The 125% Rain Forecast:** By Popoviciu's inequality (1935), any score locked between `0.00` and `1.00` can never have a standard deviation larger than `0.500`. Printing `0.648` on a `[0, 1]` index is like a national weather service forecasting a 125% chance of rain every single day for six straight years.
* **How to Read This Chart:** The horizontal dashed crimson line at `0.50` marks the mathematical ceiling; the pink shaded region above it is mathematically impossible. Navy (Denmark) and amber (India) lines trace the exact Deliberative Component Index standard deviations (`DCI SD`) printed in V-Dem's master appendix tables from DR 2017 through DR 2026.
* **What It Really Means & Why It Matters:** Normal SDs in DR 2017–2018 (`0.016–0.150`) jumped into the impossible zone across DR 2019–2024 (`0.603–0.648`; `179/179` polities and `113,523` historical CSV cells), dropped overnight in DR 2025 (`0.034–0.114`) with zero errata, and DR 2026 Table A2 mixed European commas (`0,037`, p. 48) with periods (`0.119`, p. 49) inside the same table.

---

#### DR Fig 3 — The Shrinking Tape Measure: Dataset Revisions vs. Report Narratives for India

![DR Fig 3](images/dr_forensics/fig3_india_shrinking_tape_measure.png)

* **Everyday Analogy — The Shrinking Tape Measure:** Imagine writing down your height from ten years ago, trimming a quarter-inch off your tape measure every spring, and quietly overwriting the old notebook—so every year your history shrinks and threshold dates march backward.
* **How to Read This Chart:** Panel A holds fixed past calendar years (`2000–2025`) steady and compares India's Electoral Democracy score as originally published (dashed teal) against `v16` (solid navy), showing all `25` overlapping years revised downward. Panel B plots the printed report EDI/LDI scores alongside the shifting breakdown and onset dates printed in each edition.
* **What It Really Means & Why It Matters:** Unlogged retroactive re-estimation handed readers four contradictory India breakdown dates (`2019` in DR 2021, misprinted `'ED in 2020'` in DR 2022, `2018` in DR 2024, `2017` in DR 2025–2026) while pushing episode onset back to `2008/2009` (5–6 years before Modi took office) without updating the narrative.

---

#### DR Fig 4 — Ten-Year Forensic Audit Matrix Across 12 Defect & Governance Categories (`DR 2017–2026`)

![DR Fig 4](images/dr_forensics/fig4_forensic_matrix_10yr.png)

* **Everyday Analogy — The Restaurant Health-Inspection Scorecard:** One smudge on a menu is an honest typo; finding red inspection flags across every kitchen station for ten consecutive years demonstrates a systemic pipeline gap.
* **How to Read This Chart:** Columns span `DR '17` through `DR '26`; rows map 12 verified defect and governance categories. Crimson `×` marks programmatically or documentarily verified defects; dark navy `D` marks formal dissenting commentaries by four of V-Dem's five Principal Investigators.
* **What It Really Means & Why It Matters:** The 69-vs.-71 indicator diagram mismatch ran for 8 straight years, impossible Popoviciu SDs ran for 6 straight years, copy-editing typos appeared in all 10 editions, and DR 2026 hit peak failure density—deleting the Methodology section, printing two 100× decimal errors, and copy-pasting Table 4 into Table 5.

---

#### DR Fig 5 — Statistical Photo-Finish Around India (EDI Ranks `#85–#115`, `V-Dem v16 / 2025`)

![DR Fig 5](images/dr_forensics/fig5_india_peers_uncertainty_band.png)

* **Everyday Analogy — The Blurry Marathon Finish-Line Camera:** Imagine 26 runners crossing a finish line in a tight cluster while the camera is badly out of focus, yet organizers blast out exact integer places down to the single digit.
* **How to Read This Chart:** Each bar shows a country's 2025 Electoral Democracy estimate (dot) and 68% HPD whisker across Ranks `#85–#115`. Any bar touching India's pink vertical band (`[0.333, 0.422]`) is statistically tied with India under V-Dem's own math; the dashed navy line marks the `0.50` RoW cutoff.
* **What It Really Means & Why It Matters:** India (`#106`) overlaps `25` peer nations from `#92` Sierra Leone to `#119` Serbia, while twelve nations straddle the `0.50` regime cliff—showing why deterministic integer league tables manufacture false precision.

---

#### DR Fig 6 — Downstream Propagation: V-Dem Coder Fragility Predicts Sovereign Credit Blur (`n = 171`)

![DR Fig 6](images/dr_forensics/fig6_downstream_credit_noise_propagation.png)

* **Everyday Analogy — The Wobbly Ruler Wired Into a Bank's Mortgage Calculator:** Measurement wobble inside five arguing expert ratings does not stay in an academic notebook—it propagates through World Bank WGI straight into bond-market spreadsheets that price national borrowing risk.
* **How to Read This Chart:** Horizontal bars show FDR-corrected correlations across `171` sovereigns between upstream V-Dem measurement-fragility metrics and Fitch's Sovereign Rating Model (SRM) 90% empirical credit-rating blur.
* **What It Really Means & Why It Matters:** Higher V-Dem posterior SD (`+0.461`, `q < 0.001`), raw inter-coder SD (`+0.262`, `q < 0.001`), IRT weight inequality (`+0.255`, `q < 0.001`), and collapsing Kish effective sample ratios (`−0.182`, `q = 0.014`) all significantly predict noisier sovereign credit evaluations even after controlling for GDP per capita, population, and world region.
## Visual Gallery (Appendix A Public-Explainer Plates)

For detailed walkthroughs of all **21 quantitative charts** (`WP1 Figs 1–6`, `WP2 Figs 1–3`, `WP3 Figs 1–6`, and `DR Companion Figs 1–6`), see [Figure Explainers](#figure-explainers) above. The table below collects all **31 Appendix A infographic plates** across White Papers I–III and the 10-Year Forensic Companion.

| Figure | Paper | Caption |
| :--- | :--- | :--- |
| ![WP1 Flaw 01](images/wp1/wp1_flaw_01.png) | WP1 | **Flaw #1 — The Empty Judge's Table:** Systemic breach of V-Dem's 5-coder minimum (`nr < 5` up to 48.0%) and `nr ≤ 3` "do not use" floor (21.3%–23.4% in 2025 election countries). |
| ![WP1 Flaw 02](images/wp1/wp1_flaw_02.png) | WP1 | **Flaw #2 — The Restaurant Where Only Critics Stayed:** Severe panel attrition (-48.2% avg; up to -70.6% on courts/laws) and selective exit of higher-rating baseline coders on 13 of 20 core metrics. |
| ![WP1 Flaw 03](images/wp1/wp1_flaw_03.png) | WP1 | **Flaw #3 — The "Expert Consensus" That Doesn't Exist:** Extreme raw rating polarization across the full `0–4` codebook scale and high Leave-One-Coder-Out leverage (`±0.45–0.50` pts on 5-coder panels). |
| ![WP1 Flaw 04](images/wp1/wp1_flaw_04.png) | WP1 | **Flaw #4 — The "South Asian Silo" (Broken Calibration):** 7 of 7 active India bridge coders link exclusively to South Asian neighbors, with zero direct bridges to OECD, European, East Asian, or Latin American peers. |
| ![WP1 Flaw 05](images/wp1/wp1_flaw_05.png) | WP1 | **Flaw #5 — The Single-Country Echo Chamber:** Bridge vs. India-only schism (`+1.14` to `+2.17` higher from bridge coders on 4 of 5 core metrics) and 3-coder Post-2005 clique amplification across surveys. |
| ![WP1 Flaw 06](images/wp1/wp1_flaw_06.png) | WP1 | **Flaw #6 — The Hidden Volume Knobs (`*_beta`):** Effective sample size collapse (`Kish N_eff = 2.83` on High Court Independence) and inverted IRT weights favoring uncalibrated India-only coders on 14 of 20 metrics. |
| ![WP1 Flaw 07](images/wp1/wp1_flaw_07.png) | WP1 | **Flaw #7 — The English-Only Ivory Tower:** Academic and linguistic recruitment homogeneity (85% academics, 81% English, zero South Asian languages, zero South Asia Regional Centers, and withheld PSQ data). |
| ![WP1 Flaw 08](images/wp1/wp1_flaw_08.png) | WP1 | **Flaw #8 — Unfinished Math: 23 Broken Parts Inside:** 23 unconverged v16 variables (including `v2cltrnslw`, `v2elrgstry`, `v2exdjcbhg`, and `v2x_cspart`) embedded inside headline indices and RoW classifications. |
| ![WP1 Flaw 09](images/wp1/wp1_flaw_09.png) | WP1 | **Flaw #9 — The Blurry Photo Finish ("Rank #106"):** False precision of integer league-table ranks; India's 2025 68% HPD interval `[0.333, 0.422]` overlaps 25 countries across a 28-rank statistical tie band (`#92–#119`). |
| ![WP1 Flaw 10](images/wp1/wp1_flaw_10.png) | WP1 | **Flaw #10 — Moving Goalposts, Impossible Math & Sloppy QA:** Unmodeled time-varying coder drift, hindsight UI edits, BFA Heywood cases (`uniqueness > 1.00`, up to `3.052`), and v16 documentation QC slips. |
| ![WP1 Flaw 11](images/wp1/wp1_flaw_11.png) | WP1 | **Flaw #11 — The Built-In Penalty Against Big Countries:** Absolute-count rubrics (`v2elpeace`, partial `r = -0.496, p < 0.0001`) penalizing mega-federations while proportionally worded `v2elvotbuy` is null among competitive regimes (`EDI >= 0.35`, `n = 107`: `p = 0.152` GDP-only; `p = 0.068` with 6-region FE; global `n = 157` with region FE `p = 0.034`, `r = -0.160`). |
| ![WP1 Flaw 12](images/wp1/wp1_flaw_12.png) | WP1 | **Flaw #12 — The Multiplying Report Card Cliff:** Non-linear multiplicative drag (`v2x_mpi = 0.123` vs. `v2x_api = 0.631` / equal-weighted `0.707`) and arbitrary `^1.585` exponent manufacturing the `< 0.50` autocracy cliff. |
| ![WP1 Flaw 13](images/wp1/wp1_flaw_13.png) | WP1 | **Flaw #13 — The Scoreboard That Ignores the Game:** Exclusion of empirical electoral outcomes (2024 Lok Sabha majority shift), stale v12 curriculum inputs, 158 years of colonial stock baggage, and federal mental averaging. |
| ![WP1 Flaw 14](images/wp1/wp1_flaw_14.png) | WP1 | **Flaw #14 — When Reality Contradicts the Ranking:** Divergent validity against pre-merged World Bank WGI, TI CPI, Freedom House PR, and Lexical Index benchmarks plus peer-group anomalies (`#85–#105`). |
| ![WP2 Appendix Six-Panel Infographic](images/wp2/wp2_flaws_six_panel_20261224.jpeg) | WP2 (Appendix A) | Six-panel companion infographic summarizing WP2 longitudinal patterns (`v5–v16`). |
| ![WP3 Card 01](images/wp3/wp3_card_01.png) | WP3 (Appendix A) | **Pattern #1 — The Global Shrinking Ruler (`v5–v16`):** 75.14% of 4,457 country-years revised downward ($p = 8.24 \times 10^{-247}$); Western Europe & North America symmetric (`50.0%` vs. `v10`) against Africa (`88.2%`), MENA (`85.7%`), and Top-15 populous states (`93.3%`). |
| ![WP3 Card 02](images/wp3/wp3_card_02.png) | WP3 (Appendix A) | **Pattern #2 — The Rewritten History Book (`RoW` Flips):** 354 tier flips across 82 nations (`45.8%`) and 187 binary flips across 49 nations (`27.4%`), erasing DR 2020's `92–87` autocracy majority and giving India four contradictory breakdown dates (`2019`, `2020`, `2018`, `2017`). |
| ![WP3 Card 03](images/wp3/wp3_card_03.png) | WP3 (Appendix A) | **Pattern #3 — The Mutiny in the Back Pages (4 of 5 Co-PIs):** Four-stage disclaimer split distancing DR 2025–2026 from the V-Dem Institute itself; India accounts for `63.1%` of the global democratic population drop; `LDI > 0.50` fell `-1.5%` vs. RoW LD `-29.5%`. |
| ![WP3 Card 04](images/wp3/wp3_card_04.png) | WP3 (Appendix A) | **Pattern #4 — Moving the Statistical Goalposts (`68%` vs. `95%`):** Standard 95% bounds eliminate `100%` of `2024→2025` LDI declines (`0/179`) and cut 10-year declines `-53.8%` (`52 → 24`, `82.7%` unchanged); Clean Elections among electoral regimes rose `+0.0044`. |
| ![WP3 Card 05](images/wp3/wp3_card_05.png) | WP3 (Appendix A) | **Pattern #5 — The Global Empty Jury (`92.2%` $N_{\text{eff}}$ Collapse):** `92.2%` of all 179 nations fall below 5 effective coders on High Courts (`30.2% ≤ 3`, including Sweden `2.85` & Australia `2.86`), `86.6%` on Media (`17` silent breaches), and local coders outweigh bridges in `60.3%` of courts. |
| ![WP3 Card 06](images/wp3/wp3_card_06.png) | WP3 (Appendix A) | **Pattern #6 — Calibration Walls Around the World (Bridge Silos):** `58/179` countries (`32.4%`) have zero active cross-regional bridges (including India `0/21`, Canada `0/7`, South Korea `0/14`); India's 2025 coder SD (`1.1085`) is `10.86×` Sweden (`0.1021`) at identical `~0.89` confidence. |
| ![WP3 Card 07](images/wp3/wp3_card_07.png) | WP3 (Appendix A) | **Pattern #7 — The Six-Year Impossible Error Bar (`v9–v14`):** Official archived CSVs violated Popoviciu's `0.500` ceiling on `[0, 1]` by shipping `v2xdl_delib_sd` of `0.596–0.666` for `179/179` nations (`113,523` all-year cells; `1,074` terminal-year) across six releases before silent remediation in `v15` (`0.103`). |
| ![WP3 Card 08](images/wp3/wp3_card_08.png) | WP3 (Appendix A) | **Pattern #8 — From Academic Index to Advocacy Megaphone (`DR 2017–2026`):** `5.89×` surge in alarmist lexicon (`21.3 → 125.6` per 10k words), 8-year `69 vs. 71` diagram bug, 3 Indian statutory errors, activist trackers, deleted Methodology section, `0.005%` `100×` error, and Table 5 copy-paste. |

| ![DR Card 01](images/dr_forensics/dr_card_01.png) | DR Companion (Appendix A) | **Pattern #1 — The 100× Decimal & Bounds Failures:** Two independent 100× arithmetic errors (DR 2021 fn. 32 & DR 2026 pp. 19, 28), 6-year Popoviciu SD violations (`0.596–0.74 > 0.50`), and mixed comma/period decimals (`0,037` vs. `0.119`) inside DR 2026 Table A2. |
| ![DR Card 02](images/dr_forensics/dr_card_02.png) | DR Companion (Appendix A) | **Pattern #2 — Corrupted Tables, Missing Countries & Copy-Paste Bugs:** Wholesale Table 4→5 date copy-paste (DR 2026 p. 24), DR 2018 Table A3 truncating Syria/Eritrea/North Korea, misplaced Row-1 countries (Zanzibar & Algeria), and 8-year 69-vs.-71 diagram mismatch. |
| ![DR Card 03](images/dr_forensics/dr_card_03.png) | DR Companion (Appendix A) | **Pattern #3 — Five Verified Indian Legal & Source Errors:** Nonexistent `'Constitution of India 2017 §124A'`, pre-2014 articles misdated `'2017'`, unsubstantiated `'ethnic cleansing'` claim, defamation/sedition splice, UAPA/CAA conflation, plus Thailand's URL cited for Lesotho (DR 2025–2026). |
| ![DR Card 04](images/dr_forensics/dr_card_04.png) | DR Companion (Appendix A) | **Pattern #4 — The Uncertainty Cushion Double Standard:** Protective caution notes for Western `ED+` downgrades vs. zero caveats for symmetric India `EA+`, asymmetric electoral resilience (USA Jan 6 & Chad vs. India 2024), and absurd DR 2026 Table A2 placements. |
| ![DR Card 05](images/dr_forensics/dr_card_05.png) | DR Companion (Appendix A) | **Pattern #5 — Goalpost Shifting & Moving History (`2017–2026`):** Three shifting autocratizer definitions, four contradictory India breakdown dates (`2019`, `'2020'`, `2018`, `2017`), and pre-2014 `2008/2009` ERT onset paired with static post-2014 partisan attribution. |
| ![DR Card 06](images/dr_forensics/dr_card_06.png) | DR Companion (Appendix A) | **Pattern #6 — The Circular Validation & Pessimism Loop:** Citing IDEA, Article 19, and WGI as `'consensus'` despite direct V-Dem ingestion, 88% coder pessimism baseline (V-Dem WP 154), and 100% subjective drift while global Clean Elections rose `+0.0044`. |
| ![DR Card 07](images/dr_forensics/dr_card_07.png) | DR Companion (Appendix A) | **Pattern #7 — The Governance Rupture & Co-PI Revolt:** Four-stage disclaimer escalation excluding the V-Dem Institute itself (DR 2025–2026), Staffan Lindberg's exit as Director, and three consecutive 4-of-5 Co-PI dissenting commentaries rebuking `'inflated language'`. |
| ![DR Card 08](images/dr_forensics/dr_card_08.png) | DR Companion (Appendix A) | **Pattern #8 — From Broken QA to Sovereign Bond Markets:** Cross-study propagation into Fitch SRM (`-0.9560` notches/100× pop; `v2x_polyarchy_sd` `ρ = +0.461` credit blur) and causal SCM (`p = 0.158 → #1/19`), plus three foundational institutional safeguards. |

<!-- VDEM_BASELINE_POLICY_START -->
## Baseline & Slice Policy

- **Earliest baseline:** `v5` (`V-Dem-DS-CY+Others-v5.csv`) is included alongside `v6–v16` for retroactive drift checks.
- **Slice tiers:** `inventory_manifest_clean.csv` classifies each file into `cy_full_others`, `cy_core`, `cy_other`, or `coder_level`.
- **Deduplication:** Exact SHA-256 duplicates (such as `Coder-Level-Dataset-v11.1.csv` matching `v11.csv`) are flagged with `is_duplicate=True` and excluded from `baseline_eligible` summaries.
<!-- VDEM_BASELINE_POLICY_END -->
<!-- VDEM_ERRATA_2025_V2MECENEFM_START -->
> **Errata (2025 `v2mecenefm` unit & phrasing):** In `india_coder_level_2012_2025.csv`, 2025 `v2mecenefm` contains **16 non-null country-date rows** (`4` each at `0.0, 1.0, 2.0, 3.0`) across **8 unique coders** (paired `YYYY-01-01` / `YYYY-12-31` rows). WP1's `n=8` (`2-2-2-2`) reflects unique coders rather than raw rows, and "zero consensus" is best read as high/uniform dispersion across `0–3` rather than zero statistical information.
<!-- VDEM_ERRATA_2025_V2MECENEFM_END -->

## AI Transparency & Citation

This audit pipeline and white papers were directed, executed locally against official V-Dem files, and verified by **Ajay Kumar** using **Google Gemini** (Google, 2026).

```bibtex
@report{Kumar2026VDemAudit,
  author      = {Kumar, Ajay},
  title       = {Measuring Democracy at Scale or Modeling Expert Consensus? A Forensic Methodological Audit of the Varieties of Democracy (V-Dem) v16 Dataset, Measurement Model, and Expert-Coding Pipeline Using India as a Stress Test},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12-23},
  url         = {https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/},
  note        = {Open-Science Audit White Paper I; licensed under CC BY-SA 4.0; conducted with Google Gemini}
}

@report{Kumar2026VDemWhitePaper2,
  author      = {Kumar, Ajay},
  title       = {When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5--v16)},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12-24},
  url         = {https://mutursprache.de/2026/when-history-keeps-moving-downward-a-cross-version-longitudinal-audit-of-v-dem-v5-v16/},
  note        = {Open-Science Audit White Paper II; companion to White Paper I; licensed under CC BY-SA 4.0}
}

@report{Kumar2026VDemWhitePaper3,
  author      = {Kumar, Ajay},
  title       = {From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem's Annual Democracy Reports (2017--2026) and Global Measurement Validity Across 179 Polities},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12-26},
  url         = {https://mutursprache.de/2026/from-academic-index-to-advocacy-megaphone-completing-the-v-dem-audit-trilogy-across-179-polities-and-ten-democracy-reports/},
  note        = {Open-Science Audit White Paper III; completes the V-Dem Audit Trilogy alongside White Papers I and II; licensed under CC BY-SA 4.0}
}

@report{Kumar2027VDemForensicCompanion,
  author      = {Kumar, Ajay},
  title       = {From Academic Bulletin to Advocacy Flagship: A Ten-Year Forensic Audit of V-Dem Annual Democracy Reports (2017--2026)},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2027-01-01},
  version     = {1.4.0},
  url         = {https://github.com/ruralhuman/vdem-v16-audit-india},
  note        = {Ten-Year Forensic Companion to the V-Dem Audit Trilogy (Release v1.4.0; 43 rules / 71 verified hits; licensed under CC BY-SA 4.0)}
}
```

## License & Attribution

Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**, matching V-Dem's ShareAlike obligation. When adapting or redistributing derivative works, attribute both the V-Dem Institute (Coppedge et al., 2015–2026; DOI: `10.23696/vdemds26`) and Ajay Kumar (2026), note modifications, and keep the CC BY-SA 4.0 license.

<!-- CROSS_AUDIT_SYNTHESIS_START -->
---

## Cross-Study Synthesis (v1.3.4): How V-Dem's Upstream Cracks Ripple Into Bond Markets & Causal Studies

Linking our **V-Dem Audit Trilogy (`v5–v16`)** directly against our companion **WGI 2026 Sovereign Audit** ([`ruralhuman/wgi-sovereign-audit`](https://github.com/ruralhuman/wgi-sovereign-audit)) and **Grier & Grier (2026) Re-Audit** ([`ruralhuman/grier-2026-india-audit`](https://github.com/ruralhuman/grier-2026-india-audit)) via [`scripts/cross_study/meta_audit_tests_1_to_3.py`](./scripts/cross_study/meta_audit_tests_1_to_3.py) (outputs archived in [`outputs/cross_study/`](./outputs/cross_study/) and full patch notes in [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](./docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md)) demonstrates that V-Dem's upstream measurement vulnerabilities travel straight into sovereign bond ratings, foreign-aid cliffs, and peer-reviewed synthetic controls.

### 1. The Measurement Cascade — From Divided Expert Panels to Bond-Market Blur

![The Measurement Cascade](./images/cross_study/01_measurement_cascade.jpg)

* **Plain-English Explainer:** Think of global governance rankings like a three-tier water pipe. At the top, V-Dem pours small, polarized expert panels through a narrow funnel (`Kish N_eff < 5`, wide inter-coder disagreement, and downward historical drift). In the middle, the World Bank's WGI tilts its balance beam toward tightly agreeing NGOs (`73.9%` of India's 2025 Voice & Accountability weight, including V-Dem at `13.59%`, alongside commercial risk desks at `25.5%` vs. just `0.59%` for Gallup and IMD surveys). At the bottom, that tilted signal trips three high-stakes gates: U.S. MCC foreign-aid vetoes (`0.000` cutoff), Fitch sovereign credit ratings (`22.1%` #1 weight; `-0.956` notches per 100× population jump in `v1.3.4` Test 2, `n = 171`), and synthetic-control studies.
* **Verified Cross-Study Checksum (`Test 3`, `176` matched sovereigns; `n = 171` with complete GDP/Pop controls):** Across 171 economies with full controls in Fitch's April 2026 SRM, higher V-Dem posterior uncertainty (`v2x_polyarchy_sd`, Spearman `rho = +0.4608`, `p < 0.0001`), raw inter-coder polarization (`raw_sd`, `rho = +0.2617`, `p = 0.0005`, HC3 OLS `p = 0.000001`), IRT weight inequality (`max_min_beta_ratio`, `rho = +0.2552`, `p = 0.0008`), and Kish effective-sample collapse (`neff_ratio`, `rho = -0.1823`, `p = 0.017`) all significantly predict wider direct empirical 90% Fitch credit-rating blur — even after controlling for GDP per capita and population. *(Plate note: `01_measurement_cascade.jpg` displays `-0.958` notches vs. `-0.956` in live `v1.3.4` Test 2, `n = 171`; companion editorial plates in `images/cross_study/` are numbered `01`, `03`, and `04`.)*

### 2. The Self-Erasing Ledger — Why Which Year You Download Changes the Causal Verdict

![The Self-Erasing Ledger](./images/cross_study/03_self_erasing_ledger.jpg)

* **Plain-English Explainer:** Imagine an accounting book whose past entries fade downward every spring even though history already happened. When researchers download a newer vintage of that ledger and run a causal model on the exact same historical years, the moving ink itself can flip a statistically insignificant result into a headline "collapse." Locking past years after a **3-year hard vintage freeze** prevents hindsight rewrites from corrupting replication.
* **Verified Cross-Study Checksum (`Test 1` & `Test 3`):** Holding an 18-donor emerging-market synthetic-control panel strictly fixed on `1984–2019` and merely swapping V-Dem `v10` for `v16` deepens India's `v2x_polyarchy` gap by **-27.9%** (`-0.1055` → `-0.1350`), flipping its exact permutation rank from **#3/19 (`p = 0.158`, null)** to **#1/19 (`p = 0.0526`, the exact `1/19` permutation floor)**, and deepens `v2x_rule` by **-51.3%** (`-0.0431` → `-0.0652`). Across `168` nations, steeper V-Dem downward drift (`v16 − v10`) also comoves with steeper WGI 2026 downward revisions on identical 2023 data (`rho = +0.1697`, `p = 0.0273`).

### 3. One Country, Four Witnesses — Multi-Index Triangulation & WGI Vintage Reconciliation

![One Country, Four Witnesses](./images/cross_study/04_one_country_four_witnesses.jpg)

* **Plain-English Explainer:** No single measuring instrument should ever act as judge, jury, and executioner for a nation of 1.45 billion people. Placing four independent gauges around the same compass — **V-Dem** (expert panels), **World Bank WGI** (multi-source composite), **WJP 2026** (factor-level rule-of-law audit), and **Penn World Table 11.0 / World Bank WDI** (macroeconomic accounts) — separates real institutional debates from single-index artifacts.
* **Verified Vintage & Benchmark Note:** Pre-merged `e_wbgi_*` columns audited in White Paper I (`e_wbgi_rle +0.077`, `e_wbgi_gee +0.464`, `e_wbgi_cce +0.176`) reflect the pre-overhaul legacy WGI vintage prior to WGI 2026's retroactive 2023 RL revision (`-0.255`). Triangulating with **TI CPI** (`36 → 39` in 2023; `36 → 38` in 2024) and **WJP 2026** (`18/18` emerging-market peers: Audit/Review `+0.0739`, Executive Corruption `+0.0676`, Civil Justice `+0.0296` vs. Criminal Justice `-0.0558`, Judicial Checks `-0.0596`) confirms a split-screen institutional reality.
<!-- CROSS_AUDIT_SYNTHESIS_END -->
