#!/usr/bin/env python3
"""
Non-Destructive White Paper I ODT Patcher & LibreOffice PDF Builder (v1.3.6)
Reads the master .odt source in iCloud Drive (never modifies the original!),
applies verified v1.3.4 XML text fixes & swaps embedded updated PNGs matching
wp1_fig1, wp1_fig2, and wp1_flaw_11..14, writes a clean v14 .odt copy, and
exports releases/VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf
via LibreOffice headless.

Usage:
  python3 scripts/builders/build_wp1_from_odt.py
"""

from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
IMG = REPO / "images"
import os
DEFAULT_ODT = Path(
    os.environ.get("VDEM_WP1_ODT", str(REPO / "local_build" / "VDem_v16_Methodological_Audit_India_Ajay_Kumar-v13.odt"))
)
LO_BIN = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")

# Ordered exact text replacements inside content.xml
TEXT_FIXES = [
    # Truncated V-Dem reference docs URL
    ("https://v-dem.net/data/reference-documen", "https://v-dem.net/data/reference-documents/"),
    ("reference-documents//", "reference-documents/"),
    # Heywood typo safeguard
    ("valgfunds", "v2lgfunds"),
    # Flaw #13 text mislabel: v2elfrfair IRT vs v2xel_frefair Clean Elections
    (
        "Clean Elections indicator v2elfrfair barely twitched (0.310",
        "Free &amp; Fair Elections indicator (v2elfrfair, IRT) barely twitched (0.310",
    ),
    (
        "Clean Elections indicator v2elfrfair remained virtually frozen (0.310",
        "Free &amp; Fair Elections indicator (v2elfrfair, IRT) remained virtually frozen (0.310",
    ),
    # Add GitHub repository reference on p. 1 metadata table if missing
    (
        "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) — matching and respecting the V-Dem",
        "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) · Repo: https://github.com/ruralhuman/vdem-v16-audit-india (v1.3.6) — matching and respecting the V-Dem",
    ),
    # Standardize WGI legacy vintage note
    (
        "pre-merged external benchmarks (Table 8.1 and Figure 6, Panel A).",
        "pre-merged external benchmarks (Table 8.1 and Figure 6, Panel A; legacy pre-2026 WGI vintage prior to WGI 2026’s −0.255 2023 RL overhaul).",
    ),
    # Clarify GDP-only p = 0.152 vs unified GDP + 6-Region FE in Abstract & Table 9.1
    (
        "shows no significant population penalty (p = 0.152).",
        "shows no significant population penalty at α = 0.05 (GDP-only p = 0.152; GDP + 6-region FE: r = −0.190, p = 0.068 n.s., vs. v2elpeace r = −0.493, p &lt; 0.0001).",
    ),
    (
        "proportional vote-buying is null (p = 0.152)—",
        "proportional vote-buying passes at α = 0.05 (GDP-only p = 0.152; GDP+region FE r = −0.190, p = 0.068 n.s.)—",
    ),
    # Add IRT beta^2 Kish N_eff alongside linear beta 2.83
    (
        "Kish N_eff collapses to 2.83 on High Court Independence",
        "Kish N_eff collapses to 2.83 (2.10 under IRT β² weights) on High Court Independence",
    ),
    # Close Electoral Autocracy quote & fix v2elrgstryt label
    ("labeled 'Electoral Autocracy.", "labeled 'Electoral Autocracy'."),
    ("labeled 'Electoral Autocracy ", "labeled 'Electoral Autocracy' "),
    ("v2elrgstryt", "v2elrgstry†"),
    # Normalize AI collaboration label phrasing (keep APA citation block accurate)
    (
        "without external scraping. Between 2013 and 2024",
        "without external scraping (note: pre-merged e_wbgi_* columns reflect the pre-overhaul legacy WGI vintage prior to WGI 2026's retroactive 2023 RL -0.255 revision; WJP 2026 triangulation confirms a split screen). Between 2013 and 2024",
    ),
    (
        "when a simple linear blend of Electoral Democracy and Liberal Component (0.575) gives 0.476 (+0.216 higher).",
        "when removing only the ^1.585 exponent lifts LDI from 0.260 to 0.346 (+0.086) and removing the multiplicative interaction too gives a linear blend of 0.476 (+0.216 total).",
    ),
    (
        "AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI 4 NEON)",
        "AI ASSISTANCE DISCLAIMER (GOOGLE GEMINI — RELEASE v1.3.6)",
    ),
]

# Caption substring -> updated PNG inside images/
CAPTION_IMAGE_MAP = [
    ("Figure 5:", IMG / "wp1" / "wp1_fig2_partial_residuals_pop_gdp.png"),
    ("Figure 6:", IMG / "wp1" / "wp1_fig1_india_vdem_vs_wgi_coder_deficits.png"),
    ("Figure A.11", IMG / "wp1" / "wp1_flaw_11.png"),
    ("Figure A.12", IMG / "wp1" / "wp1_flaw_12.png"),
    ("Figure A.13", IMG / "wp1" / "wp1_flaw_13.png"),
    ("Figure A.14", IMG / "wp1" / "wp1_flaw_14.png"),
]


def convert_image_bytes(src_png: Path, target_ext: str) -> bytes:
    with Image.open(src_png) as im:
        buf = io.BytesIO()
        ext = target_ext.lower()
        if ext in (".jpg", ".jpeg"):
            im.convert("RGB").save(buf, format="JPEG", quality=94)
        else:
            im.save(buf, format="PNG")
        return buf.getvalue()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--odt", type=Path, default=DEFAULT_ODT)
    ap.add_argument("--out-odt", type=Path, default=REPO / "releases" / "VDem_v16_Methodological_Audit_India_v14-v1.3.6.odt")
    ap.add_argument("--out-pdf", type=Path, default=REPO / "releases" / "VDem_v16_Methodological_Audit_India_mutursprache-v13-clean.pdf")
    args = ap.parse_args()

    if not args.odt.exists():
        raise SystemExit(f"ERROR: Master ODT not found at {args.odt}")

    args.out_odt.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.odt, "r") as zin:
        xml_str = zin.read("content.xml").decode("utf-8")

        applied = 0
        for old, new in TEXT_FIXES:
            if old in xml_str and new not in xml_str:
                xml_str = xml_str.replace(old, new)
                applied += 1
                print(f"  [XML FIX] {old[:55]}... -> patched")
        print(f"Applied {applied} exact XML text patches.")

        # Map embedded Pictures/* closest BEFORE each target caption
        img_refs = [(m.start(), m.group(1)) for m in re.finditer(r'xlink:href="(Pictures/[^"]+)"', xml_str)]
        replacements: dict[str, bytes] = {}
        for cap_key, png_path in CAPTION_IMAGE_MAP:
            if not png_path.exists():
                print(f"  [SKIP IMG] missing {png_path}")
                continue
            pos = xml_str.find(cap_key)
            if pos == -1:
                print(f"  [WARN IMG] caption not found: {cap_key}")
                continue
            # Pick last image strictly before this caption
            prior = [href for start, href in img_refs if start < pos]
            if prior:
                href = prior[-1]
                replacements[href] = convert_image_bytes(png_path, Path(href).suffix)
                print(f"  [IMG SWAP] {cap_key} -> {href} <= {png_path.name}")

        xml_bytes = xml_str.encode("utf-8")
        with zipfile.ZipFile(args.out_odt, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "content.xml":
                    zout.writestr(item, xml_bytes)
                elif item.filename in replacements:
                    zout.writestr(item, replacements[item.filename])
                else:
                    zout.writestr(item, zin.read(item.filename))

    print(f"[SAVED ODT] {args.out_odt}")

    if not LO_BIN.exists():
        print(f"[WARN] LibreOffice not found at {LO_BIN}; open {args.out_odt} manually to export PDF.")
        return

    cmd = [str(LO_BIN), "--headless", "--convert-to", "pdf", "--outdir", str(args.out_pdf.parent), str(args.out_odt)]
    print(">>> RUN:", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout, res.stderr)
        raise SystemExit(f"LibreOffice failed (exit={res.returncode})")

    exported = args.out_pdf.parent / (args.out_odt.stem + ".pdf")
    if exported.exists() and exported != args.out_pdf:
        shutil.move(str(exported), str(args.out_pdf))
    print(f"[BUILT PDF] {args.out_pdf} ({args.out_pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
