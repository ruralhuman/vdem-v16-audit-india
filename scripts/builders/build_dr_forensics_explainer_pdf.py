#!/usr/bin/env python3
"""
Standalone Plain-English Figure & Visual Explainer Builder (Ten-Year Forensic Companion v1.4.0)
===============================================================================================
Generates (matching VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf):
  - docs/explainers/dr-forensic-companion-explainers.md
  - docs/explainers/dr-forensic-companion-explainers.html
  - releases/VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
import weasyprint
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "dr_forensics"))
from dr_explainer_content import FIGURE_EXPLAINERS, PATTERN_EXPLAINERS

OUT_MD = REPO_ROOT / "docs" / "explainers" / "dr-forensic-companion-explainers.md"
OUT_HTML = REPO_ROOT / "docs" / "explainers" / "dr-forensic-companion-explainers.html"
OUT_PDF = REPO_ROOT / "releases" / "VDem_10Yr_Democracy_Reports_Figure_Explainers_mutursprache-v1.4.0-clean.pdf"


def strip_tags(s: str) -> str:
    s = s.replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*")
    s = s.replace("<code>", "`").replace("</code>", "`").replace("&times;", "×").replace("&minus;", "−")
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&mdash;", "—").replace("&ndash;", "–")
    return re.sub(r"<[^>]+>", "", s)


def build_markdown() -> str:
    lines = [
        "# Ten-Year Forensic Companion (DR 2017–2026) — Plain-English Figure & Visual Explainers (`v1.4.0`)",
        "",
        "* **Author:** Ajay Kumar (`mutursprache.de`, ISSN 3056-6541) · **License:** CC BY-SA 4.0",
        "* **Companion To:** *From Academic Bulletin to Advocacy Flagship: A Ten-Year Forensic Audit of V-Dem Annual Democracy Reports (2017–2026)*",
        "* **Purpose:** Non-expert walkthrough pairing every chart (Figures 1–6) and every infographic plate (Cards 01–08) with a day-to-day analogy, what the graphic really means, and why it matters.",
        "",
        "---",
        "",
        "## Part I — Plain-English Walkthrough of Main Quantitative Figures (Figures 1–6)",
        "",
    ]
    for fe in FIGURE_EXPLAINERS:
        lines.extend([
            f"### {fe['title']}",
            "",
            f"![Figure {fe['num']}](../../images/dr_forensics/{fe['file']})",
            "",
            f"* **Everyday Analogy:** {strip_tags(fe['analogy'])}",
            f"* **How to Read This Chart:** {strip_tags(fe['how_to_read'])}",
            f"* **What It Really Means:** {strip_tags(fe['what_it_means'])}",
            f"* **Why It Matters:** {strip_tags(fe['why_it_matters'])}",
            "",
            "---",
            "",
        ])

    lines.extend([
        "## Part II — Visual Gallery of Eight Publication-Layer Patterns (Cards 01–08)",
        "",
    ])
    for idx, pe in enumerate(PATTERN_EXPLAINERS, start=1):
        lines.extend([
            f"### Pattern #{idx} ({pe['num']}/08): {pe['name']}",
            "",
            f"![Card {pe['num']}](../../images/dr_forensics/{pe['card']})",
            "",
            f"* **Everyday Analogy ({pe['metaphor_title']}):** {strip_tags(pe['metaphor'])}",
            f"* **What It Really Means:** {strip_tags(pe['what_it_means'])}",
            f"* **Why It Matters:** {strip_tags(pe['why_it_matters'])}",
            "",
        ])
        for f in pe["facts"]:
            lines.append(f"  * {strip_tags(f)}")
        lines.extend(["", "---", ""])
    return "\n".join(lines)


def build_html() -> str:
    fig_sections = []
    for fe in FIGURE_EXPLAINERS:
        w = "78%" if fe["num"] == 5 else "98%"
        fig_sections.append(f"""
        <div class="page-break"></div>
        <div class="kicker">Part I &middot; Quantitative Chart Guide &middot; Figure {fe['num']} of 6</div>
        <h2>{fe['title']}</h2>
        <figure><img src="../../images/dr_forensics/{fe['file']}" style="width:{w};" /></figure>
        <div class="analogy-box"><div class="box-title">Everyday Analogy</div>{fe['analogy']}</div>
        <div class="qa-grid">
          <p><b>How to Read This Chart:</b> {fe['how_to_read']}</p>
          <p><b>What It Really Means:</b> {fe['what_it_means']}</p>
          <p><b>Why It Matters:</b> {fe['why_it_matters']}</p>
        </div>
        """)

    card_sections = []
    for idx, pe in enumerate(PATTERN_EXPLAINERS, start=1):
        facts_li = "".join(f"<li>{f}</li>" for f in pe["facts"])
        card_sections.append(f"""
        <div class="page-break"></div>
        <div class="kicker">Part II &middot; Forensic Pattern Card &middot; Pattern {pe['num']} of 08</div>
        <h2>Pattern #{idx}: {pe['name']}</h2>
        <figure class="card-compact"><img src="../../images/dr_forensics/{pe['card']}" /></figure>
        <div class="analogy-box crimson"><div class="box-title">Everyday Analogy &mdash; {pe['metaphor_title']}</div>{pe['metaphor']}</div>
        <div class="qa-grid">
          <p><b>What It Really Means:</b> {pe['what_it_means']}</p>
          <ul>{facts_li}</ul>
          <p><b>Why It Matters:</b> {pe['why_it_matters']}</p>
        </div>
        """)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Plain-English Figure &amp; Visual Explainers — V-Dem 10-Year Forensic Companion (v1.4.0)</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 14mm 15mm 14mm;
    @top-left {{
      content: "Ajay Kumar (2027) · Plain-English Visual Explainers (V-Dem DR 2017–2026)";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.2pt; color: #555; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 2.5pt;
    }}
    @top-right {{
      content: "mutursprache (ISSN 3056-6541) | CC BY-SA 4.0";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.2pt; color: #555; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 2.5pt;
    }}
    @bottom-left {{
      content: "mutursprache.de (ISSN 3056-6541) · Ten-Year Forensic Companion Visual Explainers (v1.4.0)";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.2pt; color: #555; border-top: 0.5pt solid #cbd5e1; padding-top: 2.5pt;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.2pt; font-weight: 600; color: #1b365d; border-top: 0.5pt solid #cbd5e1; padding-top: 2.5pt;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
  }}
  body {{ font-family: Georgia, "Times New Roman", serif; font-size: 9pt; line-height: 1.42; color: #1a202c; margin: 0; }}
  .kicker {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 7.5pt; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #9e1b32; margin-bottom: 4pt; }}
  h1 {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 18pt; line-height: 1.2; color: #1b365d; margin: 0 0 6pt 0; }}
  .subtitle {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 9.8pt; color: #334155; margin-bottom: 10pt; line-height: 1.38; }}
  .byline {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 8.6pt; font-weight: 600; color: #1b365d; border-bottom: 2pt solid #1b365d; padding-bottom: 5pt; margin-bottom: 12pt; }}
  h2 {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 11.2pt; color: #1b365d; border-bottom: 1.1pt solid #1b365d; padding-bottom: 2.5pt; margin: 0 0 7pt 0; page-break-after: avoid; }}
  p {{ margin: 0 0 5.5pt 0; text-align: justify; }}
  ul {{ margin: 3pt 0 6pt 0; padding-left: 15pt; }}
  li {{ margin-bottom: 2.5pt; font-size: 8.3pt; line-height: 1.35; text-align: justify; }}
  figure {{ margin: 4pt auto 7pt auto; text-align: center; page-break-inside: avoid; }}
  figure img {{ max-width: 100%; max-height: 128mm; width: auto; height: auto; border: 0.5pt solid #cbd5e1; padding: 2pt; background: #fff; }}
  figure.card-compact img {{ max-height: 132mm; width: auto; }}
  .analogy-box {{ background: #f0fdfa; border: 0.6pt solid #99f6e4; border-left: 3.5pt solid #1f6f78; padding: 6pt 9pt; margin: 5pt 0 7pt 0; font-size: 8.4pt; line-height: 1.38; page-break-inside: avoid; }}
  .analogy-box.crimson {{ background: #fff8f8; border-color: #fecaca; border-left-color: #9e1b32; }}
  .box-title {{ font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 7.6pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #1f6f78; margin-bottom: 2pt; }}
  .analogy-box.crimson .box-title {{ color: #9e1b32; }}
  .qa-grid {{ font-size: 8.4pt; line-height: 1.38; }}
  .cover-box {{ background: #f8fafc; border: 0.7pt solid #cbd5e1; border-left: 3.5pt solid #1b365d; padding: 9pt 11pt; margin: 10pt 0; font-size: 8.8pt; line-height: 1.44; }}
  table.toc {{ width: 100%; border-collapse: collapse; margin-top: 10pt; font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 8pt; }}
  table.toc th {{ background: #1b365d; color: #fff; text-align: left; padding: 4.5pt 6pt; }}
  table.toc td {{ padding: 4pt 6pt; border-bottom: 0.5pt solid #cbd5e1; }}
  table.toc tbody tr:nth-child(even) td {{ background: #f8fafc; }}
  code {{ font-family: "SF Mono", Menlo, monospace; font-size: 0.9em; background: #eef2f7; padding: 0.5pt 2pt; border-radius: 2pt; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>
  <div class="kicker">Open-Science Public-Explainer Guide &middot; Release v1.4.0 &middot; Non-Expert Edition</div>
  <h1>Plain-English Figure &amp; Visual Explainers: Ten Years of V-Dem Annual Democracy Reports (2017–2026)</h1>
  <div class="subtitle">Everyday Analogies, Chart-Reading Guides, and All Eight Forensic Infographic Plates Explaining What the Data Really Shows and Why It Matters</div>
  <div class="byline">By Ajay Kumar &middot; Independent Researcher, M&uuml;nster, Germany &middot; mutursprache.de (ISSN 3056-6541) &middot; CC BY-SA 4.0</div>

  <div class="cover-box">
    <b>Who This Visual Handbook Is For:</b> Journalists, students, policymakers, and citizens who want to understand our ten-year forensic audit of V-Dem's Annual Democracy Reports (620 pages, 372,110 tokens, 43 verified QA rules / 71 hits) without wrestling with Bayesian statistics or 500-page codebooks. Every single chart in Part I and every infographic plate in Part II is paired with a concrete day-to-day analogy, a plain-English reading guide, and why it matters in the real world.
  </div>

  <table class="toc">
    <thead><tr><th style="width:16%;">Section</th><th style="width:46%;">Visual Plate / Chart</th><th style="width:38%;">Everyday Analogy</th></tr></thead>
    <tbody>
      <tr><td><b>Part I · Fig 1</b></td><td>Rhetorical Escalation &amp; QA Defect Density</td><td>The Smoke Alarm Sensitivity Knob</td></tr>
      <tr><td><b>Part I · Fig 2</b></td><td>Six-Year Popoviciu Bound Violation</td><td>The 125% Rain Forecast</td></tr>
      <tr><td><b>Part I · Fig 3</b></td><td>Retroactive Drift vs. Shifting Report Dates</td><td>The Shrinking Tape Measure</td></tr>
      <tr><td><b>Part I · Fig 4</b></td><td>Ten-Year 12-Category Forensic Matrix</td><td>The Restaurant Health-Inspection Scorecard</td></tr>
      <tr><td><b>Part I · Fig 5</b></td><td>28-Rank Statistical Tie Around India</td><td>The Blurry Marathon Finish-Line Camera</td></tr>
      <tr><td><b>Part I · Fig 6</b></td><td>Upstream Fragility &rarr; Sovereign Credit Blur</td><td>Wobbly Ruler in the Bank's Mortgage Calculator</td></tr>
      <tr><td><b>Part II · 01–08</b></td><td>All 8 Programmatic Forensic Pattern Cards</td><td>8 Everyday Metaphors Paired With 300-DPI Plates</td></tr>
    </tbody>
  </table>

  <div class="cover-box" style="margin-top:12pt;">
    <b>Open-Science Verification &amp; Attribution (CC BY-SA 4.0):</b> All underlying CSVs, SHA-256 hashes, Python scripts (<code>scripts/dr_forensics/</code>), and full technical Companion PDF are publicly archived at <code>https://github.com/ruralhuman/vdem-v16-audit-india</code> (Release <code>v1.4.0</code>). Attribute both the V-Dem Institute (Coppedge et al., 2017–2026) and Ajay Kumar (2026–2027).
  </div>

  {''.join(fig_sections)}
  {''.join(card_sections)}
</body>
</html>
"""


def main() -> None:
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    OUT_MD.write_text(build_markdown(), encoding="utf-8")
    html_str = build_html()
    OUT_HTML.write_text(html_str, encoding="utf-8")
    weasyprint.HTML(filename=str(OUT_HTML), base_url=str(OUT_HTML.parent)).write_pdf(str(OUT_PDF))

    rd = PdfReader(str(OUT_PDF))
    print(f"[OK] Built Standalone Explainer MD   -> {OUT_MD}")
    print(f"[OK] Built Standalone Explainer HTML -> {OUT_HTML}")
    print(f"[OK] Built Standalone Explainer PDF  -> {OUT_PDF} ({len(rd.pages)} pages, {OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
