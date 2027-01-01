#!/usr/bin/env python3
"""
White Paper II — Polished 300-DPI Longitudinal Figure Generator
Writes directly to canonical filenames:
  - images/wp2/wp2_fig1_india_country_year_drift.png
  - images/wp2/wp2_fig2_india_component_decomp.png
  - images/wp2/wp2_fig3_india_coder_spread.png
Matches the Navy (#1B365D) / Crimson (#9E2A2B) / Teal (#0F766E) / Amber (#D97706) house style.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

NAVY = "#1B365D"
CRIMSON = "#9E2A2B"
TEAL = "#0F766E"
AMBER = "#D97706"
SLATE = "#475569"
GRID_C = "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.4,
    "axes.titlesize": 10.8,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.2,
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.85,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    repo = Path(args.repo_dir).expanduser().resolve()
    fig_dir = repo / "images"
    fig_dir.mkdir(parents=True, exist_ok=True)

    drift_path = repo / "outputs/wp2_longitudinal/india_retroactive_drift.csv"
    decomp_path = repo / "outputs/wp2_longitudinal/india_component_decomp.csv"
    spread_path = repo / "outputs/wp2_longitudinal/india_coder_level_indicator_spread.csv"

    # Remove legacy duplicate non-prefixed filenames if present
    for stale in ("fig1_india_country_year_drift.png", "fig2_india_component_decomp.png", "fig3_india_coder_spread.png"):
        sp_old = fig_dir / stale
        if sp_old.exists():
            sp_old.unlink()

    # WP2 Figure 1: Country-Year retroactive drift (2000-2024)
    if drift_path.exists():
        df = pd.read_csv(drift_path)
        df = df[df["year"] <= 2024].sort_values("year")
        fig, ax = plt.subplots(figsize=(9.4, 4.7), dpi=300)
        ax.axhline(0, color="#1E293B", linestyle=":", linewidth=1.0)
        ax.plot(df["year"], df["v16_minus_earliest"], color=CRIMSON, marker="o", linewidth=2.2, markersize=5.0,
                label="v16 \u2212 earliest available release (25/25 years negative)")
        if "v16_minus_v10" in df.columns:
            sub10 = df.dropna(subset=["v16_minus_v10"])
            ax.plot(sub10["year"], sub10["v16_minus_v10"], color=NAVY, linestyle="--", marker="s",
                    linewidth=1.9, markersize=4.4, label="v16 \u2212 fixed v10 control (2000\u20132019; 19/20 negative)")
        ax.fill_between(df["year"], df["v16_minus_earliest"], 0, color=CRIMSON, alpha=0.07)
        trough = df.loc[df["v16_minus_earliest"].idxmin()]
        ax.annotate(
            f"Deepest trough ({int(trough['year'])}): {trough['v16_minus_earliest']:+.4f} vs. v7.0",
            xy=(trough["year"], trough["v16_minus_earliest"]),
            xytext=(2017.2, trough["v16_minus_earliest"] + 0.008),
            fontsize=8.2, fontweight="bold", color=CRIMSON,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=CRIMSON, alpha=0.95),
            arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.15),
        )
        ax.set_title("V-Dem India Country-Year Retroactive Drift (v5\u2013v16, Fixed Calendar Years 2000\u20132024)", color=NAVY, pad=10)
        ax.set_xlabel("Fixed Historical Calendar Year")
        ax.set_ylabel("Electoral Democracy Revision Delta (v2x_polyarchy)")
        ax.set_ylim(-0.136, 0.014)
        ax.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
        ax.set_axisbelow(True)
        ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.95)
        fig.tight_layout()
        out1 = fig_dir / "wp2_fig1_india_country_year_drift.png"
        fig.savefig(out1, dpi=300)
        plt.close(fig)
        print(f"Saved {out1.name}")

    # WP2 Figure 2: Component decomposition
    if decomp_path.exists():
        dc = pd.read_csv(decomp_path)
        if {"component", "delta"}.issubset(dc.columns):
            agg = dc.groupby("component")["delta"].mean().sort_values()
            label_map = {
                "v2x_freexp_altinf": "Freedom of Expression & Alt. Info (v2x_freexp_altinf)",
                "v2xel_frefair": "Clean Elections Index (v2xel_frefair)",
                "v2x_polyarchy": "Headline Electoral Democracy (v2x_polyarchy)",
                "v2x_frassoc_thick": "Freedom of Association (v2x_frassoc_thick)",
                "v2x_elecoff": "Elected Officials Anchor (v2x_elecoff)",
                "v2x_suffr": "Universal Suffrage Anchor (v2x_suffr)",
            }
            y_pos = np.arange(len(agg))
            cols = [CRIMSON if c == "v2x_polyarchy" else (SLATE if abs(v) < 1e-6 else NAVY)
                    for c, v in zip(agg.index, agg.values)]
            fig, ax = plt.subplots(figsize=(9.4, 4.6), dpi=300)
            ax.barh(y_pos, agg.values, height=0.58, color=cols)
            ax.axvline(0, color="#1E293B", linewidth=1.0)
            for i, (c, v) in enumerate(zip(agg.index, agg.values)):
                if abs(v) < 1e-6:
                    ax.text(-0.0008, i, "0.0000 (Frozen factual anchor)", va="center", ha="right",
                            fontsize=8.2, color=TEAL, fontweight="bold")
                else:
                    ax.text(v - 0.0008, i, f"{v:+.4f}", va="center", ha="right",
                            fontsize=8.3, fontweight="bold",
                            color=CRIMSON if c == "v2x_polyarchy" else NAVY)
            ax.set_yticks(y_pos)
            ax.set_yticklabels([label_map.get(c, c) for c in agg.index], fontsize=8.4)
            ax.set_xlim(-0.054, 0.003)
            ax.set_title("Mean Sub-Component Revision Across India Transitions (v11.1\u2013v16)", color=NAVY, pad=10, fontsize=10.0)
            ax.set_xlabel("Mean Revision Delta Across Transition Checks")
            ax.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_C)
            ax.set_axisbelow(True)
            fig.tight_layout()
            out2 = fig_dir / "wp2_fig2_india_component_decomp.png"
            fig.savefig(out2, dpi=300, bbox_inches="tight")
            plt.close(fig)
            print(f"Saved {out2.name}")

    # WP2 Figure 3: Deduplicated v16 coder-level dispersion (1900-2025)
    if spread_path.exists() and spread_path.stat().st_size > 10:
        sp = pd.read_csv(spread_path)
        if {"year", "std"}.issubset(sp.columns):
            if "version" in sp.columns:
                sp = sp[sp["version"].astype(str) != "11.1"].copy()
                if (sp["version"].astype(str) == "16").any():
                    sp_plot = sp[sp["version"].astype(str) == "16"]
                    title_sfx = "v16 Deduplicated, 1900\u20132025"
                else:
                    sp_plot = sp
                    title_sfx = "v9\u2013v16 ex-v11.1"
            else:
                sp_plot = sp
                title_sfx = "Focus Indicators"

            pal = {
                "v2csprtcpt": (NAVY, "Civil Society Partic. (v2csprtcpt)"),
                "v2juhcind": (AMBER, "High Court Indep. (v2juhcind)"),
                "v2mecenefm": (TEAL, "Media Censorship (v2mecenefm)"),
                "v2psoppaut": (CRIMSON, "Opposition Autonomy (v2psoppaut)"),
            }
            fig, ax = plt.subplots(figsize=(9.6, 4.7), dpi=300)
            for ind, grp in sp_plot.groupby("indicator"):
                col, lbl = pal.get(ind, (SLATE, ind))
                s = grp.groupby("year")["std"].mean().sort_index()
                ax.plot(s.index, s.values, color=col, label=lbl, linewidth=1.65)
            ax.set_title(f"India Inter-Coder Standard Deviation Over Time ({title_sfx})", color=NAVY, pad=10)
            ax.set_xlabel("Calendar Year")
            ax.set_ylabel("Inter-Coder Std. Dev. (Raw 0\u20134 Scale)")
            ax.set_ylim(-0.06, 1.98)
            ax.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
            ax.set_axisbelow(True)
            ax.legend(loc="upper left", ncol=2, frameon=True, facecolor="white", framealpha=0.95, fontsize=8.0)
            fig.tight_layout()
            out3 = fig_dir / "wp2_fig3_india_coder_spread.png"
            fig.savefig(out3, dpi=300)
            plt.close(fig)
            print(f"Saved {out3.name}")

    print(f"Saved polished 300-DPI WP2 figures to {fig_dir}")


if __name__ == "__main__":
    main()
