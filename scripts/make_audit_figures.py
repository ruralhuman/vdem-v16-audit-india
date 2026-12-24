import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", required=True)
    args = ap.parse_args()
    repo = Path(args.repo_dir)
    fig_dir = repo / "images"
    fig_dir.mkdir(parents=True, exist_ok=True)

    drift_path = repo / "docs/cross_version_outputs/india_retroactive_drift.csv"
    decomp_path = repo / "docs/cross_version_outputs/india_component_decomp.csv"
    spread_path = repo / "outputs/india_coder_level_indicator_spread.csv"

    # Figure 1: Country-Year retroactive drift
    if drift_path.exists():
        df = pd.read_csv(drift_path)
        num_cols = [c for c in df.columns if c not in ("year", "version", "transition", "file", "family")]
        ycol = "year" if "year" in df.columns else None
        vcol = next((c for c in ("delta_vs_prev", "delta", "polyarchy_delta", "drift") if c in df.columns), None)
        if ycol and vcol:
            fig, ax = plt.subplots(figsize=(9, 4.5), dpi=180)
            df.groupby(ycol)[vcol].mean().plot(ax=ax, marker="o", linewidth=1.6)
            ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
            ax.set_title("V-Dem India Country-Year Retroactive Drift (Mean by Year)")
            ax.set_xlabel("Year")
            ax.set_ylabel(vcol)
            fig.tight_layout()
            fig.savefig(fig_dir / "fig1_india_country_year_drift.png")
            plt.close(fig)

    # Figure 2: Component decomposition
    if decomp_path.exists():
        dc = pd.read_csv(decomp_path)
        if {"component", "delta"}.issubset(dc.columns):
            agg = dc.groupby("component")["delta"].mean().sort_values()
            fig, ax = plt.subplots(figsize=(8, 4.5), dpi=180)
            agg.plot(kind="barh", ax=ax)
            ax.axvline(0, color="gray", linestyle="--", linewidth=0.9)
            ax.set_title("Mean Sub-Component Delta Across Transition Checks")
            ax.set_xlabel("Mean Delta")
            fig.tight_layout()
            fig.savefig(fig_dir / "fig2_india_component_decomp.png")
            plt.close(fig)

    # Figure 3: Coder-level dispersion (if populated)
    if spread_path.exists() and spread_path.stat().st_size > 10:
        sp = pd.read_csv(spread_path)
        if {"year", "std"}.issubset(sp.columns):
            fig, ax = plt.subplots(figsize=(9, 4.5), dpi=180)
            for ind, grp in sp.groupby("indicator"):
                grp.groupby("year")["std"].mean().plot(ax=ax, label=ind, linewidth=1.3)
            ax.set_title("Coder-Level Inter-Coder Std (India, Focus Indicators)")
            ax.set_xlabel("Year")
            ax.set_ylabel("Mean Std Dev")
            ax.legend(ncol=2, fontsize=8)
            fig.tight_layout()
            fig.savefig(fig_dir / "fig3_india_coder_spread.png")
            plt.close(fig)

    print(f"Saved figures to {fig_dir}")

if __name__ == "__main__":
    main()
