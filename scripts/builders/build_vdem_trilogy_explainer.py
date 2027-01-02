#!/usr/bin/env python3
"""
V-Dem Audit Trilogy — 8-Page Visual Explainer for Non-Experts (WhatsApp / Public Share)
Synthesizes White Papers I, II & III + Global Rank Sensitivity Diagnostic.

Aesthetic: Warm-cream editorial palette (#f8f5ee / #fbf9f5), slate-navy (#1b365d),
terracotta (#b4532a), forest green (#2f5d46), muted amber (#b45309).

Usage (macOS / Linux):
    python3 build_vdem_trilogy_explainer.py
"""
from __future__ import annotations

import base64
import io
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT_HTML = REPO / "releases" / "VDem_India_Trilogy_Visual_Explainer_8pp.html"
OUT_PDF = REPO / "releases" / "VDem_India_Trilogy_Visual_Explainer_8pp.pdf"

# Warm-cream editorial palette
CREAM = "#f8f5ee"
CARD_BG = "#fbf9f5"
NAVY = "#1b365d"
TERRA = "#b4532a"
CRIMSON = "#991b1b"
FOREST = "#2f5d46"
AMBER = "#b45309"
SLATE = "#64748b"
LIGHT_NAVY = "#8fa8c8"
LIGHT_TERRA = "#e2bfb0"
BORDER = "#e2dacb"
TEXT = "#1f2937"
MUTED = "#4b5563"


def encode_fig(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=175, bbox_inches="tight", facecolor=CARD_BG, pad_inches=0.18)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def style_ax(ax) -> None:
    ax.set_facecolor(CARD_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors=TEXT, labelsize=8.6)


def chart_p1_paradox() -> str:
    """Page 1 Hero: V-Dem's own 2025 official ratings for India vs the Drag Cluster."""
    fig, ax = plt.subplots(figsize=(9.2, 4.35), facecolor=CARD_BG)
    style_ax(ax)

    labels = [
        "Voter Rolls (v2elrgstry)",
        "Opposition Autonomy (v2psoppaut)",
        "Free & Fair Elections (v2elfrfair)",
        "Exec. Respects Constitution (v2exrescon)",
        "High Court Independence (v2juhcind)",
        "Media Censorship (v2mecenefm)",
        "CSO Repression (v2csreprss)",
        "Impartial Public Admin (v2clrspct)",
    ]
    osp = [3.41, 3.46, 2.91, 2.49, 2.34, 1.57, 1.25, 0.78]
    ords = ["4/4", "4/4", "3/4", "3/4", "3/4", "2/4", "1/4", "1/4"]
    cols = [FOREST, FOREST, NAVY, NAVY, NAVY, AMBER, TERRA, CRIMSON]

    y = np.arange(len(labels))
    bars = ax.barh(y, osp, height=0.62, color=cols)
    ax.axvline(2.0, color=SLATE, linestyle="--", linewidth=1.1, alpha=0.85)
    ax.text(2.04, 7.35, "Scale Midpoint (2.0)", fontsize=8.2, color=SLATE)

    for bar, val, o in zip(bars, osp, ords):
        ax.text(val + 0.06, bar.get_y() + bar.get_height() / 2,
                f"Official {o}  ({val:.2f})", va="center", fontsize=8.8, fontweight="bold", color=TEXT)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.0, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 4.55)
    ax.set_xlabel("V-Dem v16 Official Original-Scale Score (*_osp, 0 = Worst to 4 = Best)", fontsize=8.8, color=MUTED)
    ax.set_title("THE CORE PARADOX: Official v16 Ratings Give India 3/4 to 4/4 on Elections & Courts — Yet Rank It #106 Autocracy",
                 fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def chart_p2_tie_and_cliff() -> str:
    """Page 2: 28-Rank Statistical Tie Band + Multiplying Report Card Cliff."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.55), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.22, 1.0]})
    style_ax(ax1)
    style_ax(ax2)

    peers = [
        ("#86 Nigeria (ED)", 0.505, 0.436, 0.554, FOREST),
        ("#92 Sierra Leone", 0.471, 0.412, 0.523, NAVY),
        ("#93 Mexico", 0.469, 0.418, 0.525, NAVY),
        ("#95 Indonesia", 0.462, 0.405, 0.521, NAVY),
        ("#99 Hungary", 0.421, 0.362, 0.463, NAVY),
        ("#104 Philippines", 0.392, 0.343, 0.431, NAVY),
        ("#106 INDIA", 0.377, 0.333, 0.422, TERRA),
        ("#107 Iraq", 0.369, 0.327, 0.417, NAVY),
        ("#113 El Salvador", 0.321, 0.282, 0.357, NAVY),
        ("#119 Serbia", 0.300, 0.272, 0.336, NAVY),
    ]
    ax1.axvspan(0.333, 0.422, color=LIGHT_TERRA, alpha=0.45, label="India 68% band [0.333–0.422]")
    ax1.axvline(0.50, color=FOREST, linestyle="--", linewidth=1.2, label="0.50 Democracy cutoff")

    y1 = np.arange(len(peers))
    for i, (name, est, lo, hi, col) in enumerate(peers):
        lw = 2.8 if "INDIA" in name else 1.7
        ms = 7.0 if "INDIA" in name else 4.6
        ax1.errorbar(est, i, xerr=[[est - lo], [hi - est]], fmt="o", color=col,
                     ecolor=col, elinewidth=lw, capsize=3.2, markersize=ms, zorder=4)

    ax1.set_yticks(y1)
    ax1.set_yticklabels([p[0] for p in peers], fontsize=8.4)
    for lbl in ax1.get_yticklabels():
        if "INDIA" in lbl.get_text():
            lbl.set_fontweight("bold")
            lbl.set_color(TERRA)
    ax1.invert_yaxis()
    ax1.set_xlim(0.25, 0.59)
    ax1.set_xlabel("2025 Electoral Democracy Score (68% HPD)", fontsize=8.5, color=MUTED)
    ax1.set_title("A. 25 Countries Overlap India's Band (#92–#119)", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.legend(loc="lower right", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=7.6)

    specs = [
        "Equal 5-Pillar\nAverage",
        "V-Dem Additive\n(v2x_api)",
        "Official Blended\n(v2x_polyarchy)",
        "Multiplicative\nHalf (v2x_mpi)",
        "Linear Liberal\n(No ^1.585)",
        "Official Liberal\n(v2x_libdem)",
    ]
    vals = [0.707, 0.631, 0.377, 0.123, 0.476, 0.260]
    cols = [FOREST, NAVY, TERRA, CRIMSON, LIGHT_NAVY, "#7c2d12"]
    y2 = np.arange(len(specs))
    bars = ax2.barh(y2, vals, height=0.58, color=cols)
    ax2.axvline(0.50, color=TERRA, linestyle="--", linewidth=1.3)
    ax2.text(0.51, 5.45, "0.50 cutoff", fontsize=8.0, color=TERRA, fontweight="bold")
    for bar, v in zip(bars, vals):
        ax2.text(v + 0.015, bar.get_y() + bar.get_height() / 2, f"{v:.3f}",
                 va="center", fontsize=8.6, fontweight="bold", color=TEXT)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(specs, fontsize=8.2)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 0.86)
    ax2.set_xlabel("India 2025 Score (0–1 Scale)", fontsize=8.5, color=MUTED)
    ax2.set_title("B. Multiplying Pulls Score Below 0.50", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=8)

    fig.tight_layout(w_pad=2.0)
    return encode_fig(fig)


def chart_p3_panel_and_votes() -> str:
    """Page 3: Shrinking India Panel + Raw 0-4 Vote Polarization."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.45), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.0, 1.25]})
    style_ax(ax1)
    style_ax(ax2)

    yrs = np.arange(2010, 2026)
    tot = np.array([39, 39, 39, 35, 35, 32, 32, 32, 32, 29, 29, 28, 27, 23, 21, 16])
    hc = np.array([18, 18, 18, 16, 16, 13, 13, 13, 13, 11, 12, 11, 11, 9, 8, 5])

    ax1.fill_between(yrs, tot, color="#dbe4ef", alpha=0.75)
    ax1.plot(yrs, tot, color=NAVY, marker="o", linewidth=2.3, markersize=4.8, label="All active India coders")
    ax1.plot(yrs, hc, color=TERRA, marker="s", linewidth=2.2, markersize=4.6, label="High Court panel (*_nr)")
    ax1.axhline(5, color=CRIMSON, linestyle=":", linewidth=1.3, label="5-coder minimum floor")
    for yr, val in [(2012, 39), (2014, 35), (2025, 16)]:
        ax1.annotate(str(val), (yr, val), textcoords="offset points", xytext=(0, 7),
                     ha="center", fontsize=8.6, fontweight="bold", color=NAVY)
    ax1.annotate("5", (2025, 5), textcoords="offset points", xytext=(0, 7),
                 ha="center", fontsize=8.6, fontweight="bold", color=TERRA)
    ax1.set_ylim(0, 46)
    ax1.set_xticks([2010, 2013, 2016, 2019, 2022, 2025])
    ax1.set_ylabel("Unique Active Coders (v16)", fontsize=8.5, color=MUTED)
    ax1.set_title("A. India's Shrinking Expert Room", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.legend(loc="lower left", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=7.6)

    items = [
        "2024 Elections\n(n=14)",
        "2025 Media Cens.\n(n=8)",
        "2025 EMB Auton.\n(n=11)",
        "2025 High Court\n(n=5)",
        "2025 Transp. Laws\n(n=5)",
    ]
    counts = np.array([
        [2, 1, 2, 5, 4],
        [2, 2, 2, 2, 0],
        [3, 4, 2, 1, 1],
        [1, 1, 1, 2, 0],
        [0, 2, 2, 0, 1],
    ], dtype=float)
    pcts = counts / counts.sum(axis=1, keepdims=True) * 100.0
    score_cols = [CRIMSON, TERRA, "#e5b869", LIGHT_NAVY, FOREST]
    score_lbls = ["0 (Worst)", "1", "2", "3", "4 (Best)"]

    y2 = np.arange(len(items))
    left = np.zeros(len(items))
    for k in range(5):
        ax2.barh(y2, pcts[:, k], left=left, height=0.58, color=score_cols[k], label=score_lbls[k])
        for i in range(len(items)):
            if counts[i, k] > 0:
                tc = "white" if k in (0, 1, 4) else TEXT
                ax2.text(left[i] + pcts[i, k] / 2, i, f"{int(counts[i, k])}",
                         ha="center", va="center", fontsize=8.8, fontweight="bold", color=tc)
        left += pcts[:, k]

    ax2.set_yticks(y2)
    ax2.set_yticklabels(items, fontsize=8.4)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Active India Experts (%) — Numbers = Coder Count", fontsize=8.3, color=MUTED)
    ax2.set_title("B. Zero Consensus: Votes Span the Full 0–4 Scale", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=5, frameon=False, fontsize=7.8)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def chart_p4_silo_and_neff() -> str:
    """Page 4: Global Kish N_eff Collapse + Cross-Regional Bridge Silos."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.45), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.05, 1.15]})
    style_ax(ax1)
    style_ax(ax2)

    inds = ["High Court\n(n=179)", "Media Cens.\n(n=179)", "Transp. Laws\n(n=179)", "EMB Auton.\n(n=179)", "2024 Elect.\n(n=59)"]
    nom = [48.0, 36.9, 40.8, 34.6, 10.2]
    kish5 = [92.2, 86.6, 83.8, 77.1, 50.8]
    kish3 = [30.2, 26.3, 27.4, 18.4, 0.0]

    y1 = np.arange(len(inds))
    h = 0.35
    ax1.barh(y1 - h / 2, nom, height=h, color="#94a3b8", label="Nominal nr < 5")
    ax1.barh(y1 + h / 2, kish5, height=h, color=AMBER, label="Kish N_eff < 5")
    ax1.barh(y1 + h / 2, kish3, height=h, color=CRIMSON, label="Kish N_eff <= 3 ('Do Not Use')")
    for i, k5 in enumerate(kish5):
        ax1.text(k5 + 1.4, i + h / 2, f"{k5:.1f}%", va="center", fontsize=8.3, fontweight="bold", color=TEXT)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(inds, fontsize=8.4)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 114)
    ax1.set_xlabel("% of Coded Countries in v16", fontsize=8.4, color=MUTED)
    ax1.set_title("A. Empty Jury: 92% Fail 5-Coder Target", fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.18), ncol=2, frameon=False, fontsize=7.6)

    ctrys = ["USA", "France", "Italy", "China", "Germany", "UK", "Indonesia", "Brazil", "Mexico", "S. Korea", "Canada", "INDIA"]
    b_pct = [52.2, 36.4, 30.8, 25.0, 18.8, 14.3, 8.3, 6.5, 4.8, 0.0, 0.0, 0.0]
    b_col = [FOREST if c in ("USA", "France", "Italy", "Germany", "UK")
             else (CRIMSON if c == "INDIA" else (TERRA if p == 0 else NAVY))
             for c, p in zip(ctrys, b_pct)]

    y2 = np.arange(len(ctrys))
    ax2.barh(y2, b_pct, height=0.62, color=b_col)
    for i, (c, p) in enumerate(zip(ctrys, b_pct)):
        lbl = f"{p:.1f}% (0/21)" if c == "INDIA" else f"{p:.1f}%"
        tc = CRIMSON if c == "INDIA" else TEXT
        ax2.text(p + 1.0, i, lbl, va="center", fontsize=8.1, fontweight="bold" if c == "INDIA" else "normal", color=tc)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(ctrys, fontsize=8.4)
    for lbl in ax2.get_yticklabels():
        if lbl.get_text() == "INDIA":
            lbl.set_fontweight("bold")
            lbl.set_color(CRIMSON)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 66)
    ax2.set_xlabel("Active 2024–25 Coders Bridging Outside Home Region (%)", fontsize=8.3, color=MUTED)
    ax2.set_title("B. Calibration Walls: India = 0% Cross-Region", fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def chart_p5_scale_and_benchmarks() -> str:
    """Page 5: Population-Scale Placebo Proof + V-Dem vs External Benchmarks (2013-2024)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.35), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.05, 1.15]})
    style_ax(ax1)
    style_ax(ax2)

    vars_p = [
        "Electoral Violence\n(Absolute: '0 deaths')",
        "Gov. Intimidation\n(Absolute: '1-2 branches')",
        "Electoral Democracy\n(Headline EDI spillover)",
        "Voting Irregularities\n(Absolute/hybrid)",
        "Vote Buying [PLACEBO]\n(Proportional: '% voters')",
    ]
    r_abs = [0.493, 0.317, 0.314, 0.279, 0.190]
    p_txt = ["r = -0.493 (p<0.0001)", "r = -0.317 (p=0.0054)", "r = -0.314 (p=0.0027)",
             "r = -0.279 (p=0.0037)", "r = -0.190 (p=0.068 n.s.)"]
    c_p = [CRIMSON, TERRA, NAVY, AMBER, FOREST]

    y1 = np.arange(len(vars_p))
    ax1.barh(y1, r_abs, height=0.58, color=c_p)
    for i, (val, pt) in enumerate(zip(r_abs, p_txt)):
        ax1.text(val + 0.015, i, pt, va="center", fontsize=7.9,
                 fontweight="bold" if i in (0, 4) else "normal",
                 color=CRIMSON if i == 0 else (FOREST if i == 4 else TEXT))
    ax1.set_yticks(y1)
    ax1.set_yticklabels(vars_p, fontsize=8.1)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 0.88)
    ax1.set_xlabel("Strength of Negative Population Penalty |partial r|", fontsize=8.2, color=MUTED)
    ax1.set_title("A. Placebo Proof: Absolute Wording Penalizes Scale", fontsize=8.9, fontweight="bold", color=NAVY, loc="left", pad=10)

    b_lbls = [
        "WB Gov. Effectiveness\n(+0.464 surged)",
        "WB Regulatory Quality\n(+0.276 improved)",
        "WB Corruption Control\n(+0.176 improved)",
        "WB Rule of Law\n(+0.077 improved)",
        "TI CPI Score\n(+2.0 pts improved)",
        "V-Dem Rule of Law\n(-31.8% plunge)",
        "V-Dem Polyarchy EDI\n(-41.4% plunge)",
    ]
    scale_pct = [9.28, 5.52, 3.52, 1.54, 2.00, -19.20, -26.90]
    b_cols = [FOREST if v > 0 else CRIMSON for v in scale_pct]
    y2 = np.arange(len(b_lbls))
    ax2.barh(y2, scale_pct, height=0.58, color=b_cols)
    ax2.axvline(0, color=TEXT, linewidth=1.0)
    for i, v in enumerate(scale_pct):
        if v > 0:
            ax2.text(v + 0.7, i, f"+{v:.1f}%", va="center", fontsize=8.0, fontweight="bold", color=FOREST)
        else:
            ax2.text(v - 0.7, i, f"{v:.1f}%", va="center", ha="right", fontsize=8.0, fontweight="bold", color=CRIMSON)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(b_lbls, fontsize=8.0)
    ax2.invert_yaxis()
    ax2.set_xlim(-36, 18)
    ax2.set_xlabel("2013→2024 Shift as % of Each Index's Full Scale", fontsize=8.2, color=MUTED)
    ax2.set_title("B. Same CSV, Opposite Direction (India 2013–24)", fontsize=8.6, fontweight="bold", color=NAVY, loc="left", pad=10)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def chart_p6_drift_and_rewrites() -> str:
    """Page 6: Global Asymmetric Retroactive Drift + India's Rewritten History."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.35), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.15, 1.05]})
    style_ax(ax1)
    style_ax(ax2)

    groups = [
        "Top-15 Populous\n(14 of 15)",
        "Sub-Saharan Africa\n(n=51)",
        "MENA\n(n=21)",
        "E. Europe & C. Asia\n(n=30)",
        "Latin America\n(n=25)",
        "Asia & Pacific\n(n=28)",
        "W. Europe & N. Am.\n(n=24 — Symmetric)",
    ]
    pcts = [93.3, 88.2, 85.7, 80.0, 72.0, 67.9, 50.0]
    cols = [CRIMSON, TERRA, TERRA, AMBER, AMBER, NAVY, FOREST]

    y1 = np.arange(len(groups))
    ax1.barh(y1, pcts, height=0.60, color=cols)
    ax1.axvline(50.0, color=FOREST, linestyle="--", linewidth=1.2)
    for i, v in enumerate(pcts):
        ax1.text(v + 1.3, i, f"{v:.1f}%", va="center", fontsize=8.3,
                 fontweight="bold", color=FOREST if v == 50.0 else TEXT)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(groups, fontsize=8.0)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 109)
    ax1.set_xlabel("Countries Revised Net Downward (v16 vs. Fixed v10)", fontsize=8.2, color=MUTED)
    ax1.set_title("A. Symmetric West vs. Downward Global South", fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=8)

    yrs = np.array([2000, 2002, 2004, 2006, 2008, 2010, 2012, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2022, 2024])
    delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.060, -0.051, -0.074, -0.104, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])
    ax2.axhline(0.0, color=TEXT, linewidth=1.0, linestyle="--")
    ax2.fill_between(yrs, delta, 0, color=LIGHT_TERRA, alpha=0.55)
    ax2.plot(yrs, delta, color=CRIMSON, marker="o", linewidth=2.2, markersize=4.6)
    ax2.annotate("2016 trough:\n-0.124 vs. v7.0", xy=(2016, -0.124), xytext=(2004.5, -0.118),
                 fontsize=8.1, fontweight="bold", color=CRIMSON,
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1))
    ax2.text(2000.8, -0.008, "Zero upward years (25/25 down)", fontsize=8.0, color=NAVY, fontweight="bold")
    ax2.set_ylim(-0.14, 0.015)
    ax2.set_xticks([2000, 2005, 2010, 2015, 2020, 2024])
    ax2.set_ylabel("India EDI Revision (v16 − Earliest)", fontsize=8.2, color=MUTED)
    ax2.set_xlabel("Fixed Historical Calendar Year", fontsize=8.2, color=MUTED)
    ax2.set_title("B. India's Past Keeps Shrinking (2000–2024)", fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=8)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def chart_p7_copi_and_qa() -> str:
    """Page 7: Co-PI Dissent Replication (68% vs 95%) & 6.11x Alarmism Surge (v1.4.0)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.35), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.05, 1.1]})
    style_ax(ax1)
    style_ax(ax2)

    cats = ["LDI\n10-yr", "EDI\n10-yr", "Clean El.\n10-yr", "LDI\n1-yr", "EDI\n1-yr"]
    d68 = [52, 51, 23, 3, 4]
    d95 = [24, 22, 12, 0, 2]
    x = np.arange(len(cats))
    w = 0.36
    ax1.bar(x - w / 2, d68, width=w, color=TERRA, label="Report rule (68% HPD)")
    ax1.bar(x + w / 2, d95, width=w, color=NAVY, label="Academic standard (95% CI)")
    for i, (a, b) in enumerate(zip(d68, d95)):
        ax1.text(i - w / 2, a + 1.3, str(a), ha="center", fontsize=8.2, fontweight="bold", color=TERRA)
        ax1.text(i + w / 2, b + 1.3, str(b), ha="center", fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.2)
    ax1.set_ylim(0, 62)
    ax1.set_ylabel("Declining Nations (of 179)", fontsize=8.3, color=MUTED)
    ax1.set_title("A. Co-PI Check: 95% Standard Halves Declines", fontsize=8.9, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax1.legend(loc="upper right", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=7.6)

    dr_yrs = np.arange(2017, 2027)
    alarm = [18.4, 21.3, 34.9, 66.2, 49.2, 80.4, 68.6, 69.2, 112.3, 97.9]
    uncert = [7.6, 8.2, 7.6, 15.3, 11.1, 6.9, 8.8, 12.5, 10.2, 8.3]
    ax2.plot(dr_yrs, alarm, color=CRIMSON, marker="o", linewidth=2.4, markersize=5.0, label="Alarmist words / 10k")
    ax2.plot(dr_yrs, uncert, color=NAVY, linestyle="--", marker="s", linewidth=2.0, markersize=4.4, label="Uncertainty words / 10k")
    ax2.axvspan(2024.5, 2026.3, color=LIGHT_TERRA, alpha=0.4)
    ax2.text(2025.4, 126, "Stage 2 Split\n(Distanced from\nV-Dem Institute)", ha="center", fontsize=7.3, color=CRIMSON, fontweight="bold")
    ax2.annotate("6.11× surge", xy=(2025, 112.3), xytext=(2020.8, 118),
                 fontsize=8.2, fontweight="bold", color=CRIMSON,
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1))
    ax2.set_xticks(dr_yrs)
    ax2.set_xticklabels([f"'{str(y)[2:]}" for y in dr_yrs], fontsize=8.1)
    ax2.set_ylim(0, 148)
    ax2.set_ylabel("Terms per 10,000 Words", fontsize=8.3, color=MUTED)
    ax2.set_xlabel("V-Dem Annual Democracy Report Edition", fontsize=8.2, color=MUTED)
    ax2.set_title("B. Rhetoric Surged 6.11× While Uncertainty Stayed Flat", fontsize=8.8, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax2.legend(loc="upper left", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=7.5)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def chart_p8_popoviciu_and_india_effect() -> str:
    """Page 8 Visual Summary: Two Instant Proof Graphics (India Effect + 6-Year Impossible SD Bug)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 2.55), facecolor=CARD_BG,
                                   gridspec_kw={"width_ratios": [1.0, 1.15]})
    style_ax(ax1)
    style_ax(ax2)

    # Panel A: India drives 63.1% of global democratic population drop (2012-2025)
    lbls = ["All 179 Nations\n(-25.7 pp drop)", "Excluding India\n(-9.5 pp drop)"]
    vals = [25.74, 9.51]
    ax1.barh(lbls, vals, height=0.52, color=[CRIMSON, NAVY])
    ax1.text(25.74 + 0.6, 0, "India = 63.1%\nof headline!", va="center", fontsize=8.2, fontweight="bold", color=CRIMSON)
    ax1.text(9.51 + 0.6, 1, "-9.51 pp", va="center", fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 38)
    ax1.set_xlabel("Drop in Global Pop. Share in Democracies (pp)", fontsize=8.0, color=MUTED)
    ax1.set_title("A. One Country Drives 63% of Global Headline", fontsize=9.1, fontweight="bold", color=NAVY, loc="left", pad=6)

    # Panel B: 6-Year Impossible Popoviciu SD Bug (v9-v14 vs v15-v16)
    vers = ["v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16"]
    sds = [0.632, 0.633, 0.633, 0.633, 0.633, 0.632, 0.103, 0.104]
    cols = [CRIMSON] * 6 + [FOREST] * 2
    ax2.bar(vers, sds, width=0.58, color=cols)
    ax2.axhline(0.50, color=TEXT, linestyle="--", linewidth=1.2)
    ax2.text(5.55, 0.525, "Math ceiling (0.50)", fontsize=7.8, fontweight="bold", color=TEXT)
    ax2.text(2.5, 0.665, "6 years impossible (179/179 nations)", ha="center", fontsize=7.8, fontweight="bold", color=CRIMSON)
    ax2.text(6.5, 0.14, "Fixed\n(0 errata)", ha="center", fontsize=7.6, fontweight="bold", color=FOREST)
    ax2.set_ylim(0, 0.76)
    ax2.set_ylabel("Median DCI SD", fontsize=8.0, color=MUTED)
    ax2.set_title("B. 6-Year Impossible Error Bar Bug in Official CSVs", fontsize=9.1, fontweight="bold", color=NAVY, loc="left", pad=6)

    fig.tight_layout(w_pad=1.8)
    return encode_fig(fig)


def build_html(charts: dict[str, str]) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Why V-Dem's #106 India Ranking Should Be Questioned — 8-Page Visual Explainer</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 10mm 11mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: {CREAM};
    color: {TEXT};
    margin: 0;
    padding: 0;
    line-height: 1.44;
    font-size: 11.4px;
  }}
  .page {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 15px 18px 13px 18px;
    page-break-after: always;
    break-after: page;
  }}
  .page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}
  table.topbar {{
    width: 100%;
    border-collapse: collapse;
    border-bottom: 2.5px solid {NAVY};
    margin-bottom: 10px;
  }}
  table.topbar td {{
    padding: 0 0 6px 0;
    vertical-align: middle;
  }}
  .eyebrow {{
    font-size: 9.6px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: {TERRA};
  }}
  .badge {{
    display: inline-block;
    background: {NAVY};
    color: #ffffff;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }}
  h1 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 25px;
    line-height: 1.15;
    color: {NAVY};
    margin: 2px 0 8px 0;
  }}
  h2 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 20px;
    line-height: 1.18;
    color: {NAVY};
    margin: 2px 0 6px 0;
  }}
  .lead {{
    font-size: 12px;
    color: {MUTED};
    margin: 0 0 11px 0;
  }}
  table.cols {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 8px 0;
    margin: 9px -8px;
    table-layout: fixed;
  }}
  table.cols td {{
    vertical-align: top;
  }}
  .kpi {{
    background: {CREAM};
    border: 1px solid {BORDER};
    border-top: 3.5px solid {NAVY};
    border-radius: 6px;
    padding: 10px 8px;
    text-align: center;
  }}
  .kpi.terra {{ border-top-color: {TERRA}; }}
  .kpi.forest {{ border-top-color: {FOREST}; }}
  .kpi.amber {{ border-top-color: {AMBER}; }}
  .kpi .num {{
    font-family: Georgia, serif;
    font-size: 20px;
    font-weight: 700;
    color: {NAVY};
    line-height: 1.12;
  }}
  .kpi.terra .num {{ color: {TERRA}; }}
  .kpi.forest .num {{ color: {FOREST}; }}
  .kpi.amber .num {{ color: {AMBER}; }}
  .kpi .lbl {{
    font-size: 9.8px;
    color: {MUTED};
    margin-top: 4px;
  }}
  .chart-wrap {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 10px;
    margin: 8px 0 10px 0;
    text-align: center;
  }}
  .chart-wrap img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .card {{
    background: {CREAM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 10px 11px;
    font-size: 11px;
  }}
  .card .ctitle {{
    font-size: 10.6px;
    font-weight: 700;
    color: {NAVY};
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 5px;
  }}
  .card.terra-top {{ border-top: 3.5px solid {TERRA}; }}
  .card.navy-top {{ border-top: 3.5px solid {NAVY}; }}
  .card.forest-top {{ border-top: 3.5px solid {FOREST}; }}
  .card.amber-top {{ border-top: 3.5px solid {AMBER}; }}
  .callout {{
    background: {CREAM};
    border-left: 4px solid {TERRA};
    border-radius: 0 6px 6px 0;
    padding: 10px 12px;
    margin: 9px 0;
    font-size: 11.1px;
  }}
  .callout.forest {{ border-left-color: {FOREST}; }}
  .callout.navy {{ border-left-color: {NAVY}; background: #eef2f7; }}
  .callout strong {{ color: {NAVY}; }}
  .dark-banner {{
    background: {NAVY};
    color: #f8fafc;
    border-radius: 6px;
    padding: 10px 13px;
    font-size: 11.2px;
    margin-top: 9px;
  }}
  .dark-banner .tag {{
    display: inline-block;
    background: {TERRA};
    color: #ffffff;
    font-size: 9px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 3px;
    margin-right: 7px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }}
  ul.clean {{
    margin: 4px 0 0 0;
    padding-left: 16px;
  }}
  ul.clean li {{
    margin-bottom: 6px;
    font-size: 10.7px;
  }}
  .step-box {{
    background: {NAVY};
    color: #f8fafc;
    border-radius: 6px;
    padding: 9px 11px;
    font-size: 10.4px;
  }}
  .step-box .snum {{
    color: #fbbf24;
    font-weight: 700;
    font-size: 9.2px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 3px;
  }}
  table.footer {{
    width: 100%;
    border-collapse: collapse;
    border-top: 1px solid {BORDER};
    margin-top: 11px;
  }}
  table.footer td {{
    padding-top: 6px;
    font-size: 9px;
    color: {SLATE};
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER & THE CORE PARADOX ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">V-Dem Audit Trilogy &middot; Plain-Language Visual Guide</td>
    <td style="text-align:right;"><span class="badge">Page 1 of 8</span></td>
  </tr></table>

  <h1>Why V-Dem’s “#106 Autocracy” Tag for India Should Be Questioned</h1>
  <p class="lead">Headlines treat V-Dem’s ranking of India (#106 of 179; “Electoral Autocracy”) as a settled verdict. We audited all 36 official V-Dem datasets (23.9 GB, v5–v16), 824,711 raw coder records, and 10 Annual Democracy Reports (2017–2026). Here are the verified facts—in plain English.</p>

  <table class="cols"><tr>
    <td class="kpi terra">
      <div class="num">#106</div>
      <div class="lbl">Point rank (95% sensitivity span: <b>#92–#120</b>)</div>
    </td>
    <td class="kpi forest">
      <div class="num">1.00 / 0.996</div>
      <div class="lbl">Suffrage &amp; Elected Officials anchors (unmoved)</div>
    </td>
    <td class="kpi amber">
      <div class="num">25 of 25</div>
      <div class="lbl">India years (2000–24) revised downward</div>
    </td>
    <td class="kpi">
      <div class="num">4 of 5</div>
      <div class="lbl">V-Dem Co-PIs dissented in back pages</div>
    </td>
  </tr></table>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p1']}" alt="V-Dem India Core Paradox">
  </div>

  <table class="cols"><tr>
    <td class="card navy-top">
      <div class="ctitle">White Paper I (v16 Snapshot)</div>
      Audited 7 manuals, 406 MB Country-Year CSV &amp; 824k coder rows. Found 14 flaws: thin juries, selective exit, South Asian Silo, population penalty &amp; multiplicative cliff.
    </td>
    <td class="card terra-top">
      <div class="ctitle">White Paper II (v5–v16 History)</div>
      Audited 36 CSVs (23.9 GB). Proved 25/25 India years drifted downward silently inside error bands while factual voting anchors moved 0.000.
    </td>
    <td class="card forest-top">
      <div class="ctitle">White Paper III (179 Polities)</div>
      Scaled globally across 179 nations &amp; 10 Democracy Reports (372k tokens / 303k alpha words; 43 rules, 71 QA hits). Found regional drift asymmetry, 92% judicial N_eff collapse &amp; 6.11&times; alarmism surge.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Fair Boundary</span>
    Questioning a flawed measurement tool does <b>not</b> dismiss real, healthy debates about media, courts, or civil society in India. It insists on honest statistics before turning a small, divided survey into a headline verdict on 1.45 billion people.
  </div>

  <table class="footer"><tr>
    <td>Ajay Kumar &middot; mutursprache.de (ISSN 3056-6541) &middot; CC BY-SA 4.0</td>
    <td style="text-align:right;">Open Code &amp; Hashes: github.com/ruralhuman/vdem-v16-audit-india (v1.4.0)</td>
  </tr></table>
</section>

<!-- ==================== PAGE 2: FALSE PRECISION & FORMULA CLIFF ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 1 &middot; False Precision &amp; Index Math</td>
    <td style="text-align:right;"><span class="badge">Page 2 of 8</span></td>
  </tr></table>

  <h2>Is “Rank #106” a Sharp Verdict—or a Blurry 28-Rank Crowd?</h2>
  <p class="lead">Imagine 26 marathon runners crossing the line in a tight pack while the camera is out of focus—then printing “India finished 106th!” as an exact fact. Now multiply five exam decimals together so a 71% pass crashes to 13%.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p2']}" alt="28-Rank Tie Band and Formula Cliff">
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">25 Nations Tied With India</div>
      India’s 2025 score (<b>0.377</b>) has a 68% error band of <b>[0.333, 0.422]</b>, overlapping 25 countries from #92 Sierra Leone, #93 Mexico &amp; #95 Indonesia to #119 Serbia. Our 20,000-draw global simulation puts India’s 95% rank span at <b>#92–#120</b> (median #105).
    </td>
    <td class="card navy-top">
      <div class="ctitle">12 Nations Straddle the 0.50 Cliff</div>
      Three “Electoral Democracies” (#85 Fiji, #86 Nigeria, #87 Malaysia) have error bars dipping below 0.50, while nine “Autocracies” (#88–#96, incl. Mexico &amp; Indonesia) have error bars reaching above 0.50.
    </td>
    <td class="card forest-top">
      <div class="ctitle">Adding vs. Multiplying Math</div>
      Average India’s 5 pillars equally and India scores <b>0.707</b>; V-Dem’s own additive score is <b>0.631</b>—both well above 0.50. Multiplying decimals (MPI) crashes <b>-80.5%</b> below additive <code>v2x_api</code> to <b>0.123</b> (-75.1% vs. 2010 MPI 0.494), pulling the blend to 0.377.
    </td>
  </tr></table>

  <div class="callout navy">
    <strong>Crucial Fair Nuance (Rank vs. Label):</strong> Switching to simple addition does <em>not</em> rescue India’s relative rank (it stays #106–#107 because other mid-table nations also rise). What the multiplicative formula directly manufactures is India’s crossing below 0.50 into the binary <b>“Electoral Autocracy”</b> label—and V-Dem’s arbitrary <code>^1.585</code> exponent cascades that drop into Liberal Democracy (0.260 vs. linear 0.476).
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “If India’s own error bar ties 25 countries across 28 spots—and its additive score is 0.631—why is #106 ‘Autocracy’ treated like a laser-precise score?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #9 &amp; #12) &amp; Global Sensitivity Script (N=179, 20k draws)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 3: SHRINKING JURY, SELECTIVE EXIT & ZERO CONSENSUS ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 2 &middot; Who Is Actually Grading India?</td>
    <td style="text-align:right;"><span class="badge">Page 3 of 8</span></td>
  </tr></table>

  <h2>A Shrinking Panel, Selective Walkout, and Zero Expert Consensus</h2>
  <p class="lead">V-Dem is not a count of ballots or court rulings—it is an anonymous expert survey. When happy diners stop reviewing a restaurant and the remaining critics split evenly between 0 stars and 4 stars, the “average” hides chaos.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p3']}" alt="Shrinking Panel and Raw Vote Polarization">
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">Half the Panel Walked Out</div>
      Unique active India coders fell from <b>39 (2012)</b> and <b>35 (2014)</b> to <b>21 (2024)</b> and <b>16 (2025)</b>. Core panels shrank 48.2% on average—dropping from 18 down to just <b>5 coders</b> on High Courts and Transparent Laws.
    </td>
    <td class="card amber-top">
      <div class="ctitle">Optimists Left First (Selective Exit)</div>
      On <b>13 of 20</b> core metrics, coders who exited rated India higher in 2013–14 than stayers (<b>+0.86</b> on Elections: 4.00 vs 3.14; <b>+0.75</b> on EMB). Exit alone explains <b>16%–32%</b> of raw drops (and 100% of Opposition Autonomy).
    </td>
    <td class="card navy-top">
      <div class="ctitle">Extreme Single-Person Leverage</div>
      In 2024 Elections (n=14), <b>64.3%</b> (9 of 14) scored India 3 or 4—yet 2 extreme 0s pulled the mean from 3.00 to 2.57. On 5-coder panels, dropping <b>1 anonymous person</b> swings the score by up to <b>12.5%</b> (&plusmn;0.50 pts).
    </td>
  </tr></table>

  <div class="callout forest">
    <strong>Fair Nuance &amp; Ivory-Tower Filter:</strong> Remaining coders <em>did</em> genuinely lower their scores on several indicators (plain election average fell 3.37 &rarr; 2.57), so selective exit does not explain everything. Meanwhile, V-Dem’s own manuals show <b>85%</b> of coders are academics (75% PhDs), <b>81%</b> code in English, <b>0</b> South Asian languages are supported, <b>0</b> of 9 Regional Centers sit in South Asia, and demographic/ideological survey data (PSQ) is 100% withheld.
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “On 2025 Media Censorship, 8 experts split 2-2-2-2 across scores 0, 1, 2, and 3—literally zero consensus. Why is a deadlocked small room reported as settled scholarly agreement?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #1–#3, #7) &middot; V-Dem Coder-Level Dataset v16 (824,711 rows)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 4: CALIBRATION WALLS, EMPTY JURIES & POLARIZATION ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 3 &middot; Global Calibration &amp; Hidden Weights</td>
    <td style="text-align:right;"><span class="badge">Page 4 of 8</span></td>
  </tr></table>

  <h2>Broken Global Rulers, Empty Juries, and 10.9&times; Polarization</h2>
  <p class="lead">To rank India against Sweden or Brazil on one ladder, you need “bridge judges” who grade across regions. Streaming all 824,711 v16 coder rows proves one-third of Earth is siloed—and hidden math weights shrink 9 in 10 court juries below V-Dem’s own safety floor.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p4']}" alt="Kish Neff Collapse and Bridge Silos">
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">The “South Asian Silo”</div>
      Every active India bridge coder (<b>7 of 7</b>) links <em>only</em> to South Asia (Sri Lanka, Maldives, Nepal, Bangladesh, Pakistan). <b>Zero</b> of 21 active 2024–25 India coders bridge to Europe, the US, East Asia, or Latin America (vs. USA 52.2%, France 36.4%).
    </td>
    <td class="card amber-top">
      <div class="ctitle">Hidden Volume Knobs (*_beta)</div>
      Unequal IRT weights collapse India’s 5 High Court coders to <b>2.83 effective judges</b> (2 coders = 80.2% weight)—breaching V-Dem’s &le;3 “do not use” rule. Globally, <b>92.2%</b> of nations fall below 5 effective court judges (even Sweden 2.85 &amp; Australia 2.86!).
    </td>
    <td class="card navy-top">
      <div class="ctitle">Locals Outweigh Bridges</div>
      Bridge coders rate India <b>+1.14 to +2.17 higher</b> on 4 of 5 core metrics (0.00 drop on High Courts; honest exception: EMB -0.57). Yet V-Dem’s model gives uncalibrated local-only coders higher weight in <b>14/20</b> India metrics (up to 4.29&times; on Media Bias) &amp; <b>60.3%</b> of courts globally.
    </td>
  </tr></table>

  <div class="callout">
    <strong>The Confidence-Polarization Paradox (10-Nation Audit, v9–v16):</strong> Experts everywhere report ~<b>0.89</b> self-confidence—whether they agree or clash fiercely. India’s 2025 inter-coder disagreement (SD = <b>1.11</b>) is <b>10.9&times; Sweden’s (0.10)</b> and <b>4.9&times; Germany’s (0.23)</b>, followed closely by the USA (0.96) and Mexico (0.91). Putting consensual Nordic panels and polarized mega-states on one integer ladder mixes apples with megaphones.
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “How can a global league table claim India’s courts are ‘worse’ than peers when 92% of countries fail the 5-effective-judge rule and zero active India judges grade Western democracies?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #4–#6) &amp; White Paper III (Section 7; 14.9 GB v9–v16 Coder Archives)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 5: BIG-COUNTRY PENALTY & REALITY CHECK ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 4 &middot; Scale Bias &amp; External Reality Check</td>
    <td style="text-align:right;"><span class="badge">Page 5 of 8</span></td>
  </tr></table>

  <h2>Built-In Penalty Against Big Nations—and Benchmarks That Disagree</h2>
  <p class="lead">Grade a town of 5 million and a federation of 1.45 billion on “zero deaths anywhere,” and the giant loses by math alone. Meanwhile, when six thermometers say the room is steady or warming and one screams it froze, check the lone thermometer.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p5']}" alt="Population Placebo and External Benchmarks">
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">The Natural Placebo Proof</div>
      Controlling for wealth (GDP/cap) &amp; world region, absolute-count election violence (“no one died”) strongly penalizes population (<b>r = -0.493, p &lt; 0.0001</b>). Right inside the <em>same</em> index, proportionally worded vote-buying (“% of voters”) passes at &alpha; = 0.05 (<b>r = -0.190, p = 0.068 n.s.</b>; GDP-only p = 0.152).
    </td>
    <td class="card navy-top">
      <div class="ctitle">11 of 15 Giants = “Autocracy”</div>
      A 100&times; population jump adds an automatic <b>-0.091 to -0.125</b> EDI drag—enough to cross 0.50 alone. V-Dem brands <b>11 of Earth’s 15 largest nations</b> (4.32B people: India, Indonesia, Mexico, Philippines…) as autocracies; only Japan qualifies as Liberal Democracy.
    </td>
    <td class="card forest-top">
      <div class="ctitle">640M Voters Moved—Score Froze</div>
      In 2024, 640M+ Indian voters ended single-party majority (55.8% &rarr; 44.2% seat share, coalition rule), yet V-Dem’s Free &amp; Fair Elections IRT indicator (<code>v2elfrfair</code>) froze (<b>0.310 &rarr; 0.309</b>; Clean Elections index = 0.495) because EDI excludes turnout, turnover &amp; seat shares.
    </td>
  </tr></table>

  <div class="callout navy">
    <strong>Extra Blind Spots &amp; Peer Anomalies:</strong> Inside V-Dem’s own CSV (2013–24), World Bank Rule of Law (+0.077), Gov. Effectiveness (+0.464), Corruption Control (+0.176), TI CPI (+2), Freedom House PR (flat 2.0) &amp; Lexical Index (max 6.0) all improved or held steady (the lone falling WGI metric, Voice &amp; Accountability, literally ingests V-Dem!). Meanwhile, <b>11 of 21 countries ranked above India</b> (#85–#105) have <em>worse</em> Clean Elections (incl. #86 Nigeria 0.355 vs. India 0.495; #94 PNG &amp; #103 Ivory Coast with nr=3; #105 martial-law Ukraine using carried-forward 2019 scores), and <b>23 unconverged variables</b> feed straight into India’s headline scores.
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “If World Bank Rule of Law, Corruption Control, and 640 million voters’ coalition verdict all point the other way—and the survey penalizes sheer population—why trust one index blindly?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #8, #11, #13, #14; HC3 Robust OLS &amp; Pre-Merged Legacy-Vintage WGI Columns)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 6: HISTORY MOVING DOWNWARD & REWRITTEN REGIMES ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 5 &middot; Asymmetric Retroactive Drift (v5–v16)</td>
    <td style="text-align:right;"><span class="badge">Page 6 of 8</span></td>
  </tr></table>

  <h2>When the Ruler Shrinks Unevenly—and History Gets Rewritten</h2>
  <p class="lead">Events from 2010 or 2016 cannot change after the fact. Under unbiased science, updates should move past years up and down symmetrically (~50/50). Auditing 36 official V-Dem archives (23.9 GB) shows the ruler stayed steady in the West—and shrank across the Global South.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p6']}" alt="Regional Drift Asymmetry and India 25/25 Revisions">
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">Global Asymmetry (153/179, p = 4.3e-23)</div>
      Across 179 nations (v5–v16), <b>75.1%</b> of 4,457 country-years revised downward. Against fixed v10, Western Europe &amp; N. America sat at <b>50.0% symmetric</b> (EDI -0.0007, LDI +0.0020; Switzerland &amp; Denmark 0/20 down), vs. Africa <b>88.2%</b>, MENA <b>85.7%</b> &amp; Top-15 Populous <b>93.3%</b>.
    </td>
    <td class="card amber-top">
      <div class="ctitle">Silent Decay Inside Error Bands</div>
      Only <b>2.70%</b> of global single-step edits (and <b>0 of 1,402</b> on <code>v2x_polyarchy</code> from v11.0+ for India) breached prior 68% error bands—yet silent cumulative drift pushed India’s fixed 2014 rank down 14 spots (<b>#59 &rarr; #73</b>) and pushed fixed 2019 below 0.50 (<b>0.507 &rarr; 0.430</b>).
    </td>
    <td class="card navy-top">
      <div class="ctitle">49 Nations Retroactively Flipped</div>
      Across v8–v16, <b>82 of 179 nations (45.8%)</b> had historical regime tiers rewritten, including <b>187 binary Democracy &harr; Autocracy flips</b> across 49 nations (62.6% downgrades). Factual anchors (Suffrage/Elected) moved <b>0.000</b>—100% of drift was subjective.
    </td>
  </tr></table>

  <div class="callout">
    <strong>The Self-Editing Almanac (India’s 4 Dates &amp; The Erased Global Headline):</strong> V-Dem rated India a solid Electoral Democracy in 2017–2018 at the time, then later printed <b>four contradictory breakdown dates</b> across official reports: <b>2019</b> (DR 2021), <b>2020</b> (DR 2022), <b>2018</b> (DR 2024), and <b>2017</b> (DR 2025–26)—with DR 2022 &amp; DR 2024 contradicting their own CSVs! Globally, DR 2020 headlined “first autocracy majority since 2001” (92 vs 87 in 2019), quietly rewrote 2019 back to a 93–86 democracy majority, then DR 2025 re-announced 91 vs 88 as a “first in over 20 years.”
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “If Western baselines updated symmetrically (50/50) while 14 of Earth’s 15 largest nations drifted downward—and reports gave India four different breakdown dates—how stable is the yardstick?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper II (Layers A–C) &amp; White Paper III (Sections 4–5; 36 SHA-256 Verified CSVs)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 7: 4-OF-5 CO-PI DISSENT & ADVOCACY DRIFT ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Question 6 &middot; Inside V-Dem’s Own Split &amp; QA Failures</td>
    <td style="text-align:right;"><span class="badge">Page 7 of 8</span></td>
  </tr></table>

  <h2>Even Four of V-Dem’s Five Co-Founders Pushed Back</h2>
  <p class="lead">The sharpest critique of V-Dem’s flagship Democracy Reports isn’t coming from outside critics—it is printed in the back pages of DR 2024–2026 by four of V-Dem’s five Principal Investigators (Coppedge, Gerring, Knutsen &amp; Teorell), warning against “inflated language.”</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p7']}" alt="Co-PI Dissent Replication and Rhetoric Surge">
  </div>

  <table class="cols"><tr>
    <td class="card navy-top">
      <div class="ctitle">“The India Effect” (63.1% of Drop)</div>
      Global share of humanity in democracies fell <b>-25.7 pp</b> (52.2% &rarr; 26.4%, 2012–25). Exclude India alone and it shrinks to <b>-9.5 pp</b>—meaning India’s single binary flip drives <b>63.1%</b> of the entire global headline.
    </td>
    <td class="card forest-top">
      <div class="ctitle">95% Science vs. 68% Headlines</div>
      Reports use a loose 68% (~1 SD) alarm. Under exact <b>95% diff tests</b>, 10-yr LDI drops fall 52 &rarr; 35 (74.3% flat; 1-yr = 2); under non-overlapping <b>95% CIs</b>, 10-yr drops fall 52 &rarr; 24 (82.7% flat; 1-yr = 0/179). Evaluative-only alarmism (ex-<code>autocratiz*</code>): <b>1.78&times;</b> in <code>v1.4.0</code> full-corpus scan (<b>3.09&times;</b> in WP3 body-word scan). Continuous LDI &gt; 0.50 fell just <b>-1.5%</b> (66 &rarr; 65), and Clean Elections in electoral regimes <b>rose +0.0044</b>!
    </td>
    <td class="card terra-top">
      <div class="ctitle">Institutional Distancing (Stage 2)</div>
      Front-cover disclaimers escalated from none (2017) to an all-caps <b>DISCLAIMER</b> in DR 2025–26 stating the report does <em>not</em> reflect the official position of the V-Dem Project, Steering Committee, or <b>V-Dem Institute itself</b>.
    </td>
  </tr></table>

  <div class="callout">
    <strong>Objective Quality-Control Smoking Guns (10 Reports, 620 Pages, 372,110 Tokens / 303,083 Alpha Words; 43 Rules, 71 Hits):</strong>
    (1) <b>6-Year Impossible Math Bug (v9–v14):</b> Official CSVs shipped Deliberative SDs of <b>0.60–0.67</b> for 179/179 nations (113,523 all-year cells; 1,074 terminal-year)—violating Popoviciu’s strict <b>0.50 mathematical ceiling</b> on [0,1]—then silently fixed them in v15 (0.103) with zero errata.
    (2) <b>DR 2026 Editorial Breakdown:</b> Deleted the Methodology section entirely, printed a <b>100&times; decimal error twice</b> (calling 40M people “0.005%” instead of 0.5%), verbatim copy-pasted Table 4 into Table 5, cited partisan Substacks/trackers, and across earlier editions printed 3 Indian statutory errors (citing IPC &sect;124A to “Constitution 2017,” mixing up defamation/sedition &amp; UAPA/CAA).
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When four of V-Dem’s own five Co-PIs disavow the report’s framing—and impossible standard deviations survived in 100% of countries for six years—why treat the annual report as infallible?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper III (Sections 6 &amp; 8; Automated Audit of DR 2017–2026 &amp; v9–v16 CSVs)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 8: READER PLAYBOOK — WHAT TO SAY & NOT SAY ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Reader Playbook &middot; Credible Sharing &amp; Verification</td>
    <td style="text-align:right;"><span class="badge">Page 8 of 8</span></td>
  </tr></table>

  <h2>How to Talk About This Fairly—Without Overstating the Case</h2>
  <p class="lead">Critiquing V-Dem works best when you stay strictly inside what the public files prove. Overclaiming (“it’s all a conspiracy” or “Western countries are never criticized”) makes critics easy to dismiss. Stick to the verified ledger below.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['p8']}" alt="The India Effect and Six-Year Impossible SD Bug">
  </div>

  <table class="cols"><tr>
    <td class="card forest-top">
      <div class="ctitle" style="color:{FOREST};">You CAN Say This (Verified in V-Dem’s Own Files)</div>
      <ul class="clean">
        <li><b>#106 is false precision:</b> India’s 68% band overlaps 25 nations (#92–#119), and 20,000 global draws give a 95% rank span of <b>#92–#120</b> (median #105).</li>
        <li><b>The label comes from math &amp; a 0.50 line:</b> Suffrage (1.00) and Elected Officials (0.996) didn’t move; official ordinal scores give 3/4–4/4 on elections &amp; courts, while multiplicative drag pulls an additive 0.631 below 0.50.</li>
        <li><b>Small, divided, siloed juries:</b> Unique coders fell 39 &rarr; 16 (5 on courts, Kish N_eff = 2.83); 0/21 bridge outside South Asia; India’s coder SD (1.11) is 10.9&times; Sweden’s.</li>
        <li><b>Big-country scale penalty:</b> Proven by a natural placebo (GDP+Region FE: violence r = -0.493 vs. vote-buying p = 0.068 n.s.; GDP-only p = 0.152).</li>
        <li><b>Asymmetric history rewriting:</b> 25/25 India years drifted down; Western baselines updated symmetrically (50.0%) vs. 80–93% downward in Global South &amp; Top-15 populous states.</li>
        <li><b>Internal V-Dem split &amp; QA cracks:</b> 4 of 5 Co-PIs dissented; 95% CI eliminates 100% of 1-yr LDI drops; v9–v14 CSVs broke Popoviciu’s 0.50 SD ceiling for 6 straight years.</li>
      </ul>
    </td>

    <td class="card terra-top">
      <div class="ctitle" style="color:{TERRA};">Do NOT Say This (Not Supported by the Files)</div>
      <ul class="clean">
        <li><b>Do not claim secret orders or rigged knobs:</b> The files contain zero proof that experts were told how to score or that reliability weights (*_beta) were hand-edited (on High Courts, the model actually discounts the harsh 0-rater!).</li>
        <li><b>Do not claim raw scores never fell:</b> Even plain averages among remaining coders dropped (2014 &rarr; 2024 elections fell 3.37 &rarr; 2.57 overall; 3.14 &rarr; 2.57 among stayers). The critique is about measurement noise, bias, and exaggeration—not pretending zero debate exists.</li>
        <li><b>Do not say “Western countries always rank high”:</b> Counterexamples sit inside the index itself (Hungary is inside India’s tie band; the USA has 0.96 polarization SD). Say <b>asymmetric calibration &amp; revision drift</b>—it is bulletproof.</li>
        <li><b>Do not claim “nothing in India deserves scrutiny”:</b> Separating bad measurement from legitimate democratic debate is what makes this audit credible to peers and journalists alike.</li>
      </ul>
    </td>
  </tr></table>

  <table class="cols"><tr>
    <td class="step-box">
      <div class="snum">3-Question Test &middot; #1</div>
      <b>What is the error band?</b><br>Ask how many countries overlap the margin of error before reacting to an integer rank.
    </td>
    <td class="step-box">
      <div class="snum">3-Question Test &middot; #2</div>
      <b>How big is the jury?</b><br>Check effective sample size (Kish N_eff), cross-regional bridges &amp; expert disagreement (SD).
    </td>
    <td class="step-box">
      <div class="snum">3-Question Test &middot; #3</div>
      <b>Do other data agree?</b><br>Cross-check World Bank WGI, electoral turnover, and 95% intervals before buying a headline.
    </td>
  </tr></table>

  <div class="callout navy">
    <strong>Verify Everything Yourself (100% Open Science):</strong> All three White Papers, Figure Explainers, Python replication scripts, and SHA-256 checksums (<code>RELEASE_SHA256SUMS.txt</code>, frozen release <b>v1.4.0</b>) are publicly archived under <b>CC BY-SA 4.0</b> at <b>github.com/ruralhuman/vdem-v16-audit-india</b> and <b>mutursprache.de</b> (ISSN 3056-6541).
  </div>

  <table class="footer"><tr>
    <td>Ajay Kumar (Münster, Germany) &middot; Open-Science V-Dem Audit Trilogy Companion</td>
    <td style="text-align:right;">January 2027 &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

</body>
</html>
"""


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    try:
        import weasyprint  # type: ignore
        weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        print(f"Generated {pdf_path} via WeasyPrint ({pdf_path.stat().st_size:,} bytes)")
        return
    except Exception as exc:
        print(f"WeasyPrint unavailable ({exc}); trying headless Chrome/Brave...")

    for browser in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if browser and Path(browser).exists():
            cmd = [
                browser,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path.resolve()}",
                html_path.resolve().as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and pdf_path.exists():
                print(f"Generated {pdf_path} via {Path(browser).name} ({pdf_path.stat().st_size:,} bytes)")
                return

    print(f"HTML saved to {html_path.resolve()}. Open in browser and Print -> Save as PDF.")


def main() -> None:
    charts = {
        "p1": chart_p1_paradox(),
        "p2": chart_p2_tie_and_cliff(),
        "p3": chart_p3_panel_and_votes(),
        "p4": chart_p4_silo_and_neff(),
        "p5": chart_p5_scale_and_benchmarks(),
        "p6": chart_p6_drift_and_rewrites(),
        "p7": chart_p7_copi_and_qa(),
        "p8": chart_p8_popoviciu_and_india_effect(),
    }
    html = build_html(charts)
    OUT_HTML.write_text(html, encoding="utf-8")
    render_pdf(OUT_HTML, OUT_PDF)


if __name__ == "__main__":
    main()
