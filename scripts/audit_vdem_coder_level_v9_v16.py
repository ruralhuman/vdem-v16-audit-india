import argparse
import os
import re
from pathlib import Path
import numpy as np
import pandas as pd

FOCUS_INDICATORS = [
    "v2xel_frefair",
    "v2x_freexp_altinf",
    "v2x_frassoc_thick",
    "v2mecenefm",
    "v2juhcind",
    "v2csprtc",
    "v2psopp",
]

def detect_version(filename: str) -> str:
    m = re.search(r"v(\d+(?:\.\d+)?)", filename, re.I)
    return m.group(1) if m else filename

def find_coder_files(extracted_dir: Path):
    files = []
    for root, _, names in os.walk(extracted_dir):
        for fn in sorted(names):
            if fn.startswith("._"):
                continue
            low = fn.lower()
            if low.endswith(".csv") and ("coder-level" in low or "coder_level" in low):
                files.append(Path(root) / fn)
    return files

def audit_file(path: Path, chunksize: int = 250_000):
    ver = detect_version(path.name)
    hdr = list(pd.read_csv(path, nrows=0).columns)
    hdr_set = set(hdr)

    country_col = next((c for c in ("country_name", "country_text_id") if c in hdr_set), None)
    country_id_col = "country_id" if "country_id" in hdr_set else None
    year_col = next((c for c in ("year", "historical_year", "historical_date") if c in hdr_set), None)
    coder_col = next((c for c in ("coder_id", "historical_coder_id", "coder") if c in hdr_set), None)
    rel_col = next((c for c in ("reliability", "coder_reliability", "weight") if c in hdr_set), None)
    ind_cols = [c for c in FOCUS_INDICATORS if c in hdr_set]

    if year_col is None or coder_col is None:
        return None, None, {
            "version": ver,
            "file": path.name,
            "status": "skipped_missing_keys",
            "cols": len(hdr),
        }

    usecols = [c for c in [country_col, country_id_col, year_col, coder_col, rel_col] + ind_cols if c]
    usecols = list(dict.fromkeys(usecols))

    yearly_coders = {}
    yearly_rows = {}
    rel_vals = []
    spread_records = []
    total_india_rows = 0

    for chunk in pd.read_csv(path, usecols=usecols, chunksize=chunksize, low_memory=False):
        if country_id_col and "country_id" in chunk.columns:
            sub = chunk[chunk["country_id"].isin([39, 39.0])]
        elif "country_text_id" in chunk.columns:
            sub = chunk[chunk["country_text_id"].astype(str).str.strip() == "IND"]
        elif country_col == "country_name":
            sub = chunk[chunk["country_name"] == "India"]
        else:
            continue

        if sub.empty:
            continue

        total_india_rows += len(sub)
        yr_series = pd.to_numeric(sub[year_col].astype(str).str.slice(0, 4), errors="coerce")
        sub = sub.assign(_yr=yr_series).dropna(subset=["_yr"])
        sub["_yr"] = sub["_yr"].astype(int)
        years = sub["_yr"]
        for y, grp in sub.groupby("_yr"):
            if pd.isna(y):
                continue
            yi = int(y)
            yearly_rows[yi] = yearly_rows.get(yi, 0) + len(grp)
            yearly_coders.setdefault(yi, set()).update(grp[coder_col].dropna().tolist())

        if rel_col:
            rv = pd.to_numeric(grp[rel_col], errors="coerce").dropna() if False else pd.to_numeric(sub[rel_col], errors="coerce").dropna()
            if not rv.empty:
                rel_vals.append(rv.to_numpy(dtype=float))

        # Lightweight per-year dispersion accumulator on available focus indicators
        for c in ind_cols:
            s = pd.to_numeric(sub[c], errors="coerce")
            tmp = pd.DataFrame({"year": sub["_yr"], "val": s}).dropna()
            if tmp.empty:
                continue
            agg = tmp.groupby("year")["val"].agg(["count", "mean", "std", "min", "max"]).reset_index()
            agg["indicator"] = c
            agg["version"] = ver
            agg["file"] = path.name
            spread_records.append(agg)

    all_coders = set().union(*yearly_coders.values()) if yearly_coders else set()
    rel_arr = np.concatenate(rel_vals) if rel_vals else np.array([], dtype=float)

    summary = {
        "version": ver,
        "file": path.name,
        "status": "ok",
        "india_rows": total_india_rows,
        "year_min": min(yearly_rows) if yearly_rows else None,
        "year_max": max(yearly_rows) if yearly_rows else None,
        "unique_coders_total": len(all_coders),
        "avg_coders_per_year": round(float(np.mean([len(v) for v in yearly_coders.values()])), 2) if yearly_coders else 0.0,
        "coder_col": coder_col,
        "rel_col": rel_col or "",
        "rel_mean": round(float(np.mean(rel_arr)), 4) if rel_arr.size else None,
        "rel_p10": round(float(np.percentile(rel_arr, 10)), 4) if rel_arr.size else None,
        "rel_p50": round(float(np.percentile(rel_arr, 50)), 4) if rel_arr.size else None,
        "focus_indicators_found": len(ind_cols),
    }

    yearly_df = pd.DataFrame([
        {
            "version": ver,
            "file": path.name,
            "year": y,
            "india_rows": yearly_rows[y],
            "unique_coders": len(yearly_coders[y]),
        }
        for y in sorted(yearly_rows)
    ])

    spread_df = pd.concat(spread_records, ignore_index=True) if spread_records else pd.DataFrame()
    return summary, yearly_df, spread_df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracted-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--chunksize", type=int, default=250_000)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = find_coder_files(Path(args.extracted_dir))
    summaries, yearly_frames, spread_frames = [], [], []

    for p in files:
        print(f"[Layer B] Auditing {p.name}...")
        s, ydf, sdf = audit_file(p, chunksize=args.chunksize)
        if isinstance(s, dict):
            summaries.append(s)
        if isinstance(ydf, pd.DataFrame) and not ydf.empty:
            yearly_frames.append(ydf)
        if isinstance(sdf, pd.DataFrame) and not sdf.empty:
            spread_frames.append(sdf)

    pd.DataFrame(summaries).to_csv(out_dir / "india_coder_level_v9_v16_summary.csv", index=False)
    if yearly_frames:
        pd.concat(yearly_frames, ignore_index=True).to_csv(out_dir / "india_coder_level_yearly_counts.csv", index=False)
    if spread_frames:
        pd.concat(spread_frames, ignore_index=True).to_csv(out_dir / "india_coder_level_indicator_spread.csv", index=False)
    print(f"Wrote Layer B outputs to {out_dir}")

if __name__ == "__main__":
    main()
