#!/usr/bin/env python3
"""
Standalone WeasyPrint Builder — V-Dem Figure Explainers PDFs (v1.4.0)
Reads docs/explainers/figure-explainers.md and compiles two clean, zero-LaTeX-leak PDFs:
  1. releases/VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf  (9 figs)
  2. releases/VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf     (6 figs)

Usage:
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/builders/build_figure_explainers_pdf.py
"""

from __future__ import annotations

import re
from pathlib import Path

import markdown
import weasyprint
from pypdf import PdfReader

REPO = Path(__file__).resolve().parents[2]
FE_MD = REPO / "docs" / "explainers" / "figure-explainers.md"
REL_DIR = REPO / "releases"
REL_DIR.mkdir(parents=True, exist_ok=True)

LATEX_TOKENS = [
    (r"\times", "×"),
    (r"\pm", "±"),
    (r"\le", "≤"),
    (r"\leq", "≤"),
    (r"\ge", "≥"),
    (r"\geq", "≥"),
    (r"\ne", "≠"),
    (r"\neq", "≠"),
    (r"\approx", "≈"),
    (r"\rightarrow", "→"),
    (r"\leftrightarrow", "↔"),
    (r"\to", "→"),
    (r"\Delta_0", "Δ<sub>0</sub>"),
    (r"\Delta", "Δ"),
    (r"\Sigma", "Σ"),
    (r"\sigma", "σ"),
    (r"\beta", "β"),
    (r"\alpha", "α"),
    (r"\rho", "ρ"),
    (r"\cdot", "·"),
]

SUP_MAP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")


def _convert_math(expr: str) -> str:
    s = expr.strip()
    for k, v in LATEX_TOKENS:
        s = s.replace(k, v)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\^\{([0-9+\-]+)\}", lambda m: m.group(1).translate(SUP_MAP), s)
    s = re.sub(r"_\{([0-9a-zA-Z]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"_([0-9r])\b", r"<sub>\1</sub>", s)
    s = s.replace("{", "").replace("}", "").replace(r"\,", " ").replace(r"\;", " ")
    return s


def clean_math(md_text: str) -> str:
    md_text = re.sub(r"\$\$([^$]+?)\$\$", lambda m: f"\n`{_convert_math(m.group(1))}`\n", md_text)
    md_text = re.sub(r"(?<!\\)\$([^$\n]{1,120}?)(?<!\\)\$", lambda m: _convert_math(m.group(1)), md_text)
    # Also fix bare Unicode subscript zero so DejaVu renders cleanly
    md_text = md_text.replace("Δ₀", "Δ<sub>0</sub>").replace("N_eff", "<i>N</i><sub>eff</sub>")
    return md_text


def resolve_images(md_text: str, md_path: Path) -> tuple[str, int, list[str]]:
    resolved = 0
    missing: list[str] = []
    img_idx: dict[str, Path] = {}
    for ext in ("*.png", "*.jpg", "*.jpeg"):
        for p in (REPO / "images").rglob(ext):
            if p.is_file() and not p.name.startswith("._"):
                img_idx.setdefault(p.name, p)

    def repl(m: re.Match) -> str:
        nonlocal resolved
        alt, raw_src = m.group(1), m.group(2).strip().split()[0].strip("<>")
        if raw_src.startswith(("http://", "https://", "file://", "data:")):
            return m.group(0)
        cands = [(md_path.parent / raw_src).resolve(), (REPO / raw_src.lstrip("./")).resolve()]
        target = next((c for c in cands if c.is_file()), None) or img_idx.get(Path(raw_src).name)
        if target and target.is_file():
            resolved += 1
            return f"![{alt}]({target.as_uri()})"
        missing.append(raw_src)
        return m.group(0)

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, md_text), resolved, missing


def make_css(footer_label: str) -> str:
    return f"""
@page {{
    size: A4 portrait;
    margin: 14mm 14mm 15mm 14mm;
    @bottom-left {{
        content: "mutursprache.de (ISSN 3056-6541) · {footer_label}";
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.3pt;
        color: #5A6778;
        border-top: 0.5pt solid #D4DCE5;
        padding-top: 3.5pt;
        width: 80%;
    }}
    @bottom-right {{
        content: "Page " counter(page) " of " counter(pages);
        font-family: "DejaVu Sans", Arial, sans-serif;
        font-size: 7.3pt;
        font-weight: bold;
        color: #13294B;
        border-top: 0.5pt solid #D4DCE5;
        padding-top: 3.5pt;
        width: 20%;
        text-align: right;
    }}
}}
body {{
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 8.5pt;
    line-height: 1.39;
    color: #1A2332;
    margin: 0;
}}
h1 {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 16pt;
    line-height: 1.2;
    color: #13294B;
    border-bottom: 2pt solid #13294B;
    padding-bottom: 5pt;
    margin: 0 0 8pt 0;
}}
h2 {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 11.4pt;
    line-height: 1.22;
    color: #13294B;
    border-left: 3.5pt solid #9E2A2B;
    padding-left: 7pt;
    margin: 0 0 6pt 0;
    page-break-before: always;
    break-before: page;
    page-break-after: avoid;
}}
h2.no-break {{
    page-break-before: auto !important;
    break-before: auto !important;
    margin-top: 12pt;
}}
h3 {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9.2pt;
    color: #9E2A2B;
    margin: 7pt 0 3pt 0;
    page-break-after: avoid;
}}
p {{ margin: 0 0 5pt 0; }}
ul, ol {{ margin: 2pt 0 5.5pt 15pt; padding: 0; }}
li {{ margin-bottom: 2.5pt; }}
blockquote {{
    background: #F6F8FB;
    border-left: 3pt solid #9E2A2B;
    margin: 6pt 0;
    padding: 6pt 9pt;
    font-size: 8.3pt;
    color: #1A2332;
    page-break-inside: avoid;
}}
blockquote p:last-child {{ margin-bottom: 0; }}
code {{
    font-family: "DejaVu Sans Mono", Menlo, monospace;
    font-size: 7.5pt;
    background: #EEF2F7;
    padding: 0.6pt 2.2pt;
    border-radius: 2pt;
    color: #13294B;
}}
img {{
    display: block;
    max-width: 100%;
    max-height: 84mm;
    width: auto;
    height: auto;
    margin: 3pt auto 5pt auto;
    border: 0.5pt solid #D8E0EA;
    page-break-inside: avoid;
}}
hr {{ display: none; }}
a {{ color: #13294B; text-decoration: none; }}
.meta-note {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.8pt;
    color: #475569;
    margin: -3pt 0 8pt 0;
}}
"""


def render_pdf(md_body: str, out_pdf: Path, footer_label: str, fig_pat: str) -> None:
    md_clean = clean_math(md_body)
    md_img, n_imgs, missing = resolve_images(md_clean, FE_MD)
    html_body = markdown.markdown(md_img, extensions=["tables", "fenced_code", "sane_lists"])
    html_body = re.sub(
        r"<h2>(.*?)</h2>",
        lambda m: f"<h2>{m.group(1)}</h2>" if re.search(fig_pat, m.group(1), re.I) else f'<h2 class="no-break">{m.group(1)}</h2>',
        html_body,
        flags=re.S,
    )
    full_html = (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<style>{make_css(footer_label)}</style></head><body>{html_body}</body></html>'
    )
    weasyprint.HTML(string=_clean_safe_tags(full_html), base_url=str(FE_MD.parent)).write_pdf(str(out_pdf))
    rd = PdfReader(str(out_pdf))
    all_t = "\n".join((pg.extract_text() or "") for pg in rd.pages)
    leaks = len(re.findall(r"\$|\\to|\\Delta|\\approx|\\ne\b|\\times", all_t))
    print(f"[BUILT] {out_pdf.name}: {len(rd.pages)} pp., {n_imgs} figs, {leaks} LaTeX leaks, missing={missing}")



def _clean_safe_tags(html_str: str) -> str:
    for old, new in [
        ("&lt;i&gt;", "<i>"),
        ("&lt;/i&gt;", "</i>"),
        ("&lt;sub&gt;", "<sub>"),
        ("&lt;/sub&gt;", "</sub>"),
        ("&lt;sup&gt;", "<sup>"),
        ("&lt;/sup&gt;", "</sup>"),
        ("<i></i><sub>eff</sub>", "<i>N</i><sub>eff</sub>"),
    ]:
        html_str = html_str.replace(old, new)
    return html_str  # _CLEAN_SAFE_TAGS


def main() -> None:
    raw = FE_MD.read_text(encoding="utf-8")

    # 1. WP1-WP2 Figure Explainers PDF
    wp12 = re.sub(r"<!--\s*WP3_FIGURE_EXPLAINERS_START\s*-->.*?<!--\s*WP3_FIGURE_EXPLAINERS_END\s*-->", "", raw, flags=re.S)
    wp12 = re.sub(r"^\* \[WP3 Fig [1-6]:.*\n?", "", wp12, flags=re.M)
    wp12 = wp12.replace("# V-Dem Figure Explainers (White Papers I, II & III)", "# V-Dem Figure Explainers (White Papers I & II)")
    wp12 = re.sub(
        r"Non-expert, publication-ready walkthroughs for all fifteen quantitative figures.*?\n",
        "Non-expert, publication-ready walkthroughs for all nine quantitative figures across **White Paper I** (`v16` single-release India audit, 6 figures) and **White Paper II** (`v5–v16` longitudinal India audit, 3 figures). *Release `v1.4.0` — January 2027.*\n",
        wp12,
        count=1,
    )
    wp12 = wp12.replace(
        "Mathematical and statistical symbols use LaTeX formatting (e.g., $n$, $r$, $p$, $\\Delta_0$).",
        "All mathematical and statistical symbols (e.g., n, r, p, Δ<sub>0</sub>) reflect the underlying audit charts.",
    )
    render_pdf(
        wp12,
        REL_DIR / "VDem_WP1-WP2_Figure_Explainers_India_mutursprache-v1.0-clean.pdf",
        "V-Dem Figure Explainers — White Papers I & II (v1.4.0)",
        r"\bWP[12]\s+Fig\s+\d+",
    )

    # 2. WP3 Figure Explainers PDF
    m_wp3 = re.search(r"<!--\s*WP3_FIGURE_EXPLAINERS_START\s*-->(.*?)<!--\s*WP3_FIGURE_EXPLAINERS_END\s*-->", raw, flags=re.S)
    if not m_wp3:
        raise SystemExit("ERROR: Could not find WP3_FIGURE_EXPLAINERS markers in docs/explainers/figure-explainers.md")
    wp3_idx = "\n".join(re.findall(r"^\* \[WP3 Fig [1-6]:.*$", raw, flags=re.M))
    wp3 = (
        "# V-Dem Figure Explainers — White Paper III (Global & 10-Year Democracy Reports Audit)\n\n"
        "Non-expert, publication-ready walkthroughs for all six 300-DPI quantitative figures in **White Paper III** "
        "(`v5–v16` across 179 polities and `DR 2017–2026`). *Release `v1.4.0` — January 2027.*\n\n"
        + (f"## Quick Index\n\n{wp3_idx}\n\n" if wp3_idx else "")
        + m_wp3.group(1).strip()
        + "\n"
    )
    render_pdf(
        wp3,
        REL_DIR / "VDem_WP3_Figure_Explainers_Global_mutursprache-v1.0-clean.pdf",
        "V-Dem Figure Explainers — White Paper III (Global Audit, v1.4.0)",
        r"\bWP3\s+Fig\s+\d+",
    )


if __name__ == "__main__":
    main()
