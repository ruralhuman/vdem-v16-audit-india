# End-to-End Replication & Verification Guide (White Papers I, II & III)

This runbook provides sequential, copy-paste instructions for developers, methodologists, and peer reviewers to reproduce every CSV table, statistical test, figure, and Appendix A infographic card across the **V-Dem Forensic Methodological Audit Trilogy** (`v1.4.0`).

> **Scope note:** For cross-model LLM benchmarking prompts (comparing Claude, GPT, or open-weight models against the Google Gemini baseline), see [`PromptGuide.md`](./PromptGuide.md). For cryptographic hashes and URLs of every audited V-Dem PDF, see [`docs/notes/SOURCE_DOCUMENTS.md`](./docs/notes/SOURCE_DOCUMENTS.md).

---

## Step 0 — Prerequisites & Environment Setup

* **Software:** Python `3.11+`, Git, `shasum` (macOS/Linux).
* **Disk space:** ~25 GB free if replicating the full `v5–v16` longitudinal archive (36 CSVs ≈ 23.9 GB, including 14.9 GB of `v9–v16` coder-level CSVs). White Paper I alone requires ~2.3 GB (`v16` Country-Year + Coder-Level).
* **Runtime expectations:**
  * White Paper I (`v16`): ~45–90 seconds total.
  * White Paper II (`v5–v16` India longitudinal): ~2–4 minutes (chunked streaming across 14.9 GB).
  * White Paper III (`v5–v16` 179-country global + 10 Democracy Report PDFs): ~4–6 minutes total.

```bash
git clone https://github.com/ruralhuman/vdem-v16-audit-india.git
cd vdem-v16-audit-india

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 1 — Assemble the Local Source Archive (`vdem-archive/`)

Raw V-Dem datasets and PDFs are gitignored under `vdem-archive/`. Download the official V-Dem datasets ([V-Dem Dataset Archive](https://www.v-dem.net/data/the-v-dem-dataset/), DOI `10.23696/vdemds26`) and PDFs listed in [`docs/notes/SOURCE_DOCUMENTS.md`](./docs/notes/SOURCE_DOCUMENTS.md), then organize them in this exact local layout:

```text
vdem-archive/
├── extracted/
│   ├── V-Dem-CY-FullOthers-v16_csv/
│   │   └── V-Dem-CY-Full+Others-v16.csv
│   ├── V-Dem-Coder-Level-v16_csv/
│   │   └── Coder-Level-Dataset-v16.csv
│   └── ... (unpacked v5–v15 Country-Year & v9–v15 Coder-Level CSV folders)
├── documents/
│   └── method-documentation/
│       ├── codebook_v16.pdf
│       ├── countryunit_v16.pdf
│       ├── methodology_v16.pdf
│       ├── Organization_Management_v16.pdf
│       └── structureofaggregation_v16.pdf
└── democracy-reports/
    ├── V-Dem_Democracy_Report_2017_Democracy_at_Dusk.pdf
    ├── V-Dem_Democracy_Report_2018_Democracy_for_All.pdf
    ├── V-Dem_Democracy_Report_2019_Democracy_Facing_Global_Challenges.pdf
    ├── V-Dem_Democracy_Report_2020_Autocratization_Surges_Resistance_Grows.pdf
    ├── V-Dem_Democracy_Report_2021_Autocratization_Turns_Viral.pdf
    ├── V-Dem_Democracy_Report_2022_Autocratization_Changing_Nature.pdf
    ├── V-Dem_Democracy_Report_2023_Defiance_in_the_Face_of_Autocratization.pdf
    ├── V-Dem_Democracy_Report_2024_Democracy_Winning_and_Losing_at_the_Ballot.pdf
    ├── V-Dem_Democracy_Report_2025_25_Years_of_Autocratization_Democracy_Trumped.pdf
    └── V-Dem_Democracy_Report_2026_Unraveling_The_Democratic_Era.pdf
```

### Pre-Flight Verification of Downloaded Source PDFs

Confirm your local PDFs match the exact editions audited in the trilogy:

```bash
python3 - <<'EOF'
import csv, hashlib
from pathlib import Path
with open("docs/notes/source_documents_manifest.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        p = Path(r["relative_archive_path"])
        if not p.exists():
            print(f"MISSING  {p}")
            continue
        ok = hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        print(f"{'OK' if ok else 'MISMATCH':8s} {p}")
EOF
```

---

## Step 2 — Replicate White Paper I (`v16` Single-Vintage India Stress Test)

> **Input path note:** White Paper I scripts read `V-Dem-CY-Full+Others-v16.csv` and `Coder-Level-Dataset-v16.csv` from the current working directory (symlink or copy them into the repo root if stored inside `vdem-archive/extracted/`).

```bash
# Optional symlinks from vdem-archive/extracted/ into repo root (gitignored)
ln -sf vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv ./V-Dem-CY-Full+Others-v16.csv
ln -sf vdem-archive/extracted/V-Dem-Coder-Level-v16_csv/Coder-Level-Dataset-v16.csv ./Coder-Level-Dataset-v16.csv

# Run all 5 White Paper I audit scripts sequentially
python3 scripts/wp1_v16_india/audit_vdem_v16.py
python3 scripts/wp1_v16_india/audit_vdem_v16_deep.py
python3 scripts/wp1_v16_india/audit_vdem_coder_level.py
python3 scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py
python3 scripts/wp1_v16_india/audit_vdem_beta_weights.py
```

### Expected White Paper I Checkpoints

| Script | Key Outputs | Verified Checksum |
| :--- | :--- | :--- |
| `audit_vdem_v16.py` | `india_2010_2025_audit.csv`, `vdem_2025_peers_85_115.csv` | 2025 EDI `0.377 [0.333, 0.422]` (`#106`); 25 overlapping peers (`#92–#119`); LDI `0.260` (`#105`); additive `0.631` vs. multiplicative `0.123`. |
| `audit_vdem_v16_deep.py` | `vdem_2025_population_ols_hc3.csv`, `india_2010_2025_benchmarks.csv`, `india_unconverged_v16_audit.csv`, `vdem_2025_global_low_coder_audit.csv` | Competitive (`EDI >= 0.35`, `n=107`) `v2elpeace` partial `r = -0.496` (`p < 0.0001`) vs. `v2elvotbuy` null (`p = 0.152` GDP-only / `p = 0.068` w/ region FE; all-country `n=157` w/ region FE `p = 0.034`); `23` unconverged v16 variables; `v2juhcind` `nr < 5 = 48.0%`. |
| `audit_vdem_coder_level.py` | `india_coder_level_2012_2025.csv`, `india_coder_turnover_cohort_audit.csv`, `india_coder_loco_polarization_audit.csv` | `824,711` global rows streamed; `39` active India coders (`2012–2025`); LOCO leverage up to `±0.45–0.50` on 5-coder panels. |
| `audit_vdem_coder_cohorts_confidence.py` | `india_coder_profiles_v16.csv`, `india_coder_cohort_bridge_summary.csv`, `india_coder_confidence_audit.csv` | `7/7` active India bridge coders strictly South Asian (`0` OECD/Western/East Asian/LatAm links). |
| `audit_vdem_beta_weights.py` | `india_coder_beta_weights_summary.csv`, `india_coder_beta_dossiers_focus5.csv` | `v2juhcind` Kish `N_eff = 2.83` (top 2 coders = `80.2%` weight); India-only mean `*_beta` > bridge mean on `14/20` indicators. |

---

## Step 3 — Replicate White Paper II (`v5–v16` Longitudinal India Audit)

```bash
# Layer A & C: 36-CSV archive inventory, retroactive drift, anchor matrix & sub-component decomposition
python3 scripts/wp2_longitudinal/audit_vdem_cross_version_india.py \
  --archive-dir ./vdem-archive/extracted \
  --v16-csv ./vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv \
  --out-dir ./outputs/wp2_longitudinal

# Layer B: Chunked v9–v16 India coder-level panel, *_conf & spread (1789–2025)
python3 scripts/wp2_longitudinal/audit_vdem_coder_level_v9_v16.py \
  --extracted-dir ./vdem-archive/extracted \
  --out-dir ./outputs

# Independent recursive manifest, HPD scoping & v11/v11.1 SHA-256 deduplication check
python3 scripts/wp2_longitudinal/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/wp2_longitudinal/reconcile_audit_nuances.py --outputs-dir ./outputs --readme ./README.md
```

### Expected White Paper II Checkpoints

* **Archive Inventory:** `36` official CSVs (`~23.9 GB`); `Coder-Level-Dataset-v11.1.csv` shares an identical SHA-256 digest with `v11.csv` (`is_duplicate=True`); `V-Dem-DS-CY+Others-v6.csv` uses `sep=";"` and European decimal commas (`decimal=","`).
* **Retroactive Drift (`2000–2024`):** `25/25` overlapping calendar years revised downward (`v16 − earliest`), mean `-0.0453`, deepest trough `-0.1244` on fixed year `2016` (vs. `v7.0`).
* **Anchor-Year HPD Transitions:** Canonical `india_anchor_matrix.csv` (`33` deduplicated rows) and `0/1,402` breaches on `v2x_polyarchy` (`>= v11.0`; `468/26,223` = `1.78%` across all indicators `v5–v16`).
* **Coder-Level Longitudinal Panel (`v9–v16`):** `india_coder_level_indicator_spread.csv` contains `5,696` data rows (`1789–2025`, 8 deduplicated releases excluding `v11.1`); v13 coder surge reaches `47` active India coders.

---

## Step 4 — Replicate White Paper III (179-Country Global & 10-Year Democracy Reports Audit)

All White Paper III scripts resolve paths relative to the repository root and write outputs under `outputs/wp3_global_reports/`.

```bash
# 4A. Global Country-Year Audits (all 179 polities, v5–v16)
python3 scripts/wp3_global_reports/wp3_global_retroactive_drift.py
python3 scripts/wp3_global_reports/wp3_row_vintage_flips.py
python3 scripts/wp3_global_reports/wp3_copi_sensitivity_matrix.py

# 4B. Global Coder-Level Forensics (v16 all 824,711 rows + v9–v16 10-polity panel, ~2–4 min)
python3 scripts/wp3_global_reports/wp3_global_coder_forensics.py
python3 scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py

# 4C. Ten-Year Democracy Report PDF-vs.-CSV Forensics & Upstream CSV Popoviciu SD Audit
#     (automatically reads vdem-archive/democracy-reports/ by default; override with --pdf-dir)
python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py
python3 scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py
```

### Expected White Paper III Checkpoints

| Script | Primary Outputs (`outputs/wp3_global_reports/`) | Verified Checksum |
| :--- | :--- | :--- |
| `wp3_global_retroactive_drift.py` | `global_retroactive_drift_by_country.csv`, `*_by_region.csv`, `*_by_year.csv`, `global_hpd_step_breaches_v10_v16.csv` | `3,349/4,457` CYs negative (`75.14%`, $p = 8.24 \times 10^{-247}$); fixed `v16 − v10`: `2,432/3,562` (`68.28%`, $p = 2.39 \times 10^{-105}$); West `50.0%` (`-0.00065`) vs. Africa `88.2%`, MENA `85.7%`, Top-15 pop `93.3%`; global HPD breaches `58/2,148` (`2.70%`). |
| `wp3_row_vintage_flips.py` | `global_row_flip_events.csv`, `global_row_majority_history.csv`, `india_row_vintage_matrix.csv` | `354/4,278` CYs (`8.27%`) flipped tier across `82/179` nations (`45.8%`); `187` binary flips across `49` nations (`27.4%`; `117` down / `70` up); 2019 `92–87` autocracy majority erased to `86–93` in `v15/v16`; India first post-2013 EA year: `None` (`v8–v10`) → `2019` (`v11–v12`) → `2017` (`v13–v16`). |
| `wp3_copi_sensitivity_matrix.py` | `copi_pop_weighted_trends.csv`, `copi_hpd_68_vs_95_audit.csv`, `copi_row_anomalies_2025.csv` | Global democratic pop drop `2012→2025`: `-25.74 pp` all vs. `-9.51 pp` ex-India (**India = `63.1%`**); `LDI > 0.50` `-1.5%` (`66→65`) vs. RoW LD `-29.5%` (`44→31`); Exact 95% diff cuts 10-yr LDI declines `-32.7%` (`52→35`, `74.3%` unchanged; 1-yr = `2`), while non-overlapping 95% CIs cut `-53.8%` (`52→24`, `82.7%` unchanged; 1-yr = `0/179`); `elecreg=1` Clean Elections `2015→2025` = **`+0.0044`**. |
| `wp3_global_coder_forensics.py` | `global_v16_bridge_isolation_by_country.csv`, `global_v16_kish_neff_by_indicator.csv`, `g20_top15_v16_coder_spotlight.csv` | `v2juhcind` Kish `N_eff < 5 = 92.2%` (`30.2% ≤ 3`, med `3.54`, incl. Sweden `2.85`, Australia `2.86`); `v2mecenefm` `86.6% < 5` (`17` silent breaches); Local > Bridge `*_beta` = `60.3%` on courts; `58/179` (`32.4%`) have `0` cross-regional active bridges (incl. India `0/21`, Canada `0/7`, S. Korea `0/14`). |
| `wp3_global_coder_forensics_part3.py` | `focal10_v9_v16_conf_polarization.csv`, `focal10_v9_vs_v16_conf_sd_delta.csv` | India 2025 SD `1.1085` (`+0.1048` vs. `v9`) = **`10.86×`** Sweden (`0.1021`) & **`4.88×`** Germany (`0.2271`) at identical `~0.89` confidence; USA `0.9570`; Mexico `0.9121`. |
| `wp3_pdf_report_forensics.py` | `dr_2017_2026_rhetoric_and_structure.csv`, `dr_2017_2026_defect_matrix.csv`, `dr_2017_2026_forensic_quotes.json` | 10 PDFs = `620` pages, `295,396` body words (`5.89×` headline / `3.09×` evaluative-only; ratio `2.25× → 10.04×`); standalone `v1.4.0` `scripts/dr_forensics/` pipeline = `372,110` tokens / `303,083` alpha words (`6.11×` / `1.78×`, `43` rules / `71` hits); 4-stage disclaimer split; Methodology deleted in DR 2026; `0.005%` 100× decimal bug (`pp. 19, 28`). |
| `wp3_audit_dci_sd_bug_csv.py` | `global_v2xdl_delib_sd_bug_v8_v16.csv` | Official `v9–v14` CSVs shipped `v2xdl_delib_sd` = `0.596–0.666` (`> 0.50` Popoviciu bound) for **`179/179` countries (`1,074` terminal-year cells; `113,523 / 113,523` all-year cells = `100.0%`)**; silently fixed in `v15–v16` (`0.103–0.104`, `0/179`). |

---

### Optional Cross-Study Synthesis (Tests 1–3, `v1.4.0`)

```bash
python3 scripts/cross_study/meta_audit_tests_1_to_3.py --workspace .. --out-dir outputs/cross_study
```

---

## Step 5 — Regenerate Publication Figures & Appendix A Cards

```bash
# White Paper I reproducible figures & Cards #11–#14
python3 scripts/wp1_v16_india/wp1_make_figures.py
python3 scripts/wp1_v16_india/wp1_make_flaw_cards_11_14.py

# White Paper II figures (300 DPI)
python3 scripts/wp2_longitudinal/make_audit_figures.py --repo-dir .

# White Paper III figures (6 charts, 300 DPI) & Appendix A infographic plates (8 cards)
python3 scripts/wp3_global_reports/wp3_make_figures.py
python3 scripts/wp3_global_reports/wp3_make_appendix_cards.py
```

---

## Step 6 — Cryptographic Checksum Verification

Verify all tracked CSVs, JSONs, figures, cards, documentation, and scripts against the repository manifest:

```bash
shasum -a 256 -c SHA256SUMS.txt
```

If you downloaded the compiled PDF bundle from [GitHub Release `v1.4.0`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.4.0) into `./releases/`, verify all release deliverables with:

```bash
cd releases && shasum -a 256 -c RELEASE_SHA256SUMS.txt
```

---

## Known Edge Cases & Troubleshooting

1. **Legacy `v6` CSV formatting:** `V-Dem-DS-CY+Others-v6.csv` uses semicolon separators (`;`) AND European decimal commas (e.g., `0,39429`). `wp3_global_retroactive_drift.py` auto-detects both (`sep=";"`, `decimal=","`).
2. **Legacy `v9` Coder-Level schema:** `Coder-Level-Dataset-v9.csv` omits `country_id` and identifies countries via `country_text_id`. `wp3_global_coder_forensics_part3.py` normalizes across `country_id`, `country_text_id`, and `country_name` (including `Turkey` → `Türkiye`).
3. **`v11` vs. `v11.1` Coder-Level duplicate:** Both releases share identical SHA-256 digests and are automatically deduplicated in `wp3_global_coder_forensics*.py` and `reconcile_audit_nuances.py`.
4. **WeasyPrint system libraries (for `wp3_make_appendix_cards.py` only):** On macOS with Homebrew, install Cairo/Pango if WeasyPrint raises a missing shared library error (`brew install pango cairo gdk-pixbuf libffi`). All pure data-audit and Matplotlib scripts run without WeasyPrint.
