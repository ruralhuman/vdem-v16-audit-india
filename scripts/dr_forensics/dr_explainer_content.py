#!/usr/bin/env python3
"""
Shared Plain-English Explainers (Everyday Analogies, What It Really Means, Why It Matters)
for the 6 Main Figures and 8 Forensic Pattern Cards of the Ten-Year Forensic Companion (v1.4.0).
"""
from __future__ import annotations

FIGURE_EXPLAINERS = [
    {
        "num": 1,
        "file": "fig1_rhetoric_and_defects.png",
        "title": "Figure 1: Ten-Year Rhetorical Escalation, India Focus, & Verified QA Defect Density (DR 2017–2026)",
        "analogy": (
            "<b>The Smoke Alarm Sensitivity Knob Metaphor:</b> Imagine a building whose fire alarm goes off "
            "six times louder every year—not because six times as many rooms caught fire, but because someone "
            "kept turning the sensitivity dial higher while skipping the annual battery and wiring inspection. "
            "Panel A tracks how loud the siren got; Panel B tracks the wiring errors piling up in the manual."
        ),
        "how_to_read": (
            "Panel A tracks three lines across ten annual reports (2017–2026): dark navy bars measure headline "
            "crisis vocabulary per 10,000 words, the dashed amber line strips out running headers and technical "
            "stems (<i>autocratiz*</i>/<i>backslid*</i>) to isolate pure evaluative drama, and the crimson diamond "
            "line shows the ratio of crisis words to statistical uncertainty words. The shaded gray zone marks "
            "2024–2026, when four of V-Dem's five Principal Investigators began publishing formal dissenting notes. "
            "Panel B pairs how often each report mentions India (teal bars, 328 India/Indian mentions total) against programmatically "
            "verified quality-control failures (amber bars, 71 total hits across 43 rules)."
        ),
        "what_it_means": (
            "In 2017, V-Dem's own report warned that alarmist claims of democratic collapse were unwarranted "
            "(18.4 crisis words per 10,000; ratio 2.43×). By 2025–2026, crisis density surged more than sixfold "
            "(112.3 and 97.9 per 10,000; ratio 11.83×)—and even after removing technical terms, pure evaluative "
            "drama still jumped 1.78×. At the exact same moment, verified editorial and mathematical errors "
            "peaked in DR 2026 (15 hits)."
        ),
        "why_it_matters": (
            "Journalists and policymakers read V-Dem's annual reports as sober scientific bulletins. Seeing crisis "
            "language surge alongside rising factual errors—and triggering an unprecedented revolt by four of "
            "V-Dem's five founding Principal Investigators—signals that advocacy framing overtook quality control."
        ),
    },
    {
        "num": 2,
        "file": "fig2_popoviciu_six_year_bug.png",
        "title": "Figure 2: Six-Year Popoviciu Bound Violation & Mixed Separators in Master Tables (DR 2017–2026)",
        "analogy": (
            "<b>The 125% Rain Forecast Metaphor:</b> By a basic theorem of probability (Popoviciu's inequality, "
            "1935), any score locked between 0.00 and 1.00 can never have a standard deviation larger than 0.500—"
            "even in the most extreme mathematically conceivable split. Printing 0.648 on a [0, 1] index is like "
            "a national weather service forecasting a 125% chance of rain every single day for six straight years."
        ),
        "how_to_read": (
            "The horizontal dashed crimson line at 0.50 marks the absolute mathematical ceiling for any [0, 1] "
            "index; anything inside the pink shaded region above 0.50 is mathematically impossible. The navy line "
            "(Denmark) and amber line (India) trace the exact Deliberative Component Index standard deviations "
            "(DCI SD) printed in V-Dem's master appendix tables from DR 2017 through DR 2026."
        ),
        "what_it_means": (
            "In DR 2017–2018, the printed SDs were completely normal (0.016–0.150). From DR 2019 through DR 2024, "
            "they shot straight into the impossible zone (0.603–0.648 for Denmark and India; 100% of all 179 "
            "countries and 113,523 historical CSV cells). In DR 2025, the values dropped overnight back to "
            "0.034–0.114 with zero public errata—and in DR 2026 Table A2, page 48 printed Denmark with a European "
            "comma (<code>0,037</code>) while page 49 of the exact same table printed India with a period (<code>0.119</code>)."
        ),
        "why_it_matters": (
            "If an impossible number survived unchecked in 100% of countries across six flagship editions—and was "
            "fixed silently without an erratum—then V-Dem's production pipeline lacked even the most basic automated "
            "sanity gate, and printed uncertainty columns were never checked by editors or media readers."
        ),
    },
    {
        "num": 3,
        "file": "fig3_india_shrinking_tape_measure.png",
        "title": "Figure 3: The Shrinking Tape Measure — Dataset Revisions vs. Report Narratives for India",
        "analogy": (
            "<b>The Shrinking Tape Measure Metaphor:</b> Imagine writing down your height from ten years ago, "
            "and then trimming a quarter-inch off your tape measure every spring and quietly overwriting the old "
            "notebook. Nothing about your past changed, yet every year your history shrinks—and the year you "
            "supposedly crossed a height threshold marches backward in time."
        ),
        "how_to_read": (
            "Panel A holds fixed past calendar years (2000–2025) steady and compares India's Electoral Democracy "
            "score as originally published (dashed teal line) against its latest v16 score (solid navy line); "
            "the pink shaded band shows that all 25 overlapping past years were revised downward. Panel B plots "
            "the scores printed in each year's Democracy Report (2017–2026) along with callout boxes showing the "
            "exact 'breakdown' and 'onset' years printed in each edition."
        ),
        "what_it_means": (
            "Because V-Dem re-estimates history downward every March without locking past vintages, consecutive "
            "reports handed readers four contradictory dates for India's democratic breakdown: 'on the verge' in "
            "DR 2020, 2019 in DR 2021, a misprinted 'downgrade to electoral democracy in 2020' in DR 2022, 2018 "
            "in DR 2024, and 2017 in DR 2025–2026—while pushing episode onset back to 2008/2009 (5–6 years before "
            "Narendra Modi took office) without updating the partisan explanation."
        ),
        "why_it_matters": (
            "Historical benchmarks cannot serve as scientific baselines if they drift downward every release "
            "without changelogs. When the same institution prints four different breakdown dates across five "
            "editions, headlines reflect whichever software release a reader downloaded rather than fixed events."
        ),
    },
    {
        "num": 4,
        "file": "fig4_forensic_matrix_10yr.png",
        "title": "Figure 4: Ten-Year Forensic Audit Matrix Across 12 Defect & Governance Categories (DR 2017–2026)",
        "analogy": (
            "<b>The Restaurant Health-Inspection Scorecard Metaphor:</b> One smudge on a menu is an honest typo; "
            "finding red inspection flags across every single kitchen station—broken thermometers, mislabeled "
            "ingredients, missing pages, and copied expiry dates—for ten years straight tells you the problem is "
            "systemic, not accidental."
        ),
        "how_to_read": (
            "Each column represents one annual V-Dem Democracy Report from DR '17 on the left to DR '26 on the "
            "right. Each row represents one of twelve verified defect or governance categories. A crimson square "
            "('×') marks a programmatically or documentarily verified defect in that edition; a dark navy square "
            "('D') marks a formal dissenting essay by four of V-Dem's five Principal Investigators."
        ),
        "what_it_means": (
            "Quality-control failures are not isolated to a single rushed edition. The 69-vs.-71 indicator diagram "
            "error ran for 8 straight years; impossible Popoviciu SDs ran for 6 straight years; copy-edited typos "
            "appeared in all 10 editions; and DR 2026 hit the worst concentration of failures—simultaneously "
            "deleting the Methodology section, printing two 100× decimal errors, copy-pasting Table 4 into Table 5, "
            "and drawing a third consecutive Co-PI dissent."
        ),
        "why_it_matters": (
            "Visualizing all twelve categories side-by-side disproves the claim that critics are nitpicking a "
            "single typo. It documents a decade-long structural gap between V-Dem's academic data reputation and "
            "the unvetted production pipeline behind its flagship reports."
        ),
    },
    {
        "num": 5,
        "file": "fig5_india_peers_uncertainty_band.png",
        "title": "Figure 5: Statistical Photo-Finish Around India (EDI Ranks #85–#115, V-Dem v16 / 2025)",
        "analogy": (
            "<b>The Blurry Marathon Finish-Line Camera Metaphor:</b> Imagine 26 runners crossing a finish line in "
            "a tight cluster while the official camera is badly out of focus. You cannot honestly tell who placed "
            "92nd and who placed 119th—yet the race organizers ignore the blur and blast out a press release "
            "declaring exact finish places down to the single digit."
        ),
        "how_to_read": (
            "Each horizontal bar shows one country's 2025 Electoral Democracy score (center dot) and V-Dem's own "
            "68% uncertainty range (horizontal whisker) for Ranks #85 through #115. India (#106) is highlighted in "
            "crimson, with a pink vertical band marking India's exact uncertainty range [0.333, 0.422]. Any country "
            "whose horizontal bar touches the pink band is statistically tied with India under V-Dem's own math. "
            "The dashed navy vertical line at 0.50 marks V-Dem's binary 'Democracy vs. Autocracy' cliff."
        ),
        "what_it_means": (
            "India (#106) statistically overlaps 25 other countries stretching from #92 Sierra Leone, #93 Mexico, "
            "#95 Indonesia, and #99 Hungary all the way down to #119 Serbia. Meanwhile, twelve nations straddle "
            "the 0.50 regime line—including three labeled 'Democracies' (#85 Fiji, #86 Nigeria, #87 Malaysia) "
            "whose uncertainty bars dip well below 0.50."
        ),
        "why_it_matters": (
            "Publishing deterministic integer ranks ('India falls to #106') turns a 28-rank statistical tie into "
            "artificial precision. Replacing integer league tables with transparent uncertainty tiers would stop "
            "headlines from treating statistical noise as hard fact."
        ),
    },
    {
        "num": 6,
        "file": "fig6_downstream_credit_noise_propagation.png",
        "title": "Figure 6: Downstream Propagation — V-Dem Coder Fragility Predicts Sovereign Credit Blur (n = 171)",
        "analogy": (
            "<b>The Wobbly Ruler Wired Into a Bank's Mortgage Calculator Metaphor:</b> If a home-appraisal score "
            "starts with five arguing inspectors using an uncalibrated ruler, you might assume the error stays "
            "harmlessly inside an academic notebook. This chart proves the wobble travels straight through the "
            "World Bank into the bond-market spreadsheets that price national borrowing costs."
        ),
        "how_to_read": (
            "Each horizontal bar measures the correlation across 171 sovereign nations between an upstream V-Dem "
            "measurement-fragility metric and the empirical 90% uncertainty band of Fitch's Sovereign Rating Model "
            "(SRM). Crimson bars to the right mean greater V-Dem dispersion or weight inequality predicts wider "
            "sovereign credit-rating blur; teal bars to the left mean lower effective coder counts predict wider "
            "blur. Every parenthetical <i>FDR q</i> value corrects for multiple testing."
        ),
        "what_it_means": (
            "Higher V-Dem posterior uncertainty (+0.461, <i>q</i> &lt; 0.001), higher raw disagreement among "
            "V-Dem's country experts (+0.262, <i>q</i> &lt; 0.001), wider IRT weight inequality between loudest "
            "and quietest coders (+0.255, <i>q</i> &lt; 0.001), and collapsing Kish effective sample ratios "
            "(&minus;0.182, <i>q</i> = 0.014) all significantly predict noisier sovereign credit evaluations—"
            "even after controlling for GDP per capita, population, and world region."
        ),
        "why_it_matters": (
            "V-Dem's methodological flaws are not merely academic debates. Because World Bank WGI ingests V-Dem "
            "and sovereign rating agencies anchor their governance pillar on WGI, upstream coder polarization and "
            "thin panels propagate directly into real-world borrowing risk and capital allocation."
        ),
    },
]

PATTERN_EXPLAINERS = [
    {
        "num": "01",
        "card": "dr_card_01.png",
        "name": "The 100× Decimal & Bounds Failures",
        "metaphor_title": "The Missing-Zero Invoice & 125% Rain Forecast",
        "metaphor": (
            "Imagine receiving a bill where 0.5% tax was accidentally typed as 0.005% (off by a factor of 100), "
            "paired with a weather chart forecasting a 125% chance of rain every day for six years, and a price "
            "list that uses European commas on the left page and American decimal points on the right page. You "
            "don't need an advanced degree to know nobody ran a basic automated check before hitting print."
        ),
        "what_it_means": (
            "Across DR 2019–2024, V-Dem's official CSVs and appendix tables printed standard deviations of "
            "0.596–0.74 on a [0, 1] index—violating Popoviciu's mathematical ceiling of 0.500 across 100% of "
            "countries—before fixing it silently in DR 2025 with zero errata. Separately, both DR 2021 (fn. 32) "
            "and DR 2026 (pp. 19, 28) dropped a factor of 100 when converting decimals to percentages, and DR 2026 "
            "Table A2 mixed comma decimals (p. 48) and period decimals (p. 49) inside the same table."
        ),
        "facts": [
            "<b>Two independent 100× math errors:</b> DR 2026 twice calls 40M/8B people '0.005%' (actual: 0.5%); DR 2021 calls a 0.011 LDI shift '0.01%' (actual: 1.1 pp).",
            "<b>Six years of impossible error bars:</b> 179/179 nations (113,523 CSV cells) exceeded Popoviciu's 0.500 max across DR 2019–2024, fixed silently in DR 2025.",
            "<b>Mixed separators in one table:</b> DR 2026 Table A2 prints Denmark as <code>0,037</code> (p. 48) and India as <code>0.119</code> (p. 49), confirming manual assembly.",
        ],
        "why_it_matters": (
            "Automated pre-release sanity checks take ten lines of code to write. Their absence across a decade "
            "proves that flagship global rankings were shipped without basic mathematical verification."
        ),
    },
    {
        "num": "02",
        "card": "dr_card_02.png",
        "name": "Corrupted Tables, Missing Countries & Copy-Paste Bugs",
        "metaphor_title": "The Cut-Off Phonebook & Copy-Pasted Spreadsheet",
        "metaphor": (
            "Imagine publishing a global directory that accidentally chops off the last three countries at the "
            "bottom of the page, drops Algeria onto Row 1 above Bosnia by mistake, and copies the 'Start Date' "
            "column from Table 4 straight into the 'Reversal Date' column of Table 5 so every single country gets "
            "someone else's history."
        ),
        "what_it_means": (
            "Programmatic verification across all 620 pages shows that table corruption was not a one-time slip. "
            "DR 2018 Table A3 dropped Ranks 176–178 (Syria, Eritrea, North Korea); DR 2019 and DR 2026 misplaced "
            "Zanzibar and Algeria as Row 1; eight straight editions claimed 71 LDI indicators above a diagram "
            "summing to 69; and DR 2026 Table 5 copied all ten dates verbatim from Table 4."
        ),
        "facts": [
            "<b>Wholesale Table 4→5 paste (DR 2026, p. 24):</b> All 10 'Start of Reversal' dates belong to unrelated countries in Table 4 (misdating Myanmar's 2021 coup as 2022 and Libya as 2023).",
            "<b>Three nations silently dropped (DR 2018, p. 81):</b> Table A3 ends at Rank #175 Uzbekistan, truncating Syria, Eritrea, and North Korea off the printed page.",
            "<b>Internal self-contradictions:</b> Same-edition clashes include 8 vs. 7 breakdowns (DR 18), 49% vs. 48% democracies (DR 20), 33 vs. 32 autocratizers (DR 22), and 32M vs. 31M data points (DR 26).",
        ],
        "why_it_matters": (
            "Tables are the primary reference artifact journalists and researchers cite. Uncaught column swaps, "
            "dropped countries, and contradictory headline counts erode trust in the entire document."
        ),
    },
    {
        "num": "03",
        "card": "dr_card_03.png",
        "name": "Five Verified Indian Legal & Source Errors",
        "metaphor_title": "Citing a Law That Doesn't Exist & Checking Thailand's Receipt for Lesotho",
        "metaphor": (
            "Imagine a courtroom brief accusing a defendant under 'Article 124A of the 2017 Constitution' when no "
            "such constitution exists, attaching a 2013 newspaper clipping mislabeled '2017' as proof of events "
            "after 2014, confusing an anti-terror statute with citizenship law, and attaching Thailand's web link "
            "as proof of an election in southern Africa."
        ),
        "what_it_means": (
            "Because India accounts for nearly one-fifth of humanity, V-Dem's India spotlight boxes carry massive "
            "diplomatic and media weight. Yet legal verification exposes five basic statutory and sourcing errors "
            "across DR 2018–2024—paired with broader citation drift where DR 2025 and DR 2026 both cite Thailand's "
            "Freedom House URL for Lesotho and DR 2026 leans on activist Substacks and trackers."
        ),
        "facts": [
            "<b>Three Indian statutory errors:</b> IPC §124A misattributed to 'Constitution of India 2017' (DR 18); sedition life imprisonment spliced onto defamation (DR 21); anti-terror UAPA conflated with CAA on secularism (DR 24).",
            "<b>Pre-inauguration chronology & unverified extreme claims:</b> DR 2018 cites 2013 and Apr 2014 articles (NYT misdated '2017') to fault post-May 2014 rule; DR 2019 alleges 'ethnic cleansing' mobilization with zero event citation.",
            "<b>Broken citations beyond India:</b> Both DR 2025 (fn. 29) and DR 2026 (fn. 31) cite Thailand's Freedom House URL for Lesotho; 4 of 5 external links in DR 2026 point to partisan Substacks/trackers.",
        ],
        "why_it_matters": (
            "A ten-minute check by any constitutional lawyer or copy editor would have prevented all five legal "
            "errors. Their persistence shows country narratives were written without independent legal review."
        ),
    },
    {
        "num": "04",
        "card": "dr_card_04.png",
        "name": "The Uncertainty Cushion Double Standard",
        "metaphor_title": "The Referee's Selective Yellow Card",
        "metaphor": (
            "Imagine a football referee who calls for slow-motion VAR review and warns fans to 'interpret with "
            "extra caution' whenever Team A commits a borderline foul—but immediately flashes a red card with "
            "zero replay and blares it over the stadium loudspeaker the moment Team B crosses the exact same "
            "borderline."
        ),
        "what_it_means": (
            "V-Dem's regime typology includes built-in grey zones (<code>ED+</code> and <code>EA+</code>) for "
            "countries whose uncertainty bands straddle a cutoff. When Western polities (Austria, Canada, "
            "Portugal) entered that grey zone, V-Dem printed protective caution notes. When India entered the "
            "exact symmetric grey zone (<code>EA+</code>) in DR 2021, headlines stripped out every caveat."
        ),
        "facts": [
            "<b>Asymmetric caution cushions:</b> DR 2022 (p. 15) and DR 2023 (fn. 9) cushion Portugal/Austria/Canada downgrades with 'extra caution'; DR 2021 stripped all caveats from India's symmetric <code>EA+</code> downgrade.",
            "<b>Asymmetric electoral resilience:</b> DR 2022 stressed Jan 6 'did not affect U.S. LDI' and DR 2025 marked coup-era Chad 'Positive,' while denying India positive credit after 642M voters ended single-party majority.",
            "<b>Absurd DR 2026 placements:</b> Table A2 ranks India (#105 LDI) below monarchy Jordan (#102) and Lebanon (#103), and (#100 DCI) below civil-war Libya (#35), junta Niger (#73) and Mali (#79), and Syria (#97).",
        ],
        "why_it_matters": (
            "Scientific indices earn authority through rule symmetry. Applying statistical caution selectively by "
            "geography turns an empirical instrument into an uneven editorial scoreboard."
        ),
    },
    {
        "num": "05",
        "card": "dr_card_05.png",
        "name": "Goalpost Shifting & Moving History (2017–2026)",
        "metaphor_title": "Changing the Rules Mid-Season and Editing Last Year's Box Score",
        "metaphor": (
            "Imagine a sports league that switches from counting wins to counting stadium attendance halfway "
            "through the decade, changes the playoff cutoff rule three times, and quietly edits five-year-old box "
            "scores every spring—so nobody can agree which year a team actually missed the playoffs."
        ),
        "what_it_means": (
            "Between 2017 and 2026, V-Dem pivoted from unweighted country averages to population weighting (2018), "
            "unofficial RoW cutoffs, GDP/territory weighting (2024–26), and Episodes of Regime Transformation "
            "(ERT) on EDI while still plotting LDI. Combined with unlogged retroactive dataset drift, this pushed "
            "India's printed breakdown year backward four times and moved episode onset to 2008/2009—five to six "
            "years before Modi took office—without updating the post-2014 narrative."
        ),
        "facts": [
            "<b>Three shifting autocratizer definitions:</b> 5/10-yr LDI (2017) → 10-yr |ΔLDI| > 0.05 (2019) → ERT on EDI while continuing to plot LDI (2024–2026).",
            "<b>Four contradictory India breakdown dates:</b> Printed as 2019 (DR 21), misprinted '2020' (DR 22), 2018 (DR 24), and 2017 (DR 25–26).",
            "<b>Pre-2014 onset vs. post-2014 blame:</b> DR 2024–2026 code onset in 2008/2009 (UPA era) yet still attribute the episode exclusively to post-2014 BJP rule.",
        ],
        "why_it_matters": (
            "Moving definitions and retroactively rewriting past scores makes longitudinal crisis charts appear "
            "dramatic while breaking basic historical comparability across editions."
        ),
    },
    {
        "num": "06",
        "card": "dr_card_06.png",
        "name": "The Circular Validation & Pessimism Loop",
        "metaphor_title": "Five Newspapers Quoting the Same Wire Story as 'Independent Proof'",
        "metaphor": (
            "Imagine five news outlets all running the exact same headline, and the original reporter pointing to "
            "the other four papers as 'overwhelming independent consensus'—forgetting to mention that all four "
            "simply copied his wire dispatch that morning."
        ),
        "what_it_means": (
            "DR 2022 (p. 41) cites 'much consensus' across V-Dem, International IDEA, Article 19, and World Bank "
            "WGI to pitch an EU-funded international panel—even though DR 2017 (p. 7) and DR 2018 (p. 58) explicitly "
            "document that those exact indices directly ingest V-Dem indicators. Meanwhile, V-Dem's own Working "
            "Paper 154 revealed that 88% of V-Dem coders hold a pessimistic baseline—even while objective Clean "
            "Elections scores across electoral regimes slightly rose (+0.0044)."
        ),
        "facts": [
            "<b>Documented circular ingestion:</b> IDEA's GSOD, Article 19's XpA, TI CPI, Mo Ibrahim, and World Bank WGI all ingest V-Dem variables directly.",
            "<b>88% coder pessimism baseline:</b> V-Dem WP 154 (Marquardt et al., 2025) confirms 88% of V-Dem's own experts believe global democracy declined—never sensitivity-tested in the reports.",
            "<b>Subjective drift vs. flat objective pillars:</b> 100% of India's retroactive drift came from subjective pillars (factual pillars moved 0.0000), while global Clean Elections edged up +0.0044.",
        ],
        "why_it_matters": (
            "Treating downstream aggregators that copy V-Dem as independent witnesses manufactures an illusion of "
            "consensus while masking extreme polarization inside V-Dem's own coder panels (India SD = 10.86× Sweden)."
        ),
    },
    {
        "num": "07",
        "card": "dr_card_07.png",
        "name": "The Governance Rupture & Co-PI Revolt",
        "metaphor_title": "Four of Five Chief Engineers Pulling the Emergency Brake",
        "metaphor": (
            "Imagine a high-speed train company whose annual brochure warns of imminent collapse, while four of "
            "the five chief engineers who built the speedometer print an open letter in the back pages warning "
            "passengers that the brochure uses unofficial cutoffs, ignores error bars, and relies on 'inflated "
            "language'—and the engineering institute removes its endorsement from the front cover."
        ),
        "what_it_means": (
            "Between DR 2017 and DR 2026, front-matter disclaimers escalated in four stages until DR 2025–2026 "
            "excluded not only the V-Dem Project and Steering Committee, but the V-Dem Institute itself—coinciding "
            "with Founding Director Staffan Lindberg stepping down as Director and three consecutive years of "
            "formal public dissent by four of V-Dem's five Principal Investigators."
        ),
        "facts": [
            "<b>Four-stage disclaimer escalation:</b> Zero disclaimer (DR 17) → excludes Project/Steering (DR 18–24) → all-caps exclusion of the V-Dem Institute itself (DR 25–26).",
            "<b>6.11× headline / 1.78× evaluative-only alarmism surge:</b> Hardened lexicon density jumped from 18.4/10k (DR 17) to 112.3/10k (DR 25) and 97.9/10k (DR 26).",
            "<b>Three consecutive Co-PI dissents (DR 2024–2026):</b> Coppedge, Gerring, Knutsen & Teorell publicly criticized population weighting, crisp RoW face validity, loose 68% CIs, and 'inflated language.'",
        ],
        "why_it_matters": (
            "The sharpest methodological critique of V-Dem's Democracy Reports is no longer external—it is printed "
            "in the back pages of the reports themselves by four of the five scholars who created V-Dem."
        ),
    },
    {
        "num": "08",
        "card": "dr_card_08.png",
        "name": "From Broken QA to Sovereign Bond Markets",
        "metaphor_title": "A Faulty Thermometer Wired Into the Bank's Mortgage Calculator",
        "metaphor": (
            "A wobbly thermometer hanging in a professor's office is a minor nuisance. Wiring that same wobbly "
            "thermometer directly into a bank's loan-pricing engine—so entire nations face noisier borrowing "
            "evaluations whenever five anonymous experts disagree—turns a measurement flaw into real money."
        ),
        "what_it_means": (
            "Cross-study linkage across 171 sovereigns proves that upstream V-Dem vulnerabilities propagate into "
            "two real-world arenas: (1) swapping V-Dem v10 for v16 in a fixed 1984–2019 synthetic-control paper "
            "flips causal significance from null (p = 0.158) to #1/19 (p = 0.0526); and (2) V-Dem's population-scale "
            "penalty and coder dispersion flow through World Bank WGI directly into Fitch's Sovereign Rating Model."
        ),
        "facts": [
            "<b>Sovereign credit-rating blur (n = 171):</b> V-Dem EDI posterior SD (ρ = +0.461), raw inter-coder SD (+0.262), and IRT weight inequality (+0.255) all predict wider Fitch 90% rating blur (FDR q < 0.001).",
            "<b>Population-scale cascade:</b> V-Dem's absolute-count rubric penalty propagates via WGI into Fitch's #1 governance block, imposing −0.9560 notches per 100× population jump (p < 0.0001).",
            "<b>Three practical fixes:</b> Automated CI/CD bounds gates (SD ≤ 0.50), 3-year historical vintage freezes with changelogs, and mandatory 95% CIs + Kish N_eff disclosures.",
        ],
        "why_it_matters": (
            "Fixing V-Dem's QA pipeline, locking historical vintages, and separating core data stewardship from "
            "advocacy reports protects both comparative political science and sovereign risk markets."
        ),
    },
]
