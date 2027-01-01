#!/usr/bin/env python3
"""
White Paper III - Phase 3B-2: Programmatic Appendix A Infographic Card Generator
Renders 8 crisp WP1-style visual plates (images/wp3/wp3_card_01.png .. wp3_card_08.png)
using WeasyPrint + pypdfium2 so every number is exact and zero text is garbled.
"""

from pathlib import Path
import weasyprint
import pypdfium2 as pdfium

REPO = Path(__file__).resolve().parents[2]
IMG_DIR = REPO / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

CARD_CSS = """
@page { size: 960px 895px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 960px; height: 895px;
  font-family: "DejaVu Sans", "Liberation Sans", -apple-system, Helvetica, Arial, sans-serif;
  background: #f8fafc; color: #1e293b; position: relative;
}
.header {
  background: #13294b; color: #ffffff;
  padding: 22px 36px 20px 36px; border-bottom: 5px solid #9e2a2b;
}
.top-meta { width: 100%; border-collapse: collapse; margin-bottom: 8px; }
.top-meta td { vertical-align: middle; }
.kicker { font-size: 11px; font-weight: 700; letter-spacing: 1.3px; color: #93c5fd; text-transform: uppercase; }
.site-pill {
  display: inline-block; background: #1e3a5f; border: 1px solid #3b5b85;
  color: #e2e8f0; font-size: 11px; font-weight: 700; padding: 3px 13px; border-radius: 14px;
}
.title { font-size: 30px; font-weight: 800; line-height: 1.15; margin-bottom: 7px; letter-spacing: -0.3px; }
.title .accent { color: #f87171; }
.subtitle { font-size: 13.5px; line-height: 1.38; color: #cbd5e1; }
.content { padding: 18px 36px 12px 36px; }
.sec { margin-bottom: 14px; }
.step-row { margin-bottom: 7px; }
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
.box { background: #ffffff; border: 1.2px solid #cbd5e1; border-radius: 7px; padding: 13px 15px; }
.box-top-green { border-top: 4px solid #15803d; }
.box-top-red { border-top: 4px solid #9e2a2b; }
.box-top-navy { border-top: 4px solid #1b365d; }
.box-top-amber { border-top: 4px solid #d97706; }
table.box-head { width: 100%; border-collapse: collapse; margin-bottom: 7px; }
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
.box-text { font-size: 11.8px; line-height: 1.44; color: #334155; }
.box-text code {
  font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
  font-size: 10.6px; color: #1b365d; background: #f1f5f9; padding: 1px 4px; border-radius: 3px;
}
.small-kicker { font-size: 9.5px; font-weight: 800; letter-spacing: 0.6px; color: #64748b; text-transform: uppercase; }
.small-sub { font-size: 12.2px; font-weight: 700; color: #1e293b; margin-top: 2px; }
.big-num { font-size: 21px; font-weight: 800; margin: 4px 0 5px 0; line-height: 1.15; }
.big-red { color: #9e2a2b; }
.big-navy { color: #1b365d; }
.big-green { color: #15803d; }
.big-amber { color: #b45309; }
.bar-item { margin-bottom: 10px; }
.bar-item:last-child { margin-bottom: 0; }
table.bar-meta { width: 100%; border-collapse: collapse; margin-bottom: 4px; }
.bar-label { font-size: 11.8px; font-weight: 700; color: #1e293b; }
.bar-val { font-size: 11.8px; font-weight: 800; text-align: right; }
.bar-track { width: 100%; height: 15px; background: #e2e8f0; border-radius: 4px; overflow: hidden; }
.bar-fill { height: 15px; display: block; border-radius: 4px; }
.bottom-banner {
  background: #13294b; color: #f1f5f9; border-radius: 7px;
  padding: 12px 16px; border-left: 5px solid #f59e0b;
}
table.banner-tbl { width: 100%; border-collapse: collapse; }
table.banner-tbl td { vertical-align: middle; }
.banner-badge {
  display: inline-block; background: #9e2a2b; color: #ffffff;
  font-size: 10px; font-weight: 800; letter-spacing: 0.6px;
  padding: 5px 10px; border-radius: 4px; white-space: nowrap; text-transform: uppercase;
}
.banner-text { font-size: 12.0px; line-height: 1.4; color: #e2e8f0; padding-left: 14px; }
.footer {
  position: absolute; bottom: 0; left: 0; right: 0;
  padding: 9px 36px 11px 36px; border-top: 1px solid #cbd5e1; background: #ffffff;
}
table.foot-tbl { width: 100%; border-collapse: collapse; font-size: 9.7px; color: #475569; white-space: nowrap; }
.foot-tbl strong { color: #1b365d; }
"""


def render_bars(items):
    parts = []
    for label, val_txt, val_cls, pct, color in items:
        parts.append(f"""
      <div class="bar-item">
        <table class="bar-meta"><tr><td class="bar-label">{label}</td><td class="bar-val {val_cls}">{val_txt}</td></tr></table>
        <div class="bar-track"><div class="bar-fill" style="width:{pct}%; background:{color};"></div></div>
      </div>""")
    return "\n".join(parts)


CARDS = [
    {
        "num": "01",
        "title_html": 'The Global <span class="accent">Shrinking Ruler</span> (v5&ndash;v16)',
        "subtitle": "Retroactive downward drift isn't just an India quirk&mdash;75.1% of all country-years on Earth moved downward across releases, while Western democracies stayed symmetric.",
        "step1_head": "SYMMETRIC SCIENCE VS. WHAT ACTUALLY HAPPENED ACROSS 179 COUNTRIES",
        "s1_left": ("pill-green", "UNBIASED UPDATING", "tag-green", "50% Up / 50% Down", "box-top-green",
                    "Past years (2000&ndash;2019) cannot change after the fact. Under unbiased Bayesian re-estimation, Western Europe &amp; North America behaved symmetrically: <strong>50.0% negative</strong> vs. v10 (mean <strong>&minus;0.001</strong>; LDI <strong>+0.002</strong>)."),
        "s1_right": ("pill-red", "GLOBAL SOUTH & MEGA-STATES", "tag-red", "Country p = 4.32e\u221223", "box-top-red",
                     "Globally, <strong>3,349 of 4,457 country-years (75.1%)</strong> revised downward (v16 &minus; earliest), and <strong>2,432 of 3,562 (68.3%)</strong> fell against fixed v10&mdash;hitting <strong>14 of 15</strong> most populous nations."),
        "step2_head": "SHARE OF COUNTRIES REVISED NET DOWNWARD BY REGION (v16 MINUS FIXED v10, 2000&ndash;2019)",
        "bars": [
            ("Sub-Saharan Africa (n=51) &mdash; Mean \u0394 = \u22120.017", "88.2% Net Downward", "big-red", 88.2, "#9e2a2b"),
            ("MENA (n=21) &mdash; Mean \u0394 = \u22120.013", "85.7% Net Downward", "big-red", 85.7, "#b91c1c"),
            ("Eastern Europe &amp; Central Asia (n=30) &mdash; Mean \u0394 = \u22120.010", "80.0% Net Downward", "tag-amber", 80.0, "#d97706"),
            ("Western Europe &amp; North America (n=24) &mdash; Mean \u0394 = \u22120.001 (LDI +0.002)", "50.0% (Symmetric)", "tag-green", 50.0, "#15803d"),
        ],
        "step3_head": "THREE VERIFIED CHECKSUMS ACROSS 16 OFFICIAL COUNTRY-YEAR VINTAGES",
        "s3": [
            ("box-top-red", "GLOBAL SIGN TEST", "v16 vs. Earliest", "big-red", "153 / 179", "85.5% net downward (country-level p = 4.32e\u221223; fixed v10: 136/179, p = 1.91e\u221212); 16 nations fell 25/25 yrs."),
            ("box-top-amber", "TOP-15 POPULOUS NATIONS", "Scale Asymmetry", "big-amber", "93.3% Down", "14 of Earth's 15 largest nations moved downward vs. v10 (mean \u22120.040 vs. earliest; India #12 most downward vs. v10)."),
            ("box-top-navy", "SILENT REVISIONISM", "68% HPD Breaches", "big-navy", "2.70% Only", "Just 58 of 2,148 single-step transitions (2014 &amp; 2019, v10&rarr;v16) breached prior 68% HPD error bands."),
        ],
        "banner_badge": "GLOBAL ASYMMETRY",
        "banner_text": "Retroactive downward drift is global yet regionally asymmetric: Western nations stayed statistically centered near zero (Switzerland &amp; Denmark 0/20 negative), while the Global South drifted steadily downward.",
        "source": "V-Dem Official CY Archives v5&ndash;v16 (179 polities, 2000&ndash;2024)",
    },
    {
        "num": "02",
        "title_html": 'The <span class="accent">Rewritten</span> History Book (RoW Flips)',
        "subtitle": "Annual re-estimation silently rewrote historical regime labels for nearly half of all countries&mdash;giving India four breakdown dates and erasing DR 2020's headline.",
        "step1_head": "HOW RETROACTIVE RE-ESTIMATION ERASES PREVIOUS HEADLINES",
        "s1_left": ("pill-red", "DR 2020 (v10) HEADLINE", "tag-red", "92 Aut vs. 87 Dem", "box-top-red",
                    "DR 2020 headlined: <em>&ldquo;For the first time since 2001, autocracies are in the majority&rdquo;</em> (92 vs. 87 in 2019). Yet in v15 &amp; v16, V-Dem retroactively rewrote 2019 back to a <strong>93&ndash;86 democratic majority</strong>."),
        "s1_right": ("pill-navy", "DR 2025 (v15) HEADLINE", "tag-navy", "91 Aut vs. 88 Dem", "box-top-navy",
                     "Five years later&mdash;after erasing 2019 (92&ndash;87; balanced n=178: 92&ndash;86 &rarr; 86&ndash;92) &amp; 2021&mdash;DR 2025 announced <em>&ldquo;fewer democracies than autocracies for the first time in over 20 years.&rdquo;</em>"),
        "step2_head": "GLOBAL BLAST RADIUS OF RETROACTIVE RoW REGIME FLIPS (2000&ndash;2023, v8&ndash;v15 VS. v16)",
        "bars": [
            ("Unique Countries With Any RoW Tier Flip (CA / EA / ED / LD)", "82 of 179 Countries (45.8%)", "big-red", 45.8, "#9e2a2b"),
            ("Unique Countries Flipping Binary Democracy &harr; Autocracy", "49 of 179 Countries (27.4%)", "tag-amber", 27.4, "#d97706"),
            ("Binary Flips That Were Downgrades (Dem &rarr; Aut, 117 of 187)", "62.6% Downgrades", "big-red", 62.6, "#b91c1c"),
            ("All Country-Years Checked (354 of 4,278 Flipped Tier)", "8.27% of History Rewritten", "tag-navy", 8.27, "#1b365d"),
        ],
        "step3_head": "INDIA'S FOUR CONTRADICTORY BREAKDOWN DATES ACROSS OFFICIAL EDITIONS",
        "s3": [
            ("box-top-green", "CONTEMPORANEOUS RATING", "DR 2018 &amp; DR 2019", "big-green", "Solid ED", "Rated India unambiguous Electoral Democracy in 2017 &amp; 2018, and ED&minus; in 2019 (DR 2020)."),
            ("box-top-red", "FOUR SHIFTING DATES", "DR 2021&ndash;2026 Print", "big-red", "19 / 20 / 18 / 17", "Reports dated India's EA drop to 2019 (DR 21), 2020 (DR 22), 2018 (DR 24), and 2017 (DR 25&ndash;26)."),
            ("box-top-amber", "TEXT VS. OWN CSV", "Editorial Mismatch", "big-amber", "v13 = 2017", "Raw CSVs jumped from None (v8&ndash;v10) &rarr; 2019 (v11&ndash;12) &rarr; 2017 (v13&ndash;16), contradicting DR 22 &amp; DR 24 text."),
        ],
        "banner_badge": "VINTAGE FREEZE NEEDED",
        "banner_text": "When 49 nations flip across the binary Democracy/Autocracy line retroactively without errata, landmark headlines become artifacts of whichever release year a policymaker happened to download.",
        "source": "V-Dem Official CY Archives v8&ndash;v16 (4,278 country-years, 2000&ndash;2023)",
    },
    {
        "num": "03",
        "title_html": 'The <span class="accent">Mutiny</span> in the Back Pages (4 of 5 Co-PIs)',
        "subtitle": "Four of V-Dem's five Principal Investigators broke publicly with the Democracy Reports (2024&ndash;2026), while front-cover disclaimers distanced the reports from the V-Dem Institute itself.",
        "step1_head": "FOUR-STAGE INSTITUTIONAL DISCLAIMER ESCALATION (DR 2017&ndash;2026)",
        "s1_left": ("pill-navy", "2017 &rarr; 2024 EVOLUTION", "tag-navy", "Stages 0, 1a &amp; 1b", "box-top-navy",
                    "<strong>2017:</strong> No disclaimer. <strong>2018&ndash;2022:</strong> <em>&ldquo;do not necessarily reflect&rdquo;</em> Project/Steering. <strong>2023&ndash;2024:</strong> drops <em>&ldquo;necessarily&rdquo;</em> while still calling it a <em>&ldquo;signature publication of the V-Dem Institute.&rdquo;</em>"),
        "s1_right": ("pill-red", "2025 &ndash; 2026 BREAK", "tag-red", "Stage 2: Full Split", "box-top-red",
                     "<strong>DR 2025 &amp; 2026</strong> drop <em>&ldquo;signature publication&rdquo;</em> and add an all-caps <code>DISCLAIMER:</code> distancing the report from the Project, Steering Committee, <strong>and the V-Dem Institute itself</strong>."),
        "step2_head": "QUANTITATIVE REPLICATION OF THE FOUR CO-PIs' CORE OBJECTIONS (V-DEM v16, 2012&rarr;2025)",
        "bars": [
            ("Pop. Share in Democracies (All 179): 52.2% &rarr; 26.4%", "\u221225.74 pp Headline Drop", "big-red", 88, "#9e2a2b"),
            ("Pop. Share in Democracies (Excluding India): 41.7% &rarr; 32.2%", "\u22129.51 pp (India = 63.1% of Drop!)", "tag-navy", 33, "#1b365d"),
            ("RoW Liberal Democracies (Crisp Cutoff): 44 &rarr; 31", "\u221229.5% Plunge", "big-red", 82, "#b91c1c"),
            ("Continuous LDI &gt; 0.50 Threshold (Co-PI Check): 66 &rarr; 65", "\u22121.5% (Virtually Flat!)", "tag-green", 5, "#15803d"),
        ],
        "step3_head": "LOW FACE VALIDITY IN RoW CATEGORIES (2025 v16 VERIFIED ANOMALIES)",
        "s3": [
            ("box-top-red", "DEMOTED DESPITE HIGH LDI", "6 Electoral Democracies", "big-red", "Canada 0.736", "Canada (0.736), Portugal (0.717), Brazil (0.704), UK (0.689), Jamaica (0.679), and Poland (0.645) denied LD."),
            ("box-top-amber", "KEPT LIBERAL STATUS", "9 Lower-LDI LDs", "big-amber", "Italy 0.642", "Italy (0.642), Cyprus (0.664), Trinidad (0.668), Barbados (0.679), and Seychelles (0.680) held LD below Canada."),
            ("box-top-navy", "NOT OFFICIAL V-DEM", "Co-PI Clarification", "big-navy", "4 of 5 Co-PIs", "Coppedge, Gerring, Knutsen &amp; Teorell stress RoW is NOT an official V-Dem index and yields 'low face validity.'"),
        ],
        "banner_badge": "INSTITUTIONAL RIFT",
        "banner_text": "The toughest methodological rebuttal of the V-Dem Democracy Reports is no longer external&mdash;it is printed inside the back pages of DR 2024&ndash;2026 by four of V-Dem's five own Principal Investigators.",
        "source": "DR 2017&ndash;2026 Disclaimers, Co-PI Commentaries (2024&ndash;2026) &amp; V-Dem v16 CSV",
    },
    {
        "num": "04",
        "title_html": 'Moving the <span class="accent">Statistical Goalposts</span> (68% vs. 95%)',
        "subtitle": "V-Dem's main reports flag changes using a loose 68% (~1 SD) bar. Under the academic 95% standard endorsed by the four Co-PIs, stability dominates and Clean Elections rose.",
        "step1_head": "THE 68% VS. 95% UNCERTAINTY DOUBLE STANDARD",
        "s1_left": ("pill-red", "DEMOCRACY REPORT RULE", "tag-red", "68% HPD (~1 SD)", "box-top-red",
                    "Main reports declare a country 'significantly autocratizing' whenever two <strong>68% HPD intervals</strong> do not overlap&mdash;a far looser bar than the standard 95% confidence level used across political science."),
        "s1_right": ("pill-green", "EXACT 95% DIFF & NON-OVERLAP", "tag-green", "35 (Exact) / 24 (Non-Ovlp)", "box-top-green",
                     "Exact two-sided <strong>95% difference tests</strong> cut 10-yr LDI declines <strong>&minus;33%</strong> (52 &rarr; 35; 74.3% flat); conservative <strong>non-overlapping 95% CIs</strong> cut them <strong>&minus;54%</strong> (52 &rarr; 24; 0/179 in 1-yr LDI)."),
        "step2_head": "DECLINES OF 179 POLITIES: 68% HPD &rarr; EXACT 95% DIFF / NON-OVERLAPPING 95% CIs (v16)",
        "bars": [
            ("LDI 10-Year Declines (2015&rarr;2025)", "52 (68%) &rarr; 35 (Exact 95%) / 24 (Non-Ovlp)", "big-red", 76, "#9e2a2b"),
            ("EDI 10-Year Declines (2015&rarr;2025)", "51 (68%) &rarr; 33 (Exact 95%) / 22 (Non-Ovlp)", "tag-amber", 74, "#d97706"),
            ("Clean Elections 10-Year Declines (2015&rarr;2025)", "23 (68%) &rarr; 16 (Exact 95%) / 12 (Non-Ovlp)", "tag-navy", 35, "#1b365d"),
            ("LDI 1-Year Declines (2024&rarr;2025)", "3 (68%) &rarr; 2 (Exact 95%) / 0 (Non-Ovlp)", "tag-green", 5, "#15803d"),
        ],
        "step3_head": "DIRECT CONTRADICTION INSIDE DR 2026 ON CLEAN ELECTIONS",
        "s3": [
            ("box-top-red", "DR 2026 MAIN TEXT (P. 12)", "Alarmist Claim", "big-red", "'Dramatically'", "Claims electoral cleanliness 'retracts dramatically' (citing 22 declining vs. 7 improving countries at 68% HPD)."),
            ("box-top-green", "DR 2026 CO-PI TEXT (P. 43)", "Exact Opposite", "big-green", "+0.0044 Rise", "Conditioning on polities holding elections (v2x_elecreg=1), global mean v2xel_frefair rose 0.5767 &rarr; 0.5811 (2015&ndash;25)."),
            ("box-top-navy", "DEFINITION CHURN", "3 Moving Rules", "big-navy", "3 Definitions", "Reports changed autocratizer criteria 3 times (3/10-yr LDI &rarr; 10-yr 68% LDI &rarr; ERT on EDI plotted on LDI)."),
        ],
        "banner_badge": "PRECISION OVER HYPE",
        "banner_text": "One-third to over half of V-Dem's headline 10-year declines vanish under 95% bounds (35 exact diff / 24 non-overlapping CIs)&mdash;and global electoral cleanliness among electoral regimes actually edged upward.",
        "source": "V-Dem Full+Others v16 CSV &amp; DR 2026 (pp. 12, 41&ndash;43)",
    },
    {
        "num": "05",
        "title_html": 'The Global <span class="accent">Empty Jury</span> (92.2% N_eff Collapse)',
        "subtitle": "WP I proved India's 5 court coders collapse to 2.83 effective judges. Streaming all 824,711 rows of v16 proves this collapse is worldwide&mdash;even hitting Sweden and Australia.",
        "step1_head": "NOMINAL CODER COUNTS (*_nr) HIDE MASSIVE EFFECTIVE SAMPLE COLLAPSE (KISH N_eff)",
        "s1_left": ("pill-navy", "NOMINAL RULEBOOK", "tag-navy", "Target: 5+ Coders", "box-top-navy",
                    "V-Dem's IRT model assumes <strong>5+ experts</strong> per indicator and strongly warns against using <strong>&le; 3 coders</strong>. On High Court Independence, <strong>48.0%</strong> of nations fail nominal <code>nr &lt; 5</code>."),
        "s1_right": ("pill-red", "TRUE EFFECTIVE JURY (N_eff)", "tag-red", "92.2% Below 5!", "box-top-red",
                     "Because IRT <code>*_beta</code> weights concentrate power in 1&ndash;2 raters, <strong>92.2% of all countries</strong> fall below <code>Kish N_eff &lt; 5</code> on High Courts (median <strong>3.54</strong>), and <strong>30.2%</strong> breach &le; 3!"),
        "step2_head": "SHARE OF ALL 179 COUNTRIES FALLING BELOW KISH N_eff &lt; 5 (AND BREACHING &le; 3) IN v16",
        "bars": [
            ("High Court Independence (v2juhcind, n=179; median N_eff = 3.54)", "92.2% &lt; 5  (30.2% at &le; 3!)", "big-red", 92.2, "#9e2a2b"),
            ("Media Censorship (v2mecenefm, n=179; median N_eff = 3.62)", "86.6% &lt; 5  (26.3% at &le; 3!)", "big-red", 86.6, "#b91c1c"),
            ("Transparent Laws* (v2cltrnslw, unconverged; med N_eff = 3.75)", "83.8% &lt; 5  (27.4% at &le; 3!)", "tag-amber", 83.8, "#d97706"),
            ("EMB Autonomy (v2elembaut, n=179; median N_eff = 3.98)", "77.1% &lt; 5  (18.4% at &le; 3!)", "tag-navy", 77.1, "#1b365d"),
        ],
        "step3_head": "GLOBAL SILENT BREACHES &amp; INVERTED LOCAL-VS.-BRIDGE WEIGHTS",
        "s3": [
            ("box-top-red", "MAJOR POLITIES &le; 3 N_eff", "Silent Breaches", "big-red", "Even Sweden!", "High Court N_eff &le; 3 hits Türkiye (2.58), Ethiopia (2.62), India (2.83), Sweden (2.85), Australia (2.86) &amp; Vietnam (2.97)."),
            ("box-top-amber", "MEDIA SILENT BREACHES", "nr &ge; 5 Yet N_eff &le; 3", "big-amber", "17 Nations", "17 countries pass nominal nr &ge; 5 on Media Censorship yet collapse below 3 effective raters (Hungary 2.33, DR Congo 2.40)."),
            ("box-top-navy", "GLOBAL INVERTED *_beta", "Locals Outweigh Bridges", "big-navy", "60.3% Courts", "Uncalibrated single-country coders outweigh cross-country bridge coders in 60.3% of countries on High Courts &amp; 58.2% on EMBs."),
        ],
        "banner_badge": "SYSTEMIC DESIGN FLAW",
        "banner_text": "Under linear &beta;, 92.2% of nations fall below 5 effective court judges&mdash;and under IRT Fisher-information (&beta;&sup2;) weights, that hits 99.4% (178/179; 64.8% &le; 3; India 2.10).",
        "source": "V-Dem Coder-Level Dataset v16 (824,711 global rows across all 179 polities)",
    },
    {
        "num": "06",
        "title_html": 'Calibration <span class="accent">Walls</span> Around the World (Bridge Silos)',
        "subtitle": "WP I found India trapped in a South Asian Silo. Global network forensics across all 179 polities reveal one-third of Earth has zero active cross-regional bridge coders.",
        "step1_head": "WHY CROSS-REGIONAL BRIDGES ARE ESSENTIAL FOR A GLOBAL LEAGUE TABLE",
        "s1_left": ("pill-green", "DIRECT GLOBAL ANCHORING", "tag-green", "USA: 52.2% Bridged", "box-top-green",
                    "To compare a '3 out of 4' in Delhi against Berlin or Washington, V-Dem needs experts who code across regions. Over half of active US coders (<strong>12/23 = 52.2%</strong>) and <strong>36.4%</strong> in France bridge outside their home region."),
        "s1_right": ("pill-red", "REGIONAL CALIBRATION SILOS", "tag-red", "58 of 179 = 0 Links", "box-top-red",
                     "Across v16, <strong>58 of 179 countries (32.4%)</strong> have <strong>zero active cross-regional bridge coders</strong>&mdash;including G20 giants India (0/21), Canada (0/7, zero bridges at all), South Korea (0/14), Vietnam (0/10), and Philippines (0/8)."),
        "step2_head": "SHARE OF COUNTRIES WITH ZERO CROSS-REGIONAL ACTIVE BRIDGES BY REGION (v16)",
        "bars": [
            ("Sub-Saharan Africa (21 of 51 nations isolated)", "41.2% Zero Cross-Region", "big-red", 41.2, "#9e2a2b"),
            ("Latin America &amp; Caribbean (10 of 25 nations isolated)", "40.0% Zero Cross-Region", "big-red", 40.0, "#b91c1c"),
            ("E. Europe &amp; C. Asia (10/30 = 33.3%) &bull; Asia-Pacific (9/28 = 32.1%)", "33.3% / 32.1% Isolated", "tag-amber", 33.3, "#d97706"),
            ("W. Europe &amp; N. America (6/24 = 25.0%) &bull; MENA (2/21 = 9.5%)", "25.0% / 9.5% Isolated", "tag-green", 25.0, "#15803d"),
        ],
        "step3_head": "CROSS-NATIONAL POLARIZATION AT IDENTICAL CONFIDENCE (v9 &rarr; v16, 10 POLITIES)",
        "s3": [
            ("box-top-red", "HIGHEST POLARIZATION", "India (v16, 2025)", "big-red", "SD = 1.11", "India leads all 10 audited polities in inter-coder SD (1.1085; +0.105 vs. v9), followed by USA (0.957) &amp; Mexico (0.912)."),
            ("box-top-green", "NORDIC / EU CONSENSUS", "Sweden &amp; Germany", "big-green", "SD = 0.10 / 0.23", "India's coder disagreement is 10.9&times; Sweden's (0.102) and 4.9&times; Germany's (0.227) at identical ~0.89 confidence."),
            ("box-top-navy", "CONFIDENCE PARADOX", "v9 &rarr; v16 Shift", "big-navy", "~0.89 Everywhere", "Self-reported confidence hovers near 0.85&ndash;0.90 across polarized and consensual panels alike&mdash;measuring conviction, not truth."),
        ],
        "banner_badge": "BROKEN YARDSTICK",
        "banner_text": "Ranking 179 nations on a single global ladder while 32.4% lack a single cross-regional bridge coder&mdash;and while India's panel disagrees 10.9&times; more than Sweden's&mdash;treats incomparable local scales as a shared ruler.",
        "source": "V-Dem Coder-Level Archives v9&ndash;v16 (14.9 GB streamed across 179 &amp; 10 focal polities)",
    },
    {
        "num": "07",
        "title_html": 'The Six-Year <span class="accent">Impossible</span> Error Bar (v9&ndash;v14)',
        "subtitle": "By Popoviciu's inequality, no [0, 1] index can have a standard deviation above 0.50. For six straight years, V-Dem's official CSVs shipped 0.60&ndash;0.67 for 100% of countries.",
        "step1_head": "THE MATHEMATICAL CEILING V-DEM VIOLATED FOR SIX STRAIGHT YEARS",
        "s1_left": ("pill-green", "POPOVICIU'S INEQUALITY", "tag-green", "Hard Ceiling: 0.500", "box-top-green",
                    "For any random variable bounded on <strong>[0, 1]</strong>, variance cannot exceed 0.25&mdash;proving the maximum mathematically possible standard deviation is strictly <strong>0.500</strong> (normal V-Dem LDI SDs sit near <strong>0.044</strong>)."),
        "s1_right": ("pill-red", "OFFICIAL V-DEM CSVs (v9&ndash;v14)", "tag-red", "100% Impossible", "box-top-red",
                     "From <strong>v9 (DR 2019)</strong> through <strong>v14 (DR 2024)</strong>, V-Dem's official CSVs and printed Appendix tables shipped <code>v2xdl_delib_sd</code> between <strong>0.596 and 0.666</strong> for <strong>179 of 179 countries</strong>&mdash;1,074 impossible values."),
        "step2_head": "GLOBAL MEDIAN v2xdl_delib_sd IN OFFICIAL ARCHIVED CSVs (v9&ndash;v16)",
        "bars": [
            ("v9 &ndash; v14 (DR 2019 through DR 2024, 6 straight releases)", "0.632 &ndash; 0.633 (179/179 &gt; 0.50!)", "big-red", 92, "#9e2a2b"),
            ("Popoviciu Mathematical Upper Bound on [0, 1]", "0.500 (Absolute Max)", "tag-navy", 72, "#475569"),
            ("v15 &amp; v16 (DR 2025 &amp; DR 2026 &mdash; Silently Fixed!)", "0.103 &ndash; 0.104 (0/179 &gt; 0.50)", "tag-green", 15, "#15803d"),
            ("Reference: Global Median LDI SD (v2x_libdem_sd, v9&ndash;v16)", "0.042 &ndash; 0.045 (Normal)", "tag-navy", 6.5, "#1b365d"),
        ],
        "step3_head": "WHY THIS EXPOSES A SYSTEMIC QUALITY-CONTROL FAILURE",
        "s3": [
            ("box-top-red", "ALL HISTORICAL YEARS", "Upstream CSV Bug", "big-red", "113,523 Cells", "100% of all v9&ndash;v14 country-years (113,523 cells, incl. 1,074 terminal-year cells) exceeded Popoviciu's 0.50 ceiling."),
            ("box-top-amber", "SILENT REMEDIATION", "Zero Errata Issued", "big-amber", "0.623 &rarr; 0.114", "India's DCI SD dropped 5.5&times; overnight between v14 and v15 with zero errata notice in DR 2025 or What's New."),
            ("box-top-navy", "UNCHECKED FOR 6 YEARS", "Error Bars Ignored", "big-navy", "6 Releases", "Proves neither V-Dem's release QA pipeline nor media consumers verified published uncertainty columns."),
        ],
        "banner_badge": "QA REALITY CHECK",
        "banner_text": "If mathematically impossible standard deviations (&gt;0.50 on a [0, 1] scale) survived in 100% of countries across six flagship releases, V-Dem's pipeline urgently needs automated pre-release sanity gates.",
        "source": "V-Dem Official CY CSVs v9&ndash;v16 &amp; Democracy Reports 2019&ndash;2026",
    },
    {
        "num": "08",
        "title_html": 'From Academic Index to <span class="accent">Advocacy Megaphone</span>',
        "subtitle": "Automated text and forensic auditing of all 10 Democracy Reports (2017&ndash;2026) documents a 5.9&times; surge in alarmist rhetoric alongside cascading editorial and citation failures.",
        "step1_head": "TEN-YEAR RHETORICAL SHIFT MEASURED ACROSS 295,396 WORDS (DR 2017&ndash;2026)",
        "s1_left": ("pill-green", "EARLY ERA (DR 2017&ndash;2018)", "tag-green", "2.25&times; Alarm Ratio", "box-top-green",
                    "Early editions averaged <strong>25.4 alarmist terms per 10,000 words</strong> (21.3 in 2017; 29.5 in 2018) vs. 11.3 uncertainty terms&mdash;an academic ratio of <strong>2.25&times;</strong> with zero activist Substacks or trackers."),
        "s1_right": ("pill-red", "RECENT ERA (DR 2025&ndash;2026)", "tag-red", "10.04&times; Alarm Ratio", "box-top-red",
                     "Recent editions surged to <strong>125.6 (2025)</strong> &amp; <strong>114.2 (2026)</strong> per 10k words (header-stripped evaluative-only ex-autocratiz*/backslid*: <strong>3.09&times;</strong>) while uncertainty stayed flat&mdash;drawing Co-PI rebuke of <em>&ldquo;inflated language.&rdquo;</em>"),
        "step2_head": "VERIFIED DEFECT PERSISTENCE ACROSS THE 10 ANNUAL EDITIONS (0&ndash;10 EDITION SCALE)",
        "bars": [
            ("Major Table, Math, or Copy-Paste Errors (DR 2017&ndash;20, 2022&ndash;26)", "9 of 10 Editions (90%)", "tag-navy", 90, "#1b365d"),
            ("69 vs. 71 LDI Indicator Diagram Mismatch (DR 2018&ndash;2025)", "8 of 10 Editions (80%)", "big-red", 80, "#9e2a2b"),
            ("Corrupted DCI Standard Deviation &gt; 0.50 (DR 2019&ndash;2024)", "6 of 10 Editions (60%)", "big-red", 60, "#b91c1c"),
            ("Indian Statutory Errors (124A, Defamation, UAPA) &amp; Substack URLs", "3 of 10 Editions Each (30%)", "tag-amber", 30, "#d97706"),
        ],
        "step3_head": "THREE VERIFIED SMOKING GUNS INSIDE DR 2026 (v16 FLAGSHIP)",
        "s3": [
            ("box-top-red", "100&times; DECIMAL ERROR", "Pages 19 &amp; 28 (Twice!)", "big-red", "0.005% vs 0.5%", "States 40M people in democratizers equal '0.005%' of humanity (40M/8.1B = 0.00493 = 0.5%&mdash;off by 100&times;)."),
            ("box-top-amber", "VERBATIM COPY-PASTE", "Table 5 (p. 24) = Table 4", "big-amber", "10 Wrong Dates", "Table 5's 'Start of Reversal' column pastes Table 4's dates, misdating Myanmar's 2021 coup as 2022 &amp; Libya as 2023."),
            ("box-top-navy", "METHODOLOGY DELETED", "Plus Activist Trackers", "big-navy", "0 Method Pages", "Dropped the V-Dem Methodology section entirely while citing trumpactiontracker.info, bylinetimes.com &amp; Substacks."),
        ],
        "banner_badge": "FINALE TAKEAWAY",
        "banner_text": "Separating V-Dem's valuable open-access dataset from the Democracy Report's advocacy framing requires vintage freezes, mandatory 95% reporting, Kish N_eff disclosures, and independent QA audits.",
        "source": "Automated Forensic Audit of All 10 V-Dem Democracy Report PDFs (2017&ndash;2026)",
    },
]


def build_card_html(c: dict) -> str:
    s1l = c["s1_left"]
    s1r = c["s1_right"]
    s3_html = []
    for idx, (top_cls, kicker, sub, num_cls, big, txt) in enumerate(c["s3"]):
        if idx > 0:
            s3_html.append('<td class="spacer"></td>')
        s3_html.append(f"""
      <td>
        <div class="box {top_cls}" style="height:142px;">
          <div class="small-kicker">{kicker}</div>
          <div class="small-sub">{sub}</div>
          <div class="big-num {num_cls}">{big}</div>
          <div class="box-text">{txt}</div>
        </div>
      </td>""")

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CARD_CSS}</style></head><body>
<div class="header">
  <table class="top-meta"><tr>
    <td class="kicker">V-DEM DEMOCRACY REPORTS &amp; GLOBAL AUDIT (2017&ndash;2026) &bull; PATTERN {c['num']} OF 08</td>
    <td style="text-align:right;"><span class="site-pill">mutursprache.de</span></td>
  </tr></table>
  <div class="title">{c['title_html']}</div>
  <div class="subtitle">{c['subtitle']}</div>
</div>
<div class="content">
  <div class="sec">
    <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">{c['step1_head']}</span></div>
    <table class="grid2"><tr>
      <td>
        <div class="box {s1l[4]}" style="height:122px;">
          <table class="box-head"><tr><td><span class="pill {s1l[0]}">{s1l[1]}</span></td><td class="tag-right {s1l[2]}">{s1l[3]}</td></tr></table>
          <div class="box-text">{s1l[5]}</div>
        </div>
      </td>
      <td class="spacer"></td>
      <td>
        <div class="box {s1r[4]}" style="height:122px;">
          <table class="box-head"><tr><td><span class="pill {s1r[0]}">{s1r[1]}</span></td><td class="tag-right {s1r[2]}">{s1r[3]}</td></tr></table>
          <div class="box-text">{s1r[5]}</div>
        </div>
      </td>
    </tr></table>
  </div>

  <div class="sec">
    <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">{c['step2_head']}</span></div>
    <div class="box">
      {render_bars(c['bars'])}
    </div>
  </div>

  <div class="sec">
    <div class="step-row"><span class="step-badge">STEP 3</span><span class="step-heading">{c['step3_head']}</span></div>
    <table class="grid3"><tr>{''.join(s3_html)}</tr></table>
  </div>

  <div class="bottom-banner">
    <table class="banner-tbl"><tr>
      <td style="width:1%;"><span class="banner-badge">{c['banner_badge']}</span></td>
      <td class="banner-text">{c['banner_text']}</td>
    </tr></table>
  </div>
</div>

<div class="footer">
  <table class="foot-tbl"><tr>
    <td><strong>Ajay Kumar</strong> (mutursprache.de) &bull; Source: {c['source']} &bull; Open-Science Audit White Paper III</td>
    <td style="text-align:right; white-space:nowrap; padding-left:10px;"><strong>Card {c['num']} / 08 &bull; CC BY-SA 4.0</strong></td>
  </tr></table>
</div>
</body></html>"""


def main():
    print("\n" + "=" * 78)
    print("WP3 PHASE 3B-2: RENDERING 8 PROGRAMMATIC APPENDIX A INFOGRAPHIC CARDS")
    print("=" * 78)
    for c in CARDS:
        html = build_card_html(c)
        pdf_bytes = weasyprint.HTML(string=html).write_pdf()
        doc = pdfium.PdfDocument(pdf_bytes)
        img = doc[0].render(scale=2.0).to_pil()
        out = IMG_DIR / f"wp3_card_{c['num']}.png"
        img.save(out)
        print(f"Saved {out.name} ({img.size[0]}x{img.size[1]} px)")
    print("All 8 Appendix A infographic cards generated successfully.")


if __name__ == "__main__":
    main()
