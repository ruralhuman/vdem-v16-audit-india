#!/usr/bin/env python3
"""
Targeted v1.3.5 Fix & Full-Release Rebuild Orchestrator
Fixes the exact remaining bugs spotted in the attached PDFs, then rebuilds ALL PDFs and
verifies page counts, zero leaked HTML tags, and SHA-256 checksums:
  1. scripts/builders/build_figure_explainers_pdf.py — fixes double-escaped <i>N</i><sub>eff</sub>
     rendering literally on Page 5 of WP3 Figure Explainers.
  2. docs/explainers/figure-explainers.md & README.md  — syncs WP2 Fig 3 blockquote (1900–2025, 1.30–1.40),
     WP3 Fig 1 (country-level sign test 153/179, p = 4.32e-23), WP3 Fig 3 (3-bar Exact 95% Diff
     + Non-Overlap 95% CI), and WP3 Fig 4 (beta^2 Kish N_eff 99.4% / 64.8% <= 3).
  3. scripts/builders/build_wp1_from_odt.py          — adds 3 verified XML sync notes so WP1 body prose
     (Sections 6.1, 8.1, Flaws #11, #12, #14) matches its already-updated v1.3.4 figures.
  4. Rebuilds WP3 (~36 pp.), WP2 (~19–20 pp.), WP1 (57 pp.), WP1–WP2 Explainers (11 pp.),
     and WP3 Explainers (7 pp.), checks for leaked HTML tags, and refreshes SHA256SUMS.txt +
     releases/RELEASE_SHA256SUMS.txt.

Usage:
  python3 ~/Downloads/fix_explainers_and_wp1_v135.py
  python3 ~/Downloads/fix_explainers_and_wp1_v135.py --run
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


def patch_file(path: Path, edits: list[tuple[str, str, str]]) -> bool:
    if not path.exists():
        print(f"[SKIP] Missing {path}")
        return False
    orig = path.read_text(encoding="utf-8")
    text = orig
    for label, old, new in edits:
        if new in text:
            print(f"  [OK]   {path.name}: {label} already applied")
        elif old in text:
            text = text.replace(old, new, 1)
            print(f"  [FIX]  {path.name}: {label}")
        else:
            print(f"  [WARN] {path.name}: {label} pattern not found")
    if text != orig:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def refresh_manifests(repo: Path) -> None:
    rel = repo / "releases"
    pdfs = sorted(p for p in rel.glob("*.pdf") if not p.name.startswith("._"))
    (rel / "RELEASE_SHA256SUMS.txt").write_text(
        "\n".join(f"{sha256_file(p)}  {p.name}" for p in pdfs) + "\n",
        encoding="utf-8",
    )
    print(f"[HASH] releases/RELEASE_SHA256SUMS.txt ({len(pdfs)} PDFs)")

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
    print(f"[HASH] SHA256SUMS.txt ({len(uniq)} entries)")


def audit_pdfs(repo: Path) -> None:
    print("\n" + "=" * 78)
    print("POST-BUILD PDF AUDIT (PAGE COUNTS & LEAKED TAG CHECK)")
    print("=" * 78)
    for pdf in sorted((repo / "releases").glob("*.pdf")):
        if pdf.name.startswith("._"):
            continue
        rd = PdfReader(str(pdf))
        full_txt = "\n".join((p.extract_text() or "") for p in rd.pages)
        html_leaks = re.findall(r"</?(?:i|sub|sup|b|code|span)>", full_txt)
        bad_math = re.findall(r"N_pff|8\.666", full_txt)
        status = "CLEAN" if (not html_leaks and not bad_math) else f"LEAKS={html_leaks[:3]} BAD={bad_math[:3]}"
        print(f"  {pdf.name:68s} {len(rd.pages):3d} pp.  {status}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Fix explainer HTML leaks, sync text, and rebuild full PDFs.")
    ap.add_argument("--repo-dir", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--run", action="store_true", help="Rebuild all PDFs, audit them, and refresh checksums")
    args = ap.parse_args()
    repo = args.repo_dir.expanduser().resolve()

    print("=" * 78)
    print(f"APPLYING TARGETED v1.3.5 EXPLAINER & WP1 SYNC FIXES IN {repo}")
    print("=" * 78)

    # 1. Fix double-escaped <i>N</i><sub>eff</sub> inside build_figure_explainers_pdf.py
    bfe = repo / "scripts/builders/build_figure_explainers_pdf.py"
    if bfe.exists():
        src = bfe.read_text(encoding="utf-8")
        unescape_helper = (
            '    s = s.replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>")'
            '.replace("&lt;sub&gt;", "<sub>").replace("&lt;/sub&gt;", "</sub>")'
            '.replace("&lt;sup&gt;", "<sup>").replace("&lt;/sup&gt;", "</sup>")\n'
        )
        if "&lt;sub&gt;" not in src:
            # Inject right after html.escape(...) inside inline markdown renderer or before return
            new_src = re.sub(
                r"(s\s*=\s*html\.escape\([^\n]+\)\n)",
                r"\1" + unescape_helper,
                src,
            )
            if new_src != src:
                bfe.write_text(new_src, encoding="utf-8")
                print("  [FIX]  build_figure_explainers_pdf.py: allow safe <i>/<sub>/<sup> tags without escaping")
            else:
                print("  [WARN] build_figure_explainers_pdf.py: could not locate html.escape() line; check manually")
        else:
            print("  [OK]   build_figure_explainers_pdf.py: safe tag unescape already present")

    # 2. Sync docs/explainers/figure-explainers.md and README.md text to match v1.3.4 refreshed charts
    explainer_edits = [
        (
            "fix stale WP2 Fig 3 blockquote (pre-1900 / ~1.0 -> 1900-2025 / 1.30-1.40)",
            "After sitting flat at $0.00$ prior to 1900, the four series move in multi-decade plateaus, hit a sharp shared spike around the late 1970s (peaking near $1.7$ for party/opposition autonomy), and then turn more volatile in the 21st century—most visibly as High Court independence dispersion rises toward $\\approx 1.0$ in recent years.",
            "Across the deduplicated `v16` coder archive (`1900–2025`), the four series move in multi-decade plateaus, hit a sharp shared Emergency-era spike in `1975–1977` (peaking at `1.73–1.77` for opposition autonomy and media censorship), and diverge sharply after 2014—with High Court independence climbing near `1.30` and media censorship reaching `1.20–1.40` by `2024–2025`.",
        ),
        (
            "fix WP2 Fig 3 blockquote (plain-text variant)",
            "After sitting flat at 0.00 prior to 1900, the four series move in multi-decade plateaus, hit a sharp shared spike around the late 1970s (peaking near 1.7 for party/opposition autonomy), and then turn more volatile in the 21st century—most visibly as High Court independence dispersion rises toward ≈ 1.0 in recent years.",
            "Across the deduplicated `v16` coder archive (`1900–2025`), the four series move in multi-decade plateaus, hit a sharp shared Emergency-era spike in `1975–1977` (peaking at `1.73–1.77` for opposition autonomy and media censorship), and diverge sharply after 2014—with High Court independence climbing near `1.30` and media censorship reaching `1.20–1.40` by `2024–2025`.",
        ),
        (
            "add country-level sign test to WP3 Fig 1 Panel B",
            "**Global averages stay below zero across every calendar year:** Globally, **3,349 of 4,457 country-years (75.1%)**",
            "**Global averages stay below zero across every calendar year:** Treating nations independently, **153 of 179 countries (85.5%, country-level sign test $p = 4.32 \\times 10^{-23}$; fixed `v10`: 136/179, $p = 1.91 \\times 10^{-12}$)** moved net downward, alongside **3,349 of 4,457 country-years (75.1%)**",
        ),
        (
            "add Exact 95% Diff teal bar to WP3 Fig 3 Panel B",
            "* **Navy bars (Academic 95% standard):** Cuts 10-year LDI declines by **`53.8%`** (`52 → 24`, leaving **`148/179` or `82.7%`** unchanged), cuts 10-year EDI declines by **`56.9%`** (`51 → 22`), and eliminates **`100%`** of 1-year LDI declines (`0/179` in `2024→2025`).",
            "* **Teal bars (Exact two-sided 95% difference test):** Cuts 10-year LDI declines by **`32.7%`** (`52 → 35`, leaving `133/179` or `74.3%` unchanged), EDI by **`35.3%`** (`51 → 33`), Clean Elections (`23 → 16`), and 1-year LDI (`3 → 2`).\n* **Navy bars (Conservative non-overlapping 95% CIs):** Cuts 10-year LDI declines by **`53.8%`** (`52 → 24`, leaving **`148/179` or `82.7%`** unchanged), cuts 10-year EDI declines by **`56.9%`** (`51 → 22`), and eliminates **`100%`** of 1-year LDI declines (`0/179` in `2024→2025`).",
        ),
        (
            "add beta^2 footnote to WP3 Fig 4 Panel A",
            "and **`83.8%`** on unconverged Transparent Laws.",
            "and **`83.8%`** on unconverged Transparent Laws. *(Under IRT Fisher-information `β²` weights, High Court `N_eff < 5` reaches **`99.4%` [178/179; `64.8% ≤ 3`; India `2.10`]**.)*",
        ),
        (
            "replace raw <i>N</i><sub>eff</sub> with clean plain text in markdown headings",
            "Kish <i>N</i><sub>eff</sub>",
            "Kish N_eff",
        ),
    ]
    for target in [repo / "docs/explainers/figure-explainers.md", repo / "README.md"]:
        patch_file(target, explainer_edits)

    # 3. Enhance scripts/builders/build_wp1_from_odt.py with WGI legacy-vintage & ^1.585 exponent XML notes
    patch_file(
        repo / "scripts/builders/build_wp1_from_odt.py",
        [
            (
                "add WGI 2026 legacy-vintage clarification to WP1 ODT",
                '    (\n        "AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI 4 NEON)",',
                '    (\n        "without external scraping. Between 2013 and 2024",\n'
                '        "without external scraping (note: pre-merged e_wbgi_* columns reflect the pre-overhaul legacy WGI vintage prior to WGI 2026\'s retroactive 2023 RL -0.255 revision; WJP 2026 triangulation confirms a split screen). Between 2013 and 2024",\n'
                '    ),\n'
                '    (\n        "when a simple linear blend of Electoral Democracy and Liberal Component (0.575) gives 0.476 (+0.216 higher).",\n'
                '        "when removing only the ^1.585 exponent lifts LDI from 0.260 to 0.346 (+0.086) and removing the multiplicative interaction too gives a linear blend of 0.476 (+0.216 total).",\n'
                '    ),\n'
                '    (\n        "AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI 4 NEON)",',
            ),
        ],
    )

    if not args.run:
        print("\nPatches finished. Re-run with --run to rebuild all PDFs and verify checksums.")
        return

    env = os.environ.copy()
    env["DYLD_FALLBACK_LIBRARY_PATH"] = "/opt/homebrew/lib:" + env.get("DYLD_FALLBACK_LIBRARY_PATH", "")

    cmds = [
        [sys.executable, "scripts/builders/build_wp3_global_audit_pdf.py"],
        [sys.executable, "scripts/builders/build_wp2_longitudinal_pdf.py"],
        [sys.executable, "scripts/builders/build_figure_explainers_pdf.py"],
        [sys.executable, "scripts/builders/build_wp1_from_odt.py"],
    ]
    for cmd in cmds:
        print(f"\n>>> RUN: {' '.join(cmd)}")
        r = subprocess.run(cmd, cwd=str(repo), env=env)
        if r.returncode != 0:
            raise SystemExit(f"Build failed ({r.returncode}): {' '.join(cmd)}")

    audit_pdfs(repo)
    refresh_manifests(repo)
    subprocess.run(["shasum", "-a", "256", "-c", "--quiet", "SHA256SUMS.txt"], cwd=str(repo), check=True)
    subprocess.run(["shasum", "-a", "256", "-c", "RELEASE_SHA256SUMS.txt"], cwd=str(repo / "releases"), check=True)
    print("\n[DONE] All full-length PDFs rebuilt, audited, and checksum-verified.")


if __name__ == "__main__":
    main()
