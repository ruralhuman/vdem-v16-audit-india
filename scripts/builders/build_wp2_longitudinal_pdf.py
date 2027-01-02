#!/usr/bin/env python3
"""
Standalone WeasyPrint Builder — White Paper II (Full Publication Edition, ~20 pp.)
Generates: releases/VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf

Restores the complete 19-page depth of the original White Paper II manuscript—cover metadata
table, AI transparency & CC BY-SA 4.0 notices, full Abstract, Sections 1–12 (including Table 2.1,
Table 3.1, Table 4.1, Section 4.1, Table 4.2, Table 5.1, Table 6.1, cleanly sorted Table 7.1,
Table 9.1 Inoculation Matrix, Five Reform Proposals, Replication Protocol, Academic References
& BibTeX), and the complete Appendix A (Intro, Editorial Taxonomy Caveat, refreshed 6-panel
poster, all 6 full Metaphor + 3-Bullet walkthroughs, and Finale Takeaway)—while integrating
EVERY v1.3.4 / v1.3.5 hardened correction:
  * Canonical HPD scope: 33 deduplicated rows in india_anchor_matrix.csv and 0/1,402 step
    breaches on v2x_polyarchy (>= v11.0; 468/26,223 = 1.78% across all indicators v5–v16)
  * Refreshed 300-DPI crimson/navy figures (wp2_fig1, wp2_fig2, wp2_fig3 [1900–2025 deduped v16])
    and refreshed v1.3.4 six-panel Appendix A poster (wp2_flaws_six_panel_20261224.jpeg)
  * Reconciled coder confidence (~0.8005 all-year focus mean / ~0.89 WP3 v16 4-indicator panel)
    against post-2014 inter-coder SD (1.30–1.40 approaching 1975–77 Emergency highs of 1.73–1.77)
  * Explicit v6 sep=";" AND decimal="," documentation in Layer C
  * Clean relative ./ repository paths and SHA256SUMS.txt verification in Sections 4 & 11

Usage:
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/builders/build_wp2_longitudinal_pdf.py
  python3 scripts/builders/build_wp2_longitudinal_pdf.py --emit-html docs/papers/wp2-longitudinal-full-v1.3.6.html
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import weasyprint
from pypdf import PdfReader

REPO = Path(__file__).resolve().parents[2]
IMG = REPO / "images"
OUT_PDF = REPO / "releases" / "VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf"


def img_uri(name: str) -> str:
    for sub in ("", "wp2", "wp1", "wp3", "dr_forensics", "cross_study", "covers"):
        cand = (IMG / sub / name) if sub else (IMG / name)
        if cand.exists():
            return cand.as_uri()
    raise FileNotFoundError(f"Missing required image: {IMG / name}")


CSS = """
@page {
    size: A4 portrait;
    margin: 15mm 14mm 16mm 14mm;
    @bottom-left {
        content: "mutursprache.de (ISSN 3056-6541) · Open-Science White Paper II (V-Dem v5–v16 Longitudinal Audit · v1.4.0)";
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.0pt;
        color: #5A6778;
        border-top: 0.6pt solid #CBD5E1;
        padding-top: 4pt;
        width: 84%;
    }
    @bottom-right {
        content: "Page " counter(page) " of " counter(pages);
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.0pt;
        font-weight: bold;
        color: #1B365D;
        border-top: 0.6pt solid #CBD5E1;
        padding-top: 4pt;
        width: 16%;
        text-align: right;
    }
}
body {
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 9.0pt;
    line-height: 1.48;
    color: #1A2332;
    margin: 0;
}
.kicker {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.8pt;
    font-weight: bold;
    letter-spacing: 0.08em;
    color: #9E2A2B;
    text-transform: uppercase;
    margin-bottom: 5pt;
}
h1 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 18pt;
    line-height: 1.18;
    color: #1B365D;
    border-bottom: 2.4pt solid #1B365D;
    padding-bottom: 7pt;
    margin: 0 0 7pt 0;
}
.subtitle {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.4pt;
    color: #334155;
    line-height: 1.4;
    margin-bottom: 7pt;
}
.byline {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 8.4pt;
    color: #1B365D;
    font-weight: bold;
    margin-bottom: 10pt;
}
h2 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 12.2pt;
    color: #1B365D;
    border-left: 3.8pt solid #9E2A2B;
    padding-left: 8pt;
    margin: 14pt 0 6pt 0;
    page-break-after: avoid;
}
h3 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.8pt;
    color: #9E2A2B;
    margin: 10pt 0 4pt 0;
    page-break-after: avoid;
}
p { margin: 0 0 6.5pt 0; text-align: justify; }
ul, ol { margin: 3pt 0 7pt 16pt; padding: 0; }
li { margin-bottom: 3.5pt; text-align: justify; }
.meta-tbl { width: 100%; border-collapse: collapse; margin: 6pt 0 10pt 0; font-family: "DejaVu Sans", Arial, sans-serif; font-size: 7.7pt; }
.meta-tbl th { width: 25%; background: #F1F5F9; color: #1B365D; font-weight: bold; text-align: left; padding: 4.5pt 6pt; border: 0.5pt solid #CBD5E1; }
.meta-tbl td { background: #FFFFFF; color: #1A2332; padding: 4.5pt 6pt; border: 0.5pt solid #CBD5E1; line-height: 1.35; }
.notice-box, .key-box, .license-box {
    background: #F4F7FB;
    border: 0.6pt solid #CBD5E1;
    border-left: 3.8pt solid #1B365D;
    border-radius: 3pt;
    padding: 7.5pt 10pt;
    margin: 8pt 0;
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.9pt;
    line-height: 1.40;
    page-break-inside: avoid;
}
.key-box { border-left-color: #9E2A2B; background: #FDF4F4; }
.license-box { border-left-color: #2B6CB0; background: #F8FAFC; }
.box-title { font-weight: bold; color: #1B365D; text-transform: uppercase; font-size: 7.4pt; letter-spacing: 0.05em; margin-bottom: 3pt; }
.key-box .box-title { color: #9E2A2B; }
.tbl-cap {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 8.0pt;
    font-weight: bold;
    color: #1B365D;
    margin: 8pt 0 3pt 0;
    page-break-after: avoid;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 3pt 0 9pt 0;
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.2pt;
    line-height: 1.32;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
    background: #1B365D;
    color: #FFFFFF;
    text-align: left;
    padding: 4pt 4.5pt;
    border: 0.45pt solid #1B365D;
}
td {
    padding: 3.6pt 4.5pt;
    border: 0.45pt solid #CBD5E1;
    vertical-align: top;
}
tbody tr:nth-child(even) { background: #F8FAFC; }
tr.hi-row td { background: #FEF2F2; }
.num { text-align: right; white-space: nowrap; }
code, pre {
    font-family: "DejaVu Sans Mono", Menlo, monospace;
    font-size: 7.3pt;
}
code { background: #EEF2F7; padding: 0.5pt 2pt; border-radius: 2pt; color: #1B365D; }
pre {
    background: #F4F7FB;
    border: 0.5pt solid #CBD5E1;
    border-left: 3.2pt solid #1B365D;
    padding: 7pt 9pt;
    white-space: pre-wrap;
    line-height: 1.38;
    page-break-inside: avoid;
}
figure {
    margin: 8pt 0 10pt 0;
    padding: 5pt;
    border: 0.5pt solid #CBD5E1;
    background: #FFFFFF;
    page-break-inside: avoid;
}
figure img {
    display: block;
    max-width: 100%;
    max-height: 102mm;
    width: auto;
    height: auto;
    margin: 0 auto 4pt auto;
}
figure.poster-fig img { max-height: 222mm; }
figcaption {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #334155;
    border-top: 0.5pt solid #E2E8F0;
    padding-top: 3.5pt;
    line-height: 1.34;
}
.app-banner {
    background: #1B365D;
    color: #FFFFFF;
    padding: 10pt 12pt;
    border-radius: 3pt;
    margin-bottom: 10pt;
}
.app-banner .app-k { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 7.8pt; letter-spacing: 0.08em; color: #FBD38D; text-transform: uppercase; font-weight: bold; }
.app-banner .app-t { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 14.5pt; font-weight: bold; margin-top: 3pt; }
.pat-block { margin: 8pt 0 10pt 0; page-break-inside: avoid; }
.page-break { page-break-before: always; break-before: page; }
"""


def build_html() -> str:
    fig1 = img_uri("wp2_fig1_india_country_year_drift.png")
    fig2 = img_uri("wp2_fig2_india_component_decomp.png")
    fig3 = img_uri("wp2_fig3_india_coder_spread.png")
    poster = img_uri("wp2_flaws_six_panel_20261224.jpeg")

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<div class="kicker">Comparative Political Methodology &middot; Open-Science Audit White Paper II &middot; Release v1.4.0 (Full Edition)</div>
<h1>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</h1>
<div class="subtitle">Second White Paper: What Changed Beyond the v16 Snapshot — Retroactive Revision Drift, Sub-Component Decomposition, Multi-Release Coder Forensics (v9–v16), Archive Schema Integrity, and Evaluation Methodology Using India as a Stress Test</div>
<div class="byline">By Ajay Kumar &nbsp;&middot;&nbsp; Independent Researcher, Münster, Germany &nbsp;&middot;&nbsp; mutursprache.de (ISSN 3056-6541) &nbsp;&middot;&nbsp; CC BY-SA 4.0</div>

<table class="meta-tbl">
  <tbody>
    <tr><th>Author:</th><td>Ajay Kumar (Independent Researcher, Münster, Germany — <i>mutursprache</i>, ISSN 3056-6541)</td></tr>
    <tr><th>Series &amp; Release Date:</th><td>Second White Paper (White Paper II) — December 24, 2026 (Companion to White Paper I, <code>v16</code> Single-Release Audit, Dec 23, 2026; hardened full rebuild: <b>Release v1.4.0</b>, January 2027)</td></tr>
    <tr><th>Audited Archive Scope:</th><td>Complete official multi-version V-Dem archive <code>v5</code> through <code>v16</code> (2015–2026): 36 CSV files (23,889.2 MB / ~23.9 GB) across Core (8), Full+Others (9), Legacy/Other (10), and Coder-Level <code>v9–v16</code> (9) releases</td></tr>
    <tr><th>Focal Empirical Case:</th><td>Republic of India (V-Dem <code>country_id = 39</code>, <code>country_text_id = IND</code>; fixed historical calendar years 2000–2025 across 12 annual V-Dem vintages)</td></tr>
    <tr><th>Replication Repository:</th><td>https://github.com/ruralhuman/vdem-v16-audit-india (Release <b><code>v1.4.0</code></b>; archival baseline commit <code>d797f50</code>; verified via <code>SHA256SUMS.txt</code>)</td></tr>
    <tr><th>Open License:</th><td>Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) — matching and respecting the V-Dem Institute’s dataset license</td></tr>
  </tbody>
</table>

<div class="notice-box">
  <div class="box-title">Methodological Transparency &amp; AI Assistance Disclaimer</div>
  This Second White Paper—including multi-version archive ingestion engineering, SHA-256 verification, three-layer Python audit scripting across 36 CSV releases (23.9 GB), chunked coder-level streaming across <code>v9–v16</code> (14.9 GB), empirical debugging, 300-DPI figure generation, and manuscript drafting—was directed, executed locally against official V-Dem archives, and verified by Ajay Kumar using Google Gemini. Every revision delta, anchor-year rank, sub-component decomposition, coder count, confidence percentile (<code>*_conf</code>), and figure in this paper is directly reproducible from V-Dem’s publicly archived CSV releases using the open scripts in <code>scripts/</code>.
</div>

<div class="license-box">
  <div class="box-title">License Compliance &amp; Open-Science Attribution Notice (CC BY-SA 4.0)</div>
  The Varieties of Democracy (V-Dem) datasets are published by the V-Dem Institute, University of Gothenburg, under the Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) license. In full respect of V-Dem’s open-data license and ShareAlike requirement, this analytical work by Ajay Kumar, together with its derivative summary tables, visualizations, and replication scripts, is likewise licensed under CC BY-SA 4.0. Attribute both the V-Dem Institute (Coppedge et al., 2015–2026; Pemstein et al., 2026) and the author (Kumar, 2026b).
</div>

<div class="page-break"></div>
<h2>Abstract</h2>
<p>Our First White Paper (Kumar, 2026a) audited a single snapshot of the Varieties of Democracy project—Version 16 (March 2026)—documenting fourteen structural vulnerabilities in V-Dem’s minimum coder floors, selective panel attrition, South Asian calibration isolation, inverted Bayesian IRT reliability weights (<code>*_beta</code>), population-scale survey rubrics, and multiplicative aggregation cliffs. However, a single-release audit cannot answer a foundational longitudinal question: <i>When V-Dem re-estimates its entire historical time series back to 1789 on every annual release, does it revise the past symmetrically as new information arrives, or does it systematically push India’s historical scores downward?</i></p>
<p>This Second White Paper answers that question by auditing 36 official V-Dem CSV archives spanning twelve annual releases (<code>v5</code> through <code>v16</code>; 23,889.2 MB / ~23.9 GB) through a reproducible three-layer Python pipeline (Layer A Country-Year drift and decomposition; Layer B chunked <code>v9–v16</code> coder-level forensics; Layer C legacy schema inspection) using the Republic of India (<code>country_id = 39</code>) as a stress test. <b>First</b>, we document exactly what changed relative to White Paper I across data scope, analytical design, empirical findings, and replication engineering. <b>Second</b>, holding historical calendar years constant across releases, we prove <b>100% unidirectional retroactive downward drift</b>: <b>25 of 25 overlapping years (2000–2024)</b> were revised downward between their earliest archive release and <code>v16</code> (mean <code>v16 &minus; earliest = &minus;0.0453</code>; deepest trough <code>&minus;0.1244</code> for 2016 vs. <code>v7.0</code>), while a fixed-vintage control against <code>v10</code> (2000–2019) confirms <b>19 of 20 years</b> shifted downward (mean <code>&minus;0.0401</code>; only 2011 shifted +0.0020). Across canonical deduplicated anchor-year checks (33 rows in <code>india_anchor_matrix.csv</code> across 2014, 2019, 2020, 2022, and 2024) and all <b>1,402</b> consecutive <code>v2x_polyarchy</code> step checks from <code>v11.0+</code>, <b>zero</b> single-step revisions breached the prior release’s 68% Highest Posterior Density (HPD) interval (while 468/26,223 = 1.78% breached across all indicators <code>v5–v16</code>)—yet cumulative “silent revisionism” pushed India’s fixed 2014 rank down 14 places (#59/174 in <code>v7.1</code> to #73/179 in <code>v16</code>) and pulled fixed 2019 across V-Dem’s binary 0.50 cutoff (0.5070 in <code>v10</code> to 0.4300 in <code>v16</code>). <b>Third</b>, sub-component decomposition proves that factual anchors (<code>v2x_elecoff = 0.996</code>, <code>v2x_suffr = 1.000</code>) moved exactly <code>0.0000</code> across every major transition; 100% of retroactive drift originated in subjective expert-coded pillars. <b>Fourth</b>, streaming 14.9 GB of raw coder-level archives (<code>v9–v16</code>) exposes a <b>Confidence–Polarization Paradox</b>: raw coder files contain no global reliability column (shipping 511 <code>*_conf</code> columns instead), and India experts’ mean focus confidence climbed from 0.7848 (<code>v9</code>) to 0.8005 (<code>v16</code>; median 0.80; ~0.89 across the WP3 <code>v16</code> 4-indicator panel) even as post-2014 inter-coder standard deviation in the deduplicated <code>v16</code> coder archive surged to <b>1.30–1.40</b>, approaching 1975–1977 Emergency highs (1.73–1.77). <b>Finally</b>, Layer C uncovers legacy archive packaging defects (semicolon-delimited <code>v6</code> CSVs with European decimal commas, misnamed <code>v5</code> bundles, and byte-identical <code>v11/v11.1</code> India coder slices). We conclude with a longitudinal inoculation matrix, five targeted reform proposals, a complete replication protocol, and a plain-English companion appendix (Appendix A).</p>

<h2>1. Introduction: Why a Single-Release Audit Is Not Enough</h2>
<p>In White Paper I (Kumar, 2026a), we audited V-Dem Version 16 (March 2026) as a self-contained statistical release. That cross-sectional forensic audit demonstrated how V-Dem’s <code>v16</code> Country-Year file, raw <code>v16</code> Coder-Level dataset, and seven technical manuals contain fourteen interlocking defects that compress V-Dem’s own 3/4–4/4 electoral and constitutional ratings for India into Rank #106/179 (“Electoral Autocracy”).</p>
<p>Yet V-Dem is not a static historical ledger where past entries are sealed once published. Every March, V-Dem re-runs its Bayesian Item Response Theory (IRT) measurement model across the entire historical time series back to 1789, incorporating newly recruited experts, retrospective edits made by returning coders through a survey interface that explicitly invites historical revision, and periodic changes to model priors—such as <code>v16</code>’s shift from a Uniform U(&minus;6, 6) prior to a Normal N(0, 6) prior on universal thresholds (Pemstein et al., 2026).</p>
<p>This architecture raises a fundamental empirical question that White Paper I could only flag as a conceptual risk under Flaw #10 (static-ruler assumption and hindsight UI, citing Little &amp; Meng, 2024): <i>When we hold historical calendar years constant and track how V-Dem scores the exact same past year across twelve consecutive annual releases (v5 through v16), do historical scores remain stable—or does V-Dem retroactively rewrite India’s past downward?</i> Answering that question required scaling from a 2-file <code>v16</code> snapshot (~2.2 GB) to a full 36-file multi-version archive (~23.9 GB) and engineering a three-layer forensic pipeline.</p>

<h2>2. What Changed Compared to White Paper I (v16-Only Snapshot)</h2>
<p>To give researchers and peer reviewers complete transparency on how this Second White Paper extends and differs from White Paper I, Table 2.1 maps every substantive shift across data scope, analytical questions, empirical findings, coder-level reliability metrics, archive forensics, and visual deliverables.</p>

<div class="tbl-cap">Table 2.1: Comprehensive Comparison — White Paper I (v16-Only Snapshot) vs. White Paper II (v5–v16 Longitudinal Audit · v1.3.6)</div>
<table>
  <thead>
    <tr><th style="width:19%;">Audit Dimension</th><th style="width:39%;">White Paper I (v16-Only Snapshot, Dec 23, 2026)</th><th style="width:42%;">White Paper II (v5–v16 Longitudinal Audit, Dec 24 / v1.4.0)</th></tr>
  </thead>
  <tbody>
    <tr><td><b>Dataset Scope &amp; Volume</b></td><td>2 primary CSVs from a single release: <code>V-Dem-CY-Full+Others-v16.csv</code> (406 MB) and <code>Coder-Level-Dataset-v16.csv</code> (~1.78 GB), plus 7 <code>v16</code> PDF manuals.</td><td>36 official CSVs totaling 23,889.2 MB (~23.9 GB) across 12 releases (<code>v5–v16</code>): 9 Coder-Level (14.9 GB), 8 Core (1.7 GB), 9 Full+Others (3.2 GB), and 10 Legacy/Other (4.1 GB), 100% SHA-256 verified.</td></tr>
    <tr><td><b>Core Analytical Question</b></td><td>Cross-sectional &amp; single-vintage validity: Why does <code>v16</code> rank India #106 (“Electoral Autocracy”) despite 3/4–4/4 electoral and court ratings?</td><td>Cross-version longitudinal stability: Holding past years constant across <code>v5–v16</code>, how much of India’s trajectory reflects retroactive downward drift, panel churn, and release-to-release re-estimation?</td></tr>
    <tr><td><b>Time-Series Revision Analysis</b></td><td>Flagged hindsight UI revisions and static-ruler bias conceptually (Flaw #10) using Little &amp; Meng (2024), without measuring actual cross-version deltas.</td><td>Quantifies exact release-to-release drift (Layer A): <b>25 of 25</b> overlapping years (2000–2024) revised downward (mean &minus;0.0453; trough &minus;0.1244 for 2016 vs. <code>v7.0</code>); <b>19 of 20</b> years downward vs. fixed <code>v10</code> (mean &minus;0.0401).</td></tr>
    <tr><td><b>Uncertainty Band Behavior</b></td><td>Audited cross-country 68% HPD overlap in 2025 (28-rank statistical tie band covering 25 nations, Ranks #92–#119).</td><td>Audited cross-version 68% HPD breaches across 33 canonical deduplicated anchor-year rows (2014, 2019, 2020, 2022, 2024) and <b>0 of 1,402</b> consecutive <code>v2x_polyarchy</code> steps (<code>&ge;v11.0</code>; 468/26,223 = 1.78% across all indicators <code>v5–v16</code>)—proving cumulative drift happens silently inside error bands.</td></tr>
    <tr><td><b>Sub-Component Decomposition</b></td><td>Decomposed 2025 static scores via counterfactual linear re-aggregation (<code>v2x_api = 0.631</code> vs. <code>v2x_mpi = 0.123</code>).</td><td>Decomposed the three largest retroactive jumps (2014 <code>v12&rarr;v13</code>, 2020 <code>v11.1&rarr;v12</code>, 2024 <code>v15&rarr;v16</code>): factual anchors moved <code>0.0000</code>; 100% of drift came from subjective expert pillars (including opposing-sign 2020 revisions).</td></tr>
    <tr><td><b>Coder-Level Forensics &amp; Reliability</b></td><td>Audited 39 active India coders in <code>v16</code> only (2012–2025): selective attrition, South Asian Silo, Kish <i>N</i><sub>eff</sub> = 2.83 (2.10 &beta;&sup2;), and inverted <code>*_beta</code> weights.</td><td>Streamed 9 Coder-Level releases (<code>v9–v16</code>, 14.9 GB, deduplicated <code>v11/v11.1</code>) filtered by <code>country_id = 39</code>: tracked <code>v13</code> peak (+62.8% rows to 7,211; +46.9% unique coders 32 &rarr; 47) coinciding with steepest 2014 drop; proved raw coder CSVs ship 511 <code>*_conf</code> metrics (mean 0.7848 &rarr; 0.8005; ~0.89 in WP3 4-indicator 2025 panel) alongside surging post-2014 inter-coder SD (1.30–1.40).</td></tr>
    <tr><td><b>Archive &amp; Schema Forensics (Layer C)</b></td><td>Documented <code>v16</code> PDF manual QC slips (<code>v2x_lidem_stock</code> typo, 68% vs. 70% HPD conflict, ghost Appendix F, BFA Heywood cases).</td><td>Documented historical archive engineering defects: semicolon-delimited <code>V-Dem-DS-CY+Others-v6.csv</code> (458.9 MB, also using European decimal commas <code>decimal=","</code>), <code>CSV_4.zip</code> unpacking <code>v5</code>, byte-identical <code>v11/v11.1</code> coder slices, and <code>historical_date</code> vs. <code>year</code> schema shifts.</td></tr>
    <tr><td><b>Visual Evidence &amp; Artifacts</b></td><td>6 <code>v16</code> figures + 14-plate Appendix A.</td><td>3 refreshed 300-DPI crimson/navy longitudinal publication figures (retroactive drift 2000–2024, sub-component deltas, 1900–2025 deduplicated <code>v16</code> inter-coder SD) + updated <code>v1.3.4</code> 6-panel companion graphic.</td></tr>
  </tbody>
</table>

<div class="key-box">
  <div class="box-title">Key Takeaway: What Remains Unchanged vs. What Is Newly Proven</div>
  <b>Unchanged:</b> Every cross-sectional <code>v16</code> finding from White Paper I (minimum coder floor breaches, 48.2% attrition, South Asian Silo, Kish <i>N</i><sub>eff</sub> = 2.83 / 2.10 &beta;&sup2;, population-scale placebo test, multiplicative cliff, and WGI divergence) remains fully intact.<br>
  <b>Newly Proven:</b> White Paper II adds a vertical longitudinal dimension that single-release critiques cannot observe—demonstrating that V-Dem’s published historical series for India is not a stable record of the past, but a moving target revised downward in <b>25 of 25 overlapping years from 2000 to 2024</b> purely through release-to-release re-estimation.
</div>

<h2>3. Master Inventory of Longitudinal Findings &amp; Structural Flaws (v5–v16)</h2>
<p>While White Paper I cataloged fourteen cross-sectional <code>v16</code> flaws, our multi-version audit organizes its empirical evidence across three analytical layers (Layers A, B, and C). For clarity and public communication, Table 3.1 synthesizes the six core longitudinal patterns uncovered across <code>v5–v16</code> and maps each to its exact analytical layer and verified hardened <code>v1.4.0</code> evidence.</p>

<div class="tbl-cap">Table 3.1: Master Inventory of Longitudinal Findings &amp; Structural Vulnerabilities (V-Dem v5–v16)</div>
<table>
  <thead>
    <tr><th style="width:4%;">#</th><th style="width:20%;">Longitudinal Pattern / Flaw</th><th style="width:9%;">Layer</th><th style="width:37%;">Verified Empirical Evidence (v5–v16 · v1.4.0)</th><th style="width:30%;">Direct Impact on India’s Historical Record</th></tr>
  </thead>
  <tbody>
    <tr><td><b>1</b></td><td><b>Unidirectional Retroactive Downward Drift</b></td><td>Layer A</td><td>25 of 25 overlapping years (2000–2024) revised downward between earliest release and <code>v16</code> (mean &minus;0.0453; trough &minus;0.1244 in 2016 vs. <code>v7.0</code>). Fixed-vintage <code>v10</code> control: 19/20 negative (mean &minus;0.0401).</td><td>Historical baselines shrink across releases; longitudinal “backsliding” slopes depend heavily on which V-Dem vintage a researcher downloads.</td></tr>
    <tr><td><b>2</b></td><td><b>Silent Revisionism Inside 68% HPD Error Bands</b></td><td>Layer A</td><td>Across 33 canonical deduplicated anchor-year rows (2014, 2019, 2020, 2022, 2024) and <b>0 of 1,402</b> consecutive <code>v2x_polyarchy</code> checks (<code>&ge;v11.0</code>), zero steps breached the prior release’s 68% HPD interval (468/26,223 = 1.78% across all indicators <code>v5–v16</code>).</td><td>No annual alarm triggers, yet cumulative drift pushed fixed 2014 down 14 ranks (#59/174 &rarr; #73/179) and pulled fixed 2019 below the 0.50 cutoff (0.507 &rarr; 0.430).</td></tr>
    <tr><td><b>3</b></td><td><b>Subjective Drift vs. Frozen Factual Anchors</b></td><td>Layer A</td><td>Across the 3 largest single-step jumps (2014 <code>v12&rarr;v13</code>, 2020 <code>v11.1&rarr;v12</code>, 2024 <code>v15&rarr;v16</code>), factual pillars (<code>v2x_suffr</code>, <code>v2x_elecoff</code>) moved exactly <code>0.0000</code>.</td><td>100% of retroactive drift originated in subjective expert-coded pillars (led by Media/Expression &minus;0.0430 and Clean Elections &minus;0.0417), including opposing-sign 2020 shifts.</td></tr>
    <tr><td><b>4</b></td><td><b>The Confidence–Polarization Paradox</b></td><td>Layer B</td><td>Raw coder CSVs lack a global reliability column (shipping 511 <code>*_conf</code> columns). Mean focus confidence rose 0.7848 (<code>v9</code>) &rarr; 0.8005 (<code>v16</code>; ~0.89 in WP3 4-indicator 2025 panel) while post-2014 deduplicated <code>v16</code> inter-coder SD surged to <b>1.30–1.40</b>.</td><td>Experts became simultaneously confident individually and deeply polarized collectively—approaching disagreement levels last seen during the 1975–1977 Emergency (1.73–1.77).</td></tr>
    <tr><td><b>5</b></td><td><b>Synchronized Panel Churn &amp; Cohort Surges</b></td><td>Layer B</td><td>India coder-date rows jumped <b>+62.8%</b> in <code>v13</code> (4,430 &rarr; 7,211) and unique coders jumped <b>+46.9%</b> (32 &rarr; 47; 15.99 coders/yr) before contracting back to 40 coders in <code>v14–v16</code>.</td><td>The <code>v12&rarr;v13</code> recruitment wave coincided directly with India’s steepest single-step retroactive downgrade on 2014 (&minus;0.043 in EDI; &minus;0.053 in Clean Elections).</td></tr>
    <tr><td><b>6</b></td><td><b>Legacy Archive Schema &amp; Unlogged Drift Quirks</b></td><td>Layer C</td><td>Semicolon-delimited <code>V-Dem-DS-CY+Others-v6.csv</code> (458.9 MB, European decimal commas), <code>CSV_4.zip</code> unpacking <code>v5</code>, byte-identical <code>v11/v11.1</code> India coder slices, and zero published version-diff tables.</td><td>Naive replication scripts crash or silently drop releases; researchers have no official changelog decomposing prior changes vs. retrospective UI edits.</td></tr>
  </tbody>
</table>

<h2>4. Process of Evaluation &amp; Forensic Data Engineering (36 CSVs, ~23.9 GB)</h2>
<p>Auditing twelve annual releases of V-Dem poses substantial data-engineering challenges. The uncompressed multi-version archive totals 23,889.2 MB (~23.33 GiB), with individual Coder-Level CSVs exceeding 2.8 GB. Standard in-memory loading (<code>pd.read_csv(..., low_memory=False)</code>) exhausts physical RAM on standard 16–32 GB research workstations, while heterogeneous legacy schemas cause naive ingestion loops to crash. We therefore built a deterministic, chunked three-layer Python pipeline operating relative to the repository root (<code>./</code>) with full cryptographic verification via <code>SHA256SUMS.txt</code>.</p>

<div class="tbl-cap">Table 4.1: Verified Multi-Version V-Dem Archive Inventory (v5–v16, archive_full_inventory.csv)</div>
<table>
  <thead>
    <tr><th>Dataset Family</th><th class="num">CSV Files</th><th class="num">Total Size (MB)</th><th>Versions Covered</th><th>Audit Layer &amp; Ingestion Design</th></tr>
  </thead>
  <tbody>
    <tr><td><code>coder_level</code></td><td class="num">9</td><td class="num">14,896.2</td><td>v9, v10, v11, v11.1*, v12, v13, v14, v15, v16</td><td>Layer B: Streamed in 250k-row chunks; filtered on <code>country_id = 39</code>; parsed 4-char year from <code>historical_date</code>; <code>v11.1</code> flagged byte-identical duplicate.</td></tr>
    <tr><td><code>core</code></td><td class="num">8</td><td class="num">1,729.4</td><td>Core Country-Year (v8–v15)</td><td>Layer A: Verified all 7 core democracy columns present across every release.</td></tr>
    <tr><td><code>full_plus_others</code></td><td class="num">9</td><td class="num">3,172.2</td><td>Full+Others Country-Year (incl. v16 master)</td><td>Layer A: Canonical historical time series, ranks, and 68% HPD credible bounds.</td></tr>
    <tr><td><code>other</code></td><td class="num">10</td><td class="num">4,091.4</td><td>Legacy/DS Country-Year (v5, v6, v6.1, v6.2, v7, v7.1, v8)</td><td>Layer C: Schema/delimiter forensics; isolated semicolon-delimited <code>v6</code> CSV with decimal commas.</td></tr>
    <tr class="hi-row"><td><b>Total Audited Corpus</b></td><td class="num"><b>36</b></td><td class="num"><b>23,889.2</b></td><td><b>v5 through v16</b></td><td><b>100% SHA-256 verified; macOS AppleDouble (<code>._*</code>) files excluded.</b></td></tr>
  </tbody>
</table>

<h3>4.1 Four Critical Forensic Engineering Resolutions</h3>
<ol>
  <li><b>India Numeric Identifier (<code>country_id = 39</code>):</b> Across all Coder-Level CSVs, India is encoded as numeric <code>country_id = 39</code> (paired with <code>country_text_id = "IND"</code>), not 141. Filtering on <code>country_id.isin([39, 39.0])</code> first—with <code>country_text_id == "IND"</code> and <code>country_name == "India"</code> as fallbacks—guarantees complete extraction across every vintage.</li>
  <li><b>Date Schema Normalization:</b> Coder-Level files store observation timestamps as ISO date strings in <code>historical_date</code> (e.g., <code>1900-12-31</code>) rather than an integer <code>year</code> column; Layer B dynamically slices the 4-character year prefix.</li>
  <li><b>Raw Coder Indicator Handles vs. Composite Indices:</b> Raw Coder-Level CSVs contain expert-coded indicator names (<code>v2csprtcpt</code>, <code>v2juhcind</code>, <code>v2mecenefm</code>, <code>v2psoppaut</code>) rather than aggregated composite indices (<code>v2xel_frefair</code>, <code>v2x_freexp_altinf</code>).</li>
  <li><b>Confidence Architecture (<code>*_conf</code> vs. Global Reliability):</b> Sub-second <i>O</i>(1) header inspection of <code>Coder-Level-Dataset-v16.csv</code> (1,314 columns) proved that raw coder files contain 0 global reliability/weight columns and 0 HPD bound columns, but 511 indicator-specific self-reported confidence columns (<code>*_conf</code>). Layer B therefore aggregates the four paired focus confidence columns (<code>v2csprtcpt_conf</code>, <code>v2juhcind_conf</code>, <code>v2mecenefm_conf</code>, <code>v2psoppaut_conf</code>).</li>
</ol>

<h3>4.2 Empirical Debugging &amp; Pitfalls Resolved During Evaluation</h3>
<div class="tbl-cap">Table 4.2: Six Concrete Engineering &amp; Parser Pitfalls Resolved During Pipeline Execution</div>
<table>
  <thead>
    <tr><th style="width:27%;">Observed Error / Symptom</th><th style="width:34%;">Root Cause Identified</th><th style="width:39%;">Verified Resolution Applied</th></tr>
  </thead>
  <tbody>
    <tr><td><code>ValueError</code> in <code>build_component_decomp()</code></td><td>Expanded archive contained semicolon-delimited <code>v6</code> and coder-level CSVs failing standard comma parsing.</td><td>Added two-stage defensive header check (<code>nrows=0</code>) inside <code>try/except</code>, verifying <code>country_name</code> and <code>year</code> exist before loading.</td></tr>
    <tr><td><code>AttributeError: 'dict' object has no attribute 'empty'</code></td><td>Skipped Layer B files returned a metadata dict in the third tuple slot instead of an empty DataFrame.</td><td>Standardized return tuple to <code>(summary_dict, pd.DataFrame(), pd.DataFrame())</code> with <code>isinstance</code> guards.</td></tr>
    <tr><td>Empty (1-byte) <code>india_coder_level_v9_v16_summary.csv</code></td><td>Script looked for <code>year</code> instead of <code>historical_date</code>, filtered on <code>country_id == 141</code>, and let <code>country_text_id</code> shadow <code>country_id</code>.</td><td>Prioritized <code>country_id.isin([39, 39.0])</code> and added 4-char year slicing from <code>historical_date</code>.</td></tr>
    <tr><td><code>NaN</code> in <code>rel_mean / p10 / p50</code>; only 2 focus indicators matched</td><td>Coder-level CSVs lack a global reliability column and use raw handles (<code>v2csprtcpt</code>, <code>v2psoppaut</code>).</td><td>Aligned <code>FOCUS_INDICATORS</code> to the 4 raw handles and aggregated their paired <code>*_conf</code> columns.</td></tr>
    <tr><td><code>wp2_fig1_india_country_year_drift.png</code> skipped</td><td>Script searched for <code>delta_vs_prev</code>, whereas <code>india_retroactive_drift.csv</code> exports <code>v16_minus_earliest</code> and <code>v16_minus_v10</code>.</td><td>Updated <code>make_audit_figures.py</code> to plot both <code>v16_minus_earliest</code> and <code>v16_minus_v10</code> at 300 DPI.</td></tr>
    <tr><td><code>V-Dem-DS-CY+Others-v6.csv</code> parsed as <code>cols=1</code> / string floats</td><td>Legacy <code>v6</code> archive uses semicolon (<code>;</code>) delimiters AND European decimal commas (<code>0,39429</code>).</td><td>Documented in Layer C; pass both <code>sep=";"</code> and <code>decimal=","</code> when parsing <code>v6</code> directly.</td></tr>
  </tbody>
</table>

<h2>5. Layer A Findings: Unidirectional Retroactive Downward Drift (2000–2025)</h2>
<p>Holding a historical calendar year constant across consecutive V-Dem releases provides a clean natural experiment for measurement stability: real-world events in 2014 or 2016 cannot change after the fact. Under an unbiased measurement model, annual refinements from new bridge coders or prior updates should produce roughly symmetric upward and downward revisions around zero.</p>
<p>Auditing all 25 overlapping calendar years from 2000 through 2024 (<code>outputs/wp2_longitudinal/india_retroactive_drift.csv</code>) reveals the exact opposite: <b>25 out of 25 overlapping years were revised downward</b> between their earliest archive release and <code>v16</code>, with zero upward revisions. The mean cumulative shift (<code>v16_minus_earliest</code>) is <b>&minus;0.0453</b> on V-Dem’s 0–1 Electoral Democracy scale, reaching its deepest trough of <b>&minus;0.1244</b> for calendar year 2016 (revised from 0.6484 in <code>v7.0</code> down to 0.5240 in <code>v16</code>), and its smallest downward revision of &minus;0.0030 for 2023 (0.3770 in <code>v14.0</code> &rarr; 0.3740 in <code>v16</code>).</p>
<p>Because <code>earliest_v</code> varies across calendar years (from <code>v5.0</code> for 2000–2012 up to <code>v15.0</code> for 2024), we also evaluated a strict fixed-vintage benchmark comparing <code>v16</code> against <code>v10</code> across all 20 common years (2000–2019, <code>v16_minus_v10</code>). Eliminating vintage confounding preserves the asymmetry intact: <b>19 of 20 years revised downward</b> (mean <b>&minus;0.0401</b>; deepest drop &minus;0.0770 in 2019), with only 2011 registering a negligible +0.0020 uptick (Figure 1).</p>

<figure>
  <img src="{fig1}" alt="WP2 Figure 1">
  <figcaption><b>Figure 1: V-Dem India Country-Year Retroactive Drift (v5–v16, Fixed Calendar Years 2000–2024; 300 DPI).</b> Plots release-to-release revision deltas in <code>v2x_polyarchy</code>: <code>v16 &minus; earliest</code> (solid crimson, 25/25 overlapping years negative, mean &minus;0.0453, deepest trough &minus;0.1244 on 2016 vs. <code>v7.0</code>) and fixed-vintage <code>v16 &minus; v10</code> control (dashed navy, 19/20 years negative, mean &minus;0.0401). Source: Layer A audit (<code>outputs/wp2_longitudinal/india_retroactive_drift.csv</code>).</figcaption>
</figure>

<h3>5.1 Silent Revisionism: Anchor-Year Rank Erosion Inside 68% HPD Bounds</h3>
<p>Table 5.1 tracks five pivotal historical anchor years (2014, 2019, 2020, 2022, 2024) across the canonical deduplicated 33-row <code>india_anchor_matrix.csv</code> (deduplicating Core vs. Full+Others slices that earlier produced 62 raw rows). Cumulative retroactive drift materially reshaped India’s historical standing: India’s fixed 2014 rank fell <b>14 places</b> (from #59/174 in <code>v7.1</code> to #73/179 in <code>v16</code>), and India’s fixed 2019 score was pulled across V-Dem’s binary 0.50 cutoff (from 0.5070 / #89 in <code>v10</code> down to 0.4300 / #105 in <code>v16</code>). Yet <b>zero</b> single-step transitions breached the prior release’s 68% HPD credible interval—confirmed both across all 33 canonical anchor rows and across all <b>1,402</b> consecutive <code>v2x_polyarchy</code> step checks from <code>v11.0+</code> (while across all indicators spanning <code>v5–v16</code>, 468/26,223 = 1.78% breached). Because V-Dem’s 68% HPD intervals span ~0.10–0.14 points, incremental downward revisions of &minus;0.015 to &minus;0.043 per year never trigger an uncertainty-band alarm—allowing substantial historical rewriting to accumulate silently across releases.</p>

<div class="tbl-cap">Table 5.1: Canonical Anchor-Year Retroactive Drift &amp; 68% HPD Breach Audit (india_anchor_matrix.csv, 33 Deduplicated Rows; 0/1,402 v2x_polyarchy Step Breaches &ge; v11.0)</div>
<table>
  <thead>
    <tr><th>Anchor Year</th><th>Earliest Release (Score / Rank)</th><th>v16 Release (Score / Rank)</th><th>Cumulative Shift (v16 &minus; earliest)</th><th>Largest Single-Step Drop</th><th>Prior 68% HPD Breaches</th></tr>
  </thead>
  <tbody>
    <tr class="hi-row"><td><b>2014</b></td><td>v7.0: 0.6905 (#61/174)<br>v7.1: 0.6987 (#59/174)</td><td><b>0.6170 (#73/179)</b></td><td>&minus;0.0735 (vs v7.0)<br><b>&minus;0.0817 (vs v7.1)</b></td><td>v12 &rarr; v13: <b>&minus;0.0430</b></td><td>0 / 12 canonical (False)</td></tr>
    <tr class="hi-row"><td><b>2019</b></td><td>v10: 0.5070 (#89/179)</td><td><b>0.4300 (#105/179)</b></td><td><b>&minus;0.0770</b> (crossed 0.50)</td><td>v10 &rarr; v11: &minus;0.0310</td><td>0 / 8 canonical (False)</td></tr>
    <tr><td><b>2020</b></td><td>v11/v11.1: 0.4500 (#101/179)</td><td>0.3900 (#111/179)</td><td>&minus;0.0600</td><td>v11.1 &rarr; v12: &minus;0.0350</td><td>0 / 7 canonical (False)</td></tr>
    <tr><td><b>2022</b></td><td>v13: 0.3990 (#107/179)</td><td>0.3840 (#110/179)</td><td>&minus;0.0150</td><td>v13 &rarr; v14: &minus;0.0140</td><td>0 / 4 canonical (False)</td></tr>
    <tr><td><b>2024</b></td><td>v15: 0.3980 (#105/179)</td><td>0.3810 (#107/179)</td><td>&minus;0.0170</td><td>v15 &rarr; v16: &minus;0.0170</td><td>0 / 2 canonical (False)</td></tr>
  </tbody>
</table>

<h2>6. Layer A Findings: Sub-Component Decomposition of Major Jumps</h2>
<p>To isolate which institutional pillars generated these retroactive jumps, we decomposed the three largest single-step revisions (2014 <code>v12&rarr;v13</code>, 2020 <code>v11.1&rarr;v12</code>, and 2024 <code>v15&rarr;v16</code>) across <code>v2x_polyarchy</code> and all five constituent sub-components (<code>india_component_decomp.csv</code>, Table 6.1 and Figure 2).</p>
<p>The result is unambiguous: V-Dem’s two objective institutional anchors—<b>Elected Officials</b> (<code>v2x_elecoff = 0.996</code>) and <b>Universal Suffrage</b> (<code>v2x_suffr = 1.000</code>)—recorded exactly <b>0.0000</b> movement across every transition. One hundred percent of India’s retroactive drift originated inside the three subjective expert-coded pillars: Freedom of Expression &amp; Alternative Information (<code>v2x_freexp_altinf</code>, mean &minus;0.0430), Clean Elections (<code>v2xel_frefair</code>, mean &minus;0.0417), and Freedom of Association (<code>v2x_frassoc_thick</code>, mean &minus;0.0067). Notably, in calendar year 2020 (<code>v11.1&rarr;v12</code>), expert re-estimation produced opposing-sign revisions on the exact same historical year: Freedom of Association moved upward (+0.022) while Media/Expression plunged (&minus;0.084).</p>

<div class="tbl-cap">Table 6.1: Sub-Component Decomposition of Three Largest Single-Step Retroactive Revisions (india_component_decomp.csv)</div>
<table>
  <thead>
    <tr><th>Year &amp; Transition</th><th class="num"><code>v2x_polyarchy</code></th><th class="num"><code>v2x_frassoc_thick</code></th><th class="num"><code>v2xel_frefair</code></th><th class="num"><code>v2x_freexp_altinf</code></th><th class="num"><code>v2x_elecoff</code></th><th class="num"><code>v2x_suffr</code></th></tr>
  </thead>
  <tbody>
    <tr><td>2014 (v12 &rarr; v13)</td><td class="num"><b>&minus;0.0430</b></td><td class="num">&minus;0.0190</td><td class="num"><b>&minus;0.0530</b></td><td class="num">&minus;0.0290</td><td class="num">0.0000</td><td class="num">0.0000</td></tr>
    <tr><td>2020 (v11.1 &rarr; v12)</td><td class="num"><b>&minus;0.0350</b></td><td class="num">+0.0220</td><td class="num"><b>&minus;0.0480</b></td><td class="num"><b>&minus;0.0840</b></td><td class="num">0.0000</td><td class="num">0.0000</td></tr>
    <tr><td>2024 (v15 &rarr; v16)</td><td class="num"><b>&minus;0.0170</b></td><td class="num">&minus;0.0230</td><td class="num"><b>&minus;0.0240</b></td><td class="num">&minus;0.0160</td><td class="num">0.0000</td><td class="num">0.0000</td></tr>
    <tr class="hi-row"><td><b>Mean Delta Across Checks</b></td><td class="num"><b>&minus;0.0317</b></td><td class="num"><b>&minus;0.0067</b></td><td class="num"><b>&minus;0.0417</b></td><td class="num"><b>&minus;0.0430</b></td><td class="num"><b>0.0000</b></td><td class="num"><b>0.0000</b></td></tr>
  </tbody>
</table>

<figure>
  <img src="{fig2}" alt="WP2 Figure 2">
  <figcaption><b>Figure 2: Mean Sub-Component Revision Across Major India Transitions (v11.1–v16; 300 DPI).</b> Objective institutional anchors (<code>v2x_suffr</code>, <code>v2x_elecoff</code>) remain strictly invariant (0.0000), proving that all release-to-release drift stems from subjective expert-coded pillars led by Media/Expression (<code>v2x_freexp_altinf</code>) and Clean Elections (<code>v2xel_frefair</code>). Source: Layer A audit (<code>outputs/wp2_longitudinal/india_component_decomp.csv</code>).</figcaption>
</figure>

<h2>7. Layer B Findings: Multi-Release Coder-Level Forensics (v9–v16)</h2>
<p>Aggregate Country-Year CSVs show which sub-components moved, but cannot reveal how the underlying coder panel evolved across releases. Layer B therefore streamed all nine official Coder-Level CSV releases (<code>v9</code> through <code>v16</code>, totaling 14,896.2 MB) in 250,000-row chunks filtered to <code>country_id = 39</code>, auditing four core raw indicators present in every vintage (<code>v2csprtcpt</code>, <code>v2juhcind</code>, <code>v2mecenefm</code>, <code>v2psoppaut</code>) alongside their four paired self-reported confidence columns (<code>*_conf</code>). Table 7.1 summarizes the complete nine-release panel audit in chronological order.</p>

<div class="tbl-cap">Table 7.1: Multi-Release Coder-Level India Audit Across Nine Official V-Dem Releases (v9–v16, country_id = 39)</div>
<table>
  <thead>
    <tr><th>Version</th><th>Year Span</th><th class="num">India Rows</th><th class="num">Unique Coders</th><th class="num">Avg Coders/Yr</th><th class="num"><code>*_conf</code> Mean</th><th class="num"><code>*_conf</code> P10</th><th class="num"><code>*_conf</code> P50</th><th class="num">Focus Vars</th></tr>
  </thead>
  <tbody>
    <tr><td>v9</td><td>1789–2018</td><td class="num">2,187</td><td class="num">39</td><td class="num">8.67</td><td class="num">0.7848</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v10</td><td>1789–2019</td><td class="num">2,576</td><td class="num">41</td><td class="num">10.16</td><td class="num">0.7896</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v11</td><td>1789–2020</td><td class="num">4,280</td><td class="num">32</td><td class="num">12.54</td><td class="num">0.7917</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v11.1 <i>(dup)</i></td><td>1789–2020</td><td class="num">4,280</td><td class="num">32</td><td class="num">12.54</td><td class="num">0.7917</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v12</td><td>1789–2021</td><td class="num">4,430</td><td class="num">32</td><td class="num">13.07</td><td class="num">0.7864</td><td class="num">0.60</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr class="hi-row"><td><b>v13 (surge)</b></td><td>1789–2022</td><td class="num"><b>7,211</b></td><td class="num"><b>47</b></td><td class="num"><b>15.99</b></td><td class="num">0.7945</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v14</td><td>1789–2023</td><td class="num">6,786</td><td class="num">40</td><td class="num">13.80</td><td class="num">0.7981</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td>v15</td><td>1789–2024</td><td class="num">5,547</td><td class="num">40</td><td class="num">11.15</td><td class="num">0.7993</td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
    <tr><td><b>v16</b></td><td>1789–2025</td><td class="num"><b>6,434</b></td><td class="num"><b>40</b></td><td class="num">12.93</td><td class="num"><b>0.8005</b></td><td class="num">0.65</td><td class="num">0.80</td><td class="num">4</td></tr>
  </tbody>
</table>

<h3>7.1 The v13 Recruitment Wave &amp; The Confidence–Polarization Paradox</h3>
<p><b>Panel Churn Synchronized With Major Retroactive Downgrades:</b> Between <code>v12</code> and <code>v13</code>, India’s historical coder-date rows jumped <b>+62.8%</b> (from 4,430 to 7,211) as unique coders surged <b>+46.9%</b> from 32 to a peak of <b>47</b> (15.99 coders/year). That exact <code>v12&rarr;v13</code> recruitment wave coincided with India’s single steepest retroactive downgrade on 2014 (&minus;0.043 in <code>v2x_polyarchy</code>, &minus;0.053 in <code>v2xel_frefair</code>), before the panel contracted back to 40 unique coders in <code>v14–v16</code>.</p>
<p><b>Rising Individual Confidence Amid Surging Collective Polarization:</b> Across all nine releases, India experts’ all-year mean self-reported confidence climbed monotonically from 0.7848 (<code>v9</code>) to 0.8005 (<code>v16</code>; median locked at 0.80, P10 at 0.60–0.65; reaching ~0.89 across the terminal 2025 4-indicator panel benchmarked in White Paper III). Yet plotting longitudinal inter-coder standard deviation in the deduplicated <code>v16</code> coder archive across 1900–2025 (Figure 3) reveals that post-2014 disagreement on High Court Independence (<code>v2juhcind</code>, climbing near <b>1.30</b>) and Media Censorship (<code>v2mecenefm</code>, reaching <b>1.20–1.40</b> by 2024–2025) surged toward levels last seen during the 1975–1977 Emergency (1.73–1.77). High individual certainty coupled with high collective dispersion is the empirical signature of polarized subjective judgment, not converging institutional fact.</p>

<figure>
  <img src="{fig3}" alt="WP2 Figure 3">
  <figcaption><b>Figure 3: India Inter-Coder Standard Deviation Over Time (v16 Deduplicated, 1900–2025; 300 DPI).</b> Tracks per-year raw 0–4 inter-coder dispersion on <code>v2csprtcpt</code>, <code>v2juhcind</code>, <code>v2mecenefm</code>, and <code>v2psoppaut</code>. Multi-decade plateaus give way to a sharp 1975–1977 Emergency spike (1.73–1.77) and renewed post-2014 divergence (<code>v2juhcind</code> ~1.30; <code>v2mecenefm</code> 1.20–1.40) even as coder confidence stays high. Source: Layer B chunked audit (<code>outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv</code>).</figcaption>
</figure>

<h2>8. Layer C Findings: Legacy Archive Schema &amp; Packaging Quirks</h2>
<p>Auditing the 10 legacy/other Country-Year archives (<code>outputs/wp2_longitudinal/layer_c_other_check.csv</code>) surfaced three concrete archival irregularities that affect independent longitudinal replication:</p>
<ol>
  <li><b>Semicolon-Delimited <code>v6</code> Release With European Decimal Commas:</b> <code>V-Dem-DS-CY+Others-v6.csv</code> (458.9 MB) uses semicolon (<code>;</code>) separators AND European decimal commas (e.g., <code>0,39429</code>) instead of RFC-4180 commas and decimal points. Default parsers misread the entire file as a single column (<code>cols = 1, country_id = False</code>). Replicators ingesting <code>v6</code> explicitly must pass both <code>sep=";"</code> and <code>decimal=","</code>.</li>
  <li><b>Archive Bundle Naming Mismatch:</b> Official archive bundle <code>Country-Year_V-Dem_CSV_4.zip</code> unpacks <code>V-Dem-DS-CY-v5.csv</code> (278.8 MB, 2,097 columns, year span 0–2012).</li>
  <li><b>Identical <code>v11 / v11.1</code> Coder-Level India Slices:</b> <code>Coder-Level-Dataset-v11.csv</code> and <code>Coder-Level-Dataset-v11.1.csv</code> share an identical SHA-256 hash and yield byte-for-byte identical India subsets (4,280 rows, 32 unique coders, 12.54 coders/year, 0.7919 mean confidence). Both are preserved in inventory logs for completeness, while automatically flagged (<code>is_duplicate=True</code>) and deduplicated in longitudinal summaries.</li>
</ol>

<h2>9. Addressing Likely Methodological Defenses (Inoculation Matrix)</h2>
<div class="tbl-cap">Table 9.1: Longitudinal Counterargument Inoculation Matrix (White Paper II · Hardened v1.4.0)</div>
<table>
  <thead>
    <tr><th style="width:34%;">Likely Methodological Defense</th><th style="width:66%;">Empirical Rebuttal From White Paper II (v5–v16 Audit)</th></tr>
  </thead>
  <tbody>
    <tr><td><b>1. “Historical revisions merely reflect newly arriving evidence and improved Bayesian priors.”</b></td><td>Unbiased updating produces symmetric upward and downward revisions. Instead, 25 of 25 overlapping years (2000–2024) revised strictly downward (mean &minus;0.0453; 19/20 downward vs. fixed <code>v10</code>), 100% concentrated in subjective coder pillars while factual anchors moved <code>0.0000</code>.</td></tr>
    <tr><td><b>2. “None of the annual revisions breached prior 68% HPD uncertainty bands.”</b></td><td>Confirmed openly (0/33 canonical anchor checks and 0/1,402 <code>v2x_polyarchy</code> steps &ge; <code>v11.0</code>)—which is precisely the vulnerability. Wide ~0.10–0.14 HPD intervals mask cumulative unidirectional drift that silently demoted India’s fixed 2014 rank by 14 spots (#59 &rarr; #73) and pushed 2019 below the 0.50 binary cutoff.</td></tr>
    <tr><td><b>3. “High coder confidence (~0.81–0.89) confirms experts are certain of their ratings.”</b></td><td>High individual confidence (<code>*_conf</code> rising 0.7848 &rarr; 0.8005 all-year / ~0.89 in 2025 4-indicator panel) alongside surging post-2014 inter-coder standard deviation (1.30–1.40) proves experts are confidently disagreeing, not converging on an objective institutional reality.</td></tr>
    <tr><td><b>4. “Older releases (v5–v15) are superseded; users should only analyze v16.”</b></td><td>If a dataset’s historical baseline moves downward by up to &minus;0.1244 points purely across software and panel releases, then longitudinal “backsliding” regressions, synthetic-control inference (confirmed in White Paper III Test 1), and cross-vintage policy citations depend heavily on which release year a researcher downloaded.</td></tr>
  </tbody>
</table>

<h2>10. Constructive Reform Agenda: Five Proposals for Longitudinal Stability</h2>
<ol>
  <li><b>Freeze Historical Vintages Beyond a 3-Year Lookback Window:</b> Lock historical country-year point estimates once three coding cycles have elapsed, permitting exceptional factual errata only via documented change logs.</li>
  <li><b>Publish Mandatory Version-Diff Revision Logs With Every Release:</b> Accompany each annual V-Dem release with an automated table decomposing historical shifts into (a) prior/model specification changes, (b) newly recruited coder cohorts, and (c) retrospective UI edits by returning coders.</li>
  <li><b>Separate Retrospective UI Edits From Fresh Coding Waves:</b> Disable pre-populated prior-year score displays during annual coding waves or flag retrospective edits explicitly in the public Coder-Level dataset so external scholars can audit hindsight bias.</li>
  <li><b>Report Inter-Coder Dispersion Alongside Confidence Metrics:</b> Publish indicator-level inter-coder standard deviation and Kish <i>N</i><sub>eff</sub> beside <code>*_conf</code> so users can distinguish high-confidence consensus from high-confidence polarization.</li>
  <li><b>Standardize Historical Archive Delimiters &amp; Checksums:</b> Re-export legacy semicolon-delimited archives (e.g., <code>v6</code>) in RFC-4180 comma-delimited UTF-8 and publish official SHA-256 manifests for every historical ZIP bundle.</li>
</ol>

<h2>11. Open-Science Replication Protocol &amp; Verification Checksums</h2>
<p>Every table, revision delta, coder count, confidence percentile, and 300-DPI figure in this Second White Paper is independently reproducible on a standard macOS or Linux workstation using Python 3.11 (<code>pandas</code>, <code>numpy</code>, <code>matplotlib</code>) and the verified scripts archived at <code>https://github.com/ruralhuman/vdem-v16-audit-india</code>:</p>
<pre># 1. Verify tracked repository checksums
shasum -a 256 -c SHA256SUMS.txt

# 2. Layer A &amp; C: Inventory, anchor matrix (33 canonical rows), decomposition &amp; drift
python3 scripts/wp2_longitudinal/audit_vdem_cross_version_india.py \
  --archive-dir ./vdem-archive/extracted \
  --v16-csv ./vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv \
  --out-dir ./outputs/wp2_longitudinal

# 3. Layer B: Chunked v9–v16 India coder-level panel, *_conf &amp; inter-coder spread
python3 scripts/wp2_longitudinal/audit_vdem_coder_level_v9_v16.py --extracted-dir ./vdem-archive/extracted --out-dir ./outputs

# 4. Recursive HPD scoping, v11/v11.1 deduplication &amp; 300-DPI publication figures
python3 scripts/wp2_longitudinal/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/wp2_longitudinal/reconcile_audit_nuances.py --outputs-dir ./outputs --readme ./README.md
python3 scripts/wp2_longitudinal/make_audit_figures.py --repo-dir .</pre>
<ul>
  <li><b>Layer A Checksums:</b> <code>india_retroactive_drift.csv</code>: 25/25 overlapping years negative (2000–2024, mean &minus;0.0453, trough &minus;0.1244 on 2016 vs. <code>v7.0</code>); 19/20 negative vs. fixed <code>v10</code> (mean &minus;0.0401); canonical <code>india_anchor_matrix.csv</code> = 33 deduplicated rows; 0/1,402 <code>v2x_polyarchy</code> step HPD breaches (&ge; <code>v11.0</code>); <code>india_component_decomp.csv</code>: factual anchors = 0.0000, Media/Expr = &minus;0.0430, Clean Elections = &minus;0.0417.</li>
  <li><b>Layer B Checksums:</b> 9 Coder-Level CSVs (14.9 GB, <code>v11/v11.1</code> byte-identical); <code>v16</code> extract = 6,434 India rows, 40 unique coders, <code>*_conf</code> mean 0.8005 (P10 = 0.65, P50 = 0.80); <code>v13</code> surge = 7,211 rows / 47 unique coders; <code>india_coder_level_indicator_spread.csv</code> = 5,696 data rows across 8 deduplicated releases (1789–2025, excl. <code>v11.1</code>).</li>
</ul>

<h2>12. Complete Academic References &amp; Recommended Citations</h2>
<ol>
  <li>Kumar, A. (2026b, December 24; rev. January 1, 2027). <i>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</i> (Open-Science Audit White Paper II, Release v1.4.0). mutursprache (ISSN 3056-6541). Repository: https://github.com/ruralhuman/vdem-v16-audit-india.</li>
  <li>Kumar, A. (2026a, December 23). <i>Measuring Democracy at Scale or Modeling Expert Consensus? A Forensic Methodological Audit of the Varieties of Democracy (V-Dem) v16 Dataset, Measurement Model, and Expert-Coding Pipeline Using India as a Stress Test</i> (White Paper I). mutursprache (ISSN 3056-6541).</li>
  <li>Kumar, A. (2026c, December 26). <i>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</i> (White Paper III). mutursprache (ISSN 3056-6541).</li>
  <li>Coppedge, M., Gerring, J., Knutsen, C. H., Lindberg, S. I., Teorell, J., et al. (2015–2026). <i>V-Dem [Country-Year/Coder-Level] Datasets v5–v16</i>. Varieties of Democracy (V-Dem) Project. v16 DOI: 10.23696/vdemds26 (CC BY-SA 4.0).</li>
  <li>Pemstein, D., Marquardt, K. L., Tzelgov, E., Wang, Y.-t., Medzihorsky, J., Krusell, J., Miri, F., &amp; von Römer, J. (2026). <i>The V-Dem Measurement Model: Latent Variable Analysis for Cross-National and Cross-Temporal Expert-Coded Data</i> (V-Dem Working Paper No. 21, 11th ed.). University of Gothenburg.</li>
  <li>Little, A. T., &amp; Meng, A. (2024). Measuring Democratic Backsliding. <i>PS: Political Science &amp; Politics</i>, 57(2), 149–161.</li>
</ol>
<pre>@report{{Kumar2026VDemWhitePaper2,
  author      = {{Kumar, Ajay}},
  title       = {{When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5--v16)}},
  type        = {{Open-Science Audit White Paper II}},
  institution = {{mutursprache}},
  issn        = {{3056-6541}},
  date        = {{2026-12-24}},
  version     = {{1.3.6}},
  url         = {{https://github.com/ruralhuman/vdem-v16-audit-india}},
  note        = {{Companion to White Papers I and III; CC BY-SA 4.0; archival baseline d797f50}}
}}</pre>

<div class="page-break"></div>
<div class="app-banner">
  <div class="app-k">Appendix A &middot; Public-Explainer Companion</div>
  <div class="app-t">Six Longitudinal Patterns Explained Simply</div>
</div>
<p>In White Paper I, Appendix A translated fourteen single-release <code>v16</code> flaws into everyday metaphors so any reader—not just political methodologists—could see how the machinery works. Here, Appendix A does the same for our 36-file cross-version audit (<code>v5–v16</code>).</p>
<div class="notice-box">
  <div class="box-title">Editorial Taxonomy &amp; Scope Caveat</div>
  The main text of White Paper II organizes its technical evidence into three analytical layers (Layers A, B, and C) rather than a numbered flaw list. The six panels in Figure A.1 are editorial groupings of longitudinal behavior for public readers—distinct from White Paper I’s 14 <code>v16</code> flaws. In Panel 5, “Panel Churn” documents synchronized cohort turnover alongside major downgrades and should not be read as proof of intentional manipulation.
</div>

<div class="page-break"></div>
<figure class="poster-fig">
  <img src="{poster}" alt="WP2 Six-Panel Companion Poster">
  <figcaption><b>Figure A.1 (Editorial Companion, Release v1.4.0):</b> Six-panel visual summary of V-Dem’s cross-version longitudinal behavior for India (<code>v5–v16</code>), pairing everyday metaphors with hardened Layer A, B, and C metrics.</figcaption>
</figure>

<div class="page-break"></div>
<div class="pat-block">
  <h3>Pattern #1 — Unidirectional Retroactive Downward Drift (The Shrinking Tape Measure)</h3>
  <p><b>The Shrinking Tape Measure Metaphor:</b> Imagine measuring your height from ten years ago, and then quietly trimming a quarter-inch off the tape measure every spring. Nothing about your past actually changed, yet every time someone checks the old record, you look shorter in hindsight.</p>
  <ul>
    <li><b>25 of 25 overlapping years moved downward:</b> Every single calendar year from 2000 through 2024 was revised downward between its earliest V-Dem archive release and <code>v16</code> (mean shift &minus;0.0453).</li>
    <li><b>Deepest trough in 2016:</b> Calendar year 2016 dropped &minus;0.1244 points between <code>v7.0</code> (0.6484) and <code>v16</code> (0.5240).</li>
    <li><b>Holds under fixed-vintage control:</b> Comparing <code>v16</code> strictly against <code>v10</code> (2000–2019) still shows 19 of 20 years revised downward (mean &minus;0.0401).</li>
  </ul>
</div>

<div class="pat-block">
  <h3>Pattern #2 — Silent Revisionism Inside Error Bands (The Creeping Thermostat)</h3>
  <p><b>The Creeping Thermostat Metaphor:</b> Lowering a room’s thermostat by half a degree every hour never feels like a sudden chill, so nobody notices—until evening arrives and the house is freezing.</p>
  <ul>
    <li><b>Zero single-step alarms:</b> Across 33 canonical deduplicated anchor-year rows and all 1,402 consecutive <code>v2x_polyarchy</code> transitions (<code>&ge;v11.0</code>), exactly zero steps breached the prior release’s 68% HPD error band.</li>
    <li><b>14-place rank erosion on 2014:</b> Cumulative drift quietly moved India’s fixed 2014 rank from #59/174 (<code>v7.1</code>) down to #73/179 (<code>v16</code>).</li>
    <li><b>2019 pushed across the 0.50 cliff:</b> Fixed 2019 dropped from 0.5070 (#89) in <code>v10</code> to 0.4300 (#105) in <code>v16</code>.</li>
  </ul>
</div>

<div class="pat-block">
  <h3>Pattern #3 — Subjective Drift vs. Frozen Facts (Painted Facade on Concrete)</h3>
  <p><b>The Painted Facade Metaphor:</b> A concrete building frame hasn’t shifted an inch between inspections, yet commentators keep repainting how cracked they say the facade looks.</p>
  <ul>
    <li><b>Factual anchors moved 0.0000:</b> Universal Suffrage (<code>v2x_suffr = 1.000</code>) and Elected Officials (<code>v2x_elecoff = 0.996</code>) never budged across the three largest single-step jumps.</li>
    <li><b>100% subjective origin:</b> All retroactive drift came from expert-coded pillars led by Media/Expression (&minus;0.0430) and Clean Elections (&minus;0.0417).</li>
    <li><b>Opposing-sign 2020 rewrites:</b> In 2020 (<code>v11.1&rarr;v12</code>), Freedom of Association rose +0.022 while Media/Expression plunged &minus;0.084.</li>
  </ul>
</div>

<div class="pat-block">
  <h3>Pattern #4 — The Confidence–Polarization Paradox (The Confidently Shouting Jury)</h3>
  <p><b>The Confidently Shouting Jury Metaphor:</b> Imagine a jury room where every juror insists with 90% certainty that they alone are right—while the room itself is completely deadlocked.</p>
  <ul>
    <li><b>No global reliability score:</b> Raw coder-level CSVs contain 0 global reliability columns and instead ship 511 <code>*_conf</code> confidence columns.</li>
    <li><b>Confidence stayed high and climbed:</b> All-year mean focus confidence for India rose from 0.7848 (<code>v9</code>) to 0.8005 (<code>v16</code>; median 0.80; ~0.89 in the terminal 2025 4-indicator panel).</li>
    <li><b>Disagreement surged simultaneously:</b> Post-2014 inter-coder standard deviation on <code>v2juhcind</code> and <code>v2mecenefm</code> climbed to <b>1.30–1.40</b> in the deduplicated <code>v16</code> archive, approaching the 1975–1977 Emergency highs (1.73–1.77).</li>
  </ul>
</div>

<div class="pat-block">
  <h3>Pattern #5 — Synchronized Panel Churn (Replacing Jury Members Mid-Trial)</h3>
  <p><b>The Mid-Trial Jury Swap Metaphor:</b> Swapping panelists between hearings and re-evaluating earlier testimony changes the record—though co-movement across releases does not by itself prove intentional manipulation.</p>
  <ul>
    <li><b>+62.8% row jump &amp; +46.9% coder surge in v13:</b> India’s coder-date rows jumped from 4,430 (<code>v12</code>) to a peak of 7,211 (<code>v13</code>) as unique coders rose from 32 to 47.</li>
    <li><b>Synchronized with sharpest 2014 drop:</b> That exact <code>v12&rarr;v13</code> wave coincided with India’s steepest single-step retroactive downgrade on 2014 (&minus;0.043).</li>
    <li><b>Fair nuance:</b> Treat this as synchronized cohort turnover warranting version-diff logs, not proof of coordinated intent.</li>
  </ul>
</div>

<div class="pat-block">
  <h3>Pattern #6 — Archive Schema &amp; Unlogged Drift (Changing Road Signs With No Map Log)</h3>
  <p><b>The Missing Map Log Metaphor:</b> Repainting highway markers, changing delimiter rules, and omitting a changelog leaves independent travelers reconstructing the route by trial and error.</p>
  <ul>
    <li><b>Semicolon-delimited v6 with decimal commas:</b> <code>V-Dem-DS-CY+Others-v6.csv</code> (458.9 MB) breaks standard comma parsers unless both <code>sep=";"</code> and <code>decimal=","</code> are passed.</li>
    <li><b>Misnamed &amp; duplicate bundles:</b> <code>CSV_4.zip</code> unpacks <code>v5</code>, and <code>v11/v11.1</code> coder-level India slices are byte-for-byte identical (4,280 rows, 32 coders).</li>
    <li><b>Zero version-diff logs:</b> No official release table decomposes historical shifts into prior changes vs. retrospective UI edits.</li>
  </ul>
</div>

<div class="key-box">
  <div class="box-title">Finale Takeaway for Public Readers</div>
  Critiquing a moving historical baseline does not dismiss substantive debates about Indian institutions. It insists on basic measurement hygiene: freeze historical vintages after a three-year lookback, publish version-diff revision logs, and report inter-coder disagreement alongside coder confidence.
</div>

</body></html>"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build full-length publication-grade White Paper II PDF (v1.4.0).")
    ap.add_argument("--emit-html", type=Path, default=None, help="Optional path to write rendered HTML manuscript")
    ap.add_argument("--out-pdf", type=Path, default=OUT_PDF, help="Output PDF path")
    args = ap.parse_args()

    doc_html = build_html()
    if args.emit_html is not None:
        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html
        out_html.parent.mkdir(parents=True, exist_ok=True)
        rel_img_prefix = os.path.relpath(IMG, out_html.parent).replace(os.sep, '/')
        emit_html_str = doc_html.replace('src="images/', f'src="{rel_img_prefix}/')
        out_html.write_text(emit_html_str, encoding="utf-8")
        print(f"[HTML] {out_html}")

    out_pdf = args.out_pdf if args.out_pdf.is_absolute() else REPO / args.out_pdf
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(string=doc_html, base_url=str(REPO)).write_pdf(str(out_pdf))
    rd = PdfReader(str(out_pdf))
    print(f"[BUILT] {out_pdf} ({len(rd.pages)} pp., {out_pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
