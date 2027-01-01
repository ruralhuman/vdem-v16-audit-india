#!/usr/bin/env python3
"""
Sensitivity & Diagnostic Re-Ranking Script (NOT a "true" democracy score).

Computes:
1. Full-archive global rank draws (N=179) when --cy-csv is provided (using
   per-country v2x_polyarchy_codelow/codehigh if present, else fallback).
2. Slice bootstrap rank intervals from outputs/wp1_v16_india/vdem_2025_peers_85_115.csv.
3. Optional z-score consensus across any external numeric columns present.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


def compute_rank_draws(
    est: np.ndarray, low: np.ndarray, high: np.ndarray, n_draws: int, seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    sigma = np.maximum((high - low) / (2.0 * 0.9945), 1e-4)
    draws = np.clip(rng.normal(est, sigma, size=(n_draws, len(est))), 0.0, 1.0)
    order = np.argsort(-draws, axis=1)
    ranks = np.empty_like(order)
    ranks[np.arange(n_draws)[:, None], order] = np.arange(1, len(est) + 1)[None, :]
    return (
        np.median(ranks, axis=0),
        np.percentile(ranks, 16, axis=0),
        np.percentile(ranks, 84, axis=0),
        np.percentile(ranks, 2.5, axis=0),
        np.percentile(ranks, 97.5, axis=0),
    )


def load_peers(outputs_dir: Path) -> pd.DataFrame:
    peers_path = outputs_dir / "vdem_2025_peers_85_115.csv"
    if not peers_path.exists():
        raise FileNotFoundError(f"Missing {peers_path}")
    df = pd.read_csv(peers_path)
    col_map = {}
    for c in df.columns:
        cl = c.lower()
        if cl in ("country", "country_name", "name") and "country" not in col_map.values():
            col_map[c] = "country"
        elif "polyarchy" in cl and "low" not in cl and "high" not in cl and "sd" not in cl:
            col_map[c] = "vdem_est"
        elif cl in ("codelow", "v2x_polyarchy_codelow", "hpd_low", "low", "ci_low"):
            col_map[c] = "vdem_low"
        elif cl in ("codehigh", "v2x_polyarchy_codehigh", "hpd_high", "high", "ci_high"):
            col_map[c] = "vdem_high"
    df = df.rename(columns=col_map)
    if "vdem_low" not in df.columns or "vdem_high" not in df.columns:
        df["vdem_low"] = df["vdem_est"] - 0.044
        df["vdem_high"] = df["vdem_est"] + 0.044
    return df


def run_global_cy(cy_csv: Path, year: int, n_draws: int, seed: int) -> pd.DataFrame:
    cy = pd.read_csv(cy_csv, low_memory=False)
    cy = cy[cy["year"] == year].dropna(subset=["v2x_polyarchy"]).copy()
    name_col = "country_name" if "country_name" in cy.columns else "country"
    low_col = "v2x_polyarchy_codelow" if "v2x_polyarchy_codelow" in cy.columns else None
    high_col = "v2x_polyarchy_codehigh" if "v2x_polyarchy_codehigh" in cy.columns else None
    est = cy["v2x_polyarchy"].to_numpy(dtype=float)
    low = cy[low_col].to_numpy(dtype=float) if low_col else est - 0.044
    high = cy[high_col].to_numpy(dtype=float) if high_col else est + 0.044
    med, p16, p84, p025, p975 = compute_rank_draws(est, low, high, n_draws, seed)
    out = pd.DataFrame({
        "country_id": cy.get("country_id", np.arange(len(cy))),
        "country": cy[name_col].values,
        "v2x_polyarchy": est,
        "global_rank_med": med,
        "global_rank_p16": p16,
        "global_rank_p84": p84,
        "global_rank_p025": p025,
        "global_rank_p975": p975,
    })
    return out.sort_values("global_rank_med").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--cy-csv", type=Path, default=None)
    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument("--draws", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    summary: dict = {
        "disclaimer": "Sensitivity/diagnostic view only; NOT a substitute for official V-Dem indices.",
        "independence_note": "Monte Carlo rank draws assume independent Normal errors across countries (ignoring shared IRT posterior covariance); treat as an independence-approximation sensitivity bound.",
    }

    if args.cy_csv and args.cy_csv.exists():
        g = run_global_cy(args.cy_csv, args.year, args.draws, args.seed)
        g_csv = args.outputs_dir / f"global_rank_sensitivity_{args.year}.csv"
        g.to_csv(g_csv, index=False)
        india_g = g[g["country"].astype(str).str.contains("India", case=False, na=False)]
        summary["global_csv"] = str(g_csv)
        summary["india_global"] = india_g.to_dict(orient="records")
        print(india_g.to_string(index=False))

    df = load_peers(args.outputs_dir)
    med, p16, p84, p025, p975 = compute_rank_draws(
        df["vdem_est"].to_numpy(dtype=float),
        df["vdem_low"].to_numpy(dtype=float),
        df["vdem_high"].to_numpy(dtype=float),
        args.draws,
        args.seed,
    )
    df["boot_rank_median"] = med
    df["boot_rank_p16"] = p16
    df["boot_rank_p84"] = p84
    df["boot_rank_p025"] = p025
    df["boot_rank_p975"] = p975
    out_csv = args.outputs_dir / "india_sensitivity_rerank_diagnostic.csv"
    df.to_csv(out_csv, index=False)
    india_s = df[df["country"].astype(str).str.contains("India", case=False, na=False)]
    summary["slice_csv"] = str(out_csv)
    summary["india_slice"] = india_s[["country", "vdem_est", "boot_rank_median", "boot_rank_p16", "boot_rank_p84"]].to_dict(orient="records")

    out_json = args.outputs_dir / "india_sensitivity_rerank_summary.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {out_csv} and {out_json}")


if __name__ == "__main__":
    main()
