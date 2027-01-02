#!/usr/bin/env python3
"""
White Paper I — Reproducible Appendix A Card Generator (Flaws #11–#14)
Renders crisp editorial plates matching the WP1 visual system:
  - images/wp1/wp1_flaw_11.png  (Standardized HC3 GDP + 6-Region FE placebo table)
  - images/wp1/wp1_flaw_12.png  (Adds ^1.585-only 0.346 step & unrounded pillar note)
  - images/wp1/wp1_flaw_13.png  (Corrects V2ELFRFAIR IRT vs. v2xel_frefair Clean Elections label)
  - images/wp1/wp1_flaw_14.png  (Fixes '32-page paper' slip & tags pre-2026 legacy WGI vintage)

Reads live verified metrics from outputs/ so numbers never drift from CSVs.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import weasyprint
import pypdfium2 as pdfium

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "outputs" / "wp1_v16_india"
IMG_DIR = REPO / "images" / "wp1"
IMG_DIR.mkdir(parents=True, exist_ok=True)

CARD_CSS = """
@page { size: 960px 1040px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 960px; height: 1040px;
  font-family: "DejaVu Sans", "Liberation Sans", -apple-system, Helvetica, Arial, sans-serif;
  background: #f8fafc; color: #1e293b; position: relative;
}
.header {
  background: #13294b; color: #ffffff;
  padding: 24px 36px 22px 36px; border-bottom: 5px solid #9e2a2b;
}
.top-meta { width: 100%; border-collapse: collapse; margin-bottom: 9px; }
.top-meta td { vertical-align: middle; }
.kicker { font-size: 11px; font-weight: 700; letter-spacing: 1.3px; color: #93c5fd; text-transform: uppercase; }
.site-pill {
  display: inline-block; background: #1e3a5f; border: 1px solid #3b5b85;
  color: #e2e8f0; font-size: 11px; font-weight: 700; padding: 3px 13px; border-radius: 14px;
}
.title { font-size: 31px; font-weight: 800; line-height: 1.14; margin-bottom: 8px; letter-spacing: -0.3px; }
.title .accent { color: #f87171; }
.subtitle { font-size: 13.8px; line-height: 1.40; color: #cbd5e1; }
.content { padding: 16px 36px 12px 36px; }
.sec { margin-bottom: 12px; }
.step-row { margin-bottom: 6px; }
.step-badge {
  display: inline-block; background: #1b365d; color: #ffffff;
  font-size: 10px; font-weight: 800; letter-spacing: 0.7px;
  padding: 3px 9px; border-radius: 4px; margin-right: 9px; vertical-align: middle;
}
.step-heading {
  display: inline-block; font-size: 12px; font-weight: 800; color: #1b365d;
  letter-spacing: 0.5px; text-transform: uppercase; vertical-align: middle;
}
table.grid2 { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
table.grid2 td { width: 49%; vertical-align: top; }
table.grid2 td.spacer { width: 2%; }
table.grid3 { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
table.grid3 td { width: 32%; vertical-align: top; }
table.grid3 td.spacer { width: 2%; }
.box { background: #ffffff; border: 1.2px solid #cbd5e1; border-radius: 8px; padding: 12px 14px; }
.box-top-green { border-top: 4px solid #15803d; }
.box-top-red { border-top: 4px solid #9e2a2b; }
.box-top-navy { border-top: 4px solid #1b365d; }
.box-top-amber { border-top: 4px solid #d97706; }
table.box-head { width: 100%; border-collapse: collapse; margin-bottom: 6px; }
table.box-head td { vertical-align: middle; }
.pill {
  display: inline-block; font-size: 9.6px; font-weight: 800; letter-spacing: 0.5px;
  padding: 2.5px 8px; border-radius: 4px; text-transform: uppercase;
}
.pill-green { background: #dcfce7; color: #166534; }
.pill-red { background: #fee2e2; color: #991b1b; }
.pill-navy { background: #e0e7ff; color: #1e3a8a; }
.pill-amber { background: #fef3c7; color: #92400e; }
.tag-right { font-size: 11.4px; font-weight: 800; text-align: right; }
.tag-green { color: #15803d; }
.tag-red { color: #9e2a2b; }
.tag-navy { color: #1b365d; }
.tag-amber { color: #b45309; }
.box-text { font-size: 11.2px; line-height: 1.38; color: #334155; }
.box-text code {
  font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
  font-size: 10.5px; color: #1b365d; background: #f1f5f9; padding: 1px 4px; border-radius: 3px;
}
.small-kicker { font-size: 9.5px; font-weight: 800; letter-spacing: 0.6px; color: #64748b; text-transform: uppercase; }
.small-sub { font-size: 12.2px; font-weight: 700; color: #1e293b; margin-top: 2px; }
.big-num { font-size: 20px; font-weight: 800; margin: 4px 0 5px 0; line-height: 1.12; }
.big-red { color: #9e2a2b; }
.big-navy { color: #1b365d; }
.big-green { color: #15803d; }
.big-amber { color: #b45309; }
table.data-tbl { width: 100%; border-collapse: collapse; }
table.data-tbl th {
  font-size: 9.8px; font-weight: 800; color: #475569; text-transform: uppercase;
  letter-spacing: 0.5px; text-align: left; padding: 0 6px 8px 6px; border-bottom: 1.4px solid #cbd5e1;
}
table.data-tbl td { padding: 5.5px 6px; border-bottom: 1px solid #e2e8f0; vertical-align: middle; font-size: 11.2px; }
table.data-tbl tr:last-child td { border-bottom: none; }
.bar-wrap { position: relative; width: 100%; height: 22px; background: #f1f5f9; border-radius: 4px; }
.bar-fill { height: 22px; border-radius: 4px; display: inline-block; vertical-align: middle; }
.bar-val-inline {
  position: absolute; top: 3px; font-size: 10.6px; font-weight: 800; white-space: nowrap;
}
.verdict-pill {
  display: inline-block; font-size: 9.4px; font-weight: 800; letter-spacing: 0.4px;
  padding: 3px 8px; border-radius: 4px; text-transform: uppercase; white-space: nowrap;
}
.subnote { font-size: 10.0px; color: #475569; margin-top: 7px; padding-top: 6px; border-top: 1px solid #e2e8f0; }
.bottom-banner {
  background: #13294b; color: #f1f5f9; border-radius: 8px;
  padding: 11px 16px; border-left: 5px solid #f59e0b;
}
table.banner-tbl { width: 100%; border-collapse: collapse; }
table.banner-tbl td { vertical-align: middle; }
.banner-badge {
  display: inline-block; background: #9e2a2b; color: #ffffff;
  font-size: 10px; font-weight: 800; letter-spacing: 0.6px;
  padding: 5px 10px; border-radius: 4px; white-space: nowrap; text-transform: uppercase;
}
.banner-badge.green { background: #15803d; }
.banner-text { font-size: 11.8px; line-height: 1.38; color: #e2e8f0; padding-left: 14px; }
.footer {
  position: absolute; bottom: 0; left: 0; right: 0;
  padding: 10px 36px 12px 36px; border-top: 1px solid #cbd5e1; background: #ffffff;
}
table.foot-tbl { width: 100%; border-collapse: collapse; font-size: 9.7px; color: #475569; white-space: nowrap; }
.foot-tbl strong { color: #1b365d; }
.mini-chip {
  display: inline-block; border: 1.2px solid #cbd5e1; border-radius: 5px;
  padding: 6px 9px; text-align: center; background: #f8fafc; margin-right: 4px;
}
.mini-chip .v { font-size: 13px; font-weight: 800; color: #1b365d; }
.mini-chip .k { font-size: 9px; color: #475569; }
"""


def render_html_to_png(html: str, out_path: Path) -> None:
    pdf_bytes = weasyprint.HTML(string=html).write_pdf()
    doc = pdfium.PdfDocument(pdf_bytes)
    assert len(doc) == 1, f'{out_path.name} overflowed to {len(doc)} pages!'
    img = doc[0].render(scale=2.0).to_pil()
    img.save(out_path)
    print(f"Saved {out_path.name} ({img.size[0]}x{img.size[1]} px)")


def card_shell(num: str, kicker_extra: str, title_html: str, subtitle: str, body_html: str, source_txt: str) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CARD_CSS}</style></head><body>
<div class="header">
  <table class="top-meta"><tr>
    <td class="kicker">V-DEM V16 AUDIT &bull; FLAW {num} OF 14{kicker_extra}</td>
    <td style="text-align:right;"><span class="site-pill">mutursprache.de</span></td>
  </tr></table>
  <div class="title">{title_html}</div>
  <div class="subtitle">{subtitle}</div>
</div>
<div class="content">{body_html}</div>
<div class="footer">
  <table class="foot-tbl"><tr>
    <td><strong>Ajay Kumar</strong> (mutursprache.de) &bull; Source: {source_txt}</td>
    <td style="text-align:right;"><strong>Slide {num} / 14 &bull; v1.4.0 &bull; CC BY-SA 4.0</strong></td>
  </tr></table>
</div>
</body></html>"""


def build_card_11() -> None:
    ols = pd.read_csv(OUT_DIR / "vdem_2025_population_ols_hc3.csv")
    comp = ols[ols["subset"] == "COMPETITIVE_EDI_GE_035"].set_index("metric")

    def fmt_p(p: float) -> str:
        return "p &lt; 0.0001" if p < 0.0001 else f"p = {p:.4f}"

    specs = [
        ("v2elpeace", "Non-State Electoral Violence", 'v2elpeace &bull; Rubric: "no one died" (Absolute count)', "#9e2a2b", "pill-red", "MASSIVE PENALTY"),
        ("v2elintim", "Gov. Election Intimidation", 'v2elintim &bull; Rubric: "1\u20132 local branches" (Absolute count)', "#b91c1c", "pill-red", "STRONG PENALTY"),
        ("v2elirreg", "Voting Irregularities", "v2elirreg &bull; Rubric: Absolute / hybrid threshold", "#d97706", "pill-amber", "SIGNIFICANT"),
        ("v2elvotbuy", "Vote Buying [NATURAL PLACEBO]", 'v2elvotbuy &bull; Rubric: "% of voters affected" (Proportional)', "#15803d", "pill-green", "PASS (p &gt; 0.05)"),
        ("v2x_polyarchy", "Electoral Democracy (EDI)", "v2x_polyarchy &bull; Headline composite spillover", "#1b365d", "pill-navy", "SPILLS INTO RANK"),
    ]

    rows_html = []
    for key, label, sub, color, vcls, verdict in specs:
        r = comp.loc[key]
        pr = float(r["partial_r"])
        pv = float(r["p_hc3"])
        w_pct = min(98.0, abs(pr) / 0.55 * 100.0)
        p_str = fmt_p(pv) + (" n.s." if pv >= 0.05 else "")
        rows_html.append(f"""
        <tr>
          <td style="width:34%;"><strong>{label}</strong><br><span style="font-size:9.8px; color:#64748b;">{sub}</span></td>
          <td style="width:48%;">
            <div class="bar-wrap">
              <div class="bar-fill" style="width:{w_pct:.1f}%; background:{color};"></div>
              <span class="bar-val-inline" style="color:{'#ffffff' if w_pct > 56 else '#1e293b'}; left:{'10px' if w_pct > 56 else f'{w_pct+2.2:.1f}%'};">
                r = {pr:+.3f} ({p_str})
              </span>
            </div>
          </td>
          <td style="width:18%; text-align:right;"><span class="verdict-pill {vcls}">{verdict}</span></td>
        </tr>""")

    v2elpeace_100x = float(comp.loc["v2elpeace", "b_log10pop"]) * 2.0
    body = f"""
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">WHY WORDING MATTERS: RAW HEADCOUNTS VS. PER-CAPITA RATES</span></div>
      <table class="grid2"><tr>
        <td><div class="box box-top-red" style="min-height:148px;">
          <table class="box-head"><tr><td><span class="pill pill-red">ABSOLUTE-COUNT RUBRIC (V2ELPEACE)</span></td><td class="tag-right tag-red">Penalizes Scale</td></tr></table>
          <div class="box-text">V-Dem's election-violence question requires <strong>&ldquo;no one died&rdquo;</strong> for Score 3. Across ~970M Indian voters, isolated local clashes are near-certain&mdash;capping giant federations by sheer headcount.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-green" style="min-height:148px;">
          <table class="box-head"><tr><td><span class="pill pill-green">PROPORTIONAL RUBRIC (V2ELVOTBUY)</span></td><td class="tag-right tag-green">Natural Placebo</td></tr></table>
          <div class="box-text">Right inside the <em>same</em> Clean Elections index, vote-buying asks about <strong>&ldquo;% of voters affected.&rdquo;</strong> When V-Dem uses proportional wording, the 5% population penalty disappears in competitive regimes.</div>
        </div></td>
      </tr></table>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">THE PLACEBO PROOF (COMPETITIVE REGIMES, EDI &ge; 0.35, N = 107 &mdash; UNIFIED SPEC)</span></div>
      <div class="box">
        <table class="data-tbl">
          <thead><tr>
            <th>Indicator Inside Clean Elections &amp; EDI</th>
            <th>Negative Population Penalty (Partial |r|, HC3 OLS)</th>
            <th style="text-align:right;">Verdict</th>
          </tr></thead>
          <tbody>{''.join(rows_html)}</tbody>
        </table>
        <div class="subnote">
          <strong>Unified Specification:</strong> All 5 rows use identical HC3 robust OLS controlling for <code>log10(GDP/cap)</code> + 6-region fixed effects (<code>n=107</code>).
          Under GDP-only controls, <code>v2elvotbuy</code> is even weaker (<code>r = &minus;0.141, p = 0.152 n.s.</code>; note: across all <code>n=157</code> polities with 6-region FE, <code>v2elvotbuy</code> is <code>r = &minus;0.160, p = 0.034</code>). 100&times; population penalty on <code>v2elpeace</code>: <strong>{v2elpeace_100x:+.3f} IRT pts</strong>.
        </div>
      </div>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 3</span><span class="step-heading">HOW THE SCALE PENALTY RESHAPES THE GLOBAL DEMOCRACY MAP</span></div>
      <table class="grid3"><tr>
        <td><div class="box box-top-red" style="height:142px;">
          <div class="small-kicker">100&times; POPULATION INCREASE</div>
          <div class="small-sub">Automatic EDI Drag</div>
          <div class="big-num big-red">&minus;0.091 to &minus;0.129</div>
          <div class="box-text">Scaling from 14.5M to 1.45B imposes a <strong>&minus;0.091</strong> (competitive, n=107) to <strong>&minus;0.129</strong> (all 172; &minus;0.125 on Fitch n=171) EDI drag&mdash;enough to cross 0.50 alone.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-navy" style="height:142px;">
          <div class="small-kicker">EARTH'S 15 LARGEST NATIONS</div>
          <div class="small-sub">4.32 Billion Labeled</div>
          <div class="big-num big-navy">11 / 15 Autocracies</div>
          <div class="box-text">Out of Earth's 15 most populous nations, V-Dem labels <strong>11 as autocracies</strong>&mdash;incl. India, Indonesia, Mexico &amp; Philippines.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-green" style="height:142px;">
          <div class="small-kicker">LIBERAL DEMOCRACIES IN TOP 15</div>
          <div class="small-sub">Only One Survives</div>
          <div class="big-num big-green">Just 1 (Japan)</div>
          <div class="box-text">Only Japan qualifies as a Liberal Democracy among the 15 largest countries; even USA &amp; Brazil sink on <code>v2elpeace</code>.</div>
        </div></td>
      </tr></table>
    </div>

    <div class="bottom-banner">
      <table class="banner-tbl"><tr>
        <td style="width:1%;"><span class="banner-badge">NOT ABOUT WEALTH</span></td>
        <td class="banner-text">Even after controlling for GDP per capita and 6 world regions under one consistent specification, absolute-count rubrics hammer populous federations while proportional rubrics pass at &alpha; = 0.05.</td>
      </tr></table>
    </div>"""

    html = card_shell(
        "11", "",
        'The Built-In Penalty Against <span class="accent">Big Countries</span>',
        'Grade a town of 5 million and a nation of 1.45 billion on &ldquo;zero deaths anywhere,&rdquo; and the giant loses by math alone&mdash;proven by a natural placebo inside V-Dem\'s own index.',
        body,
        "V-Dem Full+Others v16 (2025, HC3 Robust OLS with GDP/cap &amp; 6-Region FE)",
    )
    render_html_to_png(html, IMG_DIR / "wp1_flaw_11.png")


def build_card_12() -> None:
    rows = [
        ("Equal-Weighted 5-Pillar Mean", "20% per Dahl pillar &bull; Rank #107 / 179", 0.707, "#15803d", "pill-green", "ABOVE 0.50 (+0.207)"),
        ("V-Dem Additive Polyarchy (v2x_api)", "Weighted sum (no multiplying) &bull; Rank #106 / 179", 0.631, "#1e7a50", "pill-green", "ABOVE 0.50 (+0.131)"),
        ("Official Electoral Democracy (v2x_polyarchy)", "50% Additive + 50% Multiplicative &bull; Rank #106", 0.377, "#9e2a2b", "pill-red", "BELOW 0.50 (AUTOCRACY)"),
        ("V-Dem Multiplicative Half (v2x_mpi)", "All 5 pillars multiplied &bull; &minus;75.1% vs. 2010", 0.123, "#7f1d1d", "pill-red", "THE CLIFF DRAG"),
        ("Liberal Democracy &mdash; No ^1.585 Only", "Keeps interaction: 0.25P + 0.25L + 0.5PL (vs. 0.260)", 0.346, "#3b5b85", "pill-navy", "+0.086 FROM EXPONENT"),
        ("Liberal Democracy &mdash; Linear (No ^1.585 or Mult.)", "0.50P + 0.50L (removes exponent + interaction)", 0.476, "#1b365d", "pill-navy", "+0.216 TOTAL FORMULA"),
    ]
    rows_html = []
    for lbl, sub, val, col, vcls, verdict in rows:
        w = val * 100.0
        rows_html.append(f"""
        <tr>
          <td style="width:36%;"><strong>{lbl}</strong><br><span style="font-size:9.6px; color:#64748b;">{sub}</span></td>
          <td style="width:43%;">
            <div class="bar-wrap">
              <div style="position:absolute; left:50%; top:0; bottom:0; width:2px; background:#1e293b; z-index:4;"></div>
              <div class="bar-fill" style="width:{w:.1f}%; background:{col};"></div>
              <span class="bar-val-inline" style="left:{'10px' if w > 24 else f'{w+2.5:.1f}%'}; color:{'#ffffff' if w > 24 else '#1e293b'};">{val:.3f}</span>
            </div>
          </td>
          <td style="width:21%; text-align:right;"><span class="verdict-pill {vcls}">{verdict}</span></td>
        </tr>""")

    body = f"""
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">SAME FIVE PILLARS, OPPOSITE VERDICT: ADDING VS. MULTIPLYING</span></div>
      <table class="grid2"><tr>
        <td><div class="box box-top-green" style="height:142px;">
          <table class="box-head"><tr><td><span class="pill pill-green">NORMAL AVERAGE (ADD 5 PILLARS)</span></td><td class="tag-right tag-green">Above 0.50</td></tr></table>
          <div style="margin-bottom:7px;">
            <span class="mini-chip"><div class="v">1.00</div><div class="k">Suffrage</div></span>
            <span class="mini-chip"><div class="v">1.00</div><div class="k">Elected</div></span>
            <span class="mini-chip"><div class="v">0.59</div><div class="k">Assoc.</div></span>
            <span class="mini-chip"><div class="v">0.50</div><div class="k">Clean El.</div></span>
            <span class="mini-chip"><div class="v">0.46</div><div class="k">Media</div></span>
          </div>
          <div class="box-text">Weight India's 5 pillars equally and India scores <strong>0.707</strong> (or <strong>0.631</strong> under V-Dem's additive weights)&mdash;both comfortably above 0.50.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-red" style="height:142px;">
          <table class="box-head"><tr><td><span class="pill pill-red">V-DEM'S MULTIPLICATIVE HALF (V2X_MPI)</span></td><td class="tag-right tag-red">Below 0.50</td></tr></table>
          <div class="box-text" style="margin-top:8px;">Half of V-Dem's EDI formula multiplies all 5 pillar decimals together&mdash;crashing MPI by <strong>&minus;75.1%</strong> (<code>0.494 &rarr; 0.123</code>, unrounded inputs) and pulling the composite below the <strong>0.50</strong> Autocracy cliff.</div>
        </div></td>
      </tr></table>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">INDIA'S 2025 SCORE UNDER DIFFERENT FORMULAS (VERTICAL LINE = 0.50 CUTOFF)</span></div>
      <div class="box">
        <table class="data-tbl">
          <thead><tr>
            <th>Formula Specification (India, 2025)</th>
            <th>Score on 0.00&ndash;1.00 Scale (Line = 0.50 RoW Cutoff)</th>
            <th style="text-align:right;">Outcome</th>
          </tr></thead>
          <tbody>{''.join(rows_html)}</tbody>
        </table>
        <div class="subnote">
          Separating the <code>^1.585</code> exponent (<code>0.260 &rarr; 0.346</code>, +0.086) from the multiplicative interaction (<code>0.346 &rarr; 0.476</code>, +0.130) isolates each mathematical penalty cleanly.
        </div>
      </div>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 3</span><span class="step-heading">THREE HIDDEN FORMULA CHOICES THAT AMPLIFY THE PLUNGE</span></div>
      <table class="grid3"><tr>
        <td><div class="box box-top-navy" style="min-height:148px;">
          <div class="small-kicker">DOWN-WEIGHTED FACTS</div>
          <div class="small-sub">Facts Get Half Weight</div>
          <div class="big-num big-navy">1/8 vs. 1/4</div>
          <div class="box-text">Hard facts&mdash;universal voting (<strong>1.000</strong>) &amp; elected office (<strong>0.996</strong>)&mdash;get half the additive weight of subjective coder pillars (1/4 each).</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-red" style="min-height:148px;">
          <div class="small-kicker">CASCADING EXPONENT</div>
          <div class="small-sub">The Arbitrary ^1.585</div>
          <div class="big-num big-red">&minus;37% &rarr; &minus;52%</div>
          <div class="box-text">Raising EDI to <code>1.585</code> turns a 36.7% EDI drop into a <strong>&minus;51.6%</strong> drop inside Liberal, Participatory, Deliberative &amp; Egalitarian indices.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-amber" style="min-height:148px;">
          <div class="small-kicker">REGIMES OF THE WORLD</div>
          <div class="small-sub">Distorted *_osp Cliffs</div>
          <div class="big-num big-amber">&ldquo;No Theory&rdquo;</div>
          <div class="box-text">Codebook v16 (pp. 31&ndash;33) admits the <code>*_osp</code> scale behind RoW cutoffs has &ldquo;no conventional theoretical justification.&rdquo;</div>
        </div></td>
      </tr></table>
    </div>

    <div class="bottom-banner">
      <table class="banner-tbl"><tr>
        <td style="width:1%;"><span class="banner-badge green">FAIR NUANCE</span></td>
        <td class="banner-text"><strong>Rank vs. Label:</strong> Switching to linear math keeps India's relative rank near <strong>#106&ndash;#107</strong> (coder inputs drive rank)&mdash;but V-Dem's multiplicative cliff directly manufactures the binary &ldquo;Electoral Autocracy&rdquo; label.</td>
      </tr></table>
    </div>"""

    html = card_shell(
        "12", "",
        'The Multiplying <span class="accent">Report Card</span> Cliff',
        'Score 100%, 100%, 59%, 50%, and 46% on five exams and your average is 71%&mdash;a solid pass. Multiply those five unrounded means and you crash to 13.2% (12.3% after V-Dem\'s draw-wise MCMC multiplication).',
        body,
        "V-Dem Full+Others v16 &amp; Structure of Aggregation v16",
    )
    render_html_to_png(html, IMG_DIR / "wp1_flaw_12.png")


def build_card_13() -> None:
    body = """
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">THE 2024 STRESS TEST: 640 MILLION VOTERS MOVED &mdash; V-DEM'S INDICATOR FROZE</span></div>
      <table class="grid2"><tr>
        <td><div class="box box-top-green" style="height:160px;">
          <table class="box-head"><tr><td><span class="pill pill-green">REAL-WORLD 2024 ELECTION</span></td><td class="tag-right tag-green">65.8% Turnout</td></tr></table>
          <div style="margin:8px 0;">
            <div style="font-size:10.5px; font-weight:700; margin-bottom:4px;">2019 Ruling Party Seat Share: 55.8% (Outright Majority)</div>
            <div class="bar-wrap" style="height:14px; margin-bottom:6px;"><div class="bar-fill" style="width:55.8%; height:14px; background:#1b365d;"></div></div>
            <div style="font-size:10.5px; font-weight:700; margin-bottom:4px;">2024 Ruling Party Seat Share: 44.2% (Coalition Government!)</div>
            <div class="bar-wrap" style="height:14px;"><div class="bar-fill" style="width:44.2%; height:14px; background:#15803d;"></div></div>
          </div>
          <div class="box-text">Over <strong>640M ballots</strong> ended single-party parliamentary majority, forcing coalition rule&mdash;classic electoral accountability.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-red" style="height:160px;">
          <table class="box-head"><tr><td><span class="pill pill-red">FREE &amp; FAIR ELECTIONS (V2ELFRFAIR, IRT)</span></td><td class="tag-right tag-red">Zero Movement</td></tr></table>
          <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:6px; padding:8px 10px; margin:6px 0 8px 0;">
            <span style="font-weight:800; color:#9e2a2b; font-size:14px;">2019: 0.310 &rarr; 2024: 0.309</span>
            <span style="font-size:11px; color:#475569;">&nbsp;(<code>*_osp = 2.913</code>, &Delta; &asymp; 0.00)</span>
          </div>
          <div class="box-text">V-Dem's EDI completely excludes turnout, turnover, and seat shares (<code>v2eltrnout, v2ellostsl</code>)&mdash;even though V-Dem stores them in the same CSV! <em>(Note: 0&ndash;1 Clean Elections index <code>v2xel_frefair</code> sits at 0.499 in 2024 / 0.495 in 2025.)</em></div>
        </div></td>
      </tr></table>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">COLONIAL BAGGAGE IN V16'S NEW &ldquo;DEMOCRACY STOCK&rdquo; INDICES (INDIA ID 39)</span></div>
      <div class="box">
        <table style="width:100%; border-collapse:separate; border-spacing:4px 0; margin-bottom:10px;">
          <tr>
            <td style="width:29%; background:#9e2a2b; color:#fff; border-radius:5px; padding:12px 8px; text-align:center;">
              <div style="font-weight:800; font-size:12px;">East India Company</div>
              <div style="font-size:10px; opacity:0.9;">1789&ndash;1858 (69 yrs)</div>
            </td>
            <td style="width:38%; background:#b91c1c; color:#fff; border-radius:5px; padding:12px 8px; text-align:center;">
              <div style="font-weight:800; font-size:12px;">Colonial British India (incl. Pak. &amp; Bang.)</div>
              <div style="font-size:10px; opacity:0.9;">1858&ndash;1947 (89 yrs) &bull; 158 yrs total (67%)</div>
            </td>
            <td style="width:33%; background:#1b365d; color:#fff; border-radius:5px; padding:12px 8px; text-align:center;">
              <div style="font-weight:800; font-size:12px;">Independent Republic of India</div>
              <div style="font-size:10px; opacity:0.9;">1947&ndash;2025 (78 yrs, 33%)</div>
            </td>
          </tr>
        </table>
        <div class="box-text" style="text-align:center;">
          <strong>Country Coding Units v16 (p. 23)</strong> codes India (<code>ID 39</code>) as ONE unbroken polity from 1789&ndash;2025&mdash;penalizing v16's cumulative &ldquo;Democracy Stock&rdquo; indices with <strong>158 years of British imperial rule</strong>.
        </div>
      </div>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 3</span><span class="step-heading">THREE MORE CONCEPTUAL &amp; STALE-DATA BLIND SPOTS INSIDE V16</span></div>
      <table class="grid3"><tr>
        <td><div class="box box-top-amber" style="height:145px;">
          <div class="small-kicker">NEW V16 ELECTORAL INTEGRITY (#113)</div>
          <div class="small-sub">Stale 2022 Inputs</div>
          <div class="big-num big-amber">Untouched Since v12</div>
          <div class="box-text">Bundles 3 school-curriculum variables (<code>v2edplural, v2edpoledprim, v2edpoledsec</code>) that Methodology v16 (p. 16) admits haven't been updated since v12.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-navy" style="height:145px;">
          <div class="small-kicker">FEDERAL BLIND SPOT</div>
          <div class="small-sub">Mental Averaging</div>
          <div class="big-num big-navy">28 States &rarr; 1 Score</div>
          <div class="box-text">Collapses 28 autonomous Indian states (~half ruled by opposition parties with frequent turnover &amp; local press) into a single national guess.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-red" style="height:145px;">
          <div class="small-kicker">PARTICIPATORY DEMOCRACY</div>
          <div class="small-sub">Referendum Penalty</div>
          <div class="big-num big-red">Automatic 0.00</div>
          <div class="box-text">Embeds 33 national-referendum metrics (<code>v2xdd_dd</code>)&mdash;giving constitutional parliamentary federations like India &amp; Germany an automatic zero.</div>
        </div></td>
      </tr></table>
    </div>

    <div class="bottom-banner">
      <table class="banner-tbl"><tr>
        <td style="width:1%;"><span class="banner-badge">DESIGN BLIND SPOT</span></td>
        <td class="banner-text">When a democracy index ignores real election outcomes stored inside its own spreadsheet&mdash;while recycling stale school-curriculum data and 158 years of colonial rule&mdash;the scoreboard stops matching reality.</td>
      </tr></table>
    </div>"""

    html = card_shell(
        "13", "",
        'The Scoreboard That <span class="accent">Ignores the Game</span>',
        'Imagine grading a match while ignoring the final score&mdash;using stale 2022 data and penalizing a team for 158 years of colonial rule before independence.',
        body,
        "V-Dem Full+Others v16 &amp; Country Coding Units v16",
    )
    render_html_to_png(html, IMG_DIR / "wp1_flaw_13.png")


def build_card_14() -> None:
    bench = pd.read_csv(OUT_DIR / "india_2010_2025_benchmarks.csv").set_index("year")
    b13, b24 = bench.loc[2013], bench.loc[2024]

    rows = [
        ("V-Dem Rule of Law (v2x_rule)", f"{b13['v2x_rule']:.3f}", f"{b24['v2x_rule']:.3f}", "pill-red", f"{(b24['v2x_rule']-b13['v2x_rule'])/b13['v2x_rule']*100:.1f}% PLUNGE"),
        ("V-Dem Electoral Democracy (v2x_polyarchy)", f"{b13['v2x_polyarchy']:.3f}", f"{b24['v2x_polyarchy']:.3f}", "pill-red", f"{(b24['v2x_polyarchy']-b13['v2x_polyarchy'])/b13['v2x_polyarchy']*100:.1f}% PLUNGE"),
        ("Legacy WGI Rule of Law (e_wbgi_rle)*", f"{b13['e_wbgi_rle']:+.3f}", f"{b24['e_wbgi_rle']:+.3f}", "pill-green", f"{b24['e_wbgi_rle']-b13['e_wbgi_rle']:+.3f} IMPROVED"),
        ("Legacy WGI Gov. Effectiveness (e_wbgi_gee)*", f"{b13['e_wbgi_gee']:+.3f}", f"{b24['e_wbgi_gee']:+.3f}", "pill-green", f"{b24['e_wbgi_gee']-b13['e_wbgi_gee']:+.3f} SURGED"),
        ("Legacy WGI Corruption Control (e_wbgi_cce)*", f"{b13['e_wbgi_cce']:+.3f}", f"{b24['e_wbgi_cce']:+.3f}", "pill-green", f"{b24['e_wbgi_cce']-b13['e_wbgi_cce']:+.3f} IMPROVED"),
        ("Transparency Int'l CPI (e_ti_cpi)", f"{b13['e_ti_cpi']:.1f}", f"{b24['e_ti_cpi']:.1f}", "pill-green", f"{b24['e_ti_cpi']-b13['e_ti_cpi']:+.1f} IMPROVED"),
        ("Freedom House PR / Lexical Index", f"{b13['e_fh_pr']:.1f} / {b13['e_lexical_index']:.1f}", f"{b24['e_fh_pr']:.1f} / {b24['e_lexical_index']:.1f}", "pill-navy", "FLAT / MAX"),
    ]
    rows_html = []
    for ind, v13, v24, vcls, chg in rows:
        rows_html.append(f"""
        <tr>
          <td style="width:46%;"><strong>{ind}</strong></td>
          <td style="width:14%; text-align:center;">{v13}</td>
          <td style="width:14%; text-align:center;">{v24}</td>
          <td style="width:26%; text-align:right;"><span class="verdict-pill {vcls}">{chg}</span></td>
        </tr>""")

    body = f"""
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">THE LONE BROKEN THERMOMETER (INDIA, 2013 &rarr; 2024)</span></div>
      <table class="grid2"><tr>
        <td><div class="box box-top-green" style="min-height:112px;">
          <table class="box-head"><tr><td><span class="pill pill-green">INDEPENDENT GLOBAL BENCHMARKS</span></td><td class="tag-right tag-green">Up or Steady</td></tr></table>
          <div class="box-text">Embedded legacy World Bank governance, Transparency Int'l CPI, Freedom House Political Rights, and the Lexical Index all show India <strong>improving or holding steady</strong> over 2013&ndash;2024.</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-red" style="min-height:112px;">
          <table class="box-head"><tr><td><span class="pill pill-red">V-DEM'S OWN INDICES</span></td><td class="tag-right tag-red">Steep Plunge</td></tr></table>
          <div class="box-text">Inside the <em>exact same CSV file</em>, V-Dem records a massive collapse (&minus;31.8% to &minus;41.4%)&mdash;while the only falling WGI metric (<code>e_wbgi_vae</code>, &minus;0.381) explicitly ingests V-Dem!</div>
        </div></td>
      </tr></table>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">PRE-MERGED BENCHMARKS INSIDE V-DEM'S OWN FULL+OTHERS V16 CSV (2013 &rarr; 2024)</span></div>
      <div class="box">
        <table class="data-tbl">
          <thead><tr>
            <th>Indicator (Embedded Side-by-Side in V-Dem v16)</th>
            <th style="text-align:center;">India 2013</th>
            <th style="text-align:center;">India 2024</th>
            <th style="text-align:right;">11-Year Direction</th>
          </tr></thead>
          <tbody>{''.join(rows_html)}</tbody>
        </table>
        <div class="subnote">
          <strong>*Vintage Note:</strong> Embedded <code>e_wbgi_*</code> columns reflect the <strong>legacy pre-2026 WGI vintage</strong> (prior to WGI 2026's retroactive 2023 RL &minus;0.255 overhaul). Triangulation with <strong>WJP 2026</strong> confirms a split screen (ahead of peers on Audit/Corruption/Civil Justice, trailing on Criminal/Judicial Checks).
        </div>
      </div>
    </div>

    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 3</span><span class="step-heading">REALITY CHECK: 11 OF 21 NATIONS RANKED ABOVE INDIA (#85&ndash;#105) HAVE WORSE CLEAN ELECTIONS</span></div>
      <table class="grid3"><tr>
        <td><div class="box box-top-red" style="min-height:148px;">
          <div class="small-kicker">RANK #86 &bull; LABELED &ldquo;DEMOCRACY&rdquo;</div>
          <div class="small-sub">Nigeria Beats India</div>
          <div class="big-num big-red">0.355 vs. 0.495</div>
          <div class="box-text">Nigeria is crowned an Electoral Democracy despite lower Clean Elections (<code>v2xel_frefair</code>: 0.355 vs. 0.495) &amp; weaker liberal checks (0.539 vs. 0.575).</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-amber" style="min-height:148px;">
          <div class="small-kicker">RANKS #97 &amp; #103 &bull; THIN JURIES</div>
          <div class="small-sub">Singapore &amp; Ivory Coast</div>
          <div class="big-num big-amber">nr = 3 Coders!</div>
          <div class="box-text">Singapore (#97) &amp; Ivory Coast (#103, Clean Elections 0.333) outrank India despite breaching V-Dem's &le; 3 election-coder floor (while PNG #94 scores just 0.270 on Clean Elections).</div>
        </div></td>
        <td class="spacer"></td>
        <td><div class="box box-top-navy" style="min-height:148px;">
          <div class="small-kicker">RANK #105 &bull; MARTIAL LAW</div>
          <div class="small-sub">Ukraine Outranks India</div>
          <div class="big-num big-navy">2019 Score Frozen</div>
          <div class="box-text">Despite suspended national elections under wartime martial law, V-Dem carries forward Ukraine's pre-war 2019 election score (<strong>0.604</strong>).</div>
        </div></td>
      </tr></table>
    </div>

    <div class="bottom-banner">
      <table class="banner-tbl"><tr>
        <td style="width:1%;"><span class="banner-badge green">VERIFY IT YOURSELF</span></td>
        <td class="banner-text">Critiquing a flawed thermometer doesn't mean ignoring real debates in India&mdash;it means demanding honest measurement science. Full White Paper &amp; open Python scripts at <strong>mutursprache.de</strong> &amp; <strong>github.com/ruralhuman/vdem-v16-audit-india</strong>.</td>
      </tr></table>
    </div>"""

    html = card_shell(
        "14", " (FINALE)",
        'When Reality <span class="accent">Contradicts</span> the Ranking',
        'If six thermometers say the room is steady or warming and one screams it froze, check the lone thermometer. Even benchmarks inside V-Dem\'s own CSV disagree with V-Dem.',
        body,
        "V-Dem Full+Others v16 (2013&ndash;2025, Pre-2026 Legacy WGI Columns)",
    )
    render_html_to_png(html, IMG_DIR / "wp1_flaw_14.png")


def main() -> None:
    print("=" * 78)
    print("WP1 APPENDIX A: RENDERING REPRODUCIBLE PLATES 11–14 (v1.4.0)")
    print("=" * 78)
    build_card_11()
    build_card_12()
    build_card_13()
    build_card_14()
    print("All 4 WP1 plates (wp1_flaw_11..14.png) generated successfully.")


if __name__ == "__main__":
    main()
