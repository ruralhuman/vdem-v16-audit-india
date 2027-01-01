# Release Notes — `v1.4.0` (Unified Trilogy & Ten-Year Democracy Reports Forensic Companion)

* **Release Date:** January 1, 2027
* **Repository:** `ruralhuman/vdem-v16-audit-india`
* **License:** Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)

## What Is New in `v1.4.0`

1. **New 16-Page Standalone Publication-Layer Forensic Companion (`scripts/dr_forensics/`):**
   * Added portable, SHA-256 verified 6-script pipeline (`scripts/dr_forensics/01_index_reports.py` through `06_build_manuscript_pdf_weasyprint.py`) auditing all 10 V-Dem Annual Democracy Reports (`DR 2017–DR 2026`; `620` pages, `372,110` PDF tokens / `303,083` alphabetic words).
   * Committed 6 verified evidence CSVs (`outputs/dr_forensics/*.csv`, `outputs/dr_forensics/*.csv`), 5 publication-grade 300-DPI figures (`fig1`–`fig5`, PDF + PNG), LaTeX tables, `@techreport` BibTeX, standalone HTML, and the 16-page PDF (`VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf`).
   * Appendix A documents all **71 verbatim forensic hits across 43 distinct rules** with exact 1-indexed PDF page coordinates.
2. **White Paper III Hardened & Rebuilt (`v1.4.0`):**
   * Folded **15 newly verified publication-layer defects** into Section 8.1 (Table 8.2) of `docs/papers/wp3-democracy-reports-global-audit.md` and `scripts/builders/build_wp3_global_audit_pdf.py`, including: DR 2026 Table A2 mixed decimal separators (`0,037` comma on p. 48 vs. `0.119` period on p. 49) & misplaced Algeria Row 1; DR 2021 p. 16 fn. 32 100× scale-vs.-percent error; DR 2018 Table A3 truncation dropping Ranks 176–178 (Syria, Eritrea, North Korea); Thailand's Freedom House URL cited for Lesotho across DR 2025 & DR 2026; DR 2018 pre-inauguration sources (NYT 2014 misdated `"2017"`); DR 2019 `"ethnic cleansing"` unsubstantiated India reference, broken Table 1.2 cutoffs, stale `"TO 2017"` headers, and misplaced Zanzibar row; DR 2022 USA Spotlight hate-speech copy-paste; DR 2024 Fig. 20 `"declining"` caption & `"President Khan"`; DR 2026 `32 million` vs. `31,000,000` clash; and persistent typesetting errors (`APEARING`, `BELITTERING`, `Reporters without Boarders`, `6w8 percent`).
   * Rebuilt `releases/VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf` and `docs/papers/wp3-global-audit-full-v1.4.0.html`.
3. **Full Repository Checksum Synchronization:**
   * Updated `README.md`, `CITATION.cff`, `SHA256SUMS.txt` (100% verified over tracked files), and `releases/RELEASE_SHA256SUMS.txt`.

## GitHub Release `v1.4.0` Asset Checklist (`releases/`)

Upload all compiled PDFs, ODT source, standalone HTML explainers, and `RELEASE_SHA256SUMS.txt` from `releases/`:

* `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` (White Paper I)
* `VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf` (White Paper II)
* `VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf` (White Paper III — rebuilt `v1.4.0`)
* `VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf` (**NEW** ~36-page Forensic Companion with 6 Figures, 8-Card Appendix A & Verbatim Appendix B)
* `VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf` (**NEW** Standalone Plain-English Figure & Visual Explainers Handbook)
* `VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf` (**NEW** 1-Page Formal Technical Errata Memo to V-Dem & Co-PIs)
* `VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf`
* `VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf`
* `VDem_India_Trilogy_Visual_Explainer_8pp.pdf` & `.html`
* `VDem_India_Trilogy_Visual_Explainer_Full.pdf` & `.html`
* `VDem_v16_Methodological_Audit_India_v14-v1.3.6.odt`
* `RELEASE_SHA256SUMS.txt`
