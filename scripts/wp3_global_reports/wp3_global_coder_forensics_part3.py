#!/usr/bin/env python3
"""
White Paper III - Phase 1B (Part 3 Patch & Standalone Runner)
Longitudinal Confidence-Polarization Audit across v9-v16 (deduplicated) for 10 Focal Polities.
Handles heterogeneous coder-level schemas (country_id / country_text_id / country_name,
UTF-8 BOM / whitespace, and filters out auxiliary CSVs lacking coder_id).
"""

import re
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
ARCHIVE_DIR = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs" / "wp3_global_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LONGITUDINAL_FOCAL_CODES = {
    "IND", "USA", "BRA", "IDN", "MEX", "DEU", "SWE", "GBR", "TUR", "HUN"
}
LONGITUDINAL_VARS = ["v2csprtcpt", "v2juhcind", "v2mecenefm", "v2psoppaut"]


def detect_sep(csv_path: Path) -> str:
    with csv_path.open("r", encoding="utf-8-sig", errors="ignore") as f:
        header = f.readline()
    return ";" if header.count(";") > header.count(",") else ","


def find_v16_cy() -> Path:
    for p in ARCHIVE_DIR.rglob("*v16*.csv"):
        if p.name.startswith("._") or "coder" in p.name.lower():
            continue
        if "full" in p.name.lower():
            return p
    raise FileNotFoundError("V-Dem-CY-Full+Others-v16.csv not found")


def discover_coder_files(archive_dir: Path) -> dict:
    """Return canonical coder-level observation CSV per version (must contain coder_id; skip v11.1)."""
    found = {}
    for p in sorted(archive_dir.rglob("*.csv")):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = f"{p.parent.name}/{p.name}".lower()
        if "coder" not in low:
            continue
        m = re.search(r"v(\d+(?:\.\d+)?)", f"{p.parent.name}/{p.name}", flags=re.IGNORECASE)
        if not m:
            continue
        ver = m.group(1)
        if ver == "11.1":
            continue
        sep = detect_sep(p)
        try:
            hdr = [c.strip().strip('"').lstrip("\ufeff") for c in pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()]
        except Exception:
            continue
        if "coder_id" not in hdr:
            print(f"  [SKIP non-observation CSV] {p.name} (cols={len(hdr)}, no coder_id)")
            continue
        parts = ver.split(".")
        vt = (int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
        if vt not in found or p.stat().st_size > found[vt]["size"]:
            found[vt] = {
                "vtuple": vt,
                "vlabel": f"v{ver}",
                "path": p,
                "sep": sep,
                "size": p.stat().st_size,
                "hdr": hdr,
            }
    return dict(sorted(found.items()))


def load_focal_meta(v16_cy: Path) -> pd.DataFrame:
    df = pd.read_csv(
        v16_cy,
        usecols=["country_id", "country_name", "country_text_id", "year"],
        low_memory=False,
    )
    df = df[df["year"] == 2025].drop_duplicates(subset=["country_id"])
    focal = df[df["country_text_id"].isin(LONGITUDINAL_FOCAL_CODES)].copy()
    focal["country_id"] = focal["country_id"].astype(int)
    return focal[["country_id", "country_text_id", "country_name"]].reset_index(drop=True)


def main():
    print("=" * 78)
    print("PART 3: LONGITUDINAL CONFIDENCE-POLARIZATION AUDIT (v9-v16, 10 FOCAL POLITIES)")
    print("=" * 78)

    focal_meta = load_focal_meta(find_v16_cy())
    focal_cids = set(focal_meta["country_id"].tolist())
    focal_codes = set(focal_meta["country_text_id"].tolist())
    focal_names = set(focal_meta["country_name"].tolist())

    cid_to_code = dict(zip(focal_meta["country_id"], focal_meta["country_text_id"]))
    cid_to_name = dict(zip(focal_meta["country_id"], focal_meta["country_name"]))
    code_to_cid = dict(zip(focal_meta["country_text_id"], focal_meta["country_id"]))
    name_to_cid = dict(zip(focal_meta["country_name"], focal_meta["country_id"]))
    # Handle Türkiye / Turkey spelling shift across v9-v16
    name_to_cid["Turkey"] = code_to_cid["TUR"]
    focal_names.add("Turkey")

    coder_files = discover_coder_files(ARCHIVE_DIR)
    print(f"Verified {len(coder_files)} coder-observation CSVs:")
    for vt, info in coder_files.items():
        id_cols = [c for c in ("country_id", "country_text_id", "country_name") if c in info["hdr"]]
        date_cols = [c for c in ("historical_date", "year") if c in info["hdr"]]
        print(f"  {info['vlabel']:4s} | {info['size']/1e6:7.1f} MB | sep='{info['sep']}' | id={id_cols} | date={date_cols} | {info['path'].name}")

    summary_rows = []
    for vt, info in coder_files.items():
        p = info["path"]
        sep = info["sep"]
        vlabel = info["vlabel"]
        raw_hdr = pd.read_csv(p, sep=sep, nrows=0, low_memory=False).columns.tolist()
        clean_map = {c: c.strip().strip('"').lstrip("\ufeff") for c in raw_hdr}
        rev_map = {v: k for k, v in clean_map.items()}

        date_col = "historical_date" if "historical_date" in rev_map else ("year" if "year" in rev_map else None)
        id_col = None
        for cand in ("country_id", "country_text_id", "country_name"):
            if cand in rev_map:
                id_col = cand
                break
        if date_col is None or id_col is None:
            print(f"  [WARN] Skipping {vlabel}: missing date_col={date_col} or id_col={id_col}")
            continue

        vars_present = [v for v in LONGITUDINAL_VARS if v in rev_map]
        confs_present = [f"{v}_conf" for v in LONGITUDINAL_VARS if f"{v}_conf" in rev_map]
        want_clean = ["coder_id", id_col, date_col] + vars_present + confs_present
        usecols_raw = [rev_map[c] for c in want_clean if c in rev_map]

        pieces = []
        for chunk in pd.read_csv(p, sep=sep, usecols=usecols_raw, chunksize=250_000, low_memory=False):
            chunk = chunk.rename(columns=clean_map)
            if id_col == "country_id":
                chunk["cid_norm"] = pd.to_numeric(chunk["country_id"], errors="coerce")
                sub = chunk[chunk["cid_norm"].isin(focal_cids)].copy()
            elif id_col == "country_text_id":
                s = chunk["country_text_id"].astype(str).str.strip()
                sub = chunk[s.isin(focal_codes)].copy()
                sub["cid_norm"] = sub["country_text_id"].astype(str).str.strip().map(code_to_cid)
            else:
                s = chunk["country_name"].astype(str).str.strip()
                sub = chunk[s.isin(focal_names)].copy()
                sub["cid_norm"] = sub["country_name"].astype(str).str.strip().map(name_to_cid)

            if not len(sub):
                continue

            if date_col == "historical_date":
                sub["yr"] = pd.to_numeric(sub[date_col].astype(str).str.slice(0, 4), errors="coerce")
            else:
                sub["yr"] = pd.to_numeric(sub[date_col], errors="coerce")
            sub = sub[sub["yr"] >= 2015].copy()
            if len(sub):
                pieces.append(sub)

        if not pieces:
            print(f"  [WARN] No 2015+ focal rows extracted from {vlabel}")
            continue

        df = pd.concat(pieces, ignore_index=True)
        df["cid_norm"] = df["cid_norm"].astype(int)
        df["yr"] = df["yr"].astype(int)
        max_yr = int(df["yr"].max())

        for cid in sorted(focal_cids):
            g = df[df["cid_norm"] == cid]
            if not len(g):
                continue
            n_coders = int(g["coder_id"].nunique())

            conf_vals = []
            for cc in confs_present:
                s = pd.to_numeric(g[cc].astype(str).str.replace(",", ".", regex=False), errors="coerce").dropna()
                if len(s):
                    conf_vals.append(s.values)
            if conf_vals:
                all_c = np.concatenate(conf_vals)
                if np.nanmedian(all_c) > 1.5:
                    all_c = all_c / 100.0
                conf_mean = float(np.nanmean(all_c))
            else:
                conf_mean = np.nan

            g_term = g[g["yr"] == max_yr].sort_values(date_col)
            n_coders_term = int(g_term["coder_id"].nunique())
            term_conf_vals = []
            for cc in confs_present:
                st = pd.to_numeric(g_term[cc].astype(str).str.replace(",", ".", regex=False), errors="coerce").dropna()
                if len(st):
                    term_conf_vals.append(st.values)
            if term_conf_vals:
                tc = np.concatenate(term_conf_vals)
                if np.nanmedian(tc) > 1.5:
                    tc = tc / 100.0
                conf_term_mean = float(np.nanmean(tc))
            else:
                conf_term_mean = np.nan

            sds = []
            for v in vars_present:
                sv = g_term[["coder_id", v]].dropna().drop_duplicates(subset=["coder_id"], keep="last")[v]
                sv = pd.to_numeric(sv.astype(str).str.replace(",", ".", regex=False), errors="coerce").dropna()
                if len(sv) >= 2:
                    sds.append(float(sv.std(ddof=1)))
            term_sd_mean = float(np.mean(sds)) if sds else np.nan

            summary_rows.append({
                "version": vlabel,
                "terminal_year": max_yr,
                "country_id": cid,
                "country_text_id": cid_to_code[cid],
                "country_name": cid_to_name[cid],
                "unique_coders_2015plus": n_coders,
                "unique_coders_terminal_yr": n_coders_term,
                "conf_mean_2015plus": round(conf_mean, 4) if np.isfinite(conf_mean) else np.nan,
                "conf_mean_terminal_yr": round(conf_term_mean, 4) if np.isfinite(conf_term_mean) else np.nan,
                "terminal_yr_mean_intercoder_sd": round(term_sd_mean, 4) if np.isfinite(term_sd_mean) else np.nan,
            })
        print(f"  Processed {vlabel:4s} (id={id_col}, terminal_year={max_yr}, rows_2015+={len(df):,})")

    long_df = pd.DataFrame(summary_rows)
    long_df.to_csv(OUT_DIR / "focal10_v9_v16_conf_polarization.csv", index=False)

    # Compare earliest available version (prefer v9, else v10) vs v16
    avail_vers = long_df["version"].unique().tolist()
    base_v = "v9" if "v9" in avail_vers else (avail_vers[0] if avail_vers else None)
    p_base = long_df[long_df["version"] == base_v].set_index("country_text_id")
    p_v16 = long_df[long_df["version"] == "v16"].set_index("country_text_id")

    comp_rows = []
    for code in sorted(LONGITUDINAL_FOCAL_CODES):
        if code in p_base.index and code in p_v16.index:
            rb, r16 = p_base.loc[code], p_v16.loc[code]
            comp_rows.append({
                "country_name": r16["country_name"],
                "base_v": base_v,
                "coders_base": int(rb["unique_coders_2015plus"]),
                "coders_v16": int(r16["unique_coders_2015plus"]),
                "coders_term_base": int(rb["unique_coders_terminal_yr"]),
                "coders_term_v16": int(r16["unique_coders_terminal_yr"]),
                "conf_base": rb["conf_mean_2015plus"],
                "conf_v16": r16["conf_mean_2015plus"],
                "d_conf": round(r16["conf_mean_2015plus"] - rb["conf_mean_2015plus"], 4),
                "sd_base": rb["terminal_yr_mean_intercoder_sd"],
                "sd_v16": r16["terminal_yr_mean_intercoder_sd"],
                "d_sd": round(r16["terminal_yr_mean_intercoder_sd"] - rb["terminal_yr_mean_intercoder_sd"], 4),
            })
    comp_df = pd.DataFrame(comp_rows).sort_values("sd_v16", ascending=False)
    comp_df.to_csv(OUT_DIR / "focal10_v9_vs_v16_conf_sd_delta.csv", index=False)

    print(f"\n--- PART 3: 10-COUNTRY CONFIDENCE VS POLARIZATION SHIFT ({base_v} -> v16) ---")
    print(comp_df.to_string(index=False))


if __name__ == "__main__":
    main()
