#!/usr/bin/env python3
"""
Cross-Study Forensic Synthesis Suite — Tests 1, 2 & 3
Links the V-Dem Audit Trilogy (v5–v16), WGI 2026 Sovereign Audit (v2.1),
and Grier & Grier (2026) Re-Audit (v1.2) on local primary archives.

Tests executed:
  TEST 1 — V-Dem Vintage Drift Inside Grier & Grier's 18-Donor Governance SCM (v10 -> v16)
           Holds the calendar window strictly fixed (1984–2019 common overlap + 1984–2023 v14–v16)
           to measure pure vintage-induced shifts in India's post-2014 SCM gap, exact permutation
           rank, and Greece's donor weight.
  TEST 2 — Does V-Dem's Population-Scale Penalty Leak Into WGI 2026, WJP 2026 & Fitch SRM?
           Runs HC3 robust OLS (log10 Pop controlling for log10 GDP/cap & 6-Region FE) across
           V-Dem v16, WGI 2026 (all 6 dims + composite + Fitch notches + Equal-Weight/No-NGO
           counterfactuals if present), and WJP 2026.
  TEST 3 — Upstream V-Dem Coder Fragility & Drift vs. Downstream Fitch Credit Noise & WGI Drift
           Merges ~175+ polities across V-Dem WP3 coder/drift outputs and WGI Phase 5 Fitch SRM
           noise/vintage outputs to test whether thin juries (Kish N_eff), bridge silos, and
           V-Dem retroactive drift predict wider sovereign credit blur and WGI vintage shifts.

Usage:
  python3 meta_audit_tests_1_to_3.py --workspace /Volumes/4tbSuperDrive/v-dem-workspace --discover-only
  python3 meta_audit_tests_1_to_3.py --workspace /Volumes/4tbSuperDrive/v-dem-workspace
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import optimize, stats
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

FITCH_WGI_COEF = 0.079  # Active April 27, 2026 Fitch Sovereign Rating Model (+0.079 notches / pct pt)


# ---------------------------------------------------------------------------
# Auto-Discovery Utilities
# ---------------------------------------------------------------------------

def is_real_file(p: Path) -> bool:
    return p.is_file() and not p.name.startswith("._") and ".venv" not in p.parts and ".git" not in p.parts


def discover_files(roots: List[Path]) -> Dict[str, object]:
    """Scan local workspace roots to locate primary archives & prior audit outputs."""
    found: Dict[str, object] = {
        "vdem_vintages": {},          # e.g. {"v10": Path(...), ..., "v16": Path(...)}
        "vdem_v16_full": None,
        "wp3_coder_neff": None,
        "wp3_bridges": None,
        "wp3_drift": None,
        "grier_gov_panel": None,
        "grier_wjp_json": None,
        "grier_wgi_json": None,
        "wgi_2026_xlsx": None,
        "wgi_fitch_noise_csv": None,
        "wgi_vintage_csv": None,
        "wgi_ew_csv": None,
        "wgi_no_ngo_ge_csv": None,
        "wjp_2026_xlsx": None,
    }

    all_files: List[Path] = []
    for root in roots:
        if root.exists():
            for p in root.rglob("*"):
                if is_real_file(p):
                    all_files.append(p)

    # 1. V-Dem Country-Year CSVs (v10..v16), preferring Full+Others over Core
    v_candidates: Dict[str, List[Tuple[int, Path]]] = {}
    v_pat = re.compile(r"^V-Dem-CY-(Full\+Others|Core)-v(1[0-6])(?:\.0)?\.csv$", re.I)
    for p in all_files:
        m = v_pat.match(p.name)
        if m and p.stat().st_size > 20_000_000:
            kind = m.group(1).lower()
            ver = f"v{m.group(2)}"
            priority = 0 if "full" in kind else 1
            v_candidates.setdefault(ver, []).append((priority, p))

    for ver, plist in sorted(v_candidates.items(), key=lambda kv: int(kv[0][1:])):
        plist.sort(key=lambda t: (t[0], len(str(t[1]))))
        found["vdem_vintages"][ver] = plist[0][1]
        if ver == "v16" and plist[0][0] == 0:
            found["vdem_v16_full"] = plist[0][1]

    # Helper to pick shortest path matching substring patterns
    def pick(patterns: List[str], exts: Tuple[str, ...]) -> Optional[Path]:
        hits = []
        for p in all_files:
            if p.suffix.lower() not in exts:
                continue
            low = p.name.lower()
            if all(pat in low for pat in patterns):
                hits.append(p)
        if not hits:
            return None
        hits.sort(key=lambda x: len(str(x)))
        return hits[0]

    # 2. Grier audit files
    found["grier_gov_panel"] = pick(["governance_panel"], (".csv",))
    found["grier_wjp_json"] = pick(["grier_audit_wjp_rule_of_law"], (".json",))
    found["grier_wgi_json"] = pick(["grier_audit_phase4b_local_wgi"], (".json",))

    # 3. WGI 2026 files
    found["wgi_2026_xlsx"] = pick(["wgidataset", "2026"], (".xlsx",)) or pick(["wgidataset_with_sourcedata"], (".xlsx",))
    found["wgi_fitch_noise_csv"] = pick(["robustness_check3_fitch_srm_empirical_noise"], (".csv",))
    found["wgi_vintage_csv"] = (
        pick(["vintage", "2023"], (".csv",))
        or pick(["phase3c", "vintage"], (".csv",))
        or pick(["global_vintage"], (".csv",))
    )
    found["wgi_ew_csv"] = pick(["robustness_check1"], (".csv",))
    found["wgi_no_ngo_ge_csv"] = pick(["robustness_check4_global_no_ngo_ge"], (".csv",))

    # 4. WP3 V-Dem coder & drift outputs
    found["wp3_coder_neff"] = (
        pick(["wp3", "neff"], (".csv",))
        or pick(["wp3", "coder", "country"], (".csv",))
        or pick(["global_coder", "neff"], (".csv",))
    )
    found["wp3_bridges"] = (
        pick(["wp3", "bridge"], (".csv",))
        or pick(["global", "bridge"], (".csv",))
    )
    found["wp3_drift"] = (
        pick(["wp3", "drift", "country"], (".csv",))
        or pick(["global_retroactive_drift", "country"], (".csv",))
        or pick(["wp3", "retroactive"], (".csv",))
    )

    # 5. WJP 2026 workbook
    found["wjp_2026_xlsx"] = (
        pick(["wjp", "2026"], (".xlsx",))
        or pick(["rule_of_law", "2026"], (".xlsx",))
        or pick(["historical_data"], (".xlsx",))
    )
    return found


# ---------------------------------------------------------------------------
# Synthetic Control Solver (Levels & Ferman-Pinto Demeaned)
# ---------------------------------------------------------------------------

def solve_simplex_weights(Y_donors_pre: np.ndarray, y_treated_pre: np.ndarray) -> np.ndarray:
    """Solve min_w ||Y_donors_pre @ w - y_treated_pre||_2^2 s.t. w >= 0, sum(w) = 1."""
    J = Y_donors_pre.shape[1]
    if J == 0:
        return np.array([])
    w0 = np.full(J, 1.0 / J)

    def loss(w: np.ndarray) -> float:
        r = Y_donors_pre @ w - y_treated_pre
        return float(np.dot(r, r))

    def grad(w: np.ndarray) -> np.ndarray:
        r = Y_donors_pre @ w - y_treated_pre
        return 2.0 * (Y_donors_pre.T @ r)

    res = optimize.minimize(
        loss,
        w0,
        jac=grad,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * J,
        constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    w = np.clip(res.x, 0.0, 1.0)
    s = w.sum()
    return w / s if s > 0 else w0


def run_scm_panel(
    panel_df: pd.DataFrame,
    treated_iso: str,
    pre_years: List[int],
    post_years: List[int],
    demeaned: bool = False,
) -> Dict[str, object]:
    """
    panel_df: pivoted DataFrame with index=year, columns=iso3, values=outcome (no NaNs across pre+post).
    Computes treated gap, pre-RMSPE, post-RMSPE, RMSPE ratio, donor weights, and exact permutation p-value.
    """
    all_years = pre_years + post_years
    sub = panel_df.loc[all_years].dropna(axis=1, how="any")
    if treated_iso not in sub.columns or sub.shape[1] < 4:
        return {"error": f"Insufficient complete units ({sub.shape[1]}) or missing {treated_iso}"}

    units = list(sub.columns)
    donors = [u for u in units if u != treated_iso]

    def fit_one(target: str, pool: List[str]) -> Tuple[np.ndarray, np.ndarray, float, float, np.ndarray]:
        y_pre = sub.loc[pre_years, target].to_numpy(dtype=float)
        y_post = sub.loc[post_years, target].to_numpy(dtype=float)
        X_pre = sub.loc[pre_years, pool].to_numpy(dtype=float)
        X_post = sub.loc[post_years, pool].to_numpy(dtype=float)

        if demeaned:
            y_bar = y_pre.mean()
            X_bar = X_pre.mean(axis=0)
            w = solve_simplex_weights(X_pre - X_bar, y_pre - y_bar)
            syn_pre = y_bar + (X_pre - X_bar) @ w
            syn_post = y_bar + (X_post - X_bar) @ w
        else:
            w = solve_simplex_weights(X_pre, y_pre)
            syn_pre = X_pre @ w
            syn_post = X_post @ w

        gap_pre = y_pre - syn_pre
        gap_post = y_post - syn_post
        pre_rmspe = float(np.sqrt(np.mean(gap_pre ** 2)))
        post_rmspe = float(np.sqrt(np.mean(gap_post ** 2)))
        return gap_pre, gap_post, pre_rmspe, post_rmspe, w

    gap_pre, gap_post, pre_rmspe, post_rmspe, w = fit_one(treated_iso, donors)
    ratio_treated = post_rmspe / max(pre_rmspe, 1e-9)

    # Full in-space placebo distribution (exact Phipson & Smyth p = rank / N)
    ratios = {treated_iso: ratio_treated}
    mean_posts = {treated_iso: float(np.mean(gap_post))}
    for u in donors:
        pool_u = [x for x in units if x != u]
        _, gp_u, pre_u, post_u, _ = fit_one(u, pool_u)
        ratios[u] = post_u / max(pre_u, 1e-9)
        mean_posts[u] = float(np.mean(gp_u))

    n_units = len(units)
    # Rank by RMSPE ratio (1 = largest)
    rank_ratio = 1 + sum(1 for u, r in ratios.items() if u != treated_iso and r >= ratio_treated)
    p_exact_ratio = rank_ratio / n_units

    # Signed directional rank (for negative gap, rank 1 = most negative; for positive, most positive)
    att_treated = float(np.mean(gap_post))
    if att_treated < 0:
        rank_signed = 1 + sum(1 for u, v in mean_posts.items() if u != treated_iso and v <= att_treated)
    else:
        rank_signed = 1 + sum(1 for u, v in mean_posts.items() if u != treated_iso and v >= att_treated)
    p_exact_signed = rank_signed / n_units

    weights_dict = {d: round(float(wt), 4) for d, wt in zip(donors, w) if wt >= 0.001}
    top_donors = sorted(weights_dict.items(), key=lambda kv: -kv[1])[:5]

    return {
        "n_donors": len(donors),
        "n_units": n_units,
        "pre_rmspe": round(pre_rmspe, 5),
        "post_rmspe": round(post_rmspe, 5),
        "rmspe_ratio": round(ratio_treated, 4),
        "mean_post_gap": round(att_treated, 5),
        "terminal_gap": round(float(gap_post[-1]), 5),
        "gap_2013": round(float(gap_pre[-1]), 5),
        "rank_ratio": int(rank_ratio),
        "p_exact_ratio": round(p_exact_ratio, 4),
        "rank_signed": int(rank_signed),
        "p_exact_signed": round(p_exact_signed, 4),
        "greece_weight": round(float(weights_dict.get("GRC", 0.0)), 4),
        "top_donors": "; ".join(f"{k}:{v:.3f}" for k, v in top_donors),
    }


# ---------------------------------------------------------------------------
# TEST 1: V-Dem Vintage Drift Inside Grier & Grier's 18-Donor Governance SCM
# ---------------------------------------------------------------------------

def extract_grier_governance_donors(found: Dict[str, object]) -> List[str]:
    """Dynamically extract Grier & Grier's exact 18 governance donor ISO3 codes from local repo."""
    # Priority 1: Grier's exact 18-donor governance list from grier_audit_wjp_rule_of_law.json (includes GRC/MYS/BEN)
    for key in ["grier_wjp_json", "grier_wgi_json"]:
        jp = found.get(key)
        if isinstance(jp, Path) and jp.exists():
            data = json.loads(jp.read_text(encoding="utf-8"))
            def find_iso_list(obj):
                if isinstance(obj, list) and 17 <= len(obj) <= 19 and all(isinstance(x, str) and len(x) == 3 and x.isalpha() for x in obj):
                    return [x.upper() for x in obj]
                if isinstance(obj, dict):
                    for v in obj.values():
                        res = find_iso_list(v)
                        if res:
                            return res
                return None
            iso_list = find_iso_list(data)
            if iso_list:
                if "IND" not in iso_list:
                    iso_list.append("IND")
                return sorted(set(iso_list))

    # Fallback: Grier's governance_panel.csv
    gp = found.get("grier_gov_panel")
    if isinstance(gp, Path) and gp.exists():
        df = pd.read_csv(gp, nrows=5000)
        iso_col = next((c for c in ["country_text_id", "iso3", "iso", "ccode_iso3", "code"] if c in df.columns), None)
        if iso_col:
            codes = sorted(set(df[iso_col].dropna().astype(str).str.strip().str.upper()))
            if "IND" in codes and len(codes) >= 15:
                return codes

    # Priority 2: grier_audit_wjp_rule_of_law.json or phase4b_local_wgi.json
    for key in ["grier_wjp_json", "grier_wgi_json"]:
        jp = found.get(key)
        if isinstance(jp, Path) and jp.exists():
            data = json.loads(jp.read_text(encoding="utf-8"))
            txt = json.dumps(data)
            # Look for explicit donor lists
            for k in ["donors", "governance_donors", "matched_donors", "donor_isos", "pool_isos"]:
                if k in data and isinstance(data[k], list) and len(data[k]) >= 15:
                    codes = sorted(set(str(x).upper() for x in data[k]))
                    if "IND" not in codes:
                        codes.append("IND")
                    return sorted(codes)
            # Search nested dicts for 18-item ISO3 list
            def find_iso_list(obj):
                if isinstance(obj, list) and 17 <= len(obj) <= 19 and all(isinstance(x, str) and len(x) == 3 and x.isalpha() for x in obj):
                    return [x.upper() for x in obj]
                if isinstance(obj, dict):
                    for v in obj.values():
                        res = find_iso_list(v)
                        if res:
                            return res
                return None
            iso_list = find_iso_list(data)
            if iso_list:
                if "IND" not in iso_list:
                    iso_list.append("IND")
                return sorted(set(iso_list))
    return []


def run_test_1(found: Dict[str, object], out_dir: Path) -> Tuple[pd.DataFrame, Dict[str, object]]:
    print("\n" + "=" * 78)
    print("TEST 1: V-Dem Vintage Drift Inside Grier & Grier's 18-Donor Governance SCM")
    print("=" * 78)

    vintages: Dict[str, Path] = found["vdem_vintages"]  # type: ignore
    pool_isos = extract_grier_governance_donors(found)

    if not vintages:
        print("[SKIP] No V-Dem Country-Year CSVs (v10–v16) found in workspace.")
        return pd.DataFrame(), {"status": "skipped", "reason": "no_vdem_vintages"}
    if not pool_isos:
        print("[SKIP] Could not auto-extract Grier's 18 governance donor ISO3s.")
        print("       Pass --grier-donors-file <path/to/governance_panel.csv> to enable Test 1.")
        return pd.DataFrame(), {"status": "skipped", "reason": "no_grier_donors"}

    print(f"[INFO] Found {len(vintages)} V-Dem vintages: {', '.join(vintages.keys())}")
    print(f"[INFO] Extracted Grier governance pool ({len(pool_isos)} units incl. IND): {', '.join(pool_isos)}")

    outcomes = [
        "v2x_polyarchy",
        "v2x_libdem",
        "v2x_corr",
        "v2x_jucon",
        "v2x_rule",
        "v2x_freexp_altinf",
    ]
    rows = []

    for ver, csv_path in vintages.items():
        header = pd.read_csv(csv_path, nrows=0).columns.tolist()
        iso_col = "country_text_id" if "country_text_id" in header else None
        if iso_col is None or "year" not in header:
            print(f"[WARN] Skipping {ver} ({csv_path.name}): missing country_text_id or year")
            continue

        avail_outcomes = [o for o in outcomes if o in header]
        usecols = [iso_col, "year"] + avail_outcomes
        df = pd.read_csv(csv_path, usecols=usecols, low_memory=False)
        df[iso_col] = df[iso_col].astype(str).str.strip().str.upper()
        df = df[df[iso_col].isin(pool_isos) & (df["year"] >= 1984)].copy()
        max_year = int(df["year"].max())

        # Fixed common window across all v10–v16: 1984–2019 (pre: 1984–2013, post: 2014–2019)
        windows = [("fixed_1984_2019", list(range(1984, 2014)), list(range(2014, 2020)))]
        # Also run Grier's full 1984–2023 window for v14–v16
        if max_year >= 2023:
            windows.append(("grier_1984_2023", list(range(1984, 2014)), list(range(2014, 2024))))

        for win_name, pre_yrs, post_yrs in windows:
            if max_year < max(post_yrs):
                continue
            for outcome in avail_outcomes:
                piv = df.pivot_table(index="year", columns=iso_col, values=outcome, aggfunc="mean")
                for spec_name, demeaned in [("levels_scm", False), ("demeaned_scm", True)]:
                    res = run_scm_panel(piv, "IND", pre_yrs, post_yrs, demeaned=demeaned)
                    if "error" in res:
                        continue
                    rows.append({
                        "vintage": ver,
                        "window": win_name,
                        "outcome": outcome,
                        "spec": spec_name,
                        **res,
                    })

    res_df = pd.DataFrame(rows)
    if res_df.empty:
        print("[WARN] Test 1 produced 0 rows.")
        return res_df, {"status": "empty"}

    out_csv = out_dir / "test1_vdem_vintage_grier_scm.csv"
    res_df.to_csv(out_csv, index=False)

    # Print crisp vintage comparison table (fixed 1984-2019, levels_scm)
    sub = res_df[(res_df["window"] == "fixed_1984_2019") & (res_df["spec"] == "levels_scm")]
    summary = {"status": "ok", "n_rows": len(res_df), "vintages": sorted(res_df["vintage"].unique().tolist()), "shifts_v10_to_v16": {}}
    print("\n--- TEST 1 SUMMARY: Pure Vintage Shift (Fixed Window 1984–2019, Levels SCM) ---")
    print(f"{'Outcome':<18} {'v10 ATT':>10} {'v16 ATT':>10} {'Δ(v16-v10)':>11} {'% Shift':>9} {'GRC Wt v10->v16':>17} {'Rank v10->v16':>14}")
    for outcome in outcomes:
        s_o = sub[sub["outcome"] == outcome].set_index("vintage")
        if "v10" in s_o.index and "v16" in s_o.index:
            a10 = float(s_o.loc["v10", "mean_post_gap"])
            a16 = float(s_o.loc["v16", "mean_post_gap"])
            delta = a16 - a10
            pct = (delta / abs(a10) * 100.0) if abs(a10) > 1e-6 else np.nan
            g10 = float(s_o.loc["v10", "greece_weight"])
            g16 = float(s_o.loc["v16", "greece_weight"])
            r10 = int(s_o.loc["v10", "rank_ratio"])
            r16 = int(s_o.loc["v16", "rank_ratio"])
            print(f"{outcome:<18} {a10:>+10.4f} {a16:>+10.4f} {delta:>+11.4f} {pct:>+8.1f}% {g10:>6.3f} -> {g16:<6.3f}  #{r10} -> #{r16}")
            summary["shifts_v10_to_v16"][outcome] = {
                "v10_att": a10,
                "v16_att": a16,
                "delta": round(delta, 5),
                "pct_change_mag": round(pct, 2) if not np.isnan(pct) else None,
                "greece_wt_v10": g10,
                "greece_wt_v16": g16,
                "rank_v10": r10,
                "rank_v16": r16,
            }
    print(f"[SAVED] {out_csv}")
    return res_df, summary


# ---------------------------------------------------------------------------
# TEST 2: Does V-Dem's Population-Scale Penalty Leak Into WGI 2026, WJP & Fitch?
# ---------------------------------------------------------------------------

def load_wgi_2026_2025_cross_section(wgi_xlsx: Path) -> pd.DataFrame:
    """Load 2025 WGI 2026 estimates across any sheet layout and compute mid_nm1 pct ranks + Fitch notches."""
    xl = pd.ExcelFile(wgi_xlsx)
    dim_map = {
        "va": "wgi_va", "vae": "wgi_va", "voice and accountability": "wgi_va",
        "pv": "wgi_pv", "pve": "wgi_pv", "political stability": "wgi_pv",
        "ge": "wgi_ge", "gee": "wgi_ge", "government effectiveness": "wgi_ge",
        "rq": "wgi_rq", "rqe": "wgi_rq", "regulatory quality": "wgi_rq",
        "rl": "wgi_rl", "rle": "wgi_rl", "rule of law": "wgi_rl",
        "cc": "wgi_cc", "cce": "wgi_cc", "control of corruption": "wgi_cc",
    }
    for sheet in xl.sheet_names:
        for hdr in (0, 1, 2):
            try:
                df = pd.read_excel(wgi_xlsx, sheet_name=sheet, header=hdr, nrows=5)
            except Exception:
                continue
            cols_low = {str(c).lower().strip(): c for c in df.columns}
            code_col = cols_low.get("code") or cols_low.get("iso3") or cols_low.get("countrycode") or cols_low.get("economy_code")
            yr_col = cols_low.get("year")
            ind_col = cols_low.get("indicator") or cols_low.get("dimension")
            est_col = cols_low.get("estimate") or cols_low.get("est") or cols_low.get("governance_estimate") or cols_low.get("score")
            if code_col and yr_col and ind_col and est_col:
                full = pd.read_excel(wgi_xlsx, sheet_name=sheet, header=hdr, usecols=[code_col, yr_col, ind_col, est_col])
                full[yr_col] = pd.to_numeric(full[yr_col], errors="coerce")
                target_yr = 2025 if (full[yr_col] == 2025).any() else full[yr_col].max()
                sub = full[full[yr_col] == target_yr].copy()
                sub["iso3"] = sub[code_col].astype(str).str.strip().str.upper()
                sub["ind"] = sub[ind_col].astype(str).str.strip().str.lower()
                sub[est_col] = pd.to_numeric(sub[est_col], errors="coerce")
                piv = sub.pivot_table(index="iso3", columns="ind", values=est_col, aggfunc="mean")
                out = pd.DataFrame(index=piv.index)
                for src_k, dst_k in dim_map.items():
                    if src_k in piv.columns and dst_k not in out.columns:
                        out[dst_k] = piv[src_k]
                if len(out.columns) >= 4:
                    pct_cols = []
                    for d in ["wgi_va", "wgi_pv", "wgi_ge", "wgi_rq", "wgi_rl", "wgi_cc"]:
                        if d in out.columns:
                            s = out[d].dropna()
                            n = len(s)
                            if n > 1:
                                ranks = s.rank(method="average")
                                out[f"{d}_pct"] = ((ranks - 1.0) / (n - 1.0)) * 100.0
                                pct_cols.append(f"{d}_pct")
                    if len(pct_cols) == 6:
                        out["wgi_comp_pct"] = out[pct_cols].mean(axis=1)
                        out["fitch_wgi_notches"] = out["wgi_comp_pct"] * FITCH_WGI_COEF
                    print(f"[INFO] Loaded WGI 2026 from sheet '{sheet}' (header={hdr}, year={int(target_yr)}, cols={len(out.columns)})")
                    return out.reset_index()
    # Fallback: 6-sheet per-dimension layout (va, pv, ge, rq, rl, cc)
    sheet_low = {s.lower().strip(): s for s in xl.sheet_names}
    if all(d in sheet_low for d in ("va", "pv", "ge", "rq", "rl", "cc")):
        dim_frames = []
        target_yr_used = None
        for d in ("va", "pv", "ge", "rq", "rl", "cc"):
            sh = sheet_low[d]
            for hdr in (0, 1, 2):
                try:
                    df = pd.read_excel(wgi_xlsx, sheet_name=sh, header=hdr)
                except Exception:
                    continue
                cl = {str(c).lower().strip(): c for c in df.columns}
                code_c = next((orig for low, orig in cl.items() if low in ("code", "iso3", "countrycode", "economy_code", "economy (code)") or "economy (code)" in low), None)
                yr_c = cl.get("year")
                est_c = next((orig for low, orig in cl.items() if low in ("estimate", "est", "governance_estimate", "score") or "governance estimate" in low), None)
                if code_c and yr_c and est_c:
                    df[yr_c] = pd.to_numeric(df[yr_c], errors="coerce")
                    tyr = 2025 if (df[yr_c] == 2025).any() else df[yr_c].max()
                    target_yr_used = int(tyr)
                    sub = df[df[yr_c] == tyr][[code_c, est_c]].copy()
                    sub["iso3"] = sub[code_c].astype(str).str.strip().str.upper()
                    sub[f"wgi_{d}"] = pd.to_numeric(sub[est_c], errors="coerce")
                    dim_frames.append(sub[["iso3", f"wgi_{d}"]].groupby("iso3", as_index=False).mean(numeric_only=True))
                    break
        if len(dim_frames) >= 4:
            out = dim_frames[0]
            for f_d in dim_frames[1:]:
                out = out.merge(f_d, on="iso3", how="outer")
            out = out.set_index("iso3")
            pct_cols = []
            for d in ("wgi_va", "wgi_pv", "wgi_ge", "wgi_rq", "wgi_rl", "wgi_cc"):
                if d in out.columns:
                    s = out[d].dropna()
                    if len(s) > 1:
                        out[f"{d}_pct"] = ((s.rank(method="average") - 1.0) / (len(s) - 1.0)) * 100.0
                        pct_cols.append(f"{d}_pct")
            if len(pct_cols) == 6:
                out["wgi_comp_pct"] = out[pct_cols].mean(axis=1)
                out["fitch_wgi_notches"] = out["wgi_comp_pct"] * FITCH_WGI_COEF
            print(f"[INFO] Loaded WGI 2026 from 6 dimension sheets (year={target_yr_used}, economies={len(out)})")
            return out.reset_index()
    print(f"[WARN] Could not auto-parse WGI workbook sheets={xl.sheet_names}")
    return pd.DataFrame()


def load_wjp_2026_latest(wjp_xlsx: Path) -> pd.DataFrame:
    """Robust loader for WJP Rule of Law Index 2026 workbook across sheet/header variants."""
    try:
        xl = pd.ExcelFile(wjp_xlsx)
        if "WGI2025" in xl.sheet_names:
            raw = pd.read_excel(wjp_xlsx, sheet_name="WGI2025", header=None)
            hdr_row = raw.iloc[1].astype(str).tolist()
            data = raw.iloc[6:].copy()
            iso_idx = next((i for i in range(min(4, data.shape[1])) if data.iloc[:, i].astype(str).str.strip().str.match(r"^[A-Z]{3}$").mean() > 0.5), None)
            if iso_idx is not None:
                out = pd.DataFrame({"iso3": data.iloc[:, iso_idx].astype(str).str.strip().str.upper()})
                pats = {
                    "wjp_f1_constraints": "factor 1",
                    "wjp_f2_corruption": "factor 2",
                    "wjp_f3_open_gov": "factor 3",
                    "wjp_f4_rights": "factor 4",
                    "wjp_f6_regulatory": "factor 6",
                    "wjp_f7_civil": "factor 7",
                    "wjp_f8_criminal": "factor 8",
                }
                for key, pat in pats.items():
                    ci = next((i for i, h in enumerate(hdr_row) if pat in h.lower() and not re.search(r"\d\.\d", h)), None)
                    if ci is not None:
                        out[key] = pd.to_numeric(data.iloc[:, ci], errors="coerce")
                out = out[out["iso3"].str.match(r"^[A-Z]{3}$", na=False)]
                fcols = [c for c in out.columns if c.startswith("wjp_")]
                if len(fcols) >= 3:
                    out["wjp_overall"] = out[fcols].mean(axis=1)
                    print(f"[INFO] Loaded WJP 2026 from sheet 'WGI2025' (n={out['iso3'].nunique()}, cols={len(fcols)+1})")
                    return out.groupby("iso3", as_index=False).mean(numeric_only=True)
        cand_sheets = sorted(xl.sheet_names, key=lambda s: (0 if ("2026" in s or "2025" in s) else (1 if "historical" in s.lower() or "score" in s.lower() or "data" in s.lower() else 2)))
        for sheet in cand_sheets:
            for hdr in (0, 1, 2, 3):
                try:
                    df = pd.read_excel(wjp_xlsx, sheet_name=sheet, header=hdr)
                except Exception:
                    continue
                cols = [str(c) for c in df.columns]
                iso_col = next((c for c in df.columns if any(k in str(c).lower() for k in ("code", "iso", "wbcode", "country_code"))), None)
                yr_col = next((c for c in df.columns if "year" in str(c).lower()), None)
                has_factor = any(any(k in c.lower() for k in ("factor 1", "overall", "wjp rule of law", "f1", "constraints on government")) for c in cols)
                if not (iso_col and has_factor):
                    continue
                sub = df.copy()
                if yr_col:
                    sub["year_num"] = pd.to_numeric(sub[yr_col].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
                    if sub["year_num"].notna().any():
                        sub = sub[sub["year_num"] == sub["year_num"].max()].copy()
                sub["iso3"] = sub[iso_col].astype(str).str.strip().str.upper()
                sub = sub[sub["iso3"].str.match(r"^[A-Z]{3}$", na=False)]
                out = pd.DataFrame({"iso3": sub["iso3"]})
                factor_pats = {
                    "wjp_overall": ["wjp rule of law index", "overall"],
                    "wjp_f1_constraints": ["factor 1", "constraints on government"],
                    "wjp_f2_corruption": ["factor 2", "absence of corruption"],
                    "wjp_f4_rights": ["factor 4", "fundamental rights"],
                    "wjp_f7_civil": ["factor 7", "civil justice"],
                    "wjp_f8_criminal": ["factor 8", "criminal justice"],
                }
                for key, pats in factor_pats.items():
                    col = next((c for c in sub.columns if any(p in str(c).lower() for p in pats) and not re.search(r"(^|\s)\d\.\d", str(c))), None)
                    if col:
                        out[key] = pd.to_numeric(sub[col], errors="coerce")
                if len(out.columns) >= 3 and len(out) >= 50:
                    print(f"[INFO] Loaded WJP 2026 from sheet '{sheet}' (header={hdr}, n={out['iso3'].nunique()}, cols={len(out.columns)-1})")
                    return out.groupby("iso3", as_index=False).mean(numeric_only=True)
        print(f"[WARN] Could not auto-parse WJP workbook sheets={xl.sheet_names}")
        return pd.DataFrame()
    except Exception as exc:
        print(f"[WARN] Could not parse WJP workbook ({wjp_xlsx.name}): {exc}")
        return pd.DataFrame()


def run_hc3_pop_ols(df: pd.DataFrame, y_col: str, with_region: bool = True) -> Optional[Dict[str, object]]:
    cols = [y_col, "log10_pop", "log10_gdppc"] + (["region_6c"] if with_region else [])
    sub = df[cols].dropna().copy()
    if len(sub) < 30:
        return None
    formula = f"{y_col} ~ log10_pop + log10_gdppc" + (" + C(region_6c)" if with_region else "")
    m = smf.ols(formula, data=sub).fit(cov_type="HC3")
    b = float(m.params["log10_pop"])
    se = float(m.bse["log10_pop"])
    pval = float(m.pvalues["log10_pop"])
    tstat = float(m.tvalues["log10_pop"])

    # Partial correlation r(y, log10_pop | controls)
    ctrl = "log10_gdppc" + (" + C(region_6c)" if with_region else "")
    ry = smf.ols(f"{y_col} ~ {ctrl}", data=sub).fit().resid
    rx = smf.ols(f"log10_pop ~ {ctrl}", data=sub).fit().resid
    partial_r = float(np.corrcoef(rx, ry)[0, 1])

    return {
        "n": int(len(sub)),
        "b_log10pop": round(b, 5),
        "se_hc3": round(se, 5),
        "t_hc3": round(tstat, 3),
        "p_hc3": round(pval, 6),
        "partial_r": round(partial_r, 4),
        "penalty_100x_pop": round(2.0 * b, 5),  # +2.0 in log10(Pop) = 100x population jump
    }


def run_test_2(found: Dict[str, object], out_dir: Path) -> Tuple[pd.DataFrame, Dict[str, object]]:
    print("\n" + "=" * 78)
    print("TEST 2: Population-Scale Penalty Cascade (V-Dem -> WGI 2026 -> WJP 2026 -> Fitch SRM)")
    print("=" * 78)

    v16 = found.get("vdem_v16_full")
    if not isinstance(v16, Path) or not v16.exists():
        print("[SKIP] V-Dem-CY-Full+Others-v16.csv not found.")
        return pd.DataFrame(), {"status": "skipped", "reason": "no_vdem_v16_full"}

    vcols_want = [
        "country_text_id", "country_name", "year", "e_wb_pop", "e_gdppc", "e_regionpol_6C",
        "v2x_polyarchy", "v2x_libdem", "v2elpeace", "v2elvotbuy",
    ]
    vheader = pd.read_csv(v16, nrows=0).columns.tolist()
    vuse = [c for c in vcols_want if c in vheader]
    vdf = pd.read_csv(v16, usecols=vuse, low_memory=False)
    vdf["iso3"] = vdf["country_text_id"].astype(str).str.strip().str.upper()

    # Use 2025 scores; fill e_wb_pop and e_gdppc from latest non-null year (2022–2025) so we don't drop polities
    latest_cov = (
        vdf[vdf["year"].between(2019, 2025)]
        .sort_values("year")
        .groupby("iso3", as_index=False)
        .agg({"e_wb_pop": "last", "e_gdppc": "last", "e_regionpol_6C": "last"})
    )
    v25 = vdf[vdf["year"] == 2025].drop(columns=[c for c in ["e_wb_pop", "e_gdppc", "e_regionpol_6C"] if c in vdf.columns])
    base = v25.merge(latest_cov, on="iso3", how="left")
    base["log10_pop"] = np.log10(pd.to_numeric(base["e_wb_pop"], errors="coerce").where(lambda s: s > 0))
    base["log10_gdppc"] = np.log10(pd.to_numeric(base["e_gdppc"], errors="coerce").where(lambda s: s > 0))
    base["region_6c"] = base["e_regionpol_6C"]

    merged = base.copy()

    # Merge WGI 2026
    wgi_xlsx = found.get("wgi_2026_xlsx")
    if isinstance(wgi_xlsx, Path) and wgi_xlsx.exists():
        wgi_df = load_wgi_2026_2025_cross_section(wgi_xlsx)
        if not wgi_df.empty:
            merged = merged.merge(wgi_df, on="iso3", how="left")
            print(f"[INFO] Merged WGI 2026 2025 cross-section ({len(wgi_df)} economies)")

    # Merge WGI No-NGO Global GE counterfactual (if present from WGI Phase 5 Check 4)
    no_ngo_csv = found.get("wgi_no_ngo_ge_csv")
    if isinstance(no_ngo_csv, Path) and no_ngo_csv.exists():
        ng = pd.read_csv(no_ngo_csv)
        iso_c = next((c for c in ng.columns if c.lower() in ("iso3", "code", "countrycode")), None)
        no_ngo_pct_c = next((c for c in ng.columns if "no_ngo" in c.lower() and "pct" in c.lower()), None)
        if iso_c and no_ngo_pct_c:
            ng["iso3"] = ng[iso_c].astype(str).str.strip().str.upper()
            ng["wgi_no_ngo_pct"] = pd.to_numeric(ng[no_ngo_pct_c], errors="coerce")
            ng["fitch_no_ngo_notches"] = ng["wgi_no_ngo_pct"] * FITCH_WGI_COEF
            merged = merged.merge(ng[["iso3", "wgi_no_ngo_pct", "fitch_no_ngo_notches"]].drop_duplicates("iso3"), on="iso3", how="left")
            print(f"[INFO] Merged WGI Global GE No-NGO counterfactual from {no_ngo_csv.name}")

    # Merge WJP 2026 if present
    wjp_xlsx = found.get("wjp_2026_xlsx")
    if isinstance(wjp_xlsx, Path) and wjp_xlsx.exists():
        wjp_df = load_wjp_2026_latest(wjp_xlsx)
        if not wjp_df.empty:
            merged = merged.merge(wjp_df, on="iso3", how="left")
            print(f"[INFO] Merged WJP 2026 latest scores ({len(wjp_df)} economies)")

    targets = [
        ("V-Dem v16", "v2elpeace", "Electoral Violence (Absolute Rubric)"),
        ("V-Dem v16", "v2elvotbuy", "Vote Buying [Natural Placebo]"),
        ("V-Dem v16", "v2x_polyarchy", "Electoral Democracy (EDI)"),
        ("V-Dem v16", "v2x_libdem", "Liberal Democracy (LDI)"),
        ("WGI 2026", "wgi_va", "Voice & Accountability (VA)"),
        ("WGI 2026", "wgi_pv", "Political Stability (PV)"),
        ("WGI 2026", "wgi_ge", "Government Effectiveness (GE)"),
        ("WGI 2026", "wgi_rq", "Regulatory Quality (RQ)"),
        ("WGI 2026", "wgi_rl", "Rule of Law (RL)"),
        ("WGI 2026", "wgi_cc", "Control of Corruption (CC)"),
        ("WGI 2026", "wgi_comp_pct", "WGI 6-Dim Composite Pct Rank"),
        ("Fitch SRM", "fitch_wgi_notches", "Fitch SRM Gov. Notches (Official WGI)"),
        ("Fitch SRM", "fitch_no_ngo_notches", "Fitch SRM Gov. Notches (Global No-NGO)"),
        ("WJP 2026", "wjp_overall", "WJP Overall Rule of Law"),
        ("WJP 2026", "wjp_f1_constraints", "WJP F1: Constraints on Gov."),
        ("WJP 2026", "wjp_f2_corruption", "WJP F2: Absence of Corruption"),
        ("WJP 2026", "wjp_f4_rights", "WJP F4: Fundamental Rights"),
        ("WJP 2026", "wjp_f7_civil", "WJP F7: Civil Justice"),
        ("WJP 2026", "wjp_f8_criminal", "WJP F8: Criminal Justice"),
    ]

    rows = []
    comp_df = merged[merged["v2x_polyarchy"] >= 0.35].copy()

    for family, col, label in targets:
        if col not in merged.columns:
            continue
        for sample_name, sdf in [("all_countries", merged), ("competitive_edi_ge_035", comp_df)]:
            for spec_name, with_reg in [("gdp_only", False), ("gdp_plus_region_fe", True)]:
                res = run_hc3_pop_ols(sdf, col, with_region=with_reg)
                if res:
                    rows.append({
                        "family": family,
                        "variable": col,
                        "label": label,
                        "sample": sample_name,
                        "controls": spec_name,
                        **res,
                    })

    res_df = pd.DataFrame(rows)
    out_csv = out_dir / "test2_population_penalty_cascade.csv"
    res_df.to_csv(out_csv, index=False)

    print("\n--- TEST 2 SUMMARY: HC3 Population-Scale Slope (+log10 GDP/cap + Region FE, All Countries) ---")
    sub = res_df[(res_df["sample"] == "all_countries") & (res_df["controls"] == "gdp_plus_region_fe")]
    print(f"{'Family':<10} {'Indicator':<38} {'n':>4} {'b(logPop)':>10} {'part r':>8} {'p(HC3)':>9} {'100x Pop':>10}")
    for _, r in sub.iterrows():
        sig = "***" if r["p_hc3"] < 0.001 else ("**" if r["p_hc3"] < 0.01 else ("*" if r["p_hc3"] < 0.05 else "n.s."))
        print(f"{r['family']:<10} {r['label']:<38} {int(r['n']):>4} {r['b_log10pop']:>+10.4f} {r['partial_r']:>+8.3f} {r['p_hc3']:>9.4f} {r['penalty_100x_pop']:>+9.4f} {sig}")

    print(f"[SAVED] {out_csv}")
    return res_df, {"status": "ok", "n_rows": len(res_df)}


# ---------------------------------------------------------------------------
# TEST 3: Upstream V-Dem Coder Fragility & Drift vs. Fitch Credit Noise & WGI Drift
# ---------------------------------------------------------------------------

def run_test_3(found: Dict[str, object], out_dir: Path) -> Tuple[pd.DataFrame, Dict[str, object]]:
    print("\n" + "=" * 78)
    print("TEST 3: V-Dem Coder Fragility & Drift vs. Fitch Sovereign Credit Noise & WGI Vintage Shift")
    print("=" * 78)

    fitch_csv = found.get("wgi_fitch_noise_csv")
    if not isinstance(fitch_csv, Path) or not fitch_csv.exists():
        print("[SKIP] robustness_check3_fitch_srm_empirical_noise.csv not found.")
        return pd.DataFrame(), {"status": "skipped", "reason": "no_fitch_noise_csv"}

    fdf = pd.read_csv(fitch_csv)
    f_iso = next((c for c in fdf.columns if c.lower() in ("iso3", "code", "countrycode")), None)
    if not f_iso:
        print(f"[SKIP] No ISO3 column found in {fitch_csv.name}: {fdf.columns.tolist()}")
        return pd.DataFrame(), {"status": "skipped", "reason": "no_iso_in_fitch_csv"}

    fdf["iso3"] = fdf[f_iso].astype(str).str.strip().str.upper()

    # Identify Fitch noise columns flexibly
    def find_col(df: pd.DataFrame, include_all: List[str], exclude_any: List[str] = []) -> Optional[str]:
        for c in df.columns:
            low = c.lower()
            if all(k in low for k in include_all) and not any(e in low for e in exclude_any):
                return c
        return None

    col_pub = find_col(fdf, ["pub", "width"]) or find_col(fdf, ["indep", "width"]) or find_col(fdf, ["ci90", "pub"])
    col_same = find_col(fdf, ["same", "prov"]) or find_col(fdf, ["same_provider"])
    col_fpos = find_col(fdf, ["full", "pos"]) or find_col(fdf, ["full_positive"])

    # Merge V-Dem v16 controls & nominal nr + HPD width
    v16 = found.get("vdem_v16_full")
    panel = fdf.copy()
    if isinstance(v16, Path) and v16.exists():
        vh = pd.read_csv(v16, nrows=0).columns.tolist()
        want = [
            "country_text_id", "year", "e_wb_pop", "e_gdppc", "e_regionpol_6C",
            "v2x_polyarchy", "v2x_polyarchy_sd", "v2juhcind_nr", "v2mecenefm_nr",
        ]
        vdf = pd.read_csv(v16, usecols=[c for c in want if c in vh], low_memory=False)
        vdf["iso3"] = vdf["country_text_id"].astype(str).str.strip().str.upper()
        cov = (
            vdf[vdf["year"].between(2019, 2025)]
            .sort_values("year")
            .groupby("iso3", as_index=False)
            .agg({"e_wb_pop": "last", "e_gdppc": "last", "e_regionpol_6C": "last"})
        )
        v25 = vdf[vdf["year"] == 2025].drop(columns=[c for c in ["e_wb_pop", "e_gdppc", "e_regionpol_6C"] if c in vdf.columns])
        v25 = v25.merge(cov, on="iso3", how="left")
        v25["log10_pop"] = np.log10(pd.to_numeric(v25["e_wb_pop"], errors="coerce").where(lambda s: s > 0))
        v25["log10_gdppc"] = np.log10(pd.to_numeric(v25["e_gdppc"], errors="coerce").where(lambda s: s > 0))
        panel = panel.merge(v25.drop_duplicates("iso3"), on="iso3", how="inner")
        print(f"[INFO] Matched {len(panel)} polities between Fitch SRM noise & V-Dem v16")

    # Merge WGI vintage CSV + ALL country-level CSVs inside outputs/wp3/ (150-220 rows with ISO3)
    merge_list: List[Tuple[Path, str]] = []
    wp3_dr = found.get("wp3_drift")
    if isinstance(wp3_dr, Path) and wp3_dr.exists():
        for csv_p in sorted(wp3_dr.parent.glob("*.csv")):
            if is_real_file(csv_p) and "region" not in csv_p.name.lower():
                merge_list.append((csv_p, f"wp3_{csv_p.stem[:18]}"))
    wgi_vc = found.get("wgi_vintage_csv")
    if isinstance(wgi_vc, Path) and wgi_vc.exists():
        merge_list.append((wgi_vc, "wgi_vint"))

    for p_csv, prefix in merge_list:
        try:
            d = pd.read_csv(p_csv)
        except Exception:
            continue
        ic = next((c for c in d.columns if c.lower() in ("iso3", "country_text_id", "code", "countrycode", "country_code", "economy", "economy_code", "wbcode")), None)
        if ic and 100 <= d[ic].nunique() <= 230:
            d["iso3"] = d[ic].astype(str).str.strip().str.upper()
            num_cols = [c for c in d.columns if c != ic and c != "iso3" and pd.api.types.is_numeric_dtype(d[c])]
            if not num_cols:
                continue
            rename_map = {c: f"{prefix}__{c}" for c in num_cols}
            d_sub = d[["iso3"] + num_cols].rename(columns=rename_map).groupby("iso3", as_index=False).mean(numeric_only=True)
            panel = panel.merge(d_sub, on="iso3", how="left")
            print(f"[INFO] Merged {p_csv.name} ({len(num_cols)} numeric cols, {len(d_sub)} polities)")

    # Compute direct V-Dem v16 - v10 drift on 2000-2019 if both CSVs are present (guaranteed even without WP3 CSV)
    vintages: Dict[str, Path] = found["vdem_vintages"]  # type: ignore
    if "v10" in vintages and "v16" in vintages:
        v10 = pd.read_csv(vintages["v10"], usecols=["country_text_id", "year", "v2x_polyarchy"], low_memory=False)
        v16_d = pd.read_csv(vintages["v16"], usecols=["country_text_id", "year", "v2x_polyarchy"], low_memory=False)
        for d in (v10, v16_d):
            d["iso3"] = d["country_text_id"].astype(str).str.strip().str.upper()
        m = v16_d.merge(v10, on=["iso3", "year"], suffixes=("_16", "_10"))
        m = m[m["year"].between(2000, 2019)]
        m["vdem_drift_v16_v10"] = m["v2x_polyarchy_16"] - m["v2x_polyarchy_10"]
        drift_by_c = m.groupby("iso3", as_index=False)["vdem_drift_v16_v10"].mean()
        panel = panel.merge(drift_by_c, on="iso3", how="left")
        print(f"[INFO] Computed direct V-Dem v16 - v10 mean drift (2000–2019) for {len(drift_by_c)} polities")

    # Save full merged cross-study country dataset (ready for Test 6 / Fig 4 too!)
    merged_out = out_dir / "meta_merged_country_dataset.csv"
    panel.to_csv(merged_out, index=False)

    # Run correlation & HC3 regression battery
    y_candidates = [c for c in [col_pub, col_same, col_fpos] if c and c in panel.columns]
    # Also detect WGI 2023 vintage shift column if merged
    wgi_vint_col = next((c for c in panel.columns if c.startswith("wgi_vint__") and any(k in c.lower() for k in ("shift", "delta", "notch", "diff", "rev", "vintage"))), None)

    x_candidates = [
        c for c in panel.columns
        if c in ("v2x_polyarchy_sd", "v2juhcind_nr", "v2mecenefm_nr", "vdem_drift_v16_v10", "log10_pop", "log10_gdppc")
        or (c.startswith("wp3_") and any(k in c.lower() for k in ("neff", "xreg", "cross", "bridge", "flip", "drift", "delta", "sd", "ratio")))
    ]

    test_rows = []
    pairs = [(y, x) for y in y_candidates for x in x_candidates]
    if wgi_vint_col and "vdem_drift_v16_v10" in panel.columns:
        pairs.append((wgi_vint_col, "vdem_drift_v16_v10"))

    for y_col, x_col in pairs:
        base_cols = [y_col, x_col, "log10_gdppc", "log10_pop"]
        if "e_regionpol_6C" in panel.columns:
            base_cols.append("e_regionpol_6C")
        sub_cols = list(dict.fromkeys(base_cols))
        sub = panel[sub_cols].dropna()
        if len(sub) < 25:
            continue
        r_p, p_p = stats.pearsonr(sub[x_col], sub[y_col])
        r_s, p_s = stats.spearmanr(sub[x_col], sub[y_col])
        ctrls = [c for c in ["log10_gdppc", "log10_pop"] if c != x_col]
        formula = f"Q('{y_col}') ~ Q('{x_col}')" + (" + " + " + ".join(ctrls) if ctrls else "")
        m = smf.ols(formula, data=sub).fit(cov_type="HC3")
        xk = f"Q('{x_col}')"
        p_regfe = np.nan
        if "e_regionpol_6C" in sub.columns and sub["e_regionpol_6C"].nunique() > 1:
            m_re = smf.ols(formula + " + C(e_regionpol_6C)", data=sub).fit(cov_type="HC3")
            p_regfe = float(m_re.pvalues[xk])
        test_rows.append({
            "outcome_y": y_col,
            "predictor_x": x_col,
            "n": int(len(sub)),
            "pearson_r": round(float(r_p), 4),
            "pearson_p": round(float(p_p), 6),
            "spearman_rho": round(float(r_s), 4),
            "spearman_p": round(float(p_s), 6),
            "ols_b_ctrl": round(float(m.params[xk]), 5),
            "ols_p_hc3_ctrl": round(float(m.pvalues[xk]), 6),
            "ols_p_hc3_regfe": round(p_regfe, 6) if pd.notna(p_regfe) else np.nan,
        })

    res_df = pd.DataFrame(test_rows)
    if not res_df.empty:
        from statsmodels.stats.multitest import multipletests
        res_df["spearman_q_fdr"] = np.round(multipletests(res_df["spearman_p"], method="fdr_bh")[1], 6)
        res_df["ols_q_fdr"] = np.round(multipletests(res_df["ols_p_hc3_ctrl"], method="fdr_bh")[1], 6)
    out_csv = out_dir / "test3_coder_to_credit_noise.csv"
    res_df.to_csv(out_csv, index=False)

    print("\n--- TEST 3 SUMMARY: Upstream V-Dem Signals vs. Downstream Fitch Noise & WGI Vintage ---")
    if not res_df.empty:
        print(f"{'Outcome (Y)':<30} {'Predictor (X)':<28} {'n':>4} {'Spearman':>9} {'p(Sp)':>9} {'OLS p(HC3)':>11}")
        for _, r in res_df.sort_values("spearman_p").head(20).iterrows():
            print(f"{r['outcome_y'][:29]:<30} {r['predictor_x'][:27]:<28} {int(r['n']):>4} {r['spearman_rho']:>+9.4f} {r['spearman_p']:>9.4f} {r['ols_p_hc3_ctrl']:>11.4f}")
    else:
        print("[WARN] No overlapping numeric pairs found; inspect --discover-only paths.")
    print(f"[SAVED] {out_csv}")
    print(f"[SAVED] {merged_out}")
    return res_df, {"status": "ok", "n_pairs": len(res_df), "matched_polities": int(len(panel))}


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Cross-Study Forensic Audit Suite (Tests 1–3)")
    ap.add_argument("--workspace", type=str, default="/Volumes/4tbSuperDrive/v-dem-workspace", help="Root workspace directory containing all 3 audit repos")
    ap.add_argument("--extra-dir", type=str, action="append", default=[], help="Additional archive directories to scan (e.g. ~/Downloads)")
    ap.add_argument("--out-dir", type=str, default="outputs_meta_tests_1_3", help="Output directory for CSV/JSON results")
    ap.add_argument("--grier-donors-file", type=str, default=None, help="Explicit path to Grier governance_panel.csv if outside workspace")
    ap.add_argument("--discover-only", action="store_true", help="Print discovered files across all 3 repos and exit")
    args = ap.parse_args()

    roots = [Path(args.workspace).expanduser()] + [Path(d).expanduser() for d in args.extra_dir]
    found = discover_files(roots)
    if args.grier_donors_file:
        found["grier_gov_panel"] = Path(args.grier_donors_file).expanduser()

    print("=" * 78)
    print("LOCAL ARCHIVE AUTO-DISCOVERY")
    print("=" * 78)
    for k, v in found.items():
        if isinstance(v, dict):
            print(f"  {k:<22}: {len(v)} vintages -> {list(v.keys())}")
            for vk, vp in v.items():
                print(f"      {vk}: {vp}")
        else:
            print(f"  {k:<22}: {v}")

    if args.discover_only:
        return

    out_dir = Path(args.out_dir).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    _, s1 = run_test_1(found, out_dir)
    _, s2 = run_test_2(found, out_dir)
    _, s3 = run_test_3(found, out_dir)

    summary_path = out_dir / "meta_tests_1_3_summary.json"
    summary_path.write_text(json.dumps({"test1": s1, "test2": s2, "test3": s3}, indent=2), encoding="utf-8")
    print("\n" + "=" * 78)
    print(f"[DONE] Master JSON summary written to: {summary_path}")
    print("=" * 78)


if __name__ == "__main__":
    main()
