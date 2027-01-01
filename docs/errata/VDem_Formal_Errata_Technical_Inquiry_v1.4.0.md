# Formal Technical Errata & Pre-DR 2027 Quality-Control Inquiry

* **Date:** January 1, 2027
* **To:** V-Dem Annual Democracy Report Editorial Team; V-Dem Principal Investigators (Prof. Michael Coppedge, Prof. John Gerring, Prof. Carl Henrik Knutsen, Prof. Jan Teorell)
* **From:** Ajay Kumar, Independent Researcher, Münster, Germany (`mutursprache`, ISSN 3056-6541)
* **Reference:** Open-Science Audit Repository `https://github.com/ruralhuman/vdem-v16-audit-india` (Release `v1.4.0`, CC BY-SA 4.0)

Dear V-Dem Editorial Team and Co-Principal Investigators,

In appreciation of V-Dem's open-access research infrastructure—and echoing the methodological rigor reflected in the Co-Principal Investigators' commentaries in *Democracy Reports 2024–2026*—I am submitting a concise, strictly factual errata ledger compiled from an automated audit of all ten V-Dem Annual Democracy Reports (DR 2017–DR 2026; 620 pages) and official archived CSVs (`v5`–`v16`). Every item below is machine-verifiable without normative interpretation and is submitted constructively ahead of the *Democracy Report 2027* (`v17`) release.

## 1. Summary of Machine-Verifiable Publication & Pipeline Defects

| # | Category | Exact Edition & Location | Verifiable Empirical / Documentary Defect |
| :--- | :--- | :--- | :--- |
| 1 | **Popoviciu SD Bound Violation** | CSVs `v9`–`v14`; DR 2019–2024 Appendices | `v2xdl_delib_sd` prints `0.596–0.666` across 179/179 countries (`113,523` all-year cells)—exceeding the strict Popoviciu (1935) ceiling of `0.500` on `[0, 1]` indices (and up to `0.74` across 6 tables in DR 2019)—before dropping silently to `0.103` in `v15`/DR 2025 with zero errata. |
| 2 | **100× Decimal-Scaling Errors** | DR 2026 pp. 19, 28; DR 2021 p. 16 fn. 32 | DR 2026 twice reports 40M people in stand-alone democratizers as `"0.005%"` of world population (actual: `40M / 8B = 0.005 = 0.5%`). DR 2021 reports a `0.011` `[0,1]` LDI shift (Timor-Leste `0.4636 -> 0.4746`) as `"0.01%"` (also off by 100×). |
| 3 | **Table 4→5 Column Corruption** | DR 2026 Table 5 (p. 24 vs. p. 23) | All ten entries in Table 5's `"Start of Reversal"` column (`2009, 2009, 2008, 2023, 2019, 2020, 2019, 2022, 2023, 2023`) are a verbatim copy-paste of Table 4's `"Episode Start"` column for unrelated countries (misdating Burkina Faso `2009` vs. `2017`, Myanmar `2022` vs. Feb 2021 coup, Libya `2023` vs. `2013`). |
| 4 | **Table Formatting & Truncation** | DR 2026 p. 48–49; DR 2018 p. 81; DR 2019 p. 59 | DR 2026 Table A2 switches from comma decimals on p. 48 (Denmark `0,037`) to period decimals on p. 49 (India `0.119`) and misprints Algeria (Rank 131) as Row 1 above Rank 91; DR 2018 Table A3 drops Ranks 176–178 (Syria, Eritrea, North Korea); DR 2019 Table A2 misprints Zanzibar (Rank 138) as Row 1. |
| 5 | **Wrong-Country Citations** | DR 2025 p. 34 fn. 29; DR 2026 p. 31 fn. 31; DR 2018 p. 70 | Two consecutive reports cite `freedomhouse.org/country/thailand/freedom-world/2024` (Thailand) to substantiate Lesotho's 2022 elections. DR 2018 p. 70 misdates an April 24, 2014 *New York Times* article as `"2017"`. |
| 6 | **Statutory Misattributions (India)** | DR 2018 pp. 33, 70; DR 2021 p. 20; DR 2024 p. 25 | DR 2018 cites `"The Constitution of India 2017, § 124A"` (sedition was IPC 1860, not the Constitution); DR 2021 splices sedition life-imprisonment language onto criminal defamation (IPC §§499–500); DR 2024 claims secularism was undermined by amending the anti-terror statute UAPA (2019) rather than the Citizenship Amendment Act (CAA). |
| 7 | **Diagram, Caption & Count Clashes** | DR 2018–2025; DR 2022 p. 15, 37; DR 2023 p. 42; DR 2024 p. 35; DR 2026 p. 2 vs. 40 | Eight editions state `"71 indicators"` above a diagram summing to `69`; DR 2022 p. 15 misprints `"downgrade to electoral democracy in 2020"` and p. 37 defines disinformation as party hate speech; DR 2023 Fig. 1 pastes DR 2022 counts (`15`/`33` vs. `14`/`42`); DR 2024 Fig. 20 ("Improving Indicators") defines `"declining"`; DR 2026 states `"over 32 million"` (p. 2) vs. `"31,000,000"` (p. 40). |
| 8 | **Methodology Omission & Typos** | DR 2025 p. 49; DR 2026 pp. 27, 35, 37 | DR 2026 removed the Methodology section entirely and prints `"APEARING"`, `"BELITTERING THE RULE OF LAW"`, and `"Reporters without Boarders"`; DR 2025 prints `"6w8 percent"` and `"Imran Kahan"`. |

## 2. Four Constructive Technical Inquiries Ahead of DR 2027 (`v17`)

1. **Formal Errata Issuance:** Does the V-Dem editorial team plan to publish an official errata notice for *Democracy Report 2026* (correcting Table 5, the `0.005%` calculation, Table A2 decimal/row glitches, and footnote 31) and retroactively document the `v9`–`v14` `v2xdl_delib_sd` correction?
2. **Automated Pre-Release QA Gates:** Will automated CI/CD mathematical sanity assertions (Popoviciu `SD <= 0.500` on `[0,1]` indices, uniform decimal formatting, percentage-scaling bounds, and cross-table duplication checks) be integrated prior to `v17` / DR 2027?
3. **Methodology Restoration & Uncertainty Reporting:** Will DR 2027 reinstate the Methodology section and adopt the Co-PIs' recommendations regarding 95% uncertainty benchmarks, Kish effective coder counts (`N_eff`), and cross-regional bridge disclosures?
4. **Version-Diff Changelogs:** Will future dataset releases ship a machine-readable changelog documenting retroactive `RoW` tier shifts and historical score revisions across vintages?

All verification scripts (`scripts/dr_forensics/01`–`06`), exact PDF page hits (`outputs/dr_forensics/forensic_pattern_hits.csv`, 43 rules / 71 hits), and SHA-256 hashes of all ten audited PDFs are publicly archived under CC BY-SA 4.0 at `https://github.com/ruralhuman/vdem-v16-audit-india` (Release `v1.4.0`). I would welcome any factual corrections or technical clarifications for inclusion in our open-science replication log.

Respectfully,  
**Ajay Kumar**  
Independent Researcher, Münster, Germany · `mutursprache.de` (ISSN 3056-6541)
