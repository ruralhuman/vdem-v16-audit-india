#!/usr/bin/env python3
"""
Apply all 7 final pre-release QA fixes for V-Dem Audit Trilogy v1.4.0,
re-render affected PDFs via WeasyPrint / LibreOffice on macOS, verify
the compiled outputs with pypdf, and refresh SHA-256 manifests.

Usage:
  python3 scripts/maintenance/apply_v140_final_7_fixes.py --dry-run
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/maintenance/apply_v140_final_7_fixes.py
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
RELEASES_DIR = REPO_ROOT / "releases"

# Directories to scan for source MD / HTML / PY / TEX files
SCAN_ROOTS = [
    REPO_ROOT / "README.md",
    REPO_ROOT / "docs",
    REPO_ROOT / "scripts",
    REPO_ROOT / "outputs" / "dr_forensics" / "latex",
    REPO_ROOT / "local_build",
    RELEASES_DIR,
]
SKIP_NAMES = {"apply_v140_final_7_fixes.py", ".git", ".venv", "__pycache__"}


def iter_text_files(exts: tuple[str, ...]) -> list[Path]:
    found: list[Path] = []
    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        if root.is_file():
            if root.suffix.lower() in exts:
                found.append(root)
            continue
        for p in sorted(root.rglob("*")):
            if any(part in SKIP_NAMES for part in p.parts):
                continue
            if p.is_file() and p.suffix.lower() in exts:
                found.append(p)
    return found


def patch_file(
    path: Path,
    transform: Callable[[str], str],
    label: str,
    dry_run: bool,
) -> bool:
    raw = path.read_text(encoding="utf-8", errors="replace")
    updated = transform(raw)
    if updated == raw:
        return False
    rel = path.relative_to(REPO_ROOT)
    print(f"  [{'DRY-RUN' if dry_run else 'PATCHED'}] ({label}) {rel}")
    if not dry_run:
        path.write_text(updated, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# FIX 1: Full Visual Explainer HTML CSS tightening (18 pp -> exact 17 pp)
# ---------------------------------------------------------------------------
def fix_1_full_explainer_css(dry_run: bool) -> list[Path]:
    print("\n[1/7] Tightening Full Visual Explainer CSS (fix Page 4 orphan spillover)...")
    changed: list[Path] = []
    candidates = [
        p
        for p in iter_text_files((".html", ".py"))
        if "visual_explainer" in p.name.lower() or "explainer_full" in p.name.lower()
    ]

    def transform(text: str) -> str:
        # Only touch files containing the exact Full Visual Explainer CSS rules
        if "padding: 18px 22px 15px 22px;" not in text:
            return text
        text = text.replace(
            "padding: 18px 22px 15px 22px;",
            "padding: 15px 22px 13px 22px;",
        )
        text = text.replace(
            "padding: 6.5px 9px;",
            "padding: 5px 9px;",
        )
        text = text.replace(
            "padding: 7px 9px;",
            "padding: 6px 9px;",
        )
        text = re.sub(
            r"(\.callout\s*\{[^}]*?)margin:\s*10px\s+0;",
            r"\1margin: 8px 0;",
            text,
            flags=re.S,
        )
        return text

    for p in candidates:
        if patch_file(p, transform, "Fix 1: Full Explainer CSS", dry_run):
            changed.append(p)
    return changed


# ---------------------------------------------------------------------------
# FIX 2: Formal Errata — "16-Page Forensic Companion" -> "34-Page Forensic Companion"
# ---------------------------------------------------------------------------
def fix_2_errata_page_count(dry_run: bool) -> list[Path]:
    print("\n[2/7] Updating Formal Errata reference (16-Page -> 34-Page Forensic Companion)...")
    changed: list[Path] = []
    for p in iter_text_files((".md", ".html", ".py", ".tex")):
        if "errata" not in str(p).lower():
            continue
        if patch_file(
            p,
            lambda s: s.replace("16-Page Forensic Companion", "34-Page Forensic Companion"),
            "Fix 2: Errata 34-Page ref",
            dry_run,
        ):
            changed.append(p)
    return changed


# ---------------------------------------------------------------------------
# FIX 3: 10-Year Forensic Companion — stray backslash before ${DYLD_FALLBACK_LIBRARY_PATH:-}
# ---------------------------------------------------------------------------
def fix_3_companion_dyld_escape(dry_run: bool) -> list[Path]:
    print("\n[3/7] Removing stray backslash in \\${DYLD_FALLBACK_LIBRARY_PATH:-}...")
    changed: list[Path] = []

    def transform(text: str) -> str:
        # Handle both single backslash in HTML/MD/TEX and double-escaped literal in Python generators
        text = text.replace(r"\\${DYLD_FALLBACK_LIBRARY_PATH:-}", "${DYLD_FALLBACK_LIBRARY_PATH:-}")
        text = text.replace(r"\${DYLD_FALLBACK_LIBRARY_PATH:-}", "${DYLD_FALLBACK_LIBRARY_PATH:-}")
        return text

    for p in iter_text_files((".md", ".html", ".py", ".tex")):
        if "dr_forensic" not in str(p).lower() and "forensic-companion" not in str(p).lower():
            continue
        if patch_file(p, transform, "Fix 3: DYLD escape", dry_run):
            changed.append(p)
    return changed


# ---------------------------------------------------------------------------
# FIX 4: WP3 Global Audit — Tokenizer Reconciliation cross-ref & Section 9 (v1.3.4 -> v1.4.0)
# ---------------------------------------------------------------------------
def fix_4_wp3_crossref_and_sec9(dry_run: bool) -> list[Path]:
    print("\n[4/7] Fixing WP3 Tokenizer Reconciliation cross-ref and Section 9 version tag...")
    changed: list[Path] = []

    def transform(text: str) -> str:
        # 4a. Scope Section 8.1 vs 8.2 fix strictly to the Tokenizer Reconciliation block/paragraph
        def fix_tokenizer_block(m: re.Match[str]) -> str:
            block = m.group(0)
            block = re.sub(r"\bSection\s+8\.1\b", "Section 8 (Table 8.1b)", block)
            block = re.sub(r"\bSection\s+8\.2\b", "Section 8.1 (Table 8.2)", block)
            return block

        text = re.sub(
            r"Tokenizer\s+Reconciliation.{0,900}",
            fix_tokenizer_block,
            text,
            flags=re.S | re.I,
        )

        # 4b. Update Section 9 heading from (v1.3.4) -> (v1.4.0) without touching errata filenames
        text = re.sub(
            r"((?:^|\n|>)#{0,3}\s*9\.?\s+[^\n<]{0,120})\(v1\.3\.4\)",
            r"\1(v1.4.0)",
            text,
        )
        return text

    for p in iter_text_files((".md", ".html", ".py")):
        low = str(p).lower()
        if not any(k in low for k in ("wp3", "democracy_reports", "global_audit")):
            continue
        if patch_file(p, transform, "Fix 4: WP3 Sec 8/9", dry_run):
            changed.append(p)
    return changed


# ---------------------------------------------------------------------------
# FIX 5: WP2 Longitudinal Audit — residual v1.3.6 in Table 2.1 caption & BibTeX
# ---------------------------------------------------------------------------
def fix_5_wp2_version_tags(dry_run: bool) -> list[Path]:
    print("\n[5/7] Updating WP2 residual v1.3.6 strings (Table 2.1 caption & BibTeX)...")
    changed: list[Path] = []

    def transform(text: str) -> str:
        text = re.sub(
            r"(Longitudinal\s+Audit\s*[·•-]\s*)v1\.3\.6\b",
            r"\1v1.4.0",
            text,
        )
        text = re.sub(
            r"(version\s*=\s*\{)1\.3\.6(\})",
            r"\g<1>1.4.0\2",
            text,
        )
        return text

    for p in iter_text_files((".md", ".html", ".py", ".tex")):
        low = str(p).lower()
        if not any(k in low for k in ("wp2", "cross-version", "longitudinal")):
            continue
        if patch_file(p, transform, "Fix 5: WP2 v1.4.0", dry_run):
            changed.append(p)
    return changed


# ---------------------------------------------------------------------------
# FIX 6: README.md page counts (12 -> 11, 18 -> 17) & +1.78x -> 1.78x
# ---------------------------------------------------------------------------
def fix_6_readme_counts(dry_run: bool) -> list[Path]:
    print("\n[6/7] Updating README.md page counts and DR Fig 1 multiplier notation...")
    changed: list[Path] = []
    readme = REPO_ROOT / "README.md"
    if not readme.exists():
        print("  [WARN] README.md not found at repo root.")
        return changed

    def transform(text: str) -> str:
        text = text.replace(
            "Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (12 pages)",
            "Non-expert walkthrough for WP1 Figs 1–6 & WP2 Figs 1–3 (11 pages)",
        )
        text = text.replace(
            "Non-expert illustrated synthesis of White Papers I–III (18 pages, 14 charts, analogies & glossary)",
            "Non-expert illustrated synthesis of White Papers I–III (17 pages, 14 charts, analogies & glossary)",
        )
        text = text.replace("`+1.78×`", "`1.78×`")
        return text

    if patch_file(readme, transform, "Fix 6: README counts", dry_run):
        changed.append(readme)
    return changed


# ---------------------------------------------------------------------------
# FIX 7: WP1 ODT — trim height by 2% on Plates A.11 & A.12 to avoid 2-3px footer shave
# ---------------------------------------------------------------------------
def fix_7_wp1_odt_plates_11_12(dry_run: bool, scale: float = 0.98) -> Path | None:
    print("\n[7/7] Trimming WP1 ODT Plates A.11 & A.12 frame dimensions by 2%...")
    odt_candidates = list(REPO_ROOT.rglob("VDem_v16_Methodological_Audit_India*.odt"))
    if not odt_candidates:
        print("  [SKIP] No WP1 .odt file found under repository.")
        return None

    odt_path = sorted(odt_candidates)[-1]
    rel = odt_path.relative_to(REPO_ROOT)

    with zipfile.ZipFile(odt_path, "r") as zin:
        xml_bytes = zin.read("content.xml")
        xml_text = xml_bytes.decode("utf-8")

    # Find draw:frame blocks that correspond to Plate A.11 / A.12 (Flaw #11 / #12).
    # Strategy: match either frames whose href/name references flaw_11/flaw_12 OR
    # the first draw:frame following text markers "Plate A.11" / "Plate A.12" / "Flaw #11" / "Flaw #12".
    dim_rx = re.compile(r'(svg:(?:width|height)=")([0-9.]+)(cm|mm|in|pt)(")')

    def shrink_dims(frame_xml: str) -> str:
        def _scale(m: re.Match[str]) -> str:
            val = float(m.group(2)) * scale
            return f"{m.group(1)}{val:.4f}{m.group(3)}{m.group(4)}"

        return dim_rx.sub(_scale, frame_xml)

    hits = 0

    # Pass A: direct filename/name match inside <draw:frame ...>...</draw:frame>
    def _replace_named_frame(m: re.Match[str]) -> str:
        nonlocal hits
        frame = m.group(0)
        if re.search(r"flaw[_\-\s]?1[12]\b|plate[_\-\s]?a\.?1[12]\b", frame, re.I):
            hits += 1
            return shrink_dims(frame)
        return frame

    new_xml = re.sub(r"<draw:frame\b[^>]*>.*?</draw:frame>", _replace_named_frame, xml_text, flags=re.S)

    # Pass B (fallback if LibreOffice renamed embedded images to Pictures/100002010000....png):
    # Locate the caption/heading for Plate A.11 / Flaw #11 and Plate A.12 / Flaw #12,
    # and shrink the single draw:frame within the next 1,500 chars.
    if hits == 0:
        for marker in (r"(?:Plate\s+A\.11|Flaw\s*#?11\b)", r"(?:Plate\s+A\.12|Flaw\s*#?12\b)"):
            pattern = re.compile(
                rf"({marker}.{{0,1500}}?)(<draw:frame\b[^>]*>.*?</draw:frame>)",
                flags=re.S | re.I,
            )

            def _replace_after_marker(m: re.Match[str]) -> str:
                nonlocal hits
                hits += 1
                return m.group(1) + shrink_dims(m.group(2))

            new_xml, n = pattern.subn(_replace_after_marker, new_xml, count=1)

    if hits == 0 or new_xml == xml_text:
        print(f"  [WARN] Could not isolate Plates A.11/A.12 frames in {rel}; inspect manually.")
        return None

    print(f"  [{'DRY-RUN' if dry_run else 'PATCHED'}] (Fix 7: ODT Plates A.11-12, {hits} frames @ {scale:.0%}) {rel}")
    if dry_run:
        return odt_path

    # Backup original ODT
    backup = odt_path.with_suffix(".odt.bak")
    if not backup.exists():
        shutil.copy2(odt_path, backup)

    # Repack ODT preserving ODF requirement: uncompressed 'mimetype' as first ZIP entry
    tmp_odt = odt_path.with_suffix(".odt.tmp")
    with zipfile.ZipFile(odt_path, "r") as zin, zipfile.ZipFile(tmp_odt, "w") as zout:
        if "mimetype" in zin.namelist():
            zout.writestr("mimetype", zin.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for item in zin.infolist():
            if item.filename == "mimetype":
                continue
            data = new_xml.encode("utf-8") if item.filename == "content.xml" else zin.read(item.filename)
            zout.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)

    tmp_odt.replace(odt_path)
    return odt_path


# ---------------------------------------------------------------------------
# Re-render PDFs on macOS (WeasyPrint + LibreOffice)
# ---------------------------------------------------------------------------
def run_cmd(cmd: list[str], env: dict[str, str] | None = None) -> None:
    print(f"  $ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=REPO_ROOT, env=env, check=True)


def rebuild_pdfs(dry_run: bool, odt_path: Path | None) -> None:
    print("\n[REBUILD] Re-rendering updated PDFs...")
    if dry_run:
        print("  [DRY-RUN] Skipping PDF rendering and checksum regeneration.")
        return

    env = os.environ.copy()
    hb = "/opt/homebrew/lib"
    env["DYLD_FALLBACK_LIBRARY_PATH"] = f"{hb}:{env.get('DYLD_FALLBACK_LIBRARY_PATH', '')}".rstrip(":")

    # 1) Direct WeasyPrint render for any standalone HTML -> release PDF pairs
    html_to_pdf_pairs = [
        (
            "VDem_India_Trilogy_Visual_Explainer_Full.html",
            RELEASES_DIR / "VDem_India_Trilogy_Visual_Explainer_Full.pdf",
        ),
        (
            "VDem_Formal_Errata_Technical_Inquiry_v1.4.0.html",
            RELEASES_DIR / "VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf",
        ),
        (
            "dr-forensic-companion-v1.4.0.html",
            RELEASES_DIR / "VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf",
        ),
    ]

    for html_name, pdf_out in html_to_pdf_pairs:
        matches = [p for p in REPO_ROOT.rglob(html_name) if ".git" not in p.parts]
        if matches:
            src_html = matches[0]
            run_cmd([sys.executable, "-m", "weasyprint", str(src_html), str(pdf_out)], env=env)
        else:
            print(f"  [INFO] {html_name} not found directly; checking builder scripts...")

    # 2) Run WP2, WP3, and DR companion builders if present
    builder_patterns = [
        "scripts/dr_forensics/06_build_manuscript_pdf_weasyprint.py",
        "scripts/builders/*wp2*.py",
        "scripts/builders/*longitudinal*.py",
        "scripts/builders/*wp3*.py",
        "scripts/builders/*global*.py",
        "scripts/builders/*errata*.py",
        "scripts/builders/*visual_explainer*.py",
    ]
    seen: set[Path] = set()
    for pat in builder_patterns:
        for script in sorted(REPO_ROOT.glob(pat)):
            if script in seen or not script.is_file():
                continue
            seen.add(script)
            run_cmd([sys.executable, str(script)], env=env)

    # 3) LibreOffice headless export for WP1 ODT -> PDF
    soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if odt_path and Path(soffice).exists():
        RELEASES_DIR.mkdir(parents=True, exist_ok=True)
        run_cmd([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(RELEASES_DIR), str(odt_path)])
        exported = RELEASES_DIR / (odt_path.stem + ".pdf")
        target = RELEASES_DIR / "VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf"
        if exported.exists() and exported != target:
            shutil.move(str(exported), str(target))
            print(f"  [MOVED] {exported.name} -> {target.name}")
    elif odt_path:
        print("  [INFO] LibreOffice 'soffice' not found; export the patched .odt to PDF via LibreOffice GUI.")


# ---------------------------------------------------------------------------
# Post-build verification with pypdf
# ---------------------------------------------------------------------------
def verify_pdfs(dry_run: bool) -> None:
    if dry_run:
        return
    print("\n[VERIFY] Checking compiled release PDFs with pypdf...")
    try:
        from pypdf import PdfReader
    except ImportError:
        print("  [WARN] pypdf not installed in active venv; skipping PDF assertions.")
        return

    checks = [
        (
            "VDem_India_Trilogy_Visual_Explainer_Full.pdf",
            17,
            [],
            ["PAGE 17 OF 17"],
        ),
        (
            "VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf",
            1,
            ["16-Page Forensic Companion"],
            ["34-Page Forensic Companion"],
        ),
        (
            "VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf",
            34,
            [r"\${DYLD_FALLBACK_LIBRARY_PATH"],
            ["${DYLD_FALLBACK_LIBRARY_PATH:-}"],
        ),
        (
            "VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf",
            None,
            ["(v1.3.4)"],
            ["Table 8.1b", "Table 8.2"],
        ),
        (
            "VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf",
            None,
            ["1.3.6"],
            ["1.4.0"],
        ),
    ]

    all_ok = True
    for fname, expected_pages, forbidden, required in checks:
        fpath = RELEASES_DIR / fname
        if not fpath.exists():
            print(f"  [MISS] {fname} not in releases/")
            all_ok = False
            continue
        reader = PdfReader(str(fpath))
        full_text = "\n".join((page.extract_text() or "") for page in reader.pages)
        issues: list[str] = []
        if expected_pages is not None and len(reader.pages) != expected_pages:
            issues.append(f"pages={len(reader.pages)} (expected {expected_pages})")
        for bad in forbidden:
            if bad in full_text:
                issues.append(f"forbidden string still present: {bad!r}")
        for req in required:
            if req not in full_text:
                issues.append(f"expected string missing: {req!r}")
        if issues:
            all_ok = False
            print(f"  [FAIL] {fname}: " + "; ".join(issues))
        else:
            print(f"  [PASS] {fname} ({len(reader.pages)} pp.)")

    if not all_ok:
        print("\nSome checks failed — review builder script paths above and re-run.")


def refresh_checksums(dry_run: bool) -> None:
    if dry_run:
        return
    print("\n[CHECKSUMS] Refreshing RELEASE_SHA256SUMS.txt...")
    if RELEASES_DIR.exists():
        pdfs = sorted(
            p.name for p in RELEASES_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in {".pdf", ".odt", ".html"}
        )
        if pdfs:
            res = subprocess.run(
                ["shasum", "-a", "256", *pdfs],
                cwd=RELEASES_DIR,
                capture_output=True,
                text=True,
                check=True,
            )
            (RELEASES_DIR / "RELEASE_SHA256SUMS.txt").write_text(res.stdout, encoding="utf-8")
            print(f"  [OK] Wrote releases/RELEASE_SHA256SUMS.txt ({len(pdfs)} files)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply all 7 final v1.4.0 QA fixes.")
    parser.add_argument("--dry-run", action="store_true", help="Preview patches without writing or rebuilding.")
    parser.add_argument("--no-rebuild", action="store_true", help="Apply source patches only; skip PDF rendering.")
    args = parser.parse_args()

    fix_1_full_explainer_css(args.dry_run)
    fix_2_errata_page_count(args.dry_run)
    fix_3_companion_dyld_escape(args.dry_run)
    fix_4_wp3_crossref_and_sec9(args.dry_run)
    fix_5_wp2_version_tags(args.dry_run)
    fix_6_readme_counts(args.dry_run)
    odt_path = fix_7_wp1_odt_plates_11_12(args.dry_run)

    if not args.no_rebuild:
        rebuild_pdfs(args.dry_run, odt_path)
        verify_pdfs(args.dry_run)
        refresh_checksums(args.dry_run)


if __name__ == "__main__":
    main()