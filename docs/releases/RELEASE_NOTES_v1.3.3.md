# v1.3.3 — Final Frozen Trilogy Release & Full Visual Explainer Guide

**Release Date:** December 2026  
**Publication:** `mutursprache.de` (ISSN 3056-6541) · **License:** CC BY-SA 4.0

This frozen release bundles the complete **V-Dem Forensic Methodological Audit Trilogy (`v5–v16` & 2017–2026 Democracy Reports)** alongside its newly added **17-page Full Visual Explainer Guide** for non-expert readers, journalists, and policymakers.

---

## Featured Addition: Full Visual Explainer Guide (17 Pages, 14 Charts)

**[`VDem_India_Trilogy_Visual_Explainer_Full.pdf`](https://github.com/ruralhuman/vdem-v16-audit-india/releases/download/v1.3.3/VDem_India_Trilogy_Visual_Explainer_Full.pdf)** — *"Is India Really an 'Autocracy'? A Visual, Plain-English Guide to V-Dem's '#106' Ranking—and What Its Own Public Data Actually Show"*

Designed as a standalone, magazine-grade companion to White Papers I–III, this guide translates our open-science audit of **36 official V-Dem datasets (23.9 GB)**, **824,711 raw expert ratings**, **179 polities**, and **10 Annual Democracy Reports (620 pages, 295,396 words)** into plain English:

- **14 High-DPI Bespoke Charts & Plain-English Analogies:** Covers the core rating paradox (`3/4–4/4` on elections and courts vs. `#106` label), the 28-rank statistical tie band (`#92–#120` 95% span; 25 nations overlapping India's 68% HPD interval), the multiplicative formula cliff (`0.631` additive vs. `0.123` multiplicative), panel attrition (`39 → 16` coders; High Court `Kish N_eff = 2.83`), the South Asian bridge silo (`0/21` cross-regional bridges), the natural-placebo big-country penalty (`r = -0.496` vs. `p = 0.152`), World Bank benchmark divergence, asymmetric global retroactive drift (`50.0%` West vs. `68%–93%` Global South; `25/25` India years revised downward), 4-of-5 Co-PI dissent (`68%` vs. `95%` bounds), the `5.9×` alarmism surge, "The India Effect" (`63.1%`), and the 6-year Popoviciu CSV bug (`v9–v14`).
- **Reader Playbook (Page 15):** Includes a 3-question litmus test for evaluating any global ranking alongside a strict **"You CAN Say / Do NOT Say"** guardrail ledger so readers stay 100% inside what V-Dem's public files verify.
- **Plain-English Glossary & Open Verification (Page 16):** Translates every statistical term (`EDI`, `LDI`, `68% HPD` vs. `95% CI`, Bayesian IRT `*_beta`, `Kish N_eff`, bridge coders, natural placebo, Popoviciu's inequality) with direct repository and SHA-256 verification pointers.

---

## Bundled Release Assets (`v1.3.3`)

All six publication PDFs and the updated cryptographic checksum manifest are attached below:

| File | Description |
| :--- | :--- |
| **`VDem_India_Trilogy_Visual_Explainer_Full.pdf`** | **NEW** — 17-page plain-English visual synthesis of the full trilogy (14 charts, analogies, Reader Playbook & glossary) |
| `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` | **White Paper I** — Single-vintage `v16` forensic audit (India stress test; 6 figures + 14 Appendix A cards) |
| `VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf` | **White Paper II** — Twelve-release `v5–v16` longitudinal audit (36 CSVs / 23.9 GB) |
| `VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf` | **White Paper III** — 179-country global audit & 10-year Democracy Reports forensics (2017–2026; 6 figures + 8 Appendix A cards) |
| `VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf` | **WP1–WP2 Figure Explainers** — Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (11 pages) |
| `VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf` | **WP3 Figure Explainers** — Non-expert walkthrough for WP3 Figs 1–6 (7 pages) |
| `RELEASE_SHA256SUMS.txt` | **Updated Checksums** — SHA-256 manifest covering all six PDF binaries |

---

## Integrity Verification

Download the release PDFs alongside `RELEASE_SHA256SUMS.txt` and verify byte-for-byte integrity locally:

```bash
shasum -a 256 -c RELEASE_SHA256SUMS.txt
```

For full replication scripts, source dataset provenance, and repository-level hashes, see [`REPLICATION.md`](https://github.com/ruralhuman/vdem-v16-audit-india/blob/main/REPLICATION.md), [`docs/notes/SOURCE_DOCUMENTS.md`](https://github.com/ruralhuman/vdem-v16-audit-india/blob/main/docs/notes/SOURCE_DOCUMENTS.md), and [`SHA256SUMS.txt`](https://github.com/ruralhuman/vdem-v16-audit-india/blob/main/SHA256SUMS.txt).