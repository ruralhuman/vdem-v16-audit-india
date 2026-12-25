# V-Dem v16 Forensic Methodological Audit (India Stress Test)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/)

Open-science replication repository for the methodological audit of the **Varieties of Democracy (V-Dem) v16** release (March 2026; DOI: `10.23696/vdemds26`), using the **Republic of India (`country_id == 39`)** as a stress test and providing a gated prompt workflow for cross-model LLM comparison against **Google Gemini 4 Neon**.

- **Companion Article:** [India Ranked #106? Why V-Dem's Democracy Score Fails Basic Measurement Science](https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/) (*mutursprache.de*, ISSN `3056-6541`)
- **Published White Paper (57-page PDF):** `VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf` (host/release separately or via GitHub Releases if large)

## Repository Structure

```text
.
├── README.md                              # Project overview, setup, and licensing
├── PromptGuide.md                         # Gated 6-prompt cross-model replication guide
├── audit_vdem_v16.py                      # Baseline CY audit, HPD overlap, counterfactuals & peers
├── audit_vdem_v16_deep.py                 # Population-scale correlations, benchmarks & low-coder audit
├── audit_vdem_coder_level.py              # Chunked coder-level extract, turnover & LOCO leverage
├── audit_vdem_coder_cohorts_confidence.py # Cohort classification, bridge footprint & confidence audit
└── audit_vdem_beta_weights.py             # IRT *_beta reliability weights & focus-5 dossiers
```

## Exact Source Version & Data Handling

To ensure everyone tests against the same version of the underlying records without bloating Git history with multi-hundred-MB archives:

1. **V-Dem v16 Country-Year (`Full+Others`):** March 2026 release (`V-Dem-CY-Full+Others-v16.csv`, DOI: `10.23696/vdemds26`).
2. **V-Dem v16 Coder-Level Archive:** March 2026 release (`Coder-Level-Dataset-v16.csv` or `.zip`).
3. **Reference Manuals:** `codebook_v16.pdf`, `methodology_v16.pdf`, `countryunit_v16.pdf`, `Organization_Management_v16.pdf`, `structureofaggregation_v16.pdf`, `cautionary_notes.pdf`, `whats_new.pdf`, and `suggested_citation.pdf`.
4. **Checksum Pinning (Recommended):** After downloading from V-Dem, publish a `SHA256SUMS.txt` file (or attach it to a GitHub Release) so replicators can verify byte-for-byte parity before running scripts.

## Quick Start

```bash
mkdir -p ~/v-dem-audit && cd ~/v-dem-audit
# Place the V-Dem v16 CSV/ZIP files and reference PDFs here, then copy the repo scripts in.

python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scipy statsmodels matplotlib

python3 audit_vdem_v16.py
python3 audit_vdem_v16_deep.py
python3 audit_vdem_coder_level.py
python3 audit_vdem_coder_cohorts_confidence.py
python3 audit_vdem_beta_weights.py
```

## Cross-Model LLM Benchmarking

See [`PromptGuide.md`](./PromptGuide.md) for the full six-step gated prompt sequence, baseline **Google Gemini 4 Neon** checkpoints, known script edge cases, and a three-layer rubric (script/metric checksums, rank vs. regime-label interpretation, and counterargument handling) for comparing Claude, GPT, open-weight models, or local coding agents.

## AI Transparency & Citation

This audit pipeline and white paper were directed, executed locally against official V-Dem v16 files, and verified by **Ajay Kumar** using **Google Gemini 4 Neon** (Google, 2026).

```bibtex
@report{Kumar2026VDemAudit,
  author      = {Kumar, Ajay},
  title       = {Measuring Democracy at Scale or Modeling Expert Consensus? A Forensic Methodological Audit of the Varieties of Democracy (V-Dem) v16 Dataset, Measurement Model, and Expert-Coding Pipeline Using India as a Stress Test},
  type        = {techreport},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12},
  url         = {https://mutursprache.de/2026/india-ranked-106-why-v-dems-democracy-score-fails-basic-measurement-science/},
  note        = {Open-Science Audit White Paper; licensed under CC BY-SA 4.0; conducted with Google Gemini 4 Neon}
}
```

## License & Attribution

Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**, matching V-Dem's ShareAlike obligation. When adapting or redistributing derivative works, attribute both the V-Dem Institute (Coppedge et al., 2026; DOI: `10.23696/vdemds26`) and Ajay Kumar (2026), note modifications, and keep the CC BY-SA 4.0 license.

> Canonical workspace: `/Volumes/4tbSuperDrive/v-dem-workspace/vdem-github-repo` (iCloud mirror removed; archive checksums in `vdem-archive/SHA256SUMS.txt`).
