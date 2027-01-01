#!/usr/bin/env python3
"""
Step 1 (Hardened): Portable SHA-256 inventory and page-level text indexer for DR 2017-2026.
"""
import hashlib
import json
import re
from pathlib import Path
import pandas as pd
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = REPO_ROOT / "vdem-archive" / "democracy-reports"
OUT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_year(filename: str) -> int:
    m = re.search(r"(201[7-9]|202[0-6])", filename)
    return int(m.group(1)) if m else -1


def main() -> None:
    pdfs = sorted(PDF_DIR.glob("*.pdf"), key=lambda p: extract_year(p.name))
    if not pdfs:
        raise FileNotFoundError(f"No PDFs found in {PDF_DIR}")

    inventory = []
    jsonl_path = OUT_DIR / "dr_corpus_pages.jsonl"

    with jsonl_path.open("w", encoding="utf-8") as jf:
        for pdf in pdfs:
            year = extract_year(pdf.name)
            reader = PdfReader(str(pdf))
            n_pages = len(reader.pages)
            digest = sha256_file(pdf)
            total_words = 0
            alpha_words = 0

            for idx, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                words = len(text.split())
                total_words += words
                alpha_words += len(re.findall(r'[A-Za-z]+', text))
                jf.write(
                    json.dumps(
                        {
                            "year": year,
                            "filename": pdf.name,
                            "pdf_page": idx,
                            "word_count": words,
                            "text": text,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

            inventory.append(
                {
                    "year": year,
                    "filename": pdf.name,
                    "pages": n_pages,
                    "words": total_words,
                    "alpha_words": alpha_words,
                    "size_mb": round(pdf.stat().st_size / (1024 * 1024), 2),
                    "sha256": digest,
                }
            )
            print(f"[OK] DR {year}: {n_pages:3d} pages | {total_words:6d} words | {pdf.name}")

    inv_df = pd.DataFrame(inventory).sort_values("year")
    inv_df.to_csv(OUT_DIR / "dr_inventory_sha256.csv", index=False)
    print(f"Total corpus: {int(inv_df['pages'].sum())} pages | {int(inv_df['words'].sum()):,} words")


if __name__ == "__main__":
    main()
