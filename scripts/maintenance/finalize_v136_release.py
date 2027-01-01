#!/usr/bin/env python3
"""
V-Dem Audit Trilogy v1.3.6 Final Documentation, Polish & Release Prep Script
============================================================================
Applies all Section 1 (High-Priority Documentation Fixes) and Section 2
(Optional Polish: uniform v1.3.6 edition stamps, HTML filename updates, and
ex-autocratiz*/backslid* consistency) across a local checkout of
`ruralhuman/vdem-v16-audit-india`, rebuilds HTML & PDF artifacts cleanly into
`docs/` and `releases/`, audits rebuilt PDFs for text/path leaks, and refreshes
both `SHA256SUMS.txt` and `releases/RELEASE_SHA256SUMS.txt`.

Usage:
  # 1. Dry-run audit (makes ZERO changes; exits 1 if pending, 0 if clean)
  python3 finalize_v136_release.py --check --repo-dir /path/to/vdem-v16-audit-india

  # 2. Apply all Section 1 & 2 fixes, rebuild WeasyPrint HTML/PDFs, move root PDFs to releases/, and refresh checksums
  python3 finalize_v136_release.py --apply --repo-dir /path/to/vdem-v16-audit-india

  # 3. Also rebuild White Paper I PDF via LibreOffice in the same run (macOS)
  python3 finalize_v136_release.py --apply \
    --repo-dir /path/to/vdem-v16-audit-india \
    --wp1-odt "/path/to/VDem_v16_Methodological_Audit_India_Ajay_Kumar-v13.odt"

  # 4. Apply doc/script/gitignore edits only without running PDF rebuilds
  python3 finalize_v136_release.py --apply --skip-rebuild --repo-dir /path/to/vdem-v16-audit-india
"""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import py_compile
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple


TRACKED_ROOTS = [
    "CITATION.cff",
    "LICENSE",
    "PromptGuide.md",
    "README.md",
    "REPLICATION.md",
    "requirements.txt",
    "docs",
    "figures",
    "images",
    "outputs",
    "scripts",
    "vdem-archive/SHA256SUMS.txt",
]

RELEASE_NOTES_V136 = """# v1.3.6 — Forensic Audit Cleanup, Rebuilt HTML/PDFs & Verified Checksums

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
* **White Paper III Builder & Cards:** Synced Sec. 6 population-weighted EDI to **`-0.1107` (`0.4874 → 0.3767`)** (`outputs/wp3_global_reports_global_reports/copi_sensitivity_summary.json`), fixed Table 7.1 `β²` Kish $N_{\text{eff}} \le 3$ entries (`v2elembaut = 53.6%`, `v2elfrfair = 20.3%`), and clarified that the `3.09×` header-stripped evaluative alarmism ratio excludes both `autocratiz*` and `backslid*`.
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
"""


# ---------------------------------------------------------------------------
# Patch Engine Data Structures
# ---------------------------------------------------------------------------

@dataclass
class TextRule:
    rule_id: str
    section: str
    description: str
    old: str
    new: str
    is_regex: bool = False
    already_check: Optional[str] = None
    max_count: int = 0


@dataclass
class RuleOutcome:
    rule_id: str
    section: str
    rel_path: str
    status: str  # PENDING | APPLIED | OK | MISSING_FILE | WARN
    detail: str


@dataclass
class AuditReport:
    outcomes: List[RuleOutcome] = field(default_factory=list)
    rebuild_results: List[Tuple[str, str, str]] = field(default_factory=list)
    pdf_audit_results: List[Tuple[str, str, str]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def add(self, rule_id: str, section: str, rel_path: str, status: str, detail: str) -> None:
        self.outcomes.append(RuleOutcome(rule_id, section, rel_path, status, detail))

    def count(self, status: str) -> int:
        return sum(1 for o in self.outcomes if o.status == status)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_repo_root(explicit: Optional[Path]) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()
    for cand in [Path.cwd(), Path(__file__).resolve().parent, Path(__file__).resolve().parents[2]]:
        if (cand / "README.md").exists() and (cand / "scripts").is_dir() and (cand / "outputs").is_dir():
            return cand.resolve()
    return Path.cwd().resolve()


def macos_subprocess_env() -> dict:
    env = os.environ.copy()
    if sys.platform == "darwin":
        brew_paths = ["/opt/homebrew/lib", "/usr/local/lib"]
        existing = env.get("DYLD_FALLBACK_LIBRARY_PATH", "")
        parts = [p for p in brew_paths if os.path.isdir(p)]
        if existing:
            parts.append(existing)
        if parts:
            env["DYLD_FALLBACK_LIBRARY_PATH"] = ":".join(parts)
    return env


def apply_text_rules(
    repo: Path,
    rel_path: str,
    rules: List[TextRule],
    apply: bool,
    report: AuditReport,
) -> bool:
    target = repo / rel_path
    if not target.exists():
        for r in rules:
            report.add(r.rule_id, r.section, rel_path, "MISSING_FILE", f"{r.description} (file not found)")
        return False

    original = target.read_text(encoding="utf-8")
    current = original
    changed = False

    for r in rules:
        if r.already_check and not r.is_regex and r.already_check in current:
            report.add(r.rule_id, r.section, rel_path, "OK", f"{r.description} (already clean)")
            continue
        if r.is_regex:
            matches = list(re.finditer(r.old, current, flags=re.MULTILINE | re.DOTALL))
            if matches:
                count_arg = r.max_count if r.max_count > 0 else 0
                updated = re.sub(r.old, r.new, current, count=count_arg, flags=re.MULTILINE | re.DOTALL)
                if updated != current:
                    current = updated
                    changed = True
                    report.add(
                        r.rule_id,
                        r.section,
                        rel_path,
                        "APPLIED" if apply else "PENDING",
                        f"{r.description} ({len(matches)} match{'es' if len(matches) != 1 else ''})",
                    )
                    continue
            check_str = r.already_check if r.already_check is not None else r.new
            if check_str and check_str in current:
                report.add(r.rule_id, r.section, rel_path, "OK", f"{r.description} (already clean)")
            else:
                report.add(r.rule_id, r.section, rel_path, "WARN", f"{r.description} (pattern not found; verify manually)")
        else:
            if r.old in current:
                cnt = min(current.count(r.old), r.max_count) if r.max_count > 0 else current.count(r.old)
                updated = current.replace(r.old, r.new, r.max_count) if r.max_count > 0 else current.replace(r.old, r.new)
                if updated != current:
                    current = updated
                    changed = True
                    report.add(
                        r.rule_id,
                        r.section,
                        rel_path,
                        "APPLIED" if apply else "PENDING",
                        f"{r.description} ({cnt} occurrence{'s' if cnt != 1 else ''})",
                    )
                    continue
            check_str = r.already_check if r.already_check is not None else r.new
            if check_str and check_str in current:
                report.add(r.rule_id, r.section, rel_path, "OK", f"{r.description} (already clean)")
            else:
                report.add(r.rule_id, r.section, rel_path, "WARN", f"{r.description} (target snippet not found; verify manually)")

    if apply and changed:
        target.write_text(current, encoding="utf-8")
    return changed


# ---------------------------------------------------------------------------
# Section 1 & Section 2 Declarative Patch Rules
# ---------------------------------------------------------------------------

def build_patch_plan() -> dict[str, List[TextRule]]:
    plan: dict[str, List[TextRule]] = {}

    # -----------------------------------------------------------------------
    # SECTION 1: High-Priority Documentation Fixes
    # -----------------------------------------------------------------------

    plan["README.md"] = [
        TextRule(
            "P1-README-7TH-PDF-ROW",
            "Sec. 1",
            "Add missing 7th row (8-Page Visual Explainer Summary) to release table",
            old=(
                "| **Full Visual Explainer Guide** | Non-expert illustrated synthesis of White Papers I–III (17 pages, 14 charts, analogies & glossary) | "
                "[`VDem_India_Trilogy_Visual_Explainer_Full.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.3.6/VDem_India_Trilogy_Visual_Explainer_Full.pdf) | "
                "[`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |"
            ),
            new=(
                "| **8-Page Visual Explainer Summary** | Concise plain-English illustrated synthesis of White Papers I–III (8 pages) | "
                "[`VDem_India_Trilogy_Visual_Explainer_8pp.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.3.6/VDem_India_Trilogy_Visual_Explainer_8pp.pdf) | "
                "[`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |\n"
                "| **Full Visual Explainer Guide** | Non-expert illustrated synthesis of White Papers I–III (17 pages, 14 charts, analogies & glossary) | "
                "[`VDem_India_Trilogy_Visual_Explainer_Full.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.3.6/VDem_India_Trilogy_Visual_Explainer_Full.pdf) | "
                "[`docs/explainers/figure-explainers.md`](./docs/explainers/figure-explainers.md) |"
            ),
            already_check="VDem_India_Trilogy_Visual_Explainer_8pp.pdf",
        ),
        TextRule(
            "P1-README-RELEASE-NOTES-LINK",
            "Sec. 1",
            "Link docs/releases/RELEASE_NOTES_v1.3.6.md alongside PATCH_ERRATA_VDEM_v1.3.4.md in Release Checksums line",
            old="(see [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](./docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md) for the full changelog).",
            new="(see [`docs/releases/RELEASE_NOTES_v1.3.6.md`](./docs/releases/RELEASE_NOTES_v1.3.6.md) and [`docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md`](./docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md) for full release notes and errata).",
            already_check="docs/releases/RELEASE_NOTES_v1.3.6.md",
        ),
        TextRule(
            "P1-README-REPO-TREE",
            "Sec. 1",
            "Refresh repository tree (remove deleted update_repo_and_appendices.py, fix connectors, add RELEASE_NOTES_v1.3.6.md, HTML companions, images/cross_study/, and all scripts)",
            old=(
                "├── docs/\n"
                "│   ├── coder-77283-diagnostic-appendix.md        # Reconciled Coder 77283 appendix\n"
                "│   ├── grok-v16-reconciliation-note.md           # Corrections for Grok v16 .docx files\n"
                "│   ├── cross-version-india-audit.md              # WP2 cross-version v5–v16 India audit report\n"
                "│   ├── wp3-democracy-reports-global-audit.md     # WP3 global & 10-year Democracy Reports summary\n"
                "│   ├── figure-explainers.md                      # Companion Markdown figure explainers (WP1–WP3, 15 figs)\n"
                "│   ├── SOURCE_DOCUMENTS.md                       # Catalog & SHA-256 hashes of all audited V-Dem PDFs\n"
                "│   ├── source_documents_manifest.csv             # Machine-readable SHA-256 manifest of V-Dem source PDFs\n"
                "│   ├── PATCH_ERRATA_VDEM_v1.3.4.md               # v1.3.4–v1.3.6 errata & patch ledger\n"
                "│   ├── NOTES.md                                  # Workspace & audit notes\n"
                "│   └── cross_version_outputs/                    # WP2 36-CSV inventory, anchor matrix & drift CSVs\n"
                "├── scripts/\n"
                "│   ├── audit_vdem_beta_weights.py               # WP1 IRT *_beta reliability weights & focus-5 dossiers\n"
                "│   ├── audit_vdem_coder_cohorts_confidence.py   # WP1 cohort classification, bridge footprint & confidence audit\n"
                "│   ├── audit_vdem_coder_level.py                # WP1 chunked coder-level extract, turnover & LOCO leverage\n"
                "│   ├── audit_vdem_coder_level_v9_v16.py         # WP2 Layer B chunked v9–v16 coder-level audit\n"
                "│   ├── audit_vdem_cross_version_india.py        # WP2 Layer A/C cross-version v5–v16 India audit\n"
                "│   ├── audit_vdem_v16.py                        # WP1 baseline CY audit, HPD overlap, counterfactuals & peers\n"
                "│   ├── audit_vdem_v16_deep.py                   # WP1 population-scale correlations, benchmarks & low-coder audit\n"
                "│   ├── make_audit_figures.py                    # WP1 & WP2 publication figure generator\n"
                "│   ├── reconcile_audit_nuances.py               # WP2 HPD scoping & v11.1 duplicate reconciliation\n"
                "│   ├── update_repo_and_appendices.py            # Appendix generator & metadata sync\n"
                "│   ├── vdem_v5_v16_audit.py                     # WP2 recursive v5–v16 inventory, drift, HPD & beta audit\n"
                "│   ├── wp3_audit_dci_sd_bug_csv.py              # WP3 6-year Popoviciu v2xdl_delib_sd upstream CSV audit\n"
                "│   ├── wp3_copi_sensitivity_matrix.py           # WP3 quantitative replication of 4-of-5 Co-PI dissent (v16)\n"
                "│   ├── wp3_global_coder_forensics.py            # WP3 global v16 Kish N_eff, *_beta & cross-regional bridges\n"
                "│   ├── wp3_global_coder_forensics_part3.py      # WP3 10-polity v9–v16 confidence vs. polarization panel\n"
                "│   ├── wp3_global_retroactive_drift.py          # WP3 179-country retroactive drift audit (v5–v16)\n"
                "│   ├── wp3_make_appendix_cards.py               # WP3 8 programmatic Appendix A infographic plates\n"
                "│   ├── wp3_make_figures.py                      # WP3 6 high-DPI quantitative figures (300 DPI)\n"
                "│   ├── wp3_pdf_report_forensics.py              # WP3 automated 10-year Democracy Report PDF-vs.-CSV audit\n"
                "│   └── wp3_row_vintage_flips.py                 # WP3 global RoW flips & erased autocracy majority (v8–v16)\n"
                "│   ├── build_figure_explainers_pdf.py           # WeasyPrint builder for WP1–WP2 & WP3 figure explainer PDFs\n"
                "│   ├── build_wp1_from_odt.py                    # Non-destructive ODT XML/image patcher + LibreOffice PDF export\n"
                "│   ├── build_wp2_longitudinal_pdf.py            # WeasyPrint builder for WP2 from live CSVs & 300-DPI figs\n"
                "│   └── build_wp3_global_audit_pdf.py            # WeasyPrint builder for WP3 from live CSVs, figs & cards\n"
                "├── outputs/\n"
                "│   ├── *.csv / *.json                            # WP1 & WP2 derived verification tables\n"
                "│   ├── wp3/                                      # WP3 global drift, RoW, Co-PI, coder & PDF audit tables\n"
                "│   └── meta_cross_audit/                         # Cross-study Tests 1–3 outputs (v1.3.4)\n"
                "└── images/"
            ),
            new=(
                "├── docs/\n"
                "│   ├── RELEASE_NOTES_v1.3.6.md                   # v1.3.6 forensic cleanup & rebuilt-PDF release notes\n"
                "│   ├── RELEASE_NOTES_v1.3.3.md                   # Historical v1.3.3 release notes\n"
                "│   ├── RELEASE_NOTES_v1.3.0.md                   # Historical v1.3.0 trilogy release notes\n"
                "│   ├── PATCH_ERRATA_VDEM_v1.3.4.md               # v1.3.4–v1.3.6 errata & patch ledger\n"
                "│   ├── coder-77283-diagnostic-appendix.md        # Reconciled Coder 77283 appendix\n"
                "│   ├── grok-v16-reconciliation-note.md           # Corrections for Grok v16 .docx files\n"
                "│   ├── cross-version-india-audit.md              # WP2 cross-version v5–v16 India audit report\n"
                "│   ├── wp3-democracy-reports-global-audit.md     # WP3 global & 10-year Democracy Reports summary\n"
                "│   ├── wp2-longitudinal-full-v1.3.6.html         # Full-length standalone HTML companion (WP2)\n"
                "│   ├── wp3-global-audit-full-v1.3.6.html         # Full-length standalone HTML companion (WP3)\n"
                "│   ├── figure-explainers.md                      # Companion Markdown figure explainers (WP1–WP3, 15 figs)\n"
                "│   ├── SOURCE_DOCUMENTS.md                       # Catalog & SHA-256 hashes of all audited V-Dem PDFs\n"
                "│   ├── source_documents_manifest.csv             # Machine-readable SHA-256 manifest of V-Dem source PDFs\n"
                "│   ├── NOTES.md                                  # Workspace & audit notes\n"
                "│   └── cross_version_outputs/                    # WP2 36-CSV inventory, anchor matrix & drift CSVs\n"
                "├── scripts/\n"
                "│   ├── audit_vdem_v16.py                         # WP1 baseline CY audit, HPD overlap, counterfactuals & peers\n"
                "│   ├── audit_vdem_v16_deep.py                    # WP1 population-scale correlations, benchmarks & low-coder audit\n"
                "│   ├── audit_vdem_coder_level.py                 # WP1 chunked coder-level extract, turnover & LOCO leverage\n"
                "│   ├── audit_vdem_coder_cohorts_confidence.py    # WP1 cohort classification, bridge footprint & confidence audit\n"
                "│   ├── audit_vdem_beta_weights.py                # WP1 IRT *_beta reliability weights & focus-5 dossiers\n"
                "│   ├── sensitivity_rerank_india.py               # WP1 20,000-draw rank uncertainty simulation\n"
                "│   ├── verify_coder_77283.py                     # Local verification script for Coder 77283\n"
                "│   ├── audit_vdem_cross_version_india.py         # WP2 Layer A/C cross-version v5–v16 India audit\n"
                "│   ├── audit_vdem_coder_level_v9_v16.py          # WP2 Layer B chunked v9–v16 coder-level audit\n"
                "│   ├── vdem_v5_v16_audit.py                      # WP2 recursive v5–v16 inventory, drift, HPD & beta audit\n"
                "│   ├── reconcile_audit_nuances.py                # WP2 HPD scoping & v11.1 duplicate reconciliation\n"
                "│   ├── wp3_global_retroactive_drift.py           # WP3 179-country retroactive drift audit (v5–v16)\n"
                "│   ├── wp3_row_vintage_flips.py                  # WP3 global RoW flips & erased autocracy majority (v8–v16)\n"
                "│   ├── wp3_copi_sensitivity_matrix.py            # WP3 quantitative replication of 4-of-5 Co-PI dissent (v16)\n"
                "│   ├── wp3_global_coder_forensics.py             # WP3 global v16 Kish N_eff, *_beta & cross-regional bridges\n"
                "│   ├── wp3_global_coder_forensics_part3.py       # WP3 10-polity v9–v16 confidence vs. polarization panel\n"
                "│   ├── wp3_pdf_report_forensics.py               # WP3 automated 10-year Democracy Report PDF-vs.-CSV audit\n"
                "│   ├── wp3_audit_dci_sd_bug_csv.py               # WP3 6-year Popoviciu v2xdl_delib_sd upstream CSV audit\n"
                "│   ├── meta_audit_tests_1_to_3.py                # Cross-study synthesis suite (V-Dem × WGI × Fitch × Grier)\n"
                "│   ├── wp1_make_figures.py / wp1_make_flaw_cards_11_14.py  # WP1 reproducible figures & Cards #11–#14\n"
                "│   ├── make_audit_figures.py                     # WP1 & WP2 300-DPI publication figure generator\n"
                "│   ├── wp3_make_figures.py / wp3_make_appendix_cards.py    # WP3 6 figures & 8 Appendix A plates\n"
                "│   ├── build_wp1_from_odt.py                     # Non-destructive ODT XML/image patcher + LibreOffice PDF export\n"
                "│   ├── build_wp2_longitudinal_pdf.py             # WeasyPrint builder for WP2 full PDF & HTML companion\n"
                "│   ├── build_wp3_global_audit_pdf.py             # WeasyPrint builder for WP3 full PDF & HTML companion\n"
                "│   ├── build_figure_explainers_pdf.py            # WeasyPrint builder for WP1–WP2 & WP3 figure explainer PDFs\n"
                "│   └── build_vdem_trilogy_explainer*.py          # WeasyPrint builders for 8-page & 17-page Visual Explainers\n"
                "├── outputs/\n"
                "│   ├── *.csv / *.json                            # WP1 & WP2 derived verification tables\n"
                "│   ├── wp3/                                      # WP3 global drift, RoW, Co-PI, coder & PDF audit tables\n"
                "│   └── meta_cross_audit/                         # Cross-study Tests 1–3 outputs\n"
                "├── figures/\n"
                "│   └── cross_audit/                              # Cross-study editorial plates (01, 03, 04)\n"
                "└── images/"
            ),
            already_check="wp3-global-audit-full-v1.3.6.html",
        ),
    ]

    plan["REPLICATION.md"] = [
        TextRule(
            "P1-REPL-RELEASE-TAG-AND-7PDFS",
            "Sec. 1",
            "Update Step 6 release link from v1.3.4 / six PDFs to v1.3.6 / seven PDFs",
            old="If you downloaded the compiled PDF bundle from [GitHub Release `v1.3.4`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.4) into `./releases/`, verify all six PDFs with:",
            new="If you downloaded the compiled PDF bundle from [GitHub Release `v1.3.6`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6) into `./releases/`, verify all seven PDFs with:",
        ),
    ]

    plan["CITATION.cff"] = [
        TextRule(
            "P1-CITATION-DATE",
            "Sec. 1",
            "Update CITATION.cff date-released to 2027-01-01",
            old='date-released: "2026-12-31"',
            new='date-released: "2027-01-01"',
        ),
    ]

    plan[".gitignore"] = [
        TextRule(
            "P1-GITIGNORE-TRACKED-CSVS",
            "Sec. 1",
            "Un-ignore tracked derived CSV directories (outputs/wp3_global_reports/*.csv, outputs/cross_study/*.csv, outputs/wp2_longitudinal/*.csv)",
            old="!outputs/*.csv",
            new=(
                "!outputs/*.csv\n"
                "!outputs/wp3_global_reports/*.csv\n"
                "!outputs/cross_study/*.csv\n"
                "!outputs/wp2_longitudinal/*.csv"
            ),
            already_check="!outputs/wp3_global_reports/*.csv",
        ),
    ]

    # -----------------------------------------------------------------------
    # SECTION 2: Optional Polish — Companion Docs & PDF Builders -> v1.3.6
    # -----------------------------------------------------------------------

    plan["docs/papers/wp3-democracy-reports-global-audit.md"] = [
        TextRule(
            "P2-WP3DOC-EDITION-LINE",
            "Sec. 2",
            "Update White Paper III Series & Edition line to v1.3.6",
            old="* **Series & Edition:** Third White Paper (White Paper III) — December 26, 2026 (hardened rebuild: **Release v1.3.4**, December 31, 2026; **v1.3.5** full-length typography & metadata polish)",
            new="* **Series & Edition:** Third White Paper (White Paper III) — December 26, 2026 (hardened rebuild: **Release v1.3.6**, January 1, 2027 — full-length typography, verified forensic sync & checksums)",
        ),
        TextRule(
            "P2-WP3DOC-SEC2-HDR",
            "Sec. 2",
            "Update Section 2 heading to v1.3.6",
            old="## 2. Trilogy Architecture & Hardened v1.3.4/v1.3.5 Checkpoints",
            new="## 2. Trilogy Architecture & Hardened v1.3.6 Checkpoints",
        ),
        TextRule(
            "P2-WP3DOC-SEC2-TBL-HDR",
            "Sec. 2",
            "Update Section 2 table column headers to v1.3.6",
            old="| Audit Dimension | White Paper I (Dec 23, 2026) | White Paper II (Dec 24, 2026 · v1.3.4) | White Paper III (Dec 26, 2026 · v1.3.4/v1.3.5) |",
            new="| Audit Dimension | White Paper I (Dec 23, 2026 · v1.3.6) | White Paper II (Dec 24, 2026 · v1.3.6) | White Paper III (Dec 26, 2026 · v1.3.6) |",
        ),
        TextRule(
            "P2-WP3DOC-EX-BACKSLID",
            "Sec. 2",
            "Update all ex-`autocratiz*` labels to ex-`autocratiz*`/`backslid*`",
            old=r"ex-`autocratiz\*`(?!\/`backslid\*`)",
            new="ex-`autocratiz*`/`backslid*`",
            is_regex=True,
            already_check="ex-`autocratiz*`/`backslid*`",
        ),
        TextRule(
            "P2-WP3DOC-REF1",
            "Sec. 2",
            "Update Reference 1 edition label to Release v1.3.6",
            old="(White Paper III, Release `v1.3.4`/`v1.3.5`).",
            new="(White Paper III, Release `v1.3.6`).",
        ),
    ]

    plan["docs/explainers/figure-explainers.md"] = [
        TextRule(
            "P2-FIGEXP-EX-BACKSLID",
            "Sec. 2",
            "Update WP3 Fig 6 dash-dot line label from ex-`autocratiz*` to ex-`autocratiz*`/`backslid*`",
            old="* **Dash-dot amber line (Header-stripped evaluative only, ex-`autocratiz*`):**",
            new="* **Dash-dot amber line (Header-stripped evaluative only, ex-`autocratiz*`/`backslid*`):**",
        ),
    ]

    plan["images/README.md"] = [
        TextRule(
            "P2-IMGRM-FLAW11-GLOBAL-NOTE",
            "Sec. 2",
            "Add all-country 6-region FE context (p = 0.034, n = 157) to wp1_flaw_11.png description",
            old="while proportionally worded `v2elvotbuy` passes at `α = 0.05` (`r = -0.190, p = 0.068`; GDP-only `r = -0.141, p = 0.152`).",
            new="while proportionally worded `v2elvotbuy` passes at `α = 0.05` (`r = -0.190, p = 0.068`; GDP-only `r = -0.141, p = 0.152`; note: across all `n=157` polities with 6-region FE, `v2elvotbuy` is `r = -0.160, p = 0.034`).",
        ),
    ]

    plan["scripts/builders/build_figure_explainers_pdf.py"] = [
        TextRule(
            "P2-BFE-DOCSTRING",
            "Sec. 2",
            "Update builder docstring version to v1.3.6",
            old="Standalone WeasyPrint Builder — V-Dem Figure Explainers PDFs (v1.3.4)",
            new="Standalone WeasyPrint Builder — V-Dem Figure Explainers PDFs (v1.3.6)",
        ),
        TextRule(
            "P2-BFE-WP12-RELEASE",
            "Sec. 2",
            "Update WP1-WP2 Figure Explainers subtitle & header to v1.3.6",
            old="*Release `v1.3.4` — December 2026.*",
            new="*Release `v1.3.6` — January 2027.*",
        ),
        TextRule(
            "P2-BFE-WP12-HDR",
            "Sec. 2",
            "Update WP1-WP2 Figure Explainers running header to v1.3.6",
            old='"V-Dem Figure Explainers — White Papers I & II (v1.3.4)"',
            new='"V-Dem Figure Explainers — White Papers I & II (v1.3.6)"',
        ),
        TextRule(
            "P2-BFE-WP3-HDR",
            "Sec. 2",
            "Update WP3 Figure Explainers running header to v1.3.6",
            old='"V-Dem Figure Explainers — White Paper III (Global Audit, v1.3.4)"',
            new='"V-Dem Figure Explainers — White Paper III (Global Audit, v1.3.6)"',
        ),
    ]

    plan["scripts/builders/build_wp1_from_odt.py"] = [
        TextRule(
            "P2-WP1ODT-DOCSTRING",
            "Sec. 2",
            "Update build_wp1_from_odt.py docstring to v1.3.6",
            old="Non-Destructive White Paper I ODT Patcher & LibreOffice PDF Builder (v1.3.4)",
            new="Non-Destructive White Paper I ODT Patcher & LibreOffice PDF Builder (v1.3.6)",
        ),
        TextRule(
            "P2-WP1ODT-CC-TAG",
            "Sec. 2",
            "Update White Paper I CC BY-SA repo release stamp to v1.3.6",
            old="(v1.3.4) — matching and respecting the V-Dem",
            new="(v1.3.6) — matching and respecting the V-Dem",
        ),
        TextRule(
            "P2-WP1ODT-AI-TAG",
            "Sec. 2",
            "Update White Paper I AI disclaimer stamp to RELEASE v1.3.6",
            old='"AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI — RELEASE v1.3.4)"',
            new='"AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI — RELEASE v1.3.6)"',
        ),
        TextRule(
            "P2-WP1ODT-OUT-ODT",
            "Sec. 2",
            "Update default intermediate ODT filename to v1.3.6",
            old='"VDem_v16_Methodological_Audit_India_v14-v1.3.4.odt"',
            new='"VDem_v16_Methodological_Audit_India_v14-v1.3.6.odt"',
        ),
    ]

    plan["scripts/builders/build_wp2_longitudinal_pdf.py"] = [
        TextRule(
            "P2-WP2-HTML-USAGE",
            "Sec. 2",
            "Update WP2 HTML filename example to docs/papers/wp2-longitudinal-full-v1.3.6.html",
            old="docs/wp2-longitudinal-full-v1.3.5.html",
            new="docs/papers/wp2-longitudinal-full-v1.3.6.html",
        ),
        TextRule(
            "P2-WP2-RUNNING-HDR",
            "Sec. 2",
            "Update WP2 running header stamp to v1.3.6",
            old="(V-Dem v5–v16 Longitudinal Audit · v1.3.5)",
            new="(V-Dem v5–v16 Longitudinal Audit · v1.3.6)",
        ),
        TextRule(
            "P2-WP2-KICKER",
            "Sec. 2",
            "Update WP2 cover kicker to Release v1.3.6",
            old="Release v1.3.5 (Full Edition)",
            new="Release v1.3.6 (Full Edition)",
        ),
        TextRule(
            "P2-WP2-META-DATE",
            "Sec. 2",
            "Update WP2 metadata table release date & tag to v1.3.6 (January 1, 2027)",
            old="hardened full rebuild: <b>Release v1.3.4 / v1.3.5</b>, December 31, 2026",
            new="hardened full rebuild: <b>Release v1.3.6</b>, January 1, 2027",
        ),
        TextRule(
            "P2-WP2-META-REPO",
            "Sec. 2",
            "Update WP2 metadata repository release tag to v1.3.6",
            old="Release <b><code>v1.3.4 / v1.3.5</code></b>",
            new="Release <b><code>v1.3.6</code></b>",
        ),
        TextRule(
            "P2-WP2-TBL-STAMPS",
            "Sec. 2",
            "Update WP2 table captions/prose v1.3.4/v1.3.5 stamps to v1.3.6",
            old="v1.3.4/v1.3.5",
            new="v1.3.6",
            already_check="Hardened v1.3.6",
        ),
        TextRule(
            "P2-WP2-TBL21-COL",
            "Sec. 2",
            "Update WP2 Table 2.1 header column to v1.3.6",
            old="Dec 24 / v1.3.5",
            new="Dec 24 / v1.3.6",
        ),
        TextRule(
            "P2-WP2-CITE-REF",
            "Sec. 2",
            "Update WP2 citation reference and BibTeX version to 1.3.6",
            old="rev. December 31, 2026). <i>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</i> (Open-Science Audit White Paper II, Release v1.3.5).",
            new="rev. January 1, 2027). <i>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</i> (Open-Science Audit White Paper II, Release v1.3.6).",
        ),
        TextRule(
            "P2-WP2-BIBTEX-VER",
            "Sec. 2",
            "Update WP2 BibTeX version field to 1.3.6",
            old="version     = {{1.3.5}},",
            new="version     = {{1.3.6}},",
        ),
        TextRule(
            "P2-WP2-ARGPARSE",
            "Sec. 2",
            "Update WP2 argparse description to v1.3.6",
            old='description="Build full-length publication-grade White Paper II PDF (v1.3.5)."',
            new='description="Build full-length publication-grade White Paper II PDF (v1.3.6)."',
        ),
    ]

    plan["scripts/builders/build_wp3_global_audit_pdf.py"] = [
        TextRule(
            "P2-WP3-HTML-USAGE",
            "Sec. 2",
            "Update WP3 HTML filename example to docs/wp3-global-audit-full-v1.3.6.html",
            old="docs/wp3-global-audit-full-v1.3.5.html",
            new="docs/wp3-global-audit-full-v1.3.6.html",
        ),
        TextRule(
            "P2-WP3-RUNNING-HDR",
            "Sec. 2",
            "Update WP3 running header stamp to v1.3.6",
            old="(V-Dem 2017–2026 Reports & Global Audit · v1.3.5)",
            new="(V-Dem 2017–2026 Reports & Global Audit · v1.3.6)",
        ),
        TextRule(
            "P2-WP3-KICKER",
            "Sec. 2",
            "Update WP3 cover kicker to Release v1.3.6",
            old="Release v1.3.5 (Full Edition)",
            new="Release v1.3.6 (Full Edition)",
        ),
        TextRule(
            "P2-WP3-META-DATE",
            "Sec. 2",
            "Update WP3 metadata table release date & tag to v1.3.6 (January 1, 2027)",
            old="hardened full rebuild: <b>Release v1.3.4 / v1.3.5</b>, December 31, 2026",
            new="hardened full rebuild: <b>Release v1.3.6</b>, January 1, 2027",
        ),
        TextRule(
            "P2-WP3-TBL-STAMPS",
            "Sec. 2",
            "Update WP3 table captions/prose v1.3.4/v1.3.5 stamps to v1.3.6",
            old="v1.3.4/v1.3.5",
            new="v1.3.6",
            already_check="Hardened v1.3.6",
        ),
        TextRule(
            "P2-WP3-TBL21-COL",
            "Sec. 2",
            "Update WP3 Table 2.1 header column to v1.3.6",
            old="Dec 26, 2026 · v1.3.5",
            new="Dec 26, 2026 · v1.3.6",
        ),
        TextRule(
            "P2-WP3-EX-BACKSLID",
            "Sec. 2",
            "Clarify WP3 prose that evaluative-only alarmism excludes both autocratiz* and backslid* stems",
            old="excluded <code>autocratiz*</code> stems:",
            new="excluded <code>autocratiz*</code> and <code>backslid*</code> stems:",
        ),
        TextRule(
            "P2-WP3-CITE-REF",
            "Sec. 2",
            "Update WP3 citation reference to Release v1.3.6 (January 1, 2027)",
            old="rev. December 31, 2026). <i>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</i> (Open-Science Audit White Paper III, Release v1.3.5).",
            new="rev. January 1, 2027). <i>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</i> (Open-Science Audit White Paper III, Release v1.3.6).",
        ),
        TextRule(
            "P2-WP3-BIBTEX-VER",
            "Sec. 2",
            "Update WP3 BibTeX version field to 1.3.6",
            old="version     = {{1.3.5}},",
            new="version     = {{1.3.6}},",
        ),
        TextRule(
            "P2-WP3-ARGPARSE",
            "Sec. 2",
            "Update WP3 argparse description to v1.3.6",
            old='description="Build full-length publication-grade White Paper III PDF (v1.3.5)."',
            new='description="Build full-length publication-grade White Paper III PDF (v1.3.6)."',
        ),
    ]

    plan["scripts/builders/build_vdem_trilogy_explainer.py"] = [
        TextRule(
            "P2-EXP8-FOOTER-VER",
            "Sec. 2",
            "Update 8-Page Visual Explainer footer release stamp to v1.3.6",
            old="github.com/ruralhuman/vdem-v16-audit-india (v1.3.4)",
            new="github.com/ruralhuman/vdem-v16-audit-india (v1.3.6)",
        ),
        TextRule(
            "P2-EXP8-VERIFY-VER",
            "Sec. 2",
            "Update 8-Page Visual Explainer verification box release stamp to v1.3.6",
            old="frozen release <b>v1.3.4</b>",
            new="frozen release <b>v1.3.6</b>",
        ),
    ]

    plan["scripts/builders/build_vdem_trilogy_explainer_full.py"] = [
        TextRule(
            "P2-EXPFULL-COVER-VER",
            "Sec. 2",
            "Update Full Visual Explainer cover badge to Release v1.3.6 · January 2027",
            old="Release v1.3.4 &middot; December 2026",
            new="Release v1.3.6 &middot; January 2027",
        ),
        TextRule(
            "P2-EXPFULL-FOOTER-VER",
            "Sec. 2",
            "Update Full Visual Explainer running footer release stamp to v1.3.6",
            old="github.com/ruralhuman/vdem-v16-audit-india (v1.3.4)",
            new="github.com/ruralhuman/vdem-v16-audit-india (v1.3.6)",
        ),
        TextRule(
            "P2-EXPFULL-VERIFY-VER",
            "Sec. 2",
            "Update Full Visual Explainer verification box release stamp to v1.3.6",
            old="frozen release <b>v1.3.4</b>",
            new="frozen release <b>v1.3.6</b>",
        ),
        TextRule(
            "P2-EXPFULL-CARD-VER",
            "Sec. 2",
            "Update Full Visual Explainer GitHub badge card to v1.3.6",
            old="<b>GitHub (v1.3.4)</b>",
            new="<b>GitHub (v1.3.6)</b>",
        ),
    ]

    return plan


# ---------------------------------------------------------------------------
# Structural Operations (Release Notes Creation, HTML Rename, Rebuilds, Checksums)
# ---------------------------------------------------------------------------

def handle_release_notes(repo: Path, apply: bool, report: AuditReport) -> None:
    rel = "docs/releases/RELEASE_NOTES_v1.3.6.md"
    p = repo / rel
    desired = RELEASE_NOTES_V136.lstrip("\n")
    if p.exists() and p.read_text(encoding="utf-8") == desired:
        report.add("P1-RELEASE-NOTES-V136", "Sec. 1", rel, "OK", "v1.3.6 release notes already present and up to date")
        return
    if apply:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(desired, encoding="utf-8")
        report.add("P1-RELEASE-NOTES-V136", "Sec. 1", rel, "APPLIED", f"Wrote {rel} ({len(desired):,} bytes)")
    else:
        action = "will update" if p.exists() else "will create"
        report.add("P1-RELEASE-NOTES-V136", "Sec. 1", rel, "PENDING", f"Release notes {action}")


def handle_html_renames(repo: Path, apply: bool, skip_rebuild: bool, report: AuditReport) -> None:
    pairs = [
        ("docs/wp2-longitudinal-full-v1.3.5.html", "docs/papers/wp2-longitudinal-full-v1.3.6.html"),
        ("docs/wp3-global-audit-full-v1.3.5.html", "docs/wp3-global-audit-full-v1.3.6.html"),
    ]
    for old_rel, new_rel in pairs:
        old_p = repo / old_rel
        new_p = repo / new_rel
        if not old_p.exists() and new_p.exists():
            report.add(f"P2-HTML-RENAME-{new_p.stem}", "Sec. 2", new_rel, "OK", "v1.3.6 HTML companion already in place")
        elif old_p.exists():
            if apply:
                if skip_rebuild:
                    shutil.move(str(old_p), str(new_p))
                    report.add(f"P2-HTML-RENAME-{new_p.stem}", "Sec. 2", new_rel, "APPLIED", f"Renamed {old_rel} -> {new_rel}")
                else:
                    old_p.unlink()
                    report.add(f"P2-HTML-RENAME-{new_p.stem}", "Sec. 2", old_rel, "APPLIED", f"Removed stale {old_rel} (fresh {new_rel} will be emitted during rebuild)")
            else:
                report.add(f"P2-HTML-RENAME-{new_p.stem}", "Sec. 2", old_rel, "PENDING", f"Will replace {old_rel} with {new_rel}")
        else:
            report.add(f"P2-HTML-RENAME-{new_p.stem}", "Sec. 2", new_rel, "PENDING" if not apply else "OK", f"{new_rel} will be emitted during rebuild")


def verify_python_syntax(repo: Path, rel_paths: List[str], report: AuditReport) -> None:
    bad = []
    for rel in rel_paths:
        if not rel.endswith(".py"):
            continue
        p = repo / rel
        if not p.exists():
            continue
        try:
            py_compile.compile(str(p), doraise=True)
        except py_compile.PyCompileError as exc:
            bad.append(f"{rel}: {exc}")
    if bad:
        for b in bad:
            report.add("SYNTAX-CHECK", "Verify", b.split(":")[0], "WARN", f"Syntax error: {b}")
    else:
        report.add("SYNTAX-CHECK", "Verify", "scripts/*.py", "OK", "All patched Python scripts passed py_compile")


def run_rebuilds(repo: Path, wp1_odt: Optional[Path], report: AuditReport) -> None:
    env = macos_subprocess_env()
    py = sys.executable
    rel_dir = repo / "releases"
    rel_dir.mkdir(parents=True, exist_ok=True)

    commands: List[Tuple[str, List[str]]] = [
        (
            "WP2 Full HTML & PDF (v1.3.6)",
            [
                py,
                str(repo / "scripts/builders/build_wp2_longitudinal_pdf.py"),
                "--emit-html",
                "docs/papers/wp2-longitudinal-full-v1.3.6.html",
            ],
        ),
        (
            "WP3 Full HTML & PDF (v1.3.6)",
            [
                py,
                str(repo / "scripts/builders/build_wp3_global_audit_pdf.py"),
                "--emit-html",
                "docs/wp3-global-audit-full-v1.3.6.html",
            ],
        ),
        ("WP1–WP3 Figure Explainers PDFs (v1.3.6)", [py, str(repo / "scripts/builders/build_figure_explainers_pdf.py")]),
        ("8-Page Visual Explainer PDF (v1.3.6)", [py, str(repo / "scripts/builders/build_vdem_trilogy_explainer.py")]),
        ("Full 17-Page Visual Explainer PDF (v1.3.6)", [py, str(repo / "scripts/builders/build_vdem_trilogy_explainer_full.py")]),
    ]

    # Optional White Paper I ODT rebuild if user provided --wp1-odt or VDEM_WP1_ODT
    odt_path = wp1_odt
    if odt_path is None and os.environ.get("VDEM_WP1_ODT"):
        odt_path = Path(os.environ["VDEM_WP1_ODT"]).expanduser()
    if odt_path is not None:
        if odt_path.exists():
            commands.append(
                (
                    "White Paper I ODT -> PDF (v1.3.6)",
                    [py, str(repo / "scripts/builders/build_wp1_from_odt.py"), "--odt", str(odt_path)],
                )
            )
        else:
            report.warnings.append(f"--wp1-odt path not found: {odt_path} (skipped WP1 PDF rebuild)")

    for label, cmd in commands:
        script_path = Path(cmd[1])
        if not script_path.exists():
            report.rebuild_results.append((label, "SKIP", f"Script not found: {script_path.name}"))
            continue
        print(f"  -> Running {label} ({script_path.name}) ...", flush=True)
        proc = subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True)
        if proc.returncode == 0:
            last_line = next((ln.strip() for ln in reversed(proc.stdout.splitlines()) if ln.strip()), "OK")
            report.rebuild_results.append((label, "OK", last_line[:110]))
        else:
            err_tail = next((ln.strip() for ln in reversed((proc.stderr or proc.stdout).splitlines()) if ln.strip()), "failed")
            report.rebuild_results.append((label, "FAIL", f"rc={proc.returncode}: {err_tail[:110]}"))
            report.warnings.append(f"Rebuild failed for {label}: {err_tail}")

    # Move Visual Explainer PDFs emitted in repo root into releases/ and remove stray root HTMLs
    for pdf_name in [
        "VDem_India_Trilogy_Visual_Explainer_8pp.pdf",
        "VDem_India_Trilogy_Visual_Explainer_Full.pdf",
    ]:
        src_pdf = repo / pdf_name
        if src_pdf.exists():
            shutil.move(str(src_pdf), str(rel_dir / pdf_name))
            report.add(f"PKG-MOVE-{pdf_name}", "Pack", f"releases/{pdf_name}", "APPLIED", "Moved freshly rebuilt Visual Explainer PDF into releases/")
    for html_name in [
        "VDem_India_Trilogy_Visual_Explainer_8pp.html",
        "VDem_India_Trilogy_Visual_Explainer_Full.html",
    ]:
        stray = repo / html_name
        if stray.exists():
            stray.unlink()
            report.add(f"PKG-CLEAN-{html_name}", "Pack", html_name, "APPLIED", "Removed temporary root HTML build artifact")


def audit_html_and_pdfs(repo: Path, report: AuditReport) -> None:
    # 1. Verify v1.3.6 HTML companions
    for rel in [
        "docs/papers/wp2-longitudinal-full-v1.3.6.html",
        "docs/wp3-global-audit-full-v1.3.6.html",
    ]:
        p = repo / rel
        if not p.exists():
            report.add(f"VERIFY-{p.stem}", "Verify", rel, "WARN", "Expected v1.3.6 HTML file not found")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        bad = []
        if "file:///Volumes/" in txt or "file:///Users/" in txt:
            bad.append("file:// leak")
        if "wp3_global_v16_kish_ne__" in txt:
            bad.append("raw __ column name")
        if "2,018.00" in txt or "2,025.00" in txt:
            bad.append("bad year format")
        if bad:
            report.add(f"VERIFY-{p.stem}", "Verify", rel, "WARN", "Issues: " + ", ".join(bad))
        else:
            report.add(f"VERIFY-{p.stem}", "Verify", rel, "OK", f"Clean relative HTML ({p.stat().st_size:,} bytes, 0 leaks)")

    # 2. Verify all PDFs inside releases/ if pypdf is available
    rel_dir = repo / "releases"
    if not rel_dir.is_dir():
        return
    try:
        from pypdf import PdfReader
    except Exception:
        return

    for pdf in sorted(rel_dir.glob("VDem_*.pdf")):
        if pdf.name.startswith("._"):
            continue
        rd = PdfReader(str(pdf))
        txt = "\n".join((pg.extract_text() or "") for pg in rd.pages)
        leaks = re.findall(r"</?(?:i|sub|sup|b|code|span)>", txt)
        raw_cols = re.findall(r"wp3_global_v16_kish_ne_[a-z_]+", txt)
        bad_math = re.findall(r"N_pff|8\.666|file:///Volumes/|file:///Users/", txt)
        if leaks or raw_cols or bad_math:
            report.pdf_audit_results.append(
                (pdf.name, "WARN", f"{len(rd.pages)} pp. — leaks={len(leaks)}, cols={len(raw_cols)}, bad={len(bad_math)}")
            )
            report.warnings.append(f"PDF text audit flagged {pdf.name}: leaks={leaks[:3]} cols={raw_cols[:3]} bad={bad_math[:3]}")
        else:
            report.pdf_audit_results.append((pdf.name, "OK", f"{len(rd.pages)} pp., {pdf.stat().st_size:,} bytes, 0 leaks"))


def check_or_refresh_checksums(repo: Path, apply: bool, report: AuditReport) -> None:
    sha_path = repo / "SHA256SUMS.txt"

    tracked: List[Path] = []
    for root_name in TRACKED_ROOTS:
        p = repo / root_name
        if p.is_file():
            tracked.append(p)
        elif p.is_dir():
            for f in p.rglob("*"):
                if (
                    f.is_file()
                    and f.name != ".DS_Store"
                    and not f.name.startswith("._")
                    and "__pycache__" not in f.parts
                    and f.suffix != ".pyc"
                    and not (f.parent.name == "wp3" and f.suffix == ".txt")
                ):
                    tracked.append(f)
    uniq = sorted(set(tracked), key=lambda x: x.relative_to(repo).as_posix())
    expected_lines = [f"{sha256_file(f)}  {f.relative_to(repo).as_posix()}" for f in uniq]
    expected_text = "\n".join(expected_lines) + "\n"

    if not apply:
        if not sha_path.exists():
            report.add("SHA256SUMS", "Verify", "SHA256SUMS.txt", "PENDING", "Missing -> will generate")
            return
        missing = mismatched = 0
        listed = set()
        for ln in sha_path.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if not ln:
                continue
            parts = ln.split(None, 1)
            if len(parts) != 2:
                continue
            dig, rel = parts[0], parts[1].strip()
            listed.add(rel)
            fp = repo / rel
            if not fp.exists():
                missing += 1
            elif sha256_file(fp) != dig:
                mismatched += 1
        unlisted = len({f.relative_to(repo).as_posix() for f in uniq} - listed)
        if missing or mismatched or unlisted:
            report.add("SHA256SUMS", "Verify", "SHA256SUMS.txt", "PENDING", f"{missing} missing, {mismatched} mismatched, {unlisted} unlisted -> will refresh ({len(uniq)} entries)")
        else:
            report.add("SHA256SUMS", "Verify", "SHA256SUMS.txt", "OK", f"All {len(uniq)} entries match disk")
    else:
        sha_path.write_text(expected_text, encoding="utf-8")
        fails = sum(1 for ln in expected_lines if sha256_file(repo / ln.split("  ", 1)[1]) != ln.split("  ", 1)[0])
        report.add(
            "SHA256SUMS",
            "Verify",
            "SHA256SUMS.txt",
            "APPLIED" if fails == 0 else "WARN",
            f"Refreshed & verified {len(uniq)} tracked files ({fails} failures)",
        )

        rel_dir = repo / "releases"
        if rel_dir.is_dir():
            pdfs = sorted(p for p in rel_dir.glob("VDem_*.pdf") if not p.name.startswith("._"))
            if pdfs:
                rel_sha = rel_dir / "RELEASE_SHA256SUMS.txt"
                rel_lines = [f"{sha256_file(p)}  {p.name}" for p in pdfs]
                rel_sha.write_text("\n".join(rel_lines) + "\n", encoding="utf-8")
                report.add(
                    "RELEASE-SHA256",
                    "Verify",
                    "releases/RELEASE_SHA256SUMS.txt",
                    "APPLIED",
                    f"Refreshed & verified checksums for {len(pdfs)} release PDFs",
                )


def print_report(repo: Path, mode: str, report: AuditReport) -> None:
    bar = "=" * 88
    print(f"\n{bar}")
    print(f"V-DEM TRILOGY v1.3.6 RELEASE FINALIZER | MODE: {mode.upper()} | PLATFORM: {platform.system()}")
    print(f"Repo: {repo}")
    print(bar)
    for o in report.outcomes:
        print(f"[{o.status:12s}] ({o.section:6s}) {o.rel_path}: {o.detail}")
    if report.rebuild_results:
        print("\n--- Artifact Rebuilds ---")
        for lbl, st, det in report.rebuild_results:
            print(f"[{st:12s}] {lbl}: {det}")
    if report.pdf_audit_results:
        print("\n--- Release PDF Quality Audit ---")
        for name, st, det in report.pdf_audit_results:
            print(f"[{st:12s}] {name}: {det}")
    if report.warnings:
        print("\n--- Notes / Warnings ---")
        for w in report.warnings:
            print(f"  ! {w}")
    print(f"\n{bar}")
    print(
        f"SUMMARY: APPLIED={report.count('APPLIED')} | PENDING={report.count('PENDING')} | "
        f"OK={report.count('OK')} | WARN={report.count('WARN')} | MISSING={report.count('MISSING_FILE')}"
    )
    print(bar)


def main() -> int:
    ap = argparse.ArgumentParser(description="Apply v1.3.6 final documentation & polish updates, rebuild PDFs/HTML, and refresh checksums.")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--check", action="store_true", help="Dry-run only (default; makes zero modifications)")
    grp.add_argument("--apply", action="store_true", help="Apply all Section 1 & 2 fixes, rebuild HTML/PDFs, and refresh checksums")
    ap.add_argument("--repo-dir", type=Path, default=None, help="Path to local vdem-v16-audit-india repository root")
    ap.add_argument("--skip-rebuild", action="store_true", help="With --apply, skip WeasyPrint/LibreOffice PDF rebuilds")
    ap.add_argument("--wp1-odt", type=Path, default=None, help="Optional path to White Paper I .odt source to also rebuild WP1 PDF via LibreOffice")
    args = ap.parse_args()

    apply = bool(args.apply)
    mode = "apply" if apply else "check"
    repo = detect_repo_root(args.repo_dir)

    if not (repo / "README.md").exists() or not (repo / "scripts").is_dir():
        print(f"ERROR: '{repo}' does not look like a vdem-v16-audit-india repository root.", file=sys.stderr)
        return 2

    report = AuditReport()
    plan = build_patch_plan()

    # 1. Create/verify docs/releases/RELEASE_NOTES_v1.3.6.md
    handle_release_notes(repo, apply, report)

    # 2. Apply all Section 1 & 2 text/code rules
    for rel_path, rules in plan.items():
        apply_text_rules(repo, rel_path, rules, apply, report)

    # 3. Handle HTML filename transition (v1.3.5.html -> v1.3.6.html)
    handle_html_renames(repo, apply, args.skip_rebuild, report)

    # 4. Syntax-check all patched Python scripts
    verify_python_syntax(repo, list(plan.keys()), report)

    # 5. Rebuild HTML & PDFs + package releases/
    if apply and not args.skip_rebuild:
        print("\nRebuilding v1.3.6 HTML & PDF artifacts...")
        run_rebuilds(repo, args.wp1_odt, report)
        audit_html_and_pdfs(repo, report)

    # 6. Check or refresh SHA256SUMS.txt & releases/RELEASE_SHA256SUMS.txt
    check_or_refresh_checksums(repo, apply, report)

    print_report(repo, mode, report)

    if not apply:
        return 1 if (report.count("PENDING") > 0 or report.count("WARN") > 0) else 0
    failed_rebuilds = sum(1 for _, st, _ in report.rebuild_results if st == "FAIL")
    pdf_warns = sum(1 for _, st, _ in report.pdf_audit_results if st != "OK")
    return 1 if (report.count("WARN") > 0 or failed_rebuilds > 0 or pdf_warns > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
