#!/usr/bin/env python3
"""
Close out the remaining v1.4.0 QA items:
  - Inspect & patch any residual 1.3.6 in WP2 sources -> rebuild WP2 PDF
  - Verify Fix 1 (17 pp., PAGE 16 OF 17) & Fix 3 (p. 13 DYLD snippet)
  - Check docs/errata/*.md case-insensitively for '16-page'
  - Surgically scale WP1 ODT Plates A.11 & A.12 frames by 98% (via SHA-256 or
    tag-stripped XML match, or explicit --odt-frames indices) -> export via soffice
  - Refresh releases/RELEASE_SHA256SUMS.txt

Usage:
  # 1. Inspect WP2 residual 1.3.6, Companion p. 13, and WP1 ODT frames (no edits):
  python3 scripts/maintenance/finish_v140_remaining_fixes.py --dry-run

  # 2. Apply patches, rebuild PDFs, verify, and refresh RELEASE_SHA256SUMS.txt:
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/maintenance/finish_v140_remaining_fixes.py

  # Optional: if ODT auto-matching can't isolate A.11/A.12, pass the two frame indices
  # printed by --dry-run (e.g., --odt-frames 16,17):
  DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}" \
    python3 scripts/maintenance/finish_v140_remaining_fixes.py --odt-frames 16,17
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[2]
RELEASES_DIR = REPO_ROOT / "releases"


def run_cmd(cmd: list[str], env: dict[str, str] | None = None) -> None:
    print(f"  $ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=REPO_ROOT, env=env, check=True)


def make_env() -> dict[str, str]:
    env = os.environ.copy()
    hb = "/opt/homebrew/lib"
    env["DYLD_FALLBACK_LIBRARY_PATH"] = f"{hb}:{env.get('DYLD_FALLBACK_LIBRARY_PATH', '')}".rstrip(":")
    return env


# ---------------------------------------------------------------------------
# 1. Audit & patch WP2 residual 1.3.6
# ---------------------------------------------------------------------------
def inspect_and_fix_wp2(dry_run: bool) -> bool:
    print("\n[WP2] Auditing residual '1.3.6' in compiled PDF and sources...")
    wp2_pdf = RELEASES_DIR / "VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf"
    if wp2_pdf.exists():
        r = PdfReader(str(wp2_pdf))
        for i, page in enumerate(r.pages, 1):
            txt = page.extract_text() or ""
            for m in re.finditer(r"1\.3\.6", txt):
                s = max(0, m.start() - 50)
                e = min(len(txt), m.end() + 50)
                print(f"  [PDF p.{i:2d}] ...{txt[s:e].replace(chr(10), ' ')}...")

    wp2_sources = [
        REPO_ROOT / "docs" / "papers" / "cross-version-india-audit.md",
        REPO_ROOT / "docs" / "papers" / "wp2-longitudinal-full-v1.3.6.html",
        REPO_ROOT / "scripts" / "builders" / "build_wp2_longitudinal_pdf.py",
    ]
    # Also pick up any other wp2 HTML/MD in docs/papers
    for extra in sorted((REPO_ROOT / "docs" / "papers").glob("*wp2*")):
        if extra.is_file() and extra not in wp2_sources:
            wp2_sources.append(extra)

    any_patched = False
    for path in wp2_sources:
        if not path.exists():
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        hits = list(re.finditer(r"1\.3\.6", raw))
        if not hits:
            continue
        rel = path.relative_to(REPO_ROOT)
        print(f"  [SOURCE] {rel} ({len(hits)} hits):")
        for m in hits:
            s = max(0, m.start() - 45)
            e = min(len(raw), m.end() + 45)
            print(f"           ...{raw[s:e].replace(chr(10), ' ')}...")

        # Patch version tags in text/captions/BibTeX while NEVER altering filenames like wp2-longitudinal-full-v1.3.6.html
        updated = raw
        # Case A: BibTeX version = {1.3.6} (any whitespace)
        updated = re.sub(r"(version\s*=\s*\{)\s*1\.3\.6\s*(\})", r"\g<1>1.4.0\2", updated)
        # Case B: v1.3.6 not preceded by a filename hyphen/underscore or followed by .html/.pdf/.odt/.md
        updated = re.sub(r"(?<![A-Za-z0-9_/-])v1\.3\.6(?![A-Za-z0-9_.-]*\.(?:html|pdf|odt|md|py))", "v1.4.0", updated)
        # Case C: "Release 1.3.6" / "Version 1.3.6" / "· v1.3.6"
        updated = re.sub(r"\b(Release|Version|Audit\s*[·•|:-]\s*v?)1\.3\.6\b", r"\g<1>1.4.0", updated, flags=re.I)

        if updated != raw:
            any_patched = True
            print(f"  [{'DRY-RUN' if dry_run else 'PATCHED'}] {rel}")
            if not dry_run:
                path.write_text(updated, encoding="utf-8")

    return any_patched


# ---------------------------------------------------------------------------
# 2. Check Errata Markdown (case-insensitive) & Companion p. 13 DYLD snippet
# ---------------------------------------------------------------------------
def check_errata_md_and_companion_p13(dry_run: bool) -> None:
    print("\n[ERRATA MD] Checking docs/errata/*.md for '16-page'...")
    for md in sorted((REPO_ROOT / "docs" / "errata").glob("*.md")):
        raw = md.read_text(encoding="utf-8", errors="replace")
        updated = re.sub(r"16-page\s+Forensic\s+Companion", "34-Page Forensic Companion", raw, flags=re.I)
        if updated != raw:
            print(f"  [{'DRY-RUN' if dry_run else 'PATCHED'}] {md.relative_to(REPO_ROOT)}")
            if not dry_run:
                md.write_text(updated, encoding="utf-8")
        else:
            print(f"  [OK] {md.relative_to(REPO_ROOT)} (no '16-page' string)")

    print("\n[COMPANION p.13] Inspecting DYLD_FALLBACK_LIBRARY_PATH in compiled PDF...")
    comp_pdf = RELEASES_DIR / "VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf"
    if comp_pdf.exists():
        r = PdfReader(str(comp_pdf))
        for i, page in enumerate(r.pages, 1):
            txt = page.extract_text() or ""
            for m in re.finditer(r".{0,25}DYLD_FALLBACK_LIBRARY_PATH.{0,35}", txt):
                print(f"  [PDF p.{i:2d}] {m.group(0).replace(chr(10), ' ')}")


# ---------------------------------------------------------------------------
# 3. Surgical WP1 ODT Plates A.11 & A.12 2% trim
# ---------------------------------------------------------------------------
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_xml(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def fix_wp1_odt_plates(
    dry_run: bool,
    scale: float = 0.98,
    explicit_frames: list[int] | None = None,
) -> Path | None:
    print("\n[WP1 ODT] Locating Plates A.11 & A.12 frames...")
    odt_candidates = sorted(REPO_ROOT.rglob("VDem_v16_Methodological_Audit_India*.odt"))
    if not odt_candidates:
        print("  [SKIP] No WP1 .odt found.")
        return None
    odt_path = odt_candidates[-1]
    rel = odt_path.relative_to(REPO_ROOT)

    # Compute SHA-256 of known WP1 Flaw 11 & 12 PNGs if present
    target_hashes: dict[str, str] = {}
    for num in ("11", "12"):
        img = REPO_ROOT / "images" / "wp1" / f"wp1_flaw_{num}.png"
        if img.exists():
            target_hashes[sha256_bytes(img.read_bytes())] = f"wp1_flaw_{num}.png"

    with zipfile.ZipFile(odt_path, "r") as zin:
        xml_text = zin.read("content.xml").decode("utf-8")
        pic_hashes: dict[str, str] = {}
        for name in zin.namelist():
            if name.startswith("Pictures/"):
                pic_hashes[name] = sha256_bytes(zin.read(name))

    frame_rx = re.compile(r"<draw:frame\b[^>]*>.*?</draw:frame>", flags=re.S)
    href_rx = re.compile(r'xlink:href="([^"]+)"')
    dim_rx = re.compile(r'(svg:(?:width|height)=")([0-9.]+)(cm|mm|in|pt)(")')

    frames = list(frame_rx.finditer(xml_text))
    print(f"  Found {len(frames)} <draw:frame> elements in {rel}:")

    matched_indices: list[int] = []
    for idx, fm in enumerate(frames):
        fxml = fm.group(0)
        hm = href_rx.search(fxml)
        href = hm.group(1) if hm else ""
        dims = ", ".join(f"{m.group(1)}{m.group(2)}{m.group(3)}" for m in dim_rx.finditer(fxml))

        # Grab nearby plain text before & after frame
        pre = strip_xml(xml_text[max(0, fm.start() - 600) : fm.start()])[-90:]
        post = strip_xml(xml_text[fm.end() : min(len(xml_text), fm.end() + 400)])[:90]

        tag = ""
        if href in pic_hashes and pic_hashes[href] in target_hashes:
            tag = f" <-- SHA256 MATCH ({target_hashes[pic_hashes[href]]})"
            matched_indices.append(idx)
        elif re.search(r"\b(?:Plate\s+A\.1[12]|Flaw\s*#?1[12]\b|Built-In\s+Penalty|Multiplying\s+Report)", pre + " " + post, re.I):
            tag = " <-- TEXT MATCH"
            matched_indices.append(idx)

        print(f"    [{idx:2d}] {href:36s} | {dims:42s} | pre={pre[-45:]!r}{tag}")

    if explicit_frames is not None:
        target_indices = explicit_frames
        print(f"  Using explicit --odt-frames: {target_indices}")
    else:
        target_indices = sorted(set(matched_indices))

    if len(target_indices) != 2:
        print(
            f"  [WARN] Expected 2 target frames for Plates A.11 & A.12, got {target_indices}. "
            "Re-run with --odt-frames <idx1>,<idx2> using the indices printed above."
        )
        return None

    def shrink_frame(frame_xml: str) -> str:
        return dim_rx.sub(
            lambda m: f"{m.group(1)}{float(m.group(2)) * scale:.4f}{m.group(3)}{m.group(4)}",
            frame_xml,
        )

    # Rebuild XML replacing only target_indices
    parts: list[str] = []
    last = 0
    for idx, fm in enumerate(frames):
        parts.append(xml_text[last : fm.start()])
        parts.append(shrink_frame(fm.group(0)) if idx in target_indices else fm.group(0))
        last = fm.end()
    parts.append(xml_text[last:])
    new_xml = "".join(parts)

    print(f"  [{'DRY-RUN' if dry_run else 'PATCHED'}] Scaling frames {target_indices} by {scale:.0%} in {rel}")
    if dry_run:
        return odt_path

    backup = odt_path.with_suffix(".odt.bak")
    if not backup.exists():
        shutil.copy2(odt_path, backup)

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
# 4. Rebuild & verify all affected PDFs + refresh RELEASE_SHA256SUMS.txt
# ---------------------------------------------------------------------------
def rebuild_and_verify(dry_run: bool, wp2_patched: bool, odt_path: Path | None) -> None:
    if dry_run:
        print("\n[DRY-RUN] Skipping rebuild, verification, and checksum refresh.")
        return

    env = make_env()
    print("\n[REBUILD] Rebuilding updated PDFs...")
    if wp2_patched:
        wp2_builder = REPO_ROOT / "scripts" / "builders" / "build_wp2_longitudinal_pdf.py"
        if wp2_builder.exists():
            run_cmd([sys.executable, str(wp2_builder)], env=env)

    # Also ensure Full Visual Explainer generator script builds cleanly to 17 pp.
    full_builder = REPO_ROOT / "scripts" / "builders" / "build_vdem_trilogy_explainer_full.py"
    if full_builder.exists():
        run_cmd([sys.executable, str(full_builder)], env=env)

    if odt_path is not None:
        soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        if Path(soffice).exists():
            run_cmd([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(RELEASES_DIR), str(odt_path)])
            exported = RELEASES_DIR / (odt_path.stem + ".pdf")
            target = RELEASES_DIR / "VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf"
            if exported.exists() and exported != target:
                shutil.move(str(exported), str(target))
                print(f"  [MOVED] {exported.name} -> {target.name}")
        else:
            print("  [INFO] LibreOffice 'soffice' not found; export the patched .odt to PDF via LibreOffice GUI.")

    print("\n[VERIFY] Running final assertions across compiled release PDFs...")
    checks = [
        ("VDem_India_Trilogy_Visual_Explainer_Full.pdf", 17, [], ["PAGE 16 OF 17"]),
        ("VDem_Formal_Errata_Technical_Inquiry_mutursprache-v1.4.0.pdf", 1, ["16-Page Forensic Companion"], ["34-Page Forensic Companion"]),
        ("VDem_10Yr_Democracy_Reports_2017-2026_Forensic_Companion_mutursprache-v1.4.0-clean.pdf", 34, [r"\${DYLD_FALLBACK_LIBRARY_PATH"], ["${DYLD_FALLBACK_LIBRARY_PATH:-}"]),
        ("VDem_Democracy_Reports_2017-2026_Global_Audit_mutursprache-v1.0-clean.pdf", 34, ["(v1.3.4)"], ["Table 8.1b", "Table 8.2"]),
        ("VDem_v5-v16_Longitudinal_Audit_India_mutursprache-v1.0-clean.pdf", 14, ["1.3.6"], ["1.4.0"]),
    ]

    all_pass = True
    for fname, exp_pages, forbidden, required in checks:
        fpath = RELEASES_DIR / fname
        if not fpath.exists():
            print(f"  [MISS] {fname}")
            all_pass = False
            continue
        r = PdfReader(str(fpath))
        txt = "\n".join((p.extract_text() or "") for p in r.pages)
        errs = []
        if exp_pages is not None and len(r.pages) != exp_pages:
            errs.append(f"pages={len(r.pages)} (expected {exp_pages})")
        for b in forbidden:
            if b in txt:
                errs.append(f"forbidden={b!r}")
        for q in required:
            if q not in txt:
                errs.append(f"missing={q!r}")
        if errs:
            all_pass = False
            print(f"  [FAIL] {fname}: " + "; ".join(errs))
        else:
            print(f"  [PASS] {fname} ({len(r.pages)} pp.)")

    print("\n[CHECKSUMS] Refreshing releases/RELEASE_SHA256SUMS.txt...")
    files = sorted(
        p.name for p in RELEASES_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".pdf", ".odt", ".html"}
    )
    res = subprocess.run(["shasum", "-a", "256", *files], cwd=RELEASES_DIR, capture_output=True, text=True, check=True)
    (RELEASES_DIR / "RELEASE_SHA256SUMS.txt").write_text(res.stdout, encoding="utf-8")
    print(f"  [OK] Wrote releases/RELEASE_SHA256SUMS.txt ({len(files)} files)")
    if all_pass:
        print("\nALL 5 RELEASE PDF CHECKS PASSED.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--odt-frames", type=str, default=None, help="Comma-separated frame indices, e.g. 16,17")
    args = parser.parse_args()

    explicit = [int(x.strip()) for x in args.odt_frames.split(",")] if args.odt_frames else None
    wp2_patched = inspect_and_fix_wp2(args.dry_run)
    check_errata_md_and_companion_p13(args.dry_run)
    odt_path = fix_wp1_odt_plates(args.dry_run, scale=0.98, explicit_frames=explicit)
    rebuild_and_verify(args.dry_run, wp2_patched, odt_path)


if __name__ == "__main__":
    main()