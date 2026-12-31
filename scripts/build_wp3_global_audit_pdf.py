#!/usr/bin/env python3
"""
Standalone WeasyPrint Builder — White Paper III (Global 179-Polity & DR 2017–2026 Audit, v1.3.4)
Generates: releases/VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf

Fixes all v1.3.4 errata automatically:
  * Replaces broken N_pff / N_{eff}^{<5} math tags with clean HTML <i>N</i><sub>eff</sub> &lt; 5
  * Leads with independent country-level sign test (153/179, p = 4.32e-23) alongside CY-level
  * Updates Popoviciu SD scope to 113,523 all-year cells (1,074 terminal-year, v9–v14 = 100%)
  * Updates post-.bfill() India Effect (-25.74 pp vs -9.51 pp ex-India; 63.1% India share)
  * Adds Exact 95% Diff test (35/33/16/2/2) alongside non-overlapping 95% CIs (24/22/12/0/2)
  * Adds IRT Fisher-information (beta^2) Kish N_eff (99.4% < 5, 64.8% <= 3, India 2.10)
  * Adds 3.09x header-stripped evaluative alarmism (ex-autocratiz*), DR 2022 typo & DR 2026 onset clashes
  * Adds Cross-Study Synthesis section (Tests 1–3 with WGI 2026, WJP 2026, Fitch SRM & Grier 2026)
  * Updates replication path to vdem-archive/democracy-reports/ and embeds refreshed figs & cards 01–08

Usage:
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/build_wp3_global_audit_pdf.py
"""

from __future__ import annotations

import html
from pathlib import Path
import pandas as pd
import weasyprint
from pypdf import PdfReader

REPO = Path(__file__).resolve().parent.parent
IMG = REPO / "images"
WP3 = REPO / "outputs" / "wp3"
META = REPO / "outputs" / "meta_cross_audit"
OUT_PDF = REPO / "releases" / "VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf"
OUT_PDF.parent.mkdir(parents=True, exist_ok=True)


def img_uri(name: str) -> str:
    p = IMG / name
    if not p.exists():
        raise FileNotFoundError(f"Missing required image: {p}")
    return p.as_uri()


def tbl_html(df: pd.DataFrame, fmt: dict[str, str] | None = None) -> str:
    cols = list(df.columns)
    th = "".join(f"<th>{html.escape(str(c))}</th>" for c in cols)
    trs = []
    for _, r in df.iterrows():
        tds = []
        for c in cols:
            v = r[c]
            if pd.isna(v):
                s = "—"
            elif fmt and c in fmt and isinstance(v, (int, float)):
                s = fmt[c].format(v)
            elif isinstance(v, float):
                s = f"{v:.4f}" if abs(v) < 10 else f"{v:,.2f}"
            else:
                s = str(v)
            tds.append(f"<td>{html.escape(s)}</td>")
        trs.append("<tr>" + "".join(tds) + "</tr>")
    return f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


def load_live_tables() -> dict[str, str]:
    out: dict[str, str] = {}

    # 1. Regional drift table
    p_reg = WP3 / "global_retroactive_drift_by_region.csv"
    if p_reg.exists():
        df = pd.read_csv(p_reg)
        keep = [c for c in ["region", "n_countries", "mean_delta_earliest", "pct_countries_down_earliest", "mean_delta_v10", "pct_countries_down_v10", "mean_ldi_delta_v10"] if c in df.columns]
        out["reg_tbl"] = tbl_html(df[keep] if len(keep) >= 3 else df.iloc[:, :7])
    else:
        out["reg_tbl"] = "<p><em>See outputs/wp3/global_retroactive_drift_by_region.csv</em></p>"

    # 2. Balanced-panel RoW majority (2018-2025)
    p_maj = WP3 / "global_row_majority_history.csv"
    if p_maj.exists():
        maj = pd.read_csv(p_maj)
        sub = maj[maj["year"] >= 2018].copy()
        keep = [c for c in ["year", "n_balanced_cids", "bal_contemp_dem", "bal_contemp_aut", "bal_v15_dem", "bal_v15_aut", "bal_v16_dem", "bal_v16_aut"] if c in sub.columns]
        out["row_tbl"] = tbl_html(sub[keep] if len(keep) >= 3 else sub.iloc[:, :7], fmt={c: "{:.0f}" for c in keep})
    else:
        out["row_tbl"] = "<p><em>See outputs/wp3/global_row_majority_history.csv</em></p>"

    # 3. Co-PI 68% vs Exact 95% Diff vs Non-Overlap 95%
    p_hpd = WP3 / "copi_hpd_68_vs_95_audit.csv"
    if p_hpd.exists():
        hp = pd.read_csv(p_hpd)
        sub = hp[hp["window"].isin(["2015->2025", "2024->2025"])].copy()
        keep = [c for c in ["indicator", "window", "dec_68hpd", "dec_95_diff", "unch_95_diff", "dec_95_sd", "unch_95_sd"] if c in sub.columns]
        out["copi_tbl"] = tbl_html(sub[keep] if len(keep) >= 3 else sub)
    else:
        out["copi_tbl"] = "<p><em>See outputs/wp3/copi_hpd_68_vs_95_audit.csv</em></p>"

    # 4. Global Kish N_eff table
    p_ne = WP3 / "global_v16_kish_neff_by_indicator.csv"
    if p_ne.exists():
        out["neff_tbl"] = tbl_html(pd.read_csv(p_ne))
    else:
        out["neff_tbl"] = "<p><em>See outputs/wp3/global_v16_kish_neff_by_indicator.csv</em></p>"

    # 5. Ten-polity polarization table
    p_f10 = WP3 / "focal10_v9_vs_v16_conf_sd_delta.csv"
    if p_f10.exists():
        out["f10_tbl"] = tbl_html(pd.read_csv(p_f10))
    else:
        out["f10_tbl"] = "<p><em>See outputs/wp3/focal10_v9_vs_v16_conf_sd_delta.csv</em></p>"

    # 6. DR 2017-2026 rhetoric + defect combined table
    p_rs = WP3 / "dr_2017_2026_rhetoric_and_structure.csv"
    p_dm = WP3 / "dr_2017_2026_defect_matrix.csv"
    if p_rs.exists() and p_dm.exists():
        rs = pd.read_csv(p_rs)
        dm = pd.read_csv(p_dm)
        comb = rs.merge(dm[[c for c in ["report_year", "dataset_version", "disclaimer_stage", "has_methodology_sec", "csv_dci_sd_gt_050_countries", "decimal_0005_bug", "activist_urls_n"] if c in dm.columns]], on="report_year", how="left")
        keep = [c for c in ["report_year", "dataset_version", "n_words", "alarm_per_10k_words", "alarm_eval_body_per_10k_words", "uncertainty_per_10k_words", "csv_dci_sd_gt_050_countries", "has_methodology_sec", "decimal_0005_bug", "urls_substack_partisan_tracker"] if c in comb.columns]
        out["dr_tbl"] = tbl_html(comb[keep])
    else:
        out["dr_tbl"] = "<p><em>See outputs/wp3/dr_2017_2026_rhetoric_and_structure.csv</em></p>"

    # 7. All-years Popoviciu table
    p_sd = WP3 / "global_v2xdl_delib_sd_bug_v8_v16.csv"
    if p_sd.exists():
        sd = pd.read_csv(p_sd)
        keep = [c for c in ["report_year", "dataset_version", "n_sd_gt_050", "median_dci_sd", "all_yrs_n_sd", "all_yrs_n_sd_gt_050", "all_yrs_pct_sd_gt_050"] if c in sd.columns]
        out["pop_tbl"] = tbl_html(sd[keep] if len(keep) >= 3 else sd)
    else:
        out["pop_tbl"] = "<p><em>See outputs/wp3/global_v2xdl_delib_sd_bug_v8_v16.csv</em></p>"

    # 8. Cross-study Test 2 (All countries + GDP + 6-Region FE)
    p_t2 = META / "test2_population_penalty_cascade.csv"
    if p_t2.exists():
        t2 = pd.read_csv(p_t2)
        sub = t2[(t2["sample"] == "all_countries") & (t2["controls"] == "gdp_plus_region_fe")]
        keep = [c for c in ["family", "variable", "n", "b_log10pop", "partial_r", "p_hc3", "penalty_100x_pop"] if c in sub.columns]
        out["t2_tbl"] = tbl_html(sub[keep], fmt={"b_log10pop": "{:+.4f}", "partial_r": "{:+.4f}", "p_hc3": "{:.5f}", "penalty_100x_pop": "{:+.4f}"})
    else:
        out["t2_tbl"] = "<p><em>See outputs/meta_cross_audit/test2_population_penalty_cascade.csv</em></p>"

    # 9. Cross-study Test 3 (top 10 hits)
    p_t3 = META / "test3_coder_to_credit_noise.csv"
    if p_t3.exists():
        t3 = pd.read_csv(p_t3).sort_values("spearman_p").head(10)
        keep = [c for c in ["outcome_y", "predictor_x", "spearman_rho", "spearman_q_fdr", "ols_p_hc3_ctrl", "ols_q_fdr", "ols_p_hc3_regfe"] if c in t3.columns]
        out["t3_tbl"] = tbl_html(t3[keep], fmt={"spearman_rho": "{:+.4f}", "spearman_q_fdr": "{:.5f}", "ols_p_hc3_ctrl": "{:.5f}", "ols_q_fdr": "{:.5f}", "ols_p_hc3_regfe": "{:.5f}"})
    else:
        out["t3_tbl"] = "<p><em>See outputs/meta_cross_audit/test3_coder_to_credit_noise.csv</em></p>"

    return out


CSS = """
@page {
    size: A4 portrait;
    margin: 14mm 13mm 15mm 13mm;
    @bottom-left {
        content: "mutursprache.de (ISSN 3056-6541) · Open-Science White Paper III (Global & DR 2017–2026 Audit · v1.3.4)";
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.0pt;
        color: #5A6778;
        border-top: 0.5pt solid #CBD5E1;
        padding-top: 3.5pt;
        width: 83%;
    }
    @bottom-right {
        content: "Page " counter(page) " of " counter(pages);
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.0pt;
        font-weight: bold;
        color: #1B365D;
        border-top: 0.5pt solid #CBD5E1;
        padding-top: 3.5pt;
        width: 17%;
        text-align: right;
    }
}
body {
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 8.65pt;
    line-height: 1.42;
    color: #1A2332;
    margin: 0;
}
.kicker {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.6pt;
    font-weight: bold;
    letter-spacing: 0.08em;
    color: #9E2A2B;
    text-transform: uppercase;
    margin-bottom: 4pt;
}
h1 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 16.5pt;
    line-height: 1.18;
    color: #1B365D;
    border-bottom: 2.2pt solid #1B365D;
    padding-bottom: 6pt;
    margin: 0 0 6pt 0;
}
.subtitle {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.0pt;
    color: #334155;
    line-height: 1.36;
    margin-bottom: 6pt;
}
.byline {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 8.1pt;
    color: #1B365D;
    font-weight: bold;
    margin-bottom: 9pt;
}
h2 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 11.4pt;
    color: #1B365D;
    border-left: 3.5pt solid #9E2A2B;
    padding-left: 7pt;
    margin: 12pt 0 5pt 0;
    page-break-after: avoid;
}
h3 {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.1pt;
    color: #9E2A2B;
    margin: 8pt 0 3.5pt 0;
    page-break-after: avoid;
}
p { margin: 0 0 5.5pt 0; }
ul, ol { margin: 2pt 0 5.5pt 15pt; padding: 0; }
li { margin-bottom: 2.5pt; }
.notice-box, .key-box {
    background: #F4F7FB;
    border: 0.6pt solid #CBD5E1;
    border-left: 3.5pt solid #1B365D;
    border-radius: 3pt;
    padding: 6.5pt 9.5pt;
    margin: 6.5pt 0;
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.8pt;
    line-height: 1.36;
    page-break-inside: avoid;
}
.key-box { border-left-color: #9E2A2B; background: #FDF4F4; }
.box-title { font-weight: bold; color: #1B365D; text-transform: uppercase; font-size: 7.2pt; letter-spacing: 0.05em; margin-bottom: 2.5pt; }
table {
    width: 100%;
    border-collapse: collapse;
    margin: 5pt 0 8pt 0;
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 6.9pt;
    line-height: 1.26;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
    background: #1B365D;
    color: #FFFFFF;
    text-align: left;
    padding: 3.5pt 4pt;
    border: 0.4pt solid #1B365D;
}
td {
    padding: 3.1pt 4pt;
    border: 0.4pt solid #CBD5E1;
    vertical-align: top;
}
tbody tr:nth-child(even) { background: #F8FAFC; }
code, pre {
    font-family: "DejaVu Sans Mono", Menlo, monospace;
    font-size: 7.1pt;
}
code { background: #EEF2F7; padding: 0.4pt 1.8pt; border-radius: 2pt; color: #1B365D; }
pre {
    background: #F4F7FB;
    border: 0.5pt solid #CBD5E1;
    border-left: 3pt solid #1B365D;
    padding: 6pt 8pt;
    white-space: pre-wrap;
    page-break-inside: avoid;
}
figure {
    margin: 6pt 0 8pt 0;
    padding: 4.5pt;
    border: 0.5pt solid #CBD5E1;
    background: #FFFFFF;
    page-break-inside: avoid;
}
figure img {
    display: block;
    max-width: 100%;
    max-height: 92mm;
    width: auto;
    height: auto;
    margin: 0 auto 3.5pt auto;
}
figure.card-fig img { max-height: 185mm; }
figcaption {
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.3pt;
    color: #334155;
    border-top: 0.5pt solid #E2E8F0;
    padding-top: 3pt;
    line-height: 1.3;
}
.page-break { page-break-before: always; break-before: page; }
"""


def build_html(t: dict[str, str]) -> str:
    figs = [img_uri(f"wp3_fig{i}_{s}.png") for i, s in [
        (1, "global_retroactive_drift"),
        (2, "row_rewrites_and_india"),
        (3, "copi_sensitivity_dashboard"),
        (4, "global_coder_neff_and_bridges"),
        (5, "conf_polarization_and_sd_bug"),
        (6, "rhetoric_and_defect_timeline"),
    ]]
    cards_html = []
    card_titles = [
        "Pattern #1 — The Global Shrinking Ruler (v5–v16)",
        "Pattern #2 — The Rewritten History Book (RoW Flips)",
        "Pattern #3 — The Mutiny in the Back Pages (4 of 5 Co-PIs)",
        "Pattern #4 — Moving the Statistical Goalposts (68% vs. 95%)",
        "Pattern #5 — The Global Empty Jury (92.2% linear / 99.4% β²)",
        "Pattern #6 — Calibration Walls Around the World (Bridge Silos)",
        "Pattern #7 — The Six-Year Impossible Error Bar (113,523 All-Yr Cells)",
        "Pattern #8 — From Academic Index to Advocacy Megaphone (DR 2017–2026)",
    ]
    for i, ctitle in enumerate(card_titles, 1):
        cu = img_uri(f"wp3_card_{i:02d}.png")
        cards_html.append(
            f'<div class="page-break"></div>'
            f'<h3>{html.escape(ctitle)}</h3>'
            f'<figure class="card-fig"><img src="{cu}" alt="WP3 Card {i:02d}">'
            f'<figcaption><b>Figure A.{i} (Card {i:02d}/08, Release v1.3.4):</b> {html.escape(ctitle)}.</figcaption></figure>'
        )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<div class="kicker">Comparative Political Methodology &middot; Open-Science Audit White Paper III &middot; Release v1.3.4</div>
<h1>From Academic Index to Advocacy Megaphone? A Ten-Year Forensic Audit of V-Dem’s Annual Democracy Reports (2017–2026) and Global Measurement Validity Across 179 Polities</h1>
<div class="subtitle">Third White Paper: Scaling the India Stress Test Globally — Cross-National Retroactive Drift (v5–v16), Historical Regime Rewriting (RoW), Quantitative Replication of the Four Co-PIs’ Dissent, Worldwide Effective Sample Collapse (Kish <i>N</i><sub>eff</sub>), Upstream CSV Corruption (Popoviciu Violation), Cross-Study Sovereign-Credit Cascade, and Ten-Year Publication-Layer Forensics</div>
<div class="byline">By Ajay Kumar &nbsp;&middot;&nbsp; Independent Researcher, Münster, Germany &nbsp;&middot;&nbsp; mutursprache.de (ISSN 3056-6541) &nbsp;&middot;&nbsp; CC BY-SA 4.0</div>

<table>
  <tbody>
    <tr><th style="width:26%;">Series &amp; Edition</th><td>Third White Paper (White Paper III) — December 26, 2026 (hardened rebuild: <b>Release v1.3.4</b>, December 31, 2026)</td></tr>
    <tr><th>Audited Corpus</th><td>All 10 official V-Dem Annual Democracy Reports (2017–2026; 620 pp., 295,396 words in <code>vdem-archive/democracy-reports/</code>) + 36 SHA-256 verified CSV archives (23.9 GB, <code>v5–v16</code>) + 824,711 <code>v16</code> coder-level rows</td></tr>
    <tr><th>Cross-Study Linkage</th><td>WGI 2026 Sovereign Audit (<code>v2.1</code>, 215 economies / Fitch SRM <code>n=171</code>) &amp; Grier &amp; Grier (2026) Re-Audit (18-donor SCM)</td></tr>
    <tr><th>Replication Repository</th><td>https://github.com/ruralhuman/vdem-v16-audit-india (Release <b><code>v1.3.4</code></b>; scripts under <code>scripts/wp3_*.py</code> &amp; <code>scripts/meta_audit_tests_1_to_3.py</code>)</td></tr>
    <tr><th>Build Provenance</th><td>v1.3.4 hardened rebuild (Dec 31, 2026) &middot; v1.3.5 typography &amp; metadata polish pass</td></tr>
    <tr><th>License</th><td>Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)</td></tr>
  </tbody>
</table>

<div class="notice-box">
  <div class="box-title">Methodological Transparency &amp; AI Collaboration Notice</div>
  This Third White Paper was directed, executed locally against official V-Dem archives, WGI/WJP Excel workbooks, and Democracy Report PDFs, and verified by Ajay Kumar with AI collaboration (Google Gemini). Every sign-test <i>p</i>-value, RoW flip tally, Kish <i>N</i><sub>eff</sub> rate, Popoviciu cell count, rhetoric density, cross-study correlation, figure, and Appendix A card reproduces directly from open scripts in <code>scripts/</code>.
</div>

<h2>Abstract</h2>
<p>Scaling White Papers I and II (Kumar, 2026a, 2026b) to <b>all 179 contemporary polities</b> across 36 official V-Dem CSV archives (<code>v5–v16</code>, 23.9 GB) and all ten Annual Democracy Reports (2017–2026; 620 pages, 295,396 words) establishes six systemic findings—reinforced by cross-study tests linking upstream V-Dem fragility directly to sovereign credit-rating blur and causal synthetic controls:</p>
<ol>
  <li><b>Asymmetric Global Retroactive Downward Drift:</b> Treating countries as independent observations, <b>153 of 179 polities (85.5%)</b> drifted net downward between earliest archive release and <code>v16</code> (exact country-level sign test <b><i>p</i> = 4.32 &times; 10<sup>&minus;23</sup></b>; fixed <code>v10</code>: <b>136/179</b>, <i>p</i> = 1.91 &times; 10<sup>&minus;12</sup>). At the country-year level, 3,349 of 4,457 CYs (75.14%, <i>p</i> = 8.24 &times; 10<sup>&minus;247</sup>) fell vs. earliest and 2,432 of 3,562 (68.28%) vs. <code>v10</code>. Western Europe &amp; North America updated symmetrically (<b>50.0%</b> down vs. <code>v10</code>, EDI <code>-0.00065</code>, LDI <code>+0.00199</code>), whereas Africa (88.2%), MENA (85.7%), Eastern Europe &amp; Central Asia (80.0%), and Top-15 populous nations (93.3%) drifted sharply downward.</li>
  <li><b>Retroactive Regime Rewriting (RoW, <code>v8–v16</code>):</b> 354 of 4,278 country-years (8.27%) flipped tier across 82 nations (45.8%), including 187 binary flips across 49 nations (117 down / 70 up). Both 2019 (<code>92–87</code>; balanced <code>n=178: 92–86 → 86–92</code>) and 2021 autocracy majorities were retroactively erased before DR 2025 re-announced <code>91–88</code>.</li>
  <li><b>4-of-5 Co-PI Institutional Schism &amp; Uncertainty Standard:</b> Replicating Coppedge, Gerring, Knutsen &amp; Teorell (DR 2024–2026) confirms India drives <b>63.1%</b> of the 2012–2025 democratic population drop (post-<code>.bfill()</code>: <b>&minus;25.74 pp</b> all vs. <b>&minus;9.51 pp</b> ex-India). Replacing 68% HPD with exact two-sided <b>95% difference tests</b> cuts 10-year LDI declines <code>-32.7%</code> (<code>52 → 35</code>, <code>74.3%</code> flat; 1-yr = <code>2</code>), while conservative <b>non-overlapping 95% CIs</b> cut them <code>-53.8%</code> (<code>52 → 24</code>, <code>82.7%</code> flat; 1-yr = <code>0/179</code>). Clean Elections among electoral regimes (<code>v2x_elecreg = 1</code>) rose <code>+0.0044</code>.</li>
  <li><b>Global Kish <i>N</i><sub>eff</sub> Collapse &amp; Bridge Silos:</b> Under linear <code>*_beta</code> weights, <b>92.2%</b> of nations fall below Kish <i>N</i><sub>eff</sub> &lt; 5 on High Courts (30.2% &le; 3, median 3.54, incl. Sweden 2.85 &amp; Australia 2.86); under IRT Fisher-information <b><code>β²</code></b> weights, that reaches <b>99.4% (178/179; 64.8% &le; 3; India 2.10)</b>. Globally, 58/179 polities (32.4%) have zero cross-regional active bridges, and India’s 2025 inter-coder SD (<code>1.1085</code>) is <b>10.86&times;</b> Sweden’s (<code>0.1021</code>) at identical ~<code>0.89</code> confidence.</li>
  <li><b>Six-Year Upstream CSV Popoviciu Violation (<code>v9–v14</code>):</b> Official CSVs shipped mathematically impossible <code>v2xdl_delib_sd</code> (<code>0.596–0.666 &gt; 0.500</code> on <code>[0, 1]</code>) for <b>179/179 countries</b>—covering <b>113,523 / 113,523 all-year historical cells (100.0%)</b>, including 1,074 terminal-year cells—before silent remediation in <code>v15</code> (<code>0.103</code>).</li>
  <li><b>Ten-Year Rhetoric &amp; Verbatim QA Breakdown:</b> Headline alarmist lexicon density surged <b>5.89&times;</b> (<code>21.3 → 125.6</code> per 10k words; header-stripped evaluative-only ex-<code>autocratiz*</code>: <b>3.09&times;</b>), accompanied by four-stage disclaimer distancing, deletion of the Methodology section in DR 2026, partisan Substack/tracker URLs (<code>DR 2021, 2024, 2026</code>), <code>DR 2022</code> p. 15’s literal typo (<i>“downgrade to electoral democracy”</i>), <code>DR 2026</code>’s <code>0.005%</code> 100&times; decimal bug (pp. 19, 28), and page-adjacent onset contradictions (<code>India 2008</code> Table 4 vs. <code>2009</code> p. 24; <code>Peru 2020</code> Table 4 vs. <code>2021</code> p. 23).</li>
</ol>

<h2>1. Trilogy Progression &amp; Global Retroactive Drift (<code>v5–v16</code>)</h2>
<p>Table 2.1 notes canonical hardened checkpoints across White Papers I–III (<code>0/1,402</code> India <code>v2x_polyarchy</code> step breaches from <code>v11.0+</code>; <code>33</code> canonical anchor rows in <code>india_anchor_matrix.csv</code>; country-level sign test <code>153/179, p = 4.32e-23</code>).</p>
{t['reg_tbl']}
<figure>
  <img src="{figs[0]}" alt="WP3 Figure 1">
  <figcaption><b>Figure 1:</b> Global retroactive downward drift across V-Dem <code>v5–v16</code> (179 polities; country-level sign test <code>153/179, p = 4.32e-23</code>; 300 DPI). Source: <code>scripts/wp3_global_retroactive_drift.py</code>.</figcaption>
</figure>

<h2>2. Retroactive Regime Rewriting (RoW, <code>v8–v16</code>) &amp; Balanced-Panel History</h2>
<p>Table below reproduces the balanced-panel (<code>n = 178</code>) contemporaneous vs. retroactive <code>v15</code>/<code>v16</code> majority counts for 2018–2025, confirming the erasure of DR 2020’s <code>92–86</code> autocracy majority to <code>86–92</code> before DR 2025’s re-announcement.</p>
{t['row_tbl']}
<figure>
  <img src="{figs[1]}" alt="WP3 Figure 2">
  <figcaption><b>Figure 2:</b> India’s retroactively rewritten RoW vintage matrix (<code>v8–v16</code>) and the erased DR 2020 global autocracy majority (354 tier flips / 187 binary flips; 300 DPI). Source: <code>scripts/wp3_row_vintage_flips.py</code>.</figcaption>
</figure>

<h2>3. Replicating the Four Co-PIs’ Dissent &amp; Uncertainty Standards (<code>v16</code>)</h2>
<p>Table below reports both the exact two-sided <b>95% difference test</b> (<code>1.96 &middot; &radic;(sd<sub>0</sub><sup>2</sup> + sd<sub>1</sub><sup>2</sup>)</code>) and conservative <b>non-overlapping 95% CIs</b> alongside V-Dem’s <code>68% HPD</code> headline rule.</p>
{t['copi_tbl']}
<figure>
  <img src="{figs[2]}" alt="WP3 Figure 3">
  <figcaption><b>Figure 3:</b> Post-<code>.bfill()</code> India Effect (<code>52.2% → 26.4%, −25.7 pp</code> vs. <code>41.7% → 32.2%, −9.5 pp</code> ex-India; India = <code>63.1%</code>) and three-bar <code>68% HPD</code> / Exact 95% Diff / Non-Overlapping 95% CI sensitivity comparison (300 DPI). Source: <code>scripts/wp3_copi_sensitivity_matrix.py</code>.</figcaption>
</figure>

<h2>4. Global Coder-Level Forensics: Kish <i>N</i><sub>eff</sub>, <code>β²</code> &amp; Bridge Silos</h2>
{t['neff_tbl']}
<h3>Ten-Polity Confidence–Polarization Benchmark (<code>v9–v16</code>)</h3>
{t['f10_tbl']}
<figure>
  <img src="{figs[3]}" alt="WP3 Figure 4">
  <figcaption><b>Figure 4:</b> Worldwide effective sample collapse (linear <code>β</code>: <code>92.2%</code> judicial Kish <i>N</i><sub>eff</sub> &lt; 5; IRT Fisher-information <code>β²</code>: <code>99.4%</code> / <code>64.8% ≤ 3</code>) and cross-regional active bridge calibration across 18 G20 &amp; top-populous polities (<code>v16</code>, 824,711 rows; 300 DPI). Source: <code>scripts/wp3_global_coder_forensics.py</code>.</figcaption>
</figure>

<h2>5. Ten-Year Democracy Report Forensics &amp; Upstream CSV Popoviciu Audit</h2>
<h3>All-Years Upstream CSV Popoviciu Verification (<code>v2xdl_delib_sd &gt; 0.50</code>, <code>v8–v16</code>)</h3>
{t['pop_tbl']}
<h3>Rhetorical Escalation, Disclaimer Split &amp; Defect Matrix (<code>DR 2017–2026</code>)</h3>
{t['dr_tbl']}
<figure>
  <img src="{figs[4]}" alt="WP3 Figure 5">
  <figcaption><b>Figure 5:</b> Ten-polity Confidence–Polarization Paradox and six-year upstream CSV Popoviciu SD violation (<code>113,523 / 113,523</code> all-year cells &gt; 0.50 across <code>v9–v14</code>; 300 DPI).</figcaption>
</figure>
<figure>
  <img src="{figs[5]}" alt="WP3 Figure 6">
  <figcaption><b>Figure 6:</b> Ten-year rhetorical escalation (<code>5.89&times;</code> headline / <code>3.09&times;</code> header-stripped evaluative-only ex-<code>autocratiz*</code>), 4-stage disclaimer split, and forensic defect matrix (<code>DR 2017–2026</code>; Substack/tracker citations verified in <code>'21, '24, '26</code>; 300 DPI).</figcaption>
</figure>

<div class="key-box">
  <div class="box-title">Additional Verbatim Findings From Deep PDF Audit (<code>v1.3.4</code>)</div>
  <b>DR 2022, p. 15:</b> Misprints India’s transition as <i>“downgrade to <b>electoral democracy</b> in 2020”</i> (for electoral autocracy). &nbsp;
  <b>DR 2026, pp. 23–24:</b> Table 4 prints India’s <code>Episode Start</code> as <b>2008</b> while p. 24 prose states <b>since 2009</b>; Table 4 prints Peru’s onset as <b>2020</b> while the paragraph immediately beneath it on p. 23 states <b>2021</b>. &nbsp;
  <b>DR 2026 External URLs:</b> Zero non-V-Dem academic journal URLs; 4 of 5 external links point to <code>bylinetimes.com</code>, <code>steadystate1.substack.com</code>, <code>courtwatch.news</code>, and <code>trumpactiontracker.info</code>.
</div>

<h2>6. Cross-Study Synthesis (<code>v1.3.4</code>): Bond Markets &amp; Causal Synthetic Controls</h2>
<p>Linking V-Dem directly to <b>WGI 2026 Sovereign Audit (<code>v2.1</code>)</b> and <b>Grier &amp; Grier (2026) Re-Audit (<code>v1.2</code>)</b> via <code>scripts/meta_audit_tests_1_to_3.py</code> establishes how upstream vulnerabilities propagate downstream:</p>
<ul>
  <li><b>Test 1 — Pure Vintage Drift Flips Causal Inference (18-donor SCM, fixed 1984–2019):</b> Swapping <code>v10 → v16</code> deepens India’s <code>v2x_polyarchy</code> ATT by <b>-27.9%</b> (<code>-0.1055 → -0.1350</code>), flipping exact RMSPE-ratio rank from <b>#3/19 (<i>p</i> = 0.158, null)</b> to <b>#1/19 (<i>p</i> = 0.0526, exact 1/19 floor)</b>, and deepens <code>v2x_rule</code> by <b>-51.3%</b>.</li>
  <li><b>Test 2 — Population-Scale Penalty Cascade (WGI 2026 Live Excel, 215 economies, <code>n = 171</code> matched, GDP + 6-Region FE):</b></li>
</ul>
{t['t2_tbl']}
<ul>
  <li><b>Test 3 — Coder Fragility Predicts Fitch Credit Noise (<code>n = 171</code>, FDR-corrected):</b></li>
</ul>
{t['t3_tbl']}

<h2>7. Six Reform Proposals &amp; Open Replication (<code>v1.3.4</code>)</h2>
<ol>
  <li>Enforce clear brand separation between the academic V-Dem dataset and Democracy Report advocacy.</li>
  <li>Deploy automated CI/CD mathematical sanity gates (Popoviciu SD &le; 0.50, diagram counts, table deduplication).</li>
  <li>Standardize headline reporting on <b>95% credible intervals</b> alongside equal- and population-weighted dual views.</li>
  <li>Ship mandatory Kish <i>N</i><sub>eff</sub> (both linear <code>β</code> and <code>β²</code>), cross-regional bridge counts, and inter-coder SD columns.</li>
  <li>Enforce a rolling <b>3-year historical vintage freeze</b> and public machine-readable version-diff / errata logs.</li>
  <li>Restore the Methodology section and require peer-reviewed / primary statutory fact-checking.</li>
</ol>
<pre>python3 scripts/wp3_global_retroactive_drift.py
python3 scripts/wp3_row_vintage_flips.py
python3 scripts/wp3_copi_sensitivity_matrix.py
python3 scripts/wp3_global_coder_forensics.py
python3 scripts/wp3_global_coder_forensics_part3.py
python3 scripts/wp3_pdf_report_forensics.py     # reads vdem-archive/democracy-reports/
python3 scripts/wp3_audit_dci_sd_bug_csv.py
python3 scripts/meta_audit_tests_1_to_3.py --workspace .. --out-dir outputs/meta_cross_audit
python3 scripts/wp3_make_figures.py &amp;&amp; python3 scripts/wp3_make_appendix_cards.py</pre>

<h2>8. References</h2>
<ul>
  <li>Kumar, A. (2026c). <i>From Academic Index to Advocacy Megaphone?</i> (White Paper III, Release <code>v1.3.4</code>). mutursprache (ISSN 3056-6541). https://github.com/ruralhuman/vdem-v16-audit-india</li>
  <li>Kumar, A. (2026a, 2026b). White Papers I &amp; II (V-Dem Audit Trilogy). mutursprache (ISSN 3056-6541).</li>
  <li>Coppedge, M., Gerring, J., Knutsen, C. H., Lindberg, S. I., Teorell, J., et al. (2015–2026). <i>V-Dem Datasets v5–v16</i>. DOI: <code>10.23696/vdemds26</code>.</li>
  <li>Lindberg, S. I., et al. (2017–2026). <i>V-Dem Annual Democracy Reports 2017–2026</i> (incl. Co-PI commentaries, DR 2024–2026, pp. 41–43).</li>
  <li>Kish, L. (1965). <i>Survey Sampling</i>. Wiley. &middot; Popoviciu, T. (1935). <i>Mathematica (Cluj)</i>, 9, 129–145.</li>
</ul>

<div class="page-break"></div>
<h2>Appendix A: Eight Global &amp; Publication-Layer Patterns (Cards 01–08)</h2>
<p>Programmatic <code>v1.3.4</code> public-explainer plates pairing everyday metaphors with verified global and Democracy Report checkpoints.</p>
{''.join(cards_html)}

</body></html>"""


def main() -> None:
    tbls = load_live_tables()
    doc_html = build_html(tbls)
    weasyprint.HTML(string=doc_html, base_url=str(REPO)).write_pdf(str(OUT_PDF))
    rd = PdfReader(str(OUT_PDF))
    print(f"[BUILT] {OUT_PDF.relative_to(REPO)}: {len(rd.pages)} pp., {OUT_PDF.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
