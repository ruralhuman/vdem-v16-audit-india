#!/usr/bin/env python3
"""
Direct local verification of Coder 77283 (India, country_id=39) across
V-Dem Coder-Level v15 and v16 archives. Replaces Grok extract-derived
peer offsets and confidence figures with exact reproducible CSV values.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent
ARCHIVE = REPO / "vdem-archive" / "extracted"
OUT_DIR = REPO / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CODER_ID = 77283
TARGET_VARS = ["v2juhcind", "v2exrescon", "v2elfrfair", "v2mecenefm", "v2juncind"]


def find_coder_csv(ver: str) -> Path | None:
    for p in sorted(ARCHIVE.rglob("*.csv")):
        if p.name.startswith("._") or "__MACOSX" in p.parts:
            continue
        low = p.name.lower()
        if "coder-level" in low and f"-{ver}" in low:
            return p
    return None


def inspect_version(ver: str, path: Path) -> dict:
    hdr = pd.read_csv(path, nrows=0, low_memory=False).columns.tolist()
    date_col = "historical_date" if "historical_date" in hdr else "year"
    want = ["country_id", "country_text_id", "coder_id", date_col]
    for v in TARGET_VARS:
        for col in (v, f"{v}_conf", f"{v}_beta"):
            if col in hdr:
                want.append(col)
    usecols = list(dict.fromkeys([c for c in want if c in hdr]))

    chunks = []
    for chunk in pd.read_csv(path, usecols=usecols, chunksize=200_000, low_memory=False):
        if "country_id" in chunk.columns:
            sub = chunk[pd.to_numeric(chunk["country_id"], errors="coerce") == 39]
        else:
            sub = chunk[chunk["country_text_id"].astype(str).str.strip().str.upper() == "IND"]
        if len(sub):
            chunks.append(sub)
    if not chunks:
        return {"version": ver, "status": "no_india_rows"}

    ind = pd.concat(chunks, ignore_index=True)
    ind["yr"] = pd.to_numeric(ind[date_col].astype(str).str.slice(0, 4), errors="coerce")
    ind = ind.dropna(subset=["yr"]).copy()
    ind["yr"] = ind["yr"].astype(int)
    ind["coder_id"] = pd.to_numeric(ind["coder_id"], errors="coerce")
    ind = ind.sort_values(date_col)

    c_raw = ind[ind["coder_id"] == CODER_ID].copy()
    cy = ind.groupby(["coder_id", "yr"], as_index=False).last()
    c_cy = cy[cy["coder_id"] == CODER_ID].copy()

    res = {
        "version": ver,
        "file": path.name,
        "coder_raw_rows": int(len(c_raw)),
        "coder_unique_years": int(c_cy["yr"].nunique()),
        "year_min": int(c_cy["yr"].min()) if len(c_cy) else None,
        "year_max": int(c_cy["yr"].max()) if len(c_cy) else None,
        "variables": {},
    }

    for v in TARGET_VARS:
        if v not in cy.columns:
            continue
        sub15 = cy[(cy["yr"] >= 2015) & cy[v].notna()].copy()
        c15 = sub15[sub15["coder_id"] == CODER_ID]
        p15 = sub15[sub15["coder_id"] != CODER_ID]
        peer_by_yr = p15.groupby("yr")[v].mean()
        merged_off = c15[["yr", v]].merge(peer_by_yr.rename("peer_mean"), on="yr", how="inner")
        offsets = merged_off[v] - merged_off["peer_mean"]

        bcol = f"{v}_beta"
        ccol = f"{v}_conf"
        beta_vals = pd.to_numeric(c_cy[bcol], errors="coerce").dropna().unique() if bcol in c_cy.columns else []
        conf14 = pd.to_numeric(cy[(cy["coder_id"] == CODER_ID) & (cy["yr"] >= 2014)][ccol], errors="coerce").dropna() if ccol in cy.columns else pd.Series(dtype=float)
        if len(conf14) and conf14.median() > 1.5:
            conf14 = conf14 / 100.0

        res["variables"][v] = {
            "n_yrs_2015plus": int(len(c15)),
            "coder_mean_2015plus": round(float(c15[v].mean()), 4) if len(c15) else None,
            "peer_mean_2015plus": round(float(merged_off["peer_mean"].mean()), 4) if len(merged_off) else None,
            "offset_min_2015plus": round(float(offsets.min()), 4) if len(offsets) else None,
            "offset_max_2015plus": round(float(offsets.max()), 4) if len(offsets) else None,
            "offset_mean_2015plus": round(float(offsets.mean()), 4) if len(offsets) else None,
            "conf_mean_2014plus": round(float(conf14.mean()), 4) if len(conf14) else None,
            "beta": round(float(beta_vals[0]), 4) if len(beta_vals) else None,
            "beta_is_constant": bool(len(beta_vals) == 1) if len(beta_vals) else None,
        }
    return res


def main() -> None:
    out = {}
    for ver in ("v15", "v16"):
        p = find_coder_csv(ver)
        if p is None:
            print(f"[SKIP] Coder-Level {ver} CSV not found under {ARCHIVE}")
            continue
        print(f"[AUDIT] Inspecting Coder {CODER_ID} in {p.name}...")
        out[ver] = inspect_version(ver, p)
    out_path = OUT_DIR / "coder_77283_local_verification.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    print(f"[SAVED] {out_path}")


if __name__ == "__main__":
    main()
