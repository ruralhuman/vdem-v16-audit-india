#!/usr/bin/env python3
"""
Standalone WeasyPrint Builder — White Paper II (v5–v16 Longitudinal Audit, v1.3.4 / v1.3.5)
Supports both compact (~7 pp.) and --full (~19 pp.) editions with all v1.3.4 fixes applied.
"""

from __future__ import annotations

import argparse
import html
from pathlib import Path
import pandas as pd
import weasyprint
from pypdf import PdfReader

REPO = Path(__file__).resolve().parent.parent
IMG = REPO / "images"
DOCS_CV = REPO / "docs" / "cross_version_outputs"
OUT = REPO / "outputs"
OUT_PDF = REPO / "releases" / "VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf"


def img_uri(name: str) -> str:
    p = IMG / name
    if not p.exists():
        return f"images/{name}"
    return p.as_uri()


def tbl_html(df: pd.DataFrame, max_rows: int | None = None) -> str:
    if max_rows is not None:
        df = df.head(max_rows)
    cols = list(df.columns)
    th = "".join(f"<th>{html.escape(str(c))}</th>" for c in cols)
    trs = []
    for _, r in df.iterrows():
        tds = []
        for c in cols:
            v = r[c]
            if pd.isna(v):
                s = "—"
            elif isinstance(v, float):
                s = f"{v:.4f}" if abs(v) < 10 else f"{v:,.2f}"
            else:
                s = str(v)
            tds.append(f"<td>{html.escape(s)}</td>")
        trs.append("<tr>" + "".join(tds) + "</tr>")
    return f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


def load_tables() -> dict[str, str]:
    out: dict[str, str] = {}
    for key, p in [
        ("anchor_tbl", DOCS_CV / "india_anchor_matrix.csv"),
        ("decomp_tbl", DOCS_CV / "india_component_decomp.csv"),
        ("coder_tbl", OUT / "india_coder_level_v9_v16_summary.csv"),
    ]:
        if p.exists():
            out[key] = tbl_html(pd.read_csv(p))
        else:
            out[key] = f"<p><em>See {p.relative_to(REPO)}</em></p>"
    return out


CSS = """
@page { size: A4 portrait; margin: 14mm 13mm 15mm 13mm; }
body { font-family: "DejaVu Serif", Georgia, serif; font-size: 8.9pt; line-height: 1.48; color: #1A2332; margin: 0; }
h1 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 16.5pt; color: #1B365D; border-bottom: 2.2pt solid #1B365D; padding-bottom: 6pt; }
h2 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 11.6pt; color: #1B365D; border-left: 3.5pt solid #9E2A2B; padding-left: 7pt; margin: 14pt 0 6pt 0; page-break-after: avoid; }
h3 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 9.4pt; color: #9E2A2B; margin: 10pt 0 4pt 0; page-break-after: avoid; }
table { width: 100%; border-collapse: collapse; margin: 6pt 0 10pt 0; font-family: "DejaVu Sans", Arial, sans-serif; font-size: 7.0pt; }
th { background: #1B365D; color: #FFF; padding: 3.5pt 4pt; text-align: left; }
td { padding: 3.2pt 4pt; border: 0.4pt solid #CBD5E1; vertical-align: top; }
figure { margin: 8pt 0 12pt 0; padding: 5pt; border: 0.5pt solid #CBD5E1; page-break-inside: avoid; }
figure img { display: block; max-width: 100%; max-height: 112mm; margin: 0 auto 4pt auto; }
figure.poster img { max-height: 195mm; }
.page-break { page-break-before: always; break-before: page; }
pre { background: #F4F7FB; border-left: 3pt solid #1B365D; padding: 7pt 9pt; font-size: 7.2pt; white-space: pre-wrap; }
"""

WP2_PATTERNS = [
    ("Pattern #1 — Unidirectional Retroactive Downward Drift",
     "25/25 overlapping years (2000–2024) revised downward between earliest release and v16 (mean -0.0453; trough -0.1244 on 2016 vs. v7.0). Fixed-vintage v10 control: 19/20 negative (mean -0.0401)."),
    ("Pattern #2 — Silent Revisionism Inside 68% HPD Bounds",
     "Canonical india_anchor_matrix.csv has 33 deduplicated rows; 0/1,402 step breaches on v2x_polyarchy (>= v11.0; 468/26,223 = 1.78% across all indicators v5–v16)."),
    ("Pattern #3 — Subjective Drift vs. Frozen Factual Anchors",
     "Universal Suffrage (v2x_suffr = 1.000) and Elected Officials (v2x_elecoff = 0.996) moved 0.0000; 100% of drift originated in subjective expert-coded pillars."),
    ("Pattern #4 — Confidence–Polarization Paradox",
     "Mean focus confidence ~0.81 (~0.89 across WP3 v16 4-indicator panel) while post-2014 inter-coder SD surged to 1.30–1.40 (approaching 1975–1977 Emergency highs of 1.73–1.77)."),
    ("Pattern #5 — Synchronized Panel Churn & Cohort Surges",
     "India coder-date rows jumped +62.8% in v13 (4,430 -> 7,211) and unique coders +46.9% (32 -> 47), coinciding with the steepest 2014 retroactive downgrade."),
    ("Pattern #6 — Legacy Archive Schema & Unlogged Drift Quirks",
     "Semicolon-delimited v6 CSV (decimal commas), misnamed CSV_4.zip (v5), byte-identical v11/v11.1 India slices, and zero published version-diff tables."),
]


def build_html(t: dict[str, str], full: bool = False) -> str:
    f1 = img_uri("wp2_fig1_india_country_year_drift.png")
    f2 = img_uri("wp2_fig2_india_component_decomp.png")
    f3 = img_uri("wp2_fig3_india_coder_spread.png")
    poster = img_uri("wp2_flaws_six_panel_20261224.jpeg")

    full_block = ""
    if full:
        patterns_html = "".join(
            f'<div class="page-break"></div><h3>{html.escape(title)}</h3><p>{html.escape(desc)}</p>'
            for title, desc in WP2_PATTERNS
        )
        full_block = f"""
<div class="page-break"></div>
<h2>Section 4A — Forensic Data Engineering &amp; Parser Pitfalls Resolved (36 CSVs, ~23.9 GB)</h2>
<ul>
  <li><b>India ID (<code>country_id = 39</code>):</b> Filter on <code>country_id.isin([39, 39.0])</code> before <code>country_text_id</code>/<code>country_name</code> fallbacks.</li>
  <li><b>Date Schema:</b> Parse 4-character year prefix from <code>historical_date</code> in coder-level CSVs.</li>
  <li><b>Parser Guardrails:</b> Two-stage header check, <code>sep=";"</code> &amp; <code>decimal=","</code> for <code>v6</code>, and deduplication of <code>v11/v11.1</code>.</li>
</ul>
<div class="page-break"></div>
<h2>Section 9A — Longitudinal Inoculation Matrix &amp; Five Reform Proposals</h2>
<table><thead><tr><th style="width:36%;">Likely Defense</th><th>Empirical Rebuttal (v5–v16)</th></tr></thead><tbody>
  <tr><td>1. Historical revisions reflect better data.</td><td>25/25 overlapping years negative (mean -0.0453); factual anchors moved 0.0000.</td></tr>
  <tr><td>2. 0/1,402 step breaches proves stability.</td><td>Wide 68% HPD bands mask cumulative rank erosion (#59/174 -> #73/179 on 2014).</td></tr>
  <tr><td>3. High confidence proves consensus.</td><td>~0.89 WP3 v16 panel confidence coexists with 1.30–1.40 post-2014 SD.</td></tr>
  <tr><td>4. Users should only analyze v16.</td><td>Cross-vintage slopes and citations depend on which archive release is used.</td></tr>
</tbody></table>
<pre>shasum -a 256 -c SHA256SUMS.txt
python3 scripts/audit_vdem_cross_version_india.py --archive-dir ./vdem-archive/extracted --v16-csv ./vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv --out-dir ./docs/cross_version_outputs
python3 scripts/audit_vdem_coder_level_v9_v16.py --extracted-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/vdem_v5_v16_audit.py --archive-dir ./vdem-archive/extracted --out-dir ./outputs
python3 scripts/make_audit_figures.py --repo-dir .</pre>
{patterns_html}
"""

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>When History Keeps Moving Downward: A Cross-Version Longitudinal Audit of V-Dem (v5–v16)</h1>
<p><b>Edition:</b> {'Full ~19-Page Restoration (--full)' if full else 'Compact Summary'} &middot; <b>Release v1.3.4 / v1.3.5</b> &middot; 25/25 overlapping years negative (mean -0.0453; trough -0.1244) &middot; 0/1,402 step breaches (&ge; v11.0; 33 canonical anchor rows).</p>
<h2>1. Layer A: Retroactive Drift &amp; Anchor Matrix</h2><figure><img src="{f1}" alt="WP2 Figure 1"></figure>{t['anchor_tbl']}
<div class="page-break"></div><h2>2. Layer A: Sub-Component Decomposition</h2><figure><img src="{f2}" alt="WP2 Figure 2"></figure>{t['decomp_tbl']}
<div class="page-break"></div><h2>3. Layer B: Multi-Release Coder-Level Forensics (v9–v16)</h2><figure><img src="{f3}" alt="WP2 Figure 3"></figure>{t['coder_tbl']}
{full_block}
<div class="page-break"></div><h2>Appendix A: Six Longitudinal Patterns</h2><figure class="poster"><img src="{poster}" alt="WP2 Poster"></figure>
</body></html>"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build WP2 Longitudinal PDF (compact or --full).")
    ap.add_argument("--full", action="store_true", help="Preserve full-length ~19-page depth & appendix walkthroughs")
    ap.add_argument("--emit-html", type=Path, default=None, help="Optional path to write rendered HTML manuscript")
    ap.add_argument("--out-pdf", type=Path, default=OUT_PDF, help="Output PDF path")
    args = ap.parse_args()

    tbls = load_tables()
    doc_html = build_html(tbls, full=args.full)
    if args.emit_html is not None:
        out_html = args.emit_html if args.emit_html.is_absolute() else REPO / args.emit_html
        out_html.parent.mkdir(parents=True, exist_ok=True)
        out_html.write_text(doc_html, encoding="utf-8")
        print(f"[HTML] {out_html}")

    out_pdf = args.out_pdf if args.out_pdf.is_absolute() else REPO / args.out_pdf
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(string=doc_html, base_url=str(REPO)).write_pdf(str(out_pdf))
    pages = len(PdfReader(str(out_pdf)).pages)
    print(f"[BUILT] {out_pdf} ({pages} pp., full={args.full})")


if __name__ == "__main__":
    main()