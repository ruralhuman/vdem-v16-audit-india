import argparse
import os
import re
from pathlib import Path
import numpy as np
import pandas as pd

FOCUS_INDICATORS = [
    "v2csprtcpt",
    "v2juhcind",
    "v2mecenefm",
    "v2psoppaut",
]

def detect_version(filename: str) -> str:
    m = re.search(r"v(\d+(?:\.\d+)?)", filename, re.I)
    return m.group(1) if m else filename

def find_coder_files(extracted_dir: Path, include_v11_1: bool = False):
    files = []
    for root, _, names in os.walk(extracted_dir):
        if "__MACOSX" in Path(root).parts:
            continue
        for fn in sorted(names):
            if fn.startswith("._"):
                continue
            low = fn.lower()
            if not include_v11_1 and "v11.1" in f"{root}/{fn}".lower():
                continue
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
    conf_cols = [f"{c}_conf" for c in FOCUS_INDICATORS if f"{c}_conf" in hdr_set]
    rel_col = ";".join(conf_cols) if conf_cols else ""
    ind_cols = [c for c in FOCUS_INDICATORS if c in hdr_set]

    if year_col is None or coder_col is None:
        return None, None, {
            "version": ver,
            "file": path.name,
            "status": "skipped_missing_keys",
            "cols": len(hdr),
        }

    usecols = [c for c in [country_col, country_id_col, year_col, coder_col] + ind_cols + conf_cols if c]
    usecols = list(dict.fromkeys(usecols))

    india_chunks = []
    for chunk in pd.read_csv(path, usecols=usecols, chunksize=chunksize, low_memory=False):
        if country_id_col and "country_id" in chunk.columns:
            sub = chunk[chunk["country_id"].isin([39, 39.0])]
        elif "country_text_id" in chunk.columns:
            sub = chunk[chunk["country_text_id"].astype(str).str.strip() == "IND"]
        elif country_col == "country_name":
            sub = chunk[chunk["country_name"] == "India"]
        else:
            continue
        if not sub.empty:
            india_chunks.append(sub)

    if not india_chunks:
        return None, None, pd.DataFrame()

    ind_all = pd.concat(india_chunks, ignore_index=True)
    total_india_rows = len(ind_all)
    ind_all["_yr"] = pd.to_numeric(ind_all[year_col].astype(str).str.slice(0, 4), errors="coerce")
    ind_all = ind_all.dropna(subset=["_yr"]).copy()
    ind_all["_yr"] = ind_all["_yr"].astype(int)
    ind_all = ind_all.sort_values(year_col)

    # Deduplicate to one observation per (coder_id, year) to prevent chunk-split & multi-date bias
    ind_cy = ind_all.groupby([coder_col, "_yr"], as_index=False).last()

    yearly_rows = ind_all.groupby("_yr").size().to_dict()
    yearly_coders = {int(y): set(g[coder_col].dropna().tolist()) for y, g in ind_cy.groupby("_yr")}

    conf_vals = []
    if conf_cols:
        rv = pd.concat([pd.to_numeric(ind_cy[c], errors="coerce") for c in conf_cols], ignore_index=True).dropna()
        if not rv.empty:
            conf_vals.append(rv.to_numpy(dtype=float))

    spread_records = []
    for c in ind_cols:
        s = pd.to_numeric(ind_cy[c], errors="coerce")
        tmp = pd.DataFrame({"year": ind_cy["_yr"], "val": s}).dropna()
        if tmp.empty:
            continue
        agg = tmp.groupby("year")["val"].agg(["count", "mean", "std", "min", "max"]).reset_index()
        agg["indicator"] = c
        agg["version"] = ver
        agg["file"] = path.name
        spread_records.append(agg)

    all_coders = set().union(*yearly_coders.values()) if yearly_coders else set()
    conf_arr = np.concatenate(conf_vals) if conf_vals else np.array([], dtype=float)

    summary = {
        "version": ver,
        "file": path.name,
        "status": "ok",
        "india_rows": total_india_rows,
        "india_coder_years": int(len(ind_cy)),
        "year_min": min(yearly_rows) if yearly_rows else None,
        "year_max": max(yearly_rows) if yearly_rows else None,
        "unique_coders_total": len(all_coders),
        "avg_coders_per_year": round(float(np.mean([len(v) for v in yearly_coders.values()])), 2) if yearly_coders else 0.0,
        "coder_col": coder_col,
        "conf_col": rel_col or "",
        "conf_mean": round(float(np.mean(conf_arr)), 4) if conf_arr.size else None,
        "conf_p10": round(float(np.percentile(conf_arr, 10)), 4) if conf_arr.size else None,
        "conf_p50": round(float(np.percentile(conf_arr, 50)), 4) if conf_arr.size else None,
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
    ap.add_argument("--extracted-dir", "--archive-dir", dest="extracted_dir", required=True)
    ap.add_argument("--include-v11-1", action="store_true", help="Include duplicate v11.1 slice")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--chunksize", type=int, default=250_000)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = find_coder_files(Path(args.extracted_dir), include_v11_1=args.include_v11_1)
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
