#!/usr/bin/env python3
"""
Step 2 (Hardened): Unified 42-rule forensic QA audit & comma/period-aware 10-year
master-table Popoviciu SD verifier (replaces contradictory 02b script).
"""
import json
import re
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
ASSET_DIR = OUT_DIR / "paper_assets"
ASSET_DIR.mkdir(parents=True, exist_ok=True)
JSONL_PATH = OUT_DIR / "dr_corpus_pages.jsonl"

FORENSIC_RULES = [
    ("DR2017_LCI_mislabeled", 2017, "Editorial/Diagram", r"LIBERAL PRINCIPLE.{0,120}expanded freedom of expression index"),
    ("DR2017_Egalitarian_calls_deliberative", 2017, "Editorial/Copy-Paste", r"only one country is improving\..{0,80}aspects of the deliberative dimension"),
    ("DR2017_PCI_mislabeled_DCI", 2017, "Editorial/Diagram", r"PARTICIPATORY COMPONENT INDEX\s*\(DCI\)"),
    ("DR2017_Deliberate_typo", None, "Typesetting", r"Deliberate Component index"),
    ("DR2017_Paricipartory_or_Excecutive", 2017, "Typesetting", r"Paricipartory|EXCECUTIVE"),
    ("DR2018_Constitution_124A_legal_error", 2018, "India Statutory/Legal", r"Constitution of India\s*2017.{0,30}124A"),
    ("DR2018_NYT_2014_misdated_2017", 2018, "Citation/Chronology", r"New York Times\.\s*2017\..{0,120}April 24,\s*2014"),
    ("DR2018_Individual_Libert_typo", None, "Typesetting", r"INDIVIDUAL LIBERT\s+INDEX"),
    ("DR2018_TableA3_ends_at_175_Uzbekistan", 2018, "Table Truncation", r"Uzbekistan\s+175\b"),
    ("DR2018_2025_71_indicators_claim", None, "Diagram/Math Mismatch", r"71\s+indicators"),
    ("DR2019_strenght_typo", 2019, "Typesetting/Thresholds", r"\bstrenght\b"),
    ("DR2019_ethnic_cleansing_India", 2019, "India Evidentiary", r"ethnic cleansing.{0,160}India"),
    ("DR2019_stale_TO_2017_header", 2019, "Editorial/Copy-Paste", r"1900/1960\s+TO\s+2017"),
    ("DR2020_48_vs_49_percent_democracies", 2020, "Numeric Contradiction", r"\b(48|49)%"),
    ("DR2021_100x_0.01_percent_error", 2021, "Math/Scaling (100x)", r"0\.01%|0\.005%"),
    ("DR2021_defamation_life_imprisonment", 2021, "India Statutory/Legal", r"life imprisonment.{0,140}disaffection"),
    ("DR2021_placeholder_above_below", 2021, "Typesetting", r"above/below\)"),
    ("DR2021_wikipedia_citation", 2021, "Citation QA", r"wikipedia\.org"),
    ("DR2022_India_electoral_democracy_2020", 2022, "India/Table Mismatch", r"downgrade to electoral democracy in 2020"),
    ("DR2022_ETH_Zurich_Germany", 2022, "Editorial/Geography", r"ETH Z[üu]rich,\s*Germany"),
    ("DR2022_India_Pakistan_3x_war_odds", 2022, "India Framing", r"3 times higher than 10 years ago"),
    ("DR2022_Portugal_caution_cushion", 2022, "Double Standard", r"Portugal.{0,60}interpreted with caution"),
    ("DR2022_USA_disinfo_hate_speech_paste", 2022, "Editorial/Copy-Paste", r"Government Dissemination of False Information.{0,160}hate speech"),
    ("DR2023_stale_caption_15_33", 2023, "Editorial/Copy-Paste", r"15 countries with significant democratization"),
    ("DR2023_Menin_Moreno_typo", 2023, "Typesetting", r"Menin Moreno"),
    ("DR2024_UAPA_secularism_conflation", 2024, "India Statutory/Legal", r"secularism.{0,60}Unlawful Activities"),
    ("DR2024_President_Khan_Kahn", 2024, "Editorial/Factual", r"President Khan|Kahn.?s party"),
    ("DR2024_BRICS_Club_of_Autocracies", 2024, "Geopolitical Framing", r"Club of Autocracies"),
    ("DR2024_paper_tiger_quotas", 2024, "Double Standard", r"paper tiger"),
    ("DR2024_Fig20_improving_says_declining", 2024, "Editorial/Copy-Paste", r"FIGURE\s*20\b.{0,500}declining"),
    ("DR2025_Thailand_URL_for_Lesotho", None, "Wrong-Country URL", r"\b(?:29|31)\s+(?:www\.)?freedomhouse\.org/country/thailand/freedom-world/2024"),
    ("DR2025_Imran_Kahan_typo", 2025, "Typesetting", r"Imran Kahan|wassen-?tenced"),
    ("DR2025_6w8_percent_typo", 2025, "Typesetting", r"6w8\s*percent"),
    ("DR2025_Lindberg_exit", 2025, "Governance Split", r"Founding Director.{0,80}2014.?2025|outgoing.{0,40}Director"),
    ("DR2026_100x_0.005_percent_error", 2026, "Math/Scaling (100x)", r"0\.005%"),
    ("DR2026_PI_inflated_language", 2026, "Governance Split", r"inflated language"),
    ("DR2026_BELITTERING_typo", 2026, "Typesetting", r"BELITTERING"),
    ("DR2026_APEARING_typo", 2026, "Typesetting", r"APEARING"),
    ("DR2026_Reporters_without_Boarders", 2026, "Typesetting", r"Reporters without Boarders"),
    ("DR2026_32_vs_31_million", 2026, "Numeric Contradiction", r"32 million data points|31,000,000"),
    ("DR2026_Activist_Substack_Tracker_URLs", 2026, "Citation QA", r"bylinetimes\.com|substack\.com|trumpactiontracker\.info|courtwatch\.news"),
    ("Disclaimer_excludes_Institute", None, "Governance Split", r"Steering Committee,?\s+or the V-Dem Institute"),
    ("DR2026_Table5_copy_paste_reversal", 2026, "Table Corruption", r"Burkina Faso.{0,60}\b2009\b.{0,500}Myanmar.{0,60}\b2022\b"),
    ("DR2026_TableA2_Algeria_misplaced_row1", 2026, "Table Misplacement", r"Algeria\s+\d{2,3}\b.{0,260}Bosnia"),
]

MASTER_PAGES = {
    2017: [44, 45],
    2018: [72, 73],
    2019: [54, 55],
    2020: [30, 31],
    2021: [34, 35],
    2022: [46, 47],
    2023: [44, 45],
    2024: [62, 63],
    2025: [62, 63],
    2026: [48, 49],
}


def normalize_text(raw: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", raw))


def main() -> None:
    pages = [json.loads(line) for line in JSONL_PATH.open("r", encoding="utf-8")]
    page_map = {(p["year"], p["pdf_page"]): p["text"] for p in pages}

    hits = []
    matched_rules = set()
    for rule_id, target_year, category, pattern in FORENSIC_RULES:
        rx = re.compile(pattern, re.IGNORECASE)
        for p in pages:
            if target_year is not None and p["year"] != target_year:
                continue
            norm = normalize_text(p["text"])
            m = rx.search(norm)
            if m:
                matched_rules.add(rule_id)
                start = max(0, m.start() - 55)
                end = min(len(norm), m.end() + 75)
                hits.append(
                    {
                        "rule_id": rule_id,
                        "category": category,
                        "year": p["year"],
                        "pdf_page": p["pdf_page"],
                        "match": m.group(0),
                        "context_snippet": norm[start:end],
                    }
                )

    hits_df = pd.DataFrame(hits).sort_values(["year", "pdf_page", "rule_id"])
    hits_df.to_csv(OUT_DIR / "forensic_pattern_hits.csv", index=False)

    missed = sorted({r[0] for r in FORENSIC_RULES} - matched_rules)
    print(f"[OK] Verified {len(hits_df)} forensic hits across {len(matched_rules)}/{len(FORENSIC_RULES)} rules")
    if missed:
        print("[WARN] Unmatched rules:", missed)

    # Unified comma/period-aware Popoviciu audit strictly on the [0,1] master country-score tables
    dec_rx = re.compile(r"(?<!\d)(?:0?[.,]\d{2,3})(?!\d)")
    pop_rows = []
    for yr, pgs in MASTER_PAGES.items():
        for pg in pgs:
            txt = page_map.get((yr, pg), "")
            for line in txt.splitlines():
                for country in ("Denmark", "India"):
                    if re.search(rf"\b{country}\b", line):
                        raw = dec_rx.findall(line)
                        vals = [float(x.replace(",", ".")) for x in raw]
                        if len(vals) >= 10:
                            pop_rows.append(
                                {
                                    "Year": yr,
                                    "PDF_Page": pg,
                                    "Country": country,
                                    "Decimal_Sep": "Comma (,)" if "," in raw[-1] else "Period (.)",
                                    "LDI": vals[0],
                                    "DCI": vals[-2],
                                    "DCI_SD": vals[-1],
                                    "Popoviciu_Violation": vals[-1] > 0.50,
                                }
                            )

    pop_df = pd.DataFrame(pop_rows).drop_duplicates(subset=["Year", "Country"]).sort_values(["Year", "Country"])
    pop_df.to_csv(ASSET_DIR / "popoviciu_master_10yr.csv", index=False)
    print(f"[OK] Verified 10-year Popoviciu master table: {len(pop_df)} rows (violations: {int(pop_df['Popoviciu_Violation'].sum())}/20)")
    print(pop_df[["Year", "PDF_Page", "Country", "Decimal_Sep", "DCI", "DCI_SD", "Popoviciu_Violation"]].to_string(index=False))


if __name__ == "__main__":
    main()
