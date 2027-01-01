#!/usr/bin/env python3
"""
Cross-version longitudinal audit of India's V-Dem Electoral Democracy Index
(v2x_polyarchy) and sub-components across archived releases (v5–v16).

Outputs written to --out-dir (default: outputs/wp2_longitudinal):
  1. header_inventory.csv          — schema & core-column check per CSV
  2. india_anchor_matrix.csv       — fixed-year scores, 68% HPD bounds, ranks, deltas
  3. india_component_decomp.csv    — 5 sub-component deltas on major jumps
  4. india_retroactive_drift.csv   — 2000–2025 v16 vs. earliest & fixed v10 deltas

Usage:
  python3 scripts/wp2_longitudinal/audit_vdem_cross_version_india.py \
    --archive-dir "$PWD/vdem-archive/extracted" \
    --v16-csv "$PWD/vdem-archive/extracted/V-Dem-CY-FullOthers-v16_csv/V-Dem-CY-Full+Others-v16.csv" \
    --out-dir "$PWD/outputs/wp2_longitudinal"
"""

from __future__ import annotations

import argparse
import csv
import glob
import os
import re
from typing import List, Tuple

import pandas as pd


CORE_TARGETS = [
    "country_name",
    "year",
    "v2x_polyarchy",
    "v2x_libdem",
    "v2x_partipdem",
    "v2x_delibdem",
    "v2x_egaldem",
]

POLY_COMPONENTS = [
    "v2x_polyarchy",
    "v2x_frassoc_thick",
    "v2xel_frefair",
    "v2x_freexp_altinf",
    "v2x_elecoff",
    "v2x_suffr",
]

ANCHOR_YEARS = [2014, 2019, 2020, 2022, 2024]
DECOMP_CHECKS = [
    (2014, 12.0, 13.0),
    (2020, 11.1, 12.0),
    (2024, 15.0, 16.0),
]


def parse_version(path: str) -> Tuple[int, ...]:
    base = os.path.basename(path)
    m = re.search(r"v(\d+(?:\.\d+)?)", base)
    if not m:
        return (0,)
    return tuple(int(part) for part in m.group(1).split("."))


def version_float(vk: Tuple[int, ...]) -> float:
    return vk[0] + (vk[1] * 0.1 if len(vk) > 1 else 0.0)


def version_label(vk: Tuple[int, ...]) -> str:
    return "v" + ".".join(str(x) for x in vk)


def detect_csv_format(path: str) -> Tuple[str, str]:
    """Detect CSV delimiter and decimal mark (handles V-Dem v6 sep=';' and decimal=',')."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        header = f.readline()
        sample_lines = [f.readline() for _ in range(5)]
    sep = ";" if header.count(";") > header.count(",") else ","
    decimal = "," if (sep == ";" and any(re.search(r";\s*-?\d+,\d+", ln) for ln in sample_lines)) else "."
    return sep, decimal


def discover_sources(archive_dir: str, v16_csv: str) -> List[Tuple[Tuple[int, ...], str]]:
    csvs = [
        p for p in sorted(glob.glob(os.path.join(archive_dir, "**", "*.csv"), recursive=True))
        if not os.path.basename(p).startswith("._") and "__MACOSX" not in p.split(os.sep)
    ]
    seen_real = set()
    sources: List[Tuple[Tuple[int, ...], str]] = []
    for p in csvs:
        rp = os.path.realpath(p)
        if rp not in seen_real:
            seen_real.add(rp)
            sources.append((parse_version(p), p))
    if v16_csv and os.path.exists(v16_csv):
        rp16 = os.path.realpath(v16_csv)
        if rp16 not in seen_real:
            seen_real.add(rp16)
            sources.append(((16,), v16_csv))
    sources.sort(key=lambda item: item[0])
    return sources


def canonical_cy_sources(sources: List[Tuple[Tuple[int, ...], str]]) -> List[Tuple[Tuple[int, ...], str]]:
    """Keep one canonical Country-Year CSV per version (Full+Others > Other > Core)."""
    best = {}
    for vk, p in sources:
        low = p.lower()
        if "coder" in low:
            continue
        prio = 3 if ("full" in low and "other" in low) else (1 if "core" in low else 2)
        score = (prio, os.path.getsize(p))
        if vk not in best or score > best[vk][0]:
            best[vk] = (score, p)
    return [(vk, best[vk][1]) for vk in sorted(best.keys())]


def build_header_inventory(sources: List[Tuple[Tuple[int, ...], str]], base_dir: str) -> pd.DataFrame:
    rows = []
    for vk, path in sources:
        sep, _ = detect_csv_format(path)
        with open(path, newline="", encoding="utf-8", errors="replace") as f:
            hdr = set(next(csv.reader(f, delimiter=sep)))
        present = [c for c in CORE_TARGETS if c in hdr]
        missing = [c for c in CORE_TARGETS if c not in hdr]
        rows.append(
            {
                "version": version_label(vk),
                "filename": os.path.basename(path),
                "rel_path": os.path.relpath(path, start=os.path.dirname(base_dir)),
                "size_mb": round(os.path.getsize(path) / (1024 * 1024), 1),
                "n_cols": len(hdr),
                "has_all_core": len(missing) == 0,
                "present_core": ",".join(present),
                "missing_core": ",".join(missing),
            }
        )
    return pd.DataFrame(rows)


def build_anchor_matrix(sources: List[Tuple[Tuple[int, ...], str]]) -> pd.DataFrame:
    want = [
        "country_name",
        "year",
        "v2x_polyarchy",
        "v2x_polyarchy_codelow",
        "v2x_polyarchy_codehigh",
    ]
    records = []
    for vk, path in sources:
        sep, dec = detect_csv_format(path)
        hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)
        if "v2x_polyarchy" not in hdr:
            continue
        usecols = [c for c in want if c in hdr]
        df = pd.read_csv(path, usecols=usecols, sep=sep, decimal=dec, low_memory=False)
        vnum = version_float(vk)
        vlab = version_label(vk)
        fname = os.path.basename(path)
        for yr in ANCHOR_YEARS:
            sub = df[df["year"] == yr].dropna(subset=["v2x_polyarchy"])
            ind = sub[sub["country_name"] == "India"]
            if ind.empty:
                continue
            val = float(ind["v2x_polyarchy"].iloc[0])
            lo = float(ind["v2x_polyarchy_codelow"].iloc[0]) if "v2x_polyarchy_codelow" in ind else float("nan")
            hi = float(ind["v2x_polyarchy_codehigh"].iloc[0]) if "v2x_polyarchy_codehigh" in ind else float("nan")
            rank = int((sub["v2x_polyarchy"] > val).sum()) + 1
            records.append(
                {
                    "year": yr,
                    "ver_num": vnum,
                    "version": vlab,
                    "filename": fname,
                    "polyarchy": round(val, 4),
                    "codelow_68": round(lo, 4),
                    "codehigh_68": round(hi, 4),
                    "rank": rank,
                    "n_countries": len(sub),
                }
            )

    out = pd.DataFrame(records).sort_values(["year", "ver_num"])
    if out.empty:
        return out
    out["prev_poly"] = out.groupby("year")["polyarchy"].shift(1)
    out["prev_lo"] = out.groupby("year")["codelow_68"].shift(1)
    out["prev_hi"] = out.groupby("year")["codehigh_68"].shift(1)
    out["delta_vs_prev"] = (out["polyarchy"] - out["prev_poly"]).round(4)
    out["outside_prev_hpd"] = (out["polyarchy"] < out["prev_lo"]) | (out["polyarchy"] > out["prev_hi"])
    return out.drop(columns=["prev_poly", "prev_lo", "prev_hi"])


def build_component_decomp(sources: List[Tuple[Tuple[int, ...], str]]) -> pd.DataFrame:
    loaded = {}
    for vk, path in sources:
        vnum = version_float(vk)
        sep, dec = detect_csv_format(path)
        try:
            hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)
        except Exception as exc:
            print(f'[WARN] Skipping unreadable CSV {path}: {exc}')
            continue
        if not {'country_name', 'year'}.issubset(hdr):
            continue
        cols = ['country_name', 'year'] + [c for c in POLY_COMPONENTS if c in hdr]
        try:
            df = pd.read_csv(path, usecols=cols, sep=sep, decimal=dec, low_memory=False)
        except Exception as exc:
            print(f'[WARN] Skipping mismatched CSV {path}: {exc}')
            continue
        ind = df[df['country_name'] == 'India'].copy()
        if ind.empty:
            continue
        loaded[vnum] = ind.drop_duplicates(subset=['year'], keep='last').set_index('year')

    rows = []
    for yr, v_old, v_new in DECOMP_CHECKS:
        if v_old not in loaded or v_new not in loaded:
            continue
        df_old, df_new = loaded[v_old], loaded[v_new]
        for comp in POLY_COMPONENTS:
            if comp not in df_old.columns or comp not in df_new.columns:
                continue
            a = float(df_old.loc[yr, comp]) if yr in df_old.index else float("nan")
            b = float(df_new.loc[yr, comp]) if yr in df_new.index else float("nan")
            rows.append(
                {
                    "year": yr,
                    "transition": f"v{v_old:g}->v{v_new:g}",
                    "component": comp,
                    "score_old": round(a, 4),
                    "score_new": round(b, 4),
                    "delta": round(b - a, 4),
                }
            )
    return pd.DataFrame(rows)


def build_retroactive_drift(sources: List[Tuple[Tuple[int, ...], str]]) -> pd.DataFrame:
    series = {}
    for vk, path in sources:
        sep, dec = detect_csv_format(path)
        hdr = set(pd.read_csv(path, nrows=0, sep=sep).columns)
        if "v2x_polyarchy" not in hdr:
            continue
        df = pd.read_csv(path, usecols=["country_name", "year", "v2x_polyarchy"], sep=sep, decimal=dec, low_memory=False)
        ind = df[df["country_name"] == "India"].dropna(subset=["v2x_polyarchy"]).set_index("year")["v2x_polyarchy"]
        series[version_float(vk)] = ind

    if 16.0 not in series:
        return pd.DataFrame()

    v16 = series[16.0]
    v10 = series.get(10.0)
    rows = []
    for yr in range(2000, 2026):
        if yr not in v16.index:
            continue
        earliest_v, earliest_val = None, None
        for vnum in sorted(k for k in series if k < 16.0):
            if yr in series[vnum].index:
                earliest_v, earliest_val = vnum, float(series[vnum].loc[yr])
                break
        v16_val = float(v16.loc[yr])
        v10_val = float(v10.loc[yr]) if (v10 is not None and yr in v10.index) else float("nan")
        rows.append(
            {
                "year": yr,
                "earliest_v": earliest_v,
                "earliest_polyarchy": round(earliest_val, 4) if earliest_val is not None else float("nan"),
                "v10_polyarchy": round(v10_val, 4) if pd.notna(v10_val) else float("nan"),
                "v16_polyarchy": round(v16_val, 4),
                "v16_minus_earliest": round(v16_val - earliest_val, 4) if earliest_val is not None else float("nan"),
                "v16_minus_v10": round(v16_val - v10_val, 4) if pd.notna(v10_val) else float("nan"),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-version V-Dem India audit (v5–v16).")
    parser.add_argument("--archive-dir", required=True, help="Path to vdem-archive/extracted directory.")
    parser.add_argument("--v16-csv", required=True, help="Path to V-Dem-CY-Full+Others-v16.csv.")
    parser.add_argument("--out-dir", default="outputs/wp2_longitudinal", help="Directory to write CSV outputs.")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    sources = discover_sources(args.archive_dir, args.v16_csv)
    if not sources:
        raise SystemExit(f"No CSV files found under {args.archive_dir}")

    inv = build_header_inventory(sources, args.archive_dir)
    inv.to_csv(os.path.join(args.out_dir, "header_inventory.csv"), index=False)

    cy_sources = canonical_cy_sources(sources)

    anchor = build_anchor_matrix(cy_sources)
    anchor.to_csv(os.path.join(args.out_dir, "india_anchor_matrix.csv"), index=False)

    decomp = build_component_decomp(cy_sources)
    decomp.to_csv(os.path.join(args.out_dir, "india_component_decomp.csv"), index=False)

    drift = build_retroactive_drift(cy_sources)
    drift.to_csv(os.path.join(args.out_dir, "india_retroactive_drift.csv"), index=False)

    print(f"Wrote 4 CSV outputs to: {args.out_dir}")
    print(f"  - header_inventory.csv ({len(inv)} releases)")
    print(f"  - india_anchor_matrix.csv ({len(anchor)} rows)")
    print(f"  - india_component_decomp.csv ({len(decomp)} rows)")
    print(f"  - india_retroactive_drift.csv ({len(drift)} rows)")


if __name__ == "__main__":
    main()