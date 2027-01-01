# v1.3.6 — Forensic Audit Cleanup, Rebuilt HTML/PDFs & Verified Checksums

**Release Date:** January 1, 2027  
**Publication:** `mutursprache.de` (ISSN 3056-6541) · **License:** CC BY-SA 4.0

Release `v1.3.6` completes a full end-to-end forensic verification of every manuscript, HTML companion, derived CSV, figure generator, and analytical script across the **V-Dem Methodological Audit Trilogy (`v5–v16` & 2017–2026 Democracy Reports)**.

---

## Highlights of `v1.3.6` Changes

### 1. Repository Artifacts, Checksums & Clean HTML Companions
* **100% Verified Tracked Manifest (`SHA256SUMS.txt`):** Committed all derived WP3 and Cross-Study CSVs (`outputs/wp3_global_reports/*.csv`, `outputs/cross_study/meta_merged_country_dataset.csv`) and refreshed `SHA256SUMS.txt` so fresh clones pass `shasum -a 256 -c SHA256SUMS.txt` with zero missing files.
* **Leak-Free HTML Editions (`docs/papers/wp2-longitudinal-full-v1.3.6.html` & `docs/wp3-global-audit-full-v1.3.6.html`):** Rebuilt directly from the full-length publication builders using relative `../images/...` paths (zero `file://` local path leaks, zero raw `wp3_global_v16_kish_ne__*` column names, and clean calendar-year formatting).
* **Corrupted & Stale File Removal:** Removed the accidentally misnamed Python script `docs/wp2-longitudinal-full-v1.3.5.md` and the obsolete `v1.0` overwriter `scripts/update_repo_and_appendices.py`.
* **Legacy `v6` Schema Repair:** Repaired Row 6 of `outputs/wp2_longitudinal/layer_c_other_check.csv` (`V-Dem-DS-CY+Others-v6.csv`), shrinking the file from `75.8 KB` to `1.5 KB` by parsing its semicolon-delimited header cleanly.

### 2. Factual, Numerical & Framing Reconciliations
* **Coder `77283` Longitudinal Provenance (`docs/notes/coder-77283-diagnostic-appendix.md`):** Corrected the earlier "100 years of back-coding" note to **`v15` pre-2000 truncation**, verified via `outputs/wp1_v16_india/coder_beta_summary.csv` (`248/252/254` rows in `v12–v14` → `55` in `v15` → `259` in `v16`, mirrored in Coders `13691` and `91735`), and removed stale pre-verification caveats.
* **White Paper II Builder & Docs:** Synced hardcoded `*_conf` means (`v16 = 0.8005`, `v15 = 0.7993`, `v14 = 0.7981`, `v13 = 0.7945`, `v12 = 0.7864`, `v11/v11.1 = 0.7917`) to `outputs/wp2_longitudinal/india_coder_level_v9_v16_summary.csv`, updated `india_coder_level_indicator_spread.csv` counts to **`5,696` deduplicated data rows** (`v9–v16`, excluding `v11.1`), and updated `india_anchor_matrix.csv` to **`33` deduplicated rows**.
* **White Paper III Builder & Cards:** Synced Sec. 6 population-weighted EDI to **`-0.1107` (`0.4874 → 0.3767`)** (`outputs/wp3_global_reports_global_reports/copi_sensitivity_summary.json`), fixed Table 7.1 `β²` Kish $N_{	ext{eff}} \le 3$ entries (`v2elembaut = 53.6%`, `v2elfrfair = 20.3%`), and clarified that the `3.09×` header-stripped evaluative alarmism ratio excludes both `autocratiz*` and `backslid*`.
* **Visual Explainers & WP1 Flaw Cards (`wp1_flaw_11`–`14`):** Synced peer EDI/HPD tuples to `outputs/wp1_v16_india/india_sensitivity_rerank_diagnostic.csv`, distinguished `-80.5%` cross-formula MPI drop (vs. `v2x_api`) from `-75.1%` time-series drop (vs. 2010), separated India's `13.2%` product of pillar means from V-Dem's `12.3%` MCMC draw-wise `v2x_mpi`, fixed `2010`/`2015` drift rounding (`-0.060`/`-0.104`), fixed Card 11 (`-0.129` on `n = 172`), Card 12 (`0.59` rounding), and Card 14 (`Singapore #97` & `Ivory Coast #103` `nr = 3` pairing), and explicitly scoped the `v2elvotbuy` placebo null to competitive regimes (`EDI >= 0.35`, `n = 107`) while noting global 6-region FE `p = 0.034` (`n = 157`).
* **WP1 Fig 6 Panel A Prose:** Updated `e_wbgi_rle` (`-0.184` in 2021) and `e_wbgi_cce` (`-0.491` / `-0.503` in 2011–2012) to exact `outputs/wp1_v16_india/india_2010_2025_benchmarks.csv` values.

### 3. Replication Script Bug Fixes & Portability
* `scripts/wp3_global_reports/wp3_pdf_report_forensics.py`: Excluded official V-Dem handles (`vdeminstitute`, `VDemProject`) from activist URL counts, restricted `corrupted_sd_bug_rows` to DCI/SD table contexts with optional leading-dot `.623` support, and scoped `table5_reversal_copy_paste_check` to Table 5 headings.
* `scripts/wp2_longitudinal/vdem_v5_v16_audit.py`: Aligned Country-Year frames strictly on integer `year_num` in `compute_hpd_breaches()` so `v6.0→v6.1` and `v6.2→v7.0` transitions are never dropped.
* `scripts/wp2_longitudinal/audit_vdem_cross_version_india.py`: Deduplicated resolved CSV paths in `discover_sources()` and added automatic `sep=";"` / `decimal=","` detection for legacy `v6`.
* `scripts/wp1_v16_india/audit_vdem_v16_deep.py` & `scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py`: Fixed carry-forward `latest_nr` lookup for election variables and aligned `v2elembcap` routing across Steps 4–6.
* Removed hardcoded personal macOS paths across `scripts/cross_study/meta_audit_tests_1_to_3.py`, `scripts/builders/build_wp1_from_odt.py`, `scripts/maintenance/fix_explainers_and_wp1_v135.py`, and `scripts/maintenance/patch_final_two_bugs.py`, and aligned `REPLICATION.md` to `vdem-archive/democracy-reports/`.

---

## Bundled Release Assets (`v1.3.6` — 7 PDFs + Checksums)

| File | Description |
| :--- | :--- |
| `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` | **White Paper I** — Single-vintage `v16` forensic audit (India stress test; 6 figures + 14 Appendix A cards) |
| `VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf` | **White Paper II** — Twelve-release `v5–v16` longitudinal audit (36 CSVs / 23.9 GB) |
| `VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf` | **White Paper III** — 179-country global audit & 10-year Democracy Reports forensics (2017–2026; 6 figures + 8 Appendix A cards) |
| `VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf` | **WP1–WP2 Figure Explainers** — Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (12 pages) |
| `VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf` | **WP3 Figure Explainers** — Non-expert walkthrough for WP3 Figs 1–6 (7 pages) |
| `VDem_India_Trilogy_Visual_Explainer_8pp.pdf` | **8-Page Visual Explainer Summary** — Concise plain-English illustrated synthesis of White Papers I–III |
| `VDem_India_Trilogy_Visual_Explainer_Full.pdf` | **Full Visual Explainer Guide** — 17-page illustrated synthesis of White Papers I–III (14 charts, analogies, Reader Playbook & glossary) |
| `RELEASE_SHA256SUMS.txt` | **Cryptographic Checksums** — SHA-256 manifest covering all 7 release PDF binaries |

---

## Integrity Verification

Download the release PDFs alongside `RELEASE_SHA256SUMS.txt` into `./releases/` and verify byte-for-byte integrity locally:

```bash
cd releases && shasum -a 256 -c RELEASE_SHA256SUMS.txt
```

Verify all tracked repository files from the repository root:

```bash
shasum -a 256 -c SHA256SUMS.txt
```
