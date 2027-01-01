#!/usr/bin/env python3
"""
Step 6 (v1.4.0 Expanded Publication Edition):
Builds the complete ~36-page Ten-Year Forensic Companion PDF & HTML:
  - Main Sections 1-10 with all 6 live figures + plain-English chart guides
  - Appendix A: 16-page Public-Explainer Companion (2 pages per pattern, Cards 01-08)
  - Appendix B: Complete Programmatic Verbatim Audit Trail (43 rules / 71 hits)

Outputs:
  - releases/VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf
  - docs/papers/dr-forensic-companion-v1.4.0.html
"""
from __future__ import annotations

import html
import sys
from pathlib import Path
import pandas as pd
import weasyprint
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "dr_forensics"))
from dr_explainer_content import FIGURE_EXPLAINERS, PATTERN_EXPLAINERS

AUDIT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
IMG_DIR = REPO_ROOT / "images" / "dr_forensics"
OUT_HTML = REPO_ROOT / "docs" / "papers" / "dr-forensic-companion-v1.4.0.html"
OUT_PDF = REPO_ROOT / "releases" / "VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf"

inv_df = pd.read_csv(AUDIT_DIR / "dr_inventory_sha256.csv").sort_values("year")
hits_df = pd.read_csv(AUDIT_DIR / "forensic_pattern_hits.csv").sort_values(["year", "pdf_page", "rule_id"])
rhet_df = pd.read_csv(AUDIT_DIR / "rhetoric_alarmism_by_year.csv").sort_values("year")
pop_df = pd.read_csv(AUDIT_DIR / "popoviciu_master_10yr.csv")
india_df = pd.read_csv(AUDIT_DIR / "table_india_dr_2017_2026.csv").fillna("—")

total_pages = int(inv_df["pages"].sum())
total_words = int(inv_df["words"].sum())
total_alpha = int(inv_df["alpha_words"].sum()) if "alpha_words" in inv_df.columns else total_words
total_hits = int(len(hits_df))
unique_rules = int(hits_df["rule_id"].nunique())

r2017 = rhet_df.loc[rhet_df["year"] == 2017].iloc[0]
r2025 = rhet_df.loc[rhet_df["year"] == 2025].iloc[0]
r2026 = rhet_df.loc[rhet_df["year"] == 2026].iloc[0]
eval_mult = round(float(r2025["evaluative_only_per_10k"]) / max(float(r2017["evaluative_only_per_10k"]), 0.01), 2)
head_mult = round(float(r2025["alarmism_per_10k_words"]) / max(float(r2017["alarmism_per_10k_words"]), 0.01), 2)


def esc(v) -> str:
    return html.escape(str(v))


def make_table(headers: list[str], rows: list[list[str]], col_widths: list[str], extra_cls: str = "") -> str:
    cols_html = "".join(f'<col style="width:{w};" />' for w in col_widths)
    th_html = "".join(f"<th>{h}</th>" for h in headers)
    tr_html = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<table class="{extra_cls}"><colgroup>{cols_html}</colgroup><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table>'


def fig_with_explainer(fig_idx: int, caption: str, width: str = "98%") -> str:
    fe = FIGURE_EXPLAINERS[fig_idx - 1]
    fname = fe["file"]
    if not (IMG_DIR / fname).exists():
        return ""
    return (
        f'<figure><img src="../../images/dr_forensics/{fname}" style="width:{width};" />'
        f"<figcaption>{caption}</figcaption></figure>"
        f'<div class="plain-guide">'
        f'<div class="pg-head">Plain-English Guide &middot; Figure {fig_idx}</div>'
        f'<p>{fe["analogy"]}</p>'
        f'<p><b>What it really means &amp; why it matters:</b> {fe["what_it_means"]} {fe["why_it_matters"]}</p>'
        f"</div>"
    )


# Tables
traj_rows = [
    ["<b>DR 2017</b><br/>(v7)", "<i>Democracy at Dusk?</i> — Cautious; 'alarmist reports... not warranted' (p. 14)", "23 advancers vs. 19 backsliders (10-yr); unweighted", "5/10-yr LDI; 68% CIs; no RoW table", "Stage 0: No disclaimer"],
    ["<b>DR 2018</b><br/>(v8)", "<i>Democracy for All?</i> — Introduces population weighting", "52% pop. in democracies; 24 backsliding vs. 24 advancing", "10-yr LDI + unofficial RoW (p. 19 fn. 6)", "Stage 1a: Excludes Project / Steering"],
    ["<b>DR 2019</b><br/>(v9)", "<i>Democracy Facing Global Challenges</i> — 'Not in free fall' (p. 5)", "99 democracies (55%) vs. 80 autocracies; 24 autocratizing", "Adds |ΔLDI| > 0.05 cutoff (10-yr)", "Stage 1a retained; RoW unendorsed"],
    ["<b>DR 2020</b><br/>(v10)", "<i>Autocratization Surges</i> — 'Autocratization alert' (p. 9)", "92 autocracies (54% pop.) vs. 87 dem. (49%/48% clash)", "10-yr LDI (>0.05, 68% CIs); India ED-", "Stage 1a; Hungary 1st EU non-dem."],
    ["<b>DR 2021</b><br/>(v11)", "<i>Autocratization Turns Viral</i> — India downgrade dominates", "87 autocracies (<b>68% pop.</b> after India moved to EA+)", "10-yr LDI + PanDem &amp; V-Party", "Stage 1a; EU 'Case for Democracy'"],
    ["<b>DR 2022</b><br/>(v12)", "<i>Autocratization Changing Nature?</i> — '1989 levels'; 6 coups", "90 autocracies (70% pop.) vs. 89 dem.; 33/32 clash", "10-yr LDI; pitches ISPD (pp. 40–43)", "Stage 1a; authors alone accountable"],
    ["<b>DR 2023</b><br/>(v13)", "<i>Defiance in the Face of Autocratization</i> — '1986 levels'", "89 autocracies (72% pop.) vs. 90 dem.; 42 autocratizing", "10-yr LDI; adds IMF GDP/trade power", "Stage 1b: Drops 'necessarily'"],
    ["<b>DR 2024</b><br/>(v14)", "<i>Winning and Losing at the Ballot</i> — '1985 levels'", "88 autocracies (71% pop.) vs. 91 dem.; 42 autocratizing", "<b>Switches to ERT on EDI</b>; still plots LDI", "<b>1st Co-PI Dissent</b> (4 of 5 PIs, pp. 46–47)"],
    ["<b>DR 2025</b><br/>(v15)", "<i>25 Years of Autocratization – Democracy Trumped?</i>", "91 autocracies (72% pop.) vs. 88 dem.; 45 autocratizing", "ERT on EDI + GDP/territory + Watchlist", "<b>Stage 2: Excludes Institute</b>; Lindberg exits; <b>2nd Co-PI Dissent</b>"],
    ["<b>DR 2026</b><br/>(v16)", "<i>Unraveling The Democratic Era?</i> — '1978 levels'; USA focus", "92 autocracies (74% pop.) vs. 87 dem.; 44 autocratizing", "ERT on EDI + Watchlist; Methodology dropped", "<b>Stage 2</b>; <b>3rd Co-PI Dissent</b> ('inflated language', pp. 42–43)"],
]
t_traj = make_table(["Edition", "Subtitle &amp; Core Framing", "Global Regime Headline", "Metric / Method Shift", "Disclaimer &amp; Institutional Split"], traj_rows, ["10%", "24%", "23%", "21%", "22%"], "compact")

piv = pop_df.pivot(index="Year", columns="Country", values=["DCI_SD", "Decimal_Sep", "PDF_Page"])
pop_rows = []
for yr in sorted(piv.index):
    den_sd = float(piv["DCI_SD"]["Denmark"][yr])
    ind_sd = float(piv["DCI_SD"]["India"][yr])
    den_sep = str(piv["Decimal_Sep"]["Denmark"][yr])
    ind_sep = str(piv["Decimal_Sep"]["India"][yr])
    viol = (den_sd > 0.50) or (ind_sd > 0.50)
    sep_flag = "<b>MIXED IN TABLE!</b>" if den_sep != ind_sep else "Uniform"
    badge = '<span class="bad">YES (&gt; 0.50)</span>' if viol else '<span class="ok">No</span>'
    pop_rows.append([f"<b>DR {yr}</b>", f"p. {int(piv['PDF_Page']['Denmark'][yr])} / {int(piv['PDF_Page']['India'][yr])}", f"{den_sd:.3f}", den_sep, f"{ind_sd:.3f}", ind_sep, sep_flag, badge])
t_pop = make_table(["Edition", "PDF Pages", "Denmark SD", "Den. Sep", "India SD", "Ind. Sep", "Separator QA", "Popoviciu Violation"], pop_rows, ["10%", "11%", "11%", "12%", "10%", "12%", "17%", "17%"], "compact")

by_yr = hits_df.groupby("year").agg(
    Unique_Rules=("rule_id", "nunique"),
    Total_Hits=("rule_id", "count"),
    Cats=("category", lambda s: ", ".join(sorted(set(s))[:3])),
    Pages=("pdf_page", lambda s: ", ".join(str(x) for x in sorted(set(s))[:7])),
).reset_index()
t_hits_yr = make_table(
    ["Edition", "Unique Rules", "Verified Hits", "Primary Defect Categories", "Sample PDF Pages"],
    [[f"<b>DR {int(r['year'])}</b>", str(r["Unique_Rules"]), str(r["Total_Hits"]), esc(r["Cats"]), esc(r["Pages"])] for _, r in by_yr.iterrows()],
    ["11%", "12%", "12%", "43%", "22%"], "compact",
)

ind_rows = []
for _, r in india_df.iterrows():
    sd_str = f'<span class="bad">{float(r["DCI_SD"]):.3f}</span>' if bool(r["Popoviciu_Violation"]) else f'{float(r["DCI_SD"]):.3f}'
    ind_rows.append([
        f"<b>{esc(r['Report'])}</b>", esc(r["Dataset"]),
        f"{float(r['LDI']):.3f}<br/><span class='sub'>#{esc(r['LDI_Rank'])}</span>",
        f"{float(r['EDI']):.3f}<br/><span class='sub'>#{esc(r['EDI_Rank'])}</span>",
        f"{float(r['LCI']):.3f}<br/><span class='sub'>#{esc(r['LCI_Rank'])}</span>",
        f"{float(r['DCI']):.3f}<br/><span class='sub'>#{esc(r['DCI_Rank'])}</span>",
        sd_str, f"<b>{esc(r['RoW'])}</b>", esc(r["Breakdown_Year"]), esc(r["Onset_Year"]),
    ])
t_india = make_table(["Edition (Coded)", "Ver", "LDI (Rank)", "EDI (Rank)", "LCI (Rank)", "DCI (Rank)", "DCI SD", "RoW", "Breakdown", "Onset"], ind_rows, ["13%", "6%", "10%", "10%", "10%", "10%", "8%", "7%", "12%", "14%"], "compact")

synth_rows = [
    ["<b>1. Retroactive Downward Drift</b>", "WP II: 25/25 India years (2000–2024) revised down (mean −0.0453; 2016 trough −0.1244). WP III: 153/179 nations down (p = 4.32e-23); West 50.0% vs. Africa 88.2%.", "India breakdown date marched backward (ED- → 2019 → 2020 → 2018 → 2017); DR 2020 92–87 autocracy majority silently erased before DR 2025 re-announced it.", "Unlogged re-estimation hands readers of consecutive reports mutually contradictory histories."],
    ["<b>2. Subjective vs. Objective Split</b>", "WP I: v16 gives India 4/4 Voter Rolls, 4/4 Opposition Autonomy, 3/4 Elections &amp; High Courts. WP II: 0.0000 shift on factual pillars; 100% drift from subjective pillars.", "DR 2026 Co-PI Fig. 2 (p. 43) proves Clean Elections is flat/rising (+0.0044) among electoral regimes, contradicting DR 2026 p. 12.", "Multiplicative EDI formulas convert subjective media/CSO scores into an autocracy label despite 3/4–4/4 elections/courts."],
    ["<b>3. Bridge Silos &amp; Kish N<sub>eff</sub></b>", "WP I: 7/7 India bridges strictly South Asian; India-Only beta up to 4.29× higher; High Court N<sub>eff</sub> = 2.83 (2.10 β²). WP III: 92.2% linear / 99.4% β² global N<sub>eff</sub> &lt; 5; 32.4% zero cross-region bridges.", "Methodology boxes (DR 2018–2025) assert cross-national comparability via bridges/vignettes without disclosing silos or N<sub>eff</sub>; DR 2026 deleted Methodology entirely.", "Explains absurd cross-national placements (India below Jordan, Lebanon, Somaliland, Libya, Niger, Mali, Syria)."],
    ["<b>4. Confidence–Polarization Gap</b>", "WP II: Confidence rose (0.7848 → 0.8005 / ~0.89 in 2025) as post-2014 SD approached 1975–77 Emergency highs. WP III: India SD (1.1085) = 10.86× Sweden (0.1021).", "Flagship league tables print deterministic integer ranks (#105/#106) and loose 68% CIs while hiding 26-country overlap &amp; raw coder splits (2–2–2–2 on media).", "Masks ideological polarization as settled expert consensus."],
    ["<b>5. Pipeline &amp; QA Breakdown</b>", "WP III: 113,523/113,523 v9–v14 CSV cells violated Popoviciu (SD 0.596–0.666); semicolon v6 CSVs; byte-identical v11/v11.1.", "Confirmed across DR 2019–2024 tables + silent DR 2025 fix; DR 2026 mixed decimal separators, 0.005% 100× error, Table 4→5 copy-paste, DR 2018 truncated Table A3.", "Demonstrates systemic absence of CI/CD bounds assertions and pre-publication fact-checking."],
    ["<b>6. Downstream Credit &amp; SCM Cascade</b>", "WP III Sec. 9: Pure v10→v16 swap flips 18-donor SCM p = 0.158 → #1/19; Fitch SRM imposes −0.9560 notches/100× pop.; V-Dem dispersion predicts Fitch 90% blur (ρ = +0.4608, q &lt; 0.0001).", "Report headlines feed parliamentary briefings, ESG models, and WGI/sovereign-risk narratives while citing activist Substacks/trackers (4 of 5 URLs in DR 2026).", "Proves report- and dataset-layer fragility directly distorts policy &amp; sovereign capital allocation."],
]
t_synth = make_table(["Audit Dimension", "Dataset Audits (White Papers I–III)", "Report-Layer Manifestation (DR 2017–2026)", "Core Analytical Implication"], synth_rows, ["16%", "31%", "30%", "23%"], "compact")

inoc_rows = [
    ["<b>1. 'Minor typos do not invalidate core political findings.'</b>", "This audit separates minor copy-editing from structural quantitative defects: a 6-year mathematical impossibility in 100% of countries (Popoviciu SD &gt; 0.50), two 100× percentage-scaling errors, wholesale Table 4→5 column corruption, dropped countries (Table A3), and five statutory/legal misstatements on India prove systemic absence of pre-release QA gates."],
    ["<b>2. 'Disclaimers already separate the report from the V-Dem Project.'</b>", "Escalating a fine-print disclaimer from zero (DR 2017) to distancing the report from the V-Dem Institute itself (DR 2025–2026) while keeping V-Dem cover branding and URLs does not prevent global media, ministries, and ESG models from citing it as 'V-Dem's official verdict.'"],
    ["<b>3. '68% HPD intervals are standard Bayesian uncertainty bands.'</b>", "Summarizing posterior spread at 68% (~1 SD) is permissible only when never conflated with 95% hypothesis testing. As four of five V-Dem Co-PIs demonstrated (DR 2024–2026), switching to 95% bounds eliminates 32.7%–53.8% of 10-year declines and leaves 175–178 of 179 nations flat year-on-year."],
    ["<b>4. 'Population weighting reflects human impact.'</b>", "Showing population-weighted series alongside equal-weighted series is informative only if single-country cliff sensitivity is disclosed. India alone drives 63.1% of the 2012–2025 population drop (−25.74 pp all vs. −9.51 pp ex-India) through an unofficial RoW cutoff applied to an uncertain EA+ boundary."],
    ["<b>5. 'Consensus across IDEA, Article 19, TI, and WGI confirms V-Dem.'</b>", "Circular validation: DR 2017 (p. 7) and DR 2018 (p. 58) explicitly document that IDEA's GSOD, Article 19's XpA, Transparency International's CPI, Mo Ibrahim, and World Bank WGI directly ingest V-Dem indicators."],
    ["<b>6. 'India's statutory citations are secondary to expert coding.'</b>", "Flagship country boxes interpret the numbers for global audiences. Attributing IPC §124A to a nonexistent 'Constitution of India 2017,' splicing sedition life imprisonment onto defamation, and confusing anti-terror statute UAPA with CAA demonstrate zero independent legal fact-checking."],
]
t_inoc = make_table(["Likely Institutional / Methodological Defense", "Verified Forensic Rebuttal (DR 2017–2026 &amp; WP I–III)"], inoc_rows, ["32%", "68%"], "compact")

inv_rows = [
    [f"<b>DR {int(r['year'])}</b>", esc(r["filename"]), str(int(r["pages"])), f"{int(r['words']):,}", f"{float(r['size_mb']):.2f}", f"<code>{esc(r['sha256'][:16])}…{esc(r['sha256'][-8:])}</code>"]
    for _, r in inv_df.iterrows()
]
t_inv = make_table(["Edition", "Archived Filename (vdem-archive/democracy-reports/)", "Pages", "Tokens", "MB", "SHA-256 (Truncated)"], inv_rows, ["9%", "44%", "7%", "10%", "7%", "23%"], "compact")

# Appendix A: 2-Page-Per-Pattern Public-Explainer Companion (Cards 01-08)
app_a_parts = [
    '<div class="page-break"></div>',
    '<div class="kicker">Appendix A &middot; Public-Explainer Companion (Non-Expert Visual Walkthrough)</div>',
    '<h2>Appendix A: Eight Publication-Layer Patterns Explained Simply (Cards 01–08)</h2>',
    '<p>Matching the public-explainer architecture of White Papers I–III, each of the eight forensic patterns below pairs a plain-English explanation and everyday metaphor on the left page with its dedicated 300-DPI infographic plate (Figures A.1–A.8) on the immediately following page.</p>',
    '<div class="box"><div class="box-title">How to Use This Public-Explainer Appendix</div>Every metaphor translates a technical measurement, mathematical, legal, or editorial defect into an everyday situation so journalists, students, and citizens can verify what each chart means and why it matters—without needing prior training in Bayesian statistics or comparative political methodology.</div>',
    make_table(
        ["Card", "Forensic Pattern", "Everyday Analogy", "Location"],
        [
            [f"<b>Card {pe['num']}</b>", esc(pe["name"]), esc(pe["metaphor_title"]), f"Figure A.{i} (2-page guide)"]
            for i, pe in enumerate(PATTERN_EXPLAINERS, start=1)
        ],
        ["10%", "31%", "35%", "24%"], "compact"
    ),
]
for idx, pe in enumerate(PATTERN_EXPLAINERS, start=1):
    facts_li = "".join(f"<li>{f}</li>" for f in pe["facts"])
    app_a_parts.append(f"""
    <div class="page-break"></div>
    <div class="kicker">Appendix A &middot; Pattern {pe['num']} of 08 &middot; Plain-English Walkthrough</div>
    <h2>Pattern #{idx}: {pe['name']}</h2>
    <div class="box crimson">
      <div class="box-title">Everyday Analogy &mdash; {pe['metaphor_title']}</div>
      {pe['metaphor']}
    </div>
    <h3>What It Really Means</h3>
    <p>{pe['what_it_means']}</p>
    <h3>The Three Verified Numbers That Prove It</h3>
    <ul>{facts_li}</ul>
    <h3>Why It Matters</h3>
    <p>{pe['why_it_matters']}</p>

    <div class="page-break"></div>
    <figure class="card-figure">
      <img src="../../images/dr_forensics/{pe['card']}" style="width:99%;" />
      <figcaption><b>Figure A.{idx} (Card {pe['num']}/08, Release v1.4.0):</b> {pe['name']} &mdash; Plain-English visual synthesis pairing verified 10-year report forensics with underlying dataset audits.</figcaption>
    </figure>
    """)
app_a_html = "\n".join(app_a_parts)

# Appendix B: Full programmatic forensic hit ledger
app_b_rows = [
    [f"<b>DR {int(r['year'])}</b><br/>p. {int(r['pdf_page'])}", f"<code>{esc(r['rule_id'])}</code><br/><span class='sub'>{esc(r['category'])}</span>", f"<code>{esc(r['match'])}</code>", esc(r["context_snippet"])]
    for _, r in hits_df.iterrows()
]
t_app_b = make_table(["Edition / Page", "Rule ID &amp; Category", "Matched Text", "Verbatim PDF Context Excerpt"], app_b_rows, ["11%", "26%", "19%", "44%"], "appendix-table")

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Ten-Year Forensic Companion: V-Dem Annual Democracy Reports (2017–2026)</title>
<style>
  @page {
    size: A4;
    margin: 18mm 15mm 18mm 15mm;
    @top-left {
      content: "Ajay Kumar (2027) · Ten-Year Forensic Companion: V-Dem Democracy Reports (2017–2026)";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.3pt; color: #555; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 3pt;
    }
    @top-right {
      content: "mutursprache (ISSN 3056-6541) | CC BY-SA 4.0";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.3pt; color: #555; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 3pt;
    }
    @bottom-left {
      content: "mutursprache.de (ISSN 3056-6541) · Open-Science Forensic Companion (DR 2017–2026, Release v1.4.0)";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.3pt; color: #555; border-top: 0.5pt solid #cbd5e1; padding-top: 3pt;
    }
    @bottom-right {
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.3pt; font-weight: 600; color: #1b365d; border-top: 0.5pt solid #cbd5e1; padding-top: 3pt;
    }
  }
  @page :first {
    @top-left { content: none; border: none; }
    @top-right { content: none; border: none; }
  }
  body { font-family: Georgia, "Times New Roman", serif; font-size: 9.5pt; line-height: 1.46; color: #1a202c; margin: 0; }
  .kicker { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 7.8pt; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #9e1b32; margin-bottom: 6pt; }
  h1.title { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 18pt; line-height: 1.2; color: #1b365d; margin: 0 0 6pt 0; }
  .subtitle { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 9.5pt; line-height: 1.38; color: #334155; margin: 0 0 10pt 0; }
  .byline { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 8.8pt; font-weight: 600; color: #1b365d; border-bottom: 2pt solid #1b365d; padding-bottom: 6pt; margin-bottom: 10pt; }
  h2 { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 12pt; color: #1b365d; border-bottom: 1.2pt solid #1b365d; padding-bottom: 3pt; margin-top: 15pt; margin-bottom: 7pt; page-break-after: avoid; }
  h3 { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 10pt; color: #9e1b32; margin-top: 10pt; margin-bottom: 4pt; page-break-after: avoid; }
  p { margin: 0 0 7pt 0; text-align: justify; }
  ul, ol { margin: 4pt 0 9pt 0; padding-left: 16pt; }
  li { margin-bottom: 3.5pt; text-align: justify; }
  .box { background: #f8fafc; border: 0.7pt solid #cbd5e1; border-left: 3.5pt solid #1b365d; padding: 7pt 10pt; margin: 8pt 0 10pt 0; font-size: 8.4pt; line-height: 1.4; page-break-inside: avoid; }
  .box.crimson { border-left-color: #9e1b32; background: #fff8f8; }
  .box-title { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 8pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: #1b365d; margin-bottom: 3pt; }
  .box.crimson .box-title { color: #9e1b32; }
  .plain-guide { background: #f0fdfa; border: 0.6pt solid #99f6e4; border-left: 3.5pt solid #1f6f78; padding: 6.5pt 9.5pt; margin: -4pt 0 12pt 0; font-size: 8.2pt; line-height: 1.38; page-break-inside: avoid; }
  .plain-guide .pg-head { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 7.6pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #1f6f78; margin-bottom: 3pt; }
  .plain-guide p { margin: 0 0 4pt 0; }
  .plain-guide p:last-child { margin-bottom: 0; }
  .abstract { background: #f4f7fb; border-left: 3.5pt solid #1b365d; padding: 9pt 11pt; margin: 10pt 0 12pt 0; font-size: 9pt; line-height: 1.44; }
  table { width: 100%; table-layout: fixed; border-collapse: collapse; margin: 8pt 0 12pt 0; font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 7.5pt; line-height: 1.3; }
  table.meta-table { font-size: 8pt; margin-top: 4pt; }
  table.meta-table td:first-child { font-weight: 700; color: #1b365d; background: #f1f5f9; }
  table.compact { font-size: 7.2pt; }
  table.appendix-table { font-size: 6.9pt; }
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; }
  th { background: #1b365d; color: #ffffff; font-weight: 600; text-align: left; padding: 4.5pt 4pt; border: 0.4pt solid #1b365d; word-wrap: break-word; }
  td { padding: 4pt 4pt; border-bottom: 0.5pt solid #cbd5e1; vertical-align: top; word-wrap: break-word; overflow-wrap: anywhere; }
  tbody tr:nth-child(even) td { background: #f8fafc; }
  code { font-family: "SF Mono", Menlo, Monaco, Consolas, monospace; font-size: 0.9em; background: #eef2f7; padding: 0.5pt 2pt; border-radius: 2pt; overflow-wrap: anywhere; }
  .sub { color: #52606d; font-size: 0.9em; }
  .bad { color: #9e1b32; font-weight: 700; }
  .ok { color: #1f6f78; font-weight: 700; }
  figure { margin: 10pt auto 11pt auto; text-align: center; page-break-inside: avoid; }
  figure img { max-width: 100%; height: auto; border: 0.5pt solid #cbd5e1; padding: 2pt; background: #fff; }
  figure.card-figure { margin-top: 2pt; }
  figure.card-figure img { max-height: 230mm; width: auto; border: 0.7pt solid #cbd5e1; }
  figcaption { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 8pt; color: #334155; margin-top: 4pt; text-align: left; line-height: 1.35; }
  pre.codeblock { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 7.4pt; line-height: 1.35; background: #f1f5f9; border: 0.6pt solid #cbd5e1; border-left: 3pt solid #1b365d; padding: 7pt 9pt; white-space: pre-wrap; overflow-wrap: anywhere; page-break-inside: avoid; }
  .page-break { page-break-before: always; }
  .refs { font-size: 8.3pt; line-height: 1.38; }
  .refs li { margin-bottom: 4.5pt; }
</style>
</head>
<body>

<div class="kicker">Comparative Political Methodology &middot; Open-Science Audit Trilogy Companion Paper &middot; Release v1.4.0</div>
<h1 class="title">From Academic Bulletin to Advocacy Flagship: A Ten-Year Forensic Audit of V-Dem Annual Democracy Reports (2017–2026)</h1>
<div class="subtitle">Publication-Layer Verification, Mathematical Bounds Failures (Popoviciu &amp; 100&times; Scaling Bugs), Indian Statutory Misattributions, Six Comparative Double Standards, Co-PI Dissent Replication, Plain-English Visual Explainers (Appendix A), and Verbatim Audit Trail (Appendix B)</div>
<div class="byline">By Ajay Kumar &middot; Independent Researcher, M&uuml;nster, Germany &middot; mutursprache.de (ISSN 3056-6541) &middot; CC BY-SA 4.0</div>

<table class="meta-table">
  <colgroup><col style="width:24%;" /><col style="width:76%;" /></colgroup>
  <tbody>
    <tr><td>Author</td><td>Ajay Kumar (Independent Researcher, M&uuml;nster, Germany &mdash; <i>mutursprache</i>, ISSN 3056-6541)</td></tr>
    <tr><td>Series &amp; Release</td><td>Ten-Year Forensic Companion to the V-Dem Open-Science Audit Trilogy (White Papers I–III, Release v1.4.0, January 1, 2027)</td></tr>
    <tr><td>Audited Corpus</td><td>All 10 official V-Dem Annual Democracy Reports (DR 2017–DR 2026; datasets v7–v16; <b>__TOTAL_PAGES__ pages</b>, <b>__TOTAL_WORDS__ PDF tokens (__TOTAL_ALPHA__ alphabetic words)</b>, 100% SHA-256 hashed in <code>vdem-archive/democracy-reports/</code>)</td></tr>
    <tr><td>Visual &amp; Explainer Suite</td><td>6 publication-grade 300-DPI figures with inline plain-English guides + 8 programmatic Appendix A infographic cards (also available as a standalone Plain-English Figure &amp; Visual Explainer PDF)</td></tr>
    <tr><td>Replication Repo</td><td><code>https://github.com/ruralhuman/vdem-v16-audit-india</code> (pipeline under <code>scripts/dr_forensics/</code>; outputs under <code>outputs/dr_forensics/</code>; figures/cards under <code>images/dr_forensics/</code>)</td></tr>
    <tr><td>Open License</td><td>Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0), matching the V-Dem Institute dataset license</td></tr>
  </tbody>
</table>

<div class="box">
  <div class="box-title">Methodological Transparency &amp; AI Assistance Disclaimer</div>
  This companion white paper&mdash;including automated SHA-256 corpus indexing across all ten V-Dem Annual Democracy Reports (__TOTAL_PAGES__ pages), __UNIQUE_RULES__-rule programmatic QA pattern verification, comma/period-normalized Popoviciu table extraction, dual headline/evaluative-only rhetoric mining, cross-study synthesis with White Papers I–III, 300-DPI figure and infographic-card generation, and plain-English explainer drafting&mdash;was directed, executed locally on macOS against official archived V-Dem PDFs and CSVs, and verified by Ajay Kumar using Google Gemini. Every figure, card, page citation, and verbatim excerpt in Appendix B is directly reproducible via <code>scripts/dr_forensics/</code>.
</div>

<div class="box">
  <div class="box-title">License Compliance &amp; Open-Science Attribution Notice (CC BY-SA 4.0)</div>
  The Varieties of Democracy (V-Dem) datasets and Annual Democracy Reports are published by the V-Dem Institute, University of Gothenburg, under CC BY-SA 4.0. In full compliance with ShareAlike requirements, this audit, its derived CSV tables, figures, infographic cards, and Python scripts are released under CC BY-SA 4.0. Attribute both the V-Dem Institute (Coppedge et al., 2017–2026) and Ajay Kumar (2026–2027).
</div>

<div class="page-break"></div>

<div class="abstract">
  <strong>Abstract.</strong> While journalists, ministries, ESG raters, and credit analysts rarely inspect 400 MB datasets or 500-page codebooks, V-Dem's ten flagship Annual Democracy Reports (DR 2017–DR 2026; __TOTAL_PAGES__ pages, __TOTAL_WORDS__ PDF tokens / __TOTAL_ALPHA__ alphabetic words) serve as the primary transmission belt translating latent Bayesian scores into global governance narratives. Extending White Papers I–III, this Ten-Year Forensic Companion executes an exhaustive publication-layer audit of all ten PDFs directly against their archived datasets. Programmatic scanning verifies <b>__TOTAL_HITS__ defect instances across __UNIQUE_RULES__ distinct rules</b>, including <b>15 publication-layer failures newly cataloged beyond White Paper III v1.3.6</b>: a six-year Popoviciu standard-deviation violation (&sigma; &isin; [0.58, 0.74] &gt; 0.50 on [0,1] indices across DR 2019–DR 2024, silently fixed in DR 2025 with zero errata); mixed European comma (<code>0,037</code>, p. 48) and period (<code>0.119</code>, p. 49) decimal separators inside the same DR 2026 Table A2; two 100&times; scaling errors (DR 2021 p. 16 fn. 32 and DR 2026 pp. 19 &amp; 28); wholesale Table 4&rarr;5 column copy-paste corruption in DR 2026; a truncated appendix table in DR 2018 Table A3 dropping ranks 176–178 (Syria, Eritrea, North Korea); Thailand's Freedom House URL cited for Lesotho across two consecutive editions (DR 2025–2026); and five statutory/evidentiary errors in India spotlights. Simultaneously, headline alarmist lexicon density surged <b>__HEAD_MULT__&times;</b> (and header-stripped evaluative-only language excluding <i>autocratiz*</i>/<i>backslid*</i> surged <b>__EVAL_MULT__&times;</b>), triggering three consecutive years of formal public dissent by four of V-Dem's five Principal Investigators (DR 2024–DR 2026) and the 2025 institutional separation of Founding Director Staffan I. Lindberg from the V-Dem Institute. Appendix A pairs eight everyday analogies with full-page 300-DPI visual cards for general readers; Appendix B archives all __TOTAL_HITS__ machine-verified verbatim hits.
</div>

<h2>1. Introduction: Auditing the Publication Layer Beyond Dataset Internals</h2>
<p>Our Open-Science V-Dem Audit Trilogy established three concentric empirical findings: White Paper I audited V-Dem v16's single-release internals through India (documenting 14 methodological flaws, South Asian bridge isolation, Kish <i>N</i><sub>eff</sub> = 2.83, and a natural placebo proving absolute-count population penalties); White Paper II audited 36 multi-version CSVs (23.9 GB, v5–v16) to prove 25-of-25 unidirectional retroactive downward drift for India; and White Paper III scaled the audit globally across all 179 contemporary polities and linked upstream coder dispersion to sovereign bond-rating uncertainty.</p>
<p>This companion paper focuses with forensic granularity on the <b>publication layer itself</b>: the ten flagship PDFs released annually between 2017 and 2026. Every public debate, parliamentary citation, and sovereign-risk narrative originates here. Auditing the text, tables, footnotes, diagrams, URLs, and disclaimers of all __TOTAL_PAGES__ pages demonstrates that editorial quality control decayed in lockstep with rhetorical escalation—providing both plain-English visual explanations (inline guides + Appendix A) and a machine-verifiable verbatim record (Appendix B) requiring zero partisan interpretation.</p>

<h2>2. Ten-Year Institutional Trajectory, Goalpost Shifting, &amp; The Co-PI Revolt</h2>
<p>Across ten editions, the Democracy Report underwent a complete institutional inversion. DR 2017 explicitly warned that <em>"alarmist reports about a global demise of democracy are not warranted"</em> and that it was <em>"premature to toll the death-knell of democracy"</em> (p. 14). Beginning in DR 2018, the editorial team introduced population weighting (magnifying single-country shifts in India and the United States) and an unofficial crisp regime typology—Regimes of the World (RoW)—explicitly footnoted as <em>"not officially endorsed by the V-Dem Steering Committee"</em> (DR 2018, p. 19 fn. 6). In DR 2019, authors added a 10-year |&Delta;LDI| &gt; 0.05 cutoff; in DR 2024, they abandoned 10-year LDI change rules in favor of Episodes of Regime Transformation (ERT) on EDI (&gt;0.01/yr, &gt;0.10 cumulative) while continuing to plot LDI on headline charts—producing visible contradictions where labeled autocratizers display overlapping LDI uncertainty intervals.</p>
<p>Front-matter governance disclaimers tracked this drift across four stages: zero disclaimer in DR 2017 (Stage 0); <em>"do not necessarily reflect an official position of the V-Dem Project or the V-Dem Steering Committee"</em> in DR 2018–2022 (Stage 1a); dropping <em>"necessarily"</em> in DR 2023–2024 (Stage 1b); and an all-caps Stage 2 disclaimer in DR 2025–2026 removing <em>"signature publication"</em> and distancing the report from <b>the V-Dem Institute itself</b>, coinciding with Founding Director Staffan I. Lindberg stepping down as Institute Director (DR 2025, p. 5). In parallel, four of V-Dem's five Principal Investigators (Michael Coppedge, John Gerring, Carl Henrik Knutsen, and Jan Teorell) published three consecutive formal dissenting commentaries (DR 2024 pp. 46–47; DR 2025 pp. 50–51; DR 2026 pp. 42–43) criticizing population weighting, crisp RoW face-validity failures, loose 68% CIs, and <em>"inflated language."</em></p>

__TABLE_TRAJ__

__FIG_1__

<div class="box crimson">
  <div class="box-title">Key Finding: Robustness Against the "Technical Term" Objection</div>
  Even after stripping running headers/footers and excluding both <code>autocratiz*</code> and <code>backslid*</code> stems entirely, pure evaluative crisis language surged <b>__EVAL_MULT__&times;</b> between DR 2017 (__EVAL_2017__/10k) and DR 2025 (__EVAL_2025__/10k; DR 2026: __EVAL_2026__/10k)—confirming that the rhetorical pivot reflects editorial framing rather than neutral technical terminology.
</div>

<h2>3. Mathematical Bounds Violations &amp; Numerical Scaling Failures</h2>
<p><b>Six-Year Popoviciu Inequality Violation (DR 2019–DR 2024):</b> By Popoviciu's inequality (1935), any random variable bounded on [0, 1] has maximum variance 0.25 and therefore a strict theoretical standard-deviation ceiling of &sigma; &le; 0.500. Yet across six consecutive editions—DR 2019 through DR 2024—V-Dem's archived CSVs and printed Appendix tables reported mathematically impossible Deliberative Component Index standard deviations (<code>v2xdl_delib_sd</code>) between 0.596 and 0.666 for 100% of countries (corrupting 113,523/113,523 historical CSV cells). In DR 2019 alone, impossible SDs (0.58–0.74) corrupted <b>six separate appendix tables</b> (Tables A1–A6, pp. 54–75). In DR 2025, the column dropped 5.5&times;&ndash;19&times; overnight to plausible values (Denmark 0.034, India 0.114) with <b>zero published errata</b> (confirmed unchanged in the live DR 2026 PDF as of January 2027).</p>
<p><b>Mixed Decimal Separators Inside One Table (DR 2026 Table A2):</b> Programmatic coordinate extraction reveals a newly verified typesetting failure inside DR 2026's master Appendix Table A2: page 48 (left half, e.g., Denmark <code>0,037</code>) prints European comma decimals, whereas page 49 (right half of the exact same table, e.g., India <code>0.119</code>) switches to period decimals (Table 3.1)—confirming manual, unautomated table assembly.</p>

__TABLE_POP__

__FIG_2__

<p><b>Two 100&times; Percentage-Scaling Errors &amp; Broken Threshold Bands:</b></p>
<ul>
  <li><b>DR 2026 (pp. 19 &amp; 28):</b> Twice states that 40 million people in stand-alone democratizers represent <em>"only 0.005% of the world population"</em>—forgetting to multiply 40M / 8B = 0.005 by 100 to obtain <b>0.5%</b>.</li>
  <li><b>DR 2021 (p. 16, fn. 32):</b> Claims only one country has an LDI shift <em>"more than 0.01% greater"</em> without freedom-of-movement indicators (Timor-Leste: 0.4636 vs. 0.4746) and cites <em>"0.005%"</em> for eleven others. The actual shift is 0.011 on the [0, 1] scale (1.1 percentage points, or +2.37% relative)—likewise off by 100&times;.</li>
  <li><b>DR 2019 (p. 24, Table 1.2 Note):</b> Defines 0.5–0.8 as "fragile improvement" and &gt;0.75 as <code>"strenght"</code> [sic] (creating an overlapping 0.75–0.80 band), labels <i>both</i> extremes of Polarization as <code>"strenght"</code>, and defines State Fragility as &gt;85%, 75%–85%, and &lt;70% (leaving 70%–75% undefined).</li>
</ul>

<h2>4. Corrupted Tables, Truncated Countries, &amp; Collapsing Editorial QA</h2>
<p>Automated scanning across all __TOTAL_PAGES__ indexed pages verifies <b>__TOTAL_HITS__ hits across __UNIQUE_RULES__ distinct rules</b> (Table 4.1 &amp; Figure 4; full verbatim ledger in Appendix B). Beyond routine typos, these defects corrupt published empirical tables, bibliographies, and indicator definitions:</p>
<ul>
  <li><b>Wholesale Table 4&rarr;5 Copy-Paste Corruption (DR 2026, pp. 23–24):</b> Every single date in Table 5's <i>"Start of Reversal"</i> column (<code>2009, 2009, 2008, 2023, 2019, 2020, 2019, 2022, 2023, 2023</code>) was verbatim copy-pasted from Table 4's <i>"Episode Start"</i> column for unrelated countries—falsely dating Burkina Faso's reversal to 2009 (actually 2017, Fig. 14), Myanmar's Feb 2021 coup to 2022 (Fig. 14 says 2020), and Libya's reversal to 2023 (actually 2013).</li>
  <li><b>Truncated Appendix Table Dropping Three Countries (DR 2018 Table A3, p. 81):</b> Ranks 176–178 (<b>Syria, Eritrea, North Korea</b>) were silently truncated from the printed Liberal Component Index table, which terminates abruptly at Rank 175 (Uzbekistan).</li>
  <li><b>Misplaced Rows &amp; Tie-Break Collisions:</b> Zanzibar (Rank 138) prints as Row 1 above Rank 91 (Kosovo) in DR 2019 Table A2 (p. 59); Algeria (Rank 131) prints as Row 1 above Rank 91 (BiH) in DR 2026 Table A2 (p. 49); and India's identical 0.557 EDI score ranks #87 in DR 2019 Table A1 vs. #88 in Table A2.</li>
  <li><b>Stale Copy-Pasted Captions &amp; Misdefined Legends:</b> DR 2023 Figure 1 (p. 42) pastes DR 2022's exact counts (15 democratizers / 33 autocratizers) over DR 2023's actual 14 / 42 counts; DR 2022 Figure 1 Note (p. 37, USA Spotlight) defines <i>"Government Dissemination of False Information Domestic"</i> as political parties using hate speech (copy-pasted from Fig. 22 p. 34); DR 2019 Figures A4.1/A5.1/A6.1 retain stale <code>"TO 2017"</code> headers over 2018 data; DR 2024 Figure 20 ("Improving Indicators", p. 35) says <code>"declining"</code> in its caption; and eight consecutive editions (DR 2018–2025) claim 71 LDI indicators above a diagram summing to 69.</li>
  <li><b>Wrong-Country URL &amp; Activist Sourcing Drift:</b> Both DR 2025 (p. 34 fn. 29) and DR 2026 (p. 31 fn. 31) cite <code>freedomhouse.org/country/thailand/freedom-world/2024</code> (<b>Thailand</b>) to substantiate <b>Lesotho's</b> 2022 elections. Meanwhile, DR 2021 cites Wikipedia (p. 26 fn. 1), and DR 2026 deletes the Methodology section entirely while 4 of its 5 external URLs point to activist blogs/trackers (<code>bylinetimes.com</code>, <code>steadystate1.substack.com</code>, <code>courtwatch.news</code>, <code>trumpactiontracker.info</code>).</li>
  <li><b>Internal Numeric &amp; Copy-Editing Slips:</b> DR 2018 lists 8 democratic breakdowns on p. 20 vs. 7 on p. 28; DR 2020 prints 49% vs. 48% democracies (pp. 7/13 vs. p. 9) and two different Table 3s (pp. 26, 29); DR 2022 prints 33 vs. 32 autocratizers (pp. 18–19) and locates <code>"ETH Z&uuml;rich, Germany"</code> (p. 43); DR 2023 prints 32 vs. 33 liberal democracies and 3,700 vs. 4,000 experts; DR 2026 prints <code>"over 32 million data points"</code> (p. 2) vs. <code>"31,000,000"</code> (p. 40); and persistent typesetting errors span every edition (<code>Deliberate Component index</code> across DR 2017–2020, <code>PARTICIPATORY COMPONENT INDEX (DCI)</code>, <code>INDIVIDUAL LIBERT INDEX</code>, <code>above/below)</code> placeholder, <code>Menin Moreno</code>, <code>President Khan</code>/<code>Kahn</code>, <code>Imran Kahan wassen-tenced</code>, <code>6w8 percent</code>, <code>DEMOCRATIZERS APEARING</code>, <code>BELITTERING THE RULE OF LAW</code>, and <code>Reporters without Boarders</code>).</li>
</ul>

__TABLE_HITS_YR__

__FIG_4__

<h2>5. Indian Statutory Errors, Shifting Dates, &amp; Six Comparative Double Standards</h2>
<p>India—accounting for ~18% of humanity and 63.1% of V-Dem's 2012–2025 population-weighted democratic decline—receives heavier narrative scrutiny than almost any other country (328 India/Indian mentions; 322 exact 'India' excerpts across DR 2017–2026). Forensic legal checking of India spotlights uncovers <b>five verifiable statutory and evidentiary errors</b>:</p>
<ol>
  <li><b>Nonexistent Constitutional Citation (DR 2018, pp. 33 &amp; 70):</b> Attributes sedition to <code>"The Constitution of India 2017, &sect; 124A"</code>. Section 124A was a statutory provision of the colonial-era <b>Indian Penal Code (1860)</b>, never part of the Constitution of India (and no "Constitution of India 2017" exists).</li>
  <li><b>Pre-Inauguration Sources &amp; Misdated Bibliography (DR 2018, pp. 33 &amp; 70):</b> To substantiate rising electoral violence after Narendra Modi took office in May 2014, the India Spotlight cites only two pre-inauguration articles—Scharff (<i>Foreign Policy</i>, Mar 21, 2013) and <i>The New York Times</i> (Apr 24, 2014), the latter misdated <code>"The New York Times. 2017."</code> in the bibliography on p. 70.</li>
  <li><b>Unsubstantiated "Ethnic Cleansing" Allegation (DR 2019, p. 37):</b> Asserts without event citation, coder count, or statistical threshold that <em>"some coders report such attempts [using social media to mobilize ethnic cleansing] for additional countries such as India, Myanmar and Saudi Arabia."</em></li>
  <li><b>Conflating Criminal Defamation With Sedition (DR 2021, p. 20):</b> Immediately after citing the Supreme Court's 2016 ruling upholding criminal defamation (IPC &sect;&sect;499–500, max sentence 2 years), claims penalties extend to <b>"life imprisonment"</b> for <em>"words, spoken or written... disaffection"</em>—silently splicing IPC &sect;124A sedition onto defamation.</li>
  <li><b>Conflating Anti-Terror Statute UAPA With CAA on Secularism (DR 2024, p. 25):</b> Claims <em>"The BJP government undermined the constitution's commitment to secularism by amending the Unlawful Activities (Prevention) Act (UAPA) in 2019."</em> UAPA (1967, amended 2019) is an anti-terrorism statute containing zero religious criteria; the authors garbled their own DR 2021 box (pp. 20–21), where secularism was discussed under the Citizenship Amendment Act (CAA).</li>
</ol>

__TABLE_INDIA__

__FIG_3__

<h3>Six Documented Comparative Double Standards</h3>
<ul>
  <li><b>1. Asymmetric "Uncertainty Cushion":</b> When Austria, Canada, or Portugal cross an uncertain RoW boundary (<code>ED+</code>), V-Dem appends protective caveats (DR 2022 p. 15: <em>"interpreted with caution"</em>; DR 2023 p. 14 fn. 9: <em>"viewed with extra caution"</em>). When India crossed into the symmetric grey zone (<code>EA+</code>) in DR 2021 (Table 3, p. 31), all caveats were stripped from headlines (<em>"Democracy Broken Down: India"</em>).</li>
  <li><b>2. Backward-Marching Dates With Static Partisan Attribution:</b> Unlogged dataset re-estimation pushed India's breakdown date backward across editions (<code>ED- &rarr; 2019 &rarr; 2020* &rarr; 2018 &rarr; 2017</code>) and pushed ERT episode onset back to <b>2008/2009</b> (5–6 years before Modi took office in May 2014)—yet DR 2024–2026 prose continues attributing the episode exclusively to BJP/Modi without explaining why V-Dem's own dataset codes 2008–2013 (UPA era) as the onset.</li>
  <li><b>3. Absurd Cross-National Equivalences:</b> In DR 2026 Table A2 (pp. 48–49), India (LDI 0.26, #105) ranks below absolute/semi-constitutional monarchy Jordan (0.27, #102), state-collapse Lebanon (0.27, #103), unrecognized Somaliland (0.30, #97), self-coup Tunisia (0.26, #104), Nigeria (0.31, #96), and Tanzania (0.30, #98). On DCI, India (0.57, #100) ranks below civil-war Libya (0.84, #35), military-junta Niger (0.77, #73) and Mali (0.70, #79), Somalia (0.63, #86), and Syria (0.59, #97).</li>
  <li><b>4. Asymmetric Electoral Resilience (India 2024 vs. USA &amp; Chad):</b> After Jan 6, 2021, DR 2022 (p. 37) stressed <em>"January 6th did not affect the U.S. LDI score."</em> After India's 2024 election (~642M ballots; BJP losing 63 seats and its majority), DR 2025 denied India a positive marker in Table 10 (p. 42)—while marking military-coup Chad as <b>"Positive"</b>—and DR 2026 downgraded India again to #105 alongside a Kremlin SCO Summit photo of Modi with Xi and Putin (p. 9).</li>
  <li><b>5. Selective Framing of Foreign NGO Funding &amp; Gender Quotas:</b> India's FCRA regulation is cited as autocratic repression (DR 2018 p. 33; DR 2021 p. 21) while ignoring FARA/Western rules—even as DR 2025 (p. 47) and DR 2026 (p. 38) lament USAID cuts starving foreign-funded CSOs. Similarly, DR 2024 (Box 9, p. 43) pairs India's 2023 women's reservation amendment with <code>"paper tiger"</code> skepticism, whereas DR 2018 (p. 42) hailed electoral autocracy Rwanda's quota as <code>"progressive gender policies."</code></li>
  <li><b>6. Geopolitical Weaponization &amp; Circular Validation:</b> DR 2022 (p. 38) uses India's subjective RoW downgrade to assert <em>"the statistical odds of a militarized dispute with Pakistan are 3 times higher than 10 years ago,"</em> while DR 2024 (Box 6, p. 29) brands BRICS+ a <code>"Club of Autocracies."</code> Meanwhile, DR 2022 (p. 41) cites "consensus" across IDEA, Article 19, and World Bank WGI even though DR 2017 (p. 7) and DR 2018 (p. 58) explicitly note those indices <b>directly ingest V-Dem</b>.</li>
</ul>

__FIG_5__

<h2>6. Cross-Study Synthesis: From Report Framing to Sovereign Credit Blur</h2>
<p>Linking all ten reports directly to White Papers I–III and our companion WGI 2026 / Fitch Sovereign Rating Model (SRM) cross-audit demonstrates that publication-layer narratives and dataset-layer vulnerabilities operate as one reinforcing system (Table 6.1). As Figure 6 illustrates across <i>n</i> = 171 sovereigns (from <code>outputs/cross_study/test3_coder_to_credit_noise.csv</code>), upstream V-Dem coder dispersion—posterior EDI SD, raw 4-indicator inter-coder SD, IRT weight inequality (Max/Min <code>*_beta</code>), and Kish effective sample collapse—significantly predicts wider empirical 90% Fitch sovereign credit-rating uncertainty even after controlling for GDP per capita, population, and world region (FDR-corrected).</p>

__TABLE_SYNTH__

__FIG_6__

<h2>7. Preemptive Counterargument Inoculation Matrix</h2>
<p>Table 7.1 resolves the six strongest institutional and methodological defenses likely to be raised in response to this ten-year publication audit.</p>

__TABLE_INOC__

<h2>8. Six Constructive Editorial &amp; Pipeline Safeguards</h2>
<ol>
  <li><b>Enforce Automated Pre-Release CI/CD Sanity Gates:</b> Reject any CSV or report table violating mathematical bounds (Popoviciu &sigma; &le; 0.500), decimal-separator uniformity, percentage scaling checks, cross-table column-duplication checks, or diagram-vs.-text indicator counts.</li>
  <li><b>Institutionalize Formal Public Errata &amp; Version-Diff Changelogs:</b> Publish machine-readable changelogs whenever historical milestones (such as DR 2020's autocracy majority or India's breakdown date) flip retroactively or upstream CSV bugs (such as v9–v14 <code>v2xdl_delib_sd</code>) are corrected.</li>
  <li><b>Standardize Headline Reporting on 95% Credible Intervals &amp; Dual Weighting:</b> Replace loose 68% HPD significance claims with exact 95% difference tests / 95% credible intervals, and display equal-weighted alongside population-weighted trends with single-mega-state sensitivity disclosures.</li>
  <li><b>Disclose Kish <i>N</i><sub>eff</sub>, Cross-Regional Bridge Shares, &amp; Inter-Coder SD:</b> Print effective coder counts alongside nominal <code>*_nr</code> and suppress deterministic integer rankings where panels fall below <i>N</i><sub>eff</sub> &le; 3 or sit inside wide multi-country tie bands.</li>
  <li><b>Restore the Methodology Section &amp; Independent Legal Fact-Checking:</b> Reinstate full methodological disclosure (deleted in DR 2026), replace activist blog/tracker URLs with peer-reviewed or primary legal sources, and mandate country-law verification prior to publication.</li>
  <li><b>Align Branding With Governance Disclaimers:</b> If the Annual Democracy Report no longer represents the official position of the V-Dem Project, Steering Committee, or V-Dem Institute, publish it under distinct institutional branding separate from core dataset stewardship.</li>
</ol>

<h2>9. Open-Science Replication Protocol &amp; SHA-256 Corpus Verification</h2>
<p>Every statistic, figure, infographic card, and verbatim excerpt in this companion paper is 100% locally reproducible on macOS or Linux from the ten SHA-256 hashed PDFs (Table 9.1) via the portable Python pipeline in <code>scripts/dr_forensics/</code>:</p>

<pre class="codeblock">python3 scripts/dr_forensics/01_index_reports.py
python3 scripts/dr_forensics/02_forensic_qa_audit.py
python3 scripts/dr_forensics/03_india_and_rhetoric_audit.py
python3 scripts/dr_forensics/04_compile_paper_assets.py
python3 scripts/dr_forensics/05_build_figures_and_manuscript.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \\
  python3 scripts/dr_forensics/05b_make_explainer_cards.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \\
  python3 scripts/dr_forensics/06_build_manuscript_pdf_weasyprint.py
DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \\
  python3 scripts/builders/build_dr_forensics_explainer_pdf.py</pre>

__TABLE_INV__

<h2>10. Academic References</h2>
<ol class="refs">
  <li>Coppedge, M., Gerring, J., Knutsen, C. H., &amp; Teorell, J. (2024–2026). V-Dem Co-Principal Investigators: Commentary on the Democracy Report. In <i>Democracy Report 2024</i> (pp. 46–47), <i>Democracy Report 2025</i> (pp. 50–51), and <i>Democracy Report 2026</i> (pp. 42–43). University of Gothenburg: V-Dem Institute.</li>
  <li>Coppedge, M., Gerring, J., Knutsen, C. H., Lindberg, S. I., Teorell, J., et al. (2015–2026). <i>V-Dem [Country-Year / Coder-Level] Datasets v5–v16</i>. Varieties of Democracy Project. v16 DOI: <code>10.23696/vdemds26</code> (CC BY-SA 4.0).</li>
  <li>Kumar, A. (2026a, 2026b, 2026c; rev. Jan 2027). <i>V-Dem Open-Science Audit Trilogy (White Papers I–III, Release v1.4.0)</i>. mutursprache (ISSN 3056-6541). Repository: <code>https://github.com/ruralhuman/vdem-v16-audit-india</code>.</li>
  <li>Little, A. T., &amp; Meng, A. (2024). Measuring Democratic Backsliding. <i>PS: Political Science &amp; Politics</i>, 57(2), 149–161.</li>
  <li>L&uuml;hrmann, A., Tannenberg, M., &amp; Lindberg, S. I. (2018). Regimes of the World (RoW). <i>Politics and Governance</i>, 6(1), 60–77.</li>
  <li>L&uuml;hrmann, A., Alizada, N., Boese, V. A., Papada, E., Nord, M., Lindberg, S. I., et al. (2017–2026). <i>V-Dem Annual Democracy Reports 2017–2026</i> (10 editions, datasets v7–v16). University of Gothenburg: V-Dem Institute.</li>
  <li>Maerz, S. F., Edgell, A. B., Wilson, M. C., Hellmeier, S., &amp; Lindberg, S. I. (2024). Episodes of Regime Transformation. <i>Journal of Peace Research</i>, 61(6).</li>
  <li>Marquardt, K. L., Pemstein, D., Seim, B., Gerring, J., Knutsen, C. H., &amp; Orhan, Y. (2025). <i>Global Trends and Expert Perceptions: Pessimism and the Assessment of Democratic Backsliding</i> (V-Dem Working Paper No. 154). University of Gothenburg.</li>
  <li>Popoviciu, T. (1935). Sur les &eacute;quations alg&eacute;briques ayant toutes leurs racines r&eacute;elles. <i>Mathematica (Cluj)</i>, 9, 129–145.</li>
</ol>

__APPENDIX_A__

<div class="page-break"></div>

<div class="kicker">Appendix B &middot; Complete Programmatic Forensic Verification Ledger</div>
<h2>Appendix B: Verbatim Audit Trail of All __TOTAL_HITS__ Verified Hits (__UNIQUE_RULES__ Rules)</h2>
<p>Every entry below was extracted programmatically by <code>scripts/dr_forensics/02_forensic_qa_audit.py</code> from the SHA-256 verified PDF text index (<code>outputs/dr_forensics/dr_corpus_pages.jsonl</code>). Page numbers correspond to 1-indexed PDF page coordinates.</p>

__TABLE_APP_B__

</body>
</html>
"""

replacements = {
    "__TOTAL_PAGES__": str(total_pages),
    "__TOTAL_WORDS__": f"{total_words:,}",
    "__TOTAL_ALPHA__": f"{total_alpha:,}",
    "__TOTAL_HITS__": str(total_hits),
    "__UNIQUE_RULES__": str(unique_rules),
    "__HEAD_MULT__": f"{head_mult:.2f}",
    "__EVAL_MULT__": f"{eval_mult:.2f}",
    "__EVAL_2017__": f"{float(r2017['evaluative_only_per_10k']):.2f}",
    "__EVAL_2025__": f"{float(r2025['evaluative_only_per_10k']):.2f}",
    "__EVAL_2026__": f"{float(r2026['evaluative_only_per_10k']):.2f}",
    "__TABLE_TRAJ__": t_traj,
    "__TABLE_POP__": t_pop,
    "__TABLE_HITS_YR__": t_hits_yr,
    "__TABLE_INDIA__": t_india,
    "__TABLE_SYNTH__": t_synth,
    "__TABLE_INOC__": t_inoc,
    "__TABLE_INV__": t_inv,
    "__APPENDIX_A__": app_a_html,
    "__TABLE_APP_B__": t_app_b,
    "__FIG_1__": fig_with_explainer(1, "<b>Figure 1.</b> Ten-year rhetorical escalation (headline + header-stripped evaluative-only ex-<i>autocratiz*</i>/<i>backslid*</i> + Alarmism-to-Uncertainty ratio) alongside India/Indian mentions (328) vs. verified QA defect hits (71 across 43 rules).", "100%"),
    "__FIG_2__": fig_with_explainer(2, "<b>Figure 2.</b> Printed Deliberative Component Index standard deviations (DCI SD) for Denmark and India across DR 2017–2026 relative to Popoviciu's mathematical ceiling (&sigma; = 0.500), silent DR 2025 fix, and mixed DR 2026 Table A2 decimal separators.", "96%"),
    "__FIG_3__": fig_with_explainer(3, "<b>Figure 3.</b> The Shrinking Tape Measure: cross-study synthesis of retroactive v5–v16 dataset revisions (WP II) and published Democracy Report scores with backward-marching breakdown and onset dates for India.", "100%"),
    "__FIG_4__": fig_with_explainer(4, "<b>Figure 4.</b> Complete ten-year forensic audit matrix mapping 12 verified defect and governance categories across DR 2017–2026.", "98%"),
    "__FIG_5__": fig_with_explainer(5, "<b>Figure 5.</b> Statistical photo-finish across EDI ranks #85–#115 in V-Dem v16 (2025). Point-estimate league tables conceal broad 68% HPD overlap spanning 25 peer polities around India.", "82%"),
    "__FIG_6__": fig_with_explainer(6, "<b>Figure 6.</b> Downstream capital-market propagation (<i>n</i> = 171 sovereigns): upstream V-Dem coder dispersion, IRT weight inequality, and Kish effective sample collapse significantly predict Fitch SRM 90% empirical credit-rating blur (FDR-corrected).", "95%"),
}

html_out = HTML_TEMPLATE
for k, v in replacements.items():
    html_out = html_out.replace(k, v)

OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
OUT_HTML.write_text(html_out, encoding="utf-8")
weasyprint.HTML(filename=str(OUT_HTML), base_url=str(OUT_HTML.parent)).write_pdf(str(OUT_PDF))

rd = PdfReader(str(OUT_PDF))
leaks = "file:///Volumes" in html_out
print(f"[OK] Built Companion HTML -> {OUT_HTML}")
print(f"[OK] Built Companion PDF  -> {OUT_PDF} ({len(rd.pages)} pages, {OUT_PDF.stat().st_size:,} bytes)")
print(f"[QA] Companion local path leaks: {'FAIL' if leaks else 'PASS (0 leaks)'}")
