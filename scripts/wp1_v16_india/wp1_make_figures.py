#!/usr/bin/env python3
"""
White Paper I — Reproducible Publication Figure Generator (WP1 Figs 1 & 2 files)
Regenerates:
  - images/wp1/wp1_fig1_india_vdem_vs_wgi_coder_deficits.png  (WP1 Fig 6 in paper)
  - images/wp1/wp1_fig2_partial_residuals_pop_gdp.png         (WP1 Fig 5 in paper)

Reads directly from outputs/ and V-Dem-CY-Full+Others-v16.csv with zero hardcoded points.
Fixes applied in v1.3.4:
  * Tags Panel A WGI series explicitly as Legacy pre-2026 WGI vintage (embedded in v16 CSV)
  * Adds * (2025 election subset, n=47) and dagger (unconverged in v16) footnotes in Fig 1B
  * Clears label overlaps on India and Switzerland/Sweden in Fig 2 Panel B
"""

from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "outputs"
IMG_DIR = REPO / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1B365D"
CRIMSON = "#9E2A2B"
ORANGE = "#D95F02"
FOREST = "#1B7837"
TEAL = "#0F766E"
AMBER = "#F4A63B"
SLATE = "#475569"
GRID_C = "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.3,
    "axes.titlesize": 10.3,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.1,
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.85,
    "xtick.labelsize": 8.4,
    "ytick.labelsize": 8.4,
    "legend.fontsize": 7.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def find_v16_cy(explicit: Path | None = None) -> Path:
    if explicit and explicit.exists():
        return explicit
    search_roots = [REPO / "vdem-archive" / "extracted", REPO.parent / "data" / "master", REPO]
    for root in search_roots:
        if not root.exists():
            continue
        for p in sorted(root.rglob("V-Dem-CY-Full+Others-v16.csv")):
            if not p.name.startswith("._") and "__MACOSX" not in p.parts:
                return p
    raise FileNotFoundError("Could not locate V-Dem-CY-Full+Others-v16.csv. Pass --v16-csv.")


def make_wp1_fig1() -> None:
    bench = pd.read_csv(OUT_DIR / "india_2010_2025_benchmarks.csv")
    lc = pd.read_csv(OUT_DIR / "vdem_2025_global_low_coder_audit.csv")

    b = bench[(bench["year"] >= 2010) & (bench["year"] <= 2024)].sort_values("year").copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.25), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.05]})

    # Panel A: Dual-axis India V-Dem vs. Legacy pre-2026 WGI (embedded in v16 CSV)
    l1 = ax1.plot(b["year"], b["v2x_rule"], color=CRIMSON, marker="o", linewidth=2.1, markersize=4.8,
                  label="V-Dem Rule of Law (v2x_rule, left)")
    l2 = ax1.plot(b["year"], b["v2x_polyarchy"], color=ORANGE, linestyle="--", marker="s", linewidth=2.1, markersize=4.6,
                  label="V-Dem Polyarchy (v2x_polyarchy, left)")
    ax1.set_ylabel("V-Dem Index Score (0\u20131)", color=CRIMSON, fontweight="bold")
    ax1.set_ylim(0.30, 0.75)
    ax1.set_xlim(2009.5, 2024.5)
    ax1.set_xticks(range(2010, 2025, 2))
    ax1.set_xlabel("Year")
    ax1.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
    ax1.set_axisbelow(True)

    ax1r = ax1.twinx()
    l3 = ax1r.plot(b["year"], b["e_wbgi_rle"], color=NAVY, marker="^", linewidth=1.9, markersize=5.0,
                   label="Legacy WGI Rule of Law (e_wbgi_rle, right)")
    l4 = ax1r.plot(b["year"], b["e_wbgi_gee"], color=FOREST, marker="D", linewidth=1.9, markersize=4.6,
                   label="Legacy WGI Gov. Eff. (e_wbgi_gee, right)")
    l5 = ax1r.plot(b["year"], b["e_wbgi_cce"], color=TEAL, linestyle=":", marker="v", linewidth=1.9, markersize=4.8,
                   label="Legacy WGI Corruption Ctrl (e_wbgi_cce, right)")
    ax1r.set_ylabel("Pre-2026 Legacy WGI Estimate (\u22122.5 to +2.5)", color=NAVY, fontweight="bold")
    ax1r.set_ylim(-0.60, 0.65)
    ax1r.spines["right"].set_color("#94A3B8")

    ax1.set_title("A. India (2010\u20132024): V-Dem Drop vs. Legacy Pre-2026 WGI", color=NAVY, pad=10)
    lines = l1 + l2 + l3 + l4 + l5
    labels = [ln.get_label() for ln in lines]
    ax1.legend(lines, labels, loc="upper center", bbox_to_anchor=(0.48, -0.15), ncol=2,
               frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.5)

    # Panel B: Global 2025 Core Indicators Coder-Count Deficits
    order = [
        ("v2juhcind", "High Court Indep. (n=179)"),
        ("v2elpeace", "Electoral Violence (n=47)*"),
        ("v2cltrnslw", "Transparent Laws\u2020 (n=179)"),
        ("v2elvotbuy", "Vote Buying (n=47)*"),
        ("v2elfrfair", "Election Free & Fair (n=47)*"),
        ("v2clrspct", "Impartial Admin. (n=179)"),
        ("v2mecenefm", "Media Censorship (n=179)"),
        ("v2psoppaut", "Opposition Autonomy (n=172)"),
        ("v2elembaut", "EMB Autonomy (n=179)"),
        ("v2csreprss", "CSO Repression (n=179)"),
        ("v2psbars", "Barriers to Parties (n=179)"),
    ]
    lc_idx = lc.set_index("indicator")
    y_lbls, pct_lt5, pct_le3 = [], [], []
    for ind, lbl in order:
        if ind in lc_idx.index:
            r = lc_idx.loc[ind]
            y_lbls.append(lbl)
            pct_lt5.append(float(r["pct_lt_5"]))
            pct_le3.append(float(r["pct_le_3"]))

    y = np.arange(len(y_lbls))
    ax2.barh(y, pct_lt5, height=0.62, color=AMBER, edgecolor="#B45309", linewidth=0.5,
             label="Below V-Dem 5-coder assumption (nr < 5)")
    ax2.barh(y, pct_le3, height=0.62, color=CRIMSON, edgecolor="#7F1D1D", linewidth=0.5,
             label="Violates 'do not use' threshold (nr \u2264 3)")

    for i, (lt5, le3) in enumerate(zip(pct_lt5, pct_le3)):
        ax2.text(lt5 + 1.0, i, f"{lt5:.1f}% ({le3:.1f}% \u22643)", va="center", ha="left", fontsize=7.8, color="#1E293B")

    ax2.set_yticks(y)
    ax2.set_yticklabels(y_lbls, fontsize=8.1)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 68)
    ax2.set_xlabel("Share of Coded Countries in 2025 (%)")
    ax2.set_title("B. Global 2025 Core Indicators: Coder-Count Deficits", color=NAVY, pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_C)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.15), ncol=1,
               frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.8)

    fig.text(
        0.01, 0.008,
        "Note: Panel A plots pre-merged legacy WGI columns inside V-Dem v16 CSV (prior to WGI 2026's retroactive 2023 RL \u22120.255 revision).  "
        "Panel B: * = 2025 election subset (n=47); \u2020 = unconverged in v16.",
        fontsize=7.3, color=SLATE, style="italic",
    )

    fig.tight_layout(rect=[0, 0.04, 1, 0.99], w_pad=2.4)
    out = IMG_DIR / "wp1_fig1_india_vdem_vs_wgi_coder_deficits.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out}")


def make_wp1_fig2(v16_csv: Path) -> None:
    cols = ["country_name", "country_text_id", "year", "e_wb_pop", "e_gdppc", "v2elpeace", "v2x_polyarchy"]
    hdr = pd.read_csv(v16_csv, nrows=0, low_memory=False).columns.tolist()
    df = pd.read_csv(v16_csv, usecols=[c for c in cols if c in hdr], low_memory=False)

    latest_cov = (
        df[df["year"].between(2019, 2025)]
        .sort_values("year")
        .groupby("country_name", as_index=False)
        .agg({"e_wb_pop": "last", "e_gdppc": "last"})
    )
    d25 = df[df["year"] == 2025].drop(columns=["e_wb_pop", "e_gdppc"]).merge(latest_cov, on="country_name", how="left")
    d25["log10_pop"] = np.log10(pd.to_numeric(d25["e_wb_pop"], errors="coerce").where(lambda s: s > 0))
    d25["log10_gdppc"] = np.log10(pd.to_numeric(d25["e_gdppc"], errors="coerce").where(lambda s: s > 0))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.15), dpi=300)

    panel_specs = [
        (
            ax1, "v2elpeace", "#7CA5C8",
            "A. Electoral Violence (v2elpeace) vs. Population\n(Controlling for log\u2081\u2080 GDP/capita, n={n})",
            "Residualized v2elpeace | log\u2081\u2080(GDP/cap)",
            {
                "India": (-0.06, -0.22, "right", False),
                "Mexico": (-0.08, 0.0, "right", False),
                "United States of America": (0.08, 0.0, "left", False),
                "Brazil": (0.08, -0.05, "left", False),
                "Nigeria": (-0.08, -0.08, "right", False),
                "Indonesia": (0.08, 0.05, "left", False),
                "Japan": (0.08, 0.0, "left", False),
                "Denmark": (0.08, 0.22, "left", True),
                "Switzerland": (0.14, 0.14, "left", True),
                "Sweden": (-0.10, -0.22, "right", True),
            },
        ),
        (
            ax2, "v2x_polyarchy", "#7FB8A0",
            "B. Electoral Democracy (v2x_polyarchy) vs. Population\n(Controlling for log\u2081\u2080 GDP/capita, n={n})",
            "Residualized v2x_polyarchy | log\u2081\u2080(GDP/cap)",
            {
                "India": (-0.06, 0.065, "right", False),
                "China": (-0.08, 0.02, "right", False),
                "Brazil": (0.08, 0.02, "left", False),
                "Japan": (0.08, 0.0, "left", False),
                "Nigeria": (0.08, 0.0, "left", False),
                "United States of America": (0.08, 0.01, "left", False),
                "Indonesia": (0.08, -0.04, "left", False),
                "Mexico": (-0.08, -0.055, "right", False),
                "Denmark": (-0.16, 0.04, "right", True),
                "Switzerland": (0.24, 0.045, "left", True),
                "Sweden": (-0.18, -0.065, "right", True),
            },
        ),
    ]

    for ax, ycol, dot_col, title_tmpl, ylab, label_cfg in panel_specs:
        sub = d25[["country_name", ycol, "log10_pop", "log10_gdppc"]].dropna().copy()
        fit = smf.ols(f"{ycol} ~ log10_pop + log10_gdppc", data=sub).fit(cov_type="HC3")
        slope = float(fit.params["log10_pop"])
        pval = float(fit.pvalues["log10_pop"])

        sub["rx"] = smf.ols("log10_pop ~ log10_gdppc", data=sub).fit().resid
        sub["ry"] = smf.ols(f"{ycol} ~ log10_gdppc", data=sub).fit().resid
        pr = float(np.corrcoef(sub["rx"], sub["ry"])[0, 1])

        ax.axhline(0, color=SLATE, linestyle=":", linewidth=0.85, alpha=0.8)
        ax.axvline(0, color=SLATE, linestyle=":", linewidth=0.85, alpha=0.8)
        ax.scatter(sub["rx"], sub["ry"], s=22, color=dot_col, alpha=0.72, edgecolors="none", zorder=2)

        xs = np.linspace(sub["rx"].min(), sub["rx"].max(), 100)
        p_txt = "p < 0.0001" if pval < 0.0001 else f"p = {pval:.4f}"
        ax.plot(xs, slope * xs, color=CRIMSON, linewidth=2.2, zorder=3,
                label=f"OLS slope = {slope:+.3f} (HC3 {p_txt}, partial r = {pr:+.3f})")

        for cname, (dx, dy, ha, use_arrow) in label_cfg.items():
            row = sub[sub["country_name"] == cname]
            if row.empty:
                continue
            x0, y0 = float(row["rx"].iloc[0]), float(row["ry"].iloc[0])
            is_ind = cname == "India"
            disp = "USA" if cname == "United States of America" else cname
            ax.scatter([x0], [y0], s=85 if is_ind else 44,
                       color=CRIMSON if is_ind else "#D97706",
                       edgecolor="#1E293B", linewidth=0.9, zorder=5)
            if use_arrow:
                ax.annotate(
                    disp, xy=(x0, y0), xytext=(x0 + dx, y0 + dy),
                    ha=ha, va="center", fontsize=8.0,
                    fontweight="bold" if is_ind else "normal",
                    color=CRIMSON if is_ind else "#1E293B",
                    arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.75),
                    zorder=6,
                )
            else:
                ax.text(
                    x0 + dx, y0 + dy, disp,
                    ha=ha, va="center", fontsize=8.2 if is_ind else 8.0,
                    fontweight="bold" if is_ind else "normal",
                    color=CRIMSON if is_ind else "#1E293B",
                    zorder=6,
                )

        ax.set_title(title_tmpl.format(n=len(sub)), color=NAVY, pad=9)
        ax.set_xlabel("Residualized log\u2081\u2080(Population) | log\u2081\u2080(GDP/cap)")
        ax.set_ylabel(ylab)
        ax.grid(True, linestyle="--", alpha=0.35, color=GRID_C)
        ax.set_axisbelow(True)
        ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.95, fontsize=7.9)

    fig.tight_layout(w_pad=2.0)
    out = IMG_DIR / "wp1_fig2_partial_residuals_pop_gdp.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Regenerate WP1 Figs 1 & 2 from repo CSVs.")
    ap.add_argument("--v16-csv", type=Path, default=None, help="Optional explicit path to V-Dem-CY-Full+Others-v16.csv")
    args = ap.parse_args()
    v16 = find_v16_cy(args.v16_csv)
    print(f"Using v16 archive: {v16}")
    make_wp1_fig1()
    make_wp1_fig2(v16)


if __name__ == "__main__":
    main()
