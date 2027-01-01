#!/usr/bin/env python3
"""
Step 5 (Hardened): Generates 5 non-clipped 300-DPI mutursprache-styled figures
(including Figure 5 from test3_coder_to_credit_noise.csv) and portable LaTeX tables/manuscript.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_DIR = REPO_ROOT / "outputs" / "dr_audit"
ASSET_DIR = AUDIT_DIR / "paper_assets"
FIG_DIR = ASSET_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1b365d"
CRIMSON = "#9e1b32"
TEAL = "#1f6f78"
AMBER = "#c47d17"
SLATE = "#52606d"

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": NAVY,
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "#d8dee9",
    "figure.dpi": 300,
})


def save_clean(fig: plt.Figure, stem: str) -> None:
    for ext in ("pdf", "png"):
        fig.savefig(FIG_DIR / f"{stem}.{ext}", bbox_inches="tight", pad_inches=0.28)
    plt.close(fig)


def plot_fig1_rhetoric() -> pd.DataFrame:
    rhet = pd.read_csv(AUDIT_DIR / "rhetoric_alarmism_by_year.csv").sort_values("year")

    fig, ax1 = plt.subplots(figsize=(8.0, 4.4))
    ax1.axvspan(2023.55, 2026.45, color="#e9ecef", alpha=0.75, zorder=0, label="Co-PI Public Dissent Era (DR 2024–2026)")

    bars = ax1.bar(
        rhet["year"], rhet["alarmism_per_10k_words"], width=0.52,
        color=NAVY, alpha=0.88, zorder=2, label="Headline alarmist lexicon / 10k words (left)"
    )
    ax1.plot(
        rhet["year"], rhet["evaluative_only_per_10k"], color=AMBER, marker="^",
        linestyle="--", linewidth=1.8, markersize=5.2, zorder=3,
        label="Header-stripped evaluative-only (ex-autocratiz*, left)"
    )

    ymax = max(rhet["alarmism_per_10k_words"].max() * 1.24, 120)
    for b in bars:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + ymax * 0.015, f"{h:.1f}",
                 ha="center", va="bottom", fontsize=7.6, color=NAVY, fontweight="bold")

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(
        rhet["year"], rhet["alarmism_to_uncertainty_ratio"], color=CRIMSON, marker="D",
        linewidth=2.0, markersize=5.0, zorder=4, label="Alarmism-to-Uncertainty ratio (right)"
    )

    y2025 = float(rhet.loc[rhet["year"] == 2025, "alarmism_per_10k_words"].iloc[0])
    ax1.annotate(
        "Lindberg exits\nas Director (2025)",
        xy=(2025, y2025), xytext=(2022.4, ymax * 0.88),
        fontsize=8.0, fontweight="bold", color="#222222",
        arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0),
    )

    ax1.set_xticks(rhet["year"])
    ax1.set_ylim(0, ymax)
    ax2.set_ylim(0, 22.5)
    ax1.set_xlabel("V-Dem Democracy Report Edition")
    ax1.set_ylabel("Lexicon Density (per 10,000 words)", color=NAVY)
    ax2.set_ylabel("Alarmism-to-Uncertainty Ratio (×)", color=CRIMSON)
    ax1.set_title("Escalation of Alarmist Rhetoric & Co-PI Institutional Revolt (DR 2017–2026)", pad=12)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.5)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)

    save_clean(fig, "fig1_rhetoric_escalation_pi_dissent")
    return rhet


def plot_fig2_popoviciu() -> pd.DataFrame:
    pop_df = pd.read_csv(ASSET_DIR / "popoviciu_master_10yr.csv")
    den = pop_df[pop_df["Country"] == "Denmark"].sort_values("Year")
    ind = pop_df[pop_df["Country"] == "India"].sort_values("Year")

    fig, ax = plt.subplots(figsize=(8.0, 4.3))
    ax.axhspan(0.50, 0.76, color=CRIMSON, alpha=0.11, label="Impossible region (Popoviciu: $\\sigma > 0.50$)")
    ax.axhline(0.50, color=CRIMSON, linestyle="--", linewidth=1.4)

    ax.plot(den["Year"], den["DCI_SD"], marker="o", linewidth=2.1, color=NAVY, label="Denmark — Printed DCI SD")
    ax.plot(ind["Year"], ind["DCI_SD"], marker="s", linewidth=2.1, color=AMBER, label="India — Printed DCI SD")

    for _, r in ind.iterrows():
        yr_i = int(r["Year"])
        if yr_i == 2019:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i + 0.16, r["DCI_SD"] - 0.045),
                        ha="left", fontsize=7.6, color="#8a5200", fontweight="bold")
        elif yr_i == 2025:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i + 0.08, r["DCI_SD"] + 0.030),
                        ha="center", fontsize=7.6, color="#8a5200", fontweight="bold")
        elif yr_i == 2018:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i - 0.12, r["DCI_SD"] + 0.026),
                        ha="right", fontsize=7.6, color="#8a5200", fontweight="bold")
        elif yr_i == 2024:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i - 0.14, r["DCI_SD"] - 0.042),
                        ha="right", fontsize=7.6, color="#8a5200", fontweight="bold")
        else:
            y_off = -0.042 if r["DCI_SD"] > 0.50 else 0.026
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i, r["DCI_SD"] + y_off),
                        ha="center", fontsize=7.6, color="#8a5200", fontweight="bold")

    ax.annotate(
        "6-year impossible SD window\n(DR 2019–2024; 100% of countries; 0 errata)",
        xy=(2021.5, 0.648), xytext=(2018.8, 0.705),
        fontsize=8.0, fontweight="bold", color=CRIMSON,
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )
    ax.annotate(
        "Silent fix in DR 2025\n(zero errata notice)",
        xy=(2024.92, 0.135), xytext=(2024.15, 0.28),
        ha="right", fontsize=8.0, color="#222222", zorder=6,
        arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0),
    )

    ax.set_xticks(range(2017, 2027))
    ax.set_ylim(0.0, 0.77)
    ax.set_ylabel("Printed Deliberative Component SD (DCI SD)")
    ax.set_xlabel("V-Dem Annual Democracy Report Edition")
    ax.set_title("Six-Year Popoviciu Bound Violation in V-Dem Appendix Tables (DR 2017–2026)", pad=12)
    ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.42), fontsize=7.6)
    ax.grid(axis="y", linestyle=":", alpha=0.45)

    save_clean(fig, "fig2_popoviciu_six_year_bug")
    return pop_df


def plot_fig3_shrinking_tape_measure() -> bool:
    drift_path = REPO_ROOT / "docs" / "cross_version_outputs" / "india_retroactive_drift.csv"
    dr_india = pd.read_csv(ASSET_DIR / "table_india_dr_2017_2026.csv")
    if not drift_path.exists():
        print(f"[WARN] Missing {drift_path}; skipping Fig 3.")
        return False

    drift = pd.read_csv(drift_path).dropna(subset=["v16_polyarchy"])
    overlap = drift.dropna(subset=["earliest_polyarchy"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4))

    ax1.plot(overlap["year"], overlap["earliest_polyarchy"], color=TEAL, linewidth=1.9,
             linestyle="--", label="Earliest vintage (v5–v15)")
    if "v10_polyarchy" in drift.columns:
        v10 = drift.dropna(subset=["v10_polyarchy"])
        ax1.plot(v10["year"], v10["v10_polyarchy"], color=AMBER, linewidth=1.6,
                 linestyle=":", label="v10 vintage (DR 2020)")
    ax1.plot(drift["year"], drift["v16_polyarchy"], color=NAVY, linewidth=2.2,
             label="v16 vintage (DR 2026)")
    ax1.fill_between(overlap["year"], overlap["v16_polyarchy"], overlap["earliest_polyarchy"],
                     color=CRIMSON, alpha=0.14, label="Retroactive downward drift (25/25 yrs)")
    ax1.axhline(0.50, color="#444444", linestyle="-.", linewidth=1.0, label="RoW 0.50 EDI cutoff")
    ax1.set_title("A. Retroactive Dataset Drift (WP II: v5–v16)", pad=8)
    ax1.set_xlabel("Fixed Historical Calendar Year")
    ax1.set_ylabel("Electoral Democracy Index (v2x_polyarchy)")
    ax1.set_ylim(0.30, 0.85)
    ax1.legend(loc="lower left", fontsize=7.3)
    ax1.grid(linestyle=":", alpha=0.45)

    editions = list(range(2017, 2027))
    ax2.plot(editions, dr_india["EDI"], marker="o", linewidth=2.0, color=NAVY, label="Published EDI")
    ax2.plot(editions, dr_india["LDI"], marker="s", linewidth=2.0, color=CRIMSON, label="Published LDI")
    ax2.axhline(0.50, color="#444444", linestyle="-.", linewidth=1.0)

    annotations = [
        (2020, 0.507, "ED-\n('verge')", (2019.6, 0.61)),
        (2021, 0.450, "EA+\n(bkdn: 2019)", (2021.3, 0.57)),
        (2024, 0.380, "EA\n(bkdn: 2018;\nonset: 2008)", (2023.4, 0.52)),
        (2025, 0.400, "EA\n(bkdn: 2017)", (2025.2, 0.57)),
    ]
    for x, y, lbl, xy_txt in annotations:
        ax2.annotate(lbl, xy=(x, y), xytext=xy_txt, fontsize=7.1, ha="center",
                     arrowprops=dict(arrowstyle="->", color="#444444", lw=0.85))

    ax2.set_xticks(editions)
    ax2.set_xticklabels([f"'{str(e)[2:]}" for e in editions])
    ax2.set_title("B. Flagship Report Trajectory & Shifting Dates", pad=8)
    ax2.set_xlabel("Democracy Report Edition (DR 2017–2026)")
    ax2.set_ylabel("Printed Appendix Score")
    ax2.set_ylim(0.20, 0.72)
    ax2.legend(loc="lower left", fontsize=7.5)
    ax2.grid(linestyle=":", alpha=0.45)

    fig.suptitle("The Shrinking Tape Measure: Dataset Revisions vs. Report Narratives for India",
                 fontweight="bold", fontsize=11.2, color=NAVY, y=0.98)
    fig.subplots_adjust(top=0.84, wspace=0.26)
    save_clean(fig, "fig3_india_shrinking_tape_measure")
    return True


def plot_fig4_peers_band() -> bool:
    peers_path = REPO_ROOT / "outputs" / "vdem_2025_peers_85_115.csv"
    if not peers_path.exists():
        print(f"[WARN] Missing {peers_path}; skipping Fig 4.")
        return False

    df = pd.read_csv(peers_path).sort_values("edi_rank", ascending=False).reset_index(drop=True)
    ind_row = df[df["country_name"] == "India"].iloc[0]
    ind_lo, ind_hi = ind_row["v2x_polyarchy_codelow"], ind_row["v2x_polyarchy_codehigh"]

    fig, ax = plt.subplots(figsize=(7.8, 7.0))
    ax.axvspan(ind_lo, ind_hi, color=CRIMSON, alpha=0.11, label=f"India 68% HPD [{ind_lo:.3f}, {ind_hi:.3f}]")

    y_pos = np.arange(len(df))
    for i, r in df.iterrows():
        is_ind = r["country_name"] == "India"
        color = CRIMSON if is_ind else (TEAL if r["v2x_regime"] >= 2 else SLATE)
        lw = 2.4 if is_ind else 1.2
        ms = 6.2 if is_ind else 3.8
        ax.plot([r["v2x_polyarchy_codelow"], r["v2x_polyarchy_codehigh"]], [i, i], color=color, linewidth=lw)
        ax.plot(r["v2x_polyarchy"], i, marker="o", color=color, markersize=ms)

    labels = [f"#{int(r['edi_rank'])} {r['country_name']}" for _, r in df.iterrows()]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=7.6)
    for lbl in ax.get_yticklabels():
        if "India" in lbl.get_text():
            lbl.set_fontweight("bold")
            lbl.set_color(CRIMSON)

    ax.axvline(0.50, color=NAVY, linestyle="--", linewidth=1.2, label="RoW 0.50 EDI boundary")
    ax.set_xlabel("V-Dem v16 Electoral Democracy Index (Point Estimate & 68% HPD)")
    ax.set_title("Statistical Photo-Finish Around India\n(EDI Ranks #85–#115, V-Dem v16 / 2025)", pad=10)
    ax.legend(loc="lower right", fontsize=7.8)
    ax.grid(axis="x", linestyle=":", alpha=0.45)

    save_clean(fig, "fig4_india_peers_uncertainty_band")
    return True


def plot_fig5_credit_noise() -> tuple[bool, list[dict]]:
    t3_path = REPO_ROOT / "outputs" / "meta_cross_audit" / "test3_coder_to_credit_noise.csv"
    if not t3_path.exists():
        print(f"[WARN] Missing {t3_path}; skipping Fig 5.")
        return False, []

    df = pd.read_csv(t3_path)
    rho_col = next((c for c in df.columns if "spearman" in c and ("rho" in c or c.endswith("_r"))), "pearson_r")
    q_col = "ols_q_fdr" if "ols_q_fdr" in df.columns else ("spearman_q_fdr" if "spearman_q_fdr" in df.columns else None)

    label_map = {
        "v2x_polyarchy_sd": "V-Dem EDI Posterior SD\n(v2x_polyarchy_sd)",
        "wp3_global_v16_kish_ne__raw_sd": "Raw Inter-Coder SD\n(4-Indicator Mean)",
        "wp3_global_v16_kish_ne__max_min_beta_ratio": "IRT Weight Inequality\n(Max/Min *_beta Ratio)",
        "wp3_global_v16_kish_ne__neff_ratio": "Kish Effective Sample Ratio\n(N_eff / nr)",
        "vdem_drift_v16_v10": "Retroactive Drift\n(v16 − v10 EDI)",
        "wp3_global_v16_kish_ne__total_neff_lt5": "Kish N_eff < 5 Count",
    }

    target_outcome = "ci90_emp_full_pos" if "ci90_emp_full_pos" in df["outcome_y"].values else df["outcome_y"].iloc[0]
    sub = df[(df["outcome_y"] == target_outcome) & (df["predictor_x"].isin(label_map.keys()))].copy()
    if sub.empty:
        sub = df[df["outcome_y"] == target_outcome].copy()
        sub["abs_r"] = sub[rho_col].abs()
        sub = sub.nlargest(6, "abs_r")

    sub["label"] = sub["predictor_x"].map(lambda x: label_map.get(x, x))
    sub = sub.sort_values(rho_col, ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(8.0, 4.3))
    colors = [CRIMSON if v > 0 else TEAL for v in sub[rho_col]]
    y = np.arange(len(sub))
    bars = ax.barh(y, sub[rho_col], height=0.56, color=colors, alpha=0.88)
    ax.axvline(0, color="#222222", linewidth=1.0)

    for i, r in sub.iterrows():
        val = float(r[rho_col])
        q_val = float(r[q_col]) if q_col and pd.notna(r[q_col]) else np.nan
        q_txt = f"FDR q < 0.001" if (pd.notna(q_val) and q_val < 0.001) else (f"FDR q = {q_val:.3f}" if pd.notna(q_val) else "")
        ha = "left" if val >= 0 else "right"
        pad = 0.012 if val >= 0 else -0.012
        ax.text(val + pad, i, f"{val:+.3f}  ({q_txt})", va="center", ha=ha, fontsize=7.8, fontweight="bold", color="#222222")

    ax.set_yticks(y)
    ax.set_yticklabels(sub["label"], fontsize=8.2)
    xlim_lo = min(-0.56, sub[rho_col].min() - 0.36)
    xlim_hi = max(0.76, sub[rho_col].max() + 0.28)
    ax.set_xlim(xlim_lo, xlim_hi)
    ax.set_xlabel(f"Correlation with Fitch SRM 90% Empirical Credit-Rating Blur (n = {int(sub['n'].iloc[0])})")
    ax.set_title("Downstream Propagation: V-Dem Coder Fragility Predicts Sovereign Credit Blur", pad=12)
    ax.grid(axis="x", linestyle=":", alpha=0.45)

    save_clean(fig, "fig5_downstream_credit_noise_propagation")
    records = sub[["predictor_x", "n", rho_col] + ([q_col] if q_col else [])].to_dict(orient="records")
    return True, records


def build_tex_tables() -> None:
    pop_df = pd.read_csv(ASSET_DIR / "popoviciu_master_10yr.csv")
    piv = pop_df.pivot(index="Year", columns="Country", values=["DCI_SD", "Decimal_Sep"])
    pop_summary = pd.DataFrame({
        "Edition": [f"DR {y}" for y in piv.index],
        "Denmark_DCI_SD": piv["DCI_SD"]["Denmark"].values,
        "Denmark_Sep": piv["Decimal_Sep"]["Denmark"].values,
        "India_DCI_SD": piv["DCI_SD"]["India"].values,
        "India_Sep": piv["Decimal_Sep"]["India"].values,
        "Violation": (piv["DCI_SD"]["Denmark"].values > 0.50) | (piv["DCI_SD"]["India"].values > 0.50),
    })
    (ASSET_DIR / "table_popoviciu_10yr.tex").write_text(
        pop_summary.to_latex(index=False, escape=True, float_format="%.3f"), encoding="utf-8"
    )

    hits = pd.read_csv(AUDIT_DIR / "forensic_pattern_hits.csv")
    by_yr = (
        hits.groupby("year")
        .agg(
            Unique_Rules=("rule_id", "nunique"),
            Total_Hits=("rule_id", "count"),
            Sample_Pages=("pdf_page", lambda s: ", ".join(str(x) for x in sorted(set(s))[:6])),
        )
        .reset_index()
        .rename(columns={"year": "Edition"})
    )
    (ASSET_DIR / "table_forensic_summary.tex").write_text(
        by_yr.to_latex(index=False, escape=True), encoding="utf-8"
    )


def main() -> None:
    plot_fig1_rhetoric()
    print("[OK] Rendered Fig 1 -> fig1_rhetoric_escalation_pi_dissent.(pdf|png)")
    plot_fig2_popoviciu()
    print("[OK] Rendered Fig 2 -> fig2_popoviciu_six_year_bug.(pdf|png)")
    if plot_fig3_shrinking_tape_measure():
        print("[OK] Rendered Fig 3 -> fig3_india_shrinking_tape_measure.(pdf|png)")
    if plot_fig4_peers_band():
        print("[OK] Rendered Fig 4 -> fig4_india_peers_uncertainty_band.(pdf|png)")
    ok5, recs5 = plot_fig5_credit_noise()
    if ok5:
        print(f"[OK] Rendered Fig 5 -> fig5_downstream_credit_noise_propagation.(pdf|png) ({len(recs5)} predictors)")
    build_tex_tables()
    print(f"[OK] Updated LaTeX tables in {ASSET_DIR}")


if __name__ == "__main__":
    main()
