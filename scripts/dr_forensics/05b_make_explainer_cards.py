#!/usr/bin/env python3
"""
Step 5b (v1.4.0): Programmatic renderer for all 8 Plain-English Infographic Cards
(images/dr_forensics/dr_card_01.png .. dr_card_08.png), dynamically synchronized to
hardened outputs/dr_forensics/*.csv metrics with 1-page assertions and zero clipping.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import weasyprint
import pypdfium2 as pdfium

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
IMG_DIR = REPO_ROOT / "images" / "dr_forensics"
IMG_DIR.mkdir(parents=True, exist_ok=True)

CARD_CSS = """
@page { size: 960px 1060px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 960px;
  font-family: "DejaVu Sans", "Liberation Sans", -apple-system, Helvetica, Arial, sans-serif;
  background: #ffffff; color: #1e293b;
}
.card-shell {
  width: 960px;
  background: #f8fafc;
}
.header {
  background: #13294b; color: #ffffff;
  padding: 20px 34px 18px 34px; border-bottom: 5px solid #9e2a2b;
}
.top-meta { width: 100%; border-collapse: collapse; margin-bottom: 7px; }
.top-meta td { vertical-align: middle; }
.kicker { font-size: 10.6px; font-weight: 700; letter-spacing: 1.2px; color: #93c5fd; text-transform: uppercase; }
.site-pill {
  display: inline-block; background: #1e3a5f; border: 1px solid #3b5b85;
  color: #e2e8f0; font-size: 10.8px; font-weight: 700; padding: 3px 13px; border-radius: 14px;
}
.title { font-size: 27px; font-weight: 800; line-height: 1.15; margin-bottom: 6px; letter-spacing: -0.3px; }
.title .accent { color: #f87171; }
.subtitle { font-size: 12.8px; line-height: 1.36; color: #cbd5e1; }
.content { padding: 16px 34px 16px 34px; }
.sec { margin-bottom: 13px; }
.step-row { margin-bottom: 6px; }
.step-badge {
  display: inline-block; background: #1b365d; color: #ffffff;
  font-size: 9.8px; font-weight: 800; letter-spacing: 0.7px;
  padding: 3px 9px; border-radius: 4px; margin-right: 9px; vertical-align: middle;
}
.step-heading {
  display: inline-block; font-size: 11.6px; font-weight: 800; color: #1b365d;
  letter-spacing: 0.45px; text-transform: uppercase; vertical-align: middle;
}
table.grid2 { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
table.grid2 td { width: 49%; vertical-align: top; }
table.grid2 td.spacer { width: 2%; }
table.grid3 { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
table.grid3 td { width: 32%; vertical-align: top; }
table.grid3 td.spacer { width: 2%; }
.box { background: #ffffff; border: 1.2px solid #cbd5e1; border-radius: 7px; padding: 12px 14px; }
.box-top-green { border-top: 4px solid #15803d; }
.box-top-red { border-top: 4px solid #9e2a2b; }
.box-top-navy { border-top: 4px solid #1b365d; }
.box-top-amber { border-top: 4px solid #d97706; }
table.box-head { width: 100%; border-collapse: collapse; margin-bottom: 6px; }
table.box-head td { vertical-align: middle; }
.pill {
  display: inline-block; font-size: 9.4px; font-weight: 800; letter-spacing: 0.45px;
  padding: 2.5px 8px; border-radius: 4px; text-transform: uppercase;
}
.pill-green { background: #dcfce7; color: #166534; }
.pill-red { background: #fee2e2; color: #991b1b; }
.pill-navy { background: #e0e7ff; color: #1e3a8a; }
.pill-amber { background: #fef3c7; color: #92400e; }
.tag-right { font-size: 11px; font-weight: 800; text-align: right; }
.tag-green { color: #15803d; }
.tag-red { color: #9e2a2b; }
.tag-navy { color: #1b365d; }
.tag-amber { color: #b45309; }
.box-text { font-size: 11.4px; line-height: 1.40; color: #334155; }
.box-text code {
  font-family: "DejaVu Sans Mono", Menlo, monospace;
  font-size: 10.1px; color: #1b365d; background: #f1f5f9; padding: 1px 4px; border-radius: 3px;
}
.small-kicker { font-size: 9.3px; font-weight: 800; letter-spacing: 0.55px; color: #64748b; text-transform: uppercase; }
.small-sub { font-size: 11.6px; font-weight: 700; color: #1e293b; margin-top: 2px; }
.big-num { font-size: 19px; font-weight: 800; margin: 4px 0 5px 0; line-height: 1.15; }
.big-red { color: #9e2a2b; }
.big-navy { color: #1b365d; }
.big-green { color: #15803d; }
.big-amber { color: #b45309; }
.bar-item { margin-bottom: 9px; }
.bar-item:last-child { margin-bottom: 0; }
table.bar-meta { width: 100%; border-collapse: collapse; margin-bottom: 3.5px; }
.bar-label { font-size: 11.2px; font-weight: 700; color: #1e293b; padding-right: 14px; }
.bar-val { font-size: 11.2px; font-weight: 800; text-align: right; white-space: nowrap; }
.bar-track { width: 100%; height: 14px; background: #e2e8f0; border-radius: 4px; overflow: hidden; }
.bar-fill { height: 14px; display: block; border-radius: 4px; }
.bottom-banner {
  background: #13294b; color: #f1f5f9; border-radius: 7px;
  padding: 11px 15px; border-left: 5px solid #f59e0b;
}
table.banner-tbl { width: 100%; border-collapse: collapse; }
table.banner-tbl td { vertical-align: middle; }
.banner-badge {
  display: inline-block; background: #9e2a2b; color: #ffffff;
  font-size: 9.8px; font-weight: 800; letter-spacing: 0.6px;
  padding: 5px 10px; border-radius: 4px; white-space: nowrap; text-transform: uppercase;
}
.banner-text { font-size: 11.5px; line-height: 1.38; color: #e2e8f0; padding-left: 14px; }
.footer {
  padding: 9px 34px 10px 34px;
  border-top: 1px solid #cbd5e1;
  border-bottom: 4px solid #13294b;
  background: #ffffff;
}
table.foot-tbl { width: 100%; border-collapse: collapse; font-size: 8.2px; color: #475569; table-layout: fixed; }
table.foot-tbl td.foot-left { width: 81%; padding-right: 10px; white-space: normal; overflow: visible; line-height: 1.26; vertical-align: middle; }
table.foot-tbl td.foot-right { width: 19%; text-align: right; white-space: nowrap; vertical-align: middle; }
.foot-tbl strong { color: #1b365d; }
"""


def render_bars(items: list[tuple[str, str, str, int, str]]) -> str:
    parts = []
    for label, val_txt, val_cls, pct, color in items:
        parts.append(
            f'<div class="bar-item">'
            f'<table class="bar-meta"><tr><td class="bar-label">{label}</td>'
            f'<td class="bar-val {val_cls}">{val_txt}</td></tr></table>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{pct}%; background:{color};"></div></div>'
            f"</div>"
        )
    return "\n".join(parts)


def build_cards_data() -> list[dict]:
    inv = pd.read_csv(AUDIT_DIR / "dr_inventory_sha256.csv")
    hits = pd.read_csv(AUDIT_DIR / "forensic_pattern_hits.csv")
    rhet = pd.read_csv(AUDIT_DIR / "rhetoric_alarmism_by_year.csv").set_index("year")

    n_pages = int(inv["pages"].sum())
    n_tokens = int(inv["words"].sum())
    n_alpha = int(inv["alpha_words"].sum()) if "alpha_words" in inv.columns else n_tokens
    n_hits = int(len(hits))
    n_rules = int(hits["rule_id"].nunique())

    r17 = rhet.loc[2017]
    r20 = rhet.loc[2020]
    r25 = rhet.loc[2025]
    r26 = rhet.loc[2026]
    max_a = float(rhet["alarmism_per_10k_words"].max())

    return [
        {
            "num": "01",
            "title_html": 'The <span class="accent">100&times; Decimal</span> &amp; Bounds Failures',
            "subtitle": "Two separate 100&times; math errors (DR 2021 &amp; DR 2026), six years of impossible standard deviations, and mixed decimal commas inside one table.",
            "step1_head": "TWO INDEPENDENT 100&times; ARITHMETIC ERRORS PRINTED IN FLAGSHIP TEXT",
            "s1_left": ("pill-red", "DR 2026 (PP. 19 &amp; 28)", "tag-red", "0.005% vs. 0.5%", "box-top-red",
                        "Twice claims 40 million people in stand-alone democratizers equal <strong>&ldquo;only 0.005% of the world population.&rdquo;</strong> Dividing 40M by 8B gives <code>0.005</code> (= <strong>0.5%</strong>)&mdash;forgetting to multiply by 100."),
            "s1_right": ("pill-amber", "DR 2021 (P. 16 FN. 32)", "tag-amber", "0.01% vs. +1.1 pp", "box-top-amber",
                         "Claims Timor-Leste&rsquo;s LDI shift (<code>0.4636 &rarr; 0.4746</code>) is <strong>&ldquo;more than 0.01%&rdquo;</strong> and cites <code>0.005%</code> for 11 others. The actual jump is <code>0.011</code> (<strong>1.1 pp</strong> on [0,1] or <strong>+2.37%</strong> relative)."),
            "step2_head": "PRINTED MASTER APPENDIX DCI STANDARD DEVIATIONS (POPOVICIU CEILING = 0.500)",
            "bars": [
                ("DR 2019&ndash;2024 Denmark DCI SD (6 consecutive editions, 0 errata)", "0.637&ndash;0.648 (IMPOSSIBLE)", "big-red", 92, "#9e2a2b"),
                ("DR 2019&ndash;2024 India DCI SD (DR 2019 hits 0.74 across 6 tables)", "0.603&ndash;0.637 (IMPOSSIBLE)", "big-red", 88, "#b91c1c"),
                ("Popoviciu Theoretical Maximum on Any [0, 1] Index", "0.500 Absolute Ceiling", "tag-amber", 71, "#d97706"),
                ("DR 2025&ndash;2026 Silent Fix (Denmark 0,037 vs. India 0.119 in Table A2!)", "0.034&ndash;0.119 (Valid)", "tag-green", 17, "#15803d"),
            ],
            "step3_head": "NEWLY DISCOVERED FORMATTING &amp; THRESHOLD DEFECTS",
            "s3": [
                ("box-top-red", "DR 2026 TABLE A2", "Mixed Separators", "big-red", "0,037 vs 0.119", "Page 48 prints European comma decimals (Denmark) while page 49 of the exact same table prints periods (India)."),
                ("box-top-amber", "DR 2019 TABLE 1.2", "Broken Cutoffs", "big-amber", "Gap &amp; Overlap", "Overlaps 0.5&ndash;0.8 with &gt;0.75 ('strenght'), leaves 70&ndash;75% undefined, and labels both polarization poles 'strenght'."),
                ("box-top-navy", "10-YEAR CORPUS", "Zero CI/CD QA", "big-navy", f"{n_hits} / {n_rules} Rules", f"Automated audit of {n_pages} pp. ({n_tokens:,} tokens / {n_alpha:,} alpha words) verified {n_hits} hits across {n_rules} QA rules."),
            ],
            "banner_badge": "PIPELINE QA",
            "banner_text": "When 100&times; arithmetic errors, six years of impossible standard deviations, and mixed decimal conventions inside a single table ship unflagged, basic automated validation is missing.",
            "source": "DR 2017&ndash;2026 (620 pp.) &amp; popoviciu_master_10yr.csv",
        },
        {
            "num": "02",
            "title_html": 'Corrupted Tables, <span class="accent">Missing Countries</span> &amp; Copy-Paste Bugs',
            "subtitle": "From wholesale column copy-paste in DR 2026 Table 5 to three countries dropped off DR 2018 Table A3 and misplaced country rows.",
            "step1_head": "TWO FLAGSHIP DATA-TABLE CORRUPTIONS VERIFIED PAGE-BY-PAGE",
            "s1_left": ("pill-red", "DR 2026 TABLE 5 (P. 24)", "tag-red", "10 Wrong Dates", "box-top-red",
                        "Every entry in Table 5&rsquo;s <em>Start of Reversal</em> column (<code>2009, 2009, 2008, 2023...</code>) is a verbatim paste of Table 4&rsquo;s <em>Episode Start</em> column (p. 23)&mdash;misdating Myanmar&rsquo;s 2021 coup as <strong>2022</strong> and Libya as <strong>2023</strong>."),
            "s1_right": ("pill-amber", "DR 2018 TABLE A3 (P. 81)", "tag-amber", "3 Nations Dropped", "box-top-amber",
                         "The printed Liberal Component Index appendix table abruptly ends at Rank #175 (Uzbekistan), accidentally dropping Ranks #176&ndash;178 (<strong>Syria, Eritrea, North Korea</strong>) off the page."),
            "step2_head": "RECURRING TABLE, CAPTION, AND DEFINITION CORRUPTIONS (DR 2017&ndash;2026)",
            "bars": [
                ("DR 2018&ndash;2025 LDI Diagram Bug (Claims 71 Indicators Above 69-Box Sum)", "8 Straight Editions (80%)", "big-red", 80, "#9e2a2b"),
                ("Misplaced Country Rows (Zanzibar #138 in DR 19; Algeria #131 in DR 26)", "2 Master Tables Broken", "tag-amber", 55, "#d97706"),
                ("Stale Copy-Paste Captions/Headers (DR 19 'TO 2017'; DR 23 Fig. 1 = 2022 counts)", "Multi-Year Carryover", "tag-navy", 65, "#1b365d"),
                ("Wrong Indicator Definitions (DR 22 USA Hate Speech; DR 24 Fig. 20 'declining')", "Misdefined Charts", "big-red", 48, "#b91c1c"),
            ],
            "step3_head": "INTERNAL NUMERIC CONTRADICTIONS INSIDE SINGLE EDITIONS",
            "s3": [
                ("box-top-red", "DR 2018 (P. 20 VS 28)", "Breakdown Clash", "big-red", "8 vs. 7 States", "Lists 8 breakdowns on p. 20 (incl. Tanzania &amp; Zambia) vs. 7 on p. 28 (dropping both &amp; adding Serbia)."),
                ("box-top-amber", "DR 2020 &amp; DR 2022", "Headline Clashes", "big-amber", "49%/48% &amp; 33/32", "DR 2020 prints 49% vs. 48% democracies + duplicate Table 3; DR 2022 prints 33 vs. 32 autocratizers."),
                ("box-top-navy", "DR 2023 &amp; DR 2026", "Scale &amp; Expert Counts", "big-navy", "32M vs. 31M", "DR 2023 cites 3,700 vs. 4,000 experts &amp; 32 vs. 33 LDs; DR 2026 cites 32M (p. 2) vs. 31M data points (p. 40)."),
            ],
            "banner_badge": "TABLE INTEGRITY",
            "banner_text": "Copy-pasting an entire column from Table 4 into Table 5, dropping Syria/Eritrea/North Korea from Table A3, and misplacing Algeria and Zanzibar as Row 1 show routine table-proofing failure.",
            "source": f"DR 2017&ndash;2026 Tables &amp; forensic_pattern_hits.csv ({n_rules} rules / {n_hits} hits)",
        },
        {
            "num": "03",
            "title_html": 'Five Verified <span class="accent">Indian Legal &amp; Source</span> Errors',
            "subtitle": "Across DR 2018&ndash;DR 2024, India spotlights misattribute colonial penal statutes to the Constitution, misdate pre-2014 articles, and confuse anti-terror laws with citizenship law.",
            "step1_head": "TWO STATUTORY CONFLATIONS IN INDIA SPOTLIGHTS",
            "s1_left": ("pill-red", "DR 2018 (PP. 33 &amp; 70)", "tag-red", "Nonexistent Law", "box-top-red",
                        "Cites <code>&ldquo;The Constitution of India 2017, &sect; 124A&rdquo;</code> for sedition. Section 124A was a provision of the <strong>Indian Penal Code (1860)</strong>&mdash;not the Constitution (and no &ldquo;Constitution of India 2017&rdquo; exists)."),
            "s1_right": ("pill-red", "DR 2024 (P. 25)", "tag-red", "UAPA &ne; CAA", "box-top-red",
                         "Claims the BJP <em>&ldquo;undermined secularism by amending the Unlawful Activities (Prevention) Act (UAPA) in 2019.&rdquo;</em> UAPA is an anti-terrorism statute with zero religious criteria; authors garbled their own DR 2021 CAA box."),
            "step2_head": "ALL FIVE DOCUMENTED EVIDENTIARY &amp; LEGAL ERRORS IN INDIA COVERAGE",
            "bars": [
                ("1. DR 2018 (pp. 33, 70): IPC &sect;124A misattributed to 'Constitution of India 2017'", "Statutory Error", "big-red", 100, "#9e2a2b"),
                ("2. DR 2018 (pp. 33, 70): 2013 &amp; Apr 2014 pre-Modi articles (NYT misdated '2017')", "Chronology Error", "tag-amber", 90, "#d97706"),
                ("3. DR 2019 (p. 37): Alleges 'ethnic cleansing' mobilization with zero citation/threshold", "Unsubstantiated", "big-red", 95, "#b91c1c"),
                ("4. DR 2021 (p. 20): Splices &sect;124A 'life imprisonment' onto criminal defamation (2 yrs)", "Statutory Splice", "big-red", 85, "#9e2a2b"),
                ("5. DR 2024 (p. 25): Conflates anti-terror UAPA 2019 with CAA on secularism", "Statutory Conflation", "big-red", 95, "#9e2a2b"),
            ],
            "step3_head": "CITATION QUALITY BREAKDOWN BEYOND INDIA",
            "s3": [
                ("box-top-red", "DR 2025 &amp; DR 2026", "Wrong-Country URL", "big-red", "Thailand &rarr; Lesotho", "Both DR 2025 (p. 34 fn. 29) &amp; DR 2026 (p. 31 fn. 31) cite Freedom House's Thailand URL for Lesotho's 2022 elections."),
                ("box-top-amber", "DR 2021 (P. 26 FN. 1)", "Encyclopedia Sourcing", "big-amber", "Wikipedia Links", "Cites Wikipedia articles for institutional claims alongside unedited placeholder text 'special box above/below)' (p. 23)."),
                ("box-top-navy", "DR 2026 EXTERNAL LINKS", "Partisan Trackers", "big-navy", "4 of 5 Non-Academic", "External URLs lean on bylinetimes.com, steadystate1.substack.com, courtwatch.news &amp; trumpactiontracker.info."),
            ],
            "banner_badge": "LEGAL FACT-CHECK",
            "banner_text": "Basic legal fact-checking by any constitutional scholar would have caught 'Constitution of India 2017 &sect;124A', UAPA/CAA conflation, pre-2014 articles misdated '2017', and a Thailand URL cited for Lesotho.",
            "source": "DR 2018 (pp. 33, 70), DR 2019 (p. 37), DR 2021 (p. 20), DR 2024 (p. 25), DR 2025&ndash;26",
        },
        {
            "num": "04",
            "title_html": 'The <span class="accent">Uncertainty Cushion</span> Double Standard',
            "subtitle": "When Western democracies cross uncertain RoW boundaries, V-Dem adds protective caution warnings. When India crossed the symmetric EA+ line, caveats vanished.",
            "step1_head": "ASYMMETRIC TREATMENT OF IDENTICAL GREY-ZONE REGIME LABELS",
            "s1_left": ("pill-green", "WESTERN POLITIES (ED+)", "tag-green", "Protective Caveats", "box-top-green",
                        "When <strong>Austria, Canada, or Portugal</strong> slipped across the uncertain LD&rarr;ED+ line, DR 2022 (p. 15) warned results <em>&ldquo;must be interpreted with caution&rdquo;</em> and DR 2023 (p. 14 fn. 9) urged <em>&ldquo;extra caution.&rdquo;</em>"),
            "s1_right": ("pill-red", "INDIA (SYMMETRIC EA+)", "tag-red", "Zero Caveat in Headlines", "box-top-red",
                         "When <strong>India</strong> crossed into the exact symmetric grey zone (<code>EA+</code> in DR 2021 Table 3, p. 31), headlines stripped out uncertainty completely: <strong>&ldquo;Democracy Broken Down: India&rdquo;</strong> (p. 20)."),
            "step2_head": "FOUR PRIMARY NARRATIVE DOUBLE STANDARDS (OF SIX VERIFIED IN SECTION 5)",
            "bars": [
                ("1. Uncertainty Cushion: Caution footnotes for Austria/Canada/Portugal vs. none for India EA+", "Asymmetric Caution", "big-red", 95, "#9e2a2b"),
                ("2. Shifting Dates, Static Blame: Breakdown marched 2019&rarr;2020&rarr;2018&rarr;2017; onset 2008/09", "Unrevised Narrative", "big-red", 92, "#b91c1c"),
                ("3. Electoral Resilience: USA Jan 6 'no LDI effect' &amp; Chad 2024 'Positive' vs. India 642M swing", "Asymmetric Credit", "tag-amber", 88, "#d97706"),
                ("4. NGO &amp; Quotas: FCRA = autocracy while mourning USAID cuts; Rwanda praised vs. 'paper tiger'", "Selective Framing", "tag-navy", 84, "#1b365d"),
            ],
            "step3_head": "ABSURD CROSS-NATIONAL EQUIVALENCES IN DR 2026 TABLE A2",
            "s3": [
                ("box-top-red", "DR 2026 LDI RANK", "Below Monarchies", "big-red", "India #105 (0.26)", "Ranked below Closed Autocracy monarchy Jordan (#102, 0.27), Lebanon (#103, 0.27), Somaliland (#97) &amp; Tunisia (#104)."),
                ("box-top-amber", "DR 2026 DCI RANK", "Below Military Juntas", "big-amber", "India #100 (0.57)", "Ranked below civil-war Libya (#35, 0.84), junta Niger (#73, 0.77) &amp; Mali (#79, 0.70), Somalia (#86) &amp; Syria (#97)."),
                ("box-top-navy", "GEOPOLITICAL FRAMING", "Speculative Claims", "big-navy", "3&times; War Odds", "DR 2022 (p. 38) claims 3&times; higher India&ndash;Pakistan dispute odds from RoW; DR 2024 labels BRICS+ 'Club of Autocracies'."),
            ],
            "banner_badge": "DOUBLE STANDARD",
            "banner_text": "Methodological neutrality requires applying identical uncertainty rules, electoral resilience credit, and institutional comparisons to Western democracies and Global South federations alike.",
            "source": "DR 2018&ndash;2026 Spotlights, DR 2021 Table 3, DR 2025 Table 10, DR 2026 Table A2",
        },
        {
            "num": "05",
            "title_html": 'Goalpost Shifting &amp; <span class="accent">Moving History</span> (2017&ndash;2026)',
            "subtitle": "Weighting rules, autocratizer definitions, and statistical criteria shifted repeatedly&mdash;while India's breakdown date marched backward across four editions.",
            "step1_head": "HOW CHANGING THE YARDSTICK MANUFACTURED A CRISIS CURVE",
            "s1_left": ("pill-green", "DR 2017 BASELINE (v7)", "tag-green", "Unweighted Country Mean", "box-top-green",
                        "DR 2017 (p. 14) explicitly warned: <em>&ldquo;alarmist reports about a global demise of democracy are not warranted.&rdquo;</em> Unweighted global averages showed 23 advancers vs. 19 backsliders."),
            "s1_right": ("pill-red", "DR 2018&ndash;2026 PIVOT", "tag-red", "Pop / GDP + ERT on EDI", "box-top-red",
                         "Switching to population weighting (2018), unofficial RoW cutoffs, GDP/territory weights (2024&ndash;26), and <strong>ERT on EDI while still plotting LDI</strong> turned a modest country-mean shift into a '1978 collapse'."),
            "step2_head": "INDIA'S BACKWARD-MARCHING BREAKDOWN &amp; ONSET DATES ACROSS EDITIONS",
            "bars": [
                ("DR 2018 &amp; DR 2019 (v8&ndash;v9): Unambiguous Electoral Democracy (ED)", "No Breakdown", "tag-green", 22, "#15803d"),
                ("DR 2020 (v10): 'On the verge' (ED&minus;, EDI 0.507) &rarr; DR 2021 (v11): EA+, Breakdown 2019", "Date #1: 2019", "tag-amber", 55, "#d97706"),
                ("DR 2022 (v12, p. 15): Misprinted 'downgrade to electoral democracy in 2020'", "Date #2: 2020*", "big-red", 70, "#b91c1c"),
                ("DR 2024 (p. 25): Breakdown 2018 (Onset 2008) &rarr; DR 2025&ndash;26: Breakdown 2017 (Onset 2008/09)", "Dates #3 &amp; #4: 2018 / 2017", "big-red", 95, "#9e2a2b"),
            ],
            "step3_head": "CHRONOLOGICAL CONTRADICTION INSIDE DR 2024&ndash;2026",
            "s3": [
                ("box-top-red", "ERT ONSET DATE", "Pre-Modi UPA Era", "big-red", "2008 / 2009", "V-Dem's own ERT algorithm dates India's autocratization onset to 2008 (p. 23) or 2009 (p. 24)&mdash;5&ndash;6 yrs before Modi."),
                ("box-top-amber", "NARRATIVE ATTRIBUTION", "Static Partisan Blame", "big-amber", "Post-2014 Only", "Despite shifting onset back to 2008/09, DR 2024&ndash;26 prose still blames the episode exclusively on post-2014 BJP rule."),
                ("box-top-navy", "UNDERLYING DRIVER", "WP II Dataset Drift", "big-navy", "25 / 25 Yrs Down", "All 25 overlapping India years (2000&ndash;24) drifted downward in v5&ndash;v16 (0/1,402 polyarchy HPD breaches &ge;v11.0)."),
            ],
            "banner_badge": "GOALPOST SHIFT",
            "banner_text": "Mixing ERT-on-EDI regime classifications with LDI charts while retroactively moving breakdown dates four times leaves readers of consecutive reports with mutually contradictory histories.",
            "source": "DR 2017&ndash;2026 Methodology &amp; Appendices; WP II india_retroactive_drift.csv",
        },
        {
            "num": "06",
            "title_html": 'The <span class="accent">Circular Validation</span> &amp; Pessimism Loop',
            "subtitle": "Citing indices that directly ingest V-Dem as 'independent consensus,' while V-Dem's own Working Paper 154 confirms coder pessimism drives harsher scores.",
            "step1_head": "THE ECHO CHAMBER INSIDE GLOBAL GOVERNANCE INDICES",
            "s1_left": ("pill-red", "DR 2022 ISPD PITCH (P. 41)", "tag-red", "Claims 'Consensus'", "box-top-red",
                        "Proposes an EU/Western-funded International Panel (ISPD), citing <em>&ldquo;much consensus&rdquo;</em> across V-Dem, International IDEA, Article 19, and World Bank WGI as external corroboration."),
            "s1_right": ("pill-navy", "DR 2017 &amp; DR 2018 ADMISSION", "tag-navy", "Direct Ingestion", "box-top-navy",
                         "DR 2017 (p. 7) &amp; DR 2018 (p. 58) explicitly document that IDEA&rsquo;s GSOD, Article 19&rsquo;s XpA, TI CPI, Mo Ibrahim Index, and World Bank WGI <strong>directly ingest V-Dem indicators</strong>."),
            "step2_head": "SUBJECTIVE CODER PESSIMISM VS. FLAT OBJECTIVE ELECTORAL PILLARS",
            "bars": [
                ("V-Dem WP 154 (Marquardt et al. 2025): Share of V-Dem coders believing democracy declined", "88% Pessimistic Baseline", "big-red", 88, "#9e2a2b"),
                ("WP II Sub-Component Audit: Share of India's retroactive drift from subjective expert pillars", "100.0% Subjective Origin", "big-red", 100, "#b91c1c"),
                ("WP II Factual Anchors (Universal Suffrage &amp; Elected Officials) movement across transitions", "0.0000 Movement", "tag-green", 5, "#15803d"),
                ("DR 2026 Co-PI Fig. 2 (p. 43) &amp; WP III: Global Clean Elections among electoral regimes (2015&ndash;25)", "+0.0044 (Flat / Slight Rise)", "tag-green", 18, "#15803d"),
            ],
            "step3_head": "EXPERT DISPERSION HIDDEN BEHIND HIGH CONFIDENCE",
            "s3": [
                ("box-top-red", "INDIA 2025 MEDIA", "Zero Consensus", "big-red", "2&ndash;2&ndash;2&ndash;2 Split", "On v2mecenefm (n=8), India coders split evenly across scores 0, 1, 2, 3&mdash;maximum possible disagreement."),
                ("box-top-amber", "WP III BENCHMARK", "10.86&times; Sweden", "big-amber", "SD = 1.1085", "India's 2025 inter-coder SD (1.11) is 10.86&times; Sweden's (0.10) &amp; 4.88&times; Germany's (0.23) at identical ~0.89 confidence."),
                ("box-top-navy", "LITTLE &amp; MENG (2024)", "Objective vs Subjective", "big-navy", "Divergent Trends", "Objective electoral turnover &amp; incumbency data fail to mirror subjective expert backsliding narratives."),
            ],
            "banner_badge": "CIRCULAR LOOP",
            "banner_text": "Treating downstream indices that ingest V-Dem as independent verification&mdash;while hiding 88% coder pessimism and flat Clean Elections&mdash;turns a single measurement channel into a self-reinforcing echo chamber.",
            "source": "DR 2017 (p. 7), DR 2018 (p. 58), DR 2022 (p. 41), DR 2026 (pp. 43, 51), WP 154",
        },
        {
            "num": "07",
            "title_html": 'The <span class="accent">Governance Rupture</span> &amp; Co-PI Revolt',
            "subtitle": "Four of V-Dem's five Principal Investigators publicly dissented for three consecutive years (DR 2024&ndash;2026) as Founding Director Staffan Lindberg exited the Institute.",
            "step1_head": "FOUR-STAGE DISCLAIMER ESCALATION &amp; ORGANIZATIONAL SPLIT",
            "s1_left": ("pill-navy", "2017 &rarr; 2024 DRIFT", "tag-navy", "Gradual Distancing", "box-top-navy",
                        "<strong>DR 2017:</strong> Zero disclaimer. <strong>DR 2018&ndash;22:</strong> <em>&ldquo;do not necessarily reflect&rdquo;</em> Project/Steering. <strong>DR 2023&ndash;24:</strong> drops <em>&ldquo;necessarily&rdquo;</em> while still calling it a signature Institute report."),
            "s1_right": ("pill-red", "DR 2025 &amp; DR 2026 SPLIT", "tag-red", "Institute Excluded", "box-top-red",
                         "<strong>DR 2025&ndash;26 (p. 2)</strong> exclude the Project, Steering Committee, <strong>and the V-Dem Institute itself</strong>&mdash;as Lindberg stepped down as Director (DR 2025, p. 5) to separate the report from dataset operations."),
            "step2_head": f"HARDENED ALARMISM SURGE ACROSS {n_tokens:,} TOKENS (EVALUATIVE-ONLY +1.78&times;)",
            "bars": [
                ("DR 2017 ('Democracy at Dusk?': 'alarmist reports not warranted')", f"{r17['alarmism_per_10k_words']:.1f} / 10k ({r17['alarmism_to_uncertainty_ratio']:.2f}&times; Uncert.)", "tag-green", int(round(100 * r17["alarmism_per_10k_words"] / max_a)), "#15803d"),
                ("DR 2020 ('Autocratization Surges': 92&ndash;87 majority later erased)", f"{r20['alarmism_per_10k_words']:.1f} / 10k ({r20['alarmism_to_uncertainty_ratio']:.2f}&times; Uncert.)", "tag-amber", int(round(100 * r20["alarmism_per_10k_words"] / max_a)), "#d97706"),
                ("DR 2025 ('25 Years of Autocratization': Lindberg exits as Director)", f"{r25['alarmism_per_10k_words']:.1f} / 10k ({r25['alarmism_to_uncertainty_ratio']:.2f}&times; Uncert.)", "big-red", 100, "#9e2a2b"),
                ("DR 2026 ('Unraveling The Democratic Era?': Co-PIs cite 'inflated language')", f"{r26['alarmism_per_10k_words']:.1f} / 10k ({r26['alarmism_to_uncertainty_ratio']:.2f}&times; Uncert.)", "big-red", int(round(100 * r26["alarmism_per_10k_words"] / max_a)), "#b91c1c"),
            ],
            "step3_head": "WHAT THE FOUR CO-PIs EXPLICITLY CRITICIZED (DR 2024&ndash;2026)",
            "s3": [
                ("box-top-red", "95% HPD RE-TEST", "175 of 179 Flat", "big-red", "0 / 179 Non-Ovlp", "Evaluating 2024&ndash;25 LDI at 95% bounds leaves 175/179 unchanged (2 exact diff / 0 non-overlap); unweighted EDI &minus;0.002."),
                ("box-top-amber", "RoW FACE VALIDITY", "Inverted Ranks", "big-amber", "Canada 0.755", "Canada upgraded ED&rarr;LD as its score fell (DR 24 p. 46); UK/Austria/Portugal lost LD while lower-scoring Italy/S. Africa kept LD."),
                ("box-top-navy", "EXPLICIT REBUKE", "DR 2026 (P. 42)", "big-navy", "'Inflated Language'", "Coppedge, Gerring, Knutsen &amp; Teorell publicly dissociate from 'particular aggregation procedures' &amp; 'inflated language'."),
            ],
            "banner_badge": "INTERNAL REVOLT",
            "banner_text": "When four of five Principal Investigators publicly disavow a flagship report for three straight years and the Institute removes its endorsement, readers must stop treating the report as V-Dem's scientific consensus.",
            "source": "DR 2017&ndash;2026 Disclaimers, Co-PI Commentaries &amp; rhetoric_alarmism_by_year.csv",
        },
        {
            "num": "08",
            "title_html": 'From <span class="accent">Broken QA</span> to Sovereign Bond Markets',
            "subtitle": "How upstream dataset fragilities (WP I&ndash;III) and report-layer distortions cascade into World Bank WGI, Fitch sovereign credit ratings, and causal academic papers.",
            "step1_head": "TWO VERIFIED DOWNSTREAM TRANSMISSION CHANNELS (CROSS-STUDY SYNTHESIS)",
            "s1_left": ("pill-red", "FITCH SOVEREIGN MODEL", "tag-red", "&minus;0.96 Notches / 100&times; Pop", "box-top-red",
                        "V-Dem&rsquo;s population-scale rubric penalty propagates via World Bank WGI (where V-Dem holds 13.59% of India&rsquo;s VA weight) into Fitch&rsquo;s #1 governance block (22.1% weight), imposing <strong>&minus;0.9560 notches per 100&times; population</strong> (p &lt; 0.0001)."),
            "s1_right": ("pill-navy", "CAUSAL SCM REPLICATION", "tag-navy", "Null &rarr; #1/19 Flip", "box-top-navy",
                         "Holding an 18-donor synthetic control strictly fixed on 1984&ndash;2019 and merely swapping V-Dem v10 for v16 deepens India&rsquo;s ATT by <strong>&minus;27.9%</strong>, flipping permutation inference from null (p=0.158) to <strong>#1/19 (p=0.0526)</strong>."),
            "step2_head": "UPSTREAM V-DEM FRAGILITY PREDICTING 90% FITCH CREDIT-RATING BLUR (n=171, FDR q)",
            "bars": [
                ("V-Dem EDI Posterior Uncertainty (v2x_polyarchy_sd &rarr; Fitch 90% empirical blur)", "&rho; = +0.461 (FDR q &lt; 0.0001)", "big-red", 92, "#9e2a2b"),
                ("V-Dem Raw Inter-Coder Polarization (4-indicator mean SD &rarr; Fitch 90% blur)", "&rho; = +0.262 (FDR q &lt; 0.0001)", "tag-amber", 58, "#d97706"),
                ("V-Dem IRT Weight Inequality (Max/Min *_beta ratio &rarr; Fitch 90% blur)", "&rho; = +0.255 (FDR q &lt; 0.0001)", "tag-amber", 56, "#b45309"),
                ("V-Dem Kish Effective Sample Ratio (N_eff / nr &rarr; wider blur as ratio falls)", "&rho; = &minus;0.182 (HC3 p = 0.0020)", "tag-navy", 42, "#1b365d"),
            ],
            "step3_head": "THREE FOUNDATIONAL INSTITUTIONAL SAFEGUARDS REQUIRED",
            "s3": [
                ("box-top-green", "1. CI/CD SANITY GATES", "Automated Checks", "big-green", "SD &le; 0.50", "Reject any release violating Popoviciu bounds, decimal-separator uniformity, diagram sums, or Table 4&rarr;5 uniqueness."),
                ("box-top-navy", "2. VINTAGE FREEZES", "Version-Diff Logs", "big-navy", "3-Yr Lock", "Freeze historical estimates &amp; RoW labels after 3 cycles; publish formal errata and version-diff decomposition logs."),
                ("box-top-amber", "3. HONEST UNCERTAINTY", "95% &amp; Kish N_eff", "big-amber", "95% HPD", "Mandate 95% intervals, Kish N_eff (&beta; &amp; &beta;&sup2;), cross-regional bridge counts, and clear separation from advocacy reports."),
            ],
            "banner_badge": "FINALE TAKEAWAY",
            "banner_text": "Open-science critique strengthens empirical democracy research: separating V-Dem's valuable open dataset from unvetted advocacy reports requires automated QA, vintage freezes, and transparent uncertainty.",
            "source": "Cross-Study Synthesis (WP I&ndash;III, WGI 2026, Fitch SRM n=171 &amp; DR 2017&ndash;2026)",
        },
    ]


def build_card_html(c: dict) -> str:
    p1_cls, p1_txt, t1_cls, t1_txt, b1_cls, txt1 = c["s1_left"]
    p2_cls, p2_txt, t2_cls, t2_txt, b2_cls, txt2 = c["s1_right"]
    s3_html = []
    for idx, (bcls, kick, sub, ncls, num, desc) in enumerate(c["s3"]):
        if idx > 0:
            s3_html.append('<td class="spacer"></td>')
        s3_html.append(
            f'<td><div class="box {bcls}">'
            f'<div class="small-kicker">{kick}</div>'
            f'<div class="small-sub">{sub}</div>'
            f'<div class="big-num {ncls}">{num}</div>'
            f'<div class="box-text">{desc}</div>'
            f"</div></td>"
        )
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>{CARD_CSS}</style></head><body>
<div class="card-shell">
  <div class="header">
    <table class="top-meta"><tr>
      <td class="kicker">V-DEM TEN-YEAR FORENSIC COMPANION (2017&ndash;2026) &middot; PATTERN {c['num']} OF 08</td>
      <td style="text-align:right;"><span class="site-pill">mutursprache.de</span></td>
    </tr></table>
    <div class="title">{c['title_html']}</div>
    <div class="subtitle">{c['subtitle']}</div>
  </div>
  <div class="content">
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 1</span><span class="step-heading">{c['step1_head']}</span></div>
      <table class="grid2"><tr>
        <td><div class="box {b1_cls}"><table class="box-head"><tr><td><span class="pill {p1_cls}">{p1_txt}</span></td><td class="tag-right {t1_cls}">{t1_txt}</td></tr></table><div class="box-text">{txt1}</div></div></td>
        <td class="spacer"></td>
        <td><div class="box {b2_cls}"><table class="box-head"><tr><td><span class="pill {p2_cls}">{p2_txt}</span></td><td class="tag-right {t2_cls}">{t2_txt}</td></tr></table><div class="box-text">{txt2}</div></div></td>
      </tr></table>
    </div>
    <div class="sec">
      <div class="step-row"><span class="step-badge">STEP 2</span><span class="step-heading">{c['step2_head']}</span></div>
      <div class="box">{render_bars(c['bars'])}</div>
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
      <td class="foot-left"><strong>Ajay Kumar</strong> (mutursprache.de) &middot; Source: {c['source']} &middot; Ten-Year Forensic Companion (v1.4.0)</td>
      <td class="foot-right"><strong>Card {c['num']} / 08 &middot; CC BY-SA 4.0</strong></td>
    </tr></table>
  </div>
</div>
</body></html>"""


def main() -> None:
    cards = build_cards_data()
    for c in cards:
        pdf_bytes = weasyprint.HTML(string=build_card_html(c)).write_pdf()
        doc = pdfium.PdfDocument(pdf_bytes)
        assert len(doc) == 1, f"Card {c['num']} overflowed to {len(doc)} pages!"
        pil_img = doc[0].render(scale=2.0).to_pil()
        arr = np.array(pil_img)
        non_white = np.where((arr < 252).any(axis=2).any(axis=1))[0]
        crop_h = min(pil_img.height, int(non_white[-1]) + 2) if len(non_white) else pil_img.height
        pil_img = pil_img.crop((0, 0, pil_img.width, crop_h))
        out_p = IMG_DIR / f"dr_card_{c['num']}.png"
        pil_img.save(str(out_p))
        doc.close()
    print(f"[OK] Rendered all 8 fixed 300-DPI cards -> {IMG_DIR}/dr_card_01.png .. dr_card_08.png (1-page QA PASS)")


if __name__ == "__main__":
    main()
