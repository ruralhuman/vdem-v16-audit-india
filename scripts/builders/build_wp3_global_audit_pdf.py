#!/usr/bin/env python3
"""
Standalone WeasyPrint Builder — White Paper III (Full Publication Edition, ~37 pp.)
Generates: releases/VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf

Restores the complete 35-page narrative, publication tables, inoculation matrix, six reform
proposals, references/BibTeX, and two-page-per-pattern Appendix A companion from the original
manuscript while integrating EVERY v1.3.4 / v1.3.5 hardened correction and the new Section 9
Cross-Study Synthesis (Tests 1–3 with WGI 2026, WJP 2026, Fitch SRM, and Grier & Grier 2026).

Integrated v1.3.4 / v1.3.5 corrections:
  * Clean HTML <i>N</i><sub>eff</sub> typography (zero broken LaTeX or escaped tags)
  * Independent country-level sign test (153/179, p = 4.32e-23; fixed v10: 136/179, p = 1.91e-12)
    alongside country-year sign tests (3,349/4,457, p = 8.24e-247)
  * Balanced-panel (n = 178) RoW majority verification alongside full-panel counts in Table 5.1
  * Post-.bfill() India Effect (-25.74 pp all vs. -9.51 pp ex-India; India = 63.1% of drop)
  * Continuous LDI > 0.50 explicitly "-1.5%" (66 -> 65) vs. RoW LD "-29.5%" (44 -> 31)
  * Both Exact two-sided 95% Diff Test (52 -> 35, -32.7%) AND conservative Non-Overlapping
    95% CIs (52 -> 24, -53.8%; 0/179 1-yr LDI) in Table 6.1, prose, and Appendix A
  * Both linear *_beta Kish N_eff (92.2% < 5, 30.2% <= 3, India 2.83) AND IRT Fisher-information
    beta^2 Kish N_eff (99.4% < 5, 64.8% <= 3, India 2.10) in Table 7.1, prose, and Appendix A
  * All-years upstream CSV Popoviciu audit (0.596–0.666 across 113,523/113,523 all-year cells
    [100.0%], incl. 1,074 terminal-year cells) in Table 8.1a, prose, and Appendix A
  * Rhetoric sensitivity: 5.89x headline AND 3.09x header-stripped evaluative-only (ex-autocratiz*),
    DR 2022 p. 15 literal typo, DR 2026 pp. 23–24 onset clashes, and verified Substack/tracker URLs
  * Full Section 9 Cross-Study Synthesis (Tests 1–3) with publication-formatted tables
  * Replication paths updated to vdem-archive/democracy-reports/ and canonical WP2 checkpoints

Usage:
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/builders/build_wp3_global_audit_pdf.py
  python3 scripts/builders/build_wp3_global_audit_pdf.py --emit-html docs/papers/wp3-global-audit-full-v1.4.0.html
"""

from __future__ import annotations

import argparse
import html
import os
from pathlib import Path
import pandas as pd
import weasyprint
from pypdf import PdfReader

REPO = Path(__file__).resolve().parents[2]
IMG = REPO / "images" / "wp3"
WP3 = REPO / "outputs" / "wp3_global_reports"
META = REPO / "outputs" / "cross_study"
OUT_PDF = REPO / "releases" / "VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf"


def img_uri(name: str) -> str:
    for base in (REPO / "images" / "wp3", REPO / "images"):
        p = base / name
        if p.exists():
            return p.resolve().as_uri()
    raise FileNotFoundError(f"Missing required image: {name}")
def load_cross_study_tables() -> tuple[str, str]:
    """Load Test 2 and Test 3 live CSVs with clean publication headers and formatting."""
    t2_labels = {
        "v2elpeace": "Non-State Electoral Violence (v2elpeace)",
        "v2elvotbuy": "Vote Buying [Placebo] (v2elvotbuy)",
        "v2x_polyarchy": "Electoral Democracy Index (v2x_polyarchy)",
        "v2x_libdem": "Liberal Democracy Index (v2x_libdem)",
        "wgi_va": "WGI Voice & Accountability (wgi_va)",
        "wgi_pv": "WGI Political Stability (wgi_pv)",
        "wgi_ge": "WGI Gov. Effectiveness (wgi_ge)",
        "wgi_rq": "WGI Regulatory Quality (wgi_rq)",
        "wgi_rl": "WGI Rule of Law (wgi_rl)",
        "wgi_cc": "WGI Control of Corruption (wgi_cc)",
        "wgi_comp_pct": "WGI 6-Pillar Composite Percentile",
        "fitch_wgi_notches": "Fitch SRM Governance Notches (All WGI)",
        "fitch_no_ngo_notches": "Fitch SRM Notches (Ex-NGO WGI)",
    }
    p_t2 = META / "test2_population_penalty_cascade.csv"
    if p_t2.exists():
        df2 = pd.read_csv(p_t2)
        sub2 = df2[(df2["sample"] == "all_countries") & (df2["controls"] == "gdp_plus_region_fe")].copy()
        rows = []
        for _, r in sub2.iterrows():
            var = str(r["variable"])
            label = t2_labels.get(var, var)
            p_val = float(r["p_hc3"])
            p_str = "<0.0001" if p_val < 0.0001 else f"{p_val:.4f}"
            pen = float(r["penalty_100x_pop"])
            pen_str = f"{pen:+.2f}" if abs(pen) >= 5 else f"{pen:+.4f}"
            bold = var in {"v2elpeace", "v2x_polyarchy", "wgi_va", "wgi_pv", "wgi_rl", "fitch_wgi_notches"}
            cls = ' class="hi-row"' if bold else ""
            rows.append(
                f"<tr{cls}><td>{html.escape(str(r['family']))}</td>"
                f"<td>{html.escape(label)}</td>"
                f"<td class='num'>{int(r['n'])}</td>"
                f"<td class='num'>{float(r['b_log10pop']):+.4f}</td>"
                f"<td class='num'>{float(r['partial_r']):+.4f}</td>"
                f"<td class='num'>{p_str}</td>"
                f"<td class='num'><b>{pen_str}</b></td></tr>"
            )
        t2_html = (
            "<table><thead><tr><th>System</th><th>Indicator / Outcome</th>"
            "<th class='num'>n</th><th class='num'>Slope (log<sub>10</sub> Pop)</th>"
            "<th class='num'>Partial <i>r</i></th><th class='num'>HC3 <i>p</i></th>"
            "<th class='num'>100&times; Pop. Penalty</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
        )
    else:
        t2_html = "<p><em>Run scripts/cross_study/meta_audit_tests_1_to_3.py to populate Test 2 live table.</em></p>"

    out_labels = {
        "ci90_emp_full_pos": "Fitch 90% Empirical Blur (Full Pos.)",
        "ci90_emp_same_provider": "Fitch 90% Empirical Blur (Same-Prov.)",
        "ci90_pub_r00": "Fitch 90% Published-SE Blur (r=0)",
    }
    pred_labels = {
        "v2x_polyarchy_sd": "V-Dem EDI Posterior SD (v2x_polyarchy_sd)",
        "wp3_global_v16_kish_ne_raw_sd": "V-Dem Raw Inter-Coder SD (4-Indicator Mean)",
        "wp3_global_v16_kish_ne__raw_sd": "V-Dem Raw Inter-Coder SD (4-Indicator Mean)",
        "wp3_global_v16_kish_ne_max_min_beta_ratio": "V-Dem IRT Weight Ratio (Max/Min *_beta)",
        "wp3_global_v16_kish_ne__max_min_beta_ratio": "V-Dem IRT Weight Ratio (Max/Min *_beta)",
        "wp3_global_v16_kish_ne_neff_ratio": "V-Dem Kish Effective Sample Ratio (N_eff / nr)",
        "wp3_global_v16_kish_ne__neff_ratio": "V-Dem Kish Effective Sample Ratio (N_eff / nr)",
    }
    p_t3 = META / "test3_coder_to_credit_noise.csv"
    if p_t3.exists():
        df3 = pd.read_csv(p_t3).sort_values("spearman_p").head(10)
        rows3 = []
        for _, r in df3.iterrows():
            oy_raw = str(r["outcome_y"]).strip()
            px_raw = str(r["predictor_x"]).strip()
            oy = out_labels.get(oy_raw, oy_raw)
            if px_raw in pred_labels:
                px = pred_labels[px_raw]
            elif "raw_sd" in px_raw:
                px = "V-Dem Raw Inter-Coder SD (4-Indicator Mean)"
            elif "max_min_beta" in px_raw:
                px = "V-Dem IRT Weight Ratio (Max/Min *_beta)"
            elif "neff_ratio" in px_raw:
                px = "V-Dem Kish Effective Sample Ratio (N_eff / nr)"
            elif "polyarchy_sd" in px_raw:
                px = "V-Dem EDI Posterior SD (v2x_polyarchy_sd)"
            else:
                px = px_raw
            fmt_p = lambda v: "<0.0001" if float(v) < 0.0001 else f"{float(v):.4f}"
            rows3.append(
                f"<tr><td>{html.escape(oy)}</td><td>{html.escape(px)}</td>"
                f"<td class='num'><b>{float(r['spearman_rho']):+.4f}</b></td>"
                f"<td class='num'>{fmt_p(r['spearman_q_fdr'])}</td>"
                f"<td class='num'>{fmt_p(r['ols_p_hc3_ctrl'])}</td>"
                f"<td class='num'>{fmt_p(r['ols_q_fdr'])}</td>"
                f"<td class='num'>{fmt_p(r['ols_p_hc3_regfe'])}</td></tr>"
            )
        t3_html = (
            "<table><thead><tr><th>Downstream Fitch SRM Outcome</th><th>Upstream V-Dem Fragility Predictor</th>"
            "<th class='num'>Spearman &rho;</th><th class='num'>FDR <i>q</i></th>"
            "<th class='num'>HC3 OLS <i>p</i> (+GDP/Pop)</th><th class='num'>OLS FDR <i>q</i></th>"
            "<th class='num'>HC3 <i>p</i> (+Region FE)</th></tr></thead>"
            f"<tbody>{''.join(rows3)}</tbody></table>"
        )
    else:
        t3_html = "<p><em>Run scripts/cross_study/meta_audit_tests_1_to_3.py to populate Test 3 live table.</em></p>"
    return t2_html, t3_html


CSS = """
@page {
    size: A4 portrait;
    margin: 15mm 14mm 16mm 14mm;
    @bottom-left {
        content: "mutursprache.de (ISSN 3056-6541) · Open-Science White Paper III (V-Dem 2017–2026 Reports & Global Audit · v1.4.0)";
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
    font-size: 7.1pt;
    line-height: 1.30;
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
tr.sym-row td { background: #ECFDF5; font-weight: bold; }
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
    max-height: 100mm;
    width: auto;
    height: auto;
    margin: 0 auto 4pt auto;
}
figure.card-fig { padding: 4pt; margin: 4pt 0 6pt 0; }
figure.card-fig img { max-height: 212mm; }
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
.metaphor-box {
    background: #F8FAFC;
    border: 0.6pt solid #CBD5E1;
    border-left: 3.5pt solid #9E2A2B;
    padding: 8pt 10pt;
    margin: 6pt 0 10pt 0;
    font-size: 9.1pt;
    line-height: 1.48;
}
.facts-head {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.6pt;
    font-weight: bold;
    color: #1B365D;
    margin: 10pt 0 5pt 0;
    border-bottom: 1pt solid #CBD5E1;
    padding-bottom: 2.5pt;
}
.page-break { page-break-before: always; break-before: page; }
"""


APPENDIX_PATTERNS = [
    (
        "Pattern #1 — The Global Shrinking Ruler (v5–v16 Retroactive Drift)",
        "The Regional Tape-Measure Metaphor",
        "Imagine an international track meet where the judges re-measure every past sprint every March using a slightly shorter tape measure—except they keep the exact standard meter in Western Europe and North America while shortening the ruler across Africa, the Middle East, Asia, and Earth’s largest nations. Nothing about a runner’s 2010 or 2016 race changed after the finish line, yet every spring the non-Western past looks lower in hindsight.",
        [
            "<b>153 of 179 nations (85.5%) and 75.1% of all country-years moved downward:</b> Auditing 179 contemporary polities across 16 official V-Dem Country-Year releases (<code>v5–v16</code>, 2000–2024) proves <b>153 of 179 countries</b> moved net downward (independent country-level sign test <i>p</i> = 4.32 &times; 10<sup>&minus;23</sup>; fixed <code>v10</code>: <b>136/179</b>, <i>p</i> = 1.91 &times; 10<sup>&minus;12</sup>), alongside 3,349 of 4,457 country-years (75.14%, mean &minus;0.0259; CY sign test <i>p</i> = 8.24 &times; 10<sup>&minus;247</sup>) and 2,432 of 3,562 (68.28%) against fixed <code>v10</code>.",
            "<b>Western symmetry vs. Global South drift:</b> Against fixed <code>v10</code>, Western Europe &amp; North America updated symmetrically—exactly <b>50.0%</b> negative, mean &minus;0.0007 on EDI and +0.0020 positive on LDI (with Switzerland and Denmark recording 0/20 downward years). By contrast, 88.2% of Sub-Saharan Africa, 85.7% of MENA, 80.0% of Eastern Europe &amp; Central Asia, and 93.3% (14 of 15) of Earth’s most populous countries drifted downward.",
            "<b>Silent inside error bands:</b> Across 2,148 global single-step transitions on anchor years 2014 and 2019 (<code>v10 &rarr; v16</code>), only 58 (2.70%) breached the prior release’s 68% HPD interval—allowing cumulative rewriting to reshape global baselines without triggering annual alarms.",
        ],
        "wp3_card_01.png",
        "The Global Shrinking Ruler — Regional asymmetry and verified country-level &amp; country-year sign-test checksums across 179 polities (v5–v16).",
    ),
    (
        "Pattern #2 — The Rewritten History Book (Global RoW Flips &amp; Erased Headlines)",
        "The Self-Editing Almanac Metaphor",
        "Imagine buying an official world almanac in 2020 whose front cover declares: ‘For the first time in 20 years, red countries outnumber blue countries!’ Five years later, the same publisher prints a brand-new cover announcing: ‘For the first time in 20 years, red countries outnumber blue countries!’—because in the meantime they quietly edited the 2020 table back to blue without printing a single correction notice.",
        [
            "<b>Nearly half of all countries had regime history rewritten:</b> Tracking 4,278 country-years (2000–2023) from earliest RoW release (<code>v8–v15</code>) to <code>v16</code> exposes <b>354 tier flips (8.27%)</b> affecting <b>82 of 179 countries (45.8%)</b>, including 187 binary Democracy &harr; Autocracy flips across 49 nations (27.4%)—62.6% of them downgrades (117 vs. 70).",
            "<b>The vanished 2019 &amp; 2021 autocracy majorities (confirmed on balanced <i>n</i> = 178):</b> DR 2020 (<code>v10</code>) headlined an autocracy majority for 2019 (92 Aut vs. 87 Dem; balanced <i>n</i> = 178: 92 vs. 86), and DR 2022 (<code>v12</code>) printed 90 Aut vs. 89 Dem for 2021. By <code>v15</code> (DR 2025), V-Dem retroactively rewrote both years back to democratic majorities (93–86 / balanced 92–86, and 92–87), enabling DR 2025 to re-announce 91 Aut vs. 88 Dem as a ‘first in over 20 years.’",
            "<b>India’s four contradictory breakdown dates:</b> Contemporaneously rated solid ED in 2017–2018 (DR 2018–2019) and ED&minus; in 2019 (DR 2020), India’s transition into Electoral Autocracy was retroactively printed as 2019 (DR 2021), 2020 (DR 2022, also misprinting ‘downgrade to electoral democracy’), 2018 (DR 2024), and 2017 (DR 2025–2026)—with DR 2022 and DR 2024 contradicting their own archived CSVs.",
        ],
        "wp3_card_02.png",
        "The Rewritten History Book — Global RoW flip blast radius, India’s four breakdown dates, balanced n = 178 verification, and the erased DR 2020 milestone.",
    ),
    (
        "Pattern #3 — The Mutiny in the Back Pages (4 of 5 Co-PIs Dissent)",
        "The Engineers Stepping Off the Train Metaphor",
        "Imagine four of the five chief engineers who designed a railway speedometer publishing an open letter in the back of the train company’s annual brochure warning passengers that the company’s headline alarm charts rely on an unofficial third-party cutoff, ignore margins of error, and use ‘inflated language’—while the front cover adds an all-caps disclaimer distancing the brochure from the engineering institute itself.",
        [
            "<b>Four-stage institutional distancing:</b> Front-matter disclaimers escalated from zero disclaimer (2017) &rarr; ‘do not necessarily reflect’ Project/Steering (2018–2022) &rarr; dropping ‘necessarily’ (2023–2024) &rarr; an all-caps <code>DISCLAIMER:</code> in DR 2025–2026 distancing the report from the <b>V-Dem Institute itself</b>.",
            "<b>The India Effect replicated (63.1% of headline drop):</b> On <code>v16</code> (2012–2025, post-<code>.bfill()</code> population series), global population living in democracies dropped <b>&minus;25.74 percentage points</b> (52.2% &rarr; 26.4%). Excluding India alone cuts the drop to <b>&minus;9.51 pp</b> (41.7% &rarr; 32.2%)—confirming India alone drives <b>63.1%</b> of the population-weighted headline.",
            "<b>Unofficial RoW cutoff vs. continuous LDI:</b> Between 2012 and 2025, crisp RoW Liberal Democracies plunged <b>&minus;29.5%</b> (44 &rarr; 31), while nations exceeding <code>LDI &gt; 0.50</code> moved just <b>&minus;1.5%</b> (66 &rarr; 65). In 2025, six Electoral Democracies—including Canada (0.736), Portugal (0.717), Brazil (0.704), and the UK (0.689)—outscored Liberal Democracy Italy (0.642).",
        ],
        "wp3_card_03.png",
        "The Mutiny in the Back Pages — Four-stage disclaimer split and quantitative replication of the four Co-PIs’ objections (Release v1.4.0).",
    ),
    (
        "Pattern #4 — Moving the Statistical Goalposts (68% vs. 95% Standard)",
        "The Hair-Trigger Smoke Alarm Metaphor",
        "Standard empirical science sets its significance alarm at 95% confidence (~2 standard deviations) so routine measurement noise does not trigger constant false emergencies. V-Dem’s Democracy Reports set the alarm at 68% (~1 standard deviation)—a hair-trigger threshold that inflates the count of ‘statistically significant declines’ while leaving an explicit contradiction inside DR 2026 itself.",
        [
            "<b>One-third to over half of 10-year declines vanish at 95%:</b> Over 2015–2025 on <code>v16</code>, V-Dem’s 68% HPD rule flags 52 LDI declines and 51 EDI declines. Switching to an <b>exact two-sided 95% difference test</b> (1.96&middot;&radic;(sd<sub>0</sub><sup>2</sup> + sd<sub>1</sub><sup>2</sup>)) cuts LDI declines by <b>&minus;32.7%</b> (52 &rarr; 35; 133/179 = 74.3% unchanged) and EDI declines by &minus;35.3% (51 &rarr; 33). Under conservative <b>non-overlapping 95% CIs</b>, 10-year LDI declines fall <b>&minus;53.8%</b> (52 &rarr; 24; 148/179 = 82.7% unchanged) and EDI falls &minus;56.9% (51 &rarr; 22).",
            "<b>1-year LDI declines drop to 2 (exact 95%) or 0/179 (non-overlapping 95%):</b> Comparing 2024 to 2025, the 68% HPD rule flags 3 LDI declines; exact 95% difference testing retains only 2, and conservative non-overlapping 95% CIs eliminate 100% (0/179; 178 unchanged, 1 increase).",
            "<b>Clean Elections contradiction inside one PDF:</b> DR 2026’s main text (p. 12) claims electoral cleanliness ‘retracts dramatically,’ yet on page 43 of the exact same report the four Co-PIs document a ‘flat trend’—verified on <code>v16</code> where mean <code>v2xel_frefair</code> among electoral regimes (<code>v2x_elecreg = 1</code>) actually rose <b>+0.0044</b> (0.5767 &rarr; 0.5811) from 2015 to 2025.",
        ],
        "wp3_card_04.png",
        "Moving the Statistical Goalposts — 68% HPD vs. Exact 95% Difference Test and Non-Overlapping 95% CI sensitivity plus the DR 2026 Clean Elections contradiction.",
    ),
    (
        "Pattern #5 — The Global Empty Jury (92.2% Linear / 99.4% &beta;&sup2; Collapse)",
        "The Backstage Soundboard Metaphor (Worldwide)",
        "In White Paper I, we saw that India’s 5 High Court coders collapsed to 2.83 effective judges (2.10 under IRT Fisher-information &beta;&sup2; weights) once V-Dem’s reliability parameters turned two microphones up to 80.2% of the volume. Streaming all 824,711 global rows of <code>v16</code> proves that soundboard effect is not unique to India—it quietly shrinks judicial and media juries across nine out of ten nations on Earth.",
        [
            "<b>92.2% linear / 99.4% &beta;&sup2; fail the 5-coder assumption on High Courts:</b> Nominal <code>nr &lt; 5</code> on <code>v2juhcind</code> is 48.0% (11.2% &le; 3). Computing Kish effective sample size raises the global shortfall to <b>92.2%</b> below 5 under linear <code>*_beta</code> weights (median 3.54; 30.2% &le; 3)—and to <b>99.4% (178/179; 64.8% &le; 3; median 2.67; India 2.10)</b> under IRT Fisher-information <code>&beta;&sup2;</code> weights.",
            "<b>Even Sweden, Australia &amp; 17 media panels collapse below 3:</b> Linear High Court <i>N</i><sub>eff</sub> &le; 3 hits Türkiye (2.58), Ethiopia (2.62), India (2.83), Sweden (2.85), Australia (2.86), and Vietnam (2.97). On Media Censorship (<code>v2mecenefm</code>), 86.6% fall below 5 effective coders (26.3% &le; 3; 96.6% under <code>&beta;&sup2;</code>), including 17 silent breaches passing nominal <code>nr &ge; 5</code> yet collapsing below 3 (Hungary 2.33, DR Congo 2.40).",
            "<b>Uncalibrated local coders outweigh bridges globally:</b> Across all 179 polities, uncalibrated single-country coders receive higher mean <code>*_beta</code> weights than comparative bridge coders in 60.3% of judicial panels, 58.2% of EMB panels, and 57.4% of 2024 election panels.",
        ],
        "wp3_card_05.png",
        "The Global Empty Jury — Worldwide Kish N_eff collapse (both linear &beta; and IRT Fisher-information &beta;&sup2;) and inverted Local-vs.-Bridge weights across all 179 polities (v16).",
    ),
    (
        "Pattern #6 — Calibration Walls Around the World (Bridge Silos &amp; Polarization)",
        "The Uncalibrated World Map Metaphor",
        "Imagine trying to rank 179 restaurants across six continents on one global Michelin ladder when one-third of the countries have zero food critics who ever dine outside their own region—and when critics in Sweden agree almost unanimously while critics in India, the United States, and Mexico disagree ten times as fiercely while all claiming ~89% certainty.",
        [
            "<b>One-third of the planet has zero cross-regional bridges:</b> Across all 179 <code>v16</code> polities, <b>58 countries (32.4%)</b> have zero active 2024–2025 bridge coders linking outside their home region—peaking in Sub-Saharan Africa (41.2%) and Latin America (40.0%).",
            "<b>Stark G20 calibration divide:</b> Five major Asian and G20 polities sit at <b>0.0%</b> cross-regional bridges—India (0/21), Canada (0/7, zero bridges of any kind), South Korea (0/14), Vietnam (0/10), and Philippines (0/8)—versus 52.2% in the USA (12/23), 36.4% in France, 30.8% in Italy, 25.0% in China, and 18.8% in Germany.",
            "<b>10.9&times; polarization gap at identical confidence:</b> Streaming 14.9 GB of deduplicated <code>v9–v16</code> coder archives across 10 focal nations reveals India leads all ten in 2025 inter-coder SD (<b>1.1085</b>; +0.1048 vs. <code>v9</code>), followed by USA (0.9570) and Mexico (0.9121)—<b>10.86&times;</b> Sweden (0.1021) and <b>4.88&times;</b> Germany (0.2271) despite identical ~0.89 self-reported confidence.",
        ],
        "wp3_card_06.png",
        "Calibration Walls Around the World — Global bridge isolation and the 10-polity Confidence–Polarization Paradox.",
    ),
    (
        "Pattern #7 — The Six-Year Impossible Error Bar (Popoviciu Violation, v9–v14)",
        "The 120% Probability Weather Forecast Metaphor",
        "By basic probability theory (Popoviciu’s inequality), any index bounded between 0.00 and 1.00 can never have a standard deviation larger than 0.500—even in the most extreme all-zeros-and-ones scenario imaginable. Printing a 0.63 standard deviation on a [0, 1] scale is like a weather agency forecasting a 125% chance of rain every single day for six years without anyone in the building noticing.",
        [
            "<b>100% of countries and 113,523 all-year cells corrupted for six straight years:</b> Auditing V-Dem’s official archived Country-Year CSVs proves the <code>v2xdl_delib_sd</code> bug was not a PDF typesetting glitch—from <code>v9</code> (DR 2019) through <code>v14</code> (DR 2024), <b>179 of 179 countries (100.0%)</b> carried mathematically impossible SDs between <b>0.596 and 0.666</b> (global median 0.632–0.633), corrupting <b>113,523 of 113,523 all-year historical cells</b> (including 1,074 terminal-year cells) across six editions.",
            "<b>Silently fixed in v15 with zero errata:</b> Between <code>v14</code> and <code>v15</code>, the global median dropped 6.14&times; overnight from 0.632 to 0.103 (0/179 above 0.50; India 0.623 &rarr; 0.114), yet V-Dem issued zero public errata in DR 2025 or its release documentation.",
            "<b>Proof that error bars were decorative:</b> Six consecutive flagship editions reprinted impossible error bars alongside scores while neither V-Dem’s QA pipeline nor external media users caught the violation.",
        ],
        "wp3_card_07.png",
        "The Six-Year Impossible Error Bar — Popoviciu’s inequality violation across 100% of countries and 113,523/113,523 all-year cells in official v9–v14 CSVs.",
    ),
    (
        "Pattern #8 — From Academic Index to Advocacy Megaphone (DR 2017–2026)",
        "The Shifting Lab Report Metaphor",
        "A scientific instrument earns public trust when its annual report reads like a sober laboratory bulletin—leading with margins of error, peer-reviewed sources, and verified arithmetic. Across ten annual editions (620 pages, 295,396 words), V-Dem’s flagship Democracy Reports drifted steadily in the opposite direction: louder crisis vocabulary, vanishing methodological disclosure, activist blog citations, and basic copy-editing failures.",
        [
            "<b>5.89&times; headline / 3.09&times; evaluative-only alarmism surge vs. flat uncertainty:</b> Automated text mining across all 10 PDFs documents headline alarmist lexicon density surging from 21.3 per 10,000 words (DR 2017) and 29.5 (DR 2018) to 125.6 (DR 2025) and 114.2 (DR 2026), while header-stripped evaluative-only crisis vocabulary (excluding <code>autocratiz*</code>) still surged <b>3.09&times;</b> (6.55/6.34 &rarr; 20.64/19.21) as uncertainty vocabulary stayed flat (~11/10k)—driving the Alarm-to-Uncertainty Ratio from 2.25&times; to 10.04&times;.",
            "<b>Cascading decade-long QA failures:</b> Eight straight editions (2018–2025) claimed 71 LDI indicators above a diagram summing to 69; three editions printed Indian statutory errors (citing IPC &sect;124A to ‘The Constitution of India 2017’, confusing defamation with sedition, and conflating UAPA with CAA on secularism); DR 2022 p. 15 misprinted ‘downgrade to electoral democracy in 2020’; and Substack/tracker URLs appeared in DR 2021, 2024, and 2026 (4 of 5 external links in DR 2026).",
            "<b>DR 2026’s peak breakdown:</b> The latest edition deleted the V-Dem Methodology section entirely, printed a 100&times; decimal error twice (calling 40M people ‘0.005%’ of world population instead of 0.5%, pp. 19 &amp; 28), printed page-adjacent onset contradictions (India 2008 Table 4 vs. 2009 p. 24; Peru 2020 Table 4 vs. 2021 p. 23), and verbatim copy-pasted Table 4’s onset dates into Table 5’s ‘Start of Reversal’ column—prompting the four Co-PIs’ explicit rebuke of “inflated language” on page 42.",
        ],
        "wp3_card_08.png",
        "From Academic Index to Advocacy Megaphone — Ten-year rhetoric surge (5.89x headline / 3.09x evaluative-only), citation shift, and DR 2026 forensic smoking guns.",
    ),
]


def build_html() -> str:
    figs = [img_uri(f"wp3_fig{i}_{s}.png") for i, s in [
        (1, "global_retroactive_drift"),
        (2, "row_rewrites_and_india"),
        (3, "copi_sensitivity_dashboard"),
        (4, "global_coder_neff_and_bridges"),
        (5, "conf_polarization_and_sd_bug"),
        (6, "rhetoric_and_defect_timeline"),
    ]]
    t2_html, t3_html = load_cross_study_tables()

    app_pages = []
    for idx, (title, m_label, m_body, facts, card_file, cap) in enumerate(APPENDIX_PATTERNS, 1):
        cu = img_uri(card_file)
        li_html = "".join(f"<li>{f}</li>" for f in facts)
        app_pages.append(
            f'<div class="page-break"></div>'
            f'<h3>{title}</h3>'
            f'<div class="metaphor-box"><b>{html.escape(m_label)}:</b> {m_body}</div>'
            f'<div class="facts-head">The 3 Verified Facts That Show It</div>'
            f'<ul>{li_html}</ul>'
            f'<div class="page-break"></div>'
            f'<figure class="card-fig"><img src="{cu}" alt="WP3 Card {idx:02d}">'
            f'<figcaption><b>Figure A.{idx} (Card {idx:02d}/08, Release v1.4.0):</b> {cap}</figcaption></figure>'
        )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<div class="kicker">Comparative Political Methodology &middot; Open-Science Audit White Paper III &middot; Release v1.4.0 (Full Edition)</div>
<h1>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</h1>
<div class="subtitle">Third White Paper: Scaling the India Stress Test Globally — Cross-National Retroactive Drift (v5–v16), Historical Regime Rewriting (RoW), Quantitative Replication of the Four Co-PIs’ Dissent, Worldwide Effective Sample Collapse (Kish <i>N</i><sub>eff</sub>), Upstream CSV Corruption (Popoviciu Violation), Cross-Study Sovereign-Credit Cascade, and Ten-Year Publication-Layer Forensics</div>
<div class="byline">By Ajay Kumar &nbsp;&middot;&nbsp; Independent Researcher, Münster, Germany &nbsp;&middot;&nbsp; mutursprache.de (ISSN 3056-6541) &nbsp;&middot;&nbsp; CC BY-SA 4.0</div>

<table class="meta-tbl">
  <tbody>
    <tr><th>Author:</th><td>Ajay Kumar (Independent Researcher, Münster, Germany — <i>mutursprache</i>, ISSN 3056-6541)</td></tr>
    <tr><th>Series &amp; Release Date:</th><td>Third White Paper (White Paper III) — December 26, 2026 (Completing the Open-Science V-Dem Audit Trilogy alongside White Paper I [v16 Single-Release Audit, Dec 23] and White Paper II [v5–v16 Longitudinal Audit, Dec 24]; hardened full rebuild: <b>Release v1.4.0</b>, January 1, 2027)</td></tr>
    <tr><th>Audited Corpus &amp; Archive Scope:</th><td>All 10 official V-Dem Annual Democracy Reports (2017–2026; 620 pages, 295,396 words in <code>vdem-archive/democracy-reports/</code>) cross-examined against 36 SHA-256 verified V-Dem CSV archives (23.9 GB, <code>v5–v16</code>) covering all 179 contemporary polities and 824,711 <code>v16</code> coder-level rows (14.9 GB across <code>v9–v16</code>)</td></tr>
    <tr><th>Analytical &amp; Cross-Study Scope:</th><td>Global cross-national stress test (all 179 polities, 6 world regions, G20 &amp; Top-15 populous nations, and 10 longitudinal benchmark polities) paired with publication-layer forensic verification and cross-study linkage to WGI 2026 Sovereign Audit (<code>v2.1</code>, Fitch SRM <i>n</i> = 171) &amp; Grier &amp; Grier (2026) Re-Audit (18-donor SCM)</td></tr>
    <tr><th>Replication Repository:</th><td>https://github.com/ruralhuman/vdem-v16-audit-india (open Python scripts under <code>scripts/wp3_global_reports/wp3_*.py</code> &amp; <code>scripts/cross_study/meta_audit_tests_1_to_3.py</code>; verified summary tables under <code>outputs/wp3_global_reports/</code> &amp; <code>outputs/cross_study/</code>)</td></tr>
    <tr><th>Open License:</th><td>Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) — matching and respecting the V-Dem Institute’s dataset license</td></tr>
  </tbody>
</table>

<div class="notice-box">
  <div class="box-title">Methodological Transparency &amp; AI Assistance Disclaimer</div>
  This Third White Paper—including global multi-version Python ingestion across 16 Country-Year vintages (<code>v5–v16</code>), chunked streaming across 8 deduplicated Coder-Level releases (<code>v9–v16</code>, 14.9 GB), automated PDF-vs.-CSV forensic auditing of all ten V-Dem Annual Democracy Reports (2017–2026), cross-study sovereign-credit and synthetic-control tests, figure and infographic generation, and manuscript drafting—was directed, executed locally against official V-Dem archives, WGI/WJP workbooks, and PDFs, and verified by Ajay Kumar using Google Gemini. Every sign-test <i>p</i>-value, RoW flip count, Kish <i>N</i><sub>eff</sub> value (linear &beta; and &beta;&sup2;), Popoviciu SD check, rhetoric density, cross-study correlation, and figure is directly reproducible from public files using the archived scripts in <code>scripts/</code>.
</div>

<div class="license-box">
  <div class="box-title">License Compliance &amp; Open-Science Attribution Notice (CC BY-SA 4.0)</div>
  The Varieties of Democracy (V-Dem) datasets are published by the V-Dem Institute, University of Gothenburg, under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). In full compliance with V-Dem’s ShareAlike obligation, this audit, together with its derivative CSV tables, figures, infographic cards, and Python scripts, is licensed under CC BY-SA 4.0. Attribute both the V-Dem Institute (Coppedge et al., 2015–2026; Pemstein et al., 2026) and the author (Kumar, 2026c).
</div>

<div class="page-break"></div>
<h2>Abstract</h2>
<p>Our First and Second White Papers (Kumar, 2026a, 2026b) audited the Varieties of Democracy (V-Dem) <code>v16</code> snapshot and twelve-vintage longitudinal archive (<code>v5–v16</code>) using the Republic of India as a stress test. While those audits documented fourteen single-vintage vulnerabilities and 100% unidirectional retroactive downward drift for India, a critical peer-review question remained open: <i>Are these measurement pathologies unique to India, or are they systemic across V-Dem’s 179-country global architecture and amplified by its public-facing flagship Annual Democracy Reports?</i></p>
<p>This Third White Paper answers that question by executing a complete 179-country global audit across 36 official V-Dem CSV archives (<code>v5–v16</code>, 23.9 GB), cross-examining all ten V-Dem Annual Democracy Reports (2017–2026; 620 pages, 295,396 words) directly against their underlying datasets, and linking upstream V-Dem vulnerabilities to downstream sovereign credit ratings and causal synthetic controls. Six primary findings emerge. <b>First</b>, retroactive downward drift is global yet sharply asymmetric between regions: treating countries as independent units, <b>153 of 179 polities (85.5%)</b> moved net downward between earliest archive release and <code>v16</code> (exact country-level sign test <i>p</i> = 4.32 &times; 10<sup>&minus;23</sup>; fixed <code>v10</code>: <b>136/179</b>, 76.0%, <i>p</i> = 1.91 &times; 10<sup>&minus;12</sup>), while at the country-year level 3,349 of 4,457 country-years (75.14%, mean &minus;0.02586, <i>p</i> = 8.24 &times; 10<sup>&minus;247</sup>) fell vs. earliest and 2,432 of 3,562 (68.28%, <i>p</i> = 2.39 &times; 10<sup>&minus;105</sup>) fell against fixed <code>v10</code>. Crucially, Western Europe &amp; North America exhibited symmetric updating (50.0% negative vs. <code>v10</code>, mean &minus;0.00065, LDI +0.00199), whereas 88.2% of Sub-Saharan Africa, 85.7% of MENA, 80.0% of Eastern Europe &amp; Central Asia, and 93.3% (14 of 15) of Earth’s most populous nations drifted downward—with only 2.70% (58/2,148) of single-step shifts breaching prior 68% HPD bands. <b>Second</b>, across <code>v8–v16</code> (2000–2023), 354 of 4,278 country-years (8.27%) retroactively flipped Regimes of the World (RoW) tier across 82 countries (45.8%), including 187 binary Democracy &harr; Autocracy flips across 49 countries (27.4%)—retroactively erasing DR 2020’s landmark 92–87 autocracy majority (balanced <i>n</i> = 178: 92–86 &rarr; 86–92) only to re-announce the same milestone in DR 2025, while printing four contradictory breakdown dates for India (2019, 2020, 2018, 2017). <b>Third</b>, quantitative replication of the dissenting back-page commentaries published in DR 2024–2026 by four of V-Dem’s own five Principal Investigators (Coppedge, Gerring, Knutsen, &amp; Teorell) confirms that India alone drives <b>63.1%</b> of the 2012–2025 global democratic population decline (post-<code>.bfill()</code>: &minus;25.74 pp all vs. &minus;9.51 pp ex-India); replacing crisp RoW Liberal Democracy cutoffs with continuous <code>LDI &gt; 0.50</code> shrinks the 2012–2025 decline from &minus;29.5% to <b>&minus;1.5%</b>; applying exact two-sided 95% difference tests cuts 10-year LDI declines by &minus;32.7% (52 &rarr; 35; 1-yr = 2) while conservative non-overlapping 95% CIs cut them by &minus;53.8% (52 &rarr; 24) and eliminate 100% of 2024–2025 LDI declines (0/179); and global Clean Elections among electoral regimes actually rose +0.0044 (2015–2025)—contradicting DR 2026’s main text. <b>Fourth</b>, globalizing coder-level forensics across all 824,711 <code>v16</code> rows proves that <b>92.2%</b> of all countries fall below Kish <i>N</i><sub>eff</sub> &lt; 5 on High Court Independence under linear <code>*_beta</code> weights (30.2% &le; 3, median 3.54, including Sweden 2.85 and Australia 2.86)—rising to <b>99.4% (178/179; 64.8% &le; 3; India 2.10)</b> under IRT Fisher-information <code>&beta;&sup2;</code> weights—while 32.4% (58/179) have zero active cross-regional bridge coders and India’s 2025 inter-coder SD (1.1085) is 10.86&times; Sweden’s (0.1021) at identical ~0.89 expert confidence. <b>Fifth</b>, upstream CSV auditing exposes a six-year mathematical violation of Popoviciu’s inequality: from <code>v9</code> through <code>v14</code>, official CSVs shipped impossible <code>v2xdl_delib_sd</code> values of <b>0.596–0.666</b> (&gt;0.500 maximum on [0, 1]) for 179 of 179 countries—corrupting <b>113,523 / 113,523 all-year historical cells (100.0%)</b>, including 1,074 terminal-year cells—before silently fixing them in <code>v15</code> (0.103) with zero errata. <b>Sixth</b>, automated text forensics across all ten Democracy Reports document a <b>5.89&times;</b> surge in headline alarmist lexicon density (21.3 &rarr; 125.6 per 10,000 words; header-stripped evaluative-only ex-<code>autocratiz*</code>: <b>3.09&times;</b>), a four-stage front-cover disclaimer escalation distancing DR 2025–2026 from the V-Dem Institute itself, deletion of the Methodology section in DR 2026, partisan Substack/tracker URLs (DR 2021, 2024, 2026), DR 2022 p. 15’s literal typo (“downgrade to electoral democracy”), DR 2026’s 100&times; decimal error printed twice (0.005% vs. 0.5%), page-adjacent onset contradictions (India 2008 vs. 2009; Peru 2020 vs. 2021), and verbatim Table 4&rarr;5 copy-paste corruption. Cross-study tests (Section 9) confirm that these upstream vulnerabilities flip causal synthetic-control inference and directly predict sovereign credit-rating noise across 171 nations. We conclude with an inoculation matrix, six governance reforms, full local replication checksums, and an eight-card plain-English companion (Appendix A).</p>

<h2>1. Introduction: From Single-Country Stress Test to Global &amp; Publication-Layer Audit</h2>
<p>Any single-country methodological audit faces an immediate and legitimate peer-review test: <i>Does the critique uncover genuine structural flaws in the measurement instrument, or does it merely highlight an unusual outlier?</i> White Paper I (Kumar, 2026a) audited V-Dem Version 16 cross-sectionally through the Republic of India, while White Paper II (Kumar, 2026b) audited 36 multi-version CSVs (<code>v5–v16</code>) to demonstrate 25-of-25 unidirectional downward retroactive drift for India. Both papers deliberately drew a strict scientific boundary: they did not adjudicate domestic Indian political debates, but tested whether V-Dem’s statistical pipeline satisfied its own documented assumptions.</p>
<p>This Third White Paper removes any remaining single-country ambiguity by extending the forensic pipeline in three decisive directions. First, we scale every core longitudinal and coder-level diagnostic across all 179 contemporary polities, six world regions, the G20, and Earth’s 15 most populous nations. Second, we audit the publication layer—all ten flagship V-Dem Annual Democracy Reports (2017 through 2026, spanning 620 pages and 295,396 words)—directly against V-Dem’s archived Country-Year CSVs (<code>v7–v16</code>). Because journalists, ministries, ESG raters, and parliamentary briefings rarely download 400 MB CSVs or parse 500-page codebooks, the Annual Democracy Reports are the primary transmission belt translating V-Dem’s latent-variable estimates into global governance narratives. Third, in Release <code>v1.4.0</code>, we connect V-Dem’s upstream measurement flaws directly to downstream policy and market channels (World Bank WGI 2026, Fitch Sovereign Rating Model, and peer-reviewed synthetic-control studies).</p>
<p>Cross-examining those ten flagship publications reveals an extraordinary institutional rupture that has gone largely unreported in mainstream media: between 2024 and 2026, four of V-Dem’s own five Principal Investigators (Michael Coppedge, John Gerring, Carl Henrik Knutsen, and Jan Teorell) began publishing formal dissenting commentaries in the back pages of the Democracy Reports, explicitly criticizing the reports’ reliance on unofficial crisp regime categories, population-weighting distortions, neglect of 95% statistical uncertainty, and “inflated language” (DR 2026, p. 42)—at the exact moment front-cover disclaimers were rewritten to distance the reports from the V-Dem Institute itself.</p>

<h2>2. Trilogy Architecture: What White Paper III Adds Beyond White Papers I &amp; II</h2>
<p>To orient peer reviewers and independent replicators across the full three-paper series, Table 2.1 maps the progression from White Paper I (single-vintage dataset internals) through White Paper II (India longitudinal archive forensics, hardened in <code>v1.3.4</code>) to White Paper III (179-country global generalization, ten-year Democracy Report verification, and cross-study sovereign-credit linkage).</p>

<div class="tbl-cap">Table 2.1: Progression of the Open-Science V-Dem Audit Trilogy (White Papers I, II &amp; III · Hardened v1.4.0)</div>
<table>
  <thead>
    <tr><th style="width:17%;">Audit Dimension</th><th style="width:25%;">White Paper I (Dec 23, 2026)</th><th style="width:27%;">White Paper II (Dec 24, 2026)</th><th style="width:31%;">White Paper III (Dec 26, 2026 · v1.4.0)</th></tr>
  </thead>
  <tbody>
    <tr><td><b>Core Scope</b></td><td>Single-vintage <code>v16</code> snapshot (2 CSVs + 7 <code>v16</code> PDF manuals); India stress test.</td><td>12-release longitudinal archive (36 CSVs, 23.9 GB, <code>v5–v16</code>); India drift &amp; coder churn.</td><td>All 179 polities (<code>v5–v16</code>) + all 10 Annual Democracy Reports (2017–2026, 620 pp., 295,396 words) + WGI/Fitch/SCM cross-study tests.</td></tr>
    <tr><td><b>Retroactive Drift &amp; Regime History</b></td><td>Flagged hindsight UI conceptually (Flaw #10).</td><td>Proved 25/25 downward years for India (mean &minus;0.0453), 33 canonical anchor rows &amp; 0/1,402 <code>v2x_polyarchy</code> step HPD breaches (<code>&ge;v11.0</code>).</td><td>Proves global downward asymmetry (153/179 nations, <i>p</i> = 4.32e-23; 75.14% of 4,457 CYs; West 50.0% vs. Global South 80–88%) &amp; 354 RoW flips (49 nations binary-flipped; balanced <i>n</i> = 178).</td></tr>
    <tr><td><b>Coder-Level Forensics</b></td><td>39 active India coders in <code>v16</code>: South Asian Silo, Kish <i>N</i><sub>eff</sub> = 2.83 (2.10 &beta;&sup2;), inverted <code>*_beta</code>.</td><td>India <code>v9–v16</code> (14.9 GB): <code>v13</code> surge (47 coders / 7,211 rows) &amp; Confidence–Polarization Paradox (post-2014 SD 1.30–1.40).</td><td>All 824,711 <code>v16</code> rows globally (92.2% linear / 99.4% &beta;&sup2; judicial <i>N</i><sub>eff</sub> &lt; 5; 32.4% zero cross-region bridges) + 10-nation <code>v9–v16</code> polarization benchmark.</td></tr>
    <tr><td><b>Publication &amp; Institutional Audit</b></td><td><code>v16</code> technical manual QC slips (Heywood cases, ghost Appendix F, legacy WGI vintage note).</td><td>Legacy archive packaging quirks (semicolon <code>v6</code> + decimal commas, <code>v11/v11.1</code> byte-identical dupes).</td><td>10-year DR forensics: 4-stage disclaimer split, Co-PI dissent replication (Exact 95% Diff &amp; Non-Overlap 95%), 113,523-cell Popoviciu SD bug, 5.89&times; / 3.09&times; alarmism, DR 2022/2026 verbatim bugs.</td></tr>
    <tr><td><b>Visual &amp; Replication Artifacts</b></td><td>6 figures + 14 Appendix A plates (<code>audit_vdem_v16*.py</code>).</td><td>3 refreshed 300-DPI longitudinal figures + updated 6-panel Appendix A poster.</td><td>6 global/forensic figures (300 DPI) + 8 programmatic Appendix A plates + <code>scripts/wp3_global_reports/wp3_*.py</code> &amp; <code>meta_audit_tests_1_to_3.py</code>.</td></tr>
  </tbody>
</table>

<div class="key-box">
  <div class="box-title">Key Takeaway: Closing the “Single-Country Cherry-Picking” Objection</div>
  Scaling our forensic pipeline to all 179 nations proves that every structural vulnerability documented in White Papers I and II operates globally—and reveals an even deeper asymmetry: Western democracies experience symmetric historical updating and tight coder consensus (Sweden SD = 0.10), whereas the Global South and mega-federations absorb systematic downward revision drift, regional bridge isolation, and 5&times;–11&times; higher expert polarization.
</div>

<h2>3. Master Inventory of Eight Global &amp; Publication-Layer Patterns</h2>
<p>Table 3.1 synthesizes the eight verified empirical and documentary patterns uncovered across our 179-country archive audit and ten-year Democracy Report forensics, linking each pattern to its exact hardened <code>v1.4.0</code> quantitative checksum and Appendix A explainer card.</p>

<div class="tbl-cap">Table 3.1: Master Inventory of Verified Global &amp; Publication-Layer Patterns (V-Dem v5–v16 &amp; DR 2017–2026)</div>
<table>
  <thead>
    <tr><th style="width:4%;">#</th><th style="width:19%;">Pattern / Structural Flaw</th><th style="width:14%;">Audit Layer</th><th style="width:36%;">Verified Empirical Evidence (v1.4.0)</th><th style="width:27%;">Institutional / Analytical Impact</th></tr>
  </thead>
  <tbody>
    <tr><td><b>1</b></td><td><b>Asymmetric Global Retroactive Downward Drift</b></td><td>Global CY (<code>v5–v16</code>)</td><td>153/179 nations (85.5%, <i>p</i> = 4.32e-23) &amp; 3,349/4,457 CYs (75.14%, <i>p</i> = 8.24e-247) down vs. earliest; fixed <code>v10</code>: 136/179 (<i>p</i> = 1.91e-12); West 50.0% (&minus;0.0007) vs. Africa 88.2%, MENA 85.7%, Top-15 pop 93.3%.</td><td>Historical baselines are non-stationary and regionally asymmetric; only 2.70% (58/2,148) breach 68% HPD per step.</td></tr>
    <tr><td><b>2</b></td><td><b>Retroactive Regime Rewriting (RoW) &amp; Erased Milestones</b></td><td>Global CY (<code>v8–v16</code>) + DR PDFs</td><td>354/4,278 CYs (8.27%) flipped tier across 82 nations (45.8%); 187 binary flips across 49 nations (27.4%). DR 2020 92–87 majority erased (balanced <i>n</i> = 178: 92–86 &rarr; 86–92), then re-announced in DR 2025.</td><td>Invalidates cross-vintage regime counts and yields 4 conflicting India breakdown dates (2019, 2020, 2018, 2017).</td></tr>
    <tr><td><b>3</b></td><td><b>4-of-5 Co-PI Institutional Schism &amp; India Effect</b></td><td><code>v16</code> CY + DR 2017–2026</td><td>4-stage disclaimer distances DR 2025–26 from V-Dem Institute itself. India drives 63.1% of post-<code>.bfill()</code> democratic pop drop (&minus;25.74 pp vs. &minus;9.51 pp); <code>LDI &gt; 0.50</code> fell &minus;1.5% vs. RoW LD &minus;29.5%.</td><td>Separates the academic V-Dem dataset from Democracy Report advocacy; 6 EDs outscore LD Italy (0.642) in 2025.</td></tr>
    <tr><td><b>4</b></td><td><b>68% vs. 95% Significance Double Standard</b></td><td><code>v16</code> CY + DR 2026</td><td>Exact 95% diff cuts 10-yr LDI declines &minus;32.7% (52 &rarr; 35; 74.3% flat; 1-yr = 2); non-overlapping 95% CIs cut &minus;53.8% (52 &rarr; 24; 82.7% flat; 1-yr = 0/179). Clean Elections (<code>elecreg = 1</code>) rose +0.0044.</td><td>Loose ~1 SD bounds inflate headline backsliding counts and directly contradict DR 2026’s own Clean Elections prose.</td></tr>
    <tr><td><b>5</b></td><td><b>Global Kish <i>N</i><sub>eff</sub> Collapse &amp; Inverted <code>*_beta</code></b></td><td><code>v16</code> Coder (824k rows)</td><td>92.2% linear (<b>99.4% &beta;&sup2;</b>, 64.8% &le; 3, India 2.10) fall below <i>N</i><sub>eff</sub> &lt; 5 on High Courts (30.2% &le; 3 linear, med 3.54, incl. Sweden 2.85); 86.6% on Media (17 silent breaches). Local &gt; Bridge <code>*_beta</code> in 60.3%.</td><td>Nominal <code>*_nr</code> conceals severe effective-jury collapse across 8–9 in 10 nations (nearly 100% under &beta;&sup2;) on core judicial/media indicators.</td></tr>
    <tr><td><b>6</b></td><td><b>Global Bridge-Coder Isolation &amp; Polarization Gap</b></td><td><code>v9–v16</code> Coders (14.9 GB)</td><td>58/179 nations (32.4%) have 0 cross-regional active bridges (India 0/21, Canada 0/7, S. Korea 0/14 vs. USA 52.2%). India SD (1.1085) = 10.86&times; Sweden (0.1021).</td><td>Global league tables conflate tightly consensual Western panels with unanchored, fiercely polarized panels at identical ~0.89 confidence.</td></tr>
    <tr><td><b>7</b></td><td><b>6-Year Popoviciu SD Violation in Official CSVs</b></td><td><code>v9–v16</code> CY CSVs + PDFs</td><td>Official CSVs (<code>v9–v14</code>) shipped <code>v2xdl_delib_sd</code> = 0.596–0.666 (&gt;0.500 max on [0, 1]) for 179/179 nations—<b>113,523 / 113,523 all-year cells</b> (incl. 1,074 terminal-year); silently fixed in <code>v15</code> (0.103).</td><td>Proves absence of automated bounds validation in V-Dem’s release pipeline and zero errata governance.</td></tr>
    <tr><td><b>8</b></td><td><b>Rhetorical Escalation &amp; Editorial Breakdown</b></td><td>10 DR PDFs (295,396 words)</td><td>Alarmist density jumped 21.3 &rarr; 125.6/10k (5.89&times;; header-stripped evaluative-only ex-<code>autocratiz*</code>: 3.09&times;); 69 vs. 71 bug (8 yrs); 3 Indian legal errors; DR 2022 typo; DR 2026 dropped Methodology, 0.005% 100&times; bug, onset clashes &amp; Table 4&rarr;5 paste.</td><td>Documents systematic shift from academic reporting to partisan/activist framing amid collapsing editorial QA.</td></tr>
  </tbody>
</table>

<h2>4. Global Retroactive Revision Drift Across 179 Polities (v5–v16)</h2>
<p>In White Paper II, holding India’s historical calendar years constant across twelve releases revealed 25 of 25 overlapping years (2000–2024) revised downward. Executing <code>scripts/wp3_global_reports/wp3_global_retroactive_drift.py</code> across all 16 canonical Country-Year vintages (<code>v5</code> through <code>v16</code>, explicitly resolving <code>V-Dem-DS-CY+Others-v6.csv</code>’s semicolon delimiters and European decimal commas) tests whether that drift is unique to India or embedded across the entire V-Dem system.</p>
<p>The global sign test is decisive at both the independent country level and the country-year level. Treating each of the 179 contemporary polities as a single independent unit—eliminating any concern about within-country serial autocorrelation—<b>153 of 179 countries (85.5%)</b> moved net downward between their earliest archive release and <code>v16</code> (exact two-sided binomial sign test <b><i>p</i> = 4.32 &times; 10<sup>&minus;23</sup></b>). Across all 4,457 overlapping country-years (2000–2024), 3,349 (75.14%) revised downward (mean &Delta; = &minus;0.02586, median &minus;0.02145; CY sign test <i>p</i> = 8.24 &times; 10<sup>&minus;247</sup>), and 16 nations—including India, Comoros, Philippines, Lebanon, Nicaragua, Venezuela, Iran, Vietnam, and Ethiopia—revised downward in 25 of 25 consecutive years.</p>
<p>Eliminating vintage confounding via a strict fixed-vintage control comparing <code>v16</code> against <code>v10</code> across 2000–2019 preserves the asymmetry intact: <b>136 of 179 countries (76.0%, country-level <i>p</i> = 1.91 &times; 10<sup>&minus;12</sup>)</b> and 2,432 of 3,562 country-years (68.28%, mean &minus;0.01128, median &minus;0.00800, <i>p</i> = 2.39 &times; 10<sup>&minus;105</sup>) shifted downward. Under this fixed-vintage benchmark, India ranks #12 most downwardly revised out of 179 nations (mean &minus;0.0401).</p>
<p>Disaggregating by world region and population tier exposes a striking structural divide (Table 4.1 and Figure 1). <b>Western Europe &amp; North America</b> exhibits textbook statistical symmetry against <code>v10</code>: exactly <b>50.0%</b> of nations moved downward, with a near-zero mean EDI shift (&minus;0.00065) and a positive LDI shift (+0.00199); Switzerland and Denmark recorded 0 of 20 downward years. Every non-Western region drifted sharply downward, led by Sub-Saharan Africa (88.2% net downward, mean &minus;0.01662 vs. <code>v10</code> / &minus;0.03734 vs. earliest) and MENA (85.7%, &minus;0.01282 / &minus;0.03401). Simultaneously, Earth’s Top-15 most populous nations drifted downward at a 93.3% rate (14 of 15 vs. <code>v10</code>; mean &minus;0.03993 vs. earliest, compared to &minus;0.02453 for smaller states). Yet across 2,148 global single-step transitions on anchor years 2014 and 2019 (<code>v10 &rarr; v16</code>), only 58 (2.70%) breached the prior release’s 68% HPD interval—confirming that silent cumulative revisionism operates worldwide.</p>

<div class="tbl-cap">Table 4.1: Regional &amp; Population-Tier Asymmetry in Global Retroactive Drift (V-Dem v5–v16, 179 Polities)</div>
<table>
  <thead>
    <tr><th>Region / Population Group</th><th class="num">Countries</th><th class="num">Mean &Delta; EDI (v16&minus;Earliest)</th><th class="num">% Net Down (Earliest)</th><th class="num">Mean &Delta; EDI (v16&minus;v10)</th><th class="num">% Net Down (v16&minus;v10)</th><th class="num">Mean &Delta; LDI (v16&minus;v10)</th></tr>
  </thead>
  <tbody>
    <tr><td>Sub-Saharan Africa</td><td class="num">51</td><td class="num">&minus;0.0373</td><td class="num"><b>96.1%</b></td><td class="num">&minus;0.0166</td><td class="num"><b>88.2%</b></td><td class="num">&minus;0.0106</td></tr>
    <tr><td>MENA</td><td class="num">21</td><td class="num">&minus;0.0340</td><td class="num"><b>95.2%</b></td><td class="num">&minus;0.0128</td><td class="num"><b>85.7%</b></td><td class="num">&minus;0.0024</td></tr>
    <tr><td>Asia &amp; Pacific</td><td class="num">28</td><td class="num">&minus;0.0295</td><td class="num">82.1%</td><td class="num">&minus;0.0128</td><td class="num">67.9%</td><td class="num">&minus;0.0050</td></tr>
    <tr><td>Eastern Europe &amp; Central Asia</td><td class="num">30</td><td class="num">&minus;0.0237</td><td class="num"><b>93.3%</b></td><td class="num">&minus;0.0095</td><td class="num"><b>80.0%</b></td><td class="num">&minus;0.0039</td></tr>
    <tr><td>Latin America &amp; Caribbean</td><td class="num">25</td><td class="num">&minus;0.0150</td><td class="num">76.0%</td><td class="num">&minus;0.0099</td><td class="num">72.0%</td><td class="num">&minus;0.0053</td></tr>
    <tr class="sym-row"><td>Western Europe &amp; North America</td><td class="num">24</td><td class="num">&minus;0.0038</td><td class="num">58.3%</td><td class="num">&minus;0.0007</td><td class="num">50.0%</td><td class="num">+0.0020</td></tr>
    <tr class="hi-row"><td><i>Top-15 Most Populous Polities</i></td><td class="num"><i>15</i></td><td class="num"><b>&minus;0.0399</b></td><td class="num">—</td><td class="num"><b>&minus;0.0158</b></td><td class="num"><b>93.3%</b></td><td class="num">—</td></tr>
    <tr><td><i>All Other Polities (n = 164)</i></td><td class="num"><i>164</i></td><td class="num">&minus;0.0245</td><td class="num">—</td><td class="num">&minus;0.0109</td><td class="num">74.4%</td><td class="num">—</td></tr>
  </tbody>
</table>

<figure>
  <img src="{figs[0]}" alt="WP3 Figure 1">
  <figcaption><b>Figure 1: Global Retroactive Downward Drift Across V-Dem v5–v16 (179 Polities; Country-Level Sign Test 153/179, <i>p</i> = 4.32e-23).</b> Panel A contrasts regional mean revision deltas (<code>v16 &minus; earliest</code> and fixed-vintage <code>v16 &minus; v10</code>), demonstrating statistical symmetry in Western Europe &amp; North America (50.0% negative vs. <code>v10</code>) against steep downward drift across the Global South. Panel B plots fixed-year revision trajectories globally versus India (25/25 years negative; 2016 trough &minus;0.1244 vs. <code>v7.0</code>). Source: <code>scripts/wp3_global_reports/wp3_global_retroactive_drift.py</code>.</figcaption>
</figure>

<h2>5. Retroactive Regime Rewriting (RoW, v8–v16) &amp; The Erased Autocracy Majority</h2>
<p>When continuous scores drift silently across crisp categorical thresholds, historical regime classifications flip retroactively. Running <code>scripts/wp3_global_reports/wp3_row_vintage_flips.py</code> across all nine releases publishing <code>v2x_regime</code> (<code>v8</code> through <code>v16</code>; 4,278 country-years spanning 2000–2023) demonstrates that <b>354 country-years (8.27%)</b> changed Regimes of the World tier between their earliest archive appearance and <code>v16</code> (191 downgrades vs. 163 upgrades), affecting <b>82 of 179 countries (45.8%)</b>. More consequentially, <b>187 country-years</b> crossed the binary Democracy &harr; Autocracy divide across <b>49 unique countries (27.4%)</b>, skewed 62.6% toward retroactive downgrades (117 Democracy &rarr; Autocracy vs. 70 Autocracy &rarr; Democracy). Countries with the largest binary rewrite counts include Bosnia and Herzegovina (18 yrs), Kosovo (12 yrs), Tanzania (12 yrs downgraded), Lebanon (9 yrs downgraded), Zambia (8 yrs downgraded), Papua New Guinea (8 yrs), Comoros (7 yrs), Bangladesh (6 yrs), and Philippines (5 yrs).</p>
<p>This retroactive rewriting directly contradicts two of V-Dem’s highest-profile public narratives (Table 5.1 and Figure 2):</p>
<ul>
  <li><b>The Vanished Global Autocracy Majority (DR 2020 vs. DR 2025, confirmed on balanced <i>n</i> = 178):</b> In DR 2020 (<code>v10</code>, pp. 6 &amp; 13), V-Dem headlined: <i>“For the first time since 2001, autocracies are in the majority: 92 countries”</i> (vs. 87 democracies in 2019; balanced <i>n</i> = 178 panel: 92 Aut vs. 86 Dem). Two years later, DR 2022 (<code>v12</code>) recorded another autocracy majority for 2021 (90 Aut vs. 89 Dem; balanced: 90 vs. 88). Yet by <code>v15</code> (DR 2025), V-Dem retroactively rewrote both 2019 (to 93 Dem vs. 86 Aut; balanced 92–86) and 2021 (to 92 Dem vs. 87 Aut; balanced 91–87), enabling DR 2025 (p. 6) to headline: <i>“The world has fewer democracies (N = 88) than autocracies (N = 91) for the first time in over 20 years”</i>—silently erasing its own 2020 milestone without disclosure.</li>
  <li><b>India’s Four Contradictory Breakdown Dates:</b> Contemporaneous editions classified India as an unambiguous Electoral Democracy (ED) for 2017 and 2018 (DR 2018–2019) and ED&minus; for 2019 (DR 2020). Subsequent editions retroactively assigned four different dates for India’s transition into Electoral Autocracy: <b>2019</b> in DR 2021 (<code>v11</code>, p. 14 fn. 29—even while Table 3 on p. 31 still coded 2020 as uncertain EA+), <b>2020</b> in DR 2022 (p. 15, also misprinting <i>“downgrade to electoral democracy”</i>), <b>2018</b> in DR 2024 (p. 25), and <b>2017</b> in DR 2025–2026. Auditing the raw CSVs proves the dataset jumped from None (<code>v8–v10</code>) &rarr; 2019 (<code>v11–v12</code>) &rarr; 2017 (<code>v13–v16</code>)—meaning DR 2022 and DR 2024 contradicted their own underlying CSVs.</li>
</ul>

<div class="tbl-cap">Table 5.1: Contemporaneous vs. Retroactive Global Democracy/Autocracy Counts (Full &amp; Balanced n = 178) &amp; India’s Shifting Breakdown Dates (v8–v16)</div>
<table>
  <thead>
    <tr><th>Year</th><th>Release</th><th>Contemp. Dem/Aut</th><th>v15 Retro Dem/Aut</th><th>v16 Retro Dem/Aut</th><th>Balanced (n=178) Contemp &rarr; v16</th><th>India Contemp. &rarr; v16</th><th>Documented Editorial / Vintage Contradiction</th></tr>
  </thead>
  <tbody>
    <tr><td>2017</td><td>v8 (DR 18)</td><td>95 / 83</td><td>96 / 83</td><td>93 / 86</td><td>—</td><td>ED &rarr; EA+</td><td>India contemporaneously solid ED; flipped to EA+ in v13–v16.</td></tr>
    <tr><td>2018</td><td>v9 (DR 19)</td><td>99 / 80</td><td>94 / 85</td><td>94 / 85</td><td>98/80 &rarr; 93/85</td><td>ED &rarr; EA+</td><td>India rated solid ED in DR 2019; retroactively flipped to EA+ in v13+.</td></tr>
    <tr class="hi-row"><td><b>2019</b></td><td><b>v10 (DR 20)</b></td><td><b>87 / 92</b></td><td><b>93 / 86</b></td><td><b>93 / 86</b></td><td><b>86/92 &rarr; 92/86</b></td><td>ED&minus; &rarr; EA</td><td>DR 2020 autocracy majority (+5 full; +6 bal.) retroactively erased to &minus;7 / &minus;6 in v15/v16.</td></tr>
    <tr><td>2020</td><td>v11 (DR 21)</td><td>92 / 87</td><td>93 / 86</td><td>92 / 87</td><td>91/87 &rarr; 91/87</td><td>EA+ &rarr; EA</td><td>DR 2021 fn. 29 claims high-certainty EA from 2019 despite 2020 EA+.</td></tr>
    <tr><td>2021</td><td>v12 (DR 22)</td><td>89 / 90</td><td>92 / 87</td><td>92 / 87</td><td>88/90 &rarr; 91/87</td><td>EA &rarr; EA</td><td>Second autocracy majority erased; p. 15 misdates India EA to 2020 &amp; prints “electoral democracy”.</td></tr>
    <tr><td>2022</td><td>v13 (DR 23)</td><td>90 / 89</td><td>90 / 89</td><td>91 / 88</td><td>89/89 &rarr; 90/88</td><td>EA &rarr; EA</td><td>CSV silently pushes India’s first EA year back from 2019 to 2017.</td></tr>
    <tr><td>2023</td><td>v14 (DR 24)</td><td>91 / 88</td><td>90 / 89</td><td>90 / 89</td><td>90/88 &rarr; 89/89</td><td>EA &rarr; EA</td><td>DR 2024 p. 25 dates India EA to 2018 (contradicting own v14 CSV = 2017).</td></tr>
    <tr class="hi-row"><td><b>2024</b></td><td><b>v15 (DR 25)</b></td><td><b>88 / 91</b></td><td><b>88 / 91</b></td><td><b>86 / 93</b></td><td><b>87/91 &rarr; 85/93</b></td><td>EA &rarr; EA</td><td>Re-announces autocracy majority “for the first time in over 20 years.”</td></tr>
    <tr><td>2025</td><td>v16 (DR 26)</td><td>87 / 92</td><td>—</td><td>87 / 92</td><td>86/92 &rarr; 86/92</td><td>EA &rarr; EA</td><td>Retains 2008/09 ERT onset clash (Table 4 vs. p. 24) &amp; 2017 EA breakdown date.</td></tr>
  </tbody>
</table>

<figure>
  <img src="{figs[1]}" alt="WP3 Figure 2">
  <figcaption><b>Figure 2: Retroactive Regime Rewriting (v8–v16).</b> Panel A maps India’s exact <code>v2x_regime_amb</code> label for fixed calendar years 2014–2025 across nine consecutive releases, visualizing how 2017–2019 migrated from green (ED/ED&minus;) to amber/crimson (EA+/EA). Panel B plots the global Autocracies-minus-Democracies gap contemporaneously versus retroactively in <code>v15</code> and <code>v16</code>, illustrating how DR 2020’s headline (+5) was erased before DR 2025 re-announced the milestone. Source: <code>scripts/wp3_global_reports/wp3_row_vintage_flips.py</code>.</figcaption>
</figure>

<h2>6. The Internal Institutional Schism: Replicating the Four Co-PIs’ Dissent (DR 2024–2026)</h2>
<p>A forensic reading of front-cover disclaimers across all ten Democracy Reports reveals an accelerating four-stage institutional split inside Gothenburg. <b>Stage 0 (DR 2017):</b> No disclaimer; the report spoke directly for the V-Dem Project. <b>Stage 1a (DR 2018–2022):</b> Added that views <i>“do not necessarily reflect an official position of the V-Dem Project or the V-Dem Steering Committee.”</i> <b>Stage 1b (DR 2023–2024):</b> Dropped the qualifier “necessarily” while still branding the report “a signature publication of the V-Dem Institute.” <b>Stage 2 (DR 2025–2026):</b> Stripped “signature publication” and printed an all-caps <code>DISCLAIMER: The views and opinions expressed in the Democracy Report do not reflect an official position of the larger V-Dem Project, the V-Dem Steering Committee, or the V-Dem Institute</code>—coinciding with Staffan I. Lindberg stepping down as Institute Director to house the Democracy Report, RoW, ERT, and V-Party under a separate policy center.</p>
<p>Simultaneously, four of V-Dem’s five Principal Investigators (Coppedge, Gerring, Knutsen, &amp; Teorell) inserted formal dissenting essays inside DR 2024, DR 2025, and DR 2026 (pp. 41–43), explicitly critiquing <i>“particular aggregation procedures, lack of attention to uncertainty, and inflated language—which lead to some interpretations that we do not endorse”</i> (DR 2026, p. 42). Executing <code>scripts/wp3_global_reports/wp3_copi_sensitivity_matrix.py</code> on <code>v16</code> quantitatively verifies all four pillars of the Co-PI rebellion (Table 6.1 and Figure 3):</p>
<ol>
  <li><b>Population-Weighting Distortion (“The India Effect”):</b> Between 2012 and 2025, equal-weighted global EDI fell a modest &minus;0.0452 (0.5280 &rarr; 0.4828), whereas population-weighted EDI plunged &minus;0.1107 (0.4874 &rarr; 0.3767). Using the hardened post-<code>.bfill()</code> population series, the headline share of humanity living in democracies fell <b>&minus;25.74 percentage points</b> (52.2% &rarr; 26.4%); excluding India alone shrinks that drop to <b>&minus;9.51 pp</b> (41.7% &rarr; 32.2%), proving India alone accounts for <b>63.1%</b> of the entire global population headline.</li>
  <li><b>Crisp RoW Cutoffs vs. Continuous Thresholds &amp; Low Face Validity:</b> The Co-PIs emphasize that RoW is not an official V-Dem index. From 2012 to 2025, crisp RoW Liberal Democracies dropped <b>&minus;29.5%</b> (44 &rarr; 31), whereas countries exceeding <code>LDI &gt; 0.50</code> declined just <b>&minus;1.5%</b> (66 &rarr; 65). In 2025, six Electoral Democracies—Canada (0.736), Portugal (0.717), Brazil (0.704), United Kingdom (0.689), Jamaica (0.679), and Poland (0.645)—scored strictly higher on LDI than Liberal Democracy Italy (0.642), with nine Liberal Democracies (including Cyprus 0.664, Trinidad &amp; Tobago 0.668, Barbados 0.679, Seychelles 0.680, Taiwan 0.704, Lithuania 0.712, Iceland 0.720, and Japan 0.734) scoring below Electoral Democracy Canada.</li>
  <li><b>The 68% vs. 95% Significance Double Standard (Exact Diff &amp; Non-Overlapping CIs):</b> Main reports declare “statistically significant” decline using non-overlapping 68% HPD (~1 SD) intervals. In <code>v1.3.4</code>, we report both formal 95% benchmarks side by side: an <b>exact two-sided 95% difference test</b> (|&Delta;| &gt; 1.96&middot;&radic;(sd<sub>0</sub><sup>2</sup> + sd<sub>1</sub><sup>2</sup>)) cuts 10-year LDI declines by <b>&minus;32.7%</b> (52 &rarr; 35, leaving 133/179 or 74.3% unchanged; 1-yr = 2) and EDI declines by &minus;35.3% (51 &rarr; 33), while conservative <b>non-overlapping 95% CIs</b> (&plusmn;1.96 SD) cut 10-year LDI declines by <b>&minus;53.8%</b> (52 &rarr; 24, leaving 148/179 or 82.7% unchanged), cut EDI declines by &minus;56.9% (51 &rarr; 22), and eliminate 100% of 2024–2025 LDI declines (0/179; 178 unchanged, 1 increase).</li>
  <li><b>Direct Contradiction on Clean Elections Inside DR 2026:</b> DR 2026’s main narrative (p. 12) warns that electoral cleanliness “retracts dramatically,” yet on page 43 the Co-PIs observe a “flat trend for the Clean Elections index.” Conditioning on countries actually holding elections (<code>v2x_elecreg = 1</code>) in <code>v16</code> confirms that global mean <code>v2xel_frefair</code> actually increased <b>+0.0044</b> (0.5767 &rarr; 0.5811) from 2015 to 2025.</li>
</ol>

<div class="tbl-cap">Table 6.1: Quantitative Replication of Co-PI Sensitivity Checks — 68% HPD vs. Exact 95% Diff &amp; Non-Overlapping 95% CIs (V-Dem v16, n = 179)</div>
<table>
  <thead>
    <tr><th>Indicator / Sensitivity Metric</th><th>Window</th><th class="num">68% HPD Declines</th><th class="num">Exact 95% Diff</th><th class="num">Non-Overlap 95% CI</th><th>Unchanged (Exact / Non-Ovlp)</th><th>Verified Audit Interpretation</th></tr>
  </thead>
  <tbody>
    <tr><td><code>v2x_libdem</code> (LDI, 1-Yr)</td><td>2024&rarr;2025</td><td class="num">3</td><td class="num"><b>2</b></td><td class="num"><b>0</b></td><td>175/179 &middot; 178/179 (99.4%)</td><td>1-yr LDI declines shrink to 2 (exact) or 0 (non-overlap 95%).</td></tr>
    <tr><td><code>v2x_polyarchy</code> (EDI, 1-Yr)</td><td>2024&rarr;2025</td><td class="num">4</td><td class="num"><b>2</b></td><td class="num"><b>2</b></td><td>175/179 &middot; 176/179 (98.3%)</td><td>Stability overwhelmingly dominates year-on-year shifts.</td></tr>
    <tr class="hi-row"><td><code>v2x_libdem</code> (LDI, 10-Yr)</td><td>2015&rarr;2025</td><td class="num"><b>52</b></td><td class="num"><b>35</b></td><td class="num"><b>24</b></td><td>133/179 (74.3%) &middot; 148/179 (82.7%)</td><td>95% cuts 10-yr LDI declines &minus;32.7% (exact) to &minus;53.8% (non-ovlp).</td></tr>
    <tr><td><code>v2x_polyarchy</code> (EDI, 10-Yr)</td><td>2015&rarr;2025</td><td class="num"><b>51</b></td><td class="num"><b>33</b></td><td class="num"><b>22</b></td><td>137/179 (76.5%) &middot; 152/179 (84.9%)</td><td>95% cuts 10-yr EDI declines &minus;35.3% (exact) to &minus;56.9% (non-ovlp).</td></tr>
    <tr><td><code>v2xel_frefair</code> (Clean Elec.)</td><td>2015&rarr;2025</td><td class="num">23</td><td class="num"><b>16</b></td><td class="num"><b>12</b></td><td>155/179 &middot; 165/179 (92.2%)</td><td>Mean across electoral regimes (<code>elecreg=1</code>) rose <b>+0.0044</b>.</td></tr>
    <tr><td><i>RoW LD vs. Continuous LDI &gt; 0.50</i></td><td><i>2012&rarr;2025</i></td><td class="num"><i>44&rarr;31 (&minus;29.5%)</i></td><td class="num"><i>—</i></td><td class="num"><i>66&rarr;65 (&minus;1.5%)</i></td><td><i>—</i></td><td>Crisp RoW rules manufacture 95% of the apparent LD drop.</td></tr>
  </tbody>
</table>

<figure>
  <img src="{figs[2]}" alt="WP3 Figure 3">
  <figcaption><b>Figure 3: Replicating the Four Co-PIs’ Dissent on V-Dem v16.</b> Panel A contrasts global population living in democracies with and without India (2000–2025, post-<code>.bfill()</code>), proving India accounts for 63.1% of the &minus;25.74 pp decline since 2012. Panel B compares statistically significant declines across 179 countries under V-Dem’s 68% HPD rule versus both the Exact 95% Difference Test and conservative Non-Overlapping 95% CIs. Source: <code>scripts/wp3_global_reports/wp3_copi_sensitivity_matrix.py</code>.</figcaption>
</figure>

<h2>7. Globalizing Coder-Level Forensics (v16 All 179 Polities &amp; v9–v16 Panel)</h2>
<p>Streaming all 824,711 global rows of <code>Coder-Level-Dataset-v16.csv</code> via <code>scripts/wp3_global_reports/wp3_global_coder_forensics.py</code> tests whether the coder-panel pathologies uncovered for India in White Paper I (Kish <i>N</i><sub>eff</sub> collapse, inverted <code>*_beta</code> weights, and bridge isolation) are isolated flaws or systemic across all 179 polities. Every single mechanism generalizes globally (Table 7.1 and Figure 4).</p>
<p><b>Global Effective Sample Collapse (Linear &beta; &amp; IRT Fisher-Information &beta;&sup2; Kish <i>N</i><sub>eff</sub>):</b> While V-Dem reports nominal coder counts (<code>*_nr</code>), Bayesian IRT reliability weights (<code>*_beta</code>) concentrate weight unevenly across coders. On High Court Independence (<code>v2juhcind</code>, <i>n</i> = 179), nominal <code>nr &lt; 5</code> is 48.0% (11.2% &le; 3); under linear <code>*_beta</code> Kish effective sample size, <b>92.2%</b> of all coded nations fall below 5 effective coders (median 3.54) and <b>30.2%</b> breach V-Dem’s own &le; 3 “do not use” floor—including Sweden (<i>N</i><sub>eff</sub> = 2.85), Australia (2.86), Türkiye (2.58, nominal 6), Ethiopia (2.62, nominal 5), India (2.83, nominal 5), and Vietnam (2.97, nominal 5). Applying the stricter IRT Fisher-information squared-weight specification (<code>w_i = &beta;_i&sup2;</code>, reflecting quadratic precision contribution in graded-response IRT models) intensifies this collapse to <b>99.4% below 5 (178 of 179 countries; 64.8% &le; 3; median 2.67; India 2.10)</b>. Media Censorship (<code>v2mecenefm</code>) drops to 86.6% below 5 linear (96.6% &beta;&sup2;; 26.3% &le; 3 linear), with 17 silent breaches passing nominal <code>nr &ge; 5</code> yet collapsing below 3 (such as Hungary 2.33 and DR Congo 2.40). Transparent Laws (<code>v2cltrnslw</code>, also unconverged in <code>v16</code>) fails at 83.8% linear (97.8% &beta;&sup2;). Furthermore, uncalibrated single-country coders outweigh comparative bridge coders in 60.3% of countries on High Courts, 58.2% on EMB Autonomy, and 57.4% on 2024 Elections.</p>

<div class="tbl-cap">Table 7.1: Global Effective Sample Collapse (Linear &beta; &amp; IRT &beta;&sup2; Kish N_eff) &amp; Inverted Local-vs.-Bridge *_beta Across All 179 Polities (v16)</div>
<table>
  <thead>
    <tr><th>Core Indicator (Target Year)</th><th class="num">Polities</th><th class="num">Med. <i>nr</i></th><th class="num">Med. <i>N</i><sub>eff</sub> (&beta; / &beta;&sup2;)</th><th class="num">Nom. <i>nr</i> &lt; 5</th><th class="num"><i>N</i><sub>eff</sub> &lt; 5 (&beta; / &beta;&sup2;)</th><th class="num"><i>N</i><sub>eff</sub> &le; 3 (&beta; / &beta;&sup2;)</th><th class="num">Silent (&beta;)</th><th class="num">Local &gt; Bridge &beta;</th></tr>
  </thead>
  <tbody>
    <tr class="hi-row"><td><code>v2juhcind</code> (High Court, 2025)</td><td class="num">179</td><td class="num">5.0</td><td class="num"><b>3.54 / 2.67</b></td><td class="num">48.0%</td><td class="num"><b>92.2% / 99.4%</b></td><td class="num"><b>30.2% / 64.8%</b></td><td class="num">8</td><td class="num"><b>60.3%</b></td></tr>
    <tr><td><code>v2mecenefm</code> (Media Cens., 2025)</td><td class="num">179</td><td class="num">5.0</td><td class="num">3.62 / 2.59</td><td class="num">36.9%</td><td class="num">86.6% / 96.6%</td><td class="num">26.3% / 66.5%</td><td class="num"><b>17</b></td><td class="num">47.9%</td></tr>
    <tr><td><code>v2cltrnslw</code>&dagger; (Transp. Laws, 2025)</td><td class="num">179</td><td class="num">5.0</td><td class="num">3.75 / 2.73</td><td class="num">40.8%</td><td class="num">83.8% / 97.8%</td><td class="num">27.4% / 59.8%</td><td class="num">6</td><td class="num">47.1%</td></tr>
    <tr><td><code>v2elembaut</code> (EMB Auton., 2025)</td><td class="num">179</td><td class="num">5.0</td><td class="num">3.98 / 2.89</td><td class="num">34.6%</td><td class="num">77.1% / 92.7%</td><td class="num">18.4% / 53.6%</td><td class="num">1</td><td class="num">58.2%</td></tr>
    <tr><td><code>v2elfrfair</code> (Elections, 2024)</td><td class="num">59</td><td class="num">6.0</td><td class="num">4.99 / 3.90</td><td class="num">10.2%</td><td class="num">50.8% / 72.9%</td><td class="num">0.0% / 20.3%</td><td class="num">0</td><td class="num">57.4%</td></tr>
  </tbody>
</table>

<p><b>Global Bridge-Coder Isolation &amp; The 10-Country Confidence–Polarization Benchmark:</b> Across all 179 polities, <b>58 nations (32.4%)</b> have zero active 2024–2025 bridge coders linking outside their home region, led by Sub-Saharan Africa (41.2%, 21/51) and Latin America (40.0%, 10/25). Within the G20 and Top-15 populous polities, five nations sit at 0.0% cross-regional bridging—India (0/21), Canada (0/7, zero bridges of any kind), South Korea (0/14), Vietnam (0/10), and Philippines (0/8)—versus 52.2% in the USA (12/23), 36.4% in France (4/11), 30.8% in Italy (4/13), 25.0% in China (6/24), and 18.8% in Germany (3/16). Finally, streaming all eight deduplicated Coder-Level archives (<code>v9–v16</code>, 14.9 GB; <code>scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py</code>) across ten benchmark polities confirms that self-reported confidence hovers uniformly near 0.81–0.90 regardless of panel disagreement, while 2025 inter-coder polarization splits sharply (Table 7.2): India ranks highest at <b>SD = 1.1085</b> (+0.1048 vs. <code>v9</code>)—<b>10.86&times;</b> Sweden (0.1021) and <b>4.88&times;</b> Germany (0.2271)—followed by the United States (0.9570, +0.1924) and Mexico (0.9121, +0.2010).</p>

<div class="tbl-cap">Table 7.2: Ten-Polity Longitudinal Confidence vs. Inter-Coder Polarization Benchmark (v9 [2018] &rarr; v16 [2025], 4 Core Raw Indicators)</div>
<table>
  <thead>
    <tr><th>Benchmark Polity</th><th class="num">Coders (v9&rarr;v16)</th><th class="num">Mean <code>*_conf</code> (v9)</th><th class="num">Mean <code>*_conf</code> (v16)</th><th class="num">Terminal SD (v9)</th><th class="num">Terminal SD (v16)</th><th class="num">&Delta; SD (v9&rarr;v16)</th><th class="num">Ratio vs. Sweden</th></tr>
  </thead>
  <tbody>
    <tr class="hi-row"><td><b>India</b></td><td class="num">15 &rarr; 32</td><td class="num">0.8896</td><td class="num">0.8881</td><td class="num">1.0037</td><td class="num"><b>1.1085</b></td><td class="num">+0.1048</td><td class="num"><b>10.86&times;</b></td></tr>
    <tr><td>United States of America</td><td class="num">27 &rarr; 47</td><td class="num">0.8497</td><td class="num">0.8542</td><td class="num">0.7646</td><td class="num">0.9570</td><td class="num">+0.1924</td><td class="num">9.37&times;</td></tr>
    <tr><td>Mexico</td><td class="num">18 &rarr; 32</td><td class="num">0.8632</td><td class="num">0.8848</td><td class="num">0.7111</td><td class="num">0.9121</td><td class="num">+0.2010</td><td class="num">8.93&times;</td></tr>
    <tr><td>Indonesia</td><td class="num">15 &rarr; 32</td><td class="num">0.7903</td><td class="num">0.8063</td><td class="num">0.9237</td><td class="num">0.8221</td><td class="num">&minus;0.1016</td><td class="num">8.05&times;</td></tr>
    <tr><td>Türkiye</td><td class="num">19 &rarr; 45</td><td class="num">0.8366</td><td class="num">0.8771</td><td class="num">0.8596</td><td class="num">0.7535</td><td class="num">&minus;0.1061</td><td class="num">7.38&times;</td></tr>
    <tr><td>Hungary</td><td class="num">25 &rarr; 39</td><td class="num">0.8750</td><td class="num">0.8762</td><td class="num">0.9299</td><td class="num">0.7491</td><td class="num">&minus;0.1808</td><td class="num">7.34&times;</td></tr>
    <tr><td>Brazil</td><td class="num">28 &rarr; 59</td><td class="num">0.8448</td><td class="num">0.8884</td><td class="num">0.8596</td><td class="num">0.7130</td><td class="num">&minus;0.1466</td><td class="num">6.98&times;</td></tr>
    <tr><td>United Kingdom</td><td class="num">18 &rarr; 22</td><td class="num">0.8197</td><td class="num">0.8230</td><td class="num">0.5444</td><td class="num">0.5477</td><td class="num">+0.0033</td><td class="num">5.36&times;</td></tr>
    <tr><td>Germany</td><td class="num">16 &rarr; 27</td><td class="num">0.8994</td><td class="num">0.9000</td><td class="num">0.2739</td><td class="num"><b>0.2271</b></td><td class="num">&minus;0.0468</td><td class="num"><b>2.22&times;</b></td></tr>
    <tr class="sym-row"><td>Sweden</td><td class="num">41 &rarr; 51</td><td class="num">0.9024</td><td class="num">0.8965</td><td class="num">0.0884</td><td class="num">0.1021</td><td class="num">+0.0137</td><td class="num">1.00&times;</td></tr>
  </tbody>
</table>

<figure>
  <img src="{figs[3]}" alt="WP3 Figure 4">
  <figcaption><b>Figure 4: Globalizing Coder-Level Forensics Across All 179 Polities (v16, 824,711 Rows).</b> Panel A contrasts nominal <code>nr &lt; 5</code> against effective Kish <i>N</i><sub>eff</sub> &lt; 5 and &le; 3 breach rates across five core indicators (with IRT Fisher-information <code>&beta;&sup2;</code> reaching 99.4% / 64.8% &le; 3 on High Courts). Panel B compares cross-regional active bridge-coder shares across 18 G20 and top-populous nations, highlighting zero-link regional silos (India, Vietnam, Canada, Philippines, South Korea) versus globally anchored US and European panels. Source: <code>scripts/wp3_global_reports/wp3_global_coder_forensics.py</code>.</figcaption>
</figure>

<h2>8. Forensic Quality-Control &amp; Rhetoric Audit of Ten Flagship Democracy Reports (2017–2026)</h2>
<p>Automated PDF-vs.-CSV verification across all ten Annual Democracy Reports (<code>scripts/wp3_global_reports/wp3_pdf_report_forensics.py</code> and <code>scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py</code>) uncovers systemic quality-control failures spanning both upstream CSV releases and flagship report prose.</p>
<p><b>The Six-Year Popoviciu Violation Inside Official Archived CSVs (v9–v14):</b> By Popoviciu’s inequality (1935), any random variable bounded on [0, 1] has maximum variance 0.25 and therefore a strict mathematical upper bound on standard deviation of <b>0.500</b>. Yet auditing V-Dem’s official Country-Year CSVs proves that for six consecutive releases—<code>v9</code> (DR 2019) through <code>v14</code> (DR 2024)—V-Dem shipped impossible Deliberative Component standard deviations (<code>v2xdl_delib_sd</code>) ranging from <b>0.596 to 0.666</b> (global median 0.632–0.633, vs. normal LDI SD ~0.044) for 179 of 179 countries (100.0%), corrupting <b>113,523 / 113,523 all-year historical cells</b> (including 1,074 terminal-year cells) and printing them verbatim in six consecutive Appendix tables (Table 8.1a and Figure 5, Panel B). Between <code>v14</code> and <code>v15</code>, the median dropped 6.14&times; overnight to 0.103 (0/179 above 0.50; India 0.623 &rarr; 0.114) with zero published errata. Separately, V-Dem’s own “V-Dem in Numbers” infographics show local-expert share slipping from &gt;63% to 61% and average years lived in the coded country plunging from 39 years to 30 years between DR 2024 and DR 2025–2026, while V-Dem Working Paper No. 154 (Marquardt et al., 2025; listed in DR 2026 p. 51) revealed that <b>88%</b> of V-Dem’s own coders believe global democracy declined over the past decade—an expert pessimism baseline never disclosed or sensitivity-tested in the flagship reports.</p>

<div class="tbl-cap">Table 8.1a: All-Years Upstream CSV Popoviciu Verification (v2xdl_delib_sd &gt; 0.500 on [0, 1], V-Dem v8–v16)</div>
<table>
  <thead>
    <tr><th>DR Edition</th><th>Dataset Vintage</th><th class="num">Terminal Countries &gt; 0.50</th><th class="num">Global Median DCI SD</th><th class="num">All-Year Non-Null Cells</th><th class="num">All-Year Cells &gt; 0.50</th><th class="num">% Corrupted</th></tr>
  </thead>
  <tbody>
    <tr><td>DR 2018</td><td>v8</td><td class="num">0</td><td class="num">—</td><td class="num">0</td><td class="num">0</td><td class="num">—</td></tr>
    <tr class="hi-row"><td>DR 2019–2024 (6 yrs)</td><td><b>v9 – v14</b></td><td class="num"><b>179 / 179 (1,074)</b></td><td class="num"><b>0.632 – 0.633</b></td><td class="num"><b>113,523</b></td><td class="num"><b>113,523</b></td><td class="num"><b>100.00%</b></td></tr>
    <tr class="sym-row"><td>DR 2025</td><td>v15 (silent fix)</td><td class="num">0 / 179</td><td class="num">0.1030</td><td class="num">19,547</td><td class="num">0</td><td class="num">0.00%</td></tr>
    <tr class="sym-row"><td>DR 2026</td><td>v16</td><td class="num">0 / 179</td><td class="num">0.1040</td><td class="num">19,726</td><td class="num">0</td><td class="num">0.00%</td></tr>
  </tbody>
</table>

<p><b>Rhetorical Escalation (5.89&times; Headline / 3.09&times; Evaluative-Only), Citation Drift &amp; Cascading Editorial Errors:</b> Text mining all 295,396 words across DR 2017–2026 documents a dramatic transformation in tone (Table 8.1b and Figure 6). Headline alarmist crisis vocabulary surged <b>5.89&times;</b> from 21.33 per 10,000 words (DR 2017) and 29.48 (DR 2018) to 125.56 (DR 2025) and 114.16 (DR 2026), while statistical uncertainty vocabulary remained flat (11.32 &rarr; 11.99 per 10k)—driving the Alarm-to-Uncertainty Ratio from 2.25&times; (2017–2018 mean) to 10.04&times; (2025–2026 mean). To preempt the objection that running headers or technical terms like <i>autocratization</i> mechanically inflate counts, Release <code>v1.3.4</code> stripped all running headers/titles and excluded <code>autocratiz*</code> and <code>backslid*</code> stems: pure evaluative crisis language still surged <b>3.09&times;</b> (from 6.55/6.34 in 2017–2018 to 20.64/19.21 in 2025–2026). Alongside this rhetorical escalation, editorial verification deteriorated sharply: eight consecutive editions (DR 2018–2025) claimed 71 LDI indicators above a diagram summing to 69; three editions printed factual Indian statutory errors (DR 2018 p. 70 citing IPC &sect;124A to “The Constitution of India 2017”; DR 2021 p. 20 attributing sedition’s life-imprisonment penalty to defamation law; DR 2024 p. 25 conflating UAPA 2019 with CAA 2019 on secularism); DR 2022 p. 15 misprinted India’s transition as “downgrade to electoral democracy in 2020”; Substack/tracker citations appeared in DR 2021, DR 2024, and DR 2026 (where 4 of 5 external URLs point to <code>bylinetimes.com</code>, <code>steadystate1.substack.com</code>, <code>courtwatch.news</code>, and <code>trumpactiontracker.info</code> with zero non-V-Dem academic journal URLs); and DR 2026 deleted the V-Dem Methodology section entirely, twice miscalculated 40 million people as 0.005% of world population instead of 0.5% (a 100&times; decimal error, pp. 19 &amp; 28), printed page-adjacent onset contradictions (India 2008 in Table 4 vs. 2009 on p. 24; Peru 2020 in Table 4 vs. 2021 on p. 23), and verbatim copy-pasted Table 4’s episode-onset column into Table 5’s “Start of Reversal” column (misdating Myanmar’s 2021 coup as 2022 and Libya’s 2013/14 collapse as 2023).</p>

<div class="tbl-cap">Table 8.1b: Ten-Year Forensic Audit of V-Dem Annual Democracy Reports (DR 2017–2026; 620 Pages, 295,396 Words)</div>
<table>
  <thead>
    <tr><th>Report (Ver)</th><th class="num">Words</th><th class="num">Alarm /10k</th><th class="num">Eval* /10k</th><th class="num">Uncert /10k</th><th class="num">Ratio</th><th>Disclaimer</th><th>Method Sec.</th><th>CSV DCI SD&gt;0.5</th><th>Key Verified Publication &amp; Editorial Defects</th></tr>
  </thead>
  <tbody>
    <tr><td>2017 (v7)</td><td class="num">23,443</td><td class="num">21.3</td><td class="num">6.6</td><td class="num">9.4</td><td class="num">2.3&times;</td><td>Stage 0</td><td>Yes</td><td>n/a</td><td>Fig. 3.1 mislabeled; Thailand called “Myanmar” (p. 30).</td></tr>
    <tr><td>2018 (v8)</td><td class="num">33,926</td><td class="num">29.5</td><td class="num">6.3</td><td class="num">13.3</td><td class="num">2.2&times;</td><td>Stage 1a</td><td>Yes</td><td>n/a</td><td>69 vs. 71 bug starts; p. 27 vs. p. 33 India clash; “Constitution &sect;124A”.</td></tr>
    <tr><td>2019 (v9)</td><td class="num">28,054</td><td class="num">60.2</td><td class="num">33.3</td><td class="num">10.7</td><td class="num">5.6&times;</td><td>Stage 1a</td><td>Yes</td><td><b>179/179</b></td><td>Popoviciu SD bug begins (0.632 med); broken Table 1.2 cutoffs.</td></tr>
    <tr><td>2020 (v10)</td><td class="num">14,426</td><td class="num">87.3</td><td class="num">17.7</td><td class="num">25.0</td><td class="num">3.5&times;</td><td>Stage 1a</td><td>Yes</td><td><b>179/179</b></td><td>92–87 autocracy majority headlined (later retroactively erased).</td></tr>
    <tr><td>2021 (v11)</td><td class="num">21,905</td><td class="num">57.1</td><td class="num">17.7</td><td class="num">14.6</td><td class="num">3.9&times;</td><td>Stage 1a</td><td>Yes</td><td><b>179/179</b></td><td>fn. 29 certainty vs. Table 3 EA+; defamation/sedition mixup; tracker link.</td></tr>
    <tr><td>2022 (v12)</td><td class="num">28,218</td><td class="num">93.9</td><td class="num">21.7</td><td class="num">8.5</td><td class="num">11.0&times;</td><td>Stage 1a</td><td>Yes</td><td><b>179/179</b></td><td>India misdated to 2020 &amp; “electoral democracy” typo (p. 15); ETH Zürich in “Germany”.</td></tr>
    <tr><td>2023 (v13)</td><td class="num">23,230</td><td class="num">83.1</td><td class="num">8.3</td><td class="num">11.6</td><td class="num">7.2&times;</td><td>Stage 1b</td><td>Yes</td><td><b>179/179</b></td><td>Fig. 1 pastes stale 2022 counts (15/33) over 2023 data (14/42).</td></tr>
    <tr><td>2024 (v14)</td><td class="num">52,149</td><td class="num">56.8</td><td class="num">5.1</td><td class="num">10.9</td><td class="num">5.2&times;</td><td>Stage 1b</td><td>Yes</td><td><b>179/179</b></td><td>1st Co-PI dissent; ERT-EDI vs. LDI mismatch; UAPA/CAA error; tracker link.</td></tr>
    <tr class="hi-row"><td><b>2025 (v15)</b></td><td class="num">39,823</td><td class="num"><b>125.6</b></td><td class="num"><b>20.6</b></td><td class="num">13.1</td><td class="num"><b>9.6&times;</b></td><td><b>Stage 2</b></td><td>Yes</td><td>0/179</td><td>Distanced from Institute; 20-yr majority re-announced; silent SD fix.</td></tr>
    <tr class="hi-row"><td><b>2026 (v16)</b></td><td class="num">30,222</td><td class="num"><b>114.2</b></td><td class="num"><b>19.2</b></td><td class="num">10.9</td><td class="num"><b>10.4&times;</b></td><td><b>Stage 2</b></td><td><b>No</b></td><td>0/179</td><td>Method sec. dropped; 0.005% 100&times; bug (&times;2); Table 4&rarr;5 copy-paste; onset clashes; 4/5 activist URLs.</td></tr>
  </tbody>
</table>

<figure>
  <img src="{figs[4]}" alt="WP3 Figure 5">
  <figcaption><b>Figure 5: Cross-National Coder Polarization (v16) &amp; The Six-Year Upstream CSV Standard Deviation Bug (v9–v14).</b> Panel A contrasts expert confidence against 2025 inter-coder SD across ten benchmark polities. Panel B displays global median <code>v2xdl_delib_sd</code> across official archived CSVs (<code>v9–v16</code>; 113,523/113,523 all-year cells &gt; 0.50) relative to Popoviciu’s 0.500 ceiling and LDI SD reference. Source: <code>scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py</code> &amp; <code>scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py</code>.</figcaption>
</figure>

<figure>
  <img src="{figs[5]}" alt="WP3 Figure 6">
  <figcaption><b>Figure 6: From Academic Index to Advocacy Megaphone (DR 2017–2026).</b> Panel A tracks headline alarmist lexicon density (5.89&times;), header-stripped evaluative-only alarmism ex-<code>autocratiz*</code> (3.09&times;), and statistical uncertainty density per 10,000 words alongside the four-stage disclaimer escalation. Panel B maps seven verified publication defects and the 2024–2026 Co-PI dissenting commentaries across all ten editions. Source: <code>scripts/wp3_global_reports/wp3_pdf_report_forensics.py</code>.</figcaption>
</figure>

<div class="page-break"></div>

<h3>8.1 Expanded Publication-Layer Forensic Addendum (v1.4.0: 15 Newly Verified Defects; 43 Rules / 71 Hits)</h3>
<div class="notice-box"><div class="box-title">Tokenizer Reconciliation (WP3 Section 8 (Table 8.1b) vs. v1.4.0 Forensic Companion)</div>Section 8 (Table 8.1b) (<code>scripts/wp3_global_reports/wp3_pdf_report_forensics.py</code>) computes densities over body-filtered prose (<code>295,396</code> words &rarr; <b>5.89&times;</b> headline / <b>3.09&times;</b> header-stripped evaluative-only). Section 8.1 (Table 8.2) and the standalone <code>v1.4.0</code> Forensic Companion (<code>scripts/dr_forensics/01</code>&ndash;<code>06</code>) index every token on all 620 pages (<code>372,110</code> whitespace tokens / <code>303,083</code> alphabetic words &rarr; <b>6.11&times;</b> headline / <b>1.78&times;</b> evaluative-only, ratio up to <b>11.83&times;</b>, <code>43</code> rules / <code>71</code> hits). Both pipelines run independently on the same 10 SHA-256 verified PDFs and confirm the same ~6&times; rhetorical escalation against flat uncertainty.</div>
<p>Extending Section 8 via our standalone portable pipeline (<code>scripts/dr_forensics/01</code>&ndash;<code>06</code>; 34-page Forensic Companion PDF <code>VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf</code>), automated 43-rule scanning across all 620 indexed pages (372,110 PDF tokens / 303,083 alphabetic words; 71 verbatim hits in <code>outputs/dr_forensics/forensic_pattern_hits.csv</code>) verifies <b>15 additional publication-layer failures</b> beyond Release v1.3.6 (Table 8.2):</p>
<div class="tbl-cap">Table 8.2: Expanded Ten-Year Publication-Layer Forensic Addendum (15 Additional Verified Defects, DR 2017&ndash;2026; Release v1.4.0)</div>
<table>
  <thead>
    <tr>
      <th style="width:18%;">Defect Category</th>
      <th style="width:17%;">Edition &amp; PDF Page</th>
      <th style="width:43%;">Newly Verified Publication-Layer Failure</th>
      <th style="width:22%;">Pipeline / QA Impact</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><b>Mixed Decimal Separators</b></td><td>DR 2026 Table A2 (pp. 48&ndash;49)</td><td>Page 48 prints comma decimals (Denmark <code>0,037</code>) while page 49 of the same table switches to period decimals (India <code>0.119</code>); Algeria (Rank 131) is misprinted as Row 1 above Rank 91.</td><td>Confirms manual table assembly without automated schema checks.</td></tr>
    <tr><td><b>100&times; Scale-vs.-Percent Error</b></td><td>DR 2021 p. 16 fn. 32</td><td>Reports a 0.011 LDI shift on [0, 1] (Timor-Leste 0.4636&rarr;0.4746) as <code>"0.01%"</code> and cites <code>"0.005%"</code> for 11 others&mdash;an earlier 100&times; precursor to DR 2026's <code>0.005%</code> error.</td><td>Recurring 100&times; order-of-magnitude conversion failures.</td></tr>
    <tr><td><b>Truncated Appendix Table</b></td><td>DR 2018 Table A3 (p. 81)</td><td>Liberal Component Index table terminates abruptly at Rank 175 (Uzbekistan), silently dropping Ranks 176&ndash;178 (<b>Syria, Eritrea, North Korea</b>).</td><td>Missing countries undetected in printed flagship tables.</td></tr>
    <tr><td><b>Wrong-Country URL (&times;2)</b></td><td>DR 2025 p. 34 fn. 29; DR 2026 p. 31 fn. 31</td><td>Two consecutive editions cite <code>freedomhouse.org/country/thailand/freedom-world/2024</code> (<b>Thailand</b>) to substantiate <b>Lesotho's</b> 2022 elections.</td><td>Broken citation carried unverified across consecutive years.</td></tr>
    <tr><td><b>India Evidentiary &amp; Date Errors</b></td><td>DR 2018 pp. 33, 70; DR 2019 p. 37</td><td>DR 2018 cites pre-May 2014 articles (Mar 2013; Apr 24, 2014 NYT misdated <code>"2017"</code> in bibliography) to fault post-2014 governance; DR 2019 alleges social-media <code>"ethnic cleansing"</code> mobilization referencing India without event citation or threshold.</td><td>Non-verified secondary sourcing and unanchored extreme claims.</td></tr>
    <tr><td><b>Broken Thresholds &amp; Stale Headers</b></td><td>DR 2019 pp. 24, 59, 65&ndash;73</td><td>Table 1.2 Note overlaps 0.5&ndash;0.8 vs. &gt;0.75 (<code>"strenght"</code>) and leaves 70%&ndash;75% undefined; Figs. A4.1&ndash;A6.1 keep stale <code>"TO 2017"</code> titles; Zanzibar (Rank 138) prints as Row 1; India's 0.557 EDI ranks #87 vs. #88.</td><td>Overlapping layout, tie-break, and threshold defects.</td></tr>
    <tr><td><b>Copy-Pasted Legends &amp; Captions</b></td><td>DR 2017 pp. 23, 34, 37; DR 2022 p. 37; DR 2024 p. 35</td><td>DR 2017 mislabels LCI as <code>"expanded freedom of expression"</code>, calls Egalitarian <code>"deliberative"</code>, prints <code>"PARTICIPATORY COMPONENT INDEX (DCI)"</code>; DR 2022 USA Spotlight defines disinformation as party hate speech; DR 2024 Fig. 20 ("Improving Indicators") defines <code>"declining"</code>.</td><td>Copy-paste contamination across diagrams and captions.</td></tr>
    <tr><td><b>Internal Numeric Clashes</b></td><td>DR 2018, 2020, 2022, 2023, 2026</td><td>DR 2018: 8 vs. 7 breakdowns; DR 2020: 49% vs. 48% democracies &amp; two Table 3s; DR 2022: 33 vs. 32 autocratizers; DR 2023: 32 vs. 33 LDs &amp; 3,700 vs. 4,000 experts; DR 2026: <code>"over 32 million"</code> (p. 2) vs. <code>"31,000,000"</code> (p. 40).</td><td>Headline figures contradict one another inside the same PDF.</td></tr>
    <tr><td><b>Persistent Typesetting Slips</b></td><td>DR 2017&ndash;2026</td><td><code>Deliberate Component index</code> (2017&ndash;2020), <code>INDIVIDUAL LIBERT INDEX</code> (2018&ndash;2019), <code>above/below)</code> &amp; Wikipedia URL (2021), <code>Menin Moreno</code> (2023), <code>President Khan</code>/<code>Kahn</code> (2024), <code>Imran Kahan</code> &amp; <code>6w8 percent</code> (2025), <code>APEARING</code>, <code>BELITTERING</code>, &amp; <code>Reporters without Boarders</code> (2026).</td><td>Absence of automated spell-check and pre-press QA gates.</td></tr>
  </tbody>
</table>

<h2>9. Cross-Study Synthesis (v1.4.0): How Upstream Cracks Ripple Into Sovereign Bond Markets &amp; Causal Studies</h2>
<p>A final peer-review question asks whether V-Dem’s internal measurement vulnerabilities stay safely confined inside academic datasets or actively distort real-world capital allocation, foreign aid, and peer-reviewed causal inference. Linking our V-Dem Audit Trilogy directly against our companion <b>WGI 2026 Sovereign Audit</b> (<code>ruralhuman/wgi-sovereign-audit</code>, 215 economies &amp; Fitch April 2026 SRM) and <b>Grier &amp; Grier (2026) Re-Audit</b> (<code>ruralhuman/grier-2026-india-audit</code>, 18-donor emerging-market synthetic control) via <code>scripts/cross_study/meta_audit_tests_1_to_3.py</code> confirms three direct downstream transmission channels:</p>
<ul>
  <li><b>Test 1 — Pure Vintage Drift Flips Causal Inference (18-Donor SCM, Fixed 1984–2019):</b> Holding an 18-donor emerging-market synthetic-control panel strictly fixed on 1984–2019 and merely swapping V-Dem <code>v10</code> for <code>v16</code> deepens India’s post-2014 <code>v2x_polyarchy</code> ATT gap by <b>&minus;27.9%</b> (&minus;0.1055 &rarr; &minus;0.1350), flipping its exact RMSPE-ratio permutation rank from <b>#3/19 (<i>p</i> = 0.158, statistically null)</b> to <b>#1/19 (<i>p</i> = 0.0526, exact 1/19 permutation floor)</b>, and deepens <code>v2x_rule</code> by <b>&minus;51.3%</b> (&minus;0.0431 &rarr; &minus;0.0652). Across 168 matched nations, steeper V-Dem downward drift (<code>v16 &minus; v10</code>) also comoves significantly with steeper WGI 2026 downward revisions on identical 2023 data (Spearman &rho; = +0.1697, <i>p</i> = 0.0273).</li>
  <li><b>Test 2 — Population-Scale Penalty Cascade (V-Dem v16 &rarr; WGI 2026 &rarr; Fitch Sovereign Rating Model, <i>n</i> = 171):</b> Table 9.1 confirms that the absolute-count population penalty isolated in White Paper I propagates straight through World Bank WGI 2026 (where V-Dem holds a 13.59% weight in India’s Voice &amp; Accountability pillar alongside 73.9% NGO weight) directly into Fitch’s #1 weighted Sovereign Rating Model governance block (22.1% weight), imposing <b>&minus;0.9560 notches</b> per 100&times; population jump (HC3 <i>p</i> = 0.00007; &minus;0.7633 notches even excluding NGO sources) after controlling for log GDP per capita and 6-region fixed effects.</li>
  <li><b>Test 3 — V-Dem Coder Fragility Predicts Sovereign Credit-Rating Blur (<i>n</i> = 171, FDR-Corrected):</b> Table 9.2 demonstrates that across 171 matched sovereigns, higher V-Dem posterior uncertainty (<code>v2x_polyarchy_sd</code>, &rho; = +0.4608, FDR <i>q</i> &lt; 0.0001), higher raw inter-coder polarization (<code>raw_sd</code>, &rho; = +0.2617, HC3 OLS <i>p</i> &lt; 0.0001), wider IRT weight inequality (<code>max_min_beta_ratio</code>, &rho; = +0.2552), and Kish effective-sample collapse (<code>neff_ratio</code>, &rho; = &minus;0.1823, HC3 <i>p</i> = 0.0020) all significantly predict wider direct empirical 90% Fitch credit-rating blur—even after controlling for GDP per capita, population, and world region.</li>
</ul>

<div class="tbl-cap">Table 9.1: Cross-Study Test 2 — Population-Scale Penalty Cascade From V-Dem v16 Into WGI 2026 and Fitch SRM (All Countries, GDP + 6-Region FE)</div>
{t2_html}

<div class="tbl-cap">Table 9.2: Cross-Study Test 3 — Upstream V-Dem Coder Fragility Predicting Empirical 90% Fitch Credit-Rating Blur (n = 171, FDR-Corrected)</div>
{t3_html}

<h2>10. Addressing Likely Methodological Defenses (Inoculation Matrix)</h2>
<p>Table 10.1 anticipates the six strongest defenses likely to be offered by Democracy Report authors or V-Dem defenders and resolves each using our verified global, documentary, and cross-study evidence.</p>

<div class="tbl-cap">Table 10.1: Preemptive Counterargument Inoculation Matrix (White Paper III · Hardened v1.4.0)</div>
<table>
  <thead>
    <tr><th style="width:33%;">Likely Institutional / Methodological Defense</th><th style="width:67%;">Verified Empirical Rebuttal From White Paper III</th></tr>
  </thead>
  <tbody>
    <tr><td><b>1. “White Papers I &amp; II cherry-picked India.”</b></td><td>Disproved across all 179 countries: 153/179 nations (85.5%, country-level <i>p</i> = 4.32e-23) and 75.14% of all country-years drifted downward; 45.8% of nations flipped RoW tier; 92.2% linear (99.4% &beta;&sup2;) fall below <i>N</i><sub>eff</sub> &lt; 5 on High Courts (including Sweden and Australia); and 32.4% lack cross-regional bridges (including Canada and South Korea).</td></tr>
    <tr><td><b>2. “Global downward revisions simply reflect better data arriving across releases.”</b></td><td>If updating were unbiased, Western Europe &amp; North America and the Global South would update symmetrically. Instead, Western nations sit at exactly 50.0% negative vs. <code>v10</code> (&minus;0.0007 EDI; +0.0020 LDI), while Africa (88.2%), MENA (85.7%), Eastern Europe (80.0%), and Top-15 populous states (93.3%) drifted systematically downward—and pure vintage swapping flips causal SCM inference from null (<i>p</i> = 0.158) to #1/19 (<i>p</i> = 0.0526).</td></tr>
    <tr><td><b>3. “The Democracy Report disclaimers already clarify that it reflects the authors’ views.”</b></td><td>In practice, global media, governments, and ESG analysts cite the Democracy Report as “V-Dem’s official verdict.” Escalating a fine-print disclaimer to distance the report from the V-Dem Institute while keeping V-Dem branding, deleting the Methodology section in DR 2026, and citing Substack/tracker URLs does not cure institutional confusion.</td></tr>
    <tr><td><b>4. “68% HPD (~1 SD) is a valid Bayesian summary interval.”</b></td><td>Reporting 68% intervals is permissible only when clearly distinguished from 95% hypothesis tests. Presenting 68% non-overlap as headline “statistically significant autocratization” inflates 10-year LDI declines relative to both exact 95% difference tests (52 vs. 35, &minus;32.7%) and conservative non-overlapping 95% CIs (52 vs. 24, &minus;53.8%; 1-yr LDI drops to 0/179)—the exact reason four of five Co-PIs dissented.</td></tr>
    <tr><td><b>5. “The v2xdl_delib_sd bug was minor and already fixed in v15.”</b></td><td>Shipping mathematically impossible standard deviations (&gt;0.500 on [0, 1]) across 100% of nations and <b>113,523 / 113,523 all-year historical cells</b> (1,074 terminal-year) for six straight releases—and silently fixing them without errata—demonstrates the absence of automated mathematical sanity gates in V-Dem’s release pipeline.</td></tr>
    <tr><td><b>6. “Heightened crisis rhetoric simply mirrors genuine global backsliding.”</b></td><td>Even as headline alarmist vocabulary jumped 5.89&times; (and header-stripped evaluative-only ex-<code>autocratiz*</code> jumped 3.09&times;), equal-weighted global EDI shifted only &minus;0.045 since 2012, continuous <code>LDI &gt; 0.50</code> countries moved &minus;1.5% (66 &rarr; 65), and Clean Elections among electoral regimes rose +0.0044. Rhetoric outran the dataset—precisely the “inflated language” criticized by V-Dem’s own Co-PIs.</td></tr>
  </tbody>
</table>

<h2>11. Constructive Governance &amp; Editorial Reform Agenda (Six Proposals)</h2>
<ol>
  <li><b>Enforce Clear Brand &amp; Governance Separation Between Dataset and Advocacy Reports:</b> If the Annual Democracy Report no longer reflects the official position of the V-Dem Project, Steering Committee, or V-Dem Institute, it should be published under distinct institutional branding rather than leveraging the academic authority of the underlying dataset.</li>
  <li><b>Deploy Automated Pre-Release Mathematical Sanity Gates (CI/CD):</b> Implement automated release checks rejecting any CSV or table violating basic mathematical bounds (e.g., Popoviciu’s SD &le; 0.500 across all historical cells on [0, 1] indices, diagram indicator sums matching text, and cross-table column-duplication assertions).</li>
  <li><b>Standardize Headline Reporting on 95% Credible Intervals &amp; Equal + Population-Weighted Dual Views:</b> Retire 68% HPD significance headlines in favor of exact 95% difference tests / 95% credible intervals, and display equal-weighted global trends alongside population-weighted series (with an explicit ex-India / ex-mega-state sensitivity check).</li>
  <li><b>Publish Mandatory Kish <i>N</i><sub>eff</sub> (Linear &amp; &beta;&sup2;), Cross-Regional Bridge Counts &amp; Inter-Coder SD Columns:</b> Ship <code>*_neff</code>, <code>*_neff_beta2</code>, <code>*_bridge_xreg</code>, and raw inter-coder SD beside <code>*_nr</code> and <code>*_conf</code> in every Country-Year release, suppressing headline league-table placements where <i>N</i><sub>eff</sub> &le; 3.</li>
  <li><b>Adopt 3-Year Historical Vintage Freezes &amp; Public Version-Diff / Errata Logs:</b> Lock historical point estimates and RoW classifications beyond a rolling 3-year lookback window, accompanied by machine-readable changelogs and formal errata whenever past milestones or upstream CSV bugs are corrected.</li>
  <li><b>Restore the Methodology Appendix &amp; Independent Editorial Fact-Checking:</b> Reinstate full methodological disclosure in annual reports, restrict empirical claims to peer-reviewed or primary legal sources (eliminating activist Substack/tracker sourcing and statutory misattributions), and institute pre-publication external legal/country fact-checking.</li>
</ol>

<h2>12. Open-Science Replication Protocol &amp; Verified Checksums</h2>
<p>Every table, regression-free exact sign test, balanced-panel RoW flip tally, Kish <i>N</i><sub>eff</sub> calculation (linear &amp; &beta;&sup2;), Popoviciu SD check, rhetoric count, cross-study test, figure, and Appendix A infographic card in this Third White Paper is 100% locally reproducible on macOS or Linux using Python 3.11 and the scripts archived under <code>scripts/</code> in <code>https://github.com/ruralhuman/vdem-v16-audit-india</code>:</p>
<pre># 1. Global Retroactive Drift (v5–v16), Global RoW Flips (v8–v16) &amp; Co-PI Sensitivity (v16)
python3 scripts/wp3_global_reports/wp3_global_retroactive_drift.py
python3 scripts/wp3_global_reports/wp3_row_vintage_flips.py
python3 scripts/wp3_global_reports/wp3_copi_sensitivity_matrix.py

# 2. Global v16 Coder Forensics (824,711 rows) &amp; 10-Polity v9–v16 Confidence-Polarization Panel
python3 scripts/wp3_global_reports/wp3_global_coder_forensics.py
python3 scripts/wp3_global_reports/wp3_global_coder_forensics_part3.py

# 3. Ten-Year Democracy Report PDF-vs.-CSV Forensics &amp; All-Years CSV Popoviciu SD Audit
#    (reads vdem-archive/democracy-reports/ by default; override with --pdf-dir)
python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py
python3 scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py

# 4. Cross-Study Synthesis (Tests 1–3: SCM, WGI 2026 &amp; Fitch SRM)
python3 scripts/cross_study/meta_audit_tests_1_to_3.py --workspace .. --out-dir outputs/cross_study

# 5. Regenerate All 6 High-DPI Figures &amp; 8 Appendix A Infographic Cards
python3 scripts/wp3_global_reports/wp3_make_figures.py
python3 scripts/wp3_global_reports/wp3_make_appendix_cards.py</pre>
<ul>
  <li><b>Global Drift Checksums:</b> Country-level sign test 153/179 (85.5%, <i>p</i> = 4.32e-23); fixed <code>v10</code>: 136/179 (76.0%, <i>p</i> = 1.91e-12); CY-level 3,349/4,457 negative (75.14%, <i>p</i> = 8.24e-247) &amp; 2,432/3,562 vs. <code>v10</code> (68.28%, <i>p</i> = 2.39e-105); Western Europe &amp; N. America 50.0% (&minus;0.00065); India rank #12/179 vs. <code>v10</code>; global 68% HPD breaches 58/2,148 (2.70%).</li>
  <li><b>RoW &amp; Co-PI Checksums:</b> 354/4,278 tier flips (82 nations); 187 binary flips (49 nations; 117 down / 70 up); balanced <i>n</i> = 178 2019 flip 86–92 &rarr; 92–86; post-<code>.bfill()</code> democratic pop share 52.2% &rarr; 26.4% (&minus;25.74 pp) all vs. 41.7% &rarr; 32.2% (&minus;9.51 pp) ex-India (63.1%); 10-yr LDI declines 52 (68%) &rarr; 35 (Exact 95% Diff) / 24 (Non-Overlap 95%); 1-yr LDI 3 &rarr; 2 / 0; <code>elecreg = 1</code> Clean Elections 2015&rarr;2025 = +0.0044.</li>
  <li><b>Global Coder, PDF &amp; Cross-Study Checksums:</b> <code>v2juhcind</code> <i>N</i><sub>eff</sub> &lt; 5 = 92.2% linear / 99.4% &beta;&sup2; (30.2% / 64.8% &le; 3); zero cross-region bridges = 58/179 (32.4%); India 2025 SD = 1.1085 vs. Sweden 0.1021 (10.86&times;); CSV <code>v2xdl_delib_sd</code> &gt; 0.50 = 179/179 (113,523/113,523 all-year cells across <code>v9–v14</code>; 0/179 in <code>v15–v16</code>); 10-report corpus = 620 pp., 295,396 words, alarmism 5.89&times; headline / 3.09&times; evaluative-only; Cross-Study Test 1 SCM ATT &minus;27.9% (#3/19 &rarr; #1/19), Test 2 Fitch &minus;0.9560 notches/100&times; pop, Test 3 <code>v2x_polyarchy_sd</code> &rho; = +0.4608 (<i>q</i> &lt; 0.0001).</li>
</ul>

<h2>13. Complete Academic References &amp; Recommended Citations</h2>
<ol>
  <li>Kumar, A. (2026c, December 26; rev. January 1, 2027). <i>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</i> (Open-Science Audit White Paper III, Release v1.4.0). mutursprache (ISSN 3056-6541). Repository: https://github.com/ruralhuman/vdem-v16-audit-india.</li>
  <li>Kumar, A. (2026b, December 24; rev. December 31, 2026). <i>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</i> (White Paper II). mutursprache (ISSN 3056-6541).</li>
  <li>Kumar, A. (2026a, December 23; rev. December 31, 2026). <i>Measuring Democracy at Scale or Modeling Expert Consensus? A Forensic Methodological Audit of the Varieties of Democracy (V-Dem) v16 Dataset, Measurement Model, and Expert-Coding Pipeline Using India as a Stress Test</i> (White Paper I). mutursprache (ISSN 3056-6541).</li>
  <li>Coppedge, M., Gerring, J., Knutsen, C. H., Lindberg, S. I., Teorell, J., et al. (2015–2026). <i>V-Dem [Country-Year/Coder-Level] Datasets v5–v16</i>. Varieties of Democracy (V-Dem) Project. v16 DOI: 10.23696/vdemds26 (CC BY-SA 4.0).</li>
  <li>V-Dem Institute Annual Democracy Reports (2017–2026): Lindberg, S. I., Lührmann, A., Alizada, N., Boese, V. A., Papada, E., Nord, M., et al. (2017–2026). <i>Democracy Reports 2017–2026</i> (10 annual editions, including standalone Co-PI commentaries by M. Coppedge, J. Gerring, C. H. Knutsen, &amp; J. Teorell in DR 2024, DR 2025, and DR 2026, pp. 41–43). University of Gothenburg: V-Dem Institute.</li>
  <li>Marquardt, K. L., Pemstein, D., Seim, B., Gerring, J., Knutsen, C. H., &amp; Orhan, Y. (2025, August). <i>Global Trends and Expert Perceptions: Pessimism and the Assessment of Democratic Backsliding</i> (V-Dem Working Paper No. 154). University of Gothenburg.</li>
  <li>Pemstein, D., Marquardt, K. L., Tzelgov, E., Wang, Y.-t., Medzihorsky, J., Krusell, J., Miri, F., &amp; von Römer, J. (2026). <i>The V-Dem Measurement Model: Latent Variable Analysis for Cross-National and Cross-Temporal Expert-Coded Data</i> (V-Dem Working Paper No. 21, 11th ed.). University of Gothenburg.</li>
  <li>Little, A. T., &amp; Meng, A. (2024). Measuring Democratic Backsliding. <i>PS: Political Science &amp; Politics</i>, 57(2), 149–161.</li>
  <li>Kish, L. (1965). <i>Survey Sampling</i>. New York: John Wiley &amp; Sons. &middot; Popoviciu, T. (1935). Sur les équations algébriques ayant toutes leurs racines réelles. <i>Mathematica (Cluj)</i>, 9, 129–145.</li>
</ol>
<pre>@report{{Kumar2026VDemWhitePaper3,
  author      = {{Kumar, Ajay}},
  title       = {{From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem's Annual Democracy Reports (2017--2026) and Global Measurement Validity Across 179 Polities}},
  type        = {{Open-Science Audit White Paper III}},
  institution = {{mutursprache}},
  issn        = {{3056-6541}},
  date        = {{2026-12-26}},
  version     = {{1.4.0}},
  url         = {{https://github.com/ruralhuman/vdem-v16-audit-india}},
  note        = {{Completes the V-Dem Audit Trilogy alongside White Papers I and II; CC BY-SA 4.0}}
}}</pre>

<div class="page-break"></div>
<div class="app-banner">
  <div class="app-k">Appendix A &middot; Public-Explainer Companion</div>
  <div class="app-t">Eight Global &amp; Publication-Layer Patterns Explained Simply</div>
</div>
<p>Matching White Paper I’s visual companion format, each of the eight global and Democracy Report patterns below pairs a plain-English metaphor and three verified <code>v1.4.0</code> facts with its dedicated programmatic visual plate (Cards 01 through 08) on the immediately following page.</p>
<div class="notice-box">
  <div class="box-title">Editorial Scope &amp; Fair-Interpretation Caveat</div>
  Critiquing V-Dem’s retroactive baselines, effective coder sample collapse, upstream CSV standard-deviation corruption, and escalating report rhetoric does not dismiss substantive scholarship on democratic governance worldwide. Rather, it echoes the constructive warnings voiced by four of V-Dem’s own five Principal Investigators: separate academic data stewardship from advocacy framing, enforce automated QA bounds, and report statistical uncertainty honestly.
</div>

{''.join(app_pages)}

</body></html>"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build full-length publication-grade White Paper III PDF (v1.4.0).")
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
