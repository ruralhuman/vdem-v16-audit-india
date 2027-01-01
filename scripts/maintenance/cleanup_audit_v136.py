#!/usr/bin/env python3
"""
V-Dem Audit Trilogy Repository Cleanup & Verification Patcher (v1.3.5 -> v1.3.6)
================================================================================
Applies all verified Section 1–4 fixes from `vdem_repo_audit_handoff_v136.md`
across a local `ruralhuman/vdem-v16-audit-india` checkout, preserves all
Section 5 "Do Not Change" verified artifacts, optionally regenerates PNG/HTML/PDF
artifacts with macOS Apple Silicon Homebrew WeasyPrint library support, and
refreshes + verifies `SHA256SUMS.txt` (and `releases/RELEASE_SHA256SUMS.txt`).

Usage:
  # 1. Dry-run audit (makes ZERO changes; exits 1 if fixes are pending, 0 if clean)
  python3 cleanup_audit_v136.py --check --repo-dir /path/to/vdem-v16-audit-india

  # 2. Apply all Section 1–4 fixes, rebuild HTML/PDF/cards, and refresh SHA256SUMS.txt
  python3 cleanup_audit_v136.py --apply --repo-dir /path/to/vdem-v16-audit-india

  # 3. Apply source/doc/CSV fixes & refresh SHA256SUMS.txt without running WeasyPrint PDF rebuilds
  python3 cleanup_audit_v136.py --apply --skip-rebuild --repo-dir /path/to/vdem-v16-audit-india
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import platform
import py_compile
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Constants & Canonical Tracked Roots (matches scripts/maintenance/patch_final_two_bugs.py)
# ---------------------------------------------------------------------------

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
]

WP3_FIG_REQUIRED_CSVS = [
    "global_retroactive_drift_by_region.csv",
    "global_retroactive_drift_by_year.csv",
    "india_row_vintage_matrix.csv",
    "global_row_majority_history.csv",
    "copi_pop_weighted_trends.csv",
    "copi_hpd_68_vs_95_audit.csv",
    "global_v16_kish_neff_by_indicator.csv",
    "g20_top15_v16_coder_spotlight.csv",
    "focal10_v9_vs_v16_conf_sd_delta.csv",
    "global_v2xdl_delib_sd_bug_v8_v16.csv",
    "dr_2017_2026_rhetoric_and_structure.csv",
]

SECTION5_DO_NOT_CHANGE_TOT = (
    "tot = np.array([39, 39, 39, 35, 35, 32, 32, 32, 32, 29, 29, 28, 27, 23, 21, 16])"
)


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
    max_count: int = 0  # 0 = replace all occurrences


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
    candidates = [
        Path.cwd(),
        Path(__file__).resolve().parent,
        Path(__file__).resolve().parents[2],
    ]
    for cand in candidates:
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
    """Evaluate (and optionally apply) a list of idempotent text rules on a file."""
    target = repo / rel_path
    if not target.exists():
        for r in rules:
            report.add(r.rule_id, r.section, rel_path, "MISSING_FILE", f"{r.description} (file not found)")
        return False

    original = target.read_text(encoding="utf-8")
    current = original
    changed = False

    for r in rules:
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
# Section 1–4 Declarative Patch Specifications
# ---------------------------------------------------------------------------

def build_patch_plan() -> dict[str, List[TextRule]]:
    """Return ordered, idempotent patch rules keyed by repo-relative path."""
    plan: dict[str, List[TextRule]] = {}

    # -----------------------------------------------------------------------
    # 1. README.md (Sections 1, 2, 4)
    # -----------------------------------------------------------------------
    plan["README.md"] = [
        TextRule(
            "S1-README-LATEX-NE",
            "Sec. 1",
            "Fix broken LaTeX \\ne newline escape in WP2 Fig 3 caveats",
            old="* **Caveats:** Disagreement $\ne$ error on its own, and small panels can produce narrow spikes.",
            new="* **Caveats:** Disagreement $\\ne$ error on its own, and small panels can produce narrow spikes.",
        ),
        TextRule(
            "S1-README-REMOVE-GROK-TREE",
            "Sec. 1",
            "Remove nonexistent docs/cross_model_checks/grok/ entry from repo tree",
            old="│   ├── cross_model_checks/grok/                  # Secondary Grok cross-check CSVs & note\n",
            new="",
            already_check="├── grok-v16-reconciliation-note.md",
        ),
        TextRule(
            "S4-README-RELEASE-BADGE",
            "Sec. 4",
            "Update top release badge to v1.3.6",
            old=r"\[!\[Release\]\(https://img\.shields\.io/badge/Release-v1\.3\.[0-5]-[0-9a-fA-F]+\.svg\)\]\(https://github\.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1\.3\.[0-5]\)",
            new="[![Release](https://img.shields.io/badge/Release-v1.3.6-1b365d.svg)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)",
            is_regex=True,
            already_check="badge/Release-v1.3.6-1b365d.svg",
        ),
        TextRule(
            "S4-README-RELEASE-HEADING",
            "Sec. 4",
            "Sync Published White Papers heading to v1.3.6",
            old=r"## Published White Papers & Companion Releases \(`v1\.3\.[0-5]`\)",
            new="## Published White Papers & Companion Releases (`v1.3.6`)",
            is_regex=True,
            already_check="## Published White Papers & Companion Releases (`v1.3.6`)",
        ),
        TextRule(
            "S4-README-RELEASE-INTRO",
            "Sec. 4",
            "Sync Published White Papers intro sentence and GitHub Release tag to v1.3.6",
            old=r"All (?:six|seven|\d+)[^\n]*GitHub Release \*\*\[`v1\.3\.[0-5]`\]\(https://github\.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1\.3\.[0-5]\)\*\*[^\n]*",
            new=(
                "All compiled publication PDFs (six primary editions plus the 8-page Visual Explainer summary, 7 PDFs total) "
                "and their cryptographic checksum manifest (`RELEASE_SHA256SUMS.txt`) are bundled under GitHub Release "
                "**[`v1.3.6`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)** "
                "(PDF binaries are kept out of Git history via `.gitignore`):"
            ),
            is_regex=True,
            already_check="**[`v1.3.6`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)**",
        ),
        TextRule(
            "S4-README-RELEASE-TABLE-HDR",
            "Sec. 4",
            "Update release table header from v1.3.x to v1.3.6",
            old=r"\| Document \| Scope \| Release PDF \(`v1\.3\.[0-5]`\) \| Markdown Companion \|",
            new="| Document | Scope | Release PDF (`v1.3.6`) | Markdown Companion |",
            is_regex=True,
            already_check="| Document | Scope | Release PDF (`v1.3.6`) | Markdown Companion |",
        ),
        TextRule(
            "S4-README-RELEASE-URLS",
            "Sec. 4",
            "Sync all release download URLs (/releases/download/v1.3.x/) to v1.3.6",
            old=r"/releases/download/v1\.3\.[0-5]/",
            new="/releases/download/v1.3.6/",
            is_regex=True,
            already_check="/releases/download/v1.3.6/",
        ),
        TextRule(
            "S4-README-FIG-EXP-LINK",
            "Sec. 4",
            "Sync Figure Explainers standalone PDF release tag link to v1.3.6",
            old=r"standalone PDFs under \[`v1\.3\.[0-5]`\]\(https://github\.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1\.3\.[0-5]\)",
            new="standalone PDFs under [`v1.3.6`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)",
            is_regex=True,
            already_check="standalone PDFs under [`v1.3.6`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)",
        ),
        TextRule(
            "S4-README-GITIGNORE-RELEASE-TAG",
            "Sec. 4",
            "Update GitHub Releases link in gitignore note to v1.3.6",
            old=r"\[GitHub Releases \(`v1\.3\.[0-5]`\)\]\(https://github\.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1\.3\.[0-5]\)",
            new="[GitHub Releases (`v1.3.6`)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)",
            is_regex=True,
            already_check="[GitHub Releases (`v1.3.6`)](https://github.com/ruralhuman/vdem-v16-audit-india/releases/tag/v1.3.6)",
        ),
        TextRule(
            "S2-README-SPREAD-ROWS",
            "Sec. 2",
            "Fix stale 7,529 spread row count to 5,696 deduplicated rows (v9–v16, excl. v11.1)",
            old="`outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` spans `1789–2025` (7,529 rows), with `1789–1799` restricted to `v2csprtcpt` and `v2psoppaut` across `v9.0–v16.0` (11 rows per pair).",
            new="`outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` spans `1789–2025` (`5,696` data rows across 8 deduplicated releases `v9.0–v16.0`, excluding duplicate `v11.1`), with `1789–1799` restricted to `v2csprtcpt` and `v2psoppaut` (11 rows per pair).",
        ),
        TextRule(
            "S4-README-WP1-INPUT-PATH",
            "Sec. 4",
            "Clarify WP1 scripts read CSVs from working directory '.' (not vdem-archive/extracted/)",
            old="Place `V-Dem-CY-Full+Others-v16.csv` and `Coder-Level-Dataset-v16.csv` in the working directory (or `vdem-archive/extracted/`), then run:",
            new="Place (or symlink) `V-Dem-CY-Full+Others-v16.csv` and `Coder-Level-Dataset-v16.csv` directly in the repository working directory (`.`), where these five WP1 scripts read inputs and write CSV outputs, then run:",
        ),
        TextRule(
            "S4-README-TREE-COMMENTS",
            "Sec. 4",
            "Fix CITATION.cff version comment and PATCH_ERRATA_VDEM_v1.3.4.md comment in repo tree",
            old="├── CITATION.cff                                  # Citation metadata manifest (Trilogy v1.3.4)",
            new="├── CITATION.cff                                  # Citation metadata manifest (Trilogy v1.3.6)",
        ),
        TextRule(
            "S4-README-TREE-PATCH-ERRATA",
            "Sec. 4",
            "Fix mislabeled PATCH_ERRATA_VDEM_v1.3.4.md comment in repo tree",
            old="│   ├── PATCH_ERRATA_VDEM_v1.3.4.md                   # v1.3.0 trilogy release notes",
            new="│   ├── PATCH_ERRATA_VDEM_v1.3.4.md               # v1.3.4–v1.3.6 errata & patch ledger",
        ),
        TextRule(
            "S2-README-FIG6-WGI-NUMS",
            "Sec. 2",
            "Fix WP1 Fig 6 Panel A WGI prose against live india_2010_2025_benchmarks.csv (-0.184 and -0.491/-0.503)",
            old=(
                "  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($\\approx 0.05$ down to $\\approx -0.25$ around 2021) before recovering toward $\\approx 0.0$ in 2024—a much shallower, partial reversal than V-Dem’s drop.\n"
                "  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.45$ in 2011–2012 to around $-0.3$ in 2023–2024."
            ),
            new=(
                "  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($+0.063$ in 2010 down to $-0.184$ in 2021) before recovering to $-0.039$ in 2024—a much shallower, partial reversal than V-Dem’s drop.\n"
                "  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.50$ (`-0.491` in 2011; `-0.503` in 2012) to `-0.295` in 2024."
            ),
        ),
        TextRule(
            "S2-README-FLAW11-PLACEBO-SCOPE",
            "Sec. 2",
            "Scope Flaw #11 v2elvotbuy placebo explicitly to competitive regimes (EDI >= 0.35, n=107) and note global FE p=0.034",
            old="| ![WP1 Flaw 11](images/wp1/wp1_flaw_11.png) | WP1 | **Flaw #11 — The Built-In Penalty Against Big Countries:** Absolute-count rubrics (`v2elpeace`, partial `r = -0.496, p < 0.0001`) penalizing mega-federations while proportionally worded `v2elvotbuy` passes as a null placebo (`p = 0.152`). |",
            new="| ![WP1 Flaw 11](images/wp1/wp1_flaw_11.png) | WP1 | **Flaw #11 — The Built-In Penalty Against Big Countries:** Absolute-count rubrics (`v2elpeace`, partial `r = -0.496, p < 0.0001`) penalizing mega-federations while proportionally worded `v2elvotbuy` is null among competitive regimes (`EDI >= 0.35`, `n = 107`: `p = 0.152` GDP-only; `p = 0.068` with 6-region FE; global `n = 157` with region FE `p = 0.034`, `r = -0.160`). |",
        ),
        TextRule(
            "S4-README-TEST3-FOOTNOTE-AND-N",
            "Sec. 4",
            "Fix misplaced Test 1 footnote on Test 3 bullet, clarify 176 matched / n=171 complete controls, and note images/cross_study 01/03/04 numbering",
            old=(
                "* **Verified Cross-Study Checksum (`Test 3`, `n = 171` sovereigns):** Across 171 matched economies in Fitch's April 2026 SRM, higher V-Dem posterior uncertainty (`v2x_polyarchy_sd`, Spearman `rho = +0.4608`, `p < 0.0001`), raw inter-coder polarization (`raw_sd`, `rho = +0.2617`, `p = 0.0005`, HC3 OLS `p = 0.000001`), IRT weight inequality (`max_min_beta_ratio`, `rho = +0.2552`, `p = 0.0008`), and Kish effective-sample collapse (`neff_ratio`, `rho = -0.1823`, `p = 0.017`) all significantly predict wider direct empirical 90% Fitch credit-rating blur — even after controlling for GDP per capita and population. *(Note: `p = 0.0526` is the exact `1/19` permutation floor; the plate displays `-0.958` notches vs. `-0.956` in live `v1.3.4` Test 2, `n = 171`.)*"
            ),
            new=(
                "* **Verified Cross-Study Checksum (`Test 3`, `176` matched sovereigns; `n = 171` with complete GDP/Pop controls):** Across 171 economies with full controls in Fitch's April 2026 SRM, higher V-Dem posterior uncertainty (`v2x_polyarchy_sd`, Spearman `rho = +0.4608`, `p < 0.0001`), raw inter-coder polarization (`raw_sd`, `rho = +0.2617`, `p = 0.0005`, HC3 OLS `p = 0.000001`), IRT weight inequality (`max_min_beta_ratio`, `rho = +0.2552`, `p = 0.0008`), and Kish effective-sample collapse (`neff_ratio`, `rho = -0.1823`, `p = 0.017`) all significantly predict wider direct empirical 90% Fitch credit-rating blur — even after controlling for GDP per capita and population. *(Plate note: `01_measurement_cascade.jpg` displays `-0.958` notches vs. `-0.956` in live `v1.3.4` Test 2, `n = 171`; companion editorial plates in `images/cross_study/` are numbered `01`, `03`, and `04`.)*"
            ),
        ),
        TextRule(
            "S4-README-TEST1-PERM-NOTE",
            "Sec. 4",
            "Attach exact 1/19 permutation floor note to Test 1 bullet",
            old="flipping its exact permutation rank from **#3/19 (`p = 0.158`, null)** to **#1/19 (`p = 0.0526`)**,",
            new="flipping its exact permutation rank from **#3/19 (`p = 0.158`, null)** to **#1/19 (`p = 0.0526`, the exact `1/19` permutation floor)**,",
        ),
        TextRule(
            "S4-README-GEMINI-LABEL",
            "Sec. 4",
            "Standardize AI attribution label across README.md (Google Gemini)",
            old="Google Gemini 4 Neon",
            new="Google Gemini",
        ),
    ]

    # -----------------------------------------------------------------------
    # 2. REPLICATION.md (Sections 2, 4)
    # -----------------------------------------------------------------------
    plan["REPLICATION.md"] = [
        TextRule(
            "S4-REPL-DR-PATH",
            "Sec. 4",
            "Fix Democracy Reports directory layout to vdem-archive/democracy-reports/ matching source_documents_manifest.csv",
            old=(
                "└── documents/\n"
                "    ├── method-documentation/\n"
                "    │   ├── codebook_v16.pdf\n"
                "    │   ├── countryunit_v16.pdf\n"
                "    │   ├── methodology_v16.pdf\n"
                "    │   ├── Organization_Management_v16.pdf\n"
                "    │   └── structureofaggregation_v16.pdf\n"
                "    └── publications/\n"
                "        ├── V-Dem_Democracy_Report_2017_Democracy_at_Dusk.pdf\n"
                "        ├── V-Dem_Democracy_Report_2018_Democracy_for_All.pdf\n"
                "        ├── V-Dem_Democracy_Report_2019_Democracy_Facing_Global_Challenges.pdf\n"
                "        ├── V-Dem_Democracy_Report_2020_Autocratization_Surges_Resistance_Grows.pdf\n"
                "        ├── V-Dem_Democracy_Report_2021_Autocratization_Turns_Viral.pdf\n"
                "        ├── V-Dem_Democracy_Report_2022_Autocratization_Changing_Nature.pdf\n"
                "        ├── V-Dem_Democracy_Report_2023_Defiance_in_the_Face_of_Autocratization.pdf\n"
                "        ├── V-Dem_Democracy_Report_2024_Democracy_Winning_and_Losing_at_the_Ballot.pdf\n"
                "        ├── V-Dem_Democracy_Report_2025_25_Years_of_Autocratization_Democracy_Trumped.pdf\n"
                "        └── V-Dem_Democracy_Report_2026_Unraveling_The_Democratic_Era.pdf"
            ),
            new=(
                "├── documents/\n"
                "│   └── method-documentation/\n"
                "│       ├── codebook_v16.pdf\n"
                "│       ├── countryunit_v16.pdf\n"
                "│       ├── methodology_v16.pdf\n"
                "│       ├── Organization_Management_v16.pdf\n"
                "│       └── structureofaggregation_v16.pdf\n"
                "└── democracy-reports/\n"
                "    ├── V-Dem_Democracy_Report_2017_Democracy_at_Dusk.pdf\n"
                "    ├── V-Dem_Democracy_Report_2018_Democracy_for_All.pdf\n"
                "    ├── V-Dem_Democracy_Report_2019_Democracy_Facing_Global_Challenges.pdf\n"
                "    ├── V-Dem_Democracy_Report_2020_Autocratization_Surges_Resistance_Grows.pdf\n"
                "    ├── V-Dem_Democracy_Report_2021_Autocratization_Turns_Viral.pdf\n"
                "    ├── V-Dem_Democracy_Report_2022_Autocratization_Changing_Nature.pdf\n"
                "    ├── V-Dem_Democracy_Report_2023_Defiance_in_the_Face_of_Autocratization.pdf\n"
                "    ├── V-Dem_Democracy_Report_2024_Democracy_Winning_and_Losing_at_the_Ballot.pdf\n"
                "    ├── V-Dem_Democracy_Report_2025_25_Years_of_Autocratization_Democracy_Trumped.pdf\n"
                "    └── V-Dem_Democracy_Report_2026_Unraveling_The_Democratic_Era.pdf"
            ),
        ),
        TextRule(
            "S2-REPL-SPREAD-ROWS",
            "Sec. 2",
            "Fix stale 7,529 spread row count to 5,696 deduplicated rows",
            old="`india_coder_level_indicator_spread.csv` contains `7,529` rows (`1789–2025`);",
            new="`india_coder_level_indicator_spread.csv` contains `5,696` data rows (`1789–2025`, 8 deduplicated releases excluding `v11.1`);",
        ),
        TextRule(
            "S2-REPL-V2ELVOTBUY-SCOPE",
            "Sec. 2",
            "Clarify v2elvotbuy placebo scope (competitive EDI >= 0.35 vs. all-country region FE p=0.034)",
            old="Competitive `v2elpeace` partial `r = -0.496` (`p < 0.0001`) vs. `v2elvotbuy` null (`p = 0.152`);",
            new="Competitive (`EDI >= 0.35`, `n=107`) `v2elpeace` partial `r = -0.496` (`p < 0.0001`) vs. `v2elvotbuy` null (`p = 0.152` GDP-only / `p = 0.068` w/ region FE; all-country `n=157` w/ region FE `p = 0.034`);",
        ),
        TextRule(
            "S4-REPL-GEMINI-LABEL",
            "Sec. 4",
            "Standardize AI attribution label in REPLICATION.md (Google Gemini)",
            old="Google Gemini 4 Neon",
            new="Google Gemini",
        ),
    ]

    # -----------------------------------------------------------------------
    # 3. PromptGuide.md (Sections 2, 4)
    # -----------------------------------------------------------------------
    plan["PromptGuide.md"] = [
        TextRule(
            "S4-PROMPT-GUARD-YEARS",
            "Sec. 4",
            "Fix get_india_year_row() guard years from '2025, 2013, and 2014' to '2013 and 2014'",
            old="In `audit_vdem_v16_deep.py`, baseline lookups for `2025`, `2013`, and `2014` are guarded via `get_india_year_row()`",
            new="In `audit_vdem_v16_deep.py`, baseline lookups for `2013` and `2014` are guarded via `get_india_year_row()`",
        ),
        TextRule(
            "S2-PROMPT-V2ELVOTBUY-GLOBAL",
            "Sec. 2",
            "Add all-country region-FE context to v2elvotbuy placebo checkpoint",
            old="vs. `v2elvotbuy` `r = -0.190` (`p = 0.068`, null at `α = 0.05`)",
            new="vs. `v2elvotbuy` `r = -0.190` (`p = 0.068`, null at `α = 0.05`; note: globally across all `n=157` polities with 6-region FE, `v2elvotbuy` reaches `r = -0.160`, `p = 0.034`)",
        ),
        TextRule(
            "S4-PROMPT-GEMINI-LABEL",
            "Sec. 4",
            "Standardize AI attribution label in PromptGuide.md (Google Gemini)",
            old="Google Gemini 4 Neon",
            new="Google Gemini",
        ),
    ]

    # -----------------------------------------------------------------------
    # 4. CITATION.cff (Section 4)
    # -----------------------------------------------------------------------
    plan["CITATION.cff"] = [
        TextRule(
            "S4-CITATION-VERSION",
            "Sec. 4",
            "Bump CITATION.cff version to 1.3.6",
            old='version: "1.3.5"',
            new='version: "1.3.6"',
        ),
    ]

    # -----------------------------------------------------------------------
    # 5. docs/notes/coder-77283-diagnostic-appendix.md (Section 2A)
    # -----------------------------------------------------------------------
    plan["docs/notes/coder-77283-diagnostic-appendix.md"] = [
        TextRule(
            "S2-CODER77283-TRUNCATION",
            "Sec. 2",
            "Correct false '100 years of back-coding' claim to v15 pre-2000 truncation (verified via coder_beta_summary.csv)",
            old=(
                "- **Presence & Back-Coding (Verified via `scripts/wp1_v16_india/verify_coder_77283.py`):** "
                "In `Coder-Level-Dataset-v15.csv`, Coder `77283` had `55` raw India rows spanning `25` unique years (`2000–2024`). "
                "In `Coder-Level-Dataset-v16.csv`, that expanded to `259` raw India rows spanning `126` unique years (`1900–2025`), "
                "confirming `100` years of historical back-coding between `v15` and `v16`."
            ),
            new=(
                "- **Presence & `v15` Pre-2000 Truncation (Verified via `outputs/wp1_v16_india/coder_beta_summary.csv` & `scripts/wp1_v16_india/verify_coder_77283.py`):** "
                "Coder `77283` already had `248` India rows in `v12`, `252` in `v13`, and `254` in `v14` before dipping to `55` rows (`2000–2024`) "
                "in `Coder-Level-Dataset-v15.csv` and returning to `259` rows (`1900–2025`, `126` unique years) in `Coder-Level-Dataset-v16.csv`. "
                "The same ~200-row dip in `v15` occurred for Coders `13691` (`256 → 56 → 260`) and `91735` (`251 → 41 → 253`), proving **`v15` omitted/truncated "
                "pre-2000 coder-level rows** rather than Coder `77283` newly back-coding 100 years between `v15` and `v16`."
            ),
        ),
        TextRule(
            "S2-CODER77283-SEC5-CLEANUP",
            "Sec. 2",
            "Remove stale pre-verification Grok caveats (~0.884 / filtered slices) in Sec. 5",
            old=(
                "> Think of V-Dem's score for India as a group mixtape made from several experts. Coder `77283` is the rater who stayed locked at the basement (`0`) on courts and executive checks for a decade while most peers sat higher. Rather than a secret manual veto, V-Dem's math applies automatic \"volume knobs\" (`*_beta`) based on model fit—turning `77283` way down (`0.077`) while giving high-discrimination raters like `91735` much more headroom (`3.185`). And because some numbers come from filtered slices or extract-level notes rather than a fresh byte-for-byte reprint, it's a diagnostic clue about how the model behaves, not a verdict on a person.\n\n"
                "- **Smoke alarm vs. panel:** A decade-long `0` alongside higher peer ratings flags a persistent outlier, not automatic proof of bad faith or a clean bill of health.\n"
                "- **Volume knobs, not a gag order (`*_beta`):** IRT discrimination adjusts effective weight automatically during model fitting rather than acting as a manual editor's mute button.\n"
                "- **Confidence ≠ accuracy (`*_conf`):** High self-reported certainty (~`0.884`) measures conviction, not agreement with peers or latent truth.\n"
                "- **Receipt stub vs. full ledger:** Filtered slice counts (such as `v15`'s `55`-row summary slice vs. `v16`'s `259` rows) need explicit scope labels before they are read as full-panel totals."
            ),
            new=(
                "> Think of V-Dem's score for India as a group mixtape made from several experts. Coder `77283` is the rater who stayed locked at the basement (`0`) on courts and executive checks for a decade while most peers sat higher. Rather than a secret manual veto, V-Dem's math applies automatic \"volume knobs\" (`*_beta`) based on model fit—turning `77283` way down (`0.077`) while giving high-discrimination raters like `91735` much more headroom (`3.185`). Directly verified against the local `v12–v16` coder archives (`outputs/wp1_v16_india/coder_77283_local_verification.json` and `outputs/wp1_v16_india/coder_beta_summary.csv`), this is a diagnostic clue about how the IRT model weights extreme disagreement, not a verdict on a person.\n\n"
                "- **Smoke alarm vs. panel:** A decade-long `0` alongside higher peer ratings flags a persistent outlier, not automatic proof of bad faith or a clean bill of health.\n"
                "- **Volume knobs, not a gag order (`*_beta`):** IRT discrimination adjusts effective weight automatically during model fitting rather than acting as a manual editor's mute button.\n"
                "- **Confidence ≠ accuracy (`*_conf`):** High self-reported certainty (`0.8375–0.9167` across the five audited indicators in `v16`) measures personal conviction, not agreement with peers or latent truth.\n"
                "- **Archive truncation vs. back-coding:** Comparing `v15`'s `55` rows against `v16`'s `259` rows without checking `v12–v14` (`248–254` rows) falsely looks like 100 years of new back-coding; longitudinal cross-checks prove `v15` truncated pre-2000 rows across multiple India coders."
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 6. docs/papers/cross-version-india-audit.md (Section 2B)
    # -----------------------------------------------------------------------
    plan["docs/papers/cross-version-india-audit.md"] = [
        TextRule(
            "S2-CVIA-CORE-COLS",
            "Sec. 2",
            "Correct false 'zero missing core columns' claim across all 36 archives",
            old="Historical Country-Year CSVs (`v5`–`v15`, within the 36-CSV / 37-release cross-version inventory) were extracted from official V-Dem archive bundles into `vdem-archive/extracted/` and paired with the local `V-Dem-CY-Full+Others-v16.csv` baseline. Every archive contained all seven target columns (`country_name`, `year`, `v2x_polyarchy`, `v2x_libdem`, `v2x_partipdem`, `v2x_delibdem`, `v2x_egaldem`) with zero missing core columns.",
            new="Historical Country-Year CSVs (`v5`–`v15`, within the 36-CSV cross-version inventory) were extracted from official V-Dem archive bundles into `vdem-archive/extracted/` and paired with the local `V-Dem-CY-Full+Others-v16.csv` baseline. Standard Country-Year CSVs contained all seven target columns (`country_name`, `year`, `v2x_polyarchy`, `v2x_libdem`, `v2x_partipdem`, `v2x_delibdem`, `v2x_egaldem`); note that `V-Dem-DS-CY+Others-v6.csv` requires semicolon delimiters (`sep=\";\"`) and European decimal commas (`decimal=\",\"`), while the 9 Coder-Level CSVs intentionally omit aggregate Country-Year index columns (as recorded in `header_inventory.csv`).",
        ),
        TextRule(
            "S2-CVIA-2013-BASELINE",
            "Sec. 2",
            "Fix 2013 baseline release from v6.2 to v6.1 (WP2) / v6.0 (WP3)",
            old="(`v5.0` for 2000–2012, `v6.2` for 2013, `v7.0` for 2014–2016, up to `v15.0` for 2024).",
            new="(`v5.0` for 2000–2012, `v6.1` for 2013 in WP2's `india_retroactive_drift.csv` [mean `-0.0453`] vs. semicolon-parsed `v6.0` in WP3's `global_retroactive_drift_summary.json` [mean `-0.04553`], `v7.0` for 2014–2016, up to `v15.0` for 2024).",
        ),
        TextRule(
            "S2-CVIA-ANCHOR-ROWS",
            "Sec. 2",
            "Fix stale 37 releases / 62 rows for india_anchor_matrix.csv to 36 CSVs / 33 deduplicated rows",
            old="- **Layer A (Country-Year Drift)**: Refreshed `header_inventory.csv` (37 releases), `india_anchor_matrix.csv` (62 rows), `india_component_decomp.csv` (18 rows), and `india_retroactive_drift.csv` (26 rows).",
            new="- **Layer A (Country-Year Drift)**: Refreshed `header_inventory.csv` (36 unique CSVs), `india_anchor_matrix.csv` (33 deduplicated rows), `india_component_decomp.csv` (18 rows), and `india_retroactive_drift.csv` (26 rows).",
        ),
        TextRule(
            "S2-CVIA-SPREAD-ROWS",
            "Sec. 2",
            "Fix stale 7,529 rows in Coverage & Schema Note to 5,696 deduplicated rows across 8 releases",
            old=(
                "* **Observed span:** 7,529 rows from `1789` to `2025` (`year`), including 198 rows in `1789–1799` (134 non-null cells in the 1780s; 1,340 in the 1790s).\n"
                "* **1789–1799 slice:** Restricted to 2 indicators (`v2csprtcpt`, `v2psoppaut`) across 9 releases (`v9.0`–`v16.0`, including `v11.1`), with 11 rows per `(indicator, version)` pair."
            ),
            new=(
                "* **Observed span:** `5,696` data rows (5,697 lines) from `1789` to `2025` (`year`) across 8 deduplicated releases (`v9.0`–`v16.0`, excluding duplicate `v11.1`).\n"
                "* **1789–1799 slice:** Restricted to 2 indicators (`v2csprtcpt`, `v2psoppaut`) across the 8 deduplicated releases (`v9.0`–`v16.0`, excluding byte-identical `v11.1`), with 11 rows per `(indicator, version)` pair."
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 7. docs/notes/NOTES.md (Section 2B)
    # -----------------------------------------------------------------------
    plan["docs/notes/NOTES.md"] = [
        TextRule(
            "S2-NOTES-SPREAD-ROWS",
            "Sec. 2",
            "Fix stale 7,529 row count in docs/notes/NOTES.md to 5,696 deduplicated rows",
            old="* **`outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` (`1789–2025`):** Contains 7,529 rows and is **not** empty in the late 1700s—`1789–1799` has 198 rows limited to `v2csprtcpt` and `v2psoppaut` across `v9.0–v16.0` (11 rows per indicator/version).",
            new="* **`outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv` (`1789–2025`):** Contains `5,696` data rows across 8 deduplicated releases (`v9.0–v16.0`, excluding byte-identical `v11.1`) and is **not** empty in the late 1700s—`1789–1799` is limited to `v2csprtcpt` and `v2psoppaut` (11 rows per indicator/version).",
        ),
    ]

    # -----------------------------------------------------------------------
    # 8. docs/explainers/figure-explainers.md (Section 2E)
    # -----------------------------------------------------------------------
    plan["docs/explainers/figure-explainers.md"] = [
        TextRule(
            "S2-FIGEXP-WGI-NUMS",
            "Sec. 2",
            "Fix WP1 Fig 6 Panel A WGI prose against live india_2010_2025_benchmarks.csv",
            old=(
                "  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($\\approx 0.05$ down to $\\approx -0.25$ around 2021) before recovering toward $\\approx 0.0$ in 2024—a much shallower, partial reversal than V-Dem’s drop.\n"
                "  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.45$ in 2011–2012 to around $-0.3$ in 2023–2024."
            ),
            new=(
                "  * **Rule of Law (`e_wbgi_rle`, dark blue triangles):** Dips modestly ($+0.063$ in 2010 down to $-0.184$ in 2021) before recovering to $-0.039$ in 2024—a much shallower, partial reversal than V-Dem’s drop.\n"
                "  * **Corruption Control (`e_wbgi_cce`, dotted teal downward triangles):** Actually *improves* from roughly $-0.50$ (`-0.491` in 2011; `-0.503` in 2012) to `-0.295` in 2024."
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 9. docs/papers/wp3-democracy-reports-global-audit.md (Section 4)
    # -----------------------------------------------------------------------
    plan["docs/papers/wp3-democracy-reports-global-audit.md"] = [
        TextRule(
            "S4-WP3DOC-PDF-DIR",
            "Sec. 4",
            "Replace --pdf-dir \"$HOME/Downloads\" with ./vdem-archive/democracy-reports",
            old='python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py --pdf-dir "$HOME/Downloads"',
            new="python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py --pdf-dir ./vdem-archive/democracy-reports",
        ),
    ]

    # -----------------------------------------------------------------------
    # 10. docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md (Section 4)
    # -----------------------------------------------------------------------
    plan["docs/releases/PATCH_ERRATA_VDEM_v1.3.4.md"] = [
        TextRule(
            "S4-ERRATA-WP2-STATUS",
            "Sec. 4",
            "Update WP II status from Pending core PDF rebuild to Fixed in v1.3.5 / v1.3.6",
            old="**Pending core PDF rebuild** *(Figs 1–3 & 6-panel plate fixed in `v1.3.4`)*",
            new="**Fixed in `v1.3.5` / `v1.3.6`** *(rebuilt via `scripts/builders/build_wp2_longitudinal_pdf.py` with relative HTML paths & synced CSV means)*",
        ),
        TextRule(
            "S4-ERRATA-WP1-STATUS",
            "Sec. 4",
            "Update WP I status from Pending core PDF rebuild to Fixed in v1.3.5 / v1.3.6",
            old="**Pending core PDF rebuild** *(WP1 `wp1_fig1–2` & `wp1_flaw_11–14` fixed in `v1.3.4`)*",
            new="**Fixed in `v1.3.5` / `v1.3.6`** *(rebuilt via `scripts/builders/build_wp1_from_odt.py` & patched `wp1_flaw_11–14`)*",
        ),
        TextRule(
            "S4-ERRATA-WP3-STATUS",
            "Sec. 4",
            "Update WP III status from Pending core PDF rebuild to Fixed in v1.3.5 / v1.3.6",
            old="**Pending core PDF rebuild** *(`wp3_fig1–6` & `wp3_card_01–08` fixed in `v1.3.4`)*",
            new="**Fixed in `v1.3.5` / `v1.3.6`** *(rebuilt via `scripts/builders/build_wp3_global_audit_pdf.py` with clean HTML & synced Sec. 6 / Table 7.1 figures)*",
        ),
        TextRule(
            "S4-ERRATA-EX-BACKSLID",
            "Sec. 4",
            "Document both autocratiz* and backslid* exclusions on 3.09x alarmism ratio",
            old="evaluative alarmism surge (ex-`autocratiz*`).",
            new="evaluative alarmism surge (ex-`autocratiz*`/`backslid*`).",
        ),
    ]

    # -----------------------------------------------------------------------
    # 11. scripts/builders/build_wp2_longitudinal_pdf.py (Sections 1 & 2B)
    # -----------------------------------------------------------------------
    plan["scripts/builders/build_wp2_longitudinal_pdf.py"] = [
        TextRule(
            "S1-WP2BUILD-REL-HTML-URI",
            "Sec. 1",
            "Emit relative ../images/... URIs in --emit-html (prevent file:///Volumes/... leaks) while keeping PDF rendering intact",
            old=(
                "def img_uri(name: str) -> str:\n"
                "    p = IMG / name\n"
                "    if not p.exists():\n"
                '        raise FileNotFoundError(f"Missing required image: {p}")\n'
                "    return p.as_uri()"
            ),
            new=(
                "def img_uri(name: str) -> str:\n"
                "    p = IMG / name\n"
                "    if not p.exists():\n"
                '        raise FileNotFoundError(f"Missing required image: {p}")\n'
                '    return f"images/{name}"'
            ),
        ),
        TextRule(
            "S1-WP2BUILD-EMIT-HTML-REL",
            "Sec. 1",
            "Rewrite images/ to ../images/ when writing HTML inside docs/ via --emit-html",
            old=(
                "    if args.emit_html is not None:\n"
                "        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html\n"
                "        out_html.parent.mkdir(parents=True, exist_ok=True)\n"
                '        out_html.write_text(doc_html, encoding="utf-8")\n'
                '        print(f"[HTML] {out_html}")'
            ),
            new=(
                "    if args.emit_html is not None:\n"
                "        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html\n"
                "        out_html.parent.mkdir(parents=True, exist_ok=True)\n"
                "        rel_img_prefix = os.path.relpath(IMG, out_html.parent).replace(os.sep, '/')\n"
                '        emit_html_str = doc_html.replace(\'src="images/\', f\'src="{rel_img_prefix}/\')\n'
                '        out_html.write_text(emit_html_str, encoding="utf-8")\n'
                '        print(f"[HTML] {out_html}")'
            ),
        ),
        TextRule(
            "S1-WP2BUILD-IMPORT-OS",
            "Sec. 1",
            "Ensure os is imported in build_wp2_longitudinal_pdf.py for relpath",
            old="import argparse\nfrom pathlib import Path",
            new="import argparse\nimport os\nfrom pathlib import Path",
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V16",
            "Sec. 2",
            "Fix stale v16 *_conf mean 0.8087 -> 0.8005 (matching deduplicated india_coder_level_v9_v16_summary.csv)",
            old="0.8087",
            new="0.8005",
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V15",
            "Sec. 2",
            "Fix stale v15 *_conf mean 0.7995 -> 0.7993",
            old='<td class="num">0.7995</td>',
            new='<td class="num">0.7993</td>',
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V14",
            "Sec. 2",
            "Fix stale v14 *_conf mean 0.7982 -> 0.7981",
            old='<td class="num">0.7982</td>',
            new='<td class="num">0.7981</td>',
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V13",
            "Sec. 2",
            "Fix stale v13 *_conf mean 0.7946 -> 0.7945",
            old='<td class="num">0.7946</td>',
            new='<td class="num">0.7945</td>',
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V12",
            "Sec. 2",
            "Fix stale v12 *_conf mean 0.7867 -> 0.7864",
            old='<td class="num">0.7867</td>',
            new='<td class="num">0.7864</td>',
        ),
        TextRule(
            "S2-WP2BUILD-CONF-V11",
            "Sec. 2",
            "Fix stale v11/v11.1 *_conf mean 0.7919 -> 0.7917",
            old='<td class="num">0.7919</td>',
            new='<td class="num">0.7917</td>',
        ),
        TextRule(
            "S2-WP2BUILD-SPREAD-ROWS",
            "Sec. 2",
            "Fix stale 7,529 spread rows -> 5,696 deduplicated rows",
            old="<code>india_coder_level_indicator_spread.csv</code> = 7,529 rows (1789–2025).",
            new="<code>india_coder_level_indicator_spread.csv</code> = 5,696 data rows across 8 deduplicated releases (1789–2025, excl. <code>v11.1</code>).",
        ),
    ]

    # -----------------------------------------------------------------------
    # 12. scripts/builders/build_wp3_global_audit_pdf.py (Sections 1 & 2B)
    # -----------------------------------------------------------------------
    plan["scripts/builders/build_wp3_global_audit_pdf.py"] = [
        TextRule(
            "S1-WP3BUILD-IMPORT-OS",
            "Sec. 1",
            "Ensure os is imported in build_wp3_global_audit_pdf.py for relpath",
            old="import argparse\nimport html\nfrom pathlib import Path",
            new="import argparse\nimport html\nimport os\nfrom pathlib import Path",
        ),
        TextRule(
            "S1-WP3BUILD-REL-HTML-URI",
            "Sec. 1",
            "Use relative images/... URI in build_wp3_global_audit_pdf.py instead of Path.as_uri()",
            old=(
                "def img_uri(name: str) -> str:\n"
                "    p = IMG / name\n"
                "    if not p.exists():\n"
                '        raise FileNotFoundError(f"Missing required image: {p}")\n'
                "    return p.as_uri()"
            ),
            new=(
                "def img_uri(name: str) -> str:\n"
                "    p = IMG / name\n"
                "    if not p.exists():\n"
                '        raise FileNotFoundError(f"Missing required image: {p}")\n'
                '    return f"images/{name}"'
            ),
        ),
        TextRule(
            "S1-WP3BUILD-EMIT-HTML-REL",
            "Sec. 1",
            "Rewrite images/ to ../images/ when writing HTML inside docs/ via --emit-html",
            old=(
                "    if args.emit_html is not None:\n"
                "        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html\n"
                "        out_html.parent.mkdir(parents=True, exist_ok=True)\n"
                '        out_html.write_text(doc_html, encoding="utf-8")\n'
                '        print(f"[HTML] {out_html}")'
            ),
            new=(
                "    if args.emit_html is not None:\n"
                "        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html\n"
                "        out_html.parent.mkdir(parents=True, exist_ok=True)\n"
                "        rel_img_prefix = os.path.relpath(IMG, out_html.parent).replace(os.sep, '/')\n"
                '        emit_html_str = doc_html.replace(\'src="images/\', f\'src="{rel_img_prefix}/\')\n'
                '        out_html.write_text(emit_html_str, encoding="utf-8")\n'
                '        print(f"[HTML] {out_html}")'
            ),
        ),
        TextRule(
            "S3-WP3BUILD-DOUBLE-UNDERSCORE-LABELS",
            "Sec. 3",
            "Add double-underscore __ predictor keys to pred_labels in build_wp3_global_audit_pdf.py",
            old=(
                '        "wp3_global_v16_kish_ne_raw_sd": "V-Dem Raw Inter-Coder SD (4-Indicator Mean)",\n'
                '        "wp3_global_v16_kish_ne_max_min_beta_ratio": "V-Dem IRT Weight Ratio (Max/Min *_beta)",\n'
                '        "wp3_global_v16_kish_ne_neff_ratio": "V-Dem Kish Effective Sample Ratio (N_eff / nr)",'
            ),
            new=(
                '        "wp3_global_v16_kish_ne_raw_sd": "V-Dem Raw Inter-Coder SD (4-Indicator Mean)",\n'
                '        "wp3_global_v16_kish_ne__raw_sd": "V-Dem Raw Inter-Coder SD (4-Indicator Mean)",\n'
                '        "wp3_global_v16_kish_ne_max_min_beta_ratio": "V-Dem IRT Weight Ratio (Max/Min *_beta)",\n'
                '        "wp3_global_v16_kish_ne__max_min_beta_ratio": "V-Dem IRT Weight Ratio (Max/Min *_beta)",\n'
                '        "wp3_global_v16_kish_ne_neff_ratio": "V-Dem Kish Effective Sample Ratio (N_eff / nr)",\n'
                '        "wp3_global_v16_kish_ne__neff_ratio": "V-Dem Kish Effective Sample Ratio (N_eff / nr)",'
            ),
        ),
        TextRule(
            "S2-WP3BUILD-SEC6-POP-EDI",
            "Sec. 2",
            "Fix Sec. 6 population-weighted EDI -0.1091 (0.4885 -> 0.3794) to -0.1107 (0.4874 -> 0.3767)",
            old="whereas population-weighted EDI plunged &minus;0.1091 (0.4885 &rarr; 0.3794).",
            new="whereas population-weighted EDI plunged &minus;0.1107 (0.4874 &rarr; 0.3767).",
        ),
        TextRule(
            "S2-WP3BUILD-TAB71-V2ELEMBAUT",
            "Sec. 2",
            "Fix Table 7.1 v2elembaut beta^2 Kish N_eff <= 3 from 54.2% to 53.6%",
            old='<td class="num">18.4% / 54.2%</td>',
            new='<td class="num">18.4% / 53.6%</td>',
        ),
        TextRule(
            "S2-WP3BUILD-TAB71-V2ELFRFAIR",
            "Sec. 2",
            "Fix Table 7.1 v2elfrfair beta^2 Kish N_eff <= 3 from 23.7% to 20.3%",
            old='<td class="num">0.0% / 23.7%</td>',
            new='<td class="num">0.0% / 20.3%</td>',
        ),
    ]

    # -----------------------------------------------------------------------
    # 13. scripts/builders/build_vdem_trilogy_explainer.py (Section 2C)
    # -----------------------------------------------------------------------
    plan["scripts/builders/build_vdem_trilogy_explainer.py"] = [
        TextRule(
            "S2-EXP8-PEERS-SYNC",
            "Sec. 2",
            "Sync hardcoded peer EDI & HPD intervals to outputs/wp1_v16_india/india_sensitivity_rerank_diagnostic.csv",
            old=(
                '        ("#86 Nigeria (ED)", 0.505, 0.440, 0.556, FOREST),\n'
                '        ("#92 Sierra Leone", 0.471, 0.412, 0.523, NAVY),\n'
                '        ("#93 Mexico", 0.468, 0.418, 0.524, NAVY),\n'
                '        ("#95 Indonesia", 0.463, 0.405, 0.520, NAVY),\n'
                '        ("#99 Hungary", 0.422, 0.362, 0.464, NAVY),\n'
                '        ("#104 Philippines", 0.392, 0.342, 0.431, NAVY),\n'
                '        ("#106 INDIA", 0.377, 0.333, 0.422, TERRA),\n'
                '        ("#107 Iraq", 0.369, 0.328, 0.417, NAVY),\n'
                '        ("#113 El Salvador", 0.321, 0.282, 0.358, NAVY),'
            ),
            new=(
                '        ("#86 Nigeria (ED)", 0.505, 0.436, 0.554, FOREST),\n'
                '        ("#92 Sierra Leone", 0.471, 0.412, 0.523, NAVY),\n'
                '        ("#93 Mexico", 0.469, 0.418, 0.525, NAVY),\n'
                '        ("#95 Indonesia", 0.462, 0.405, 0.521, NAVY),\n'
                '        ("#99 Hungary", 0.421, 0.362, 0.463, NAVY),\n'
                '        ("#104 Philippines", 0.392, 0.343, 0.431, NAVY),\n'
                '        ("#106 INDIA", 0.377, 0.333, 0.422, TERRA),\n'
                '        ("#107 Iraq", 0.369, 0.327, 0.417, NAVY),\n'
                '        ("#113 El Salvador", 0.321, 0.282, 0.357, NAVY),'
            ),
        ),
        TextRule(
            "S2-EXP8-DRIFT-ROUNDING",
            "Sec. 2",
            "Fix 2010 (-0.059 -> -0.060) and 2015 (-0.105 -> -0.104) rounding in India drift array",
            old="delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.059, -0.051, -0.074, -0.105, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])",
            new="delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.060, -0.051, -0.074, -0.104, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])",
        ),
        TextRule(
            "S2-EXP8-MPI-FRAMING",
            "Sec. 2",
            "Clarify -80.5% cross-formula drop (vs. v2x_api) vs. -75.1% 2010->2025 MPI drop",
            old="Multiplying decimals (MPI) crashes <b>-75.1%</b> to <b>0.123</b>, pulling the blend to 0.377.",
            new="Multiplying decimals (MPI) crashes <b>-80.5%</b> below additive <code>v2x_api</code> to <b>0.123</b> (-75.1% vs. 2010 MPI 0.494), pulling the blend to 0.377.",
        ),
    ]

    # -----------------------------------------------------------------------
    # 14. scripts/builders/build_vdem_trilogy_explainer_full.py (Section 2C)
    # -----------------------------------------------------------------------
    plan["scripts/builders/build_vdem_trilogy_explainer_full.py"] = [
        TextRule(
            "S2-EXPFULL-PEERS-SYNC",
            "Sec. 2",
            "Sync hardcoded peer EDI & HPD intervals to outputs/wp1_v16_india/india_sensitivity_rerank_diagnostic.csv",
            old=(
                '        ("#86  Nigeria  (Electoral Democracy)", 0.505, 0.440, 0.556, FOREST),\n'
                '        ("#92  Sierra Leone  (Autocracy)", 0.471, 0.412, 0.523, NAVY),\n'
                '        ("#93  Mexico  (Autocracy)", 0.468, 0.418, 0.524, NAVY),\n'
                '        ("#95  Indonesia  (Autocracy)", 0.463, 0.405, 0.520, NAVY),\n'
                '        ("#99  Hungary  (Autocracy)", 0.422, 0.362, 0.464, NAVY),\n'
                '        ("#104  Philippines  (Autocracy)", 0.392, 0.342, 0.431, NAVY),\n'
                '        ("#106  INDIA  (Point Rank)", 0.377, 0.333, 0.422, CRIMSON),\n'
                '        ("#107  Iraq  (Autocracy)", 0.369, 0.328, 0.417, NAVY),\n'
                '        ("#113  El Salvador  (Autocracy)", 0.321, 0.282, 0.358, NAVY),'
            ),
            new=(
                '        ("#86  Nigeria  (Electoral Democracy)", 0.505, 0.436, 0.554, FOREST),\n'
                '        ("#92  Sierra Leone  (Autocracy)", 0.471, 0.412, 0.523, NAVY),\n'
                '        ("#93  Mexico  (Autocracy)", 0.469, 0.418, 0.525, NAVY),\n'
                '        ("#95  Indonesia  (Autocracy)", 0.462, 0.405, 0.521, NAVY),\n'
                '        ("#99  Hungary  (Autocracy)", 0.421, 0.362, 0.463, NAVY),\n'
                '        ("#104  Philippines  (Autocracy)", 0.392, 0.343, 0.431, NAVY),\n'
                '        ("#106  INDIA  (Point Rank)", 0.377, 0.333, 0.422, CRIMSON),\n'
                '        ("#107  Iraq  (Autocracy)", 0.369, 0.327, 0.417, NAVY),\n'
                '        ("#113  El Salvador  (Autocracy)", 0.321, 0.282, 0.357, NAVY),'
            ),
        ),
        TextRule(
            "S2-EXPFULL-MPI-BAR-LABEL",
            "Sec. 2",
            "Fix MPI bar label from misframed -75.1% to -80.5% vs. v2x_api (-75.1% vs. 2010)",
            old='"0.123  (-75.1% crash from multiplying decimals)",',
            new='"0.123  (-80.5% vs. additive; -75.1% vs. 2010 MPI)",',
        ),
        TextRule(
            "S2-EXPFULL-DRIFT-ROUNDING",
            "Sec. 2",
            "Fix 2010 (-0.059 -> -0.060) and 2015 (-0.105 -> -0.104) rounding in India drift array",
            old="delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.059, -0.051, -0.074, -0.105, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])",
            new="delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.060, -0.051, -0.074, -0.104, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])",
        ),
        TextRule(
            "S2-EXPFULL-P4-MCMC-MATH",
            "Sec. 2",
            "Fix Page 4 exam analogy: 0.58 -> 0.59 and clarify 13.2% product of means vs. 12.3% MCMC draw-wise v2x_mpi",
            old="Suppose a student scores 100%, 100%, 58%, 50%, and 46% on five exams. Their average is a solid <b>71% (Pass)</b>. Multiply those five decimals together (1.0 &times; 1.0 &times; 0.58 &times; 0.50 &times; 0.46) and the score crashes to <b>13% (Fail)</b> (unrounded India inputs: <b>12.3%</b>).",
            new="Suppose a student scores 100%, 100%, 59%, 50%, and 46% on five exams. Their average is a solid <b>71% (Pass)</b>. Multiply India’s five unrounded pillar means together (1.000 &times; 0.996 &times; 0.586 &times; 0.495 &times; 0.458) and the product crashes to <b>13.2% (Fail)</b>—and V-Dem’s draw-wise MCMC multiplication pulls published <code>v2x_mpi</code> even lower to <b>12.3%</b>.",
        ),
        TextRule(
            "S2-EXPFULL-MPI-TABLE-LABEL",
            "Sec. 2",
            "Clarify -80.5% cross-formula crash (-75.1% vs. 2010) in Page 4 table",
            old='<td><b style="color:{CRIMSON};">No (-75.1% crash)</b></td>',
            new='<td><b style="color:{CRIMSON};">No (-80.5% vs. API; -75.1% vs. 2010)</b></td>',
        ),
    ]

    # -----------------------------------------------------------------------
    # 15. scripts/wp1_v16_india/wp1_make_flaw_cards_11_14.py (Section 2C & 2D)
    # -----------------------------------------------------------------------
    plan["scripts/wp1_v16_india/wp1_make_flaw_cards_11_14.py"] = [
        TextRule(
            "S2-CARD11-DUP-CSS-LEFT",
            "Sec. 2",
            "Remove duplicate inline CSS left: property in Card 11",
            old='<span class="bar-val-inline" style="left:{min(w_pct+2.0, 52.0):.1f}%; color:{\'#ffffff\' if w_pct > 56 else \'#1e293b\'}; left:{\'10px\' if w_pct > 56 else f\'{w_pct+2.2:.1f}%\'};">',
            new='<span class="bar-val-inline" style="color:{\'#ffffff\' if w_pct > 56 else \'#1e293b\'}; left:{\'10px\' if w_pct > 56 else f\'{w_pct+2.2:.1f}%\'};">',
        ),
        TextRule(
            "S2-CARD11-ALL172-NUM",
            "Sec. 2",
            "Fix Card 11 100x EDI drag from -0.125 (all 171) to -0.129 (all 172) matching vdem_2025_population_ols_hc3.csv",
            old=(
                '          <div class="big-num big-red">&minus;0.091 to &minus;0.125</div>\n'
                '          <div class="box-text">Scaling from 14.5M to 1.45B imposes a <strong>&minus;0.091</strong> (competitive) to <strong>&minus;0.125</strong> (all 171) EDI drag&mdash;enough to cross 0.50 alone.</div>'
            ),
            new=(
                '          <div class="big-num big-red">&minus;0.091 to &minus;0.129</div>\n'
                '          <div class="box-text">Scaling from 14.5M to 1.45B imposes a <strong>&minus;0.091</strong> (competitive, n=107) to <strong>&minus;0.129</strong> (all 172; &minus;0.125 on Fitch n=171) EDI drag&mdash;enough to cross 0.50 alone.</div>'
            ),
        ),
        TextRule(
            "S2-CARD11-PLACEBO-SUBNOTE",
            "Sec. 2",
            "Add all-country 6-region FE context (p = 0.0342, n = 157) to Card 11 subnote",
            old='Under GDP-only controls, <code>v2elvotbuy</code> is even weaker (<code>r = &minus;0.141, p = 0.152 n.s.</code>).',
            new='Under GDP-only controls, <code>v2elvotbuy</code> is even weaker (<code>r = &minus;0.141, p = 0.152 n.s.</code>; note: across all <code>n=157</code> polities with 6-region FE, <code>v2elvotbuy</code> is <code>r = &minus;0.160, p = 0.034</code>).',
        ),
        TextRule(
            "S2-CARD12-ASSOC-ROUNDING",
            "Sec. 2",
            "Fix v2x_frassoc_thick (0.586) chip rounding from 0.58 to 0.59 in Card 12",
            old='<span class="mini-chip"><div class="v">0.58</div><div class="k">Assoc.</div></span>',
            new='<span class="mini-chip"><div class="v">0.59</div><div class="k">Assoc.</div></span>',
        ),
        TextRule(
            "S2-CARD12-MCMC-SUBTITLE",
            "Sec. 2",
            "Fix Card 12 subtitle rounding (58% -> 59%) and clarify 13.2% product of means vs. 12.3% MCMC v2x_mpi",
            old="'Score 100%, 100%, 58%, 50%, and 46% on five exams and your average is 71%&mdash;a solid pass. Multiply those five unrounded fractions together and you crash to 12.3%.'",
            new="'Score 100%, 100%, 59%, 50%, and 46% on five exams and your average is 71%&mdash;a solid pass. Multiply those five unrounded means and you crash to 13.2% (12.3% after V-Dem\\'s draw-wise MCMC multiplication).'",
        ),
        TextRule(
            "S2-CARD14-CODER-FLOOR-PAIR",
            "Sec. 2",
            "Fix Card 14 nr=3 coder-floor pairing from PNG (#94, NaN in 2025) to Singapore (#97) & Ivory Coast (#103)",
            old=(
                '          <div class="small-kicker">RANKS #94 &amp; #103 &bull; THIN JURIES</div>\n'
                '          <div class="small-sub">PNG &amp; Ivory Coast</div>\n'
                '          <div class="big-num big-amber">nr = 3 Coders!</div>\n'
                '          <div class="box-text">Papua New Guinea (#94, Clean Elections 0.270) &amp; Ivory Coast (#103, 0.333) outrank India while breaching V-Dem\'s &le; 3 coder floor.</div>'
            ),
            new=(
                '          <div class="small-kicker">RANKS #97 &amp; #103 &bull; THIN JURIES</div>\n'
                '          <div class="small-sub">Singapore &amp; Ivory Coast</div>\n'
                '          <div class="big-num big-amber">nr = 3 Coders!</div>\n'
                '          <div class="box-text">Singapore (#97) &amp; Ivory Coast (#103, Clean Elections 0.333) outrank India despite breaching V-Dem\'s &le; 3 election-coder floor (while PNG #94 scores just 0.270 on Clean Elections).</div>'
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 16. scripts/wp3_global_reports/wp3_make_appendix_cards.py (Section 2C)
    # -----------------------------------------------------------------------
    plan["scripts/wp3_global_reports/wp3_make_appendix_cards.py"] = [
        TextRule(
            "S2-WP3CARD08-EX-BACKSLID",
            "Sec. 2",
            "Clarify Card 08 3.09x ratio excludes both autocratiz* and backslid*",
            old="(header-stripped evaluative-only ex-autocratiz*: <strong>3.09&times;</strong>)",
            new="(header-stripped evaluative-only ex-autocratiz*/backslid*: <strong>3.09&times;</strong>)",
        ),
    ]

    # -----------------------------------------------------------------------
    # 17. scripts/wp3_global_reports/wp3_pdf_report_forensics.py (Section 3.1)
    # -----------------------------------------------------------------------
    plan["scripts/wp3_global_reports/wp3_pdf_report_forensics.py"] = [
        TextRule(
            "S3-WP3PDF-OFFICIAL-VDEM-URLS",
            "Sec. 3",
            "Exclude official V-Dem social handles (vdeminstitute, VDemProject) from activist URL counts",
            old=(
                "SOCIAL_VIDEO_DOMAINS = (\n"
                '    "twitter.com", "x.com", "facebook.com", "youtube.com", "youtu.be",\n'
                ")\n\n"
                "ACTIVIST_BLOG_DOMAINS = SUBSTACK_TRACKER_DOMAINS + ADVOCACY_LEGAL_DOMAINS + SOCIAL_VIDEO_DOMAINS\n\n"
                "EVALUATIVE_ALARM_ONLY_PATTERNS = [\n"
                '    p for p in ALARM_PATTERNS if "autocratiz" not in p and "backslid" not in p\n'
                "]"
            ),
            new=(
                "SOCIAL_VIDEO_DOMAINS = (\n"
                '    "twitter.com", "x.com", "facebook.com", "youtube.com", "youtu.be",\n'
                ")\n\n"
                "OFFICIAL_VDEM_URL_TOKENS = (\n"
                '    "v-dem.net", "vdeminstitute", "vdemproject", "v-dem-institute",\n'
                ")\n\n"
                "ACTIVIST_BLOG_DOMAINS = SUBSTACK_TRACKER_DOMAINS + ADVOCACY_LEGAL_DOMAINS + SOCIAL_VIDEO_DOMAINS\n\n"
                "# Excludes both autocratiz* and backslid* constructs to isolate purely evaluative alarmism\n"
                "EVALUATIVE_ALARM_ONLY_PATTERNS = [\n"
                '    p for p in ALARM_PATTERNS if "autocratiz" not in p and "backslid" not in p\n'
                "]"
            ),
        ),
        TextRule(
            "S3-WP3PDF-CLASSIFY-URL",
            "Sec. 3",
            "Update classify_domain() and URL loop to classify official V-Dem social handles as academic_institutional",
            old=(
                "def classify_domain(domain: str) -> str:\n"
                '    d = domain.lower().lstrip("www.")\n'
                "    if any(k in d for k in SUBSTACK_TRACKER_DOMAINS):"
            ),
            new=(
                "def classify_domain(domain: str, full_url: str = \"\") -> str:\n"
                '    d = domain.lower().lstrip("www.")\n'
                "    u_low = full_url.lower()\n"
                "    if any(tok in u_low or tok in d for tok in OFFICIAL_VDEM_URL_TOKENS):\n"
                '        return "academic_institutional"\n'
                "    if any(k in d for k in SUBSTACK_TRACKER_DOMAINS):"
            ),
        ),
        TextRule(
            "S3-WP3PDF-PASS-URL",
            "Sec. 3",
            "Pass full URL u into classify_domain(dom, u)",
            old="        cat = classify_domain(dom)",
            new="        cat = classify_domain(dom, u)",
        ),
        TextRule(
            "S3-WP3PDF-SD-REGEX",
            "Sec. 3",
            "Fix corrupted_sd_bug_rows PDF regex to require DCI/SD context and support leading-dot .623 (preventing DR 2017/2018 false positives)",
            old=(
                '        # Only inspect pages that look like appendix score tables (have SD+/- or DCI/LDI/EDI header or many country rows)\n'
                '        if not re.search(r"(?i)(SD\\s*\\+/[-–]|SD\\+/|Liberal\\s+Democracy\\s+Index|Deliberative|Table\\s+A|Appendix|LDI|EDI)", ptxt):\n'
                "            continue\n"
                "        for line in ptxt.splitlines():\n"
                "            # Count decimals on the line (appendix table rows have >= 4 decimal numbers)\n"
                '            decs = re.findall(r"\\b0\\.\\d{2,3}\\b", line)\n'
                "            if len(decs) < 4:\n"
                "                continue\n"
                "            # Check for impossible SDs (in DR 2019-2024 DCI SD column sits near end of row or paired with DCI score)\n"
                "            # In DR 2019 Tables A2-A5 and DR 2020-2024 DCI SD+/-, values are 0.59x to 0.74x\n"
                "            # Avoid false positives on real index scores by checking if a line has >= 1 value in [0.590, 0.740] AND a tiny score (<0.15) OR explicit SD pattern\n"
                "            # Better: inspect with regex matching a score + 3-digit SD in [0.590, 0.740] on rows that also have normal small SDs (0.01-0.09)\n"
                "            small_sds = [float(x) for x in decs if 0.005 <= float(x) <= 0.120]\n"
                "            huge_3dig = [float(x) for x in decs if len(x) == 5 and 0.590 <= float(x) <= 0.745]\n"
                "            if small_sds and huge_3dig:\n"
                "                corrupted_sd_pages.add(pidx + 1)\n"
                "                corrupted_sd_rows.append((pidx + 1, line.strip()[:120], huge_3dig))"
            ),
            new=(
                "        # Require explicit SD/DCI table header to avoid matching normal index scores (DR 2017/2018)\n"
                '        if not re.search(r"(?i)(SD\\s*\\+/[-–]|SD\\s*±|DCI\\b|Deliberative\\s+Component)", ptxt):\n'
                "            continue\n"
                "        for line in ptxt.splitlines():\n"
                "            # Support both 0.623 and leading-dot .623 formats printed in DR 2019-2024 tables\n"
                '            decs = re.findall(r"(?<!\\d)0?\\.\\d{3}\\b", line)\n'
                "            if len(decs) < 6:\n"
                "                continue\n"
                "            vals = [float(x) for x in decs]\n"
                "            # In DCI tables, normal SD columns sit in [0.005, 0.150] while corrupted DCI SDs sit in [0.590, 0.745]\n"
                "            # Require SD column token positioning (typically alternating score/SD pairs with >=2 normal SDs)\n"
                "            small_sds = [v for v in vals if 0.005 <= v <= 0.120]\n"
                "            tail_sd_candidates = [v for v in vals[1::2] if 0.590 <= v <= 0.745]\n"
                "            if len(small_sds) >= 2 and tail_sd_candidates:\n"
                "                corrupted_sd_pages.add(pidx + 1)\n"
                "                corrupted_sd_rows.append((pidx + 1, line.strip()[:120], tail_sd_candidates))"
            ),
        ),
        TextRule(
            "S3-WP3PDF-TABLE5-REGEX",
            "Sec. 3",
            "Target actual Table 5 heading in table5_reversal_copy_paste_check instead of narrative pages",
            old='            if re.search(r"Table\\s+5[:.\\s].*Bell-?Turn|Start\\s+of\\s+Reversal", pt, flags=re.IGNORECASE):',
            new='            if re.search(r"Table\\s+5[:.\\s][^\\n]{0,80}(?:Bell-?Turn|U-?Turn|Reversal)", pt, flags=re.IGNORECASE):',
        ),
    ]

    # -----------------------------------------------------------------------
    # 18. scripts/wp2_longitudinal/vdem_v5_v16_audit.py (Section 3.2)
    # -----------------------------------------------------------------------
    plan["scripts/wp2_longitudinal/vdem_v5_v16_audit.py"] = [
        TextRule(
            "S3-V5V16-YEAR-NUM-KEY",
            "Sec. 3",
            "Always join CY frames on integer year_num in compute_hpd_breaches() so v6.0->v6.1 and v6.2->v7.0 are never dropped",
            old=(
                "    # Map version -> DataFrame indexed by year_num (or hist_date_str)\n"
                "    by_ver: dict[float, pd.DataFrame] = {}\n"
                '    for rec in sorted(cy_records, key=lambda r: (r["version_num"], r["member_name"])):\n'
                '        v = rec["version_num"]\n'
                '        df = rec["df"].copy()\n'
                '        key_col = "hist_date_str" if "hist_date_str" in df.columns and df["hist_date_str"].notna().any() else "year_num"\n'
                '        df = df.dropna(subset=[key_col]).drop_duplicates(subset=[key_col], keep="first").set_index(key_col)\n'
                "        by_ver[v] = df"
            ),
            new=(
                "    # Always index Country-Year frames by integer year_num so adjacent vintages\n"
                "    # with different historical_date schemas (e.g. v6.0->v6.1, v6.2->v7.0) align cleanly.\n"
                "    by_ver: dict[float, pd.DataFrame] = {}\n"
                '    for rec in sorted(cy_records, key=lambda r: (r["version_num"], r["member_name"])):\n'
                '        v = rec["version_num"]\n'
                '        df = rec["df"].copy()\n'
                '        if "year_num" not in df.columns:\n'
                "            continue\n"
                '        key_col = "year_num"\n'
                '        df = df.dropna(subset=[key_col]).drop_duplicates(subset=[key_col], keep="first").set_index(key_col)\n'
                "        by_ver[v] = df"
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 19. scripts/wp2_longitudinal/audit_vdem_cross_version_india.py (Section 3.3)
    # -----------------------------------------------------------------------
    plan["scripts/wp2_longitudinal/audit_vdem_cross_version_india.py"] = [
        TextRule(
            "S3-CVIA-DOCSTRING-PATH",
            "Sec. 3",
            "Remove leftover local Qwen4 path from docstring",
            old='    --v16-csv "$PWD/vdem-v16-cross-model-audit-Qwen4-35B-A3B-MLX/V-Dem-CY-Full+Others-v16.csv" \\',
            new='    --v16-csv "$PWD/vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv" \\',
        ),
        TextRule(
            "S3-CVIA-DEDUP-AND-SNIFFER",
            "Sec. 3",
            "Deduplicate resolved paths in discover_sources() and add semicolon/decimal-comma sniffer for v6",
            old=(
                "def discover_sources(archive_dir: str, v16_csv: str) -> List[Tuple[Tuple[int, ...], str]]:\n"
                "    csvs = [\n"
                '        p for p in sorted(glob.glob(os.path.join(archive_dir, "**", "*.csv"), recursive=True))\n'
                '        if not os.path.basename(p).startswith("._") and "__MACOSX" not in p.split(os.sep)\n'
                "    ]\n"
                "    sources = [(parse_version(p), p) for p in csvs]\n"
                "    if v16_csv and os.path.exists(v16_csv):\n"
                "        sources.append(((16,), v16_csv))\n"
                "    sources.sort(key=lambda item: item[0])\n"
                "    return sources"
            ),
            new=(
                "def detect_csv_format(path: str) -> Tuple[str, str]:\n"
                '    """Detect CSV delimiter and decimal mark (handles V-Dem v6 sep=\';\' and decimal=\',\')."""\n'
                '    with open(path, "r", encoding="utf-8", errors="replace") as f:\n'
                "        header = f.readline()\n"
                "        sample_lines = [f.readline() for _ in range(5)]\n"
                '    sep = ";" if header.count(";") > header.count(",") else ","\n'
                '    decimal = "," if (sep == ";" and any(re.search(r";\\s*-?\\d+,\\d+", ln) for ln in sample_lines)) else "."\n'
                "    return sep, decimal\n\n\n"
                "def discover_sources(archive_dir: str, v16_csv: str) -> List[Tuple[Tuple[int, ...], str]]:\n"
                "    csvs = [\n"
                '        p for p in sorted(glob.glob(os.path.join(archive_dir, "**", "*.csv"), recursive=True))\n'
                '        if not os.path.basename(p).startswith("._") and "__MACOSX" not in p.split(os.sep)\n'
                "    ]\n"
                "    seen_real = set()\n"
                "    sources: List[Tuple[Tuple[int, ...], str]] = []\n"
                "    for p in csvs:\n"
                "        rp = os.path.realpath(p)\n"
                "        if rp not in seen_real:\n"
                "            seen_real.add(rp)\n"
                "            sources.append((parse_version(p), p))\n"
                "    if v16_csv and os.path.exists(v16_csv):\n"
                "        rp16 = os.path.realpath(v16_csv)\n"
                "        if rp16 not in seen_real:\n"
                "            seen_real.add(rp16)\n"
                "            sources.append(((16,), v16_csv))\n"
                "    sources.sort(key=lambda item: item[0])\n"
                "    return sources"
            ),
        ),
        TextRule(
            "S3-CVIA-HEADER-SNIFF",
            "Sec. 3",
            "Use detect_csv_format() inside build_header_inventory()",
            old=(
                '        with open(path, newline="", encoding="utf-8", errors="replace") as f:\n'
                "            hdr = set(next(csv.reader(f)))"
            ),
            new=(
                "        sep, _ = detect_csv_format(path)\n"
                '        with open(path, newline="", encoding="utf-8", errors="replace") as f:\n'
                "            hdr = set(next(csv.reader(f, delimiter=sep)))"
            ),
        ),
        TextRule(
            "S3-CVIA-ANCHOR-SNIFF",
            "Sec. 3",
            "Use detect_csv_format() inside build_anchor_matrix()",
            old=(
                "        hdr = set(pd.read_csv(path, nrows=0).columns)\n"
                '        if "v2x_polyarchy" not in hdr:\n'
                "            continue\n"
                "        usecols = [c for c in want if c in hdr]\n"
                "        df = pd.read_csv(path, usecols=usecols, low_memory=False)"
            ),
            new=(
                "        sep, dec = detect_csv_format(path)\n"
                "        hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)\n"
                '        if "v2x_polyarchy" not in hdr:\n'
                "            continue\n"
                "        usecols = [c for c in want if c in hdr]\n"
                "        df = pd.read_csv(path, usecols=usecols, sep=sep, decimal=dec, low_memory=False)"
            ),
        ),
        TextRule(
            "S3-CVIA-DECOMP-SNIFF",
            "Sec. 3",
            "Use detect_csv_format() inside build_component_decomp()",
            old=(
                "        try:\n"
                "            hdr = set(pd.read_csv(path, nrows=0).columns)\n"
                "        except Exception as exc:\n"
                "            print(f'[WARN] Skipping unreadable CSV {path}: {exc}')\n"
                "            continue\n"
                "        if not {'country_name', 'year'}.issubset(hdr):\n"
                "            continue\n"
                "        cols = ['country_name', 'year'] + [c for c in POLY_COMPONENTS if c in hdr]\n"
                "        try:\n"
                "            df = pd.read_csv(path, usecols=cols, low_memory=False)"
            ),
            new=(
                "        sep, dec = detect_csv_format(path)\n"
                "        try:\n"
                "            hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)\n"
                "        except Exception as exc:\n"
                "            print(f'[WARN] Skipping unreadable CSV {path}: {exc}')\n"
                "            continue\n"
                "        if not {'country_name', 'year'}.issubset(hdr):\n"
                "            continue\n"
                "        cols = ['country_name', 'year'] + [c for c in POLY_COMPONENTS if c in hdr]\n"
                "        try:\n"
                "            df = pd.read_csv(path, usecols=cols, sep=sep, decimal=dec, low_memory=False)"
            ),
        ),
        TextRule(
            "S3-CVIA-DRIFT-SNIFF",
            "Sec. 3",
            "Use detect_csv_format() inside build_retroactive_drift()",
            old=(
                "        hdr = set(pd.read_csv(path, nrows=0).columns)\n"
                '        if "v2x_polyarchy" not in hdr:\n'
                "            continue\n"
                '        df = pd.read_csv(path, usecols=["country_name", "year", "v2x_polyarchy"], low_memory=False)'
            ),
            new=(
                "        sep, dec = detect_csv_format(path)\n"
                "        hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)\n"
                '        if "v2x_polyarchy" not in hdr:\n'
                "            continue\n"
                '        df = pd.read_csv(path, usecols=["country_name", "year", "v2x_polyarchy"], sep=sep, decimal=dec, low_memory=False)'
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 20. scripts/wp1_v16_india/audit_vdem_v16_deep.py (Section 3.4)
    # -----------------------------------------------------------------------
    plan["scripts/wp1_v16_india/audit_vdem_v16_deep.py"] = [
        TextRule(
            "S3-DEEP-LATEST-NR",
            "Sec. 3",
            "Select latest row with non-null *_nr for election carry-forward variables (fixes blank latest_nr for v2elrgstry/v2elpaidig/v2elpdcamp)",
            old=(
                "        # Use latest non-null year for election-specific vars like v2elrgstry\n"
                "        sub = ind_ts.dropna(subset=[v])\n"
                "        last_row = sub.iloc[-1] if len(sub) else None\n"
                '        last_yr = int(last_row["year"]) if last_row is not None else None\n'
                "        last_val = last_row[v] if last_row is not None else np.nan\n"
                "        last_nr = last_row[nr_col] if (last_row is not None and nr_col in sub.columns) else np.nan\n"
                "        last_sd = last_row[sd_col] if (last_row is not None and sd_col in sub.columns) else np.nan"
            ),
            new=(
                "        # Use latest non-null year for election-specific vars, preferring the latest\n"
                "        # actually coded row (non-null *_nr) over carried-forward non-election rows\n"
                "        sub = ind_ts.dropna(subset=[v])\n"
                "        sub_nr = sub.dropna(subset=[nr_col]) if nr_col in sub.columns else pd.DataFrame()\n"
                "        last_row = sub_nr.iloc[-1] if len(sub_nr) else (sub.iloc[-1] if len(sub) else None)\n"
                '        last_yr = int(last_row["year"]) if last_row is not None else None\n'
                "        last_val = last_row[v] if last_row is not None else np.nan\n"
                "        last_nr = last_row[nr_col] if (last_row is not None and nr_col in sub.columns) else np.nan\n"
                "        last_sd = last_row[sd_col] if (last_row is not None and sd_col in sub.columns) else np.nan"
            ),
        ),
    ]

    # -----------------------------------------------------------------------
    # 21. scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py (Section 3.6)
    # -----------------------------------------------------------------------
    plan["scripts/wp1_v16_india/audit_vdem_coder_cohorts_confidence.py"] = [
        TextRule(
            "S3-COHORTS-V2ELEMBCAP-STEPS56",
            "Sec. 3",
            "Exclude v2elembcap alongside v2elembaut in Steps 5 and 6 year routing (matching Step 4)",
            old='v.startswith("v2el") and v != "v2elembaut"',
            new='v.startswith("v2el") and v not in {"v2elembaut", "v2elembcap"}',
        ),
    ]

    # -----------------------------------------------------------------------
    # 22. scripts/cross_study/meta_audit_tests_1_to_3.py (Section 3.6)
    # -----------------------------------------------------------------------
    plan["scripts/cross_study/meta_audit_tests_1_to_3.py"] = [
        TextRule(
            "S3-META-DOCSTRING-WORKSPACE",
            "Sec. 3",
            "Replace hardcoded /Volumes/4tbSuperDrive/v-dem-workspace in docstring examples",
            old="/Volumes/4tbSuperDrive/v-dem-workspace",
            new="..",
            max_count=2,
            already_check="--workspace ..",
        ),
        TextRule(
            "S3-META-DEDUP-DONORS",
            "Sec. 3",
            "Remove duplicated grier_wjp_json/grier_wgi_json lookup block in extract_grier_governance_donors()",
            old=(
                "    # Priority 1: Grier's exact 18-donor governance list from grier_audit_wjp_rule_of_law.json (includes GRC/MYS/BEN)\n"
                '    for key in ["grier_wjp_json", "grier_wgi_json"]:\n'
                "        jp = found.get(key)\n"
                "        if isinstance(jp, Path) and jp.exists():\n"
                '            data = json.loads(jp.read_text(encoding="utf-8"))\n'
                "            def find_iso_list(obj):\n"
                "                if isinstance(obj, list) and 17 <= len(obj) <= 19 and all(isinstance(x, str) and len(x) == 3 and x.isalpha() for x in obj):\n"
                "                    return [x.upper() for x in obj]\n"
                "                if isinstance(obj, dict):\n"
                "                    for v in obj.values():\n"
                "                        res = find_iso_list(v)\n"
                "                        if res:\n"
                "                            return res\n"
                "                return None\n"
                "            iso_list = find_iso_list(data)\n"
                "            if iso_list:\n"
                '                if "IND" not in iso_list:\n'
                '                    iso_list.append("IND")\n'
                "                return sorted(set(iso_list))\n\n"
                "    # Fallback: Grier's governance_panel.csv\n"
                '    gp = found.get("grier_gov_panel")\n'
                "    if isinstance(gp, Path) and gp.exists():\n"
                "        df = pd.read_csv(gp, nrows=5000)\n"
                '        iso_col = next((c for c in ["country_text_id", "iso3", "iso", "ccode_iso3", "code"] if c in df.columns), None)\n'
                "        if iso_col:\n"
                "            codes = sorted(set(df[iso_col].dropna().astype(str).str.strip().str.upper()))\n"
                '            if "IND" in codes and len(codes) >= 15:\n'
                "                return codes\n\n"
                "    # Priority 2: grier_audit_wjp_rule_of_law.json or phase4b_local_wgi.json\n"
                '    for key in ["grier_wjp_json", "grier_wgi_json"]:\n'
                "        jp = found.get(key)\n"
                "        if isinstance(jp, Path) and jp.exists():\n"
                '            data = json.loads(jp.read_text(encoding="utf-8"))\n'
                "            txt = json.dumps(data)\n"
                "            # Look for explicit donor lists\n"
                '            for k in ["donors", "governance_donors", "matched_donors", "donor_isos", "pool_isos"]:\n'
                "                if k in data and isinstance(data[k], list) and len(data[k]) >= 15:\n"
                "                    codes = sorted(set(str(x).upper() for x in data[k]))\n"
                '                    if "IND" not in codes:\n'
                '                        codes.append("IND")\n'
                "                    return sorted(codes)\n"
                "            # Search nested dicts for 18-item ISO3 list\n"
                "            def find_iso_list(obj):\n"
                "                if isinstance(obj, list) and 17 <= len(obj) <= 19 and all(isinstance(x, str) and len(x) == 3 and x.isalpha() for x in obj):\n"
                "                    return [x.upper() for x in obj]\n"
                "                if isinstance(obj, dict):\n"
                "                    for v in obj.values():\n"
                "                        res = find_iso_list(v)\n"
                "                        if res:\n"
                "                            return res\n"
                "                return None\n"
                "            iso_list = find_iso_list(data)\n"
                "            if iso_list:\n"
                '                if "IND" not in iso_list:\n'
                '                    iso_list.append("IND")\n'
                "                return sorted(set(iso_list))\n"
                "    return []"
            ),
            new=(
                "    def _find_iso_list(obj):\n"
                "        if isinstance(obj, list) and 17 <= len(obj) <= 19 and all(isinstance(x, str) and len(x) == 3 and x.isalpha() for x in obj):\n"
                "            return [x.upper() for x in obj]\n"
                "        if isinstance(obj, dict):\n"
                "            for v in obj.values():\n"
                "                res = _find_iso_list(v)\n"
                "                if res:\n"
                "                    return res\n"
                "        return None\n\n"
                "    # Priority 1: Grier's exact 18-donor governance list from JSON artifacts\n"
                '    for key in ["grier_wjp_json", "grier_wgi_json"]:\n'
                "        jp = found.get(key)\n"
                "        if isinstance(jp, Path) and jp.exists():\n"
                '            data = json.loads(jp.read_text(encoding="utf-8"))\n'
                '            for k in ["donors", "governance_donors", "matched_donors", "donor_isos", "pool_isos"]:\n'
                "                if k in data and isinstance(data[k], list) and len(data[k]) >= 15:\n"
                "                    codes = sorted(set(str(x).upper() for x in data[k]))\n"
                '                    if "IND" not in codes:\n'
                '                        codes.append("IND")\n'
                "                    return sorted(codes)\n"
                "            iso_list = _find_iso_list(data)\n"
                "            if iso_list:\n"
                '                if "IND" not in iso_list:\n'
                '                    iso_list.append("IND")\n'
                "                return sorted(set(iso_list))\n\n"
                "    # Fallback: Grier's governance_panel.csv\n"
                '    gp = found.get("grier_gov_panel")\n'
                "    if isinstance(gp, Path) and gp.exists():\n"
                "        df = pd.read_csv(gp, nrows=5000)\n"
                '        iso_col = next((c for c in ["country_text_id", "iso3", "iso", "ccode_iso3", "code"] if c in df.columns), None)\n'
                "        if iso_col:\n"
                "            codes = sorted(set(df[iso_col].dropna().astype(str).str.strip().str.upper()))\n"
                '            if "IND" in codes and len(codes) >= 15:\n'
                "                return codes\n"
                "    return []"
            ),
        ),
        TextRule(
            "S3-META-DEFAULT-WORKSPACE",
            "Sec. 3",
            "Replace hardcoded /Volumes/4tbSuperDrive/v-dem-workspace CLI default with Path(__file__).resolve().parents[2]",
            old='ap.add_argument("--workspace", type=str, default="/Volumes/4tbSuperDrive/v-dem-workspace", help="Root workspace directory containing all 3 audit repos")',
            new='ap.add_argument("--workspace", type=str, default=str(Path(__file__).resolve().parents[2]), help="Root workspace directory containing all 3 audit repos")',
        ),
    ]

    # -----------------------------------------------------------------------
    # 23. Personal path cleanup in build_wp1_from_odt.py, fix_explainers_and_wp1_v135.py, patch_final_two_bugs.py
    # -----------------------------------------------------------------------
    plan["scripts/builders/build_wp1_from_odt.py"] = [
        TextRule(
            "S3-WP1ODT-NO-LOCAL-PATH",
            "Sec. 3",
            "Replace hardcoded /Users/r3dhuman/... DEFAULT_ODT path with repo-relative / env-overridable path",
            old=(
                "DEFAULT_ODT = Path(\n"
                '    "/Users/r3dhuman/Library/Mobile Documents/com~apple~CloudDocs/mutursprache/articles/v-dem/report/gemini/"\n'
                '    "VDem_v16_Methodological_Audit_India_Ajay_Kumar-v13.odt"\n'
                ")"
            ),
            new=(
                "import os\n"
                "DEFAULT_ODT = Path(\n"
                '    os.environ.get("VDEM_WP1_ODT", str(REPO / "local_build" / "VDem_v16_Methodological_Audit_India_Ajay_Kumar-v13.odt"))\n'
                ")"
            ),
        ),
    ]

    plan["scripts/maintenance/fix_explainers_and_wp1_v135.py"] = [
        TextRule(
            "S3-FIXEXP-NO-LOCAL-PATH",
            "Sec. 3",
            "Replace hardcoded /Volumes/4tbSuperDrive/... --repo-dir default with Path(__file__).resolve().parents[2]",
            old='ap.add_argument("--repo-dir", type=Path, default=Path("/Volumes/4tbSuperDrive/v-dem-workspace/vdem-github-repo"))',
            new='ap.add_argument("--repo-dir", type=Path, default=Path(__file__).resolve().parents[2])',
        ),
    ]

    plan["scripts/maintenance/patch_final_two_bugs.py"] = [
        TextRule(
            "S3-PATCH2-NO-LOCAL-PATH",
            "Sec. 3",
            "Replace hardcoded /Volumes/4tbSuperDrive/... --repo-dir default with Path(__file__).resolve().parents[2]",
            old='ap.add_argument("--repo-dir", type=Path, default=Path("/Volumes/4tbSuperDrive/v-dem-workspace/vdem-github-repo"))',
            new='ap.add_argument("--repo-dir", type=Path, default=Path(__file__).resolve().parents[2])',
        ),
    ]

    return plan


# ---------------------------------------------------------------------------
# Special Structural Repairs (Section 1 & Section 3.5)
# ---------------------------------------------------------------------------

def handle_corrupted_wp2_md(repo: Path, apply: bool, report: AuditReport) -> None:
    rel = "docs/wp2-longitudinal-full-v1.3.5.md"
    p = repo / rel
    if not p.exists():
        report.add("S1-WP2-CORRUPT-MD", "Sec. 1", rel, "OK", "Corrupted Python-in-.md file already removed")
        return
    head = p.read_text(encoding="utf-8", errors="ignore")[:120]
    if head.lstrip().startswith("#!/usr/bin/env python") or "import weasyprint" in head:
        if apply:
            p.unlink()
            report.add("S1-WP2-CORRUPT-MD", "Sec. 1", rel, "APPLIED", "Deleted corrupted Python script saved with .md extension")
        else:
            report.add("S1-WP2-CORRUPT-MD", "Sec. 1", rel, "PENDING", "Corrupted Python script saved as .md -> will delete")
    else:
        report.add("S1-WP2-CORRUPT-MD", "Sec. 1", rel, "OK", "File appears to be genuine Markdown")


def handle_stale_overwriter(repo: Path, apply: bool, report: AuditReport) -> None:
    rel = "scripts/update_repo_and_appendices.py"
    p = repo / rel
    if not p.exists():
        report.add("S3-STALE-OVERWRITER", "Sec. 3", rel, "OK", "Dangerous stale v1.0 overwriter already removed")
        return
    if apply:
        p.unlink()
        report.add("S3-STALE-OVERWRITER", "Sec. 3", rel, "APPLIED", "Deleted stale v1.0 overwriter script")
    else:
        report.add("S3-STALE-OVERWRITER", "Sec. 3", rel, "PENDING", "Stale v1.0 overwriter present -> will delete")


def handle_layer_c_csv(repo: Path, apply: bool, report: AuditReport) -> None:
    rel = "outputs/wp2_longitudinal/layer_c_other_check.csv"
    p = repo / rel
    if not p.exists():
        report.add("S1-LAYERC-V6-CSV", "Sec. 1", rel, "MISSING_FILE", "File not found")
        return

    with p.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = list(rows[0].keys()) if rows else []

    needs_fix = False
    for r in rows:
        if r.get("file") == "V-Dem-DS-CY+Others-v6.csv" and str(r.get("cols", "")).strip() == "1":
            needs_fix = True
            raw_hdr = r.get("sample_cols", "")
            parsed_cols = [c.strip().strip('"') for c in raw_hdr.split(";") if c.strip()]
            r["cols"] = str(len(parsed_cols))
            r["has_country_name"] = str("country_name" in parsed_cols)
            r["has_country_id"] = str("country_id" in parsed_cols)
            r["sample_cols"] = ";".join(parsed_cols[:8])
            if not r.get("year_min"):
                r["year_min"] = "1900.0"
            if not r.get("year_max"):
                r["year_max"] = "2015.0"

    if not needs_fix:
        report.add("S1-LAYERC-V6-CSV", "Sec. 1", rel, "OK", "V-Dem-DS-CY+Others-v6.csv row already parsed cleanly")
        return

    if apply:
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)
        new_sz = p.stat().st_size
        report.add(
            "S1-LAYERC-V6-CSV",
            "Sec. 1",
            rel,
            "APPLIED",
            f"Parsed semicolon header for V-Dem-DS-CY+Others-v6.csv (shrunk CSV to {new_sz:,} bytes)",
        )
    else:
        report.add(
            "S1-LAYERC-V6-CSV",
            "Sec. 1",
            rel,
            "PENDING",
            f"Row 6 (V-Dem-DS-CY+Others-v6.csv) has cols=1 & unparsed 74KB header cell -> will repair",
        )


def check_html_leaks(repo: Path, report: AuditReport, phase: str = "audit") -> None:
    for rel in [
        "docs/wp2-longitudinal-full-v1.3.5.html",
        "docs/wp3-global-audit-full-v1.3.5.html",
    ]:
        p = repo / rel
        if not p.exists():
            report.add(f"S1-HTML-{p.stem}", "Sec. 1", rel, "MISSING_FILE", "HTML file missing (will be generated on --apply)")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        has_file_uri = "file:///Volumes/" in txt or "file:///Users/" in txt
        has_raw_cols = "wp3_global_v16_kish_ne__" in txt
        has_bad_yr = "2,018.00" in txt or "2,025.00" in txt
        issues = []
        if has_file_uri:
            issues.append("file:// local path leak")
        if has_raw_cols:
            issues.append("raw wp3_global_v16_kish_ne__ column names")
        if has_bad_yr:
            issues.append("2,018.00/2,025.00 year formatting")
        if issues:
            status = "WARN" if phase == "post" else "PENDING"
            report.add(f"S1-HTML-{p.stem}", "Sec. 1", rel, status, "HTML issues: " + ", ".join(issues))
        else:
            report.add(f"S1-HTML-{p.stem}", "Sec. 1", rel, "OK", "Clean relative HTML with zero local path leaks")


def verify_section5_guards(repo: Path, report: AuditReport) -> None:
    for rel in [
        "scripts/builders/build_vdem_trilogy_explainer.py",
        "scripts/builders/build_vdem_trilogy_explainer_full.py",
    ]:
        p = repo / rel
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        if SECTION5_DO_NOT_CHANGE_TOT in txt:
            report.add("S5-GUARD-TOT", "Sec. 5", rel, "OK", "Verified 'Do Not Change' tot=[39..16] array intact")
        else:
            report.add("S5-GUARD-TOT", "Sec. 5", rel, "WARN", "Expected verified tot=[39..16] array was modified or missing!")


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


def check_or_refresh_sha256sums(repo: Path, apply: bool, report: AuditReport) -> None:
    sha_path = repo / "SHA256SUMS.txt"

    # Build canonical list of existing tracked files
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
                ):
                    tracked.append(f)
    uniq = sorted(set(tracked), key=lambda x: x.relative_to(repo).as_posix())
    expected_lines = [f"{sha256_file(f)}  {f.relative_to(repo).as_posix()}" for f in uniq]
    expected_text = "\n".join(expected_lines) + "\n"

    if not apply:
        if not sha_path.exists():
            report.add("S1-SHA256SUMS", "Sec. 1", "SHA256SUMS.txt", "PENDING", "SHA256SUMS.txt missing -> will generate")
            return
        missing = 0
        mismatched = 0
        listed_paths = set()
        for line in sha_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            digest, rel = parts[0], parts[1].strip()
            listed_paths.add(rel)
            fp = repo / rel
            if not fp.exists():
                missing += 1
            elif sha256_file(fp) != digest:
                mismatched += 1
        unlisted = len({f.relative_to(repo).as_posix() for f in uniq} - listed_paths)
        if missing or mismatched or unlisted:
            report.add(
                "S1-SHA256SUMS",
                "Sec. 1",
                "SHA256SUMS.txt",
                "PENDING",
                f"{missing} missing, {mismatched} mismatched, {unlisted} untracked-on-disk -> will refresh ({len(uniq)} tracked files)",
            )
        else:
            report.add("S1-SHA256SUMS", "Sec. 1", "SHA256SUMS.txt", "OK", f"All {len(uniq)} entries match disk")
    else:
        sha_path.write_text(expected_text, encoding="utf-8")
        # Immediate read-back verification
        verify_fail = 0
        for line in expected_lines:
            digest, rel = line.split("  ", 1)
            if sha256_file(repo / rel) != digest:
                verify_fail += 1
        status = "APPLIED" if verify_fail == 0 else "WARN"
        report.add(
            "S1-SHA256SUMS",
            "Sec. 1",
            "SHA256SUMS.txt",
            status,
            f"Refreshed & verified {len(uniq)} tracked files ({verify_fail} failures)",
        )

        # Also refresh releases/RELEASE_SHA256SUMS.txt if PDFs exist
        rel_dir = repo / "releases"
        if rel_dir.is_dir():
            pdfs = sorted(p for p in rel_dir.glob("*.pdf") if not p.name.startswith("._"))
            if pdfs:
                rel_sha = rel_dir / "RELEASE_SHA256SUMS.txt"
                rel_sha.write_text(
                    "\n".join(f"{sha256_file(p)}  {p.name}" for p in pdfs) + "\n",
                    encoding="utf-8",
                )
                report.add(
                    "S1-RELEASE-SHA256",
                    "Sec. 1",
                    "releases/RELEASE_SHA256SUMS.txt",
                    "APPLIED",
                    f"Refreshed checksums for {len(pdfs)} release PDFs",
                )


# ---------------------------------------------------------------------------
# Artifact Rebuild Orchestrator (HTML, PNG Cards, PDFs)
# ---------------------------------------------------------------------------

def run_rebuilds(repo: Path, report: AuditReport) -> None:
    env = macos_subprocess_env()
    py = sys.executable

    # Check whether the 11 WP3 figure CSVs exist locally
    wp3_dir = repo / "outputs" / "wp3"
    missing_wp3_csvs = [c for c in WP3_FIG_REQUIRED_CSVS if not (wp3_dir / c).exists()]
    if missing_wp3_csvs:
        report.warnings.append(
            f"outputs/wp3_global_reports/ is missing {len(missing_wp3_csvs)}/11 figure CSVs required by scripts/wp3_global_reports/wp3_make_figures.py "
            f"(e.g., {missing_wp3_csvs[0]}). Skipping wp3_make_figures.py; existing images/wp3/wp3_fig*.png were preserved."
        )

    commands: List[Tuple[str, List[str]]] = [
        ("WP1 Flaw Cards 11–14", [py, str(repo / "scripts/wp1_v16_india/wp1_make_flaw_cards_11_14.py")]),
        ("WP3 Appendix Cards 01–08", [py, str(repo / "scripts/wp3_global_reports/wp3_make_appendix_cards.py")]),
        (
            "WP2 Full HTML & PDF",
            [
                py,
                str(repo / "scripts/builders/build_wp2_longitudinal_pdf.py"),
                "--emit-html",
                "docs/wp2-longitudinal-full-v1.3.5.html",
            ],
        ),
        (
            "WP3 Full HTML & PDF",
            [
                py,
                str(repo / "scripts/builders/build_wp3_global_audit_pdf.py"),
                "--emit-html",
                "docs/wp3-global-audit-full-v1.3.5.html",
            ],
        ),
        ("WP1–WP3 Figure Explainers PDFs", [py, str(repo / "scripts/builders/build_figure_explainers_pdf.py")]),
        ("8-Page Visual Explainer PDF", [py, str(repo / "scripts/builders/build_vdem_trilogy_explainer.py")]),
        ("Full 17-Page Visual Explainer PDF", [py, str(repo / "scripts/builders/build_vdem_trilogy_explainer_full.py")]),
    ]
    if not missing_wp3_csvs:
        commands.insert(0, ("WP3 Figures 1–6", [py, str(repo / "scripts/wp3_global_reports/wp3_make_figures.py")]))

    for label, cmd in commands:
        script_path = Path(cmd[1])
        if not script_path.exists():
            report.rebuild_results.append((label, "SKIP", f"Script not found: {script_path.name}"))
            continue
        print(f"  -> Running {label} ({script_path.name}) ...", flush=True)
        proc = subprocess.run(
            cmd,
            cwd=str(repo),
            env=env,
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            last_line = next((ln.strip() for ln in reversed(proc.stdout.splitlines()) if ln.strip()), "OK")
            report.rebuild_results.append((label, "OK", last_line[:110]))
        else:
            err_tail = next((ln.strip() for ln in reversed((proc.stderr or proc.stdout).splitlines()) if ln.strip()), "failed")
            report.rebuild_results.append((label, "FAIL", f"rc={proc.returncode}: {err_tail[:110]}"))
            report.warnings.append(f"Rebuild failed for {label}: {err_tail}")


# ---------------------------------------------------------------------------
# Main Runner & Reporting
# ---------------------------------------------------------------------------

def print_report(repo: Path, mode: str, report: AuditReport) -> None:
    bar = "=" * 86
    print(f"\n{bar}")
    print(f"V-DEM AUDIT REPO CLEANUP (v1.3.5 -> v1.3.6) | MODE: {mode.upper()} | PLATFORM: {platform.system()}")
    print(f"Repo: {repo}")
    print(bar)

    for o in report.outcomes:
        tag = f"[{o.status:12s}]"
        print(f"{tag} ({o.section:6s}) {o.rel_path}: {o.detail}")

    if report.rebuild_results:
        print(f"\n--- Artifact Rebuilds ---")
        for label, status, detail in report.rebuild_results:
            print(f"[{status:12s}] {label}: {detail}")

    if report.warnings:
        print(f"\n--- Notes / Warnings ---")
        for w in report.warnings:
            print(f"  ! {w}")

    print(f"\n{bar}")
    print(
        f"SUMMARY: APPLIED={report.count('APPLIED')} | PENDING={report.count('PENDING')} | "
        f"OK={report.count('OK')} | WARN={report.count('WARN')} | MISSING={report.count('MISSING_FILE')}"
    )
    print(bar)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Tested macOS cleanup patcher (v1.3.5 -> v1.3.6) for ruralhuman/vdem-v16-audit-india."
    )
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--check", action="store_true", help="Dry-run audit only (default; makes zero modifications)")
    grp.add_argument("--apply", action="store_true", help="Apply all Section 1–4 fixes, rebuild HTML/PDFs, and refresh SHA256SUMS.txt")
    ap.add_argument("--repo-dir", type=Path, default=None, help="Path to local vdem-v16-audit-india repository root")
    ap.add_argument("--skip-rebuild", action="store_true", help="With --apply, skip regenerating PNG cards, HTML, and PDFs")
    args = ap.parse_args()

    apply = bool(args.apply)
    mode = "apply" if apply else "check"
    repo = detect_repo_root(args.repo_dir)

    if not (repo / "README.md").exists() or not (repo / "scripts").is_dir():
        print(f"ERROR: '{repo}' does not look like a vdem-v16-audit-india repository root.", file=sys.stderr)
        return 2

    report = AuditReport()
    plan = build_patch_plan()

    # 1. Special structural repairs (corrupted .md, stale overwriter, layer_c CSV)
    handle_corrupted_wp2_md(repo, apply, report)
    handle_stale_overwriter(repo, apply, report)
    handle_layer_c_csv(repo, apply, report)

    # 2. All declarative Section 1–4 text & code rules
    for rel_path, rules in plan.items():
        apply_text_rules(repo, rel_path, rules, apply, report)

    # 3. Verify Section 5 "Do Not Change" invariants
    verify_section5_guards(repo, report)

    # 4. Verify Python syntax for all patched scripts
    verify_python_syntax(repo, list(plan.keys()), report)

    # 5. Pre-rebuild HTML check (in --check) OR rebuild + post-rebuild HTML check (in --apply)
    if apply and not args.skip_rebuild:
        print("\nRebuilding HTML, PNG cards, and PDFs...")
        run_rebuilds(repo, report)
        check_html_leaks(repo, report, phase="post")
    else:
        check_html_leaks(repo, report, phase="audit")

    # 6. Check or refresh SHA256SUMS.txt (+ releases/RELEASE_SHA256SUMS.txt)
    check_or_refresh_sha256sums(repo, apply, report)

    print_report(repo, mode, report)

    if not apply:
        return 1 if (report.count("PENDING") > 0 or report.count("WARN") > 0) else 0
    failed_rebuilds = sum(1 for _, st, _ in report.rebuild_results if st == "FAIL")
    return 1 if (report.count("WARN") > 0 or failed_rebuilds > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
