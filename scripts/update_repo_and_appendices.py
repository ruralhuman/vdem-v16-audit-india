#!/usr/bin/env python3
"""Update root README.md repo tree/commands, publish Coder 77283 appendix,
and generate reconciliation sidecars for Grok v16 documents.
"""

from __future__ import annotations

import argparse
from pathlib import Path

CODER_77283_APPENDIX = """# Coder 77283 — Diagnostic Appendix (V-Dem India, `country_id=39`)

> **Reproducibility & Scope:** Supporting methodological appendix (not a standalone headline claim or proof of intentional bias). Values reflect IRT discrimination parameters (`*_beta`, constant per coder-variable-release) and effective-weight concentration diagnostics.

## 1. Identification & Coverage
- **Coder ID:** `77283` (`country_id = 39`, `country_text_id = IND`)
- **Presence:** Coder-level releases `v15` and `v16` (and earlier where columns exist; `coder_beta_summary.csv` reflects `v12–v16` slices where present, with `v15` showing `55` rows in that summary slice vs. `259` rows in the full `v16` India extract).
- **Year coverage:** `1900–2025` (`126` unique years in the `v16` extract).

## 2. Rating History on Key Variables
- **High Court Independence (`v2juhcind`) & Executive Respects Constitution (`v2exrescon`):** `3.0` (`2005–2014`), then `0.0` (`2015–2025`).
- **Free and Fair Elections (`v2elfrfair`):** `3.0` (`2009`), `1.0` (`2014`, `2019`), `0.0` (`2024`). *(Verify election-year coding vs. non-election years before citing `2025`.)*
- **Other notes:** Multiparty elections at `4.0`; media censorship `1.0` (`2015–2022`) then `3.0`; judicial compliance near `3.0` until `2022` then `1.0`; no modern ratings on civil-society repression or freedom of discussion.

## 3. Peer Deviations & Confidence (Extract-Derived Caveat)
- **Peer offsets (`2015–2025`):** Reported in the Grok extract as roughly `-2.0` to `-2.6` on courts/executive (`-1.7` to `-2.4` on executive vs. peer mean). Treat as extract-derived pending an independent local reprint from the exact CSV if byte-level replication is required.
- **Self-reported confidence:** Reported around `0.884` on key institutional items (`2014+`); confidence does not equal IRT reliability.

## 4. Discrimination Parameters (`*_beta`) & Concentration
- **v16 reference values:** `v2juhcind_beta = 0.077`, `v2exrescon_beta = 0.103`, `v2elfrfair_beta = 0.190` (vs. coder `91735` `v2juhcind_beta = 3.185` in `v16`).
- **Framing:** Keep all commentary strictly at IRT discrimination and effective-weight concentration—no manual or intentional down-weighting claim.
"""

GROK_RECONCILIATION_NOTE = """# Cross-Audit Reconciliation Note (Grok v16 `.docx` Files)

The attached Grok v16 documents (`Grokv16-Comprehensive.docx` and `Grokv16-Forensic_Audit_VDem_India.docx`) are archived for cross-model comparison only and require these corrections before citation:

1. **Public `*_beta` columns:** Earlier drafts claimed coder reliability parameters are unpublished/unauditable. Subsequent verification confirmed `*_beta` columns are present in the public coder-level release; the audit critique is scoped to effective-weight concentration.
2. **Release date & deduplication:** V-Dem v16 is a March 2026 release (correcting the December 2025 date header in the forensic `.docx`), and `v11` / `v11.1` coder-level India slices share an identical SHA-256 hash.
3. **Slice & provenance metadata:** Reconcile coder counts (`6,434` rows / `40` coders / `16` in 2025) against exact filter predicates (`country_id`, `historical_date` vs. `year`, and `*_nr` denominators) and attach source CSV SHA-256 hashes.
"""

UPDATED_REPO_TREE = """```text
.
├── README.md                                     # Project overview, setup, and licensing
├── CITATION.cff                                  # Citation metadata manifest
├── PromptGuide.md                                # Gated 6-prompt cross-model replication guide
├── requirements.txt                              # Python package dependencies
├── SHA256SUMS.txt                                # Release artifact checksum manifest
├── releases/
│   ├── RELEASE_SHA256SUMS.txt                    # Release PDF checksum manifest
│   ├── VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf
│   ├── VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf
│   └── VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf
├── docs/
│   ├── coder-77283-diagnostic-appendix.md        # Reconciled Coder 77283 appendix
│   ├── grok-v16-reconciliation-note.md           # Corrections for Grok v16 .docx files
│   ├── cross-version-india-audit.md              # Cross-version v5-v16 longitudinal audit report
│   ├── figure-explainers.md                      # Companion Markdown figure explainers
│   ├── NOTES.md                                  # Workspace & build notes
│   └── cross_version_outputs/
│       ├── archive_full_inventory.csv            # 36-CSV archive inventory
│       ├── header_inventory.csv                  # 37-release header & column audit
│       ├── india_anchor_matrix.csv               # 62 anchor-year transition & HPD checks
│       ├── india_component_decomp.csv            # Sub-component decomposition of major jumps
│       └── india_retroactive_drift.csv           # 2000-2025 retroactive drift series
├── scripts/
│   ├── audit_vdem_cross_version_india.py         # Layer A/C cross-version v5-v16 audit script
│   ├── audit_vdem_coder_level_v9_v16.py          # Layer B chunked v9-v16 coder-level audit
│   ├── audit_vdem_v16.py                         # Baseline CY audit, HPD overlap, counterfactuals & peers
│   ├── audit_vdem_v16_deep.py                    # Population-scale correlations, benchmarks & low-coder audit
│   ├── audit_vdem_coder_level.py                 # Chunked coder-level extract, turnover & LOCO leverage
│   ├── audit_vdem_coder_cohorts_confidence.py    # Cohort classification, bridge footprint & confidence audit
│   ├── audit_vdem_beta_weights.py                # IRT *_beta reliability weights & focus-5 dossiers
│   ├── vdem_v5_v16_audit.py                      # Recursive v5-v16 inventory, drift, HPD & beta audit
│   ├── reconcile_audit_nuances.py                # HPD scoping, v11.1 dupe flagging & README policy sync
│   └── update_repo_and_appendices.py             # README tree/command sync & appendix generator
├── outputs/
│   ├── audit_summary.json                        # Raw v5-v16 scan & SHA-256 duplicate log
│   ├── audit_summary_clean.json                  # Deduplicated manifest & v5-baseline summary
│   ├── inventory_manifest.csv                    # Raw 36-member archive inventory
│   ├── inventory_manifest_clean.csv              # Manifest with slice_tier & duplicate_of flags
│   ├── coder_beta_summary.csv                    # Per-coder-version *_beta constancy summary
│   ├── cy_hpd_breaches.csv                       # Consecutive-version HPD breach counts
│   ├── cy_retroactive_drift.csv                  # Overlapping-year drift vs. earliest release
│   ├── india_coder_level_v9_v16_summary.csv      # v9-v16 coder panel & *_conf summary
│   ├── india_coder_level_yearly_counts.csv       # Yearly India coder-date counts
│   ├── india_coder_level_indicator_spread.csv    # 1789-2025 spread (1789-1799: 2 indicators, v9-v16)
│   ├── india_coder_level_2012_2025.csv           # v16 modern India coder-level extract
│   ├── india_2010_2025_audit.csv                 # 2010-2025 India trajectory audit
│   ├── india_2010_2025_benchmarks.csv            # External benchmark comparisons
│   ├── india_unconverged_v16_audit.csv           # 23 unconverged v16 variables
│   ├── vdem_2025_global_low_coder_audit.csv      # Global nr <= 3 / nr < 5 audit
│   ├── vdem_2025_peers_85_115.csv                # Ranks 85-115 peer table
│   ├── vdem_2025_top15_populous.csv              # Top-15 populous countries export
│   └── layer_c_other_check.csv                   # Legacy archive delimiter & schema check
└── images/
    └── README.md                                 # Descriptions & provenance for all figures
```"""


def replace_section(text: str, start_marker: str, end_marker: str, replacement: str) -> str:
    start = text.find(start_marker)
    if start == -1:
        return text
    end = text.find(end_marker, start + len(start_marker))
    if end == -1:
        return text
    return text[:start] + replacement + text[end:]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    args = parser.parse_args()

    docs = args.repo_root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "coder-77283-diagnostic-appendix.md").write_text(CODER_77283_APPENDIX, encoding="utf-8")
    (docs / "grok-v16-reconciliation-note.md").write_text(GROK_RECONCILIATION_NOTE, encoding="utf-8")

    readme_path = args.repo_root / "README.md"
    readme = readme_path.read_text(encoding="utf-8")

    readme = replace_section(readme, "## Repository Structure\n\n```text\n.", "\n\n> Private local run logs", "## Repository Structure\n\n" + UPDATED_REPO_TREE)

    quick_start_addition = (
        "\n# Reconcile v5-v16 inventory, HPD scoping, and v11.1 deduplication\n"
        "python3 scripts/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs\n"
        "python3 scripts/reconcile_audit_nuances.py --outputs-dir ./outputs --readme ./README.md\n"
    )
    target = "--out-dir ./docs/cross_version_outputs\n```"
    if target in readme and "reconcile_audit_nuances.py --outputs-dir" not in readme:
        readme = readme.replace(target, "--out-dir ./docs/cross_version_outputs" + quick_start_addition + "```", 1)

    readme = readme.replace("0/62", "419/25,071 overall; 0/1,402 on v2x_polyarchy from v11.0+")
    readme_path.write_text(readme, encoding="utf-8")
    print("Updated README.md and wrote docs/ appendices.")


if __name__ == "__main__":
    main()
