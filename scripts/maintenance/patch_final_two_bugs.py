#!/usr/bin/env python3
"""
Final Polish Patcher (v1.3.5) — Fixes the last 2 micro-bugs spotted in PDF audit:
  1. scripts/builders/build_wp3_global_audit_pdf.py:
     - Uses strip() + substring matching for Table 9.2 predictor labels so raw
       wp3_global_v16_kish_ne_* names ALWAYS render as clean publication labels.
     - Trims card figure max-height (222mm -> 212mm) for generous bottom margin.
  2. scripts/builders/build_figure_explainers_pdf.py + docs/explainers/figure-explainers.md + README.md:
     - Wraps WeasyPrint HTML rendering with _clean_safe_tags() to eliminate literal
       <i>N</i><sub>eff</sub> / <i></i><sub>eff</sub> leaks on Page 5 of WP3 Explainers.
     - Polishes WP3 Fig 1 Panel B wording & Unicode superscripts (10⁻²³, 10⁻¹²).
  3. Rebuilds WP3 PDF + Figure Explainers PDFs, verifies 7/7 PDFs are 100% CLEAN,
     and refreshes SHA256SUMS.txt + releases/RELEASE_SHA256SUMS.txt.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path
from pypdf import PdfReader


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fix_wp3_builder(repo: Path) -> None:
    p = repo / "scripts/builders/build_wp3_global_audit_pdf.py"
    src = p.read_text(encoding="utf-8")

    old_block = (
        '            oy = out_labels.get(str(r["outcome_y"]), str(r["outcome_y"]))\n'
        '            px = pred_labels.get(str(r["predictor_x"]), str(r["predictor_x"]))'
    )
    new_block = (
        '            oy_raw = str(r["outcome_y"]).strip()\n'
        '            px_raw = str(r["predictor_x"]).strip()\n'
        '            oy = out_labels.get(oy_raw, oy_raw)\n'
        '            if px_raw in pred_labels:\n'
        '                px = pred_labels[px_raw]\n'
        '            elif "raw_sd" in px_raw:\n'
        '                px = "V-Dem Raw Inter-Coder SD (4-Indicator Mean)"\n'
        '            elif "max_min_beta" in px_raw:\n'
        '                px = "V-Dem IRT Weight Ratio (Max/Min *_beta)"\n'
        '            elif "neff_ratio" in px_raw:\n'
        '                px = "V-Dem Kish Effective Sample Ratio (N_eff / nr)"\n'
        '            elif "polyarchy_sd" in px_raw:\n'
        '                px = "V-Dem EDI Posterior SD (v2x_polyarchy_sd)"\n'
        '            else:\n'
        '                px = px_raw'
    )
    if old_block in src:
        src = src.replace(old_block, new_block, 1)
        print("  [FIX]  build_wp3_global_audit_pdf.py: Table 9.2 substring label matching")
    elif 'elif "raw_sd" in px_raw:' in src:
        print("  [OK]   build_wp3_global_audit_pdf.py: Table 9.2 substring matching already applied")
    else:
        print("  [WARN] build_wp3_global_audit_pdf.py: could not locate Table 9.2 lookup lines")

    if "figure.card-fig img { max-height: 222mm; }" in src:
        src = src.replace(
            "figure.card-fig img { max-height: 222mm; }",
            "figure.card-fig img { max-height: 212mm; }",
            1,
        )
        print("  [FIX]  build_wp3_global_audit_pdf.py: card max-height 222mm -> 212mm")

    p.write_text(src, encoding="utf-8")


def fix_explainer_markdown(repo: Path) -> None:
    edits = [
        (
            "polish WP3 Fig 1 Panel B wording & clean Unicode superscripts",
            "Treating nations independently, **153 of 179 countries (85.5%, country-level sign test $p = 4.32 \\times 10^{-23}$; fixed `v10`: 136/179, $p = 1.91 \\times 10^{-12}$)** moved net downward, alongside **3,349 of 4,457 country-years (75.1%)** moved downward",
            "Treating nations independently, **153 of 179 countries (85.5%, country-level sign test p = 4.32 × 10⁻²³; fixed `v10`: 136/179, p = 1.91 × 10⁻¹²)** moved net downward, alongside **3,349 of 4,457 country-years (75.1%)** revised downward",
        ),
        (
            "clean WP3 Fig 4 beta^2 N_eff note",
            "High Court `N_eff < 5` reaches **`99.4%` [178/179; `64.8% ≤ 3`; India `2.10`]**",
            "High Court Kish N_eff < 5 reaches **`99.4%`** (`178/179`; `64.8% ≤ 3`; India `2.10`)",
        ),
    ]
    for fname in ["docs/explainers/figure-explainers.md", "README.md"]:
        p = repo / fname
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        orig = txt
        for label, old, new in edits:
            if new in txt:
                print(f"  [OK]   {p.name}: {label} already applied")
            elif old in txt:
                txt = txt.replace(old, new, 1)
                print(f"  [FIX]  {p.name}: {label}")
        if txt != orig:
            p.write_text(txt, encoding="utf-8")


def fix_explainer_builder(repo: Path) -> None:
    p = repo / "scripts/builders/build_figure_explainers_pdf.py"
    if not p.exists():
        print(f"  [SKIP] Missing {p}")
        return
    src = p.read_text(encoding="utf-8")
    orig = src

    if "_CLEAN_SAFE_TAGS" not in src:
        helper = (
            "\ndef _clean_safe_tags(html_str: str) -> str:\n"
            "    for old, new in [\n"
            "        (\"&lt;i&gt;\", \"<i>\"),\n"
            "        (\"&lt;/i&gt;\", \"</i>\"),\n"
            "        (\"&lt;sub&gt;\", \"<sub>\"),\n"
            "        (\"&lt;/sub&gt;\", \"</sub>\"),\n"
            "        (\"&lt;sup&gt;\", \"<sup>\"),\n"
            "        (\"&lt;/sup&gt;\", \"</sup>\"),\n"
            "        (\"<i></i><sub>eff</sub>\", \"<i>N</i><sub>eff</sub>\"),\n"
            "    ]:\n"
            "        html_str = html_str.replace(old, new)\n"
            "    return html_str  # _CLEAN_SAFE_TAGS\n"
        )
        new_src = re.sub(
            r"weasyprint\.HTML\(\s*string\s*=\s*([^,\)]+)",
            r"weasyprint.HTML(string=_clean_safe_tags(\1)",
            src,
        )
        if new_src == src:
            new_src = re.sub(
                r"\bHTML\(\s*string\s*=\s*([^,\)]+)",
                r"HTML(string=_clean_safe_tags(\1)",
                src,
            )
        if new_src != src:
            if "def main" in new_src:
                new_src = new_src.replace("def main", helper + "\n\ndef main", 1)
            else:
                new_src = helper + "\n" + new_src
            src = new_src
            print("  [FIX]  build_figure_explainers_pdf.py: wrapped HTML(string=...) with _clean_safe_tags()")
        else:
            print("  [WARN] build_figure_explainers_pdf.py: could not locate HTML(string=...) call")
    else:
        print("  [OK]   build_figure_explainers_pdf.py: _clean_safe_tags() already installed")

    if src != orig:
        p.write_text(src, encoding="utf-8")


def refresh_manifests(repo: Path) -> None:
    rel = repo / "releases"
    pdfs = sorted(p for p in rel.glob("*.pdf") if not p.name.startswith("._"))
    (rel / "RELEASE_SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(p)}  {p.name}" for p in pdfs) + "\n",
        encoding="utf-8",
    )
    roots = [
        "CITATION.cff", "LICENSE", "PromptGuide.md", "README.md", "REPLICATION.md",
        "requirements.txt", "docs", "figures", "images", "outputs", "scripts",
    ]
    tracked: list[Path] = []
    for r in roots:
        p = repo / r
        if p.is_file():
            tracked.append(p)
        elif p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and f.name != ".DS_Store" and not f.name.startswith("._") and "__pycache__" not in f.parts and f.suffix != ".pyc":
                    tracked.append(f)
    uniq = sorted(set(tracked))
    (repo / "SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(f)}  {f.relative_to(repo).as_posix()}" for f in uniq) + "\n",
        encoding="utf-8",
    )
    print(f"[HASH] Refreshed RELEASE_SHA256SUMS.txt ({len(pdfs)} PDFs) & SHA256SUMS.txt ({len(uniq)} entries)")


def audit_all(repo: Path) -> int:
    print("\n" + "=" * 78)
    print("FINAL 7-PDF QUALITY & LEAK AUDIT")
    print("=" * 78)
    failures = 0
    for pdf in sorted((repo / "releases").glob("*.pdf")):
        if pdf.name.startswith("._"):
            continue
        rd = PdfReader(str(pdf))
        txt = "\n".join((pg.extract_text() or "") for pg in rd.pages)
        leaks = re.findall(r"</?(?:i|sub|sup|b|code|span)>", txt)
        raw_cols = re.findall(r"wp3_global_v16_kish_ne_[a-z_]+", txt)
        bad_math = re.findall(r"N_pff|8\.666|10-\s*23", txt)
        if leaks or raw_cols or bad_math:
            failures += 1
            status = f"ISSUES: leaks={leaks[:3]} raw={raw_cols[:2]} math={bad_math[:2]}"
        else:
            status = "CLEAN"
        print(f"  {pdf.name:68s} {len(rd.pages):3d} pp.  {status}")
    return failures


def main() -> None:
    ap = argparse.ArgumentParser(description="Fix remaining 2 micro-bugs in WP3 Table 9.2 and WP3 Explainers.")
    ap.add_argument("--repo-dir", type=Path, default=Path(__file__).resolve().parents[2])
    args = ap.parse_args()
    repo = args.repo_dir.expanduser().resolve()

    print("=" * 78)
    print(f"APPLYING FINAL 2 MICRO-FIXES IN {repo}")
    print("=" * 78)
    fix_wp3_builder(repo)
    fix_explainer_markdown(repo)
    fix_explainer_builder(repo)

    env = os.environ.copy()
    env["DYLD_FALLBACK_LIBRARY_PATH"] = "/opt/homebrew/lib:" + env.get("DYLD_FALLBACK_LIBRARY_PATH", "")
    for script in ["scripts/builders/build_wp3_global_audit_pdf.py", "scripts/builders/build_figure_explainers_pdf.py"]:
        print(f"\n>>> RUN: {script}")
        subprocess.run([sys.executable, script], cwd=str(repo), env=env, check=True)

    failures = audit_all(repo)
    refresh_manifests(repo)
    subprocess.run(["shasum", "-a", "256", "-c", "--quiet", "SHA256SUMS.txt"], cwd=str(repo), check=True)
    subprocess.run(["shasum", "-a", "256", "-c", "RELEASE_SHA256SUMS.txt"], cwd=str(repo / "releases"), check=True)
    if failures == 0:
        print("\n[PERFECT] 7/7 PDFs verified CLEAN and SHA-256 verified.")
    else:
        print(f"\n[WARN] {failures} PDF(s) still flagged above.")


if __name__ == "__main__":
    main()
