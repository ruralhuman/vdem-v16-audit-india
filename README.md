# V-Dem Forensic Methodological Audit Trilogy (`v5–v16` & `2017–2026` Democracy Reports)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)
[![Release](https://img.shields.io/badge/Release-v1.4.0-1b365d.svg)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25901730.svg)](https://doi.org/10.5281/zenodo.25901730) [![PDF Bundle DOI](https://img.shields.io/badge/PDF%20Bundle%20DOI-10.5281%2Fzenodo.25901894-2f5d46.svg)](https://doi.org/10.5281/zenodo.25901894)

Open-science replication repository for the methodological audit of the **Varieties of Democracy (V-Dem)** measurement pipeline (`v5–v16`, DOI: `10.23696/vdemds26`) and **all ten V-Dem Annual Democracy Reports (`2017–2026`)**, moving from a single-vintage stress test on the **Republic of India (`country_id == 39`, `IND`)** (White Paper I) to a twelve-release longitudinal archive audit (White Paper II), a 179-country global and publication-layer audit (White Paper III), and a standalone **Ten-Year Democracy Reports Forensic Companion**. Also includes a cross-study sovereign-credit synthesis and a gated prompt workflow for cross-model LLM benchmarking against **Google Gemini**.

**Quick Navigation:** [Published Releases](#published-white-papers--companion-releases-v140) · [Quick Start](#quick-start) · [Repository Structure](#repository-structure) · [Cross-Study Synthesis](#cross-study-synthesis-from-v-dem-to-bond-markets--causal-studies) · [Figure Explainers (21 Charts)](#figure-explainers) · [Visual Gallery (31 Plates)](#visual-gallery-appendix-a-public-explainer-plates) · [Citation & License](#ai-transparency--citation)

---

## Published White Papers & Companion Releases (`v1.4.0`)

All 10 compiled publication PDFs and their cryptographic checksum manifest (`RELEASE_SHA256SUMS.txt`) are bundled under GitHub Release **[`v1.4.0`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0)** (PDF binaries are kept out of Git history via `.gitignore`):

| Document | Scope | Release PDF (`v1.4.0`) | Markdown / HTML Companion |
| :--- | :--- | :--- | :--- |
| **White Paper I** | Single-vintage `v16` forensic audit (India stress test; 6 figures + 14 Appendix A cards) | [`VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf) | [`docs/notes/coder-77283-diagnostic-appendix.md`](docs/notes/coder-77283-diagnostic-appendix.md) |
| **White Paper II** | Twelve-release longitudinal audit (`v5–v16`, 36 CSVs / 23.9 GB; Page 8 repaired in `v1.3.0`) | [`VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf) | [`docs/papers/cross-version-india-audit.md`](docs/papers/cross-version-india-audit.md) |
| **White Paper III** | 179-country global audit (`v5–v16`) & 10-year Democracy Reports forensics (`2017–2026`; 6 figures + 8 Appendix A cards) | [`VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf) | [`docs/papers/wp3-democracy-reports-global-audit.md`](docs/papers/wp3-democracy-reports-global-audit.md) |
| **10-Year Democracy Reports Forensic Companion** | Standalone publication-layer audit of DR `2017–2026` (34 pages, 6 figures + inline guides, 8 Appendix A visual cards, 43-rule / 71-hit verbatim Appendix B) | [`VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf) | [`docs/papers/dr-forensic-companion-v1.4.0.html`](docs/papers/dr-forensic-companion-v1.4.0.html) |
| **10-Year Reports Plain-English Figure & Visual Explainers** | Non-expert illustrated guide to all 6 forensic charts & 8 pattern cards with everyday analogies (15 pages) | [`VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf) | [`docs/explainers/dr-forensic-companion-explainers.md`](docs/explainers/dr-forensic-companion-explainers.md) |
| **Formal Technical Errata & Pre-DR 2027 Inquiry** | Strictly factual 1-page errata memo to V-Dem editorial team & 4 Co-PIs (8 machine-verifiable bugs) | [`VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf) | [`docs/errata/VDem_Formal_Errata_Technical_Inquiry_v1.4.0.md`](docs/errata/VDem_Formal_Errata_Technical_Inquiry_v1.4.0.md) |
| **WP1–WP2 Figure Explainers** | Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (11 pages) | [`VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf) | [`docs/explainers/figure-explainers.md`](docs/explainers/figure-explainers.md) |
| **WP3 Figure Explainers** | Non-expert walkthrough for WP3 Figs 1–6 (7 pages) | [`VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf) | [`docs/explainers/figure-explainers.md`](docs/explainers/figure-explainers.md#wp3-fig-1--global-retroactive-downward-drift-v5v16-179-polities) |
| **8-Page Visual Explainer Summary** | Concise plain-English illustrated synthesis of White Papers I–III (8 pages) | [`VDem_India_Trilogy_Visual_Explainer_8pp.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_India_Trilogy_Visual_Explainer_8pp.pdf) | [`docs/explainers/figure-explainers.md`](docs/explainers/figure-explainers.md) |
| **Full Visual Explainer Guide** | Non-expert illustrated synthesis of White Papers I–III (17 pages, 14 charts, analogies & glossary) | [`VDem_India_Trilogy_Visual_Explainer_Full.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_India_Trilogy_Visual_Explainer_Full.pdf) | [`docs/explainers/figure-explainers.md`](docs/explainers/figure-explainers.md) |

* **Release Checksums:** Download [`RELEASE_SHA256SUMS.txt`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/RELEASE_SHA256SUMS.txt) and verify locally with `shasum -a 256 -c RELEASE_SHA256SUMS.txt` (see [`docs/releases/RELEASE_NOTES_v1.4.0.md`](docs/releases/RELEASE_NOTES_v1.4.0.md) and [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md) for full release notes and errata).
* **Zenodo Archives (v1.4.1):** Software/repo concept DOI [`10.5281/zenodo.25901730`](https://doi.org/10.5281/zenodo.25901730) (all versions; v1.4.1 version DOI [`10.5281/zenodo.25901731`](https://doi.org/10.5281/zenodo.25901731)); compiled PDF package concept DOI [`10.5281/zenodo.25901894`](https://doi.org/10.5281/zenodo.25901894) (all versions; v1.4.1 version DOI [`10.5281/zenodo.25901895`](https://doi.org/10.5281/zenodo.25901895)).

---

## Exact Source Versions & Data Handling

To keep Git history lightweight while preserving byte-for-byte reproducibility, raw V-Dem datasets and PDFs are kept outside Git tracking (`vdem-archive/`):

1. **V-Dem `v16` Country-Year (`Full+Others`):** March 2026 release (`V-Dem-CY-Full+Others-v16.csv`, DOI: `10.23696/vdemds26`).
2. **V-Dem `v16` Coder-Level Archive:** March 2026 release (`Coder-Level-Dataset-v16.csv`, 824,711 global rows).
3. **V-Dem `v16` Reference Manuals:** `codebook_v16.pdf`, `methodology_v16.pdf`, `countryunit_v16.pdf`, `Organization_Management_v16.pdf`, `structureofaggregation_v16.pdf`, `cautionary_notes.pdf`, `whats_new.pdf`, and `suggested_citation.pdf`.
4. **Longitudinal Archive (`v5–v16`, White Papers II & III):** 36 official CSV files (~23.9 GB) across Core, `Full+Others`, `Other`, and Coder-Level slices (`v9–v16`, ~14.9 GB) stored locally under `vdem-archive/extracted/`.
5. **Ten Annual Democracy Reports (`2017–2026`, White Paper III & Companion):** All ten flagship V-Dem Democracy Report PDFs (`620` pages, `372,110` PDF tokens / `303,083` alphabetic words in `scripts/dr_forensics/`; `295,396` words in WP3 text miner) cross-examined directly against archived Country-Year CSVs (`v7–v16`).
6. **Checksum Pinning & Legacy Schema Notes:** Verify tracked repository artifacts against [`SHA256SUMS.txt`](SHA256SUMS.txt) (`shasum -a 256 -c SHA256SUMS.txt`). Note that `v11` and `v11.1` coder-level slices share an identical SHA-256 hash, `Country-Year_V-Dem_CSV_4.zip` unpacks `v5`, and `V-Dem-DS-CY+Others-v6.csv` uses both semicolon delimiters (`sep=";"`) and European decimal commas (`decimal=","`). `outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` spans `1789–2025` (`5,696` data rows across 8 deduplicated releases `v9.0–v16.0`, excluding duplicate `v11.1`), with `1789–1799` restricted to `v2csprtcpt` and `v2psoppaut` (11 rows per pair).

> **Full PDF Provenance & Checksums:** See [`docs/notes/SOURCE_DOCUMENTS.md`](docs/notes/SOURCE_DOCUMENTS.md) and [`docs/notes/source_documents_manifest.csv`](docs/notes/source_documents_manifest.csv) for exact page counts, official V-Dem URLs, and SHA-256 digests of all audited V-Dem methodology manuals and Democracy Report PDFs.

<!-- VDEM_BASELINE_POLICY_START -->

### Baseline & Slice Policy

* **Earliest baseline:** `v5` (`V-Dem-DS-CY+Others-v5.csv`) is included alongside `v6–v16` for retroactive drift checks.
* **Slice tiers:** `inventory_manifest_clean.csv` classifies each file into `cy_full_others`, `cy_core`, `cy_other`, or `coder_level`.
* **Deduplication:** Exact SHA-256 duplicates (such as `Coder-Level-Dataset-v11.1.csv` matching `v11.csv`) are flagged with `is_duplicate=True` and excluded from `baseline_eligible` summaries.

<!-- VDEM_BASELINE_POLICY_END -->

<!-- VDEM_ERRATA_2025_V2MECENEFM_START -->

> **Errata (2025 `v2mecenefm` unit & phrasing):** In `india_coder_level_2012_2025.csv`, 2025 `v2mecenefm` contains **16 non-null country-date rows** (`4` each at `0.0, 1.0, 2.0, 3.0`) across **8 unique coders** (paired `YYYY-01-01` / `YYYY-12-31` rows). WP1's `n=8` (`2-2-2-2`) reflects unique coders rather than raw rows, and "zero consensus" is best read as high/uniform dispersion across `0–3` rather than zero statistical information.

<!-- VDEM_ERRATA_2025_V2MECENEFM_END -->

---

## Quick Start

> **Full Developer Runbook:** For step-by-step sequential commands, local `vdem-archive/` layout, expected runtimes, and exact verification checkpoints across all papers, see **[`REPLICATION.md`](REPLICATION.md)**.

```bash
git clone https://github.com/ruralhuman/vdem-v16-audit-india.git
cd vdem-v16-audit-india
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### White Paper I — Single-Vintage `v16` India Audit

Place (or symlink) `V-Dem-CY-Full+Others-v16.csv` and `Coder-Level-Dataset-v16.csv` in the repository working directory (`.`), then run:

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
python3 scripts/wp2_longitudinal/vdem_v5_v16_audit.py   --archive-dir ./vdem-archive/extracted   --out-dir ./outputs
python3 scripts/wp2_longitudinal/reconcile_audit_nuances.py   --outputs-dir ./outputs   --readme ./README.md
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
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}"   python3 scripts/dr_forensics/05b_make_explainer_cards.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}"   python3 scripts/dr_forensics/06_build_manuscript_pdf_weasyprint.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}"   python3 scripts/builders/build_dr_forensics_explainer_pdf.py
```

### Cross-Study Synthesis (`WGI 2026`, `Fitch SRM` & `18-Donor SCM`)

```bash
python3 scripts/cross_study/meta_audit_tests_1_to_3.py --workspace .. --out-dir outputs/cross_study
```

---

## Cross-Model LLM Benchmarking

See [`PromptGuide.md`](PromptGuide.md) for the full six-step gated prompt sequence, baseline **Google Gemini** checkpoints, known script edge cases (also documented in [`docs/notes/NOTES.md`](docs/notes/NOTES.md)), and a three-layer comparison rubric (script/metric checksums, rank vs. regime-label interpretation, and counterargument handling) for comparing Claude, GPT, open-weight models, or local coding agents.

---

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

---

<!-- CROSS_AUDIT_SYNTHESIS_START -->

## Cross-Study Synthesis: From V-Dem to Bond Markets & Causal Studies

Linking our **V-Dem Audit Trilogy (`v5–v16`)** directly against our companion **WGI 2026 Sovereign Audit** ([`ruralhuman/wgi-sovereign-audit`](https://github.com/ruralhuman/wgi-sovereign-audit)) and **Grier & Grier (2026) Re-Audit** ([`ruralhuman/grier-2026-india-audit`](https://github.com/ruralhuman/grier-2026-india-audit)) via [`scripts/cross_study/meta_audit_tests_1_to_3.py`](scripts/cross_study/meta_audit_tests_1_to_3.py) (outputs archived in [`outputs/cross_study/`](outputs/cross_study/) and technical patch notes in [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md)) demonstrates that V-Dem's upstream measurement vulnerabilities travel straight into sovereign bond ratings, foreign-aid cliffs, and peer-reviewed synthetic controls.

### 1. The Measurement Cascade — From Divided Expert Panels to Bond-Market Blur

![The Measurement Cascade](images/cross_study/01_measurement_cascade.jpg)

* **Plain-English Explainer:** Think of global governance rankings like a three-tier water pipe. At the top, V-Dem pours small, polarized expert panels through a narrow funnel (`Kish N_eff < 5`, wide inter-coder disagreement, and downward historical drift). In the middle, the World Bank's WGI tilts its balance beam toward tightly agreeing NGOs (`73.9%` of India's 2025 Voice & Accountability weight, including V-Dem at `13.59%`, alongside commercial risk desks at `25.5%` vs. just `0.59%` for Gallup and IMD surveys). At the bottom, that tilted signal trips three high-stakes gates: U.S. MCC foreign-aid vetoes (`0.000` cutoff), Fitch sovereign credit ratings (`22.1%` #1 weight; `−0.956` notches per 100× population jump in Test 2, `n = 171`), and synthetic-control studies.
* **Verified Cross-Study Checksum (`Test 3`, `176` matched sovereigns; `n = 171` with complete GDP/Pop controls):** Across 171 economies with full controls in Fitch's April 2026 SRM, higher V-Dem posterior uncertainty (`v2x_polyarchy_sd`, Spearman `ρ = +0.4608`, `p < 0.0001`), raw inter-coder polarization (`raw_sd`, `ρ = +0.2617`, `p = 0.0005`, HC3 OLS `p = 0.000001`), IRT weight inequality (`max_min_beta_ratio`, `ρ = +0.2552`, `p = 0.0008`), and Kish effective-sample collapse (`neff_ratio`, `ρ = −0.1823`, `p = 0.017`) all significantly predict wider direct empirical 90% Fitch credit-rating blur—even after controlling for GDP per capita and population. *(Companion editorial plates in `images/cross_study/` are numbered `01`, `03`, and `04`.)*

### 2. The Self-Erasing Ledger — Why Which Year You Download Changes the Causal Verdict

![The Self-Erasing Ledger](images/cross_study/03_self_erasing_ledger.jpg)

* **Plain-English Explainer:** Imagine an accounting book whose past entries fade downward every spring even though history already happened. When researchers download a newer vintage of that ledger and run a causal model on the exact same historical years, the moving ink itself can flip a statistically insignificant result into a headline "collapse." Locking past years after a **3-year hard vintage freeze** prevents hindsight rewrites from corrupting replication.
* **Verified Cross-Study Checksum (`Test 1` & `Test 3`):** Holding an 18-donor emerging-market synthetic-control panel strictly fixed on `1984–2019` and merely swapping V-Dem `v10` for `v16` deepens India's `v2x_polyarchy` gap by **−27.9%** (`−0.1055 → −0.1350`), flipping its exact permutation rank from **#3/19 (`p = 0.158`, null)** to **#1/19 (`p = 0.0526`, the exact `1/19` permutation floor)**, and deepens `v2x_rule` by **−51.3%** (`−0.0431 → −0.0652`). Across `168` nations, steeper V-Dem downward drift (`v16 − v10`) also comoves with steeper WGI 2026 downward revisions on identical 2023 data (`ρ = +0.1697`, `p = 0.0273`).

### 3. One Country, Four Witnesses — Multi-Index Triangulation & WGI Vintage Reconciliation

![One Country, Four Witnesses](images/cross_study/04_one_country_four_witnesses.jpg)

* **Plain-English Explainer:** No single measuring instrument should ever act as judge, jury, and executioner for a nation of 1.45 billion people. Placing four independent gauges around the same compass—**V-Dem** (expert panels), **World Bank WGI** (multi-source composite), **WJP 2026** (factor-level rule-of-law audit), and **Penn World Table 11.0 / World Bank WDI** (macroeconomic accounts)—separates real institutional debates from single-index artifacts.
* **Verified Vintage & Benchmark Note:** Pre-merged `e_wbgi_*` columns audited in White Paper I (`e_wbgi_rle +0.077`, `e_wbgi_gee +0.464`, `e_wbgi_cce +0.176`) reflect the pre-overhaul legacy WGI vintage prior to WGI 2026's retroactive 2023 RL revision (`−0.255`). Triangulating with **TI CPI** (`36 → 39` in 2023; `36 → 38` in 2024) and **WJP 2026** (`18/18` emerging-market peers: Audit/Review `+0.0739`, Executive Corruption `+0.0676`, Civil Justice `+0.0296` vs. Criminal Justice `−0.0558`, Judicial Checks `−0.0596`) confirms a split-screen institutional reality.

<!-- CROSS_AUDIT_SYNTHESIS_END -->

---

## Figure Explainers

Non-expert walkthroughs for all **21 quantitative figures** across White Papers I–III (`15` charts) and the **10-Year Democracy Reports Forensic Companion** (`6` charts)—also available as standalone PDFs under [`v1.4.0`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0), in [`docs/explainers/figure-explainers.md`](docs/explainers/figure-explainers.md), and in [`docs/explainers/dr-forensic-companion-explainers.md`](docs/explainers/dr-forensic-companion-explainers.md).

**Jump to paper:** [White Paper I (6 Figs)](#white-paper-i--single-vintage-v16-india-audit-6-figures) · [White Paper II (3 Figs)](#white-paper-ii--longitudinal-v5v16-india-audit-3-figures) · [White Paper III (6 Figs)](#white-paper-iii--179-country-global--reports-audit-6-figures) · [10-Year Forensic Companion (6 Figs)](#10-year-democracy-reports-forensic-companion-dr-20172026-6-figures)

### White Paper I — Single-Vintage `v16` India Audit (6 Figures)

#### WP1 Fig 1 — Multiplicative Drag & Coder Attrition

![WP1 Fig 1](images/wp1/wp1_fig6_multiplicative_drag_and_nr.png)

This figure connects **how V-Dem combines scores** (Panel A) to **how many experts are actually left doing the rating** (Panel B) for India from 2010 to 2025.

* **Panel A (Multiplicative Drag on Electoral Democracy, `2010–2025`):** Additive Polyarchy (`v2x_api`, blue circles) cushions weak areas and sits at **0.631** in 2025 (above the `0.50` RoW cutoff); headline Electoral Democracy (`v2x_polyarchy`, red squares + 68% HPD band) drops to **0.377**; Multiplicative Polyarchy (`v2x_mpi`, dashed orange triangles) multiplies components so low pillars drag the index sharply to **0.123**.
* **Panel B (Expert Coder Attrition `*_nr`, `2010–2025`):** EMB Autonomy (`v2elembaut_nr`, green) drops from `21` (2010) to **11** (2025); Media Censorship (`v2mecenefm_nr`, purple) drops from `18` to **8**; Transparent Laws (`v2cltrnslw_nr`, red) and High Court Independence (`v2juhcind_nr`, brown) both fall from `18` down to **5**.
* **Caveats:** Aggregation sensitivity shows how cutoffs depend on formula design rather than proving a formula invalid; lower coder counts (`nr`) raise variance and small-sample risk without proving directional bias alone.

> **What this figure shows:** India's 2010–2025 V-Dem trajectory reflects both **aggregation-rule sensitivity** (`0.631` additive vs. `0.377` hybrid vs. `0.123` multiplicative) and **shrinking expert panels** (`18–21` coders down to `5–11`).

---

#### WP1 Fig 2 — Selective Attrition Bias & Rating Polarization

![WP1 Fig 2](images/wp1/wp1_fig5_attrition_bias_and_polarization.png)

This figure pairs two diagnostics about India's expert panel: **who left over the last decade** (Panel A) and **how sharply remaining experts disagree** (Panel B).

* **Panel A (Selective Attrition Bias, `0–4` raw scale):** Coders who *exited* after `2013/14` (green bars) consistently started more optimistic than *remaining* coders at baseline (slate-blue bars), with starting gaps (`Δ₀`) from **+0.86** on Election Free & Fair and **+0.75** on EMB Autonomy down to **+0.21** on Opposition Autonomy, while remaining coders also moved downward by `2024/25` (rust-red bars).
* **Panel B (Raw Expert Rating Polarization, `2024–2025`):** 100% stacked bars across the `0–4` codebook scale show wide dispersion on **Election Free & Fair** (`v2elfrfair`, `n = 14`, spanning `2, 1, 2, 5, 4`), **EMB Autonomy** (`v2elembaut`, `n = 11`, spanning `3, 4, 2, 1, 1`), and **High Court Independence** (`v2juhcind`, `n = 5`, spanning `0–3`), whereas **CSO Repression** (`n = 8`) and **Harassment of Journalists** (`n = 8`) cluster in the lower-middle bands.
* **Caveats:** Raw ordinal counts (`n = 5–14`) prior to IRT estimation; positive `Δ₀` documents differential exit without establishing individual exit motives.

> **What this figure shows:** India's panel reflects both **selective attrition of higher-rating baseline coders** and **wide disagreement across active `2024–2025` raters** on core electoral and judicial indicators.

---

#### WP1 Fig 3 — Bridge vs. India-Only Coders

![WP1 Fig 3](images/wp1/wp1_fig4_bridge_vs_india_only_coders.png)

This figure compares **Cross-Country Bridge Coders (South Asia)** (blue-slate bars) against **India-Only Coders (Uncalibrated)** (red-rust bars) across five core indicators.

* **Panel A (Latest `2024/2025` Raw Score Level, `0–4` Scale):** Bridge coders score India substantially higher than India-only coders on 4 of 5 indicators—High Court Independence (**2.67** vs. **0.50**), Transparent Laws (**3.00** vs. **1.33**), Media Censorship (**2.33** vs. **1.00**), and Election Free & Fair (**3.14** vs. **2.00**)—with one reversal on EMB Autonomy (**1.00** vs. **1.57**).
* **Panel B (10–12 Year Within-Coder Trajectory, `2013/14 → 2024/25`):** India-only coders register steep drops on courts (**−2.50**), media (**−2.40**), laws (**−1.33**), and elections (**−1.00**), whereas bridge coders show **+0.00** on courts and **−0.14** on elections (but **−2.25** vs. **−1.29** on EMB autonomy).
* **Caveats:** Small subgroup sample sizes (`n = 2` to `n = 7`) mean raw means should be read as diagnostic evidence of panel composition sensitivity prior to IRT anchoring.

> **What this figure shows:** Both score levels and 10-year trajectories diverge sharply depending on whether raters are regional bridge coders or uncalibrated single-country coders.

---

#### WP1 Fig 4 — League-Table Ranks & 68% HPD Overlap

![WP1 Fig 4](images/wp1/wp1_fig3_ranks_85_120_hpd_overlap.png)

This chart illustrates **false precision**: a single headline rank (**#106**) looks exact, yet once uncertainty intervals are plotted, India sits inside a wide statistical tie band.

* **How to Read It:** Countries `#85` (Fiji) through `#120` (Türkiye) are plotted on the 2025 Electoral Democracy Index (`v2x_polyarchy`) with point estimates (dots) and **68% HPD intervals** (whiskers) against the `0.50` green dashed RoW cutoff.
* **What Stands Out:** India's estimate (`0.377`, 68% HPD `[0.333, 0.422]`, vertical shaded band) overlaps **25 countries across ranks `#92–#119`** (a 28-rank neighborhood spanning Sierra Leone, Mexico, Indonesia, Philippines, Ukraine, Iraq, and Pakistan), with tied ranks compressing the bottom (`#117` twice, `#120` three times).
* **Caveat:** Overlapping 68% intervals do not prove identical institutions—only that the model cannot cleanly separate them into razor-sharp integer positions.

> **What this figure shows:** Middle-of-the-pack V-Dem league-table ranks (`#106`) conceal wide statistical tie bands spanning nearly 30 countries.

---

#### WP1 Fig 5 — Partial Residuals for Population & GDP

![WP1 Fig 5](images/wp1/wp1_fig2_partial_residuals_pop_gdp.png)

This figure tests whether **population size** correlates with lower V-Dem scores *after* adjusting for GDP per capita (both axes show income-adjusted residuals).

* **Panel A (Electoral Violence `v2elpeace`, `n = 157`):** Clear negative slope (**slope = −0.484**, **partial r = −0.388**, **p < 0.0001**), with populous nations (India, USA, Brazil, Nigeria, Indonesia, Mexico) clustering on the right and mostly below the line.
* **Panel B (Electoral Democracy `v2x_polyarchy`, `n = 171`):** Gentler yet statistically significant negative slope (**slope = −0.070**, **partial r = −0.228**, **p = 0.0011**), with China well below the line (`≈ −0.48`), India slightly below (`≈ −0.08`), and Brazil well above (`≈ +0.27`).
* **Caveat:** Partial scatter plots identify scale associations and high-leverage endpoints; combined with WP1's proportional-wording placebo (`v2elvotbuy`), they isolate rubric-wording sensitivity to country scale.

> **What this figure shows:** After adjusting for income per capita, larger populations systematically line up with lower V-Dem scores—steepest on absolute-count rubrics like electoral violence (`partial r = −0.388`).

---

#### WP1 Fig 6 — V-Dem Collapse vs. World Bank WGI & Coder-Count Deficits

![WP1 Fig 6](images/wp1/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png)

This dual-panel chart compares India's V-Dem drop against external World Bank benchmarks (Panel A) alongside global thin-panel coder deficits (Panel B).

* **Panel A (India V-Dem vs. World Bank WGI, `2010–2024`):** While V-Dem Electoral Democracy (`v2x_polyarchy`, `≈ 0.67 → 0.38–0.40`) and Rule of Law (`v2x_rule`, `≈ 0.60 → 0.41`) fall steeply after 2014, World Bank Government Effectiveness (`e_wbgi_gee`) climbs (`≈ −0.1 → +0.4`), Corruption Control (`e_wbgi_cce`) improves (`−0.50 → −0.295`), and World Bank Rule of Law (`e_wbgi_rle`) dips modestly before rebounding (`−0.039` in 2024). *(Note: dual y-axis scales.)*
* **Panel B (Global 2025 Coder-Count Deficits):** **48.0%** of coded countries fall below 5 coders (`nr < 5`) on High Court Independence (**11.2%** at `nr ≤ 3`), **40.4%–42.6%** on Electoral Violence and Vote Buying (**21.3%–23.4%** at `nr ≤ 3`), and **36.9%** on Media Censorship.

> **What this figure shows:** V-Dem's post-2014 drop for India diverges sharply from resilient/rising World Bank state-capacity indicators inside a global system where 30%–48% of countries sit below a 5-coder cushion on core inputs.

---

### White Paper II — Longitudinal `v5–v16` India Audit (3 Figures)

#### WP2 Fig 1 — Country-Year Retroactive Drift (`2000–2025`)

![WP2 Fig 1](images/wp2/wp2_fig1_india_country_year_drift.png)

* **What It Tracks:** How much V-Dem's latest release (`v16`) revised India's *fixed past calendar years* (`2000–2025`) on `v2x_polyarchy` compared to earliest archive release (`v16 − earliest`, crimson) and a fixed baseline (`v16 − v10`, dashed navy).
* **What Stands Out:** **25 of 25** overlapping years (`2000–2024`) revised downward against earliest release, hitting a trough of **`−0.1244`** on calendar year `2016` versus `v7.0` before narrowing toward `2023–2024`.
* **Caveat:** Bayesian IRT re-estimation can revise historical years when new coders or priors enter; the diagnostic concern is unidirectional downward drift without vintage freezes or changelogs.

> **What this figure shows:** Historical scores for India are not frozen—later V-Dem releases persistently revised past years downward.

---

#### WP2 Fig 2 — Mean Sub-Component Delta Across Transition Checks

![WP2 Fig 2](images/wp2/wp2_fig2_india_component_decomp.png)

* **What It Tracks:** Which sub-components of India's Electoral Democracy Index moved across audited release transitions (`v5–v16`).
* **What Stands Out:** Factual institutional anchors—Suffrage (`v2x_suffr`) and Elected Executive (`v2x_elecoff`)—show **0.0000** movement, whereas subjective expert-coded pillars drive **100%** of downward drift, led by Freedom of Expression/Information (`v2x_freexp_altinf`, `≈ −0.043`) and Clean Elections (`v2xel_frefair`, `≈ −0.042`), pulling `v2x_polyarchy` down (`≈ −0.032`).

> **What this figure shows:** Retroactive downward revisions for India originate entirely in subjective expert-coded pillars while objective institutional pillars remain flat.

---

#### WP2 Fig 3 — Inter-Coder Dispersion Over Time (`1900–2025`)

![WP2 Fig 3](images/wp2/wp2_fig3_india_coder_spread.png)

* **What It Tracks:** Raw `0–4` inter-coder standard deviation across four focus indicators for India in the deduplicated `v16` coder archive (`v2csprtcpt`, `v2juhcind`, `v2mecenefm`, `v2psoppaut`).
* **What Stands Out:** Multi-decade plateaus spike sharply during the `1975–1977` Emergency (`1.73–1.77`) and surge again after `2014`, with High Court Independence (`v2juhcind`) climbing near `1.30` and Media Censorship (`v2mecenefm`) reaching `1.20–1.40` by `2024–2025`.

> **What this figure shows:** Post-2014 expert disagreement on India's courts and media approached 1975–1977 Emergency levels even as self-reported coder confidence stayed high.

---

### White Paper III — 179-Country Global & Reports Audit (6 Figures)

#### WP3 Fig 1 — Global Retroactive Downward Drift (`v5–v16`, 179 Polities)

![WP3 Fig 1](images/wp3/wp3_fig1_global_retroactive_drift.png)

* **Panel A (Regional Asymmetry across 179 Polities):** Under the fixed-vintage `v16 − v10` control (`2000–2019`), **Western Europe & North America** updated symmetrically (**50.0%** negative, mean `−0.001` EDI, `+0.002` LDI; Switzerland and Denmark `0/20` negative), whereas **Sub-Saharan Africa (88%)**, **MENA (86%)**, and **Eastern Europe & Central Asia (80%)** drifted systematically downward.
* **Panel B (Fixed-Year Trajectories, Global vs. India):** Treating countries independently, **153 of 179 nations (85.5%, `p = 4.32 × 10⁻²³`; fixed `v10`: 136/179, `p = 1.91 × 10⁻¹²`)** and **75.1%** of 4,457 country-years (`p = 8.24 × 10⁻²⁴⁷`) moved downward, hitting **14 of Earth's 15 most populous states (93.3%)**.

> **What this figure shows:** Retroactive downward drift is global yet regionally asymmetric—symmetric in Western democracies while steadily revising the Global South and mega-states downward.

---

#### WP3 Fig 2 — Retroactive Regime Rewriting (`RoW`, `v8–v16`) & Erased Autocracy Majority

![WP3 Fig 2](images/wp3/wp3_fig2_row_rewrites_and_india.png)

* **Panel A (India's Rewritten Regime History, `2014–2025`):** Calendar years `2017–2018` were contemporaneously solid `ED` (`v8–v9`) before migrating to `ED−` and flipping to `EA+` (`v13+`); `2019` shifted `ED−` (`v10`) → `EA+` (`v11–v12`) → `EA` (`v13–v16`).
* **Panel B (The Erased Autocracy Majority):** Contemporaneous releases spiked to `+5` (`92` Aut vs. `87` Dem in `2019`, DR 2020's headline) and `+1` (`90` vs. `89` in `2021`). Retroactive `v15`/`v16` revisions erased both years back below zero (`−7` and `−5`), enabling DR 2025 to re-announce `2024` (`91` vs. `88`) as a *"first in over 20 years."*

> **What this figure shows:** Across `v8–v16`, **354 country-years (8.27%)** flipped `RoW` tier across **82 nations (45.8%)**, including **187 binary flips** across **49 nations (27.4%)**.

---

#### WP3 Fig 3 — Replicating the Four Co-PIs' Dissent on V-Dem `v16`

![WP3 Fig 3](images/wp3/wp3_fig3_copi_sensitivity_dashboard.png)

* **Panel A ("The India Effect"):** Global democratic population share drops **`−25.74` pp** (`52.2% → 26.4%`, `2012–2025`) with all 179 polities vs. **`−9.51` pp** (`41.7% → 32.2%`) excluding India—proving India alone drives **63.1%** of the headline population drop.
* **Panel B (`68% HPD` vs. `95%` Significance):** Switching from V-Dem's loose `68%` (~1 SD) rule (`52` 10-yr LDI declines; `3` 1-yr declines) to an **exact two-sided 95% difference test** cuts 10-yr LDI declines **`−32.7%`** (`52 → 35`; `74.3%` flat; 1-yr = `2`), while **non-overlapping 95% CIs** cut them **`−53.8%`** (`52 → 24`; `82.7%` flat) and eliminate **`100%`** of 1-yr LDI declines (`0/179`).

> **What this figure shows:** Population weighting dominated by India (`63.1%`) and loose `68%` bounds drive most of the headline crisis narrative criticized by four of V-Dem's five Principal Investigators.

---

#### WP3 Fig 4 — Global Effective Sample Collapse (`Kish N_eff`) & Cross-Regional Bridge Silos (`v16`)

![WP3 Fig 4](images/wp3/wp3_fig4_global_coder_neff_and_bridges.png)

* **Panel A (Nominal `nr` vs. `Kish N_eff` Across All 179 Countries):** Under linear `*_beta` weighting, **92.2%** of nations fall below 5 effective coders on High Courts (**30.2%** at `≤ 3`, including Sweden `2.85` and Australia `2.86`) and **86.6%** on Media Censorship (`17` silent breaches). Under IRT Fisher-information `β²` weights, High Court `Kish N_eff < 5` reaches **99.4%** (`178/179`; `64.8% ≤ 3`; India `2.10`).
* **Panel B (Cross-Regional Active Bridges):** **58 of 179 polities (32.4%)** have zero active cross-regional bridge coders—including **India (`0/21`), Vietnam (`0/10`), Canada (`0/7`), Philippines (`0/8`), and South Korea (`0/14`)**—versus **USA (`52.2%`), France (`36.4%`), Italy (`30.8%`), China (`25.0%`), and Germany (`18.8%`)**.

> **What this figure shows:** Effective-sample collapse affects 8–9 in 10 nations globally while one-third of all ranked polities lack direct cross-regional calibration bridges.

---

#### WP3 Fig 5 — Cross-National Coder Polarization (`v16`) & The 6-Year Upstream CSV SD Bug (`v9–v14`)

![WP3 Fig 5](images/wp3/wp3_fig5_conf_polarization_and_sd_bug.png)

* **Panel A (Confidence–Polarization Paradox Across 10 Polities):** Self-reported confidence clusters near `0.81–0.90` everywhere, while 2025 inter-coder SD splits sharply—**India (`1.11`)**, **USA (`0.96`)**, and **Mexico (`0.91`)** vs. **Germany (`0.23`)** and **Sweden (`0.10`)** (a **10.86×** India-vs.-Sweden gap at identical `~0.89` confidence).
* **Panel B (Six-Year Popoviciu Violation in Official CSVs):** From `v9` through `v14` (`DR 2019–2024`), official CSVs shipped `v2xdl_delib_sd` with median **`0.632–0.633`** (`> 0.500` Popoviciu maximum on `[0, 1]`) across **179/179 countries** (`113,523` all-year cells; `1,074` terminal-year) before silent remediation in `v15` (`0.103`) with zero errata.

> **What this figure shows:** Identical `~0.89` confidence masks an 11× polarization gap across countries, while an unchecked upstream CSV bug shipped mathematically impossible SDs for six consecutive years.

---

#### WP3 Fig 6 — Rhetorical Escalation, Institutional Distancing & Ten-Year Defect Matrix (`DR 2017–2026`)

![WP3 Fig 6](images/wp3/wp3_fig6_rhetoric_and_defect_timeline.png)

* **Panel A (Rhetorical Escalation & 4-Stage Disclaimer Distancing):** Alarmist lexicon density climbs **5.89×** (`21.3` in `2017` → `125.6` in `2025` and `114.2` in `2026`; header-stripped evaluative-only ex-`autocratiz*`: **3.09×**) while uncertainty lexicon stays flat (`~11/10k`), pushing the ratio from `2.25×` to `10.04×` as disclaimers escalate to **Stage 2** (distancing DR `2025–2026` from the V-Dem Institute itself).
* **Panel B (Ten-Year Defect Matrix):** Maps 6 years of corrupted DCI SDs, 8 years of the `69 vs. 71` diagram mismatch, 3 Indian statutory errors, activist tracker citations, DR 2026's deleted Methodology section, and 3 consecutive 4-of-5 Co-PI dissents (`D`).

> **What this figure shows:** Rising alarmist framing coincided with collapsing editorial QA and an unprecedented public break by four of V-Dem's five Principal Investigators.

---

### 10-Year Democracy Reports Forensic Companion (`DR 2017–2026`, 6 Figures)

> Full standalone plain-English guide (with all 8 infographic pattern cards): [`docs/explainers/dr-forensic-companion-explainers.md`](docs/explainers/dr-forensic-companion-explainers.md) · PDF: [`VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.4.0/VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf)

#### DR Fig 1 — Ten-Year Rhetorical Escalation, India Focus, & Verified QA Defect Density (`DR 2017–2026`)

![DR Fig 1](images/dr_forensics/fig1_rhetoric_and_defects.png)

* **Everyday Analogy — The Smoke Alarm Sensitivity Knob:** Imagine a building whose fire alarm goes off six times louder every year—not because six times as many rooms caught fire, but because someone kept turning the sensitivity dial higher while skipping the annual wiring inspection.
* **How to Read It:** Panel A pairs headline crisis vocabulary per 10k words (navy bars, `18.4 → 112.3` in DR 2025; `97.9` in DR 2026), header-stripped evaluative-only language excluding `autocratiz*`/`backslid*` (dashed amber, `1.78×`), and the Alarmism-to-Uncertainty ratio (crimson diamonds, up to `11.83×`) across the `2024–2026` Co-PI dissent era. Panel B pairs India/Indian mentions (`328` total) against programmatically verified QA defect hits (`71` hits across `43` rules, peaking at `15` in DR 2026).

> **What this figure shows:** Crisis vocabulary surged sixfold while editorial and mathematical QA defects peaked in DR 2026 alongside three consecutive years of Co-PI dissent.

---

#### DR Fig 2 — Six-Year Popoviciu Bound Violation & Mixed Separators in Master Tables (`DR 2017–2026`)

![DR Fig 2](images/dr_forensics/fig2_popoviciu_six_year_bug.png)

* **Everyday Analogy — The 125% Rain Forecast:** By Popoviciu's inequality (1935), any `[0, 1]` index can never have a standard deviation above `0.500`. Printing `0.648` is like forecasting a 125% chance of rain every day for six straight years.
* **What It Really Means:** Printed DCI SDs jumped from normal (`0.016–0.150` in DR `2017–2018`) into the impossible pink zone (`0.603–0.648` across DR `2019–2024`; `179/179` polities and `113,523` CSV cells), dropped silently in DR 2025 (`0.034–0.114`) with zero errata, and DR 2026 Table A2 mixed European commas (`0,037`, p. 48) with periods (`0.119`, p. 49) inside one table.

> **What this figure shows:** Basic automated bounds and schema checks were absent from V-Dem's flagship table production pipeline across a full decade.

---

#### DR Fig 3 — The Shrinking Tape Measure: Dataset Revisions vs. Report Narratives for India

![DR Fig 3](images/dr_forensics/fig3_india_shrinking_tape_measure.png)

* **Everyday Analogy — The Shrinking Tape Measure:** Trimming a quarter-inch off your tape measure every spring and overwriting old notebook entries makes your past shrink every year while threshold dates march backward.
* **What It Really Means:** Panel A shows all `25/25` overlapping India years (`2000–2024`) revised downward from earliest vintage to `v16`. Panel B maps the resulting four contradictory printed breakdown dates (`2019` in DR 2021, misprinted `'ED in 2020'` in DR 2022, `2018` in DR 2024, `2017` in DR `2025–2026`) alongside `2008/2009` pre-Modi episode onset dates.

> **What this figure shows:** Unlogged retroactive re-estimation handed readers of consecutive flagship reports mutually contradictory histories.

---

#### DR Fig 4 — Ten-Year Forensic Audit Matrix Across 12 Defect & Governance Categories (`DR 2017–2026`)

![DR Fig 4](images/dr_forensics/fig4_forensic_matrix_10yr.png)

* **Everyday Analogy — The Restaurant Health-Inspection Scorecard:** One menu smudge is a typo; red flags across every kitchen station for ten consecutive years expose a systemic pipeline gap.
* **What It Really Means:** Maps `×` (verified defects) and `D` (4-of-5 Co-PI dissents) across `DR '17` through `DR '26`—documenting 8 years of the `69 vs. 71` diagram error, 6 years of impossible Popoviciu SDs, typos in all 10 editions, and peak breakdown in DR 2026.

> **What this figure shows:** Publication-layer defects are systemic across all ten editions rather than isolated slips.

---

#### DR Fig 5 — Statistical Photo-Finish Around India (EDI Ranks `#85–#115`, `V-Dem v16 / 2025`)

![DR Fig 5](images/dr_forensics/fig5_india_peers_uncertainty_band.png)

* **Everyday Analogy — The Blurry Marathon Finish-Line Camera:** Publishing exact single-digit finish places from an out-of-focus finish-line photo turns statistical blur into artificial precision.
* **What It Really Means:** India (`#106`, 68% HPD `[0.333, 0.422]`) overlaps `25` peer countries from `#92` Sierra Leone to `#119` Serbia, while twelve nations straddle the `0.50` regime cliff.

> **What this figure shows:** Deterministic integer rankings disguise a 28-rank statistical tie band around India.

---

#### DR Fig 6 — Downstream Propagation: V-Dem Coder Fragility Predicts Sovereign Credit Blur (`n = 171`)

![DR Fig 6](images/dr_forensics/fig6_downstream_credit_noise_propagation.png)

* **Everyday Analogy — The Wobbly Ruler Wired Into a Bank's Mortgage Calculator:** Measurement wobble inside five arguing expert ratings travels straight through World Bank WGI into bond-market credit spreadsheets.
* **What It Really Means:** Across `171` sovereigns, V-Dem EDI posterior SD (`ρ = +0.461`, `q < 0.001`), raw inter-coder SD (`+0.262`, `q < 0.001`), IRT weight inequality (`+0.255`, `q < 0.001`), and collapsing Kish effective sample ratios (`−0.182`, `q = 0.014`) all predict wider empirical 90% Fitch credit-rating blur after controlling for GDP per capita, population, and world region.

> **What this figure shows:** Upstream V-Dem coder polarization and thin panels propagate directly into sovereign risk uncertainty.

---

## Visual Gallery (Appendix A Public-Explainer Plates)

All **31 Appendix A infographic plates** organized cleanly by publication (for the full visual directory including vector PDFs and cover art, see [`images/README.md`](images/README.md)).

**Jump to gallery:** [White Paper I (14 Cards)](#white-paper-i-appendix-a-14-flaw-cards) · [White Paper II (6-Panel Poster)](#white-paper-ii-appendix-a-6-panel-poster) · [White Paper III (8 Cards)](#white-paper-iii-appendix-a-8-global-pattern-cards) · [10-Year Forensic Companion (8 Cards)](#10-year-forensic-companion-appendix-a-8-publication-pattern-cards)

### White Paper I Appendix A (14 Flaw Cards)

| Visual Plate | Flaw & Verified Checksum |
| :--- | :--- |
| ![WP1 Flaw 01](images/wp1/wp1_flaw_01.png) | **Flaw #1 — The Empty Judge's Table:** Systemic breach of V-Dem's 5-coder minimum (`nr < 5` up to `48.0%`) and `nr ≤ 3` "do not use" floor (`21.3%–23.4%` in 2025 election countries). |
| ![WP1 Flaw 02](images/wp1/wp1_flaw_02.png) | **Flaw #2 — The Restaurant Where Only Critics Stayed:** Severe panel attrition (`−48.2%` avg; up to `−70.6%` on courts/laws) and selective exit of higher-rating baseline coders on 13 of 20 core metrics. |
| ![WP1 Flaw 03](images/wp1/wp1_flaw_03.png) | **Flaw #3 — The "Expert Consensus" That Doesn't Exist:** Extreme raw rating polarization across the full `0–4` codebook scale and high Leave-One-Coder-Out leverage (`±0.45–0.50` pts on 5-coder panels). |
| ![WP1 Flaw 04](images/wp1/wp1_flaw_04.png) | **Flaw #4 — The "South Asian Silo" (Broken Calibration):** 7 of 7 active India bridge coders link exclusively to South Asian neighbors, with zero direct bridges to OECD, European, East Asian, or Latin American peers. |
| ![WP1 Flaw 05](images/wp1/wp1_flaw_05.png) | **Flaw #5 — The Single-Country Echo Chamber:** Bridge vs. India-only schism (`+1.14` to `+2.17` higher from bridge coders on 4 of 5 core metrics) and 3-coder Post-2005 clique amplification across surveys. |
| ![WP1 Flaw 06](images/wp1/wp1_flaw_06.png) | **Flaw #6 — The Hidden Volume Knobs (`*_beta`):** Thin-panel effective sample size collapse (`Kish N_eff = 2.83` linear / `2.10` `β²` on High Court Independence) and uneven IRT weights favoring uncalibrated India-only coders on 14 of 20 metrics (note: IRT down-weighting also raised India's `v2juhcind` from raw `1.80` to `2.34`). |
| ![WP1 Flaw 07](images/wp1/wp1_flaw_07.png) | **Flaw #7 — The English-Only Ivory Tower:** Academic and linguistic recruitment homogeneity (`85%` academics, `81%` English, zero South Asian languages, zero South Asia Regional Centers, and withheld PSQ data). |
| ![WP1 Flaw 08](images/wp1/wp1_flaw_08.png) | **Flaw #8 — Unfinished Math: 23 Broken Parts Inside:** 23 unconverged `v16` variables (including `v2cltrnslw`, `v2elrgstry`, `v2exdjcbhg`, and `v2x_cspart`) embedded inside headline indices and RoW classifications. |
| ![WP1 Flaw 09](images/wp1/wp1_flaw_09.png) | **Flaw #9 — The Blurry Photo Finish ("Rank #106"):** False precision of integer league-table ranks; India's 2025 68% HPD interval `[0.333, 0.422]` overlaps 25 countries across a 28-rank statistical tie band (`#92–#119`). |
| ![WP1 Flaw 10](images/wp1/wp1_flaw_10.png) | **Flaw #10 — Moving Goalposts, Impossible Math & Sloppy QA:** Unmodeled time-varying coder drift, hindsight UI edits, BFA Heywood cases (`uniqueness > 1.00`, up to `3.052`), and `v16` documentation QC slips. |
| ![WP1 Flaw 11](images/wp1/wp1_flaw_11.png) | **Flaw #11 — The Built-In Penalty Against Big Countries:** Absolute-count rubrics (`v2elpeace`, `partial r = −0.496, p < 0.0001`) penalizing mega-federations while proportionally worded `v2elvotbuy` is null among competitive regimes (`EDI ≥ 0.35`, `n = 107`: `p = 0.152` GDP-only; `p = 0.068` with 6-region FE; global `n = 157` with region FE `p = 0.034`, `r = −0.160`). |
| ![WP1 Flaw 12](images/wp1/wp1_flaw_12.png) | **Flaw #12 — The Multiplying Report Card Cliff:** Non-linear multiplicative drag (`v2x_mpi = 0.123` vs. `v2x_api = 0.631` / equal-weighted `0.707`) and arbitrary `^1.585` exponent driving the `< 0.50` binary RoW autocracy cliff (relative ranks remain near `#106–#107` under additive/equal-weighted formulas). |
| ![WP1 Flaw 13](images/wp1/wp1_flaw_13.png) | **Flaw #13 — The Scoreboard That Ignores the Game:** Exclusion of empirical electoral outcomes (2024 Lok Sabha majority shift), stale `v12` curriculum inputs, 158 years of colonial stock baggage, and federal mental averaging. |
| ![WP1 Flaw 14](images/wp1/wp1_flaw_14.png) | **Flaw #14 — When Reality Contradicts the Ranking:** Divergent validity against pre-merged World Bank WGI, TI CPI, Freedom House PR, and Lexical Index benchmarks plus peer-group anomalies (`#85–#105`). |

### White Paper II Appendix A (6-Panel Poster)

| Visual Plate | Summary |
| :--- | :--- |
| ![WP2 Appendix Six-Panel Infographic](images/wp2/wp2_flaws_six_panel_20261224.jpeg) | **WP2 Longitudinal Synthesis (`v5–v16`):** Six-panel companion poster summarizing India's 25-of-25 retroactive downward drift, 100% subjective-pillar origin, `v13` coder-churn wave, and confidence–polarization divergence across 36 archived CSVs (`23.9 GB`). |

### White Paper III Appendix A (8 Global Pattern Cards)

| Visual Plate | Pattern & Verified Checksum |
| :--- | :--- |
| ![WP3 Card 01](images/wp3/wp3_card_01.png) | **Pattern #1 — The Global Shrinking Ruler (`v5–v16`):** `75.14%` of 4,457 country-years revised downward (`p = 8.24 × 10⁻²⁴⁷`); Western Europe & North America symmetric (`50.0%` vs. `v10`) against Africa (`88.2%`), MENA (`85.7%`), and Top-15 populous states (`93.3%`). |
| ![WP3 Card 02](images/wp3/wp3_card_02.png) | **Pattern #2 — The Rewritten History Book (`RoW` Flips):** `354` tier flips across 82 nations (`45.8%`) and `187` binary flips across 49 nations (`27.4%`), erasing DR 2020's `92–87` autocracy majority and giving India four contradictory breakdown dates (`2019`, `2020`, `2018`, `2017`). |
| ![WP3 Card 03](images/wp3/wp3_card_03.png) | **Pattern #3 — The Mutiny in the Back Pages (4 of 5 Co-PIs):** Four-stage disclaimer split distancing DR `2025–2026` from the V-Dem Institute itself; India accounts for `63.1%` of the global democratic population drop; `LDI > 0.50` fell `−1.5%` vs. RoW LD `−29.5%`. |
| ![WP3 Card 04](images/wp3/wp3_card_04.png) | **Pattern #4 — Moving the Statistical Goalposts (`68%` vs. `95%`):** Standard 95% bounds eliminate `100%` of `2024→2025` LDI declines (`0/179`) and cut 10-year declines `−53.8%` (`52 → 24`, `82.7%` unchanged); Clean Elections among electoral regimes rose `+0.0044`. |
| ![WP3 Card 05](images/wp3/wp3_card_05.png) | **Pattern #5 — The Global Empty Jury (`92.2%` `N_eff` Collapse):** `92.2%` linear (`99.4%` `β²`) of all 179 nations fall below 5 effective coders on High Courts (`30.2% ≤ 3`, including Sweden `2.85` & Australia `2.86`), `86.6%` on Media (`17` silent breaches), and local coders outweigh bridges in `60.3%` of courts. |
| ![WP3 Card 06](images/wp3/wp3_card_06.png) | **Pattern #6 — Calibration Walls Around the World (Bridge Silos):** `58/179` countries (`32.4%`) have zero active cross-regional bridges (including India `0/21`, Canada `0/7`, South Korea `0/14`); India's 2025 coder SD (`1.1085`) is `10.86×` Sweden (`0.1021`) at identical `~0.89` confidence. |
| ![WP3 Card 07](images/wp3/wp3_card_07.png) | **Pattern #7 — The Six-Year Impossible Error Bar (`v9–v14`):** Official archived CSVs violated Popoviciu's `0.500` ceiling on `[0, 1]` by shipping `v2xdl_delib_sd` of `0.596–0.666` for `179/179` nations (`113,523` all-year cells; `1,074` terminal-year) across six releases before silent remediation in `v15` (`0.103`). |
| ![WP3 Card 08](images/wp3/wp3_card_08.png) | **Pattern #8 — From Academic Index to Advocacy Megaphone (`DR 2017–2026`):** `5.89×` surge in alarmist lexicon (`21.3 → 125.6` per 10k words), 8-year `69 vs. 71` diagram bug, 3 Indian statutory errors, activist trackers, deleted Methodology section, `0.005%` `100×` error, and Table 5 copy-paste. |

### 10-Year Forensic Companion Appendix A (8 Publication Pattern Cards)

| Visual Plate | Pattern & Verified Checksum |
| :--- | :--- |
| ![DR Card 01](images/dr_forensics/dr_card_01.png) | **Pattern #1 — The 100× Decimal & Bounds Failures:** Two independent 100× arithmetic errors (DR 2021 fn. 32 & DR 2026 pp. 19, 28), 6-year Popoviciu SD violations (`0.596–0.74 > 0.50`), and mixed comma/period decimals (`0,037` vs. `0.119`) inside DR 2026 Table A2. |
| ![DR Card 02](images/dr_forensics/dr_card_02.png) | **Pattern #2 — Corrupted Tables, Missing Countries & Copy-Paste Bugs:** Wholesale Table 4→5 date copy-paste (DR 2026 p. 24), DR 2018 Table A3 truncating Syria/Eritrea/North Korea, misplaced Row-1 countries (Zanzibar & Algeria), and 8-year `69 vs. 71` diagram mismatch. |
| ![DR Card 03](images/dr_forensics/dr_card_03.png) | **Pattern #3 — Five Verified Indian Legal & Source Errors:** Nonexistent `'Constitution of India 2017 §124A'`, pre-2014 articles misdated `'2017'`, unsubstantiated `'ethnic cleansing'` claim, defamation/sedition splice, UAPA/CAA conflation, plus Thailand's URL cited for Lesotho (DR `2025–2026`). |
| ![DR Card 04](images/dr_forensics/dr_card_04.png) | **Pattern #4 — The Uncertainty Cushion Double Standard:** Protective caution notes for Western `ED+` downgrades vs. zero caveats for symmetric India `EA+`, asymmetric electoral resilience (USA Jan 6 & Chad vs. India 2024), and absurd DR 2026 Table A2 placements. |
| ![DR Card 05](images/dr_forensics/dr_card_05.png) | **Pattern #5 — Goalpost Shifting & Moving History (`2017–2026`):** Three shifting autocratizer definitions, four contradictory India breakdown dates (`2019`, `'2020'`, `2018`, `2017`), and pre-2014 `2008/2009` ERT onset paired with static post-2014 partisan attribution. |
| ![DR Card 06](images/dr_forensics/dr_card_06.png) | **Pattern #6 — The Circular Validation & Pessimism Loop:** Citing IDEA, Article 19, and WGI as `'consensus'` despite direct V-Dem ingestion, `88%` coder pessimism baseline (V-Dem WP 154), and `100%` subjective drift while global Clean Elections rose `+0.0044`. |
| ![DR Card 07](images/dr_forensics/dr_card_07.png) | **Pattern #7 — The Governance Rupture & Co-PI Revolt:** Four-stage disclaimer escalation excluding the V-Dem Institute itself (DR `2025–2026`), Staffan Lindberg's exit as Director, and three consecutive 4-of-5 Co-PI dissenting commentaries rebuking `'inflated language'`. |
| ![DR Card 08](images/dr_forensics/dr_card_08.png) | **Pattern #8 — From Broken QA to Sovereign Bond Markets:** Cross-study propagation into Fitch SRM (`−0.9560` notches/100× pop; `v2x_polyarchy_sd` `ρ = +0.461` credit blur) and causal SCM (`p = 0.158 → #1/19`), plus three foundational institutional safeguards. |

---

## AI Transparency & Citation

This audit pipeline and white papers were directed, executed locally against official V-Dem files, and verified by **Ajay Kumar** using **Google Gemini** (Google, 2026–2027).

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

Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**, matching V-Dem's ShareAlike obligation. When adapting or redistributing derivative works, attribute both the V-Dem Institute (Coppedge et al., 2015–2026; DOI: `10.23696/vdemds26`) and Ajay Kumar (2026–2027), note modifications, and keep the CC BY-SA 4.0 license.
