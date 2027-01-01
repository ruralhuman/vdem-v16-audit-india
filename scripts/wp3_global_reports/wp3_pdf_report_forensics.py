#!/usr/bin/env python3
"""
White Paper III - Step 3
Automated PDF-vs.-CSV Forensic & Text Audit across all 10 V-Dem Annual Democracy Reports
(2017-2026, matching dataset versions v7-v16).

Produces compact CSVs + JSON + stdout summary under outputs/wp3_global_reports/:
  - dr_2017_2026_rhetoric_and_structure.csv
  - dr_2017_2026_citation_domains.csv
  - dr_2017_2026_defect_matrix.csv
  - dr_2017_2026_corrupted_sd_audit.csv
  - dr_2017_2026_india_pdf_vs_csv.csv
  - dr_2017_2026_forensic_quotes.json
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
import pandas as pd
from pypdf import PdfReader
import pdfplumber

REPO = Path(__file__).resolve().parents[2]
WORKSPACE = REPO.parent
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Lexicons for Part B (normalized per 10,000 words)
ALARM_PATTERNS = [
    r"\bautocratiz\w*\b",
    r"\bbackslid\w*\b",
    r"\bcollaps\w*\b",
    r"\bunravel\w*\b",
    r"\berosion\b",
    r"\berod\w*\b",
    r"\bcrisis\b",
    r"\bcrises\b",
    r"\bthreat\w*\b",
    r"\btoxic\b",
    r"\bviral\b",
    r"\bassault\w*\b",
    r"\balarm\w*\b",
    r"\bdire\b",
    r"\bgrave\b",
    r"\bexistential\b",
    r"\bunprecedented\b",
    r"\bdemise\b",
    r"\bbreakdown\w*\b",
]

UNCERTAINTY_PATTERNS = [
    r"\bconfidence interval\w*\b",
    r"\bcredible interval\w*\b",
    r"\bcredible region\w*\b",
    r"\bmargin of error\b",
    r"\bstatistically indistinguishable\b",
    r"\bhighest posterior density\b",
    r"\bhpd\b",
    r"\buncertainty\b",
    r"\buncertain\b",
    r"\bcautionary\b",
    r"\boverlapping\b",
    r"\bmeasurement error\b",
]

ACADEMIC_DOMAINS = (
    "v-dem.net", "gu.se", "doi.org", "cambridge.org", "oxford", "oup.com",
    "jstor.org", "sagepub.com", "tandfonline.com", "springer.com", "wiley.com",
    "sciencedirect.com", "ssrn.com", "nature.com", "science.org", "pnas.org",
    "worldbank.org", "un.org", "undp.org", "idea.int", "oecd.org", "imf.org",
    "freedomhouse.org", "transparency.org", "rsf.org", "cpj.org", "hrw.org",
    "amnesty.org", "acleddata.com", "prio.org", "ucdp.uu.se", "eth.ch", "ethz.ch",
    "harvard.edu", "stanford.edu", "nd.edu", "princeton.edu", "yale.edu", "mit.edu",
    "columbia.edu", "ox.ac.uk", "lse.ac.uk", "giga-hamburg.de", "ecpr.eu",
)

NEWS_DOMAINS = (
    "nytimes.com", "theguardian.com", "bbc.com", "bbc.co.uk", "reuters.com",
    "apnews.com", "washingtonpost.com", "economist.com", "ft.com", "bloomberg.com",
    "aljazeera.com", "cnn.com", "politico.com", "politico.eu", "foreignpolicy.com",
    "foreignaffairs.com", "theatlantic.com", "wsj.com", "npr.org", "pbs.org",
    "dw.com", "france24.com", "thehindu.com", "indianexpress.com", "scroll.in",
    "thewire.in", "time.com", "newsweek.com", "forbes.com", "cnbc.com", "nbcnews.com",
    "cbsnews.com", "abcnews.go.com", "axios.com", "vox.com", "thehill.com",
    "latimes.com", "usatoday.com", "spiegel.de", "lemonde.fr", "elpais.com",
)

SUBSTACK_TRACKER_DOMAINS = (
    "substack.com", "trumpactiontracker.info", "bylinetimes.com", "medium.com",
    "robertreich", "roberthubbell", "contrarian", "wordpress.com", "blogspot.com",
    "democracynow.org", "motherjones.com", "thenation.com", "newrepublic.com",
    "salon.com", "slate.com", "dailykos.com", "rawstory.com", "opendemocracy.net",
)

ADVOCACY_LEGAL_DOMAINS = (
    "protectdemocracy.org", "justsecurity.org", "lawfaremedia.org", "lawfareblog.com",
    "brennancenter.org", "aclu.org", "commoncause.org", "theconversation.com",
)

SOCIAL_VIDEO_DOMAINS = (
    "twitter.com", "x.com", "facebook.com", "youtube.com", "youtu.be",
)

OFFICIAL_VDEM_URL_TOKENS = (
    "v-dem.net", "vdeminstitute", "vdemproject", "v-dem-institute",
)

ACTIVIST_BLOG_DOMAINS = SUBSTACK_TRACKER_DOMAINS + ADVOCACY_LEGAL_DOMAINS + SOCIAL_VIDEO_DOMAINS

# Excludes both autocratiz* and backslid* constructs to isolate purely evaluative alarmism
EVALUATIVE_ALARM_ONLY_PATTERNS = [
    p for p in ALARM_PATTERNS if "autocratiz" not in p and "backslid" not in p
]


def discover_democracy_report_pdfs(extra_dir: str = None) -> dict:
    """Locate the 10 V-Dem Annual Democracy Report PDFs (2017-2026)."""
    search_roots = []
    if extra_dir:
        search_roots.append(Path(extra_dir).expanduser())
    search_roots.extend([
        REPO / "vdem-archive" / "democracy-reports",
        REPO / "vdem-archive" / "documents" / "publications",
        REPO / "vdem-archive" / "documents",
        REPO,
        WORKSPACE,
        Path.home() / "Downloads",
        Path.home() / "Desktop",
        Path.home() / "Documents",
    ])

    found = {}
    seen = set()
    for root in search_roots:
        if not root.exists():
            continue
        for p in root.rglob("*.pdf"):
            if p.name.startswith("._") or "__MACOSX" in p.parts:
                continue
            rp = str(p.resolve())
            if rp in seen:
                continue
            seen.add(rp)
            low = p.name.lower()
            # Must look like a V-Dem Democracy Report (not our audit white papers)
            if "mutursprache" in low or "audit" in low or "explainer" in low or "codebook" in low:
                continue
            if not (("democracy" in low and "report" in low) or ("v-dem" in low and "report" in low) or re.search(r"\bdr[_ -]?20(1[7-9]|2[0-6])\b", low)):
                continue
            m = re.search(r"(201[7-9]|202[0-6])", p.name)
            if not m:
                continue
            yr = int(m.group(1))
            # Prefer larger / cleaner filename if duplicate exists
            if yr not in found or p.stat().st_size > found[yr].stat().st_size:
                found[yr] = p
    return dict(sorted(found.items()))


def classify_domain(domain: str, full_url: str = "") -> str:
    d = domain.lower().lstrip("www.")
    u_low = full_url.lower()
    if any(tok in u_low or tok in d for tok in OFFICIAL_VDEM_URL_TOKENS):
        return "academic_institutional"
    if any(k in d for k in SUBSTACK_TRACKER_DOMAINS):
        return "substack_partisan_tracker"
    if any(k in d for k in ADVOCACY_LEGAL_DOMAINS):
        return "advocacy_legal_commentary"
    if any(k in d for k in SOCIAL_VIDEO_DOMAINS):
        return "social_video_platform"
    if any(k in d for k in ACADEMIC_DOMAINS) or d.endswith(".edu") or ".ac." in d or d.endswith(".gov"):
        return "academic_institutional"
    if any(k in d for k in NEWS_DOMAINS):
        return "news_media"
    return "other_web"


def extract_urls(text: str) -> list:
    # Fix line-break hyphenation inside URLs lightly
    raw = re.findall(r"https?://[^\s\)\]\>,;\"']+", text, flags=re.IGNORECASE)
    cleaned = []
    for u in raw:
        u = u.rstrip(".,;:)]}")
        try:
            dom = urlparse(u).netloc.lower().lstrip("www.")
            if dom and "." in dom:
                cleaned.append((u, dom))
        except Exception:
            pass
    return cleaned


def detect_sep(csv_path: Path) -> str:
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        h = f.readline()
    return ";" if h.count(";") > h.count(",") else ","


def find_cy_csv_for_version(major_v: int) -> Path:
    """Find best Country-Year CSV matching report dataset major version (v7..v16)."""
    best = None
    best_score = (-1, -1, -1)
    for p in ARCHIVE_DIR.rglob("*.csv"):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" in low:
            continue
        m = re.search(r"v(\d+(?:\.\d+)?)", f"{p.parent.name}/{p.name}", flags=re.IGNORECASE)
        if not m:
            continue
        parts = m.group(1).split(".")
        maj = int(parts[0])
        minor = int(parts[1]) if len(parts) > 1 else 0
        if maj != major_v:
            continue
        # For DR 2017 (v7), prefer v7.0 if present; for v11 prefer v11.1 or v11
        prio = 3 if ("full" in low and "other" in low) else (1 if "core" in low else 2)
        minor_pref = -minor if major_v == 7 else minor
        score = (prio, minor_pref, p.stat().st_size)
        if score > best_score:
            best_score = score
            best = p
    return best


def get_india_csv_scores(major_v: int, target_year: int) -> dict:
    p = find_cy_csv_for_version(major_v)
    if p is None:
        return {}
    sep = detect_sep(p)
    hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()
    want = [
        "country_id", "country_name", "year",
        "v2x_libdem", "v2x_libdem_sd", "v2x_libdem_codelow", "v2x_libdem_codehigh",
        "v2x_polyarchy", "v2x_polyarchy_sd",
        "v2x_liberal", "v2x_liberal_sd",
        "v2x_delibdem", "v2xdl_delib", "v2xdl_delib_sd",
        "v2x_regime", "v2x_regime_amb",
    ]
    use = [c for c in want if c in hdr]
    df = pd.read_csv(p, sep=sep, usecols=use, low_memory=False)
    df = df[df["year"] == target_year].copy()
    if df.empty:
        return {}
    # Compute global ranks on LDI, EDI, LCI
    for col, rcol in (("v2x_libdem", "ldi_rank"), ("v2x_polyarchy", "edi_rank"), ("v2x_liberal", "lci_rank")):
        if col in df.columns:
            df[rcol] = df[col].rank(ascending=False, method="min")
    if "country_id" in df.columns:
        ind = df[pd.to_numeric(df["country_id"], errors="coerce") == 39]
    else:
        ind = df[df["country_name"].astype(str).str.strip().str.lower() == "india"]
    if ind.empty:
        return {}
    r = ind.iloc[0]
    out = {"csv_file": p.name, "n_countries_csv": int(df["v2x_libdem"].notna().sum()) if "v2x_libdem" in df else len(df)}
    for k in ("v2x_libdem", "v2x_libdem_sd", "ldi_rank", "v2x_polyarchy", "edi_rank", "v2x_liberal", "lci_rank", "v2xdl_delib", "v2xdl_delib_sd", "v2x_regime", "v2x_regime_amb"):
        if k in r.index and pd.notna(r[k]):
            out[k] = round(float(r[k]), 4)
    return out


def audit_single_pdf(year: int, pdf_path: Path):
    reader = PdfReader(str(pdf_path))
    n_pages = len(reader.pages)
    page_texts = []
    for i, page in enumerate(reader.pages):
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        page_texts.append(txt)
    full_text = "\n".join(page_texts)
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", full_text)
    n_words = len(words)

    # 1. Disclaimer stage (front matter pages 1-4)
    front = "\n".join(page_texts[:4])
    front_norm = re.sub(r"\s+", " ", front)
    disc_stage = "Stage 0: None"
    disc_quote = ""
    m_disc = re.search(r"([^.]*do not (?:necessarily )?reflect an official position[^.]*\.)", front_norm, flags=re.IGNORECASE)
    if m_disc:
        disc_quote = m_disc.group(1).strip()
        if "v-dem institute" in disc_quote.lower():
            disc_stage = "Stage 2: Distanced from Project, Steering Committee & V-Dem Institute"
        else:
            disc_stage = "Stage 1: Distanced from Project / Steering Committee"

    # 2. Structural disclosure flags
    has_methodology_sec = bool(re.search(r"(?i)(v-dem\s+methodology|the\s+v-dem\s+measurement\s+model|how\s+v-dem\s+measures)", full_text))
    has_copi_commentary = bool(
        re.search(r"(?i)(coppedge.*gerring.*knutsen|alternative\s+perspectives|co-?pi|gerring.*knutsen.*teorell)", full_text)
        and year >= 2024
    )

    # Extract "V-Dem in Numbers" local-expert % and avg years lived if present
    local_pct = ""
    years_lived = ""
    m_loc = re.search(r"(>?\s*\d{2}\s*%)\s*(?:of\s+country\s+experts|live|originate|nationals|from\s+the\s+country)", full_text, flags=re.IGNORECASE)
    if m_loc:
        local_pct = m_loc.group(1).strip()
    m_yrs = re.search(r"(\d{2})\s*years?\s*(?:on\s+average|lived|spent|in\s+the\s+country)", full_text, flags=re.IGNORECASE)
    if m_yrs:
        years_lived = m_yrs.group(1).strip()

    # 3. Lexicon densities per 10,000 words (+ header-stripped, non-construct sensitivity check)
    body_pages = []
    for pt in page_texts:
        lines = [ln for ln in pt.splitlines() if ln.strip()]
        body_pages.append("\n".join(lines[1:-1]) if len(lines) > 3 else pt)
    body_text = "\n".join(body_pages)
    body_words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", body_text))

    alarm_hits = sum(len(re.findall(pat, full_text, flags=re.IGNORECASE)) for pat in ALARM_PATTERNS)
    alarm_eval_body_hits = sum(len(re.findall(pat, body_text, flags=re.IGNORECASE)) for pat in EVALUATIVE_ALARM_ONLY_PATTERNS)
    uncert_hits = sum(len(re.findall(pat, full_text, flags=re.IGNORECASE)) for pat in UNCERTAINTY_PATTERNS)
    alarm_per_10k = round(10000.0 * alarm_hits / n_words, 2) if n_words else 0.0
    alarm_eval_body_per_10k = round(10000.0 * alarm_eval_body_hits / body_words, 2) if body_words else 0.0
    uncert_per_10k = round(10000.0 * uncert_hits / n_words, 2) if n_words else 0.0
    alarm_uncert_ratio = round(alarm_hits / uncert_hits, 2) if uncert_hits else float("inf")

    # 4. Citation / URL domain classification
    urls = extract_urls(full_text)
    cat_counts = Counter()
    dom_counts = Counter()
    activist_urls = []
    for u, dom in urls:
        cat = classify_domain(dom, u)
        cat_counts[cat] += 1
        dom_counts[(cat, dom)] += 1
        if cat in ("substack_partisan_tracker", "advocacy_legal_commentary", "social_video_platform"):
            activist_urls.append(u)

    # 5. Corrupted SD audit (scan appendix / last half of PDF for 0.550-0.750 SD values in index tables)
    # Specifically detect lines with country name + multiple decimals where an SD column prints 0.58-0.75
    corrupted_sd_rows = []
    corrupted_sd_pages = set()
    # Look for appendix table lines containing scores and suspicious 0.58-0.74 SDs (typical DCI SD bug: 0.60-0.66)
    # Pattern: rank/score pairs in appendix pages (typically second half of PDF)
    start_app = max(0, n_pages // 2 - 2)
    for pidx in range(start_app, n_pages):
        ptxt = page_texts[pidx]
        # Require explicit SD/DCI table header to avoid matching normal index scores (DR 2017/2018)
        if not re.search(r"(?i)(SD\s*\+/[-–]|SD\s*±|DCI\b|Deliberative\s+Component)", ptxt):
            continue
        for line in ptxt.splitlines():
            # Support both 0.623 and leading-dot .623 formats printed in DR 2019-2024 tables
            decs = re.findall(r"(?<!\d)0?\.\d{3}\b", line)
            if len(decs) < 6:
                continue
            vals = [float(x) for x in decs]
            # In DCI tables, normal SD columns sit in [0.005, 0.150] while corrupted DCI SDs sit in [0.590, 0.745]
            # Require SD column token positioning (typically alternating score/SD pairs with >=2 normal SDs)
            small_sds = [v for v in vals if 0.005 <= v <= 0.120]
            tail_sd_candidates = [v for v in vals[1::2] if 0.590 <= v <= 0.745]
            if len(small_sds) >= 2 and tail_sd_candidates:
                corrupted_sd_pages.add(pidx + 1)
                corrupted_sd_rows.append((pidx + 1, line.strip()[:120], tail_sd_candidates))

    # 6. Targeted forensic checks (exact quotes & defect flags)
    def find_snippet(pattern, flags=re.IGNORECASE):
        hits = []
        for idx, pt in enumerate(page_texts):
            norm = re.sub(r"\s+", " ", pt)
            for m in re.finditer(pattern, norm, flags=flags):
                s = max(0, m.start() - 70)
                e = min(len(norm), m.end() + 90)
                hits.append({"page": idx + 1, "snippet": norm[s:e].strip()})
                if len(hits) >= 3:
                    return hits
        return hits

    defects = {
        "corrupted_sd_bug_rows": len(corrupted_sd_rows),
        "corrupted_sd_pages": sorted(corrupted_sd_pages),
        "ldi_71_text_hits": len(re.findall(r"71\s+indicators", full_text, flags=re.IGNORECASE)),
        "decimal_0005_hits": find_snippet(r"(?:population|million|world|democratizer)[^.]{0,90}0\.005\s*%|0\.005\s*%[^.]{0,90}(?:population|million|world)"),
        "india_124a_constitution_hits": find_snippet(r"Constitution\s+of\s+India[^.]{0,40}124A"),
        "india_defamation_sedition_hits": find_snippet(r"defamation[^.]{0,120}(?:sedition|life\s+imprisonment|disaffection)"),
        "india_uapa_secularism_hits": find_snippet(r"secularism[^.]{0,120}UAPA|UAPA[^.]{0,120}secularism|Unlawful\s+Activities[^.]{0,100}secularism"),
        "autocracy_majority_headline_hits": find_snippet(r"(?:autocracies\s+are\s+in\s+the\s+majority|fewer\s+democracies[^.]{0,80}first\s+time)"),
        "inflated_language_copi_hits": find_snippet(r"inflated\s+language"),
        "clean_elections_flat_copi_hits": find_snippet(r"flat\s+trend\s+for\s+the\s+Clean\s+Elections"),
        "table5_reversal_copy_paste_check": [],
        "india_appendix_lines": [],
    }

    # Check DR 2026 Table 4 vs Table 5 copy-paste explicitly
    if year == 2026:
        for idx, pt in enumerate(page_texts):
            if re.search(r"Table\s+5[:.\s][^\n]{0,80}(?:Bell-?Turn|U-?Turn|Reversal)", pt, flags=re.IGNORECASE):
                defects["table5_reversal_copy_paste_check"].append({
                    "page": idx + 1,
                    "excerpt": re.sub(r"\s+", " ", pt)[:900],
                })

    # Extract India's printed appendix table row(s)
    for idx in range(start_app, n_pages):
        for line in page_texts[idx].splitlines():
            if re.search(r"\bIndia\b", line) and len(re.findall(r"\b0\.\d{2,3}\b", line)) >= 2:
                defects["india_appendix_lines"].append({"page": idx + 1, "line": line.strip()})

    struct_row = {
        "report_year": year,
        "dataset_version": f"v{year - 2010}",
        "data_year": year - 1,
        "pdf_filename": pdf_path.name,
        "n_pages": n_pages,
        "n_words": n_words,
        "disclaimer_stage": disc_stage,
        "has_methodology_section": has_methodology_sec,
        "has_copi_commentary": has_copi_commentary,
        "vdem_in_numbers_local_pct": local_pct,
        "vdem_in_numbers_avg_years": years_lived,
        "alarm_hits": alarm_hits,
        "alarm_per_10k_words": alarm_per_10k,
        "alarm_eval_body_hits": alarm_eval_body_hits,
        "alarm_eval_body_per_10k_words": alarm_eval_body_per_10k,
        "uncertainty_hits": uncert_hits,
        "uncertainty_per_10k_words": uncert_per_10k,
        "alarm_to_uncertainty_ratio": alarm_uncert_ratio,
        "urls_total": len(urls),
        "urls_academic_inst": cat_counts["academic_institutional"],
        "urls_news_media": cat_counts["news_media"],
        "urls_substack_partisan_tracker": cat_counts["substack_partisan_tracker"],
        "urls_advocacy_legal_commentary": cat_counts["advocacy_legal_commentary"],
        "urls_social_video_platform": cat_counts["social_video_platform"],
        "urls_activist_substack_blog": (
            cat_counts["substack_partisan_tracker"]
            + cat_counts["advocacy_legal_commentary"]
            + cat_counts["social_video_platform"]
        ),
        "urls_other": cat_counts["other_web"],
        "corrupted_sd_rows_flagged": len(corrupted_sd_rows),
    }

    return struct_row, dom_counts, corrupted_sd_rows, defects, disc_quote, activist_urls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf-dir", type=str, default=None, help="Optional folder containing the 10 V-Dem Democracy Report PDFs")
    args = parser.parse_args()

    print("=" * 78)
    print("WP3 STEP 3: AUTOMATED PDF-VS.-CSV FORENSIC & TEXT AUDIT (DR 2017-2026)")
    print("=" * 78)

    pdfs = discover_democracy_report_pdfs(args.pdf_dir)
    print(f"Discovered {len(pdfs)} V-Dem Democracy Report PDFs:")
    for yr, p in pdfs.items():
        print(f"  DR {yr} -> {p.name}")

    if not pdfs:
        raise FileNotFoundError(
            "No V-Dem Democracy Report PDFs found! Re-run with: "
            "python3 scripts/wp3_global_reports/wp3_pdf_report_forensics.py --pdf-dir '/path/to/your/pdfs'"
        )

    struct_rows = []
    domain_rows = []
    sd_audit_rows = []
    india_rows = []
    defect_rows = []
    forensic_quotes = {}

    for yr, pdf_path in pdfs.items():
        struct_row, dom_counts, corr_sd, defects, disc_quote, act_urls = audit_single_pdf(yr, pdf_path)
        struct_rows.append(struct_row)

        for (cat, dom), cnt in dom_counts.most_common():
            domain_rows.append({"report_year": yr, "category": cat, "domain": dom, "count": cnt})

        for pno, line_txt, vals in corr_sd:
            sd_audit_rows.append({
                "report_year": yr,
                "page": pno,
                "flagged_sd_values": ";".join(f"{v:.3f}" for v in vals),
                "row_excerpt": line_txt,
            })

        # Pair India's printed appendix line with exact archived CSV numbers
        v_maj = yr - 2010
        data_yr = yr - 1
        csv_scores = get_india_csv_scores(v_maj, data_yr)
        india_entry = {
            "report_year": yr,
            "dataset_version": f"v{v_maj}",
            "data_year": data_yr,
            "printed_india_lines_n": len(defects["india_appendix_lines"]),
            "printed_india_primary_line": defects["india_appendix_lines"][0]["line"] if defects["india_appendix_lines"] else "",
        }
        india_entry.update(csv_scores)
        india_rows.append(india_entry)

        defect_rows.append({
            "report_year": yr,
            "dataset_version": f"v{v_maj}",
            "disclaimer_stage": struct_row["disclaimer_stage"],
            "has_methodology_sec": struct_row["has_methodology_section"],
            "has_copi_dissent": struct_row["has_copi_commentary"],
            "corrupted_sd_rows": defects["corrupted_sd_rows"] if "corrupted_sd_rows" in defects else defects["corrupted_sd_bug_rows"],
            "corrupted_sd_pages_n": len(defects["corrupted_sd_pages"]),
            "ldi_71_claims": defects["ldi_71_text_hits"],
            "decimal_0005_bug": len(defects["decimal_0005_hits"]) > 0,
            "india_legal_error_flagged": bool(
                defects["india_124a_constitution_hits"]
                or defects["india_defamation_sedition_hits"]
                or defects["india_uapa_secularism_hits"]
            ),
            "activist_urls_n": struct_row["urls_activist_substack_blog"],
        })

        forensic_quotes[str(yr)] = {
            "disclaimer_quote": disc_quote,
            "activist_urls_sample": sorted(set(act_urls))[:20],
            "defects": defects,
        }
        print(
            f"  Audited DR {yr}: {struct_row['n_pages']:2d} pp | {struct_row['n_words']:6,d} words | "
            f"alarm={struct_row['alarm_per_10k_words']:5.1f}/10k | uncert={struct_row['uncertainty_per_10k_words']:4.1f}/10k | "
            f"ratio={struct_row['alarm_to_uncertainty_ratio']:5.1f}x | corr_SD_rows={struct_row['corrupted_sd_rows_flagged']:3d} | "
            f"activist_URLs={struct_row['urls_activist_substack_blog']:2d}"
        )

    df_struct = pd.DataFrame(struct_rows)
    df_dom = pd.DataFrame(domain_rows)
    df_sd = pd.DataFrame(sd_audit_rows)
    df_ind = pd.DataFrame(india_rows)
    df_def = pd.DataFrame(defect_rows)

    df_struct.to_csv(OUT_DIR / "dr_2017_2026_rhetoric_and_structure.csv", index=False)
    df_dom.to_csv(OUT_DIR / "dr_2017_2026_citation_domains.csv", index=False)
    df_sd.to_csv(OUT_DIR / "dr_2017_2026_corrupted_sd_audit.csv", index=False)
    df_ind.to_csv(OUT_DIR / "dr_2017_2026_india_pdf_vs_csv.csv", index=False)
    df_def.to_csv(OUT_DIR / "dr_2017_2026_defect_matrix.csv", index=False)
    (OUT_DIR / "dr_2017_2026_forensic_quotes.json").write_text(json.dumps(forensic_quotes, indent=2), encoding="utf-8")

    print("\n--- TABLE 1: RHETORIC, STRUCTURE & CITATION SHIFT (DR 2017-2026) ---")
    cols1 = [
        "report_year", "n_pages", "n_words", "alarm_per_10k_words",
        "uncertainty_per_10k_words", "alarm_to_uncertainty_ratio",
        "urls_academic_inst", "urls_news_media", "urls_activist_substack_blog",
    ]
    print(df_struct[cols1].to_string(index=False))

    print("\n--- TABLE 2: DEFECT & INSTITUTIONAL DISCLOSURE MATRIX (DR 2017-2026) ---")
    print(df_def.to_string(index=False))

    print("\n--- TABLE 3: INDIA PRINTED APPENDIX VS ARCHIVED CSV CHECK ---")
    show_ind = [c for c in ["report_year", "dataset_version", "v2x_libdem", "ldi_rank", "v2x_polyarchy", "edi_rank", "v2x_liberal", "lci_rank", "v2xdl_delib_sd", "printed_india_primary_line"] if c in df_ind.columns]
    print(df_ind[show_ind].to_string(index=False))

    print("\n--- CORRUPTED SD BUG BLAST RADIUS BY EDITION ---")
    if len(df_sd):
        print(df_sd.groupby("report_year").agg(flagged_rows=("page", "count"), pages=("page", lambda s: sorted(set(s)))).to_string())
    else:
        print("No rows flagged by heuristic (verify appendix layout).")


if __name__ == "__main__":
    main()
