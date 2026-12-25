#!/usr/bin/env python3
"""Build a print-ready PDF combining docs/figure-explainers.md and its embedded figures.

Requires WeasyPrint (`pip install weasyprint`) and Markdown (`pip install markdown`).
Run from the repository root:
    python3 scripts/build_figure_explainers_pdf.py
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import markdown
from weasyprint import HTML


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Figure Explainers Markdown + images to PDF.")
    parser.add_argument("--input", type=Path, default=Path("docs/figure-explainers.md"))
    parser.add_argument("--output", type=Path, default=Path("docs/V-Dem_Figure_Explainers.pdf"))
    args = parser.parse_args()

    repo_root = Path.cwd()
    md_path = (repo_root / args.input).resolve()
    out_path = (repo_root / args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    md_text = md_path.read_text(encoding="utf-8")

    # Resolve relative ../images/... paths to file:// URIs relative to the Markdown file's directory.
    def rewrite_img(match: re.Match[str]) -> str:
        alt, rel_src = match.group(1), match.group(2)
        resolved = (md_path.parent / rel_src).resolve()
        return f"![{alt}]({resolved.as_uri()})"

    md_text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", rewrite_img, md_text)

    body_html = markdown.markdown(
        md_text,
        extensions=["extra", "toc", "sane_lists"],
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <style>
    @page {{
      size: A4 portrait;
      margin: 18mm 16mm 18mm 16mm;
      @bottom-right {{
        content: "Page " counter(page) " of " counter(pages);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 9pt;
        color: #555;
      }}
    }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 10pt;
      line-height: 1.48;
      color: #1a1a1a;
    }}
    h1 {{
      font-size: 20pt;
      margin-bottom: 6px;
      border-bottom: 2px solid #222;
      padding-bottom: 6px;
    }}
    h2 {{
      font-size: 14pt;
      margin-top: 22px;
      page-break-after: avoid;
      border-bottom: 1px solid #ddd;
      padding-bottom: 3px;
    }}
    h3 {{
      font-size: 11pt;
      margin-top: 12px;
      page-break-after: avoid;
    }}
    img {{
      display: block;
      max-width: 100%;
      max-height: 92mm;
      width: auto;
      height: auto;
      margin: 10px auto 12px auto;
      border: 1px solid #ddd;
      page-break-inside: avoid;
    }}
    blockquote {{
      margin: 10px 0;
      padding: 8px 12px;
      border-left: 3px solid #4a6fa5;
      background: #f5f8fb;
      page-break-inside: avoid;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 9pt;
      background: #f2f2f2;
      padding: 1px 3px;
      border-radius: 3px;
    }}
  </style>
</head>
<body>
{body_html}
</body>
</html>
"""

    HTML(string=html, base_url=str(md_path.parent)).write_pdf(str(out_path))
    print(f"Wrote PDF: {out_path}")


if __name__ == "__main__":
    main()