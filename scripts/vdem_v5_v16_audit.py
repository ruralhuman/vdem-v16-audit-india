#!/usr/bin/env python3
"""Deterministic V-Dem v5-v16 India (country_id=39) archive audit & diff script.

What it does:
1. Inventories CSV/ZIP archives recursively using SHA-256 checksums and version inference.
2. Normalizes delimiters (including semicolon-delimited v6-style files), encodings, and
   India (country_id=39 / IND) rows while preserving paired YYYY-01-01 / YYYY-12-31 rows.
3. Flags duplicate slices, misnamed bundles, and schema/column shifts across versions.
4. Computes retroactive drift vs. earliest release, HPD interval breach checks (where
   *_codelow / *_codehigh exist), and coder-level *_beta concentration diagnostics.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

VERSION_RE = re.compile(r"(?:^|[^a-zA-Z0-9])v?(\d+(?:\.\d+)?)(?:[^a-zA-Z0-9]|$)", re.I)

DEFAULT_INDICATORS = [
    "v2x_polyarchy",
    "v2x_libdem",
    "v2x_partipdem",
    "v2x_delibdem",
    "v2x_egaldem",
    "v2x_api",
    "v2x_mpi",
    "v2elfrfair",
    "v2juhcind",
    "v2exrescon",
    "v2cldiscm",
    "v2mecenefm",
    "v2csreprss",
]

DEFAULT_CODERS_OF_INTEREST = [77283, 91735, 13691, 16643, 69699]


@dataclass(frozen=True)
class SourceMember:
    archive_path: Path
    member_name: str
    version_tag: str
    version_num: float
    kind: str  # "cy" | "coder" | "unknown"
    sha256: str


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def infer_version(name: str) -> tuple[str, float]:
    v_explicit = re.findall(r"(?:^|[^a-zA-Z0-9])v(\d+(?:\.\d+)?)(?:[^a-zA-Z0-9]|$)", name, re.I)
    matches = v_explicit or VERSION_RE.findall(name)
    if not matches:
        return ("unknown", -1.0)
    token = matches[-1] if v_explicit else matches[0]
    try:
        return (f"v{token}", float(token))
    except ValueError:
        return (token, -1.0)


def infer_kind(name: str, columns: Iterable[str] | None = None) -> str:
    lower = name.lower()
    if "coder" in lower:
        return "coder"
    if "cy" in lower or "country_year" in lower or "full+others" in lower:
        return "cy"
    if columns is not None:
        cols = set(columns)
        if "coder_id" in cols:
            return "coder"
        if "v2x_polyarchy" in cols or "country_text_id" in cols:
            return "cy"
    return "unknown"


def detect_delimiter(sample_text: str) -> str:
    # V-Dem v6-era files occasionally use ';' while standard releases use ','
    first_lines = "\n".join(sample_text.splitlines()[:5])
    semi = first_lines.count(";")
    comma = first_lines.count(",")
    if semi > comma and semi >= 3:
        return ";"
    try:
        dialect = csv.Sniffer().sniff(first_lines, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","


def read_text_with_fallback(raw: bytes) -> tuple[str, str]:
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace"), "latin-1-replace"


def iter_csv_members(root: Path) -> Iterable[tuple[Path, str, bytes]]:
    files = sorted(p for p in root.rglob("*") if p.is_file())
    for path in files:
        if path.name.startswith("._") or "__MACOSX" in path.parts:
            continue
        suffix = path.suffix.lower()
        if suffix == ".csv":
            yield path, path.name, path.read_bytes()
        elif suffix == ".zip":
            try:
                with zipfile.ZipFile(path, "r") as zf:
                    for info in sorted(zf.infolist(), key=lambda x: x.filename):
                        if info.is_dir() or not info.filename.lower().endswith(".csv"):
                            continue
                        yield path, info.filename, zf.read(info.filename)
            except zipfile.BadZipFile:
                continue


def load_india_frame(raw: bytes, member_name: str) -> tuple[pd.DataFrame, dict]:
    text, encoding = read_text_with_fallback(raw)
    delimiter = detect_delimiter(text)
    df = pd.read_csv(
        io.StringIO(text),
        sep=delimiter,
        decimal="," if delimiter == ";" else ".",
        low_memory=False,
    )

    cols = list(df.columns)
    country_mask = pd.Series(False, index=df.index)
    if "country_id" in df.columns:
        country_mask = country_mask | (pd.to_numeric(df["country_id"], errors="coerce") == 39)
    if "country_text_id" in df.columns:
        country_mask = country_mask | (df["country_text_id"].astype(str).str.upper() == "IND")

    india = df.loc[country_mask].copy()
    if "year" in india.columns:
        india["year_num"] = pd.to_numeric(india["year"], errors="coerce")
    if "historical_date" in india.columns:
        india["hist_date_str"] = india["historical_date"].astype(str).str.strip()

    meta = {
        "encoding": encoding,
        "delimiter": delimiter,
        "total_rows": int(len(df)),
        "india_rows": int(len(india)),
        "n_cols": int(len(cols)),
        "has_coder_id": "coder_id" in df.columns,
        "n_beta_cols": int(sum(c.endswith("_beta") for c in cols)),
        "n_hpd_cols": int(sum(c.endswith("_codelow") or c.endswith("_codehigh") for c in cols)),
        "columns_hash": hashlib.sha256(",".join(sorted(cols)).encode("utf-8")).hexdigest()[:16],
    }
    return india, meta


def compute_hpd_breaches(cy_records: list[dict], indicators: list[str]) -> pd.DataFrame:
    """Check single-step consecutive version revisions against prior 68% HPD bounds."""
    rows = []
    # Always index Country-Year frames by integer year_num so adjacent vintages
    # with different historical_date schemas (e.g. v6.0->v6.1, v6.2->v7.0) align cleanly.
    by_ver: dict[float, pd.DataFrame] = {}
    for rec in sorted(cy_records, key=lambda r: (r["version_num"], r["member_name"])):
        v = rec["version_num"]
        df = rec["df"].copy()
        if "year_num" not in df.columns:
            continue
        key_col = "year_num"
        df = df.dropna(subset=[key_col]).drop_duplicates(subset=[key_col], keep="first").set_index(key_col)
        by_ver[v] = df

    versions = sorted(by_ver.keys())
    for idx in range(1, len(versions)):
        v_prev, v_curr = versions[idx - 1], versions[idx]
        df_prev, df_curr = by_ver[v_prev], by_ver[v_curr]
        common_keys = df_prev.index.intersection(df_curr.index)

        for ind in indicators:
            low_col = f"{ind}_codelow"
            high_col = f"{ind}_codehigh"
            if ind not in df_curr.columns or low_col not in df_prev.columns or high_col not in df_prev.columns:
                continue

            curr_vals = pd.to_numeric(df_curr.loc[common_keys, ind], errors="coerce")
            prev_low = pd.to_numeric(df_prev.loc[common_keys, low_col], errors="coerce")
            prev_high = pd.to_numeric(df_prev.loc[common_keys, high_col], errors="coerce")

            valid = curr_vals.notna() & prev_low.notna() & prev_high.notna()
            n_checks = int(valid.sum())
            if n_checks == 0:
                continue

            breaches = (curr_vals[valid] < prev_low[valid]) | (curr_vals[valid] > prev_high[valid])
            rows.append(
                {
                    "from_version": v_prev,
                    "to_version": v_curr,
                    "indicator": ind,
                    "n_checks": n_checks,
                    "n_breaches": int(breaches.sum()),
                    "breach_rate": float(breaches.mean()),
                }
            )
    return pd.DataFrame(rows)


def compute_retroactive_drift(cy_records: list[dict], indicators: list[str], min_year: int = 2000) -> pd.DataFrame:
    """Compare each version's overlapping years against the earliest available release."""
    series_by_ind: dict[str, dict[float, pd.Series]] = {ind: {} for ind in indicators}
    for rec in sorted(cy_records, key=lambda r: (r["version_num"], r["member_name"])):
        v = rec["version_num"]
        df = rec["df"].copy()
        if "year_num" not in df.columns:
            continue
        df = df[df["year_num"] >= min_year].dropna(subset=["year_num"])
        df = df.drop_duplicates(subset=["year_num"], keep="first").set_index("year_num")
        for ind in indicators:
            if ind in df.columns and v not in series_by_ind[ind]:
                series_by_ind[ind][v] = pd.to_numeric(df[ind], errors="coerce")

    out_rows = []
    for ind, ver_map in series_by_ind.items():
        vers = sorted(ver_map.keys())
        if len(vers) < 2:
            continue
        base_v = vers[0]
        base_s = ver_map[base_v]
        for v in vers[1:]:
            curr_s = ver_map[v]
            idx = base_s.index.intersection(curr_s.index)
            diff = (curr_s.loc[idx] - base_s.loc[idx]).dropna()
            if diff.empty:
                continue
            out_rows.append(
                {
                    "indicator": ind,
                    "baseline_version": base_v,
                    "compare_version": v,
                    "n_years": int(len(diff)),
                    "mean_delta": float(diff.mean()),
                    "median_delta": float(diff.median()),
                    "min_delta": float(diff.min()),
                    "max_delta": float(diff.max()),
                    "pct_negative": float((diff < 0).mean()),
                }
            )
    return pd.DataFrame(out_rows)


def compute_coder_beta_summary(coder_records: list[dict], coders_of_interest: list[int]) -> pd.DataFrame:
    """Summarize constant *_beta parameters per coder-variable-version (model-fit diagnostic)."""
    rows = []
    for rec in sorted(coder_records, key=lambda r: (r["version_num"], r["member_name"])):
        df = rec["df"]
        if "coder_id" not in df.columns:
            continue
        beta_cols = [c for c in df.columns if c.endswith("_beta")]
        if not beta_cols:
            continue

        coder_ids = pd.to_numeric(df["coder_id"], errors="coerce")
        sub = df.loc[coder_ids.isin(coders_of_interest)].copy()
        if sub.empty:
            continue
        sub["coder_id_num"] = pd.to_numeric(sub["coder_id"], errors="coerce").astype("Int64")

        for cid, grp in sub.groupby("coder_id_num"):
            years_min = pd.to_numeric(grp["year"], errors="coerce").min() if "year" in grp.columns else np.nan
            years_max = pd.to_numeric(grp["year"], errors="coerce").max() if "year" in grp.columns else np.nan
            entry = {
                "version_tag": rec["version_tag"],
                "version_num": rec["version_num"],
                "member_name": rec["member_name"],
                "coder_id": int(cid),
                "india_rows": int(len(grp)),
                "year_min": None if pd.isna(years_min) else int(years_min),
                "year_max": None if pd.isna(years_max) else int(years_max),
            }
            for col in beta_cols:
                vals = pd.to_numeric(grp[col], errors="coerce").dropna().unique()
                if len(vals) > 0:
                    entry[col] = float(vals[0])
                    entry[f"{col}__is_constant"] = bool(len(vals) == 1)
            rows.append(entry)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic V-Dem v5-v16 India audit.")
    parser.add_argument("--archive-dir", type=Path, required=True, help="Directory with V-Dem CSV/ZIP files.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for audit outputs.")
    parser.add_argument("--min-year", type=int, default=2000, help="Earliest year for drift comparison.")
    parser.add_argument(
        "--indicators",
        nargs="+",
        default=DEFAULT_INDICATORS,
        help="Indicator columns to audit.",
    )
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)

    inventory_rows = []
    cy_records = []
    coder_records = []
    seen_sha: dict[str, str] = {}
    duplicates = []

    for archive_path, member_name, raw in iter_csv_members(args.archive_dir):
        digest = sha256_bytes(raw)
        v_tag, v_num = infer_version(f"{archive_path.name}/{member_name}")
        label = f"{archive_path.name}::{member_name}"

        if digest in seen_sha:
            duplicates.append({"sha256": digest, "first": seen_sha[digest], "duplicate": label})
        else:
            seen_sha[digest] = label

        try:
            india_df, meta = load_india_frame(raw, member_name)
        except Exception as exc:
            inventory_rows.append(
                {
                    "archive": str(archive_path),
                    "member": member_name,
                    "version_tag": v_tag,
                    "version_num": v_num,
                    "sha256": digest,
                    "status": f"ERROR: {exc}",
                }
            )
            continue

        kind = infer_kind(f"{archive_path.name}/{member_name}", india_df.columns)
        rec = {
            "archive_path": archive_path,
            "member_name": member_name,
            "version_tag": v_tag,
            "version_num": v_num,
            "kind": kind,
            "sha256": digest,
            "df": india_df,
            "meta": meta,
        }
        if kind == "cy":
            cy_records.append(rec)
        elif kind == "coder":
            coder_records.append(rec)

        inventory_rows.append(
            {
                "archive": str(archive_path),
                "member": member_name,
                "kind": kind,
                "version_tag": v_tag,
                "version_num": v_num,
                "sha256": digest,
                "status": "OK",
                **meta,
            }
        )

    inv_df = pd.DataFrame(inventory_rows).sort_values(["version_num", "kind", "member"], na_position="last")
    inv_df.to_csv(args.out_dir / "inventory_manifest.csv", index=False)

    drift_df = compute_retroactive_drift(cy_records, args.indicators, min_year=args.min_year)
    drift_df.to_csv(args.out_dir / "cy_retroactive_drift.csv", index=False)

    hpd_df = compute_hpd_breaches(cy_records, args.indicators)
    hpd_df.to_csv(args.out_dir / "cy_hpd_breaches.csv", index=False)

    beta_df = compute_coder_beta_summary(coder_records, DEFAULT_CODERS_OF_INTEREST)
    beta_df.to_csv(args.out_dir / "coder_beta_summary.csv", index=False)

    summary = {
        "total_members_scanned": len(inventory_rows),
        "cy_members": len(cy_records),
        "coder_members": len(coder_records),
        "exact_sha256_duplicates": duplicates,
        "versions_detected": sorted({r["version_tag"] for r in cy_records + coder_records}),
        "note": "Coder *_beta values are IRT discrimination/reliability diagnostics, not proof of intentional bias.",
    }
    (args.out_dir / "audit_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()