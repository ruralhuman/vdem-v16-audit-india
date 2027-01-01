#!/usr/bin/env python3
"""
White Paper III - Publication Figure Generator (6 Figures, 300 DPI, Polished Layout)
Matches White Paper I & II visual identity:
  Navy #1B365D | Crimson #9E2A2B | Slate #475569 | Teal #0F766E | Amber #D97706
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

REPO = Path(__file__).resolve().parents[2]
WP3 = REPO / "outputs" / "wp3_global_reports"
IMG_DIR = REPO / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1B365D"
CRIMSON = "#9E2A2B"
SLATE = "#475569"
TEAL = "#0F766E"
AMBER = "#D97706"
GRID_C = "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.6,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.3,
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.8,
    "xtick.labelsize": 8.4,
    "ytick.labelsize": 8.4,
    "legend.fontsize": 8.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def fig1_global_retroactive_drift():
    reg = pd.read_csv(WP3 / "global_retroactive_drift_by_region.csv").sort_values("mean_d_v10_edi")
    yr = pd.read_csv(WP3 / "global_retroactive_drift_by_year.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.1), dpi=300)

    # Panel A: Regional asymmetry (legend placed in empty upper-left space)
    y_pos = np.arange(len(reg))
    h = 0.36
    short_names = [
        n.replace("Western Europe & North America", "W. Europe & N. America")
         .replace("Eastern Europe & Central Asia", "E. Europe & C. Asia")
         .replace("Latin America & Caribbean", "Latin America & Carib.")
        for n in reg["region_name"]
    ]

    ax1.barh(y_pos + h/2, reg["mean_d_earliest_edi"], height=h, color=NAVY, label="v16 \u2212 earliest (2000\u20132024)")
    ax1.barh(y_pos - h/2, reg["mean_d_v10_edi"], height=h, color=CRIMSON, label="v16 \u2212 v10 fixed control (2000\u20132019)")
    ax1.axvline(0, color="#1E293B", linewidth=1.0)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(short_names)
    ax1.set_xlabel("Mean Retroactive Revision Delta in EDI (v2x_polyarchy)")
    ax1.set_title("A. Regional Asymmetry in Retroactive Drift (179 Polities)", color=NAVY, pad=10)
    ax1.set_xlim(-0.056, 0.005)
    ax1.set_ylim(-0.6, len(reg) - 0.15)
    ax1.grid(axis="x", linestyle="--", alpha=0.5, color=GRID_C)
    ax1.set_axisbelow(True)

    for i, r in enumerate(reg.itertuples(index=False)):
        ax1.text(r.mean_d_earliest_edi - 0.0010, i + h/2, f"{r.mean_d_earliest_edi:+.3f} ({r.pct_countries_net_down_earliest:.0f}%)",
                 va="center", ha="right", fontsize=7.3, color=NAVY, fontweight="bold")
        ax1.text(r.mean_d_v10_edi - 0.0010, i - h/2, f"{r.mean_d_v10_edi:+.3f} ({r.pct_countries_net_down_v10:.0f}%)",
                 va="center", ha="right", fontsize=7.3, color=CRIMSON)

    ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.96)

    # Panel B: Year-by-year global mean vs India
    ax2.axhline(0, color="#1E293B", linewidth=0.9, linestyle=":")
    ax2.plot(yr["year"], yr["global_mean_d_earliest_edi"], color=NAVY, linewidth=2.0, marker="o", markersize=3.8, label="Global Mean (v16 \u2212 earliest, 75.1% neg)")
    ax2.plot(yr["year"], yr["global_mean_d_v10_edi"], color=TEAL, linewidth=1.8, linestyle="--", marker="s", markersize=3.5, label="Global Mean (v16 \u2212 v10, 68.3% neg)")
    ax2.plot(yr["year"], yr["india_d_earliest_edi"], color=CRIMSON, linewidth=2.1, marker="^", markersize=4.5, label="India (v16 \u2212 earliest, 25/25 neg)")
    ax2.fill_between(yr["year"], yr["global_mean_d_earliest_edi"], 0, color=NAVY, alpha=0.07)
    ax2.set_title("B. Fixed-Year Revision Trajectories: Global vs. India", color=NAVY, pad=10)
    ax2.set_xlabel("Fixed Historical Calendar Year")
    ax2.set_ylabel("Revision Delta (v2x_polyarchy)")
    ax2.set_ylim(-0.138, 0.015)
    ax2.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
    ax2.annotate("India 2016 trough:\n\u22120.1244 vs. v7.0", xy=(2016, -0.1244), xytext=(2017.6, -0.114),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1), fontsize=8.0, color=CRIMSON, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=CRIMSON, alpha=0.92))
    ax2.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.96)

    fig.suptitle("Global Retroactive Downward Drift Across V-Dem v5\u2013v16 (153/179 Countries, p = 4.32e\u221223)",
                 fontsize=12.4, fontweight="bold", color=NAVY, y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.945])
    out = IMG_DIR / "wp3_fig1_global_retroactive_drift.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def fig2_row_rewrites_and_india():
    ind = pd.read_csv(WP3 / "india_row_vintage_matrix.csv")
    ind = ind[ind["year"] >= 2014].reset_index(drop=True)
    maj = pd.read_csv(WP3 / "global_row_majority_history.csv")
    maj = maj[maj["year"] >= 2017].reset_index(drop=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=300, gridspec_kw={"width_ratios": [1.12, 1.04]})

    vcols = [f"v{m}" for m in range(8, 17)]
    code_map = {"ED": 3, "ED-": 2, "EA+": 1, "EA": 0}
    color_map = {3: "#1E6B52", 2: "#84CC16", 1: "#F59E0B", 0: "#9E2A2B"}

    ny, nx = len(ind), len(vcols)
    ax1.set_xlim(-0.5, nx - 0.5)
    ax1.set_ylim(ny - 0.5, -0.5)
    for r_idx, row in ind.iterrows():
        for c_idx, vc in enumerate(vcols):
            val = str(row[vc]) if pd.notna(row[vc]) else ""
            if val in code_map:
                fc = color_map[code_map[val]]
                rect = mpatches.Rectangle((c_idx - 0.46, r_idx - 0.44), 0.92, 0.88, facecolor=fc, edgecolor="white", linewidth=1.2)
                ax1.add_patch(rect)
                tc = "white" if val in ("ED", "EA") else "#1E293B"
                ax1.text(c_idx, r_idx, val, ha="center", va="center", fontsize=7.6, fontweight="bold", color=tc)
            else:
                rect = mpatches.Rectangle((c_idx - 0.46, r_idx - 0.44), 0.92, 0.88, facecolor="#F1F5F9", edgecolor="white", linewidth=1.0)
                ax1.add_patch(rect)

    ax1.set_xticks(range(nx))
    ax1.set_xticklabels(vcols, fontweight="bold")
    ax1.set_yticks(range(ny))
    ax1.set_yticklabels(ind["year"].astype(int))
    ax1.set_xlabel("V-Dem Dataset Vintage (v8 = DR 2018 \u2192 v16 = DR 2026)")
    ax1.set_ylabel("Fixed Calendar Year")
    ax1.set_title("A. India's Retroactively Rewritten Regime History (RoW)", color=NAVY, pad=10)
    patches = [
        mpatches.Patch(color="#1E6B52", label="ED (Democracy)"),
        mpatches.Patch(color="#84CC16", label="ED\u2212 (Borderline Dem)"),
        mpatches.Patch(color="#F59E0B", label="EA+ (Borderline Aut)"),
        mpatches.Patch(color="#9E2A2B", label="EA (Autocracy)"),
    ]
    ax1.legend(handles=patches, loc="lower left", fontsize=7.4, frameon=True, facecolor="white", framealpha=0.96)

    yrs = maj["year"].values
    gap_contemp = (maj["contemp_aut"] - maj["contemp_dem"]).values
    gap_v15 = (maj["v15_aut"] - maj["v15_dem"]).values
    gap_v16 = (maj["v16_aut"] - maj["v16_dem"]).values

    ax2.axhline(0, color="#1E293B", linewidth=1.1)
    ax2.axhspan(0, 13, color=CRIMSON, alpha=0.06)
    ax2.axhspan(-22, 0, color=TEAL, alpha=0.05)
    ax2.plot(yrs, gap_contemp, color=CRIMSON, linewidth=2.2, marker="o", markersize=5.5, label="Contemporaneous Release (as printed)")
    ax2.plot(yrs[:-1], gap_v15[:-1], color=AMBER, linewidth=1.9, linestyle="--", marker="s", markersize=4.5, label="Retroactive in v15 (DR 2025)")
    ax2.plot(yrs, gap_v16, color=NAVY, linewidth=2.0, linestyle=":", marker="^", markersize=5.0, label="Retroactive in v16 (DR 2026)")

    ax2.annotate("DR 2020 headline:\n92 Aut > 87 Dem (+5)\nErased in v15 (\u22127)!",
                 xy=(2019, 5), xytext=(2017.15, 7.2),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
                 fontsize=7.6, color=CRIMSON, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=CRIMSON, alpha=0.94))
    ax2.annotate("DR 2025 re-announces\n'first time in 20+ yrs'\n(91 Aut > 88 Dem)",
                 xy=(2024, 2.7), xytext=(2020.2, -14.2),
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1, connectionstyle="arc3,rad=0.22"),
                 fontsize=7.6, color=NAVY, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=NAVY, alpha=0.94))

    ax2.set_title("B. Erased Autocracy Majority (Autocracies \u2212 Democracies)", color=NAVY, pad=10, fontsize=10.3)
    ax2.set_xlabel("Calendar Year")
    ax2.set_ylabel("Autocracies Minus Democracies (Count)")
    ax2.set_ylim(-21, 13.0)
    ax2.set_xticks(yrs)
    ax2.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
    ax2.legend(loc="lower right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.96)

    fig.suptitle("Retroactive Regime Rewriting: 354 Tier Flips & 187 Binary Flips Across 49 Nations (v8\u2013v16)",
                 fontsize=12.1, fontweight="bold", color=NAVY, y=0.985)
    fig.tight_layout(rect=[0, 0, 0.99, 0.945])
    out = IMG_DIR / "wp3_fig2_row_rewrites_and_india.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def fig3_copi_sensitivity_dashboard():
    tr = pd.read_csv(WP3 / "copi_pop_weighted_trends.csv")
    hpd = pd.read_csv(WP3 / "copi_hpd_68_vs_95_audit.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=300)

    # Panel A: Dynamic labels directly from CSV (post-.bfill() verified)
    r12 = tr[tr["year"] == 2012].iloc[0]
    r25 = tr[tr["year"] == 2025].iloc[0]
    d_all = r25["pop_pct_dem_all"] - r12["pop_pct_dem_all"]
    d_ex = r25["pop_pct_dem_ex_india"] - r12["pop_pct_dem_ex_india"]
    ind_sh = (abs(d_all) - abs(d_ex)) / abs(d_all) * 100.0
    ax1.plot(tr["year"], tr["pop_pct_dem_all"], color=CRIMSON, linewidth=2.3, marker="o", markersize=3.5,
             label=f"All 179 Polities (2012\u21922025: {r12['pop_pct_dem_all']:.1f}% \u2192 {r25['pop_pct_dem_all']:.1f}%, {d_all:+.1f} pp)")
    ax1.plot(tr["year"], tr["pop_pct_dem_ex_india"], color=NAVY, linewidth=2.3, linestyle="--", marker="s", markersize=3.5,
             label=f"Excluding India (2012\u21922025: {r12['pop_pct_dem_ex_india']:.1f}% \u2192 {r25['pop_pct_dem_ex_india']:.1f}%, {d_ex:+.1f} pp)")
    ax1.axvline(2017, color=AMBER, linestyle=":", linewidth=1.3)
    ax1.text(2017.3, 54.5, "India reclassified EA\nin v16 (2017)", fontsize=7.8, color=AMBER, fontweight="bold")
    ax1.annotate(f"India alone accounts for\n{ind_sh:.1f}% of headline drop", xy=(2016.9, 32.8), xytext=(2000.6, 29.8),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2), fontsize=8.0, color=CRIMSON, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.28", fc="#FEF2F2", ec=CRIMSON, alpha=0.95))
    ax1.set_title("A. 'The India Effect': Global Population in Democracies", color=NAVY, pad=10)
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Share of Population in Democracies (%)")
    ax1.set_ylim(16.0, 60.5)
    ax1.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
    ax1.legend(loc="lower left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.96)

    # Panel B: 68% HPD vs Exact 95% Diff Test vs Non-Overlapping 95% CIs
    sub = hpd[hpd["window"].isin(["2015->2025", "2024->2025"])].copy()
    order = [
        ("v2x_libdem", "2015->2025", "LDI\n10-yr\n(15\u219225)"),
        ("v2x_polyarchy", "2015->2025", "EDI\n10-yr\n(15\u219225)"),
        ("v2xel_frefair", "2015->2025", "Clean Elec.\n10-yr\n(15\u219225)"),
        ("v2x_libdem", "2024->2025", "LDI\n1-yr\n(24\u219225)"),
        ("v2x_polyarchy", "2024->2025", "EDI\n1-yr\n(24\u219225)"),
    ]
    labels, v68, v95d, v95n = [], [], [], []
    for ind_name, win, lbl in order:
        r = sub[(sub["indicator"] == ind_name) & (sub["window"] == win)].iloc[0]
        labels.append(lbl)
        v68.append(int(r["dec_68hpd"]))
        v95d.append(int(r["dec_95_diff"]) if "dec_95_diff" in r.index else int(r["dec_95_sd"]))
        v95n.append(int(r["dec_95_sd"]))

    x = np.arange(len(labels))
    w = 0.27
    b1 = ax2.bar(x - w, v68, width=w, color=CRIMSON, label="V-Dem Report Rule (68% HPD, ~1 SD)")
    b2 = ax2.bar(x, v95d, width=w, color=TEAL, label="Exact 95% Diff Test (1.96\u00b7\u221a(sd\u2080\u00b2+sd\u2081\u00b2))")
    b3 = ax2.bar(x + w, v95n, width=w, color=NAVY, label="Non-Overlapping 95% CIs (Conservative)")
    for bars, col in ((b1, CRIMSON), (b2, TEAL), (b3, NAVY)):
        for bar in bars:
            hv = int(bar.get_height())
            ax2.text(bar.get_x() + bar.get_width()/2, hv + 0.9, str(hv), ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=col)

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.0)
    ax2.set_ylabel("Statistically Significant Declines (of 179 Polities)")
    ax2.set_ylim(0, 68)
    ax2.set_title("B. 68% HPD vs. Exact 95% Diff & Non-Overlapping 95% CIs", color=NAVY, pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color=GRID_C)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper right", fontsize=7.3, frameon=True, facecolor="white", framealpha=0.96)
    ax2.text(0.45, 0.58, "10-yr LDI unchanged (2015\u21922025):\nExact 95% diff: 133/179 (74.3%)\nNon-overlap 95%: 148/179 (82.7%)",
             transform=ax2.transAxes, fontsize=7.3, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.28", fc="#F1F5F9", ec=NAVY, alpha=0.94))

    fig.suptitle("Replicating the Four Co-PIs' Dissent on V-Dem v16 (Coppedge, Gerring, Knutsen & Teorell)",
                 fontsize=12.2, fontweight="bold", color=NAVY, y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.945])
    out = IMG_DIR / "wp3_fig3_copi_sensitivity_dashboard.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def fig4_global_coder_neff_and_bridges():
    ki = pd.read_csv(WP3 / "global_v16_kish_neff_by_indicator.csv")
    sp = pd.read_csv(WP3 / "g20_top15_v16_coder_spotlight.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.4), dpi=300, gridspec_kw={"width_ratios": [1.04, 1.12]})

    # Panel A: Add vertical space below bottom bar so legend never touches 50.8% label
    ind_labels = {
        "v2juhcind": "High Court Indep.\n(n=179)",
        "v2mecenefm": "Media Censorship\n(n=179)",
        "v2cltrnslw": "Transparent Laws\u2020\n(n=179)",
        "v2elembaut": "EMB Autonomy\n(n=179)",
        "v2elfrfair": "Election Free & Fair\n(2024, n=59)",
    }
    ki = ki.sort_values("pct_neff_lt5", ascending=True).reset_index(drop=True)
    y = np.arange(len(ki))
    h = 0.34
    ax1.barh(y + h/2, ki["pct_nominal_lt5"], height=h, color="#94A3B8", label="Nominal nr < 5")
    ax1.barh(y - h/2, ki["pct_neff_lt5"], height=h, color=AMBER, label="Kish N_eff < 5 (effective shortfall)")
    ax1.barh(y - h/2, ki["pct_neff_le3"], height=h, color=CRIMSON, label="Kish N_eff \u2264 3 ('Do Not Use' breach)")

    for i, r in enumerate(ki.itertuples(index=False)):
        ax1.text(r.pct_nominal_lt5 + 1.4, i + h/2, f"{r.pct_nominal_lt5:.1f}%", va="center", fontsize=7.5, color=SLATE)
        ax1.text(r.pct_neff_lt5 + 1.4, i - h/2, f"{r.pct_neff_lt5:.1f}% ({r.pct_neff_le3:.1f}% \u22643)",
                 va="center", fontsize=7.5, color=CRIMSON, fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels([ind_labels.get(k, k) for k in ki["indicator"]])
    ax1.set_xlabel("Share of Coded Countries in v16 (%)")
    ax1.set_xlim(0, 128)
    ax1.set_ylim(-1.35, len(ki) - 0.35)
    ax1.set_title("A. Global Effective Sample Collapse (Nominal nr vs. Kish N_eff)", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_C)
    ax1.set_axisbelow(True)
    ax1.legend(loc="lower right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.96)

    # Panel B: Cross-Regional Bridge Share across 18 Major G20 & Populous Polities
    keep_codes = ["IND", "VNM", "CAN", "PHL", "KOR", "ARG", "MEX", "HUN", "SWE", "NGA", "BRA", "IDN", "GBR", "DEU", "CHN", "ITA", "FRA", "USA"]
    sub = sp[sp["country_text_id"].isin(keep_codes)].sort_values("pct_bridge_cross_reg", ascending=True).reset_index(drop=True)
    y2 = np.arange(len(sub))
    colors2 = [CRIMSON if c == "IND" else (AMBER if v == 0 else (TEAL if r == "Western Europe & North America" else NAVY))
               for c, v, r in zip(sub["country_text_id"], sub["pct_bridge_cross_reg"], sub["region_name"])]
    ax2.barh(y2, sub["pct_bridge_cross_reg"], color=colors2, height=0.68)
    for i, r in enumerate(sub.itertuples(index=False)):
        lbl = f"0.0% (0/{int(r.n_active_coders_24_25)})" if r.pct_bridge_cross_reg == 0 else f"{r.pct_bridge_cross_reg:.1f}% ({int(r.n_bridge_cross_reg)}/{int(r.n_active_coders_24_25)})"
        if r.pct_bridge_cross_reg == 0:
            mk_c = CRIMSON if r.country_text_id == "IND" else AMBER
            ax2.scatter([0.45], [i], s=26, color=mk_c, zorder=5)
        ax2.text(r.pct_bridge_cross_reg + 1.15, i, lbl, va="center", fontsize=7.3,
                 fontweight="bold" if r.pct_bridge_cross_reg == 0 else "normal",
                 color=CRIMSON if r.country_text_id == "IND" else ("#B45309" if r.pct_bridge_cross_reg == 0 else "#1E293B"))

    ax2.set_yticks(y2)
    ax2.set_yticklabels([n.replace("United States of America", "United States").replace("United Kingdom", "UK") for n in sub["country_name"]], fontsize=8.0)
    ax2.set_xlabel("Active 2024\u201325 Coders Bridging Outside Home Region (%)")
    ax2.set_xlim(0, 68)
    ax2.set_title("B. Cross-Regional Bridge Calibration: G20 & Populous Polities", color=NAVY, pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_C)
    ax2.set_axisbelow(True)
    leg2 = [
        mpatches.Patch(color=CRIMSON, label="India (0/21 cross-region)"),
        mpatches.Patch(color=AMBER, label="Other 0% Cross-Region Silos"),
        mpatches.Patch(color=TEAL, label="W. Europe & N. America"),
        mpatches.Patch(color=NAVY, label="Other G20 / Top-15 Polities"),
    ]
    ax2.legend(handles=leg2, loc="lower right", fontsize=7.4, frameon=True, facecolor="white", framealpha=0.96)

    fig.suptitle("Globalizing Coder-Level Forensics (v16, 824,711 Rows): 92.2% Judicial N_eff Collapse & 32.4% Silo Rate",
                 fontsize=12.0, fontweight="bold", color=NAVY, y=0.985)
    fig.text(0.012, 0.008, "\u2020 Unconverged in v16.  Under IRT Fisher-information (\u03b2\u00b2) weights, High Court Kish N_eff < 5 reaches 99.4% (178/179; 64.8% \u2264 3).", fontsize=7.4, color=SLATE, style="italic")
    fig.tight_layout(rect=[0, 0.03, 1, 0.945])
    out = IMG_DIR / "wp3_fig4_global_coder_neff_and_bridges.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def fig5_conf_polarization_and_sd_bug():
    cp = pd.read_csv(WP3 / "focal10_v9_vs_v16_conf_sd_delta.csv")
    sd = pd.read_csv(WP3 / "global_v2xdl_delib_sd_bug_v8_v16.csv")
    sd = sd[sd["report_year"] >= 2019].reset_index(drop=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.1), dpi=300)

    # Panel A: Explicit zero-overlap annotations with subtle leader lines for the dense 0.71-0.75 cluster
    offsets = {
        "India": (-0.004, -0.025, "right", False),
        "United States of America": (0.003, 0.015, "left", False),
        "Mexico": (0.003, 0.02, "left", False),
        "Indonesia": (0.003, 0.015, "left", False),
        "United Kingdom": (0.003, 0.012, "left", False),
        "Germany": (-0.0035, 0.012, "right", False),
        "Sweden": (-0.0035, 0.005, "right", False),
        "Türkiye": (-0.014, 0.085, "right", True),
        "Hungary": (-0.016, -0.055, "right", True),
        "Brazil": (-0.008, -0.145, "center", True),
    }

    for r in cp.itertuples(index=False):
        is_ind = r.country_name == "India"
        is_west = r.country_name in ("Sweden", "Germany", "United Kingdom")
        col = CRIMSON if is_ind else (TEAL if is_west else NAVY)
        sz = 115 if is_ind else 65
        ax1.scatter(r.conf_v16, r.sd_v16, s=sz, color=col, edgecolor="white", linewidth=0.9, zorder=5)
        dx, dy, ha, use_arrow = offsets.get(r.country_name, (0.003, 0.015, "left", False))
        nm = r.country_name.replace("United States of America", "USA").replace("United Kingdom", "UK")
        lbl = f"{nm} ({r.sd_v16:.2f})"
        if use_arrow:
            ax1.annotate(lbl, xy=(r.conf_v16, r.sd_v16), xytext=(r.conf_v16 + dx, r.sd_v16 + dy),
                         fontsize=7.8, color=col, ha=ha, va="center",
                         arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.85))
        else:
            ax1.text(r.conf_v16 + dx, r.sd_v16 + dy, lbl, fontsize=7.9,
                     fontweight="bold" if is_ind else "normal", color=col, ha=ha, va="center")

    ax1.set_title("A. Confidence\u2013Polarization Paradox Across 10 Polities (v16)", color=NAVY, pad=10)
    ax1.set_xlabel("Mean Self-Reported Expert Confidence (*_conf, 0\u20131)")
    ax1.set_ylabel("Mean 2025 Inter-Coder Std. Dev. (4 Core Indicators)")
    ax1.set_xlim(0.798, 0.916)
    ax1.set_ylim(0.0, 1.24)
    ax1.grid(True, linestyle="--", alpha=0.45, color=GRID_C)
    ax1.text(0.03, 0.05, "India polarization (1.11) is 10.9\u00d7 Sweden (0.10)\nand 4.9\u00d7 Germany (0.23) at identical ~0.89 confidence",
             transform=ax1.transAxes, fontsize=7.7, color=CRIMSON, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=CRIMSON, alpha=0.96))

    # Panel B: Raise ylim to 0.89 so legend sits cleanly above bars, arrow lands above 0.103 label
    x = np.arange(len(sd))
    cols_bar = [CRIMSON if v > 0.50 else TEAL for v in sd["median_dci_sd"]]
    bars = ax2.bar(x, sd["median_dci_sd"], color=cols_bar, width=0.58, label="Global Median v2xdl_delib_sd (Official CSV)")
    ax2.plot(x, sd["median_ldi_sd_ref"], color=NAVY, linewidth=2.0, marker="o", markersize=5, label="Reference: Global Median LDI SD (v2x_libdem_sd)")
    ax2.axhline(0.50, color="#1E293B", linestyle="--", linewidth=1.0)
    ax2.text(6.55, 0.515, "Popoviciu max (0.50)", ha="center", va="bottom", fontsize=7.3, color="#1E293B", fontweight="bold")

    for bar, r in zip(bars, sd.itertuples(index=False)):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.015,
                 f"{r.median_dci_sd:.3f}\n({int(r.n_sd_gt_050)}/{int(r.n_countries_sd)})",
                 ha="center", va="bottom", fontsize=7.1,
                 fontweight="bold", color=CRIMSON if r.median_dci_sd > 0.50 else TEAL)

    ax2.set_xticks(x)
    ax2.set_xticklabels([f"{r.dataset_version}\n(DR {int(r.report_year)})" for r in sd.itertuples(index=False)], fontsize=7.8)
    ax2.set_ylabel("Published Standard Deviation (on [0, 1] Index)")
    ax2.set_ylim(0, 0.89)
    ax2.set_title("B. 6-Year Corrupted DCI Standard Deviation in Official CSVs", color=NAVY, pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color=GRID_C)
    ax2.set_axisbelow(True)
    ax2.text(2.5, 0.755, "All historical years (v9\u2013v14): 113,523 / 113,523 cells > 0.50 (100%)",
             ha="center", fontsize=7.3, fontweight="bold", color=CRIMSON,
             bbox=dict(boxstyle="round,pad=0.22", fc="#FEF2F2", ec=CRIMSON, alpha=0.92))
    ax2.annotate("Silently fixed in v15\nwith zero errata", xy=(6.0, 0.195), xytext=(6.25, 0.37),
                 ha="center", arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2), fontsize=7.8, color=TEAL, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.26", fc="white", ec=TEAL, alpha=0.96))
    ax2.legend(loc="upper center", ncol=1, fontsize=7.5, frameon=True, facecolor="white", framealpha=0.96)

    fig.suptitle("Cross-National Coder Polarization (v16) & The Six-Year Undetected CSV Standard Deviation Bug (v9\u2013v14)",
                 fontsize=11.9, fontweight="bold", color=NAVY, y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.945])
    out = IMG_DIR / "wp3_fig5_conf_polarization_and_sd_bug.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def fig6_rhetoric_and_defect_timeline():
    rs = pd.read_csv(WP3 / "dr_2017_2026_rhetoric_and_structure.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.1), dpi=300, gridspec_kw={"width_ratios": [1.1, 1.05]})

    yrs = rs["report_year"].values
    ax1.axvspan(2016.6, 2017.5, color="#E2E8F0", alpha=0.45)
    ax1.axvspan(2017.5, 2022.5, color="#FEF3C7", alpha=0.35)
    ax1.axvspan(2022.5, 2024.5, color="#FED7AA", alpha=0.35)
    ax1.axvspan(2024.5, 2026.4, color="#FECACA", alpha=0.35)

    ax1.plot(yrs, rs["alarm_per_10k_words"], color=CRIMSON, linewidth=2.4, marker="o", markersize=5.5,
             label="Alarmist Lexicon (per 10,000 words)")
    ax1.plot(yrs, rs["uncertainty_per_10k_words"], color=NAVY, linewidth=2.1, linestyle="--", marker="s", markersize=4.8,
             label="Statistical Uncertainty Lexicon (per 10,000 words)")

    for yv, av, rv in zip(yrs, rs["alarm_per_10k_words"], rs["alarm_to_uncertainty_ratio"]):
        if yv in (2017, 2020, 2022, 2025, 2026):
            ax1.text(yv, av + 4.5, f"{av:.0f}\n({rv:.1f}\u00d7)", ha="center", va="bottom",
                     fontsize=7.3, fontweight="bold", color=CRIMSON)

    ax1.text(2017.05, 155, "Stage 0\nNone", ha="center", fontsize=6.9, color=SLATE, fontweight="bold")
    ax1.text(2020.0, 155, "Stage 1a: 'do not necessarily\nreflect Project/Steering'", ha="center", fontsize=6.9, color="#92400E", fontweight="bold")
    ax1.text(2023.5, 155, "Stage 1b:\n'do not reflect'", ha="center", fontsize=6.9, color="#9A3412", fontweight="bold")
    ax1.text(2025.45, 155, "Stage 2: Distanced\nfrom Institute", ha="center", fontsize=6.7, color=CRIMSON, fontweight="bold")
    if "alarm_eval_body_per_10k_words" in rs.columns:
        ax1.plot(yrs, rs["alarm_eval_body_per_10k_words"], color=AMBER, linewidth=1.7, linestyle="-.", marker="^", markersize=4.0,
                 label="Header-Stripped Evaluative Only (3.09\u00d7, ex-autocratiz*)")

    ax1.set_xticks(yrs)
    ax1.set_xticklabels([str(y) for y in yrs], rotation=0, fontsize=8)
    ax1.set_xlim(2016.6, 2026.55)
    ax1.set_ylim(0, 174)
    ax1.set_xlabel("V-Dem Democracy Report Edition")
    ax1.set_ylabel("Term Frequency per 10,000 Words")
    ax1.set_title("A. Rhetorical Escalation & Institutional Distancing (2017\u20132026)", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.45, color=GRID_C)
    ax1.legend(loc="upper left", bbox_to_anchor=(0.0, 0.87), fontsize=7.1, frameon=True, facecolor="white", framealpha=0.96)

    sub_url_row = [int(v > 0) for v in rs["urls_substack_partisan_tracker"]] if "urls_substack_partisan_tracker" in rs.columns else [0, 0, 0, 0, 1, 0, 0, 1, 0, 1]
    categories = [
        "Corrupted DCI SD (0.60\u20130.67)",
        "69 vs. 71 LDI Diagram Bug",
        "Major Table / Math / Copy Error",
        "Indian Legal / Factual Error",
        "Substack / Tracker Citations",
        "Methodology Sec. Dropped",
        "4-of-5 Co-PI Public Dissent",
    ]
    mat = np.array([
        [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
        [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
        [1, 1, 1, 1, 0, 1, 1, 1, 1, 1],
        [0, 1, 0, 0, 1, 0, 0, 1, 0, 0],
        sub_url_row,
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
    ])

    ny, nx = mat.shape
    ax2.set_xlim(-0.5, nx - 0.5)
    ax2.set_ylim(ny - 0.5, -0.5)
    for r in range(ny):
        for c in range(nx):
            v = mat[r, c]
            if v == 1:
                fc = NAVY if r == 6 else CRIMSON
                sym = "D" if r == 6 else "\u2715"
                rect = mpatches.Rectangle((c - 0.44, r - 0.40), 0.88, 0.80, facecolor=fc, edgecolor="white", lw=1.2)
                ax2.add_patch(rect)
                ax2.text(c, r, sym, ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
            else:
                rect = mpatches.Rectangle((c - 0.44, r - 0.40), 0.88, 0.80, facecolor="#F1F5F9", edgecolor="white", lw=1.0)
                ax2.add_patch(rect)

    ax2.set_xticks(range(nx))
    ax2.set_xticklabels([str(y)[2:] for y in range(2017, 2027)], fontweight="bold")
    ax2.set_yticks(range(ny))
    ax2.set_yticklabels(categories, fontsize=8.0)
    ax2.set_xlabel("Democracy Report Edition ('17 \u2013 '26)")
    ax2.set_title("B. Ten-Year Forensic Audit Matrix (DR 2017\u20132026)", color=NAVY, pad=10)
    leg_m = [
        mpatches.Patch(color=CRIMSON, label="\u2715 Verified Defect / Editorial Drift"),
        mpatches.Patch(color=NAVY, label="D = Formal 4-of-5 Co-PI Dissent"),
    ]
    ax2.legend(handles=leg_m, loc="lower left", bbox_to_anchor=(0.0, -0.22), ncol=2, fontsize=7.4, frameon=False)

    fig.suptitle("From Academic Index to Advocacy Megaphone: Ten Years of V-Dem Democracy Reports (2017\u20132026)",
                 fontsize=12.0, fontweight="bold", color=NAVY, y=0.985)
    fig.tight_layout(rect=[0, 0.03, 1, 0.945])
    out = IMG_DIR / "wp3_fig6_rhetoric_and_defect_timeline.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


def main():
    print("=" * 78)
    print("WP3 PHASE 3B-1: REGENERATING ALL 6 POLISHED 300-DPI FIGURES")
    print("=" * 78)
    fig1_global_retroactive_drift()
    fig2_row_rewrites_and_india()
    fig3_copi_sensitivity_dashboard()
    fig4_global_coder_neff_and_bridges()
    fig5_conf_polarization_and_sd_bug()
    fig6_rhetoric_and_defect_timeline()
    print("All 6 polished figures saved to images/.")


if __name__ == "__main__":
    main()
