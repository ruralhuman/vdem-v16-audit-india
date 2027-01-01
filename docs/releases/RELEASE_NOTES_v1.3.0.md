## Overview

`v1.3.0` completes the **Open-Science V-Dem Methodological Audit Trilogy** (*mutursprache*, ISSN 3056-6541; CC BY-SA 4.0), extending the single-vintage (`v16`, White Paper I) and India longitudinal (`v5-v16`, White Paper II) audits globally across **all 179 contemporary polities** and all **ten V-Dem Annual Democracy Reports (2017-2026; 620 pages, 295,396 words)**.

This release includes **White Paper III**, the **WP3 Figure Explainers Companion PDF**, **6 new 300-DPI figures**, **8 Appendix A infographic plates**, all local Python replication scripts, updated documentation (`README.md`, `images/README.md`, `docs/explainers/figure-explainers.md`, `CITATION.cff`, `requirements.txt`), full **SHA-256 verification manifests**, and Page 8 repairs to White Paper II.

## Release Assets (`releases/`)

| File | Scope | Status |
| :--- | :--- | :--- |
| `VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf` | White Paper III (179-country global audit & 10-year Democracy Reports forensics) | New |
| `VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf` | WP3 Figure Explainers Companion (7-page walkthrough for WP3 Figs 1-6) | New |
| `VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf` | White Paper II (repaired Page 8 Table 4.2 URL & header) | Updated |
| `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` | White Paper I (single-vintage v16 India forensic audit) | Included |
| `VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf` | WP1-WP2 Figure Explainers Companion (11 pages) | Included |
| `RELEASE_SHA256SUMS.txt` | SHA-256 checksum manifest for all 5 release PDFs | Updated |

## Headline Verified Findings (White Paper III)

1. **Asymmetric Global Retroactive Drift (`v5-v16`):** 3,349 of 4,457 country-years (75.14%, p = 8.24e-247) and 153/179 nations revised downward vs. earliest release; fixed `v16 - v10` shows Western Europe & North America symmetric (50.0% negative, mean -0.00065) vs. Sub-Saharan Africa (88.2%), MENA (85.7%), Eastern Europe & Central Asia (80.0%), and Top-15 populous nations (93.3%). Only 58/2,148 (2.70%) single-step anchor checks breached prior 68% HPD bands.
2. **Retroactive Regime Rewriting (`RoW`, `v8-v16`):** 354/4,278 country-years (8.27%) flipped tier across 82 nations (45.8%), including 187 binary Democracy/Autocracy flips across 49 nations (27.4%). Retroactive re-estimation erased DR 2020's 92-87 autocracy majority before DR 2025 re-announced 91-88 as "the first time in over 20 years," and printed four conflicting breakdown dates for India (2019, 2020, 2018, 2017).
3. **Replication of the Four Co-PIs' Dissent (`v16`):** Front-cover disclaimers escalated across four stages (distancing DR 2025-2026 from the V-Dem Institute itself). India drives 63.1% of the 2012-2025 global democratic population drop (-25.35 pp all vs. -9.36 pp ex-India); continuous `LDI > 0.50` shifted -1.5% (66 to 65) vs. RoW LD -29.5% (44 to 31); at 95% CI, 0/179 nations declined on LDI in 2024-2025 and 10-year declines drop 53.8% (52 to 24; 82.7% unchanged); and Clean Elections among electoral regimes (`v2x_elecreg = 1`) rose +0.0044 (2015-2025).
4. **Global Coder-Level Forensics (`v16` 824,711 rows & `v9-v16` 14.9 GB):** 92.2% of all 179 nations fall below `Kish N_eff < 5` on High Court Independence (30.2% <= 3, median 3.54, including Sweden 2.85 and Australia 2.86); 86.6% on Media Censorship (17 silent breaches); 58/179 (32.4%) have zero active cross-regional bridge coders (including India, Canada, South Korea, Vietnam, Philippines); and India's 2025 inter-coder SD (1.1085) is 10.86x Sweden (0.1021) at identical ~0.89 confidence.
5. **Six-Year Upstream CSV Popoviciu Violation (`v9-v14`):** Official archived Country-Year CSVs shipped impossible `v2xdl_delib_sd` values (0.596-0.666, exceeding Popoviciu's 0.500 ceiling on [0, 1]) for 179/179 nations (1,074 cells) before silently fixing them in `v15` (0.103) with zero errata.
6. **Ten-Year Rhetoric & Editorial Audit (`DR 2017-2026`):** Alarmist lexicon density surged 5.89x (21.33 to 125.56 per 10,000 words; Alarm-to-Uncertainty Ratio 2.25x to 10.04x) alongside an 8-year 69 vs. 71 diagram bug, three Indian statutory errors, activist Substack/tracker citations, deletion of the Methodology section in DR 2026, a 100x decimal error printed twice (0.005% vs. 0.5%), and Table 4 to 5 copy-paste corruption.

## Verification

    cd releases && shasum -a 256 -c RELEASE_SHA256SUMS.txt
