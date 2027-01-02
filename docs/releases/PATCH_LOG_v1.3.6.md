# V-Dem Audit Trilogy (`v1.3.5` → `v1.3.6`) — Automated Cleanup Scripts & Patch Log

**Repository:** `ruralhuman/vdem-v16-audit-india`  
**Release:** `v1.3.6` (January 1, 2027)  
**Archived Automation Scripts:**
1. [`scripts/maintenance/cleanup_audit_v136.py`](../../scripts/maintenance/cleanup_audit_v136.py) — Phase 1 forensic cleanup, bug-fix, rebuild, and checksum verification patcher
2. [`scripts/maintenance/finalize_v136_release.py`](../../scripts/maintenance/finalize_v136_release.py) — Phase 2 release documentation, uniform `v1.3.6` edition-stamp polish, HTML/PDF rebuild, leak audit, and manifest packager

---

## 1. What Each Script Does

### A. `scripts/maintenance/cleanup_audit_v136.py` (Phase 1 — Forensic Audit Cleanup)
An idempotent, two-mode (`--check` dry-run / `--apply`) Python patcher implementing every verified fix from the repository-wide forensic audit (`v1.3.5` → `v1.3.6`).

* **Dry-run safety (`--check`):** Makes zero modifications, reports `PENDING`, `OK`, `WARN`, or `MISSING_FILE` per rule, validates Section 5 "Do Not Change" invariants, runs `py_compile`, inspects HTML files for `file://` leaks, and verifies `SHA256SUMS.txt`.
* **Apply & rebuild (`--apply`):** Applies all structural, prose, CSV, and script patches, automatically configures macOS Homebrew `DYLD_FALLBACK_LIBRARY_PATH` for WeasyPrint, rebuilds figures/cards/HTML/PDFs (unless `--skip-rebuild` is passed), and refreshes + read-back verifies `SHA256SUMS.txt` and `releases/RELEASE_SHA256SUMS.txt`.

```bash
# Dry-run verification (makes zero changes)
python3 scripts/maintenance/cleanup_audit_v136.py --check --repo-dir .

# Apply fixes and rebuild artifacts (or pass --skip-rebuild for text/code/checksums only)
python3 scripts/maintenance/cleanup_audit_v136.py --apply --repo-dir .
```

### B. `scripts/maintenance/finalize_v136_release.py` (Phase 2 — Release Documentation & `v1.3.6` Polish)
An idempotent release-finalization tool that synchronizes all user-facing documentation, HTML filenames, `.gitignore` rules, and internal PDF edition stamps to `v1.3.6`.

* **Documentation & packaging:** Generates `docs/releases/RELEASE_NOTES_v1.3.6.md`, updates `README.md` (7th PDF row + refreshed repo tree), `REPLICATION.md`, `CITATION.cff`, `.gitignore`, `images/README.md`, and companion docs.
* **Uniform `v1.3.6` HTML/PDF rebuild & leak audit:** Replaces `-v1.3.5.html` companions with `-v1.3.6.html`, updates hardcoded edition stamps across all PDF builders, optionally rebuilds White Paper I via LibreOffice (`--wp1-odt <path>`), moves root-emitted Visual Explainer PDFs cleanly into `releases/`, removes stray temporary root `.html` files, scans all PDFs via `pypdf` for raw HTML tags / internal column leaks / local `file://` paths, and refreshes both `SHA256SUMS.txt` and `releases/RELEASE_SHA256SUMS.txt`.

```bash
# Dry-run verification (should report PENDING=0, WARN=0 on v1.3.6)
python3 scripts/maintenance/finalize_v136_release.py --check --repo-dir .

# Full apply + rebuild (optionally include --wp1-odt /path/to/wp1.odt)
python3 scripts/maintenance/finalize_v136_release.py --apply --repo-dir .
```

---

## 2. Complete Summary of Changes Made (`v1.3.5` → `v1.3.6`)

### Phase 1 — Forensic Audit Fixes (`scripts/maintenance/cleanup_audit_v136.py`)

#### A. Critical File Corruptions & Repository Artifacts
* **Deleted corrupted `.md` file:** Removed `docs/wp2-longitudinal-full-v1.3.5.md`, which contained an older Python builder script accidentally saved with a `.md` extension.
* **Deleted stale `v1.0` overwriter:** Removed `scripts/update_repo_and_appendices.py` to prevent accidental overwrites of reconciled appendices with obsolete `v1.0` counts.
* **Repaired legacy `v6` CSV schema dump:** Parsed Row 6 (`V-Dem-DS-CY+Others-v6.csv`) in `outputs/wp2_longitudinal/layer_c_other_check.csv` with semicolon-delimiter splitting, fixing `cols = 1` / `has_country_name = False` and shrinking the CSV from `75.8 KB` to `1,510` bytes.
* **Eliminated HTML local path leaks & stale skeleton rendering:** Patched `scripts/builders/build_wp2_longitudinal_pdf.py` and `scripts/builders/build_wp3_global_audit_pdf.py` to emit relative `../images/...` URIs (removing `file://<local-volume>` leaks), format calendar years cleanly, and map double-underscore `wp3_global_v16_kish_ne__*` predictors to readable publication labels.
* **Fixed `README.md` formatting & repo tree:** Repaired broken LaTeX `\ne` newline escape in WP2 Fig 3 caveats and removed the nonexistent `docs/cross_model_checks/grok/` tree entry.
* **Verified cryptographic manifest:** Committed derived WP3 and Cross-Study CSVs and refreshed `SHA256SUMS.txt` so fresh clones pass `shasum -a 256 -c SHA256SUMS.txt` with zero missing files.

#### B. Factual, Numerical & Framing Reconciliations
* **Coder `77283` provenance (`docs/notes/coder-77283-diagnostic-appendix.md`):** Corrected the false "100 years of historical back-coding" claim to **`v15` pre-2000 truncation**, verified via `outputs/wp1_v16_india/coder_beta_summary.csv` (`248/252/254` rows in `v12–v14` → `55` in `v15` → `259` in `v16`, mirrored in Coders `13691` and `91735`), and cleaned stale pre-verification Grok caveats in Section 5.
* **White Paper II builder & docs (`scripts/builders/build_wp2_longitudinal_pdf.py`, `README.md`, `REPLICATION.md`, `docs/notes/NOTES.md`, `docs/papers/cross-version-india-audit.md`):**
  * Synced hardcoded `*_conf` means (`v16 = 0.8005`, `v15 = 0.7993`, `v14 = 0.7981`, `v13 = 0.7945`, `v12 = 0.7864`, `v11/v11.1 = 0.7917`) to `outputs/wp2_longitudinal/india_coder_level_v9_v16_summary.csv`.
  * Corrected stale `7,529` spread row count to **`5,696` deduplicated data rows** (`v9–v16`, excluding duplicate `v11.1`).
  * Corrected `docs/papers/cross-version-india-audit.md` archive schema wording (`v6` semicolon/decimal-comma and Coder-Level column scope), `2013` baseline release (`v6.1` in WP2 vs. `v6.0` in WP3), `36` unique CSVs, and `33` deduplicated rows in `india_anchor_matrix.csv`.
* **White Paper III builder & cards (`scripts/builders/build_wp3_global_audit_pdf.py`, `scripts/wp3_global_reports/wp3_make_appendix_cards.py`):**
  * Updated Sec. 6 population-weighted EDI from `-0.1091` (`0.4885 → 0.3794`) to **`-0.1107` (`0.4874 → 0.3767`)** matching `outputs/wp3_global_reports_global_reports/copi_sensitivity_summary.json`.
  * Fixed Table 7.1 `β²` Kish $N_{\text{eff}} \le 3$ figures (`v2elembaut`: `54.2% → 53.6%`; `v2elfrfair`: `23.7% → 20.3%`).
  * Clarified on Card 08 that the `3.09×` evaluative alarmism ratio excludes both `autocratiz*` and `backslid*`.
* **Visual Explainers & WP1 Flaw Cards (`scripts/builders/build_vdem_trilogy_explainer.py`, `scripts/builders/build_vdem_trilogy_explainer_full.py`, `scripts/wp1_v16_india/wp1_make_flaw_cards_11_14.py`):**
  * Synced peer EDI & 68% HPD tuples (`Nigeria`, `Mexico`, `Indonesia`, `Hungary`, `Philippines`, `Iraq`, `El Salvador`) to `outputs/wp1_v16_india/india_sensitivity_rerank_diagnostic.csv`.
  * Clarified `-80.5%` cross-formula drop (`v2x_api → v2x_mpi`) vs. `-75.1%` 2010→2025 MPI time-series drop.
  * Corrected the 5-pillar multiplicative math note (`0.58 → 0.59` rounding; `13.2%` product of unrounded means vs. `12.3%` MCMC draw-wise `v2x_mpi`).
  * Fixed `2010` (`-0.059 → -0.060`) and `2015` (`-0.105 → -0.104`) India drift rounding.
  * Fixed Card 11 duplicate inline CSS `left:`, updated all-country 100× EDI drag to `-0.129` (`n = 172`, noting `-0.125` on Fitch `n = 171`), and fixed Card 14 `nr = 3` coder-floor pairing from Papua New Guinea (`#94`, no 2025 election) to **Singapore (`#97`) & Ivory Coast (`#103`)**.
* **`v2elvotbuy` natural-placebo scope (`README.md`, `REPLICATION.md`, `PromptGuide.md`, Card 11):** Scoped the null placebo explicitly to competitive regimes (`EDI >= 0.35`, `n = 107`: `p = 0.152` GDP-only, `p = 0.068` with 6-region FE) while noting global `n = 157` with 6-region FE reaches `r = -0.160`, `p = 0.034`.
* **WP1 Fig 6 Panel A prose (`README.md`, `docs/explainers/figure-explainers.md`):** Reconciled `e_wbgi_rle` (`-0.184` in 2021) and `e_wbgi_cce` (`-0.491` in 2011; `-0.503` in 2012) against `outputs/wp1_v16_india/india_2010_2025_benchmarks.csv`.

#### C. Replication Script Bug Fixes & Portability
* **`scripts/wp3_global_reports/wp3_pdf_report_forensics.py`:** Excluded official V-Dem social handles (`vdeminstitute`, `VDemProject`) from activist URL counts; restricted `corrupted_sd_bug_rows` to DCI/SD table headers with optional leading-dot `.623` support; tightened `table5_reversal_copy_paste_check` to target Table 5 headings.
* **`scripts/wp2_longitudinal/vdem_v5_v16_audit.py`:** Forced `compute_hpd_breaches()` to join Country-Year frames on integer `year_num` so `v6.0→v6.1` and `v6.2→v7.0` transitions are preserved.
* **`scripts/wp2_longitudinal/audit_vdem_cross_version_india.py`:** Deduplicated resolved paths in `discover_sources()`, added automatic `sep=";"` / `decimal=","` detection (`detect_csv_format()`), and removed a leftover local Qwen4 path from the docstring.
* **`scripts/wp1_v16_india/audit_vdem_v16_deep.py`:** Selected the latest row with non-null `*_nr` for election carry-forward variables (`v2elrgstry`, `v2elpaidig`, `v2elpdcamp`).
* **`scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py`:** Added `v2elembcap` alongside `v2elembaut` in Steps 5 and 6 year routing (matching Step 4).
* **`scripts/cross_study/meta_audit_tests_1_to_3.py`, `build_wp1_from_odt.py`, `fix_explainers_and_wp1_v135.py`, `patch_final_two_bugs.py`:** Removed duplicated donor-extraction block and replaced hardcoded personal paths with repo-relative / environment-overridable defaults.

#### D. Runbook, Metadata & Verified "Do Not Change" Guards
* Fixed `REPLICATION.md` Democracy Reports path (`vdem-archive/democracy-reports/`), `docs/papers/wp3-democracy-reports-global-audit.md` (`--pdf-dir ./vdem-archive/democracy-reports`), `README.md` WP1 working-directory note and Test 1/Test 3 footnote alignment, `PromptGuide.md` `get_india_year_row()` guard years (`2013` and `2014`), `docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md` rebuild statuses, and standardized AI attribution to `Google Gemini`.
* **Verified "Do Not Change" guard:** Confirmed the verified `tot = np.array([39, 39, 39, 35, 35, 32, 32, 32, 32, 29, 29, 28, 27, 23, 21, 16])` coder-count series in both Visual Explainer scripts remained completely untouched.

---

### Phase 2 — Final Documentation & Release Polish (`scripts/maintenance/finalize_v136_release.py`)
* **Created `docs/releases/RELEASE_NOTES_v1.3.6.md`** as the canonical release summary for GitHub Release `v1.3.6`.
* **Updated `README.md`:** Added the 7th row (`VDem_India_Trilogy_Visual_Explainer_8pp.pdf`) to the release table, linked `docs/releases/RELEASE_NOTES_v1.3.6.md`, and refreshed the repository tree (removed deleted scripts, fixed tree connectors, and added `images/cross_study/`, `-v1.3.6.html` companions, and all active scripts).
* **Updated `REPLICATION.md`, `CITATION.cff`, and `.gitignore`:** Pointed Step 6 verification to `v1.3.6` / seven PDFs, bumped `date-released` to `2027-01-01`, and added `!outputs/wp3_global_reports/*.csv`, `!outputs/cross_study/*.csv`, and `!outputs/wp2_longitudinal/*.csv` to `.gitignore`.
* **Synchronized companion docs & uniform `v1.3.6` PDF/HTML editions:** Updated `docs/papers/wp3-democracy-reports-global-audit.md`, `docs/explainers/figure-explainers.md`, `images/README.md`, and all six PDF builder scripts (`build_figure_explainers_pdf.py`, `build_wp1_from_odt.py`, `build_wp2_longitudinal_pdf.py`, `build_wp3_global_audit_pdf.py`, `build_vdem_trilogy_explainer.py`, `build_vdem_trilogy_explainer_full.py`) to uniform `v1.3.6` stamps and `ex-autocratiz*/backslid*` terminology; replaced `-v1.3.5.html` with freshly built `-v1.3.6.html` companions; rebuilt and leak-audited all release PDFs; and refreshed `SHA256SUMS.txt` + `releases/RELEASE_SHA256SUMS.txt`.
