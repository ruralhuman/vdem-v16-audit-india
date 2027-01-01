#!/usr/bin/env python3
"""
Step 3 (Hardened): Longitudinal India extractor + dual rhetoric audit
(Headline Alarmism + Header-Stripped Evaluative-Only ex-autocratiz*/backslid* + Uncertainty).
"""
import json
import re
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
JSONL_PATH = OUT_DIR / "dr_corpus_pages.jsonl"

HEADLINE_ALARMIST = [
    r"\bautocratiz\w*",
    r"\bbackslid\w*",
    r"\bdictatorship\w*",
    r"\bbreakdown\w*",
    r"\beradicated\b",
    r"\bwiped out\b",
    r"\bexistential\b",
    r"\btoxic polarization\b",
    r"\balarming\b",
    r"\bviral\b",
    r"\bweapon\w*",
    r"\bunraveling\b",
    r"\bcatastroph\w*",
    r"\bdemise\b",
    r"\bthreat\w*",
    r"\bcrisis\b",
    r"\bcrises\b",
    r"\bsevere\w*",
    r"\bdramatic\w*",
    r"\bplummet\w*",
    r"\bcollaps\w*",
]

EVALUATIVE_ONLY = [
    rx for rx in HEADLINE_ALARMIST if rx not in (r"\bautocratiz\w*", r"\bbackslid\w*")
]

UNCERTAINTY_TERMS = [
    r"\buncertain\w*",
    r"\bconfidence interval\w*",
    r"\bcredible interval\w*",
    r"\bmargin of error\b",
    r"\bstandard deviation\b",
    r"\bwith caution\b",
    r"\bextra caution\b",
    r"\bnot in free fall\b",
    r"\bpremature\b",
    r"\bnot warranted\b",
    r"\b68%\b",
    r"\b95%\b",
    r"\bHPD\b",
]


def strip_running_headers(text: str) -> str:
    lines = text.splitlines()
    if len(lines) <= 4:
        return text
    return "\n".join(lines[2:-2])


def main() -> None:
    pages = [json.loads(line) for line in JSONL_PATH.open("r", encoding="utf-8")]
    india_records = []
    year_stats = {}

    for p in pages:
        yr = p["year"]
        txt = p["text"]
        body = strip_running_headers(txt)
        wc = p["word_count"]
        body_wc = len(body.split())

        st = year_stats.setdefault(
            yr,
            {
                "year": yr,
                "total_words": 0,
                "body_words": 0,
                "india_mentions": 0,
                "usa_mentions": 0,
                "hungary_mentions": 0,
                "alarmist_hits": 0,
                "evaluative_only_hits": 0,
                "uncertainty_hits": 0,
                "pi_dissent_present": False,
            },
        )
        st["total_words"] += wc
        st["body_words"] += body_wc
        st["india_mentions"] += len(re.findall(r"\bIndia\b|\bIndian\b", txt))
        st["usa_mentions"] += len(re.findall(r"\bUnited States\b|\bUSA\b", txt))
        st["hungary_mentions"] += len(re.findall(r"\bHungary\b|\bHungarian\b", txt))
        st["alarmist_hits"] += sum(len(re.findall(rx, txt, re.I)) for rx in HEADLINE_ALARMIST)
        st["evaluative_only_hits"] += sum(len(re.findall(rx, body, re.I)) for rx in EVALUATIVE_ONLY)
        st["uncertainty_hits"] += sum(len(re.findall(rx, txt, re.I)) for rx in UNCERTAINTY_TERMS)
        if re.search(r"Co-Principal Investigators:\s*Commentary", txt, re.I):
            st["pi_dissent_present"] = True

        for m in re.finditer(r"\bIndia\b", txt):
            start = max(0, m.start() - 120)
            end = min(len(txt), m.end() + 180)
            india_records.append(
                {
                    "year": yr,
                    "pdf_page": p["pdf_page"],
                    "context": " ".join(txt[start:end].split()),
                }
            )

    pd.DataFrame(india_records).to_csv(OUT_DIR / "india_mentions_2017_2026.csv", index=False)

    rows = []
    for yr in sorted(year_stats):
        r = year_stats[yr]
        w10k = max(r["total_words"] / 10000.0, 0.001)
        bw10k = max(r["body_words"] / 10000.0, 0.001)
        r["alarmism_per_10k_words"] = round(r["alarmist_hits"] / w10k, 2)
        r["evaluative_only_per_10k"] = round(r["evaluative_only_hits"] / bw10k, 2)
        r["uncertainty_per_10k"] = round(r["uncertainty_hits"] / w10k, 2)
        r["alarmism_to_uncertainty_ratio"] = round(r["alarmist_hits"] / max(r["uncertainty_hits"], 1), 2)
        rows.append(r)

    rhet_df = pd.DataFrame(rows)
    rhet_df.to_csv(OUT_DIR / "rhetoric_alarmism_by_year.csv", index=False)
    print(f"[OK] Saved {len(india_records)} India excerpts & dual rhetoric table:\n")
    print(
        rhet_df[
            [
                "year",
                "total_words",
                "india_mentions",
                "alarmism_per_10k_words",
                "evaluative_only_per_10k",
                "uncertainty_per_10k",
                "alarmism_to_uncertainty_ratio",
                "pi_dissent_present",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
