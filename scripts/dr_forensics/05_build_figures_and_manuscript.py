#!/usr/bin/env python3
"""
Step 5 (v1.4.0 Final): Generates 6 publication-grade 300-DPI figures
directly into images/dr_forensics/ (PDF + PNG) from live CSVs and refreshes
LaTeX tables under outputs/dr_forensics/latex/.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_DIR = REPO_ROOT / "outputs" / "dr_forensics"
TEX_DIR = AUDIT_DIR / "latex"
FIG_DIR = REPO_ROOT / "images" / "dr_forensics"
TEX_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1b365d"
CRIMSON = "#9e1b32"
TEAL = "#1f6f78"
AMBER = "#c47d17"
SLATE = "#52606d"

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.3,
    "axes.titlesize": 10.4,
    "axes.titleweight": "bold",
    "axes.titlecolor": NAVY,
    "axes.labelsize": 9.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "#d8dee9",
    "figure.dpi": 300,
})


def save_clean(fig: plt.Figure, stem: str) -> None:
    for ext in ("pdf", "png"):
        fig.savefig(FIG_DIR / f"{stem}.{ext}", bbox_inches="tight", pad_inches=0.26)
    plt.close(fig)


def plot_fig1_rhetoric_and_defects() -> None:
    rhet = pd.read_csv(AUDIT_DIR / "rhetoric_alarmism_by_year.csv").sort_values("year")
    hits = pd.read_csv(AUDIT_DIR / "forensic_pattern_hits.csv")
    hits_by_yr = hits.groupby("year").size().reindex(rhet["year"], fill_value=0).values
    total_hits = int(len(hits))
    unique_rules = int(hits["rule_id"].nunique())
    total_india = int(rhet["india_mentions"].sum())
    years = rhet["year"].values

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel A: Dual Rhetoric Escalation & Co-PI Dissent
    ax1.axvspan(2023.55, 2026.45, color="#e9ecef", alpha=0.80, zorder=0, label="Co-PI Dissent Era ('24–'26)")
    bars = ax1.bar(
        years, rhet["alarmism_per_10k_words"], width=0.52,
        color=NAVY, alpha=0.88, zorder=2, label="Headline alarmism / 10k (left)"
    )
    ax1.plot(
        years, rhet["evaluative_only_per_10k"], color=AMBER, marker="^",
        linestyle="--", linewidth=1.7, markersize=4.8, zorder=3,
        label="Evaluative-only ex-autocratiz* (left)"
    )
    ymax = max(rhet["alarmism_per_10k_words"].max() * 1.28, 144)
    for b in bars:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + ymax * 0.014, f"{h:.1f}",
                 ha="center", va="bottom", fontsize=7.2, color=NAVY, fontweight="bold")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.spines["right"].set_color(CRIMSON)
    ax1b.plot(
        years, rhet["alarmism_to_uncertainty_ratio"], color=CRIMSON, marker="D",
        linewidth=1.9, markersize=4.6, zorder=4, label="Alarmism-to-Uncertainty × (right)"
    )
    ax1b.set_ylim(0, 22.5)
    ax1b.set_ylabel("Alarmism-to-Uncertainty Ratio (×)", color=CRIMSON)
    ax1b.tick_params(axis="y", colors=CRIMSON)

    y2025 = float(rhet.loc[rhet["year"] == 2025, "alarmism_per_10k_words"].iloc[0])
    ax1.annotate(
        "Lindberg exits\nas Director (2025)",
        xy=(2025.0, y2025 + 7.5), xytext=(2024.15, ymax * 0.90),
        ha="center", fontsize=7.3, fontweight="bold", color="#222222",
        arrowprops=dict(arrowstyle="->", color="#333333", lw=0.95),
    )
    ax1.set_xticks(years)
    ax1.set_xticklabels([f"'{str(y)[2:]}" for y in years])
    ax1.set_ylim(0, ymax)
    ax1.set_xlabel("Democracy Report Edition ('17–'26)")
    ax1.set_ylabel("Lexicon Density (per 10,000 words)", color=NAVY)
    ax1.set_title("A. Rhetorical Escalation & Co-PI Dissent", pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=6.6)

    # Panel B: India Mentions vs Verified QA Defect Hits (live from forensic_pattern_hits.csv)
    ax2.bar(years - 0.18, rhet["india_mentions"], width=0.35, color=TEAL, alpha=0.88,
            label=f"India/Indian mentions (total = {total_india})")
    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["right"].set_color(AMBER)
    ax2b.bar(years + 0.18, hits_by_yr, width=0.35, color=AMBER, alpha=0.88,
             label=f"Verified QA hits ({total_hits} across {unique_rules} rules)")
    ax2.set_xticks(years)
    ax2.set_xticklabels([f"'{str(y)[2:]}" for y in years])
    ax2.set_ylim(0, 72)
    ax2b.set_ylim(0, max(int(hits_by_yr.max()) + 4, 18))
    ax2.set_xlabel("Democracy Report Edition ('17–'26)")
    ax2.set_ylabel("India Mentions in Report", color=TEAL)
    ax2b.set_ylabel("Verified Forensic QA Hits", color=AMBER)
    ax2.tick_params(axis="y", colors=TEAL)
    ax2b.tick_params(axis="y", colors=AMBER)
    ax2.set_title("B. India Coverage vs. Verified QA Defect Hits", pad=10)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)

    h3, l3 = ax2.get_legend_handles_labels()
    h4, l4 = ax2b.get_legend_handles_labels()
    ax2.legend(h3 + h4, l3 + l4, loc="upper left", fontsize=7.0)

    fig.suptitle("Ten-Year Rhetorical Escalation, India Focus, & Verified QA Defect Density (DR 2017–2026)",
                 fontweight="bold", fontsize=11.0, color=NAVY, y=0.99)
    fig.subplots_adjust(top=0.85, wspace=0.32)
    save_clean(fig, "fig1_rhetoric_and_defects")


def plot_fig2_popoviciu() -> None:
    pop_df = pd.read_csv(AUDIT_DIR / "popoviciu_master_10yr.csv")
    den = pop_df[pop_df["Country"] == "Denmark"].sort_values("Year")
    ind = pop_df[pop_df["Country"] == "India"].sort_values("Year")

    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    ax.axhspan(0.50, 0.77, color=CRIMSON, alpha=0.11, label="Impossible region (Popoviciu: $\\sigma > 0.50$)")
    ax.axhline(0.50, color=CRIMSON, linestyle="--", linewidth=1.4)

    ax.plot(den["Year"], den["DCI_SD"], marker="o", linewidth=2.1, color=NAVY, label="Denmark — Printed DCI SD")
    ax.plot(ind["Year"], ind["DCI_SD"], marker="s", linewidth=2.1, color=AMBER, label="India — Printed DCI SD")

    for _, r in ind.iterrows():
        yr_i = int(r["Year"])
        if yr_i == 2018:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i - 0.14, r["DCI_SD"] + 0.025),
                        ha="right", fontsize=7.5, color="#8a5200", fontweight="bold")
        elif yr_i == 2019:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i + 0.16, r["DCI_SD"] - 0.046),
                        ha="left", fontsize=7.5, color="#8a5200", fontweight="bold")
        elif yr_i == 2024:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i - 0.15, r["DCI_SD"] - 0.044),
                        ha="right", fontsize=7.5, color="#8a5200", fontweight="bold")
        elif yr_i == 2025:
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i + 0.14, r["DCI_SD"] + 0.032),
                        ha="left", fontsize=7.5, color="#8a5200", fontweight="bold")
        else:
            y_off = -0.044 if r["DCI_SD"] > 0.50 else 0.028
            ax.annotate(f"{r['DCI_SD']:.3f}", (yr_i, r["DCI_SD"] + y_off),
                        ha="center", fontsize=7.5, color="#8a5200", fontweight="bold")

    ax.annotate(
        "6-year impossible SD window (DR 2019–2024)\n179/179 polities · 113,523 CSV cells · 0 errata",
        xy=(2021.5, 0.648), xytext=(2018.8, 0.703),
        fontsize=7.8, fontweight="bold", color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.25", fc="#fff5f5", ec=CRIMSON, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )
    ax.annotate(
        "Silent fix in DR 2025\n(zero errata notice)",
        xy=(2024.92, 0.114), xytext=(2023.72, 0.220),
        ha="right", fontsize=7.6, fontweight="bold", color=TEAL,
        bbox=dict(boxstyle="round,pad=0.22", fc="#f0fdfa", ec=TEAL, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.95),
    )
    ax.annotate(
        "Mixed DR 2026\nTable A2 decimals:\np.48 0,037 vs. p.49 0.119",
        xy=(2026.0, 0.050), xytext=(2025.85, 0.345),
        ha="center", fontsize=6.9, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.22", fc="#eff6ff", ec=NAVY, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
    )

    ax.set_xticks(range(2017, 2027))
    ax.set_xlim(2016.6, 2026.95)
    ax.set_ylim(0.0, 0.78)
    ax.set_ylabel("Printed Deliberative Component SD (DCI SD)")
    ax.set_xlabel("V-Dem Annual Democracy Report Edition")
    ax.set_title("Six-Year Popoviciu Bound Violation & Mixed Separators in Master Tables (DR 2017–2026)", pad=12)
    ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.42), fontsize=7.6)
    ax.grid(axis="y", linestyle=":", alpha=0.45)

    save_clean(fig, "fig2_popoviciu_six_year_bug")


def plot_fig3_shrinking_tape_measure() -> None:
    drift_path = REPO_ROOT / "outputs" / "wp2_longitudinal" / "india_retroactive_drift.csv"
    dr_india = pd.read_csv(AUDIT_DIR / "table_india_dr_2017_2026.csv")
    if not drift_path.exists():
        raise FileNotFoundError(f"Missing {drift_path}")

    drift = pd.read_csv(drift_path).dropna(subset=["v16_polyarchy"])
    overlap = drift.dropna(subset=["earliest_polyarchy"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4))

    ax1.plot(overlap["year"], overlap["earliest_polyarchy"], color=TEAL, linewidth=1.9,
             linestyle="--", label="Earliest vintage (v5–v15)")
    if "v10_polyarchy" in drift.columns:
        v10 = drift.dropna(subset=["v10_polyarchy"])
        ax1.plot(v10["year"], v10["v10_polyarchy"], color=AMBER, linewidth=1.6,
                 linestyle=":", label="Fixed v10 vintage (DR 2020)")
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
    ax2.plot(editions, dr_india["EDI"], marker="o", linewidth=2.0, color=NAVY, label="Published Report EDI")
    ax2.plot(editions, dr_india["LDI"], marker="s", linewidth=2.0, color=CRIMSON, label="Published Report LDI")
    ax2.axhline(0.50, color="#444444", linestyle="-.", linewidth=1.0)

    annotations = [
        (2020, 0.507, "ED−\n('verge')", (2019.6, 0.62)),
        (2021, 0.450, "EA+\n(bkdn: 2019)", (2021.0, 0.57)),
        (2022, 0.440, "Misprinted\n'ED in 2020'", (2022.4, 0.635)),
        (2024, 0.380, "EA\n(bkdn: 2018;\nonset: 2008)", (2023.7, 0.525)),
        (2025, 0.400, "EA\n(bkdn: 2017)", (2025.4, 0.58)),
    ]
    for x, y, lbl, xy_txt in annotations:
        ax2.annotate(
            lbl, xy=(x, y), xytext=xy_txt, fontsize=6.9, ha="center",
            bbox=dict(boxstyle="round,pad=0.16", fc="#ffffff", ec="#cbd5e1", lw=0.55),
            arrowprops=dict(arrowstyle="->", color="#444444", lw=0.8),
        )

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


def plot_fig4_forensic_matrix_10yr() -> None:
    cats = [
        "Popoviciu SD > 0.50 (Appendix / CSV)",
        "69 vs. 71 LDI Diagram Sum Mismatch",
        "100× Scaling / Percentage Math Error",
        "Table Truncation / Copy-Paste / Misplaced Row",
        "Mixed Comma/Period or Stale Header / Caption",
        "Internal Numeric / Table Contradiction",
        "Indian Statutory / Evidentiary Error",
        "Wrong-Country URL / Wikipedia / Activist Link",
        "Typos in Headlines / Leader Names / Indices",
        "Asymmetric Uncertainty / Double Standard",
        "Methodology Section Deleted (DR 2026)",
        "Formal 4-of-5 Co-PI Public Dissent",
    ]
    mat = np.array([
        [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
        [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
        [0, 1, 1, 0, 0, 1, 0, 0, 0, 1],
        [1, 1, 1, 1, 0, 1, 1, 1, 1, 1],
        [0, 1, 1, 1, 0, 1, 1, 0, 0, 1],
        [0, 1, 1, 0, 1, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [0, 1, 0, 0, 1, 1, 1, 1, 1, 1],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 2, 2, 2],
    ])
    years = range(2017, 2027)

    fig, ax = plt.subplots(figsize=(9.6, 5.1))
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            fc = "#f1f5f9" if v == 0 else (CRIMSON if v == 1 else NAVY)
            rect = plt.Rectangle((j - 0.42, i - 0.38), 0.84, 0.76, facecolor=fc, edgecolor="#ffffff", linewidth=1.2)
            ax.add_patch(rect)
            if v == 1:
                ax.text(j, i, "×", ha="center", va="center", color="#ffffff", fontsize=9.5, fontweight="bold")
            elif v == 2:
                ax.text(j, i, "D", ha="center", va="center", color="#ffffff", fontsize=8.5, fontweight="bold")

    ax.set_xlim(-0.6, 9.6)
    ax.set_ylim(mat.shape[0] - 0.4, -0.6)
    ax.set_xticks(range(10))
    ax.set_xticklabels([f"DR '{str(y)[2:]}" for y in years], fontsize=8.5, fontweight="bold", color=NAVY)
    ax.set_yticks(range(len(cats)))
    ax.set_yticklabels(cats, fontsize=8.3, color="#1e293b")
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Ten-Year Forensic Audit Matrix Across 12 Verified Defect & Governance Categories (DR 2017–2026)", pad=12)

    legend_elems = [
        Patch(facecolor=CRIMSON, label="× = Programmatically / Documentarily Verified Defect"),
        Patch(facecolor=NAVY, label="D = Formal 4-of-5 Co-PI Public Dissent Commentary"),
        Patch(facecolor="#f1f5f9", edgecolor="#cbd5e1", label="Not observed in edition"),
    ]
    ax.legend(handles=legend_elems, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=7.6)
    save_clean(fig, "fig4_forensic_matrix_10yr")


def plot_fig5_peers_band() -> None:
    peers_path = REPO_ROOT / "outputs" / "wp1_v16_india" / "vdem_2025_peers_85_115.csv"
    df = pd.read_csv(peers_path).sort_values("edi_rank", ascending=False).reset_index(drop=True)
    ind_row = df[df["country_name"] == "India"].iloc[0]
    ind_lo, ind_hi = ind_row["v2x_polyarchy_codelow"], ind_row["v2x_polyarchy_codehigh"]

    fig, ax = plt.subplots(figsize=(7.8, 7.0))
    ax.axvspan(ind_lo, ind_hi, color=CRIMSON, alpha=0.11, label=f"India 68% HPD [{ind_lo:.3f}, {ind_hi:.3f}]")

    y_pos = np.arange(len(df))
    for i, r in df.iterrows():
        is_ind = r["country_name"] == "India"
        color = CRIMSON if is_ind else (TEAL if r["v2x_regime"] >= 2 else SLATE)
        ax.plot([r["v2x_polyarchy_codelow"], r["v2x_polyarchy_codehigh"]], [i, i],
                color=color, linewidth=2.4 if is_ind else 1.2)
        ax.plot(r["v2x_polyarchy"], i, marker="o", color=color, markersize=6.2 if is_ind else 3.8)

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

    save_clean(fig, "fig5_india_peers_uncertainty_band")


def plot_fig6_credit_noise() -> None:
    t3_path = REPO_ROOT / "outputs" / "cross_study" / "test3_coder_to_credit_noise.csv"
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
    sub["label"] = sub["predictor_x"].map(lambda x: label_map.get(x, x))
    sub = sub.sort_values(rho_col, ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    colors = [CRIMSON if v > 0 else TEAL for v in sub[rho_col]]
    y = np.arange(len(sub))
    ax.barh(y, sub[rho_col], height=0.56, color=colors, alpha=0.88)
    ax.axvline(0, color="#222222", linewidth=1.0)

    for i, r in sub.iterrows():
        val = float(r[rho_col])
        q_val = float(r[q_col]) if q_col and pd.notna(r[q_col]) else np.nan
        q_txt = "FDR q < 0.001" if (pd.notna(q_val) and q_val < 0.001) else (f"FDR q = {q_val:.3f}" if pd.notna(q_val) else "")
        ha = "left" if val >= 0 else "right"
        pad = 0.014 if val >= 0 else -0.014
        ax.text(val + pad, i, f"{val:+.3f}  ({q_txt})", va="center", ha=ha, fontsize=7.8, fontweight="bold", color="#222222")

    ax.set_yticks(y)
    ax.set_yticklabels(sub["label"], fontsize=8.2)
    xlim_lo = min(-0.56, sub[rho_col].min() - 0.36)
    xlim_hi = max(0.76, sub[rho_col].max() + 0.28)
    ax.set_xlim(xlim_lo, xlim_hi)
    ax.set_xlabel(f"Correlation with Fitch SRM 90% Empirical Credit-Rating Blur (n = {int(sub['n'].iloc[0])})")
    ax.set_title("Downstream Propagation: V-Dem Coder Fragility Predicts Sovereign Credit Blur", pad=12)
    ax.grid(axis="x", linestyle=":", alpha=0.45)

    save_clean(fig, "fig6_downstream_credit_noise_propagation")


def build_tex_tables() -> None:
    pop_df = pd.read_csv(AUDIT_DIR / "popoviciu_master_10yr.csv")
    piv = pop_df.pivot(index="Year", columns="Country", values=["DCI_SD", "Decimal_Sep"])
    pop_summary = pd.DataFrame({
        "Edition": [f"DR {y}" for y in piv.index],
        "Denmark_DCI_SD": piv["DCI_SD"]["Denmark"].values,
        "Denmark_Sep": piv["Decimal_Sep"]["Denmark"].values,
        "India_DCI_SD": piv["DCI_SD"]["India"].values,
        "India_Sep": piv["Decimal_Sep"]["India"].values,
        "Violation": (piv["DCI_SD"]["Denmark"].values > 0.50) | (piv["DCI_SD"]["India"].values > 0.50),
    })
    (TEX_DIR / "table_popoviciu_10yr.tex").write_text(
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
    (TEX_DIR / "table_forensic_summary.tex").write_text(
        by_yr.to_latex(index=False, escape=True), encoding="utf-8"
    )


def main() -> None:
    plot_fig1_rhetoric_and_defects()
    print("[OK] Rendered Fig 1 -> images/dr_forensics/fig1_rhetoric_and_defects.(pdf|png)")
    plot_fig2_popoviciu()
    print("[OK] Rendered Fig 2 -> images/dr_forensics/fig2_popoviciu_six_year_bug.(pdf|png)")
    plot_fig3_shrinking_tape_measure()
    print("[OK] Rendered Fig 3 -> images/dr_forensics/fig3_india_shrinking_tape_measure.(pdf|png)")
    plot_fig4_forensic_matrix_10yr()
    print("[OK] Rendered Fig 4 -> images/dr_forensics/fig4_forensic_matrix_10yr.(pdf|png)")
    plot_fig5_peers_band()
    print("[OK] Rendered Fig 5 -> images/dr_forensics/fig5_india_peers_uncertainty_band.(pdf|png)")
    plot_fig6_credit_noise()
    print("[OK] Rendered Fig 6 -> images/dr_forensics/fig6_downstream_credit_noise_propagation.(pdf|png)")
    build_tex_tables()
    print(f"[OK] Refreshed LaTeX tables in {TEX_DIR}")


if __name__ == "__main__":
    main()
