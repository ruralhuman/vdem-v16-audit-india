#!/usr/bin/env python3
"""
V-Dem Audit Trilogy — Unconstrained Full-Length Visual Explainer for Non-Experts
Synthesizes White Papers I, II & III + Global Rank Sensitivity Diagnostic.
17 magazine-grade A4 pages:
  - Page 1: Full-bleed illustrated Front Cover with plain-English title
  - Pages 2–16: 15 spacious visual explainer pages with 14 high-DPI charts,
                plain-English analogies, structured tables & glossary
  - Page 17: Full-bleed illustrated Closing Back Cover & Open-Science Colophon

Aesthetic: Warm-cream editorial palette (#f8f5ee / #fbf9f5), slate-navy (#1b365d),
terracotta (#b4532a), crimson (#991b1b), forest green (#2f5d46), muted amber (#b45309).

Usage (macOS / Linux):
    python3 build_vdem_trilogy_explainer_full.py
    python3 build_vdem_trilogy_explainer_full.py --front-cover cover_front.jpg --back-cover cover_back.jpg
"""
from __future__ import annotations

import argparse
import base64
import io
import mimetypes
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT_HTML = REPO / "releases" / "VDem_India_Trilogy_Visual_Explainer_Full.html"
OUT_PDF = REPO / "releases" / "VDem_India_Trilogy_Visual_Explainer_Full.pdf"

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
PALE_NAVY = "#e6edf5"
LIGHT_TERRA = "#e2bfb0"
PALE_TERRA = "#f7e8e2"
PALE_FOREST = "#e5f0ea"
PALE_AMBER = "#fbf1df"
BORDER = "#dfd6c5"
TEXT = "#1f2937"
MUTED = "#4b5563"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Lato", "DejaVu Sans", "Helvetica", "Arial"],
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.9,
})


def encode_fig(fig, dpi: int = 200) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=CARD_BG, pad_inches=0.18)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def style_ax(ax, grid_axis: str = "x") -> None:
    ax.set_facecolor(CARD_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors=TEXT, labelsize=9.2)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, linestyle=":", linewidth=0.75, color="#d6cfc2", alpha=0.85)
        ax.set_axisbelow(True)


# ---------------------------------------------------------------------------
# COVER & BACK-COVER ARTWORK LOADER (WITH VECTOR FALLBACK)
# ---------------------------------------------------------------------------

def fallback_cover_art(is_back: bool = False) -> str:
    """Clean editorial abstract vector fallback if cover JPEGs aren't found locally."""
    fig, ax = plt.subplots(figsize=(8.27, 11.69), facecolor=CREAM)
    ax.set_facecolor(CREAM)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14.14)
    ax.axis("off")

    x = np.linspace(0, 10, 400)
    base_y = 2.6 if is_back else 3.4
    waves = [
        (base_y + 1.05 + 0.55 * np.sin(0.85 * x + 0.4), TERRA, 0.42),
        (base_y + 0.65 + 0.50 * np.sin(0.75 * x + 1.8), FOREST, 0.45),
        (base_y + 0.35 + 0.48 * np.sin(0.90 * x + 3.1), NAVY, 0.48),
        (base_y + 0.05 + 0.42 * np.sin(0.70 * x + 4.3), AMBER, 0.42),
        (base_y - 0.35 + 0.30 * np.sin(0.65 * x + 0.9), "#e8decb", 0.72),
    ]
    for y_top, col, alpha in waves:
        ax.fill_between(x, y_top - 1.15, y_top, color=col, alpha=alpha, lw=0)
        ax.plot(x, y_top, color=NAVY, lw=0.45, alpha=0.35)

    cx, cy = 5.0, (4.0 if is_back else 5.2)
    radii = [1.5, 2.2, 2.9] if is_back else [1.3, 2.1, 2.9, 3.6]
    for idx, r in enumerate(radii):
        circ = mpatches.Circle((cx, cy), r, fill=False, edgecolor=NAVY,
                               lw=0.7 if idx % 2 == 0 else 0.5,
                               ls="-" if idx % 2 == 0 else "--", alpha=0.45)
        ax.add_patch(circ)
    if not is_back:
        accent = mpatches.Circle((6.9, 6.9), 0.75, facecolor=AMBER, edgecolor=NAVY, lw=0.6, alpha=0.25)
        ax.add_patch(accent)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor=CREAM, bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def load_cover_data_uri(explicit_path: str | None, default_candidates: list[str], is_back: bool) -> str:
    """Resolve and base64-encode a local cover image, or fall back gracefully."""
    candidates: list[Path] = []
    if explicit_path:
        candidates.append(Path(explicit_path))
    candidates.extend(Path(name) for name in default_candidates)

    for path in candidates:
        if path.exists() and path.is_file():
            mime, _ = mimetypes.guess_type(str(path))
            if not mime:
                mime = "image/jpeg"
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            role = "Back cover" if is_back else "Front cover"
            print(f"{role} artwork loaded from: {path}")
            return f"data:{mime};base64,{b64}"

    role = "Back cover" if is_back else "Front cover"
    print(f"[Notice] {role} image not found ({', '.join(default_candidates[:3])}); using built-in vector fallback.")
    return fallback_cover_art(is_back=is_back)


# ---------------------------------------------------------------------------
# 14 BESPOKE HIGH-DPI VISUAL CHARTS & DIAGRAMS
# ---------------------------------------------------------------------------

def fig01_core_paradox() -> str:
    """Page 2 (Content 1): Official v16 Ratings for India — Passing Core vs. Drag Cluster."""
    fig, ax = plt.subplots(figsize=(9.2, 4.55), facecolor=CARD_BG)
    style_ax(ax, "x")

    labels = [
        "Opposition Party Autonomy  (v2psoppaut)",
        "Voter Registry Accuracy  (v2elrgstry)",
        "Free & Fair Elections  (v2elfrfair)",
        "Executive Respects Constitution  (v2exrescon)",
        "High Court Independence  (v2juhcind)",
        "Government Media Censorship  (v2mecenefm)",
        "Civil Society Repression  (v2csreprss)",
        "Impartial Public Administration  (v2clrspct)",
    ]
    osp = [3.46, 3.41, 2.91, 2.49, 2.34, 1.57, 1.25, 0.78]
    ords = ["4 / 4", "4 / 4", "3 / 4", "3 / 4", "3 / 4", "2 / 4", "1 / 4", "1 / 4"]
    cols = [FOREST, FOREST, NAVY, NAVY, NAVY, AMBER, TERRA, CRIMSON]

    y = np.arange(len(labels))
    bars = ax.barh(y, osp, height=0.62, color=cols, edgecolor="none", zorder=3)

    ax.axvline(2.0, color=SLATE, linestyle="--", linewidth=1.2, alpha=0.9, zorder=2)
    ax.text(2.06, 7.66, "Scale Midpoint (2.0)", fontsize=8.3, color=SLATE, fontweight="bold", va="center")

    ax.axhspan(-0.55, 4.5, color=PALE_FOREST, alpha=0.22, zorder=1)
    ax.axhspan(4.5, 7.95, color=PALE_TERRA, alpha=0.28, zorder=1)
    ax.axhline(4.5, color=TERRA, linestyle=":", linewidth=1.1, alpha=0.85, zorder=2)

    ax.text(5.72, 3.55, "PASSING / STRONG\nOfficial Ratings (3/4 to 4/4)",
            ha="right", va="center", fontsize=8.0, fontweight="bold", color=FOREST,
            bbox=dict(boxstyle="round,pad=0.30", facecolor=PALE_FOREST, edgecolor=FOREST, lw=0.8))
    ax.text(5.72, 6.45, "THE DRAG CLUSTER\nPulls down the composite",
            ha="right", va="center", fontsize=8.0, fontweight="bold", color=CRIMSON,
            bbox=dict(boxstyle="round,pad=0.30", facecolor=PALE_TERRA, edgecolor=CRIMSON, lw=0.8))

    for bar, val, o in zip(bars, osp, ords):
        ax.text(val + 0.06, bar.get_y() + bar.get_height() / 2,
                f"Official {o}  ({val:.2f})", va="center", fontsize=8.5, fontweight="bold", color=TEXT)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.0, color=TEXT)
    ax.set_ylim(7.95, -0.55)
    ax.set_xlim(0, 5.85)
    ax.set_xticks([0, 1, 2, 3, 4])
    ax.set_xlabel("V-Dem v16 Official Original-Scale Score (*_osp, where 0 = Worst and 4 = Best)",
                  fontsize=9.0, color=MUTED, labelpad=6)
    ax.set_title("THE CORE PARADOX: V-Dem's Own Ratings Give India 3/4–4/4\non Elections & Courts — Yet Label It #106 Autocracy",
                 fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def fig02_tie_band() -> str:
    """Page 3 (Content 2): The Blurry Photo-Finish — 25 Countries Overlapping India's 68% Band."""
    fig, ax = plt.subplots(figsize=(9.2, 5.35), facecolor=CARD_BG)
    style_ax(ax, "x")

    peers = [
        ("#86  Nigeria  (Electoral Democracy)", 0.505, 0.436, 0.554, FOREST),
        ("#92  Sierra Leone  (Autocracy)", 0.471, 0.412, 0.523, NAVY),
        ("#93  Mexico  (Autocracy)", 0.469, 0.418, 0.525, NAVY),
        ("#95  Indonesia  (Autocracy)", 0.462, 0.405, 0.521, NAVY),
        ("#99  Hungary  (Autocracy)", 0.421, 0.362, 0.463, NAVY),
        ("#104  Philippines  (Autocracy)", 0.392, 0.343, 0.431, NAVY),
        ("#106  INDIA  (Point Rank)", 0.377, 0.333, 0.422, CRIMSON),
        ("#107  Iraq  (Autocracy)", 0.369, 0.327, 0.417, NAVY),
        ("#113  El Salvador  (Autocracy)", 0.321, 0.282, 0.357, NAVY),
        ("#119  Serbia  (Autocracy)", 0.300, 0.272, 0.336, NAVY),
    ]

    ax.axvspan(0.333, 0.422, color=LIGHT_TERRA, alpha=0.40, zorder=1,
               label="India's 68% Uncertainty Band [0.333 – 0.422]")
    ax.axvline(0.50, color=FOREST, linestyle="--", linewidth=1.6, zorder=2,
               label="0.50 Democracy / Autocracy Cutoff Line")

    y = np.arange(len(peers))
    for i, (name, est, lo, hi, col) in enumerate(peers):
        is_india = "INDIA" in name
        lw = 3.2 if is_india else 2.0
        ms = 8.5 if is_india else 5.5
        ax.errorbar(est, i, xerr=[[est - lo], [hi - est]], fmt="o", color=col,
                    ecolor=col, elinewidth=lw, capsize=4.0, markersize=ms, zorder=4)
        ax.text(hi + 0.008, i, f"{est:.3f} [{lo:.3f}–{hi:.3f}]",
                va="center", fontsize=8.0,
                fontweight="bold" if is_india else "normal",
                color=CRIMSON if is_india else MUTED)

    ax.annotate("12 nations straddle this\n0.50 cliff (3 ED dip below;\n9 Autocracies reach above)",
                xy=(0.50, 3.65), xytext=(0.645, 4.30),
                fontsize=8.0, fontweight="bold", color=FOREST,
                bbox=dict(boxstyle="round,pad=0.35", facecolor=PALE_FOREST, edgecolor=FOREST, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=FOREST, lw=1.2, connectionstyle="arc3,rad=0.10"))

    ax.annotate("25 countries overlap India's\nerror bar (#92 to #119).\n95% simulation span: #92–#120",
                xy=(0.377, 6.28), xytext=(0.585, 8.25),
                fontsize=8.0, fontweight="bold", color=CRIMSON,
                bbox=dict(boxstyle="round,pad=0.35", facecolor=PALE_TERRA, edgecolor=CRIMSON, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2, connectionstyle="arc3,rad=-0.20"))

    ax.set_yticks(y)
    ax.set_yticklabels([p[0] for p in peers], fontsize=8.9)
    for lbl in ax.get_yticklabels():
        if "INDIA" in lbl.get_text():
            lbl.set_fontweight("bold")
            lbl.set_color(CRIMSON)
    ax.invert_yaxis()
    ax.set_xlim(0.245, 0.885)
    ax.set_xticks([0.3, 0.4, 0.5, 0.6, 0.7])
    ax.set_xlabel("2025 Electoral Democracy Index (v2x_polyarchy) with Official 68% HPD Intervals",
                  fontsize=9.0, color=MUTED, labelpad=6)
    ax.set_title("THE BLURRY PHOTO-FINISH: Treating #106 as a Sharp Verdict\nIgnores a 28-Rank Statistical Tie",
                 fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.15), ncol=2,
              frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=8.3)
    fig.tight_layout()
    return encode_fig(fig)


def fig03_formula_cliff() -> str:
    """Page 4 (Content 3): The Multiplying Report Card — Adding vs. Multiplying Math."""
    fig, ax = plt.subplots(figsize=(9.2, 4.7), facecolor=CARD_BG)
    style_ax(ax, "x")

    specs = [
        "1. Equal 5-Pillar Average\n(Simple mean of V-Dem's 5 pillars)",
        "2. V-Dem Additive Index (v2x_api)\n(Weighted sum of the 5 pillars)",
        "3. Official Blended EDI (v2x_polyarchy)\n(50% Additive + 50% Multiplicative)",
        "4. Multiplicative Half Alone (v2x_mpi)\n(All 5 pillar decimals multiplied together)",
        "5. Linear Liberal Democracy\n(Without V-Dem's ^1.585 exponent)",
        "6. Official Liberal Democracy (v2x_libdem)\n(With ^1.585 penalty applied)",
    ]
    vals = [0.707, 0.631, 0.377, 0.123, 0.476, 0.260]
    cols = [FOREST, NAVY, TERRA, CRIMSON, LIGHT_NAVY, "#7c2d12"]
    notes = [
        "0.707  (Comfortably ABOVE 0.50)",
        "0.631  (Comfortably ABOVE 0.50)",
        "0.377  (Pulled BELOW 0.50 -> 'Autocracy')",
        "0.123  (-80.5% vs. additive; -75.1% vs. 2010 MPI)",
        "0.476  (Before exponent cascade)",
        "0.260  (Compounded penalty)",
    ]

    y = np.arange(len(specs))
    bars = ax.barh(y, vals, height=0.58, color=cols, zorder=3)

    ax.axvline(0.50, color=CRIMSON, linestyle="--", linewidth=1.6, zorder=4)
    ax.text(0.51, -0.42, "0.50 'Democracy' Cutoff", fontsize=8.6, fontweight="bold", color=CRIMSON)

    ax.axvspan(0.50, 1.18, color=PALE_FOREST, alpha=0.22, zorder=1)
    ax.axvspan(0.0, 0.50, color=PALE_TERRA, alpha=0.18, zorder=1)
    ax.axhline(3.5, color=SLATE, linestyle=":", linewidth=1.0, alpha=0.8)

    for bar, v, note in zip(bars, vals, notes):
        ax.text(v + 0.015, bar.get_y() + bar.get_height() / 2, note,
                va="center", fontsize=8.5, fontweight="bold", color=TEXT)

    ax.set_yticks(y)
    ax.set_yticklabels(specs, fontsize=8.7, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.18)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("India 2025 Score on V-Dem's 0.00 to 1.00 Scale (Same Underlying Pillar Inputs)",
                  fontsize=9.0, color=MUTED, labelpad=6)
    ax.set_title("THE MULTIPLYING REPORT CARD: Same Inputs Pass Under Addition (0.631–0.707)\n— Crash Under Multiplication (0.123)",
                 fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=12)
    fig.tight_layout()
    return encode_fig(fig)


def fig04_shrinking_panel() -> str:
    """Page 5 (Content 4): India's Shrinking Expert Room (2010-2025) & Selective Walkout."""
    fig, ax = plt.subplots(figsize=(9.2, 4.75), facecolor=CARD_BG)
    style_ax(ax, "y")

    yrs = np.arange(2010, 2026)
    tot = np.array([39, 39, 39, 35, 35, 32, 32, 32, 32, 29, 29, 28, 27, 23, 21, 16])
    hc = np.array([18, 18, 18, 16, 16, 13, 13, 13, 13, 11, 12, 11, 11, 9, 8, 5])

    ax.fill_between(yrs, tot, color=PALE_NAVY, alpha=0.85, zorder=2)
    ax.fill_between(yrs, hc, color=PALE_TERRA, alpha=0.55, zorder=2)

    ax.plot(yrs, tot, color=NAVY, marker="o", linewidth=2.8, markersize=6.2,
            label="All Unique Active India Coders (v16)", zorder=4)
    ax.plot(yrs, hc, color=TERRA, marker="s", linewidth=2.5, markersize=5.8,
            label="High Court Independence Panel (*_nr)", zorder=4)
    ax.axhline(5, color=CRIMSON, linestyle="--", linewidth=1.4,
               label="V-Dem 5-Coder Minimum Safety Floor", zorder=3)

    for yr, val in [(2010, 39), (2014, 35), (2019, 29), (2024, 21), (2025, 16)]:
        ax.annotate(f"{val}", (yr, val), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=9.0, fontweight="bold", color=NAVY)
    for yr, val in [(2010, 18), (2014, 16), (2020, 12), (2025, 5)]:
        ax.annotate(f"{val}", (yr, val), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8.8, fontweight="bold", color=TERRA)

    ax.annotate("59% drop in active coders\n(39 -> 16). Core panels shrank\n48.2% on average.",
                xy=(2025, 16), xytext=(2019.6, 36.5),
                fontsize=8.4, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.38", facecolor=CARD_BG, edgecolor=NAVY, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2))

    ax.annotate("Selective Walkout:\nExiting coders rated India\nhigher on 13 of 20 core items\n(+0.86 Elections, +0.75 EMB)",
                xy=(2023, 23), xytext=(2014.4, 22.0),
                fontsize=8.3, fontweight="bold", color=AMBER,
                bbox=dict(boxstyle="round,pad=0.38", facecolor=PALE_AMBER, edgecolor=AMBER, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2))

    ax.annotate("Hits 5-coder floor\n(18 -> 5 judges)",
                xy=(2025, 5), xytext=(2021.3, 1.3),
                fontsize=8.3, fontweight="bold", color=CRIMSON,
                arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2))

    ax.set_ylim(0, 46.5)
    ax.set_xlim(2009.5, 2025.6)
    ax.set_xticks(yrs)
    ax.set_xticklabels([str(y) for y in yrs], fontsize=8.4)
    ax.set_ylabel("Unique Active Coders (V-Dem v16)", fontsize=9.2, color=MUTED)
    ax.set_title("THE SHRINKING EXPERT ROOM: Over Half of India's Panel Walked Out\n— and Optimists Left First",
                 fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=12)
    ax.legend(loc="lower left", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=8.4)
    fig.tight_layout()
    return encode_fig(fig)


def fig05_vote_polarization() -> str:
    """Page 6 (Content 5): Raw 0-4 Coder Votes — Zero Consensus Inside the Room."""
    fig, ax = plt.subplots(figsize=(9.2, 4.85), facecolor=CARD_BG)
    style_ax(ax, "none")

    items = [
        "2024 Elections\n(n = 14 coders)",
        "2025 Media Censorship\n(n = 8 coders)",
        "2025 Election Body (EMB)\n(n = 11 coders)",
        "2025 High Court Indep.\n(n = 5 coders)",
        "2025 Transparent Laws\n(n = 5 coders)",
    ]
    counts = np.array([
        [2, 1, 2, 5, 4],
        [2, 2, 2, 2, 0],
        [3, 4, 2, 1, 1],
        [1, 1, 1, 2, 0],
        [0, 2, 2, 0, 1],
    ], dtype=float)
    pcts = counts / counts.sum(axis=1, keepdims=True) * 100.0
    notes = [
        "64% (9/14) scored 3 or 4;\n2 zeros drag mean 3.00 -> 2.57",
        "Exact 2–2–2–2 deadlock\nacross scores 0, 1, 2 & 3",
        "Votes span the entire\n0-to-4 scale simultaneously",
        "Drop 1 anonymous coder:\nmean swings up to +/-0.50",
        "Only 5 coders total;\nratings jump from 1 to 4",
    ]

    score_cols = [CRIMSON, TERRA, "#e5b869", LIGHT_NAVY, FOREST]
    score_lbls = ["Score 0 (Worst)", "Score 1", "Score 2 (Midpoint)", "Score 3", "Score 4 (Best)"]

    y = np.arange(len(items))
    left = np.zeros(len(items))
    for k in range(5):
        ax.barh(y, pcts[:, k], left=left, height=0.60, color=score_cols[k], edgecolor="white", linewidth=1.0,
                label=score_lbls[k])
        for i in range(len(items)):
            if counts[i, k] > 0:
                tc = "white" if k in (0, 1, 4) else TEXT
                lbl_txt = f"{int(counts[i, k])} coder" if counts[i, k] == 1 else f"{int(counts[i, k])}"
                ax.text(left[i] + pcts[i, k] / 2, i, lbl_txt if pcts[i, k] >= 16 else f"{int(counts[i, k])}",
                        ha="center", va="center", fontsize=8.9, fontweight="bold", color=tc)
        left += pcts[:, k]

    for i, note in enumerate(notes):
        ax.text(102.5, i, note, va="center", ha="left", fontsize=8.2, color=TEXT,
                bbox=dict(boxstyle="round,pad=0.28", facecolor=CREAM, edgecolor=BORDER, lw=0.7))

    ax.set_yticks(y)
    ax.set_yticklabels(items, fontsize=9.0, fontweight="bold", color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 148)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of Active India Experts (%) — Numbers Inside Bars Show Exact Coder Count",
                  fontsize=8.9, color=MUTED, labelpad=6)
    ax.set_title("ZERO CONSENSUS: Individual India Coders Regularly Spread\nAcross the Entire 0-to-4 Scale",
                 fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.35, -0.15), ncol=5, frameon=False, fontsize=8.3)
    fig.tight_layout()
    return encode_fig(fig)


def fig06_kish_neff_and_weights() -> str:
    """Page 7 (Content 6): Hidden Volume Knobs — Microphone Share + Global Kish N_eff Collapse."""
    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(9.2, 5.55), facecolor=CARD_BG,
        gridspec_kw={"height_ratios": [0.85, 1.85]}
    )

    ax_top.set_facecolor(CARD_BG)
    for sp in ("top", "right", "left", "bottom"):
        ax_top.spines[sp].set_visible(False)
    ax_top.set_yticks([])
    ax_top.set_xlim(0, 100)
    ax_top.set_ylim(-0.6, 1.0)

    ax_top.barh([0.15], [80.2], left=[0], height=0.58, color=CRIMSON, edgecolor="white", linewidth=1.5)
    ax_top.barh([0.15], [19.8], left=[80.2], height=0.58, color="#cbd5e1", edgecolor="white", linewidth=1.5)
    ax_top.text(40.1, 0.15, "2 High-Weight Coders = 80.2% of Model Influence",
                ha="center", va="center", color="white", fontsize=9.2, fontweight="bold")
    ax_top.text(90.1, 0.15, "Other 3\n(19.8%)",
                ha="center", va="center", color=TEXT, fontsize=8.3, fontweight="bold")
    ax_top.set_xticks([0, 20, 40, 60, 80, 100])
    ax_top.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"], fontsize=8.2, color=MUTED)
    ax_top.set_title("A. INDIA'S HIGH COURT JURY: 5 Nominal Coders Collapse to 2.83 Effective Judges\n(Breaching V-Dem's <= 3 'Do Not Use' Rule)",
                     fontsize=9.2, fontweight="bold", color=NAVY, loc="left", pad=5)

    style_ax(ax_bot, "x")
    inds = [
        "High Court Independence  (179 nations)",
        "Government Media Censorship  (179 nations)",
        "Transparent Laws  (179 nations)",
        "Election Body Autonomy  (179 nations)",
        "2024 Free & Fair Elections  (59 nations)",
    ]
    nom = [48.0, 36.9, 40.8, 34.6, 10.2]
    kish5 = [92.2, 86.6, 83.8, 77.1, 50.8]
    kish3 = [30.2, 26.3, 27.4, 18.4, 0.0]

    y = np.arange(len(inds))
    h = 0.34
    ax_bot.barh(y - h / 2, nom, height=h, color="#94a3b8", label="Nominal count < 5 coders")
    ax_bot.barh(y + h / 2, kish5, height=h, color=AMBER, label="Effective judges (Kish N_eff) < 5")
    ax_bot.barh(y + h / 2, kish3, height=h, color=CRIMSON, label="Severe: Kish N_eff <= 3 ('Do Not Use')")

    for i, (n5, k5, k3) in enumerate(zip(nom, kish5, kish3)):
        ax_bot.text(n5 + 1.2, i - h / 2, f"{n5:.1f}%", va="center", fontsize=8.1, color=MUTED)
        txt = f"{k5:.1f}%  ({k3:.1f}% <= 3)" if k3 > 0 else f"{k5:.1f}%"
        ax_bot.text(k5 + 1.2, i + h / 2, txt, va="center", fontsize=8.3, fontweight="bold", color=TEXT)

    ax_bot.set_yticks(y)
    ax_bot.set_yticklabels(inds, fontsize=8.7, color=TEXT)
    ax_bot.invert_yaxis()
    ax_bot.set_xlim(0, 128)
    ax_bot.set_xticks([0, 20, 40, 60, 80, 100])
    ax_bot.set_xlabel("Share of All Coded Countries in V-Dem v16 (%)", fontsize=8.8, color=MUTED)
    ax_bot.set_title("B. A GLOBAL PROBLEM: 92.2% of Countries Fail V-Dem's 5-Effective-Judge Target\non High Courts (Even Sweden = 2.85)",
                     fontsize=9.2, fontweight="bold", color=NAVY, loc="left", pad=6)
    ax_bot.legend(loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=3, frameon=False, fontsize=8.1)

    fig.tight_layout(h_pad=1.6)
    return encode_fig(fig)


def fig07_bridge_silo() -> str:
    """Page 8 (Content 7): The Calibration Wall — Cross-Regional Bridge Share + South Asian Silo."""
    fig, ax = plt.subplots(figsize=(9.2, 5.05), facecolor=CARD_BG)
    style_ax(ax, "x")

    ctrys = [
        "United States", "France", "Italy", "China", "Germany", "United Kingdom",
        "Indonesia", "Brazil", "Mexico", "South Korea", "Canada", "INDIA (0 of 21)"
    ]
    b_pct = [52.2, 36.4, 30.8, 25.0, 18.8, 14.3, 8.3, 6.5, 4.8, 0.0, 0.0, 0.0]
    b_col = [
        FOREST if c in ("United States", "France", "Italy", "Germany", "United Kingdom")
        else (CRIMSON if "INDIA" in c else (TERRA if p == 0 else NAVY))
        for c, p in zip(ctrys, b_pct)
    ]

    y = np.arange(len(ctrys))
    ax.barh(y, b_pct, height=0.62, color=b_col, zorder=3)

    for i, (c, p) in enumerate(zip(ctrys, b_pct)):
        lbl = "0.0%  — ZERO cross-regional bridges!" if "INDIA" in c else f"{p:.1f}%"
        tc = CRIMSON if "INDIA" in c else TEXT
        ax.text(p + 1.0, i, lbl, va="center", fontsize=8.6,
                fontweight="bold" if ("INDIA" in c or p >= 25) else "normal", color=tc)

    silo_txt = (
        "THE 'SOUTH ASIAN SILO'\n"
        "• All 7 active India bridge coders link\n"
        "  ONLY to Sri Lanka, Maldives, Nepal,\n"
        "  Bangladesh & Pakistan.\n"
        "• 0 of 21 active India coders grade\n"
        "  Europe, USA, East Asia, or LatAm.\n"
        "• Bridge coders rate India +1.14 to\n"
        "  +2.17 higher on 4 of 5 core metrics\n"
        "  — yet locals outweigh bridges in\n"
        "  14 of 20 India indicators (up to 4.29x)."
    )
    ax.text(32.5, 7.5, silo_txt, va="center", ha="left", fontsize=8.2, color=TEXT,
            bbox=dict(boxstyle="round,pad=0.52", facecolor=PALE_TERRA, edgecolor=CRIMSON, lw=1.0))

    ax.set_yticks(y)
    ax.set_yticklabels(ctrys, fontsize=9.0)
    for lbl in ax.get_yticklabels():
        if "INDIA" in lbl.get_text():
            lbl.set_fontweight("bold")
            lbl.set_color(CRIMSON)
    ax.invert_yaxis()
    ax.set_xlim(0, 70)
    ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
    ax.set_xlabel("Share of Active 2024–25 Coders Who Also Grade Outside Their Home Region (%)",
                  fontsize=8.9, color=MUTED, labelpad=6)
    ax.set_title("THE CALIBRATION WALL: Western Panels Share Cross-Regional Rulers\n— India Sits in an Isolated Silo",
                 fontsize=9.7, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def fig08_population_placebo() -> str:
    """Page 9 (Content 8): The Big-Country Penalty — Natural Placebo Proof."""
    fig, ax = plt.subplots(figsize=(9.2, 4.65), facecolor=CARD_BG)
    style_ax(ax, "x")

    vars_p = [
        "Electoral Violence\n(Absolute wording: '0 deaths anywhere')",
        "Gov. Intimidation\n(Absolute wording: '1–2 party branches')",
        "Electoral Democracy Index\n(Headline EDI spillover)",
        "Voting Irregularities\n(Absolute / hybrid wording)",
        "Vote Buying  [NATURAL PLACEBO]\n(Proportional wording: '% of voters')",
    ]
    r_abs = [0.493, 0.317, 0.314, 0.279, 0.190]
    p_txt = [
        "partial r = -0.493  (p < 0.0001) — Massive penalty",
        "partial r = -0.317  (p = 0.0054) — Strong penalty",
        "partial r = -0.314  (p = 0.0027) — Flows into headline EDI",
        "partial r = -0.279  (p = 0.0037) — Significant penalty",
        "partial r = -0.190  (p = 0.068)  — PASSES AT 5% (GDP-only p=0.152)",
    ]
    c_p = [CRIMSON, TERRA, NAVY, AMBER, FOREST]

    y = np.arange(len(vars_p))
    ax.barh(y, r_abs, height=0.58, color=c_p, zorder=3)
    ax.axhline(3.5, color=FOREST, linestyle=":", linewidth=1.2)

    for i, (val, pt) in enumerate(zip(r_abs, p_txt)):
        ax.text(val + 0.015, i, pt, va="center", fontsize=8.4,
                fontweight="bold" if i in (0, 4) else "normal",
                color=CRIMSON if i == 0 else (FOREST if i == 4 else TEXT))

    ax.set_yticks(y)
    ax.set_yticklabels(vars_p, fontsize=8.8, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.12)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8])
    ax.set_xlabel("Strength of Negative Population Penalty  |partial r|  (Controlling for GDP/Capita & World Region)",
                  fontsize=8.8, color=MUTED, labelpad=6)
    ax.set_title("THE NATURAL PLACEBO PROOF: Absolute Questions Penalize Big Countries\n— Proportional Questions Do Not",
                 fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def fig09_external_benchmarks() -> str:
    """Page 10 (Content 9): Seven Thermometers in One Room — Same CSV, Opposite Direction."""
    fig, ax = plt.subplots(figsize=(9.2, 4.9), facecolor=CARD_BG)
    style_ax(ax, "x")

    b_lbls = [
        "World Bank: Government Effectiveness",
        "World Bank: Regulatory Quality",
        "World Bank: Control of Corruption",
        "Transparency Intl.: Corruption Perceptions (CPI)",
        "World Bank: Rule of Law",
        "Freedom House: Political Rights (held flat 2.0)",
        "V-Dem: Rule of Law Index  (v2x_rule)",
        "V-Dem: Electoral Democracy  (v2x_polyarchy)",
    ]
    scale_pct = [9.28, 5.52, 3.52, 2.00, 1.54, 0.00, -19.20, -26.90]
    raw_lbls = [
        "+9.3% of scale  (+0.464 surged)",
        "+5.5% of scale  (+0.276 improved)",
        "+3.5% of scale  (+0.176 improved)",
        "+2.0% of scale  (+2.0 pts improved)",
        "+1.5% of scale  (+0.077 improved)",
        "0.0%  (Flat 2.0; Lexical Index max 6.0)",
        "-19.2% of scale  (-31.8% relative drop)",
        "-26.9% of scale  (-41.4% relative drop)",
    ]
    b_cols = [FOREST if v > 0 else (SLATE if v == 0 else CRIMSON) for v in scale_pct]

    y = np.arange(len(b_lbls))
    ax.barh(y, scale_pct, height=0.58, color=b_cols, zorder=3)
    ax.axvline(0, color=TEXT, linewidth=1.2, zorder=4)
    ax.axhline(5.5, color=CRIMSON, linestyle=":", linewidth=1.1, alpha=0.8)

    ax.axvspan(0, 36, color=PALE_FOREST, alpha=0.18, zorder=1)
    ax.axvspan(-34, 0, color=PALE_TERRA, alpha=0.18, zorder=1)

    for i, (v, rl) in enumerate(zip(scale_pct, raw_lbls)):
        if v >= 0:
            ax.text(v + 0.9, i, rl, va="center", ha="left", fontsize=8.4,
                    fontweight="bold" if v > 0 else "normal",
                    color=FOREST if v > 0 else MUTED)
        else:
            ax.text(v / 2, i, f"{v:.1f}%", va="center", ha="center",
                    fontsize=8.4, fontweight="bold", color="white", zorder=5)
            ax.text(1.0, i, rl, va="center", ha="left",
                    fontsize=8.4, fontweight="bold", color=CRIMSON)

    ax.set_yticks(y)
    ax.set_yticklabels(b_lbls, fontsize=8.8, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(-34, 36)
    ax.set_xticks([-30, -20, -10, 0, 10, 20, 30])
    ax.set_xlabel("India 2013 -> 2024 Change Expressed as % of Each Index's Full Scale (All Inside V-Dem's Own v16 CSV)",
                  fontsize=8.7, color=MUTED, labelpad=6)
    ax.set_title("SEVEN THERMOMETERS IN ONE ROOM:\nIndependent Benchmarks Improved or Held Steady — While V-Dem Plunged",
                 fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def fig10_regional_drift() -> str:
    """Page 11 (Content 10): Asymmetric Retroactive Drift Across 179 Nations (v16 vs. Fixed v10)."""
    fig, ax = plt.subplots(figsize=(9.2, 4.75), facecolor=CARD_BG)
    style_ax(ax, "x")

    groups = [
        "Top-15 Most Populous Nations  (14 of 15)",
        "Sub-Saharan Africa  (n = 51)",
        "Middle East & North Africa  (n = 21)",
        "Eastern Europe & Central Asia  (n = 30)",
        "Latin America & Caribbean  (n = 25)",
        "Asia & Pacific  (n = 28)",
        "Western Europe & North America  (n = 24)",
    ]
    pcts = [93.3, 88.2, 85.7, 80.0, 72.0, 67.9, 50.0]
    cols = [CRIMSON, TERRA, TERRA, AMBER, AMBER, NAVY, FOREST]

    y = np.arange(len(groups))
    ax.barh(y, pcts, height=0.60, color=cols, zorder=3)
    ax.axvline(50.0, color=FOREST, linestyle="--", linewidth=1.6, zorder=4)
    ax.text(51.2, 6.42, "50% Unbiased Coin-Flip Expectation", fontsize=8.4, fontweight="bold", color=FOREST)

    for i, v in enumerate(pcts):
        extra = "  — EXACT SYMMETRY (EDI -0.0007, LDI +0.0020)" if v == 50.0 else ""
        ax.text(v + 1.2, i, f"{v:.1f}%{extra}", va="center", fontsize=8.4,
                fontweight="bold", color=FOREST if v == 50.0 else TEXT)

    ax.set_yticks(y)
    ax.set_yticklabels(groups, fontsize=8.9, color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 128)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Share of Countries Whose Fixed Historical Scores Were Revised Net Downward (v16 vs. v10)",
                  fontsize=8.8, color=MUTED, labelpad=6)
    ax.set_title("THE UNBALANCED YARDSTICK: Western Baselines Updated Symmetrically (50%)\n— Global South Shrank (68%–93%)",
                 fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=10)
    fig.tight_layout()
    return encode_fig(fig)


def fig11_india_history_rewritten() -> str:
    """Page 12 (Content 11): India's Shrinking Past (25/25 Years Down) + 4 Contradictory Breakdown Dates."""
    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(9.2, 5.45), facecolor=CARD_BG,
        gridspec_kw={"height_ratios": [1.85, 0.95]}
    )

    style_ax(ax_top, "y")
    yrs = np.array([2000, 2002, 2004, 2006, 2008, 2010, 2012, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2022, 2024])
    delta = np.array([-0.027, -0.028, -0.018, -0.018, -0.016, -0.060, -0.051, -0.074, -0.104, -0.124, -0.083, -0.075, -0.077, -0.060, -0.015, -0.017])

    ax_top.axhline(0.0, color=TEXT, linewidth=1.2, linestyle="--", zorder=3)
    ax_top.fill_between(yrs, delta, 0, color=LIGHT_TERRA, alpha=0.55, zorder=2)
    ax_top.plot(yrs, delta, color=CRIMSON, marker="o", linewidth=2.5, markersize=5.5, zorder=4)

    ax_top.annotate("2016 Trough: -0.124\nvs. earliest v7.0 release",
                    xy=(2016, -0.124), xytext=(2008.2, -0.122),
                    fontsize=8.4, fontweight="bold", color=CRIMSON,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor=CARD_BG, edgecolor=CRIMSON, lw=0.8),
                    arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2))
    ax_top.annotate("Fixed 2014 rank fell 14 spots\n(#59 -> #73); fixed 2019\nflipped 0.507 -> 0.430",
                    xy=(2019, -0.077), xytext=(2019.6, -0.118),
                    fontsize=8.1, fontweight="bold", color=NAVY,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor=PALE_NAVY, edgecolor=NAVY, lw=0.8),
                    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1))
    ax_top.text(2000.3, -0.008, "ZERO upward years (25 of 25 revised downward) — while factual Suffrage & Elected Officials moved 0.000",
                fontsize=8.3, fontweight="bold", color=NAVY)

    ax_top.set_ylim(-0.145, 0.018)
    ax_top.set_xlim(1999.5, 2024.7)
    ax_top.set_xticks([2000, 2004, 2008, 2012, 2014, 2016, 2018, 2020, 2022, 2024])
    ax_top.set_ylabel("India EDI Revision (v16 - Earliest)", fontsize=8.8, color=MUTED)
    ax_top.set_title("A. INDIA'S PAST KEEPS SHRINKING: Every Single Year (2000–2024) Was Retroactively Revised Downward",
                     fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=8)

    ax_bot.set_facecolor(CARD_BG)
    for sp in ("top", "right", "left", "bottom"):
        ax_bot.spines[sp].set_visible(False)
    ax_bot.set_xticks([])
    ax_bot.set_yticks([])
    ax_bot.set_xlim(0, 10)
    ax_bot.set_ylim(0, 2.2)

    ax_bot.plot([0.8, 9.2], [1.1, 1.1], color=BORDER, linewidth=3.0, zorder=1)
    boxes = [
        (1.3, "DR 2021", "Said: 2019", "First 'Electoral\nAutocracy' year", NAVY),
        (3.8, "DR 2022", "Said: 2020", "Contradicted its\nown CSV dataset!", TERRA),
        (6.3, "DR 2024", "Said: 2018", "Contradicted its\nown CSV dataset!", TERRA),
        (8.7, "DR 2025–26", "Said: 2017", "Rewrote 2017–18\nafter the fact", CRIMSON),
    ]
    for cx, rep, yr_said, sub, col in boxes:
        rect = mpatches.FancyBboxPatch((cx - 1.05, 0.25), 2.1, 1.55,
                                       boxstyle="round,pad=0.08,rounding_size=0.14",
                                       facecolor=CREAM, edgecolor=col, linewidth=1.6, zorder=2)
        ax_bot.add_patch(rect)
        ax_bot.text(cx, 1.52, rep, ha="center", va="center", fontsize=8.5, fontweight="bold", color=col, zorder=3)
        ax_bot.text(cx, 1.10, yr_said, ha="center", va="center", fontsize=10.4, fontweight="bold", color=TEXT, zorder=3)
        ax_bot.text(cx, 0.56, sub, ha="center", va="center", fontsize=7.6, color=MUTED, zorder=3)

    ax_bot.set_title("B. THE SELF-EDITING ALMANAC: Official V-Dem Reports Printed 4 Contradictory Breakdown Dates for India",
                     fontsize=9.4, fontweight="bold", color=NAVY, loc="left", pad=2)

    fig.tight_layout(h_pad=1.3)
    return encode_fig(fig)


def fig12_copi_dissent_and_rhetoric() -> str:
    """Page 13 (Content 12): 4-of-5 Co-PI Dissent (68% vs 95%) & 6.11x Alarmism Surge (v1.4.0)."""
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.2, 5.95), facecolor=CARD_BG,
        gridspec_kw={"height_ratios": [1.05, 1.1]}
    )

    style_ax(ax1, "y")
    cats = ["Liberal Dem.\n(10-yr decline)", "Electoral Dem.\n(10-yr decline)",
            "Clean Elections\n(10-yr decline)", "Liberal Dem.\n(1-yr decline)", "Electoral Dem.\n(1-yr decline)"]
    d68 = [52, 51, 23, 3, 4]
    d95 = [24, 22, 12, 0, 2]
    x = np.arange(len(cats))
    w = 0.35
    ax1.bar(x - w / 2, d68, width=w, color=TERRA, label="Democracy Report Rule (Loose 68% HPD)", zorder=3)
    ax1.bar(x + w / 2, d95, width=w, color=NAVY, label="Standard Social Science (95% Confidence Interval)", zorder=3)
    for i, (a, b) in enumerate(zip(d68, d95)):
        ax1.text(i - w / 2, a + 1.4, str(a), ha="center", fontsize=8.7, fontweight="bold", color=TERRA)
        ax1.text(i + w / 2, b + 1.4, str(b), ha="center", fontsize=8.7, fontweight="bold", color=NAVY)
    ax1.annotate("-53.8% fewer\ndeclines!", xy=(0.18, 29), xytext=(1.42, 43),
                 fontsize=8.2, fontweight="bold", color=NAVY,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=PALE_NAVY, edgecolor=NAVY, lw=0.8),
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1))
    ax1.annotate("ZERO nations\n(0 of 179)!", xy=(3.18, 5.5), xytext=(2.85, 31),
                 fontsize=8.2, fontweight="bold", color=FOREST,
                 bbox=dict(boxstyle="round,pad=0.26", facecolor=PALE_FOREST, edgecolor=FOREST, lw=0.8),
                 arrowprops=dict(arrowstyle="->", color=FOREST, lw=1.1))
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.6)
    ax1.set_ylim(0, 68)
    ax1.set_ylabel("Declining Nations (of 179)", fontsize=8.8, color=MUTED)
    ax1.set_title("A. CO-PI REPLICATION: Switching from Loose 68% to Standard 95%\nCuts Declines in Half (and 1-Yr LDI Drops to Zero)",
                  fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.legend(loc="upper right", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=8.1)

    style_ax(ax2, "y")
    dr_yrs = np.arange(2017, 2027)
    alarm = [18.4, 21.3, 34.9, 66.2, 49.2, 80.4, 68.6, 69.2, 112.3, 97.9]
    uncert = [7.6, 8.2, 7.6, 15.3, 11.1, 6.9, 8.8, 12.5, 10.2, 8.3]

    ax2.plot(dr_yrs, alarm, color=CRIMSON, marker="o", linewidth=2.7, markersize=5.8,
             label="Alarmist Rhetoric (terms per 10,000 words)", zorder=4)
    ax2.plot(dr_yrs, uncert, color=NAVY, linestyle="--", marker="s", linewidth=2.2, markersize=5.0,
             label="Uncertainty / Caveat Language (terms per 10,000 words)", zorder=4)
    ax2.axvspan(2024.5, 2026.45, color=PALE_TERRA, alpha=0.65, zorder=1)
    ax2.text(2025.45, 154, "Stage 2 Institutional Split\n(All-caps DISCLAIMER\ndistances V-Dem Institute)",
             ha="center", va="center", fontsize=7.6, color=CRIMSON, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.25", facecolor=CARD_BG, edgecolor=CRIMSON, lw=0.7, alpha=0.95))
    ax2.annotate("6.11x surge\n(18.4 -> 112.3)", xy=(2024.92, 112.3), xytext=(2021.25, 116),
                 fontsize=8.3, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.28", facecolor=CARD_BG, edgecolor=CRIMSON, lw=0.8),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2))
    ax2.set_xticks(dr_yrs)
    ax2.set_xticklabels([f"DR {y}" for y in dr_yrs], fontsize=8.4)
    ax2.set_xlim(2016.6, 2026.55)
    ax2.set_ylim(0, 186)
    ax2.set_yticks([0, 40, 80, 120, 160])
    ax2.set_ylabel("Terms per 10,000 Words", fontsize=8.8, color=MUTED)
    ax2.set_title("B. ADVOCACY DRIFT (372,110 Tokens / 303,083 Alpha Words): Alarmist Language Surged 6.11x\nWhile Uncertainty Language Stayed Flat",
                  fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.legend(loc="upper left", frameon=True, facecolor=CARD_BG, edgecolor=BORDER, fontsize=8.1)

    fig.tight_layout(h_pad=1.5)
    return encode_fig(fig)


def fig13_india_effect_and_popoviciu() -> str:
    """Page 14 (Content 13): The India Effect (63.1%) & The 6-Year Impossible Math Bug."""
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.2, 5.55), facecolor=CARD_BG,
        gridspec_kw={"height_ratios": [0.9, 1.35]}
    )

    style_ax(ax1, "x")
    lbls = [
        "All 179 Countries Combined\n(Global drop: 52.2% -> 26.4%)",
        "Excluding India Alone\n(Rest of Earth: 178 nations)",
    ]
    vals = [25.74, 9.51]
    ax1.barh(lbls, vals, height=0.52, color=[CRIMSON, NAVY], zorder=3)
    ax1.text(25.74 + 0.9, 0, "-25.74 percentage points (India alone = 63.1% of global headline!)",
             va="center", fontsize=8.3, fontweight="bold", color=CRIMSON)
    ax1.text(9.51 + 0.9, 1, "-9.51 percentage points (Drop shrinks nearly two-thirds without India)",
             va="center", fontsize=8.3, fontweight="bold", color=NAVY)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 74)
    ax1.set_xticks([0, 10, 20, 30, 40])
    ax1.set_xlabel("Drop in Global Population Share Living in Democracies, 2012–2025 (Percentage Points)",
                   fontsize=8.7, color=MUTED)
    ax1.set_title("A. 'THE INDIA EFFECT': One Binary Reclassification Drives 63.1%\nof the World's Democratic Decline Headline",
                  fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=7)

    style_ax(ax2, "y")
    vers = ["v9\n(2019)", "v10\n(2020)", "v11\n(2021)", "v12\n(2022)", "v13\n(2023)", "v14\n(2024)", "v15\n(2025)", "v16\n(2026)"]
    sds = [0.632, 0.633, 0.633, 0.633, 0.633, 0.632, 0.103, 0.104]
    cols = [CRIMSON] * 6 + [FOREST] * 2
    bars = ax2.bar(vers, sds, width=0.56, color=cols, zorder=3)
    ax2.axhline(0.50, color=TEXT, linestyle="--", linewidth=1.6, zorder=4)
    ax2.axhspan(0.50, 0.88, color=PALE_TERRA, alpha=0.35, zorder=1)

    ax2.annotate("Popoviciu's Strict\nCeiling (0.50)\nImpossible for ANY\n[0, 1] variable!",
                 xy=(6.5, 0.503), xytext=(6.5, 0.70),
                 ha="center", va="center", fontsize=7.9, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.30", facecolor=CARD_BG, edgecolor=CRIMSON, lw=0.85),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2), zorder=5)

    for i, (b, v) in enumerate(zip(bars, sds)):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}",
                 ha="center", fontsize=8.4, fontweight="bold", color=CRIMSON if i < 6 else FOREST)

    ax2.text(2.5, 0.77, "6 Straight Years Impossible Across 179/179 Nations (113,523 All-Yr Cells)",
             ha="center", fontsize=8.5, fontweight="bold", color=CRIMSON,
             bbox=dict(boxstyle="round,pad=0.28", facecolor=CARD_BG, edgecolor=CRIMSON, lw=0.8))
    ax2.text(6.5, 0.28, "Silently fixed\n(Zero errata issued)",
             ha="center", fontsize=8.3, fontweight="bold", color=FOREST,
             bbox=dict(boxstyle="round,pad=0.28", facecolor=PALE_FOREST, edgecolor=FOREST, lw=0.8))

    ax2.set_ylim(0, 0.88)
    ax2.set_yticks([0.0, 0.2, 0.4, 0.5, 0.6, 0.8])
    ax2.set_ylabel("Median Deliberative Index SD", fontsize=8.8, color=MUTED)
    ax2.set_title("B. QUALITY-CONTROL SMOKING GUN: Mathematically Impossible Error Bars\nShipped in Official CSVs for 6 Years",
                  fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=7)

    fig.tight_layout(h_pad=1.5)
    return encode_fig(fig)


def fig14_three_question_litmus() -> str:
    """Page 15 (Content 14): Visual Infographic — The 3-Question Litmus Test for Any Global Ranking."""
    fig, ax = plt.subplots(figsize=(9.2, 2.35), facecolor=CARD_BG)
    ax.set_facecolor(CARD_BG)
    for sp in ("top", "right", "left", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.5)

    cards = [
        (0.15, "STEP 1 · MARGIN OF ERROR", "How wide is the error band?",
         "Never react to an integer rank (#106)\nwithout checking how many nations\noverlap its uncertainty interval (#92–#120).", NAVY),
        (3.55, "STEP 2 · THE JURY", "Who is in the room?",
         "Check effective sample size (Kish N_eff),\ncross-regional bridges (India = 0/21),\nand coder disagreement (SD = 1.11).", TERRA),
        (6.95, "STEP 3 · CROSS-CHECK", "Do independent data agree?",
         "Compare against World Bank WGI,\nballot-box turnover (640M voters), and\n95% confidence intervals before sharing.", FOREST),
    ]
    for x0, tag, head, body, col in cards:
        box = mpatches.FancyBboxPatch((x0, 0.15), 2.9, 2.15,
                                      boxstyle="round,pad=0.06,rounding_size=0.14",
                                      facecolor=CREAM, edgecolor=col, linewidth=1.8, zorder=2)
        ax.add_patch(box)
        bar = mpatches.FancyBboxPatch((x0, 1.88), 2.9, 0.42,
                                      boxstyle="round,pad=0.06,rounding_size=0.12",
                                      facecolor=col, edgecolor=col, linewidth=0.5, zorder=3)
        ax.add_patch(bar)
        ax.text(x0 + 1.45, 2.09, tag, ha="center", va="center", fontsize=8.3, fontweight="bold", color="white", zorder=4)
        ax.text(x0 + 1.45, 1.46, head, ha="center", va="center", fontsize=9.8, fontweight="bold", color=TEXT, zorder=4)
        ax.text(x0 + 1.45, 0.76, body, ha="center", va="center", fontsize=8.0, color=MUTED, linespacing=1.35, zorder=4)

    for ax_x in (3.16, 6.56):
        ax.annotate("", xy=(ax_x + 0.30, 1.22), xytext=(ax_x, 1.22),
                    arrowprops=dict(arrowstyle="->,head_width=0.28,head_length=0.28", color=SLATE, lw=2.0))

    fig.tight_layout(pad=0.2)
    return encode_fig(fig)


# ---------------------------------------------------------------------------
# HTML BUILDER (17 PAGES: COVER + 15 ILLUSTRATED CONTENT PAGES + BACK COVER)
# ---------------------------------------------------------------------------

def build_html(charts: dict[str, str], front_cover_uri: str, back_cover_uri: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Is India Really an “Autocracy”? — A Visual Guide to V-Dem’s #106 Ranking</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 11mm 12mm;
  }}
  @page cover {{
    size: A4 portrait;
    margin: 0;
  }}
  @page backcover {{
    size: A4 portrait;
    margin: 0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Lato", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: {CREAM};
    color: {TEXT};
    margin: 0;
    padding: 0;
    line-height: 1.50;
    font-size: 11.4px;
  }}

  /* ---------- FULL-BLEED COVER & BACK COVER ---------- */
  .cover-page {{
    page: cover;
    position: relative;
    width: 210mm;
    height: 296.5mm;
    overflow: hidden;
    background: {CREAM};
    page-break-after: always;
    break-after: page;
  }}
  .backcover-page {{
    page: backcover;
    position: relative;
    width: 210mm;
    height: 296.5mm;
    overflow: hidden;
    background: {CREAM};
    page-break-before: always;
    break-before: page;
  }}
  .full-bleed-bg {{
    position: absolute;
    top: 0;
    left: 0;
    width: 210mm;
    height: 297mm;
    object-fit: cover;
    z-index: 1;
  }}
  .cover-top {{
    position: relative;
    z-index: 2;
    padding: 15mm 18mm 0 18mm;
  }}
  .cover-kicker-bar {{
    width: 100%;
    border-collapse: collapse;
    border-bottom: 1.8px solid {NAVY};
    margin-bottom: 9.5mm;
  }}
  .cover-kicker-bar td {{
    padding-bottom: 3.2mm;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: {TERRA};
  }}
  .cover-title {{
    font-family: "Noto Serif", Georgia, "Times New Roman", serif;
    font-size: 38px;
    line-height: 1.12;
    font-weight: 700;
    color: {NAVY};
    margin: 0 0 4.8mm 0;
    letter-spacing: -0.01em;
  }}
  .cover-subtitle {{
    font-family: "Noto Serif", Georgia, "Times New Roman", serif;
    font-size: 16.5px;
    line-height: 1.38;
    font-weight: 400;
    color: {TERRA};
    margin: 0 0 5mm 0;
  }}
  .cover-deck {{
    font-size: 12px;
    line-height: 1.55;
    color: {MUTED};
    margin: 0 0 6mm 0;
    max-width: 168mm;
  }}
  .cover-pill {{
    display: inline-block;
    background: rgba(251, 249, 245, 0.90);
    border: 1px solid {BORDER};
    border-left: 3px solid {NAVY};
    border-radius: 4px;
    padding: 4px 10px;
    margin-right: 7px;
    font-size: 9.6px;
    font-weight: 700;
    color: {NAVY};
    letter-spacing: 0.03em;
  }}
  .cover-pill.terra {{ border-left-color: {TERRA}; }}
  .cover-pill.forest {{ border-left-color: {FOREST}; }}
  .cover-bottom {{
    position: absolute;
    left: 18mm;
    right: 18mm;
    bottom: 11mm;
    z-index: 2;
    border-top: 1px solid rgba(27, 54, 93, 0.25);
    padding-top: 3.5mm;
  }}
  .cover-bottom table {{
    width: 100%;
    border-collapse: collapse;
  }}
  .cover-bottom td {{
    font-size: 9.5px;
    color: {NAVY};
    font-weight: 600;
  }}

  .back-content {{
    position: relative;
    z-index: 2;
    padding: 25mm 20mm 0 20mm;
    text-align: center;
  }}
  .back-eyebrow {{
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {TERRA};
    margin-bottom: 6mm;
  }}
  .back-quote {{
    font-family: "Noto Serif", Georgia, "Times New Roman", serif;
    font-size: 21px;
    line-height: 1.42;
    color: {NAVY};
    margin: 0 auto 6.5mm auto;
    max-width: 152mm;
  }}
  .back-rule {{
    width: 34mm;
    height: 2px;
    background: {TERRA};
    margin: 0 auto 6.5mm auto;
  }}
  .back-summary {{
    font-size: 11.6px;
    line-height: 1.58;
    color: {MUTED};
    margin: 0 auto 8.5mm auto;
    max-width: 148mm;
  }}
  .back-meta-table {{
    width: 100%;
    max-width: 156mm;
    margin: 0 auto;
    border-collapse: separate;
    border-spacing: 9px 0;
    table-layout: fixed;
  }}
  .back-meta-card {{
    background: rgba(251, 249, 245, 0.90);
    border: 1px solid {BORDER};
    border-top: 3px solid {NAVY};
    border-radius: 5px;
    padding: 10px 11px;
    text-align: left;
    vertical-align: top;
  }}
  .back-meta-card.terra {{ border-top-color: {TERRA}; }}
  .back-meta-card.forest {{ border-top-color: {FOREST}; }}
  .back-meta-card .k {{
    font-size: 8.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: {SLATE};
    margin-bottom: 4px;
  }}
  .back-meta-card .v {{
    font-size: 10.1px;
    color: {TEXT};
    line-height: 1.42;
  }}

  /* ---------- INTERIOR EDITORIAL PAGES ---------- */
  .page {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 18px 22px 15px 22px;
    page-break-after: always;
    break-after: page;
  }}
  .page.last-content {{
    page-break-after: auto;
    break-after: auto;
  }}
  table.topbar {{
    width: 100%;
    border-collapse: collapse;
    border-bottom: 2.5px solid {NAVY};
    margin-bottom: 12px;
  }}
  table.topbar td {{
    padding: 0 0 6px 0;
    vertical-align: middle;
  }}
  .eyebrow {{
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: {TERRA};
  }}
  .badge {{
    display: inline-block;
    background: {NAVY};
    color: #ffffff;
    padding: 3px 9px;
    border-radius: 4px;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }}
  h1 {{
    font-family: "Noto Serif", Georgia, "Times New Roman", serif;
    font-size: 26px;
    line-height: 1.18;
    color: {NAVY};
    margin: 2px 0 9px 0;
  }}
  h2 {{
    font-family: "Noto Serif", Georgia, "Times New Roman", serif;
    font-size: 20.5px;
    line-height: 1.2;
    color: {NAVY};
    margin: 2px 0 7px 0;
  }}
  .lead {{
    font-size: 12.1px;
    color: {MUTED};
    margin: 0 0 12px 0;
  }}
  .analogy {{
    background: {PALE_AMBER};
    border-left: 4px solid {AMBER};
    border-radius: 0 6px 6px 0;
    padding: 9px 13px;
    margin: 0 0 12px 0;
    font-size: 11.2px;
  }}
  .analogy strong {{ color: {AMBER}; text-transform: uppercase; font-size: 9.8px; letter-spacing: 0.05em; }}
  table.cols {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 10px 0;
    margin: 10px -10px;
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
    padding: 11px 8px;
    text-align: center;
  }}
  .kpi.terra {{ border-top-color: {TERRA}; }}
  .kpi.forest {{ border-top-color: {FOREST}; }}
  .kpi.amber {{ border-top-color: {AMBER}; }}
  .kpi .num {{
    font-family: "Noto Serif", Georgia, serif;
    font-size: 20px;
    font-weight: 700;
    color: {NAVY};
    line-height: 1.15;
  }}
  .kpi.terra .num {{ color: {TERRA}; }}
  .kpi.forest .num {{ color: {FOREST}; }}
  .kpi.amber .num {{ color: {AMBER}; }}
  .kpi .lbl {{
    font-size: 9.8px;
    color: {MUTED};
    margin-top: 4px;
    line-height: 1.3;
  }}
  .chart-wrap {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 7px;
    padding: 9px 11px;
    margin: 10px 0 12px 0;
    text-align: center;
  }}
  .chart-wrap img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .caption {{
    font-size: 9.3px;
    color: {SLATE};
    text-align: left;
    margin-top: 6px;
    line-height: 1.35;
  }}
  .card {{
    background: {CREAM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 11px 13px;
    font-size: 11.1px;
  }}
  .card .ctitle {{
    font-size: 10.4px;
    font-weight: 700;
    color: {NAVY};
    text-transform: uppercase;
    letter-spacing: 0.05em;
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
    padding: 10px 13px;
    margin: 10px 0;
    font-size: 11.1px;
  }}
  .callout.forest {{ border-left-color: {FOREST}; background: {PALE_FOREST}; }}
  .callout.navy {{ border-left-color: {NAVY}; background: {PALE_NAVY}; }}
  .callout strong {{ color: {NAVY}; }}
  .dark-banner {{
    background: {NAVY};
    color: #f8fafc;
    border-radius: 6px;
    padding: 11px 14px;
    font-size: 11.3px;
    margin-top: 11px;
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
  table.data {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0;
    font-size: 10.6px;
  }}
  table.data th {{
    background: {NAVY};
    color: #ffffff;
    text-align: left;
    padding: 7px 9px;
    font-size: 9.8px;
    letter-spacing: 0.03em;
    text-transform: uppercase;
  }}
  table.data td {{
    padding: 6.5px 9px;
    border-bottom: 1px solid {BORDER};
    vertical-align: top;
  }}
  table.data tr:nth-child(even) td {{
    background: {CREAM};
  }}
  ul.clean {{
    margin: 4px 0 0 0;
    padding-left: 17px;
  }}
  ul.clean li {{
    margin-bottom: 6.5px;
    font-size: 10.9px;
  }}
  code {{
    font-family: "Noto Sans Mono", "Liberation Mono", monospace;
    font-size: 9.8px;
    background: #ece6da;
    padding: 1px 4px;
    border-radius: 3px;
    color: {NAVY};
  }}
  table.footer {{
    width: 100%;
    border-collapse: collapse;
    border-top: 1px solid {BORDER};
    margin-top: 12px;
  }}
  table.footer td {{
    padding-top: 6px;
    font-size: 9px;
    color: {SLATE};
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: FULL-BLEED FRONT COVER ==================== -->
<section class="cover-page">
  <img class="full-bleed-bg" src="{front_cover_uri}" alt="Abstract Front Cover Artwork">
  <div class="cover-top">
    <table class="cover-kicker-bar"><tr>
      <td>V-Dem Audit Trilogy &middot; Plain-English Visual Guide</td>
      <td style="text-align:right; color:{NAVY};">Release v1.4.0 &middot; January 2027</td>
    </tr></table>

    <h1 class="cover-title">Is India Really an “Autocracy”?</h1>
    <div class="cover-subtitle">A Visual, Plain-English Guide to V-Dem’s “#106” Ranking—and What Its Own Public Data Actually Show</div>
    <p class="cover-deck">An independent open-science audit of 36 official V-Dem datasets (23.9&nbsp;GB), 824,711 raw expert ratings, and 10 Annual Democracy Reports—translated into 14 clear charts for everyday readers.</p>

    <div>
      <span class="cover-pill">179 Nations Audited</span>
      <span class="cover-pill terra">14 Visual Explainers</span>
      <span class="cover-pill forest">100% Open &amp; Reproducible</span>
    </div>
  </div>

  <div class="cover-bottom">
    <table><tr>
      <td>Ajay Kumar &middot; mutursprache.de (ISSN 3056-6541)</td>
      <td style="text-align:right; color:{MUTED};">github.com/ruralhuman/vdem-v16-audit-india &middot; CC BY-SA 4.0</td>
    </tr></table>
  </div>
</section>

<!-- ==================== PAGE 2: EXECUTIVE OVERVIEW & THE CORE PARADOX ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">V-Dem Audit Trilogy &middot; Full Illustrated Guide for Non-Experts</td>
    <td style="text-align:right;"><span class="badge">Page 2 of 17</span></td>
  </tr></table>

  <h1>Why V-Dem’s “#106 Autocracy” Tag for India Should Be Questioned</h1>
  <p class="lead">Media headlines treat V-Dem’s ranking of India (#106 of 179; “Electoral Autocracy”) as a settled scientific verdict. We audited every official V-Dem dataset from 2016–2026 (36 files, 23.9 GB), 824,711 raw expert records, and all 10 Annual Democracy Reports (372,110 PDF tokens / 303,083 alpha words; 43 rules, 71 verified QA hits). Every page ahead explains one key finding—visually and in plain English.</p>

  <table class="cols"><tr>
    <td class="kpi terra">
      <div class="num">#106</div>
      <div class="lbl">Point rank inside a <b>#92–#120</b> statistical tie (95% span)</div>
    </td>
    <td class="kpi forest">
      <div class="num">1.00 / 0.996</div>
      <div class="lbl">Factual Suffrage &amp; Elected Officials anchors (0.000 change)</div>
    </td>
    <td class="kpi amber">
      <div class="num">25 of 25</div>
      <div class="lbl">Past India years (2000–24) retroactively revised downward</div>
    </td>
    <td class="kpi">
      <div class="num">4 of 5</div>
      <div class="lbl">V-Dem Co-Founders dissented in back pages of reports</div>
    </td>
  </tr></table>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f01']}" alt="The Core Paradox">
    <div class="caption"><b>Figure 1:</b> V-Dem v16’s own official original-scale scores (<code>*_osp</code>, 0–4) for India in 2025. Five core democratic pillars score 3/4 or 4/4 (note: <code>v2elrgstry</code> &amp; <code>v2elfrfair</code> reflect India's 2024 election cycle, and <code>v2elrgstry</code> is flagged unconverged in v16)—while three subjective “drag” indicators pull the composite down.</div>
  </div>

  <table class="cols"><tr>
    <td class="card navy-top">
      <div class="ctitle">White Paper I &middot; v16 Snapshot</div>
      Audited 7 manuals, the 406 MB Country-Year CSV &amp; 824,711 coder rows. Documented 14 measurement flaws: shrinking juries, selective exit, South Asian Silo, population penalty &amp; multiplicative cliff.
    </td>
    <td class="card terra-top">
      <div class="ctitle">White Paper II &middot; v5–v16 History</div>
      Audited 36 historical CSVs (23.9 GB). Proved 25/25 India years drifted downward silently inside error bands while factual voting anchors moved 0.000—and reports printed 4 contradictory breakdown dates.
    </td>
    <td class="card forest-top">
      <div class="ctitle">White Paper III &middot; 179 Nations</div>
      Scaled globally across 179 polities &amp; 10 Democracy Reports. Found regional drift asymmetry (West 50% vs. Global South 68–93%), 92% judicial <i>N</i><sub>eff</sub> collapse, 6.11&times; alarmism surge &amp; a 6-year math bug.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Fair Boundary</span>
    Questioning a flawed yardstick does <b>not</b> dismiss genuine, healthy debates about media, courts, or civil society in India. It insists on honest statistics before turning a small, deadlocked survey into a headline label for 1.45 billion people.
  </div>

  <table class="footer"><tr>
    <td>Ajay Kumar &middot; mutursprache.de (ISSN 3056-6541) &middot; CC BY-SA 4.0</td>
    <td style="text-align:right;">Open Code &amp; Hashes: github.com/ruralhuman/vdem-v16-audit-india (v1.4.0)</td>
  </tr></table>
</section>

<!-- ==================== PAGE 3: THE BLURRY PHOTO-FINISH ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 1 &middot; False Precision &amp; Uncertainty Bands</td>
    <td style="text-align:right;"><span class="badge">Page 3 of 17</span></td>
  </tr></table>

  <h2>Is “Rank #106” a Sharp Verdict—or a Blurry 28-Rank Crowd?</h2>
  <p class="lead">When you read that India ranks #106, it sounds as exact as a scoreboard. In reality, V-Dem’s own uncertainty bars reveal a massive tie across 26 countries—and a razor-thin boundary that twelve nations straddle simultaneously.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; The Out-of-Focus Photo Finish:</strong> Imagine 26 marathon runners crossing the finish line in a tight pack while the camera is blurry—and then a newspaper prints “India finished 106th!” as if the photo were crystal clear.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f02']}" alt="28-Rank Tie Band">
    <div class="caption"><b>Figure 2:</b> Official 2025 Electoral Democracy scores (<code>v2x_polyarchy</code>) with V-Dem’s 68% highest posterior density (HPD) intervals. Any country whose bar touches the shaded terracotta band is statistically indistinguishable from India at the 68% level.</div>
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">25 Nations Overlap India’s Band</div>
      India’s 2025 score is <b>0.377</b> with an official 68% uncertainty band of <b>[0.333, 0.422]</b>. Twenty-five nations—from #92 Sierra Leone, #93 Mexico, #95 Indonesia, and #99 Hungary down to #119 Serbia—overlap this band.
    </td>
    <td class="card navy-top">
      <div class="ctitle">20,000-Draw Global Simulation</div>
      Sampling all 179 countries across their published uncertainty intervals places India’s median global rank at <b>#105</b>, with a 68% rank span of <b>#98–#111</b> and a standard 95% sensitivity span of <b>#92–#120</b> (a 28-spot window).
    </td>
    <td class="card forest-top">
      <div class="ctitle">12 Nations Straddle the 0.50 Cliff</div>
      Even the “Democracy vs. Autocracy” cutoff is blurry: three labeled democracies (#85 Fiji, #86 Nigeria, #87 Malaysia) have error bars dipping <em>below</em> 0.50, while nine labeled autocracies (#88–#96, incl. Mexico &amp; Indonesia) reach <em>above</em> 0.50.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “If V-Dem’s own error bars tie India with 25 other countries across a 28-rank span (#92–#120), why do headlines report #106 as a laser-precise verdict?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaw #9) &amp; Global Sensitivity Rerank Diagnostic (N = 179, 20,000 draws)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 4: THE MULTIPLYING REPORT CARD ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 2 &middot; How Index Math Manufactures a Binary Label</td>
    <td style="text-align:right;"><span class="badge">Page 4 of 17</span></td>
  </tr></table>

  <h2>The Multiplying Report Card: Passing by Addition, Failing by Multiplication</h2>
  <p class="lead">V-Dem combines five democratic pillars (Suffrage, Elected Officials, Clean Elections, Freedom of Association, Freedom of Expression) into one score. How you combine decimals changes whether a country lands above or below the 0.50 “Autocracy” cliff.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; Multiplying Exam Grades:</strong> Suppose a student scores 100%, 100%, 59%, 50%, and 46% on five exams. Their average is a solid <b>71% (Pass)</b>. Multiply India’s five unrounded pillar means together (1.000 &times; 0.996 &times; 0.586 &times; 0.495 &times; 0.458) and the product crashes to <b>13.2% (Fail)</b>—and V-Dem’s draw-wise MCMC multiplication pulls published <code>v2x_mpi</code> even lower to <b>12.3%</b>.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f03']}" alt="Formula Cliff">
    <div class="caption"><b>Figure 3:</b> India’s 2025 scores computed from the <em>exact same five underlying pillars</em> using additive vs. multiplicative formulas, plus the downstream effect of V-Dem’s <code>^1.585</code> exponent on Liberal Democracy (<code>v2x_libdem</code>).</div>
  </div>

  <table class="data">
    <thead>
      <tr>
        <th>Formula Choice</th>
        <th>India 2025 Score</th>
        <th>Above 0.50 Cutoff?</th>
        <th>What It Shows in Plain English</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>Equal 5-Pillar Average</b></td>
        <td><b>0.707</b></td>
        <td><b style="color:{FOREST};">Yes (+0.207 above)</b></td>
        <td>Factual pillars (Suffrage 1.00, Elected Officials 0.996) keep the simple average solidly democratic.</td>
      </tr>
      <tr>
        <td><b>V-Dem Additive Index (<code>v2x_api</code>)</b></td>
        <td><b>0.631</b></td>
        <td><b style="color:{FOREST};">Yes (+0.131 above)</b></td>
        <td>Even V-Dem’s own weighted additive component places India well above 0.50.</td>
      </tr>
      <tr>
        <td><b>Multiplicative Half (<code>v2x_mpi</code>)</b></td>
        <td><b>0.123</b></td>
        <td><b style="color:{CRIMSON};">No (-80.5% vs. API; -75.1% vs. 2010)</b></td>
        <td>Multiplying decimals below 1.0 compounds penalties steeply—dragging the half-score near zero.</td>
      </tr>
      <tr>
        <td><b>Official Blend (<code>v2x_polyarchy</code>)</b></td>
        <td><b>0.377</b></td>
        <td><b style="color:{CRIMSON};">No (“Autocracy”)</b></td>
        <td>Averaging 0.631 (additive) and 0.123 (multiplicative) pulls India below the 0.50 cliff.</td>
      </tr>
      <tr>
        <td><b>Liberal Democracy (<code>v2x_libdem</code>)</b></td>
        <td><b>0.260</b> (vs. 0.476 linear)</td>
        <td><b style="color:{CRIMSON};">Compounded</b></td>
        <td>An arbitrary <code>^1.585</code> exponent magnifies the drop when feeding EDI into Liberal Democracy.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout navy">
    <strong>Crucial Fair Nuance (Rank vs. Label):</strong> Switching from multiplication to simple addition does <em>not</em> dramatically boost India’s relative rank (it remains roughly #106–#107 because other mid-table countries also rise). What the multiplicative formula directly manufactures is India’s crossing below 0.50 into the stark binary <b>“Electoral Autocracy”</b> category.
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaw #12) &middot; V-Dem v16 Country-Year Core Dataset</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 5: SHRINKING EXPERT ROOM & SELECTIVE WALKOUT ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 3 &middot; Who Is Actually Grading India?</td>
    <td style="text-align:right;"><span class="badge">Page 5 of 17</span></td>
  </tr></table>

  <h2>The Shrinking Expert Room &amp; Selective Walkout</h2>
  <p class="lead">V-Dem’s flagship scores are not counts of ballots, court rulings, or laws—they are an anonymous expert survey. Over the last decade, more than half of India’s expert panel disappeared, and the most positive raters exited first.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; The Restaurant Review Walkout:</strong> Imagine a café rated 4.5 stars by 39 diners. Over time, 23 satisfied regulars stop posting reviews, leaving mostly frustrated critics. Even if the food only changed slightly, the average star rating plunges.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f04']}" alt="Shrinking Expert Panel">
    <div class="caption"><b>Figure 4:</b> Unique active India coders in V-Dem v16 fell from 39 (2010–12) and 35 (2013–14) down to 21 (2024) and 16 (2025). Core panels shrank 48.2% on average, with High Courts and Transparent Laws hitting the 5-coder minimum floor.</div>
  </div>

  <table class="cols"><tr>
    <td class="card amber-top">
      <div class="ctitle">Optimists Left First (Selective Exit)</div>
      On <b>13 of 20</b> core indicators, coders who later exited rated India significantly higher in 2013–14 than those who stayed—<b>+0.86 points</b> higher on Elections (4.00 vs. 3.14) and <b>+0.75</b> higher on EMB Autonomy. Exit alone explains <b>16%–32%</b> of raw drops (and 100% of Opposition Autonomy).
    </td>
    <td class="card navy-top">
      <div class="ctitle">The Ivory-Tower Filter</div>
      V-Dem’s own manuals disclose that <b>85%</b> of coders are academics (75% hold PhDs) and <b>81%</b> code in English. <b>Zero</b> South Asian languages are supported, <b>0 of 9</b> Regional Centers are located in South Asia, and demographic/ideological coder surveys (PSQ) are <b>100% withheld</b>.
    </td>
  </tr></table>

  <div class="callout forest">
    <strong>Fair Nuance (No Overclaiming):</strong> Selective walkout does <em>not</em> explain the entire drop. Remaining coders genuinely lowered their scores on several metrics (on 2014&rarr;2024 elections, all-coder mean fell <b>3.37 &rarr; 2.57</b>: 28.3% from selective exit <b>3.37 &rarr; 3.14</b>, and 71.7% from within-stayer decline <b>3.14 &rarr; 2.57</b>). The issue is that panel attrition and ideological self-selection systematically amplify the decline—and readers are never warned how thin the room has become.
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #1, #2 &amp; #7) &middot; V-Dem v16 Coder-Level Dataset (824,711 rows)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 6: ZERO CONSENSUS INSIDE THE ROOM ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 4 &middot; Expert Disagreement &amp; Polarization</td>
    <td style="text-align:right;"><span class="badge">Page 6 of 17</span></td>
  </tr></table>

  <h2>Zero Consensus: Inside India’s Deadlocked Expert Room</h2>
  <p class="lead">Headlines assume “the experts agree.” Looking at the raw 0-to-4 ballots cast by individual India coders shows the exact opposite: experts grading the exact same year regularly spread across every possible score simultaneously.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; Averaging a Four-Way Argument:</strong> If 8 movie critics give a film two 0s, two 1s, two 2s, and two 3s, reporting an “average consensus of 1.5 stars” hides the fact that the room could not agree on anything at all.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f05']}" alt="Raw Vote Polarization">
    <div class="caption"><b>Figure 5:</b> Exact distribution of raw 0–4 expert ratings for India in V-Dem v16. Numbers inside each bar show the exact headcount of anonymous coders choosing that score.</div>
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">Single-Person Leverage</div>
      On 5-coder panels (High Courts, Transparent Laws), dropping just <b>one anonymous individual</b> shifts the raw average by up to <b>12.5% (&plusmn;0.50 points)</b>. On 2024 Elections, <b>64.3%</b> (9 of 14 coders) rated India 3 or 4—yet two extreme 0s pulled the mean down from 3.00 to 2.57.
    </td>
    <td class="card navy-top">
      <div class="ctitle">10.9&times; More Polarized Than Sweden</div>
      Auditing 10 major democracies across v9–v16 reveals the <b>Confidence–Polarization Paradox</b>: experts everywhere report ~<b>0.89</b> self-confidence—even when clashing fiercely. India’s 2025 inter-coder disagreement (SD = <b>1.11</b>) is <b>10.9&times; Sweden’s (0.10)</b> and <b>4.9&times; Germany’s (0.23)</b>, followed closely by the USA (0.96) and Mexico (0.91).
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “On 2025 Media Censorship, 8 experts split 2–2–2–2 across scores 0, 1, 2, and 3—literally zero consensus. Why is a deadlocked small room reported as settled scholarly agreement?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaw #3) &amp; White Paper III (Section 7; 10-Nation Coder Polarization Audit)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 7: HIDDEN VOLUME KNOBS & EMPTY JURIES ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 5 &middot; Hidden Model Weights &amp; Effective Sample Size</td>
    <td style="text-align:right;"><span class="badge">Page 7 of 17</span></td>
  </tr></table>

  <h2>Hidden Volume Knobs: How 5 Judges Shrink to 2.83</h2>
  <p class="lead">V-Dem does not count every expert equally. Its statistical model (Bayesian IRT) assigns each coder a hidden “reliability weight” (<code>*_beta</code>). When two people get loud microphones and three get whispers, a 5-person panel shrinks below V-Dem’s own safety floor.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; Five Judges, Two Megaphones:</strong> Imagine a 5-judge courtroom where two judges hold 80% of the voting power and the other three split the remaining 20%. On paper it looks like 5 judges; mathematically, it behaves like fewer than 3.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f06']}" alt="Kish Neff Collapse">
    <div class="caption"><b>Figure 6:</b> Top: Concentration of IRT reliability weights inside India’s 5-coder 2025 High Court panel (Kish <i>N</i><sub>eff</sub> = 2.83 linear / 2.10 &beta;&sup2;). Bottom: Global share of all coded countries in V-Dem v16 falling below 5 effective judges (amber) and &le; 3 “do not use” effective judges (crimson).</div>
  </div>

  <div class="callout navy">
    <strong>Not Just an India Bug—A Global Structural Cracks Audit:</strong> V-Dem’s own Codebook warns users to treat estimates with &le; 3 coders with extreme caution (“do not use”). Once hidden IRT weights are accounted for via Kish’s Effective Sample Size (<i>N</i><sub>eff</sub>), <b>92.2% of all countries on Earth</b> fall below 5 effective judges on High Court Independence—including <b>Sweden (2.85)</b> and <b>Australia (2.86)</b>—and <b>30.2%</b> breach the &le; 3 “do not use” floor.
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When 92% of countries fail V-Dem’s own 5-effective-judge rule on judicial independence, how can a global league table claim precision on which country’s courts are ‘better’?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaw #6) &amp; White Paper III (Section 7; Streaming Audit of 824,711 v16 Coder Rows)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 8: THE CALIBRATION WALL — SOUTH ASIAN SILO ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 6 &middot; Cross-Country Calibration &amp; Bridge Silos</td>
    <td style="text-align:right;"><span class="badge">Page 8 of 17</span></td>
  </tr></table>

  <h2>The Calibration Wall: India’s “South Asian Silo”</h2>
  <p class="lead">How do you know whether a “3” from an expert in India means the same thing as a “3” from an expert in France or Brazil? V-Dem relies on “bridge coders”—experts who grade multiple countries—to link national scales onto one global ladder.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; Unconnected Thermometers:</strong> If European judges grade each other’s gymnastics teams while South Asian judges only grade South Asian teams, you cannot reliably declare whether a South Asian “7.5” beat a European “7.8.”
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f07']}" alt="Cross-Regional Bridge Silos">
    <div class="caption"><b>Figure 7:</b> Share of active 2024–25 coders who also bridge to countries <em>outside</em> their home region. Western democracies enjoy dense cross-regional calibration; India stands at 0.0% (0 of 21 active coders).</div>
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">Bridge Coders Rate India Higher</div>
      Because bridge coders compare India directly against neighboring systems, they rate India <b>+1.14 to +2.17 points higher</b> than local-only coders on <b>4 of 5</b> core metrics (and show <b>0.00 drop</b> on High Court Independence; honest exception: EMB Autonomy is -0.57 lower).
    </td>
    <td class="card navy-top">
      <div class="ctitle">Uncalibrated Locals Hold the Mic</div>
      Despite bridge coders being essential for global comparability, V-Dem’s IRT model gives local-only coders higher reliability weight in <b>14 of 20</b> India metrics—up to <b>4.29&times; higher</b> on Media Bias—and in <b>60.3%</b> of High Court panels worldwide.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “If zero active India coders grade Western democracies—and the few who bridge regionally rate India 1 to 2 full points higher—how is India validly calibrated against Europe on one ladder?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #4 &amp; #5) &amp; White Paper III (Section 7; Global Bridge Network Audit)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 9: THE BIG-COUNTRY PENALTY ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 7 &middot; Structural Scale Bias Against Populous Nations</td>
    <td style="text-align:right;"><span class="badge">Page 9 of 17</span></td>
  </tr></table>

  <h2>The Big-Country Penalty—Proven by a Natural Placebo</h2>
  <p class="lead">Many V-Dem survey questions use <em>absolute</em> counts (“no one died,” “1 or 2 party offices harassed”) rather than per-capita rates. By basic probability, a continent-sized federation of 1.45 billion people faces far more isolated local incidents than a nation of 5 million.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; One Rule for a Village and a Metropolis:</strong> If you award a “Safe City” badge only to places with <em>zero</em> traffic accidents all year, a small island wins easily while Tokyo or Mumbai fails by pure headcount—even if their per-capita safety is identical.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f08']}" alt="Population Scale Placebo Proof">
    <div class="caption"><b>Figure 8:</b> Partial correlation between log-population and V-Dem v16 scores across competitive regimes (EDI &ge; 0.35) after controlling for wealth (GDP/capita) and world region (HC3 robust OLS). Absolute-worded indicators heavily penalize large populations; the proportionally worded placebo indicator shows no significant penalty.</div>
  </div>

  <table class="cols"><tr>
    <td class="card forest-top">
      <div class="ctitle">Why the Placebo Is Bulletproof</div>
      Critics might ask: “Maybe big countries just happen to be less democratic?” V-Dem’s own questionnaire rules that out: right inside the <em>same</em> Clean Elections index, <b>Vote Buying</b> is worded proportionally (“what % of voters?”)—and the population penalty fails significance at 5% (<code>r = -0.190, p = 0.068 n.s.</code>; GDP-only <code>p = 0.152</code>).
    </td>
    <td class="card terra-top">
      <div class="ctitle">11 of Earth’s 15 Giants = “Autocracy”</div>
      A 100&times; population jump adds an automatic <b>-0.091 to -0.125</b> EDI drag—enough to push a borderline country below 0.50 on its own. V-Dem classifies <b>11 of Earth’s 15 most populous nations</b> (4.32 billion people: India, Indonesia, Mexico, Philippines…) as autocracies; only Japan qualifies as a Liberal Democracy.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When absolute-count questions punish big countries (<i>r</i> = -0.493, <i>p</i> &lt; 0.0001) while proportional questions inside the exact same index pass at 5% (<i>p</i> = 0.068; GDP-only 0.152), is V-Dem measuring autocracy—or population size?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaw #11; HC3 Robust Cross-National OLS Controlling for GDP/Capita &amp; Region)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 10: SEVEN THERMOMETERS IN ONE ROOM ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 8 &middot; External Benchmarks &amp; Real-World Blind Spots</td>
    <td style="text-align:right;"><span class="badge">Page 10 of 17</span></td>
  </tr></table>

  <h2>Seven Thermometers in One Room—and Only One Screams “Freezing”</h2>
  <p class="lead">You do not even need to leave V-Dem’s own downloaded CSV file to check whether independent institutions agree. V-Dem pre-merges World Bank, Transparency International, Freedom House, and Lexical Index benchmarks into the same spreadsheet—and they move in the opposite direction.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f09']}" alt="External Benchmarks vs V-Dem">
    <div class="caption"><b>Figure 9:</b> India’s 2013&rarr;2024 movement normalized as a percentage of each index’s total scale, extracted directly from V-Dem’s own pre-merged v16 CSV. (Note: the single falling World Bank governance indicator, Voice &amp; Accountability, literally ingests V-Dem data as an input.)</div>
  </div>

  <table class="cols"><tr>
    <td class="card forest-top">
      <div class="ctitle">640M Voters Moved—Score Froze</div>
      In India’s 2024 general election, over <b>640 million voters</b> ended single-party parliamentary majority (ruling party seat share dropped <b>55.8% &rarr; 44.2%</b>, forcing coalition government). Yet V-Dem’s Free &amp; Fair Elections indicator (<code>v2elfrfair</code>, IRT) stayed frozen (<b>0.310 &rarr; 0.309</b>; 0&ndash;1 Clean Elections index <code>v2xel_frefair</code> = 0.499 in 2024 / 0.495 in 2025) because EDI excludes voter turnout, seat shares, and electoral alternation.
    </td>
    <td class="card amber-top">
      <div class="ctitle">Peer Anomalies &amp; Unconverged Math</div>
      <b>11 of 21</b> nations ranked above India (#85–#105) actually have <em>worse</em> Clean Elections scores—including #86 Nigeria (0.355 vs. India 0.495), #94 PNG &amp; #103 Ivory Coast (coded by just <code>nr = 3</code>), and #105 martial-law Ukraine using carried-forward 2019 scores. Meanwhile, <b>23 unconverged variables</b> feed straight into India’s headline scores.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When World Bank Rule of Law, Corruption Control, and 640 million voters’ coalition verdict all point the other way, why treat one outlier survey as the sole truth?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper I (Flaws #8, #13 &amp; #14) &middot; V-Dem v16 Pre-Merged Legacy-Vintage Benchmark Columns</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 11: THE UNBALANCED YARDSTICK ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 9 &middot; Global Asymmetric Retroactive Drift (v5–v16)</td>
    <td style="text-align:right;"><span class="badge">Page 11 of 17</span></td>
  </tr></table>

  <h2>The Unbalanced Yardstick: Symmetric West, Shrinking Global South</h2>
  <p class="lead">History from 2010 or 2016 cannot change after it has already happened. In unbiased measurement, routine model updates should nudge past scores slightly upward about half the time and slightly downward half the time (~50/50). Auditing 36 official V-Dem archives (23.9 GB) reveals a stark global divide.</p>

  <div class="analogy">
    <strong>Plain-English Analogy &mdash; A Tape Measure That Shrinks in One Hemisphere:</strong> Imagine re-measuring everyone’s height from 2015 each year. European heights wiggle evenly up and down by millimeters (50/50)—while almost every large country in the Global South mysteriously gets recorded shorter every single year.
  </div>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f10']}" alt="Global Asymmetric Drift">
    <div class="caption"><b>Figure 10:</b> Share of countries in each region whose fixed historical EDI scores were revised net downward between V-Dem v10 and v16 (179 nations). Western Europe &amp; North America sit at exact 50.0% symmetry; Global South regions and Top-15 populous nations skew 67.9%–93.3% downward.</div>
  </div>

  <table class="cols"><tr>
    <td class="card terra-top">
      <div class="ctitle">Statistically Impossible Coin Flip</div>
      Across all 179 polities (v5–v16), <b>153 of 179 countries (85.5%)</b> moved net downward (country-level sign test <i>p</i> = <code>4.3e-23</code>; 75.1% of 4,457 country-years). Switzerland and Denmark had <b>0 of 20</b> years revised downward; Western baselines averaged <b>-0.0007</b> EDI and <b>+0.0020</b> LDI.
    </td>
    <td class="card navy-top">
      <div class="ctitle">49 Nations Retroactively Flipped</div>
      Across v8–v16, <b>82 of 179 nations (45.8%)</b> had their historical regime categories rewritten after the fact, including <b>187 binary Democracy &harr; Autocracy flips</b> across 49 nations (<b>62.6%</b> downgrades)—all driven 100% by subjective scores while factual anchors moved <b>0.000</b>.
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “Why did Western historical baselines update with exact 50/50 statistical symmetry while 14 of Earth’s 15 most populous nations drifted downward?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper III (Sections 4–5; 36 SHA-256 Verified V-Dem Archives, 23.9 GB, v5–v16)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 12: THE SELF-EDITING ALMANAC ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 10 &middot; India’s Rewritten Past &amp; Contradictory Dates</td>
    <td style="text-align:right;"><span class="badge">Page 12 of 17</span></td>
  </tr></table>

  <h2>The Self-Editing Almanac: 25 of 25 India Years Revised Downward</h2>
  <p class="lead">Zooming into India across every annual release from v5 to v16 shows a striking pattern: not a single calendar year between 2000 and 2024 was revised upward. Silent, step-by-step downward nudges inside error bands rewrote India’s history—and left official reports contradicting themselves on when “autocratization” even began.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f11']}" alt="India Rewritten Past and Four Dates">
    <div class="caption"><b>Figure 11:</b> Top: Cumulative downward revision of India’s fixed historical EDI scores (v16 minus earliest version; 25/25 years negative). Bottom: Four contradictory breakdown dates printed across V-Dem’s own flagship Annual Democracy Reports.</div>
  </div>

  <table class="cols"><tr>
    <td class="card amber-top">
      <div class="ctitle">Silent Decay Inside Error Bands</div>
      Only <b>2.70%</b> of global single-year edits—and <b>0 of 1,402</b> on <code>v2x_polyarchy</code> from v11.0+ for India—ever crossed a prior 68% error bar in a single release. Yet those invisible annual nudges compounded until India’s fixed 2014 rank fell 14 spots (<b>#59 &rarr; #73</b>) and fixed 2019 flipped below 0.50 (<b>0.507 &rarr; 0.430</b>).
    </td>
    <td class="card terra-top">
      <div class="ctitle">The Erased Global Headline Too</div>
      It wasn’t only India: V-Dem’s <b>DR 2020</b> headlined the “first autocracy majority since 2001” (92 autocracies vs. 87 democracies in 2019). Later releases quietly rewrote 2019 back to a <b>93–86 democracy majority</b>—and then <b>DR 2025</b> re-announced 91 vs. 88 as a “first in over 20 years.”
    </td>
  </tr></table>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When official reports print four different breakdown dates for India (2017, 2018, 2019, and 2020)—and twice contradict their own spreadsheets—how reliable is the historical timeline?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper II (Layers A–C) &amp; White Paper III (Section 5; Longitudinal Audit v5–v16)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 13: INSIDE V-DEM'S OWN SPLIT ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 11 &middot; Internal Co-PI Dissent &amp; Rhetoric Surge</td>
    <td style="text-align:right;"><span class="badge">Page 13 of 17</span></td>
  </tr></table>

  <h2>Even Four of V-Dem’s Five Co-Founders Pushed Back</h2>
  <p class="lead">The sharpest criticism of V-Dem’s annual Democracy Reports isn’t coming from political opponents—it is printed in the back pages of DR 2024–2026 by <b>four of V-Dem’s five Principal Investigators</b> (Coppedge, Gerring, Knutsen &amp; Teorell), explicitly warning against “inflated language” and loose statistical alarms.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f12']}" alt="Co-PI Dissent and Rhetoric Surge">
    <div class="caption"><b>Figure 12:</b> Top: Replicating the Co-PI methodological critique—switching from V-Dem’s loose 68% (~1 SD) report rule to the standard 95% academic threshold cuts 10-year declines by 53.8% and reduces 1-year Liberal Democracy declines to 0 of 179 nations. Bottom: Automated text audit of all 10 Democracy Reports (2017–2026; 620 pages; 372,110 tokens / 303,083 alpha words in <code>v1.4.0</code> <code>dr_forensics</code>; 295,396 body words in WP3).</div>
  </div>

  <table class="cols"><tr>
    <td class="card forest-top">
      <div class="ctitle">What Standard Science Shows</div>
      Under exact 95% diff tests, 10-yr LDI declines fall 52 &rarr; 35 (<b>74.3%</b> flat; 1-yr = 2); under non-overlapping 95% CIs, 52 &rarr; 24 (<b>82.7%</b> flat; 1-yr = 0/179). Evaluative-only alarmism (ex-<code>autocratiz*</code>): <b>1.78&times;</b> in <code>v1.4.0</code> full-corpus scan (<b>3.09&times;</b> in WP3 body-word scan). Continuous countries above 0.50 LDI dipped just <b>-1.5%</b> (66 &rarr; 65), and average Clean Elections across electoral regimes actually <b>rose +0.0044</b>!
    </td>
    <td class="card terra-top">
      <div class="ctitle">Escalating Institutional Distancing</div>
      Front-cover disclaimers escalated from none (2017) to an all-caps <b>DISCLAIMER</b> in DR 2025–26 stating the report does <em>not</em> represent the official position of the V-Dem Project, Steering Committee, or the <b>V-Dem Institute itself</b>.
    </td>
  </tr></table>

  <table class="footer"><tr>
    <td>Source: White Paper III (Sections 6 &amp; 8; Automated Corpus Audit of DR 2017–2026 &amp; v16 Replication)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 14: THE INDIA EFFECT & QUALITY-CONTROL SMOKING GUNS ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Finding 12 &middot; Population Weighting &amp; Objective QA Failures</td>
    <td style="text-align:right;"><span class="badge">Page 14 of 17</span></td>
  </tr></table>

  <h2>The “India Effect” &amp; Objective Quality-Control Smoking Guns</h2>
  <p class="lead">Why does India’s borderline crossing below 0.50 dominate global headlines about “the death of democracy”? Because population-weighted charts let one country of 1.45 billion people drive nearly two-thirds of the global story—while basic mathematical bugs went uncaught for six years.</p>

  <div class="chart-wrap">
    <img src="data:image/png;base64,{charts['f13']}" alt="The India Effect and Popoviciu Bug">
    <div class="caption"><b>Figure 13:</b> Top: India’s single binary flip drives 63.1% of the 2012–2025 drop in global population share living in democracies. Bottom: Official V-Dem CSVs (v9–v14) shipped Deliberative Component Index SDs of ~0.633 across 179/179 nations—violating Popoviciu’s strict 0.50 mathematical ceiling on [0,1] for six straight years before a silent fix in v15.</div>
  </div>

  <div class="callout">
    <strong>Additional Documented Editorial &amp; Legal Errors Across V-Dem Democracy Reports:</strong>
    <ul class="clean" style="margin-top:5px;">
      <li><b>DR 2026 Editorial Breakdown:</b> Deleted the entire Methodology section, printed a <b>100&times; decimal error twice</b> (calling 40 million people “0.005%” of global population instead of 0.5%), verbatim copy-pasted Table 4 into Table 5, and cited partisan Substacks and advocacy trackers.</li>
      <li><b>Indian Statutory Errors (Earlier Reports):</b> Three verifiable legal misstatements—including attributing colonial sedition law IPC &sect;124A to “the Constitution (2017)” and conflating criminal defamation, sedition, UAPA, and the Citizenship Amendment Act (CAA).</li>
    </ul>
  </div>

  <div class="dark-banner">
    <span class="tag">Ask This Question</span>
    “When mathematically impossible error bars survived in 100% of countries for six years without errata—and basic decimal math failed twice in DR 2026—why treat the annual report as infallible?”
  </div>

  <table class="footer"><tr>
    <td>Source: White Paper III (Sections 6 &amp; 8; Popoviciu Verification Across v9–v16 CSVs &amp; DR 2017–2026)</td>
    <td style="text-align:right;">mutursprache.de &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 15: THE READER PLAYBOOK ==================== -->
<section class="page">
  <table class="topbar"><tr>
    <td class="eyebrow">Reader Playbook &middot; Credible Sharing &amp; Guardrails</td>
    <td style="text-align:right;"><span class="badge">Page 15 of 17</span></td>
  </tr></table>

  <h2>How to Talk About This Fairly—Without Overstating the Case</h2>
  <p class="lead">Methodological criticism is strongest when it stays 100% inside what the public files prove. Overclaiming (“it’s a rigged conspiracy” or “Western countries are never criticized”) makes critics easy to dismiss. Use the 3-question test and verified ledger below.</p>

  <div class="chart-wrap" style="padding:7px 9px;">
    <img src="data:image/png;base64,{charts['f14']}" alt="3-Question Litmus Test">
  </div>

  <table class="cols"><tr>
    <td class="card forest-top">
      <div class="ctitle" style="color:{FOREST};">You CAN Say This (100% Verified in V-Dem’s Files)</div>
      <ul class="clean">
        <li><b>#106 is false precision:</b> India’s 68% error bar overlaps 25 nations (#92–#119), and 20,000 global draws give a 95% rank span of <b>#92–#120</b> (median #105).</li>
        <li><b>Math &amp; cutoff manufacture the label:</b> Suffrage (1.00) and Elected Officials (0.996) didn’t budge; official ratings give 3/4–4/4 on elections &amp; courts; additive EDI is 0.631 before multiplicative drag pulls it below 0.50.</li>
        <li><b>Thin, divided, siloed juries:</b> Active India coders fell 39 &rarr; 16 (5 on courts; Kish <i>N</i><sub>eff</sub> = 2.83); 0/21 bridge outside South Asia; India’s coder SD (1.11) is 10.9&times; Sweden’s.</li>
        <li><b>Built-in big-country penalty:</b> Proven via a natural placebo (GDP+Region FE: violence <i>r</i> = -0.493 vs. vote-buying <i>p</i> = 0.068 n.s.; GDP-only <i>p</i> = 0.152).</li>
        <li><b>Asymmetric history rewriting:</b> 25/25 India years drifted downward; Western baselines updated symmetrically (50.0%) vs. 80%–93% downward in Global South &amp; Top-15 populous states.</li>
        <li><b>Internal split &amp; QA cracks:</b> 4 of 5 Co-PIs dissented; 95% CI cuts 1-yr LDI drops to 0/179; impossible Popoviciu SDs shipped in 179/179 nations (113,523 all-year cells) for 6 years.</li>
      </ul>
    </td>

    <td class="card terra-top">
      <div class="ctitle" style="color:{TERRA};">Do NOT Say This (Not Supported by the Files)</div>
      <ul class="clean">
        <li><b>Do not claim secret orders or rigged knobs:</b> The files contain zero evidence that experts were told how to score or that reliability weights (<code>*_beta</code>) were hand-edited (on High Courts, the model actually discounts the harsh 0-rater!).</li>
        <li><b>Do not claim raw scores never fell:</b> Plain averages among remaining coders genuinely dropped (2014 &rarr; 2024 elections fell 3.37 &rarr; 2.57 overall; 3.14 &rarr; 2.57 among stayers). The audit documents measurement noise, bias, and exaggeration—not zero debate.</li>
        <li><b>Do not say “Western nations always rank high”:</b> Counterexamples exist inside the index (Hungary sits inside India’s tie band; the USA has 0.96 polarization SD). Say <b>asymmetric calibration &amp; revision drift</b>—it is bulletproof.</li>
        <li><b>Do not claim “nothing in India deserves scrutiny”:</b> Separating flawed global rankings from real, healthy democratic debate is what earns credibility with journalists, scholars, and citizens alike.</li>
      </ul>
    </td>
  </tr></table>

  <table class="footer"><tr>
    <td>Ajay Kumar &middot; V-Dem Audit Trilogy Reader Playbook &middot; mutursprache.de</td>
    <td style="text-align:right;">CC BY-SA 4.0 &middot; January 2027</td>
  </tr></table>
</section>

<!-- ==================== PAGE 16: PLAIN-ENGLISH GLOSSARY & OPEN SCIENCE ==================== -->
<section class="page last-content">
  <table class="topbar"><tr>
    <td class="eyebrow">Reference &middot; Plain-English Glossary &amp; Open Verification</td>
    <td style="text-align:right;"><span class="badge">Page 16 of 17</span></td>
  </tr></table>

  <h2>Plain-English Glossary &amp; 100% Open-Science Verification</h2>
  <p class="lead">Every technical term mentioned in this guide translated into everyday English—followed by the exact public archive details so any reader, student, or journalist can verify every chart independently.</p>

  <table class="data">
    <thead>
      <tr>
        <th style="width:27%;">Term / Variable</th>
        <th>What It Means in Plain English</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>EDI / Polyarchy</b><br><code>v2x_polyarchy</code></td>
        <td>V-Dem’s main “Electoral Democracy Index” (0 to 1). Countries scoring below <b>0.50</b> are classified as “Electoral Autocracies” instead of democracies.</td>
      </tr>
      <tr>
        <td><b>LDI</b><br><code>v2x_libdem</code></td>
        <td>V-Dem’s “Liberal Democracy Index,” combining EDI with judicial/legislative constraints—using an arbitrary <code>^1.585</code> exponent that magnifies drops.</td>
      </tr>
      <tr>
        <td><b>68% HPD vs. 95% CI</b></td>
        <td>Margin-of-error bands. Social science normally demands <b>95% confidence</b> (~2 standard deviations) before declaring a real trend. V-Dem’s reports use a much looser <b>68% band</b> (~1 SD), flagging far more countries as “declining.”</td>
      </tr>
      <tr>
        <td><b>Bayesian IRT &amp; <code>*_beta</code></b></td>
        <td>The statistical model V-Dem uses to combine anonymous expert ratings. <code>*_beta</code> is the hidden “reliability weight” (volume knob) assigned to each coder.</td>
      </tr>
      <tr>
        <td><b>Kish <i>N</i><sub>eff</sub></b></td>
        <td>“Effective sample size.” If 5 coders have unequal weights (two holding 80% of the vote), Kish <i>N</i><sub>eff</sub> tells you how many equally weighted judges they actually equal (2.83 for India’s High Court panel).</td>
      </tr>
      <tr>
        <td><b>Bridge Coders</b></td>
        <td>Experts who grade more than one country so the model can calibrate ratings across borders. Without cross-regional bridges, scores sit inside regional “silos.”</td>
      </tr>
      <tr>
        <td><b>Natural Placebo Test</b></td>
        <td>A built-in fairness check: comparing an absolute-count question (“0 deaths”) against a proportional question (“% of voters”) inside the same index to isolate population-size bias.</td>
      </tr>
      <tr>
        <td><b>Popoviciu’s Inequality</b></td>
        <td>A mathematical law proving that any number strictly between 0 and 1 can <em>never</em> have a standard deviation above <b>0.50</b>. V-Dem’s v9–v14 CSVs shipped ~0.633 for six years across all 179 nations.</td>
      </tr>
    </tbody>
  </table>

  <table class="data" style="margin-top:12px;">
    <thead>
      <tr>
        <th style="width:24%;">Audit Pillar</th>
        <th style="width:36%;">Primary Evidence Audited</th>
        <th>Key Takeaway Verified</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>White Paper I</b><br>(v16 Snapshot)</td>
        <td>7 official V-Dem manuals, 406 MB Country-Year CSV, 824,711 coder rows, HC3 robust OLS</td>
        <td>14 flaws: thin juries, selective exit, South Asian Silo, population placebo, multiplicative cliff &amp; benchmark divergence</td>
      </tr>
      <tr>
        <td><b>White Paper II</b><br>(v5–v16 Longitudinal)</td>
        <td>36 official V-Dem historical CSVs (23.9 GB) across versions v5 through v16</td>
        <td>25/25 India years revised downward silently inside error bands; factual anchors moved 0.000; 4 contradictory breakdown dates</td>
      </tr>
      <tr>
        <td><b>White Paper III</b><br>(Global 179-Polity Audit)</td>
        <td>179 nations, 14.9 GB v9–v16 coder archives, 10 Annual Democracy Reports (620 pp, 372,110 tokens / 303,083 alpha words; 43 rules, 71 hits)</td>
        <td>Regional drift asymmetry (50% West vs. 68–93% Global South), 92.2% court <i>N</i><sub>eff</sub> failure, 4/5 Co-PI dissent, 6.11&times; rhetoric surge (5.89&times; WP3 body-word) &amp; 6-yr Popoviciu bug</td>
      </tr>
    </tbody>
  </table>

  <div class="callout navy" style="margin-top:12px;">
    <strong>100% Open Science &mdash; Verify Every Number Yourself:</strong> All three White Papers, Figure Explainers, Python replication scripts, and cryptographic SHA-256 checksums (<code>RELEASE_SHA256SUMS.txt</code>, frozen release <b>v1.4.0</b>) are publicly archived under <b>CC BY-SA 4.0</b> at:<br>
    <b>Repository:</b> <code>github.com/ruralhuman/vdem-v16-audit-india</code> &nbsp;&middot;&nbsp; <b>Publication:</b> <code>mutursprache.de</code> (ISSN 3056-6541)
  </div>

  <table class="footer"><tr>
    <td>Ajay Kumar (Münster, Germany) &middot; V-Dem Audit Trilogy Full Visual Companion</td>
    <td style="text-align:right;">January 2027 &middot; CC BY-SA 4.0</td>
  </tr></table>
</section>

<!-- ==================== PAGE 17: FULL-BLEED CLOSING BACK COVER ==================== -->
<section class="backcover-page">
  <img class="full-bleed-bg" src="{back_cover_uri}" alt="Abstract Closing Back Cover Artwork">
  <div class="back-content">
    <div class="back-eyebrow">V-Dem Audit Trilogy &middot; Closing Note</div>
    <div class="back-quote">“Democracy is too important to be reduced to an unexamined headline—and honest public debate begins with honest measurement.”</div>
    <div class="back-rule"></div>
    <p class="back-summary">Every chart, table, and percentage in this guide is reproduced directly from V-Dem’s own publicly released datasets and Annual Democracy Reports (2016–2026). All Python replication scripts, white papers, and cryptographic SHA-256 verification hashes are openly archived for journalists, researchers, and citizens to inspect independently.</p>

    <table class="back-meta-table"><tr>
      <td class="back-meta-card">
        <div class="k">Author &amp; Publication</div>
        <div class="v"><b>Ajay Kumar</b><br>Münster, Germany<br>mutursprache.de<br>ISSN 3056-6541</div>
      </td>
      <td class="back-meta-card terra">
        <div class="k">Open-Science Archive</div>
        <div class="v"><b>GitHub (v1.4.0)</b><br>github.com/ruralhuman/<br>vdem-v16-audit-india<br>SHA-256 Verified</div>
      </td>
      <td class="back-meta-card forest">
        <div class="k">Edition &amp; License</div>
        <div class="v"><b>Full Visual Guide</b><br>January 2027<br>Creative Commons<br>CC BY-SA 4.0</div>
      </td>
    </tr></table>
  </div>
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the 17-page V-Dem Audit Trilogy Visual Explainer PDF.")
    parser.add_argument("--front-cover", default=None, help="Path to front cover artwork image (JPG/PNG).")
    parser.add_argument("--back-cover", default=None, help="Path to back cover artwork image (JPG/PNG).")
    parser.add_argument("--out-pdf", default=str(OUT_PDF), help="Output PDF path.")
    parser.add_argument("--out-html", default=str(OUT_HTML), help="Output HTML path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    front_cover_uri = load_cover_data_uri(
        args.front_cover,
        ["cover_front.jpg", "cover_front.jpeg", "cover_front.png", "be217255.jpeg", "9a608669.jpeg"],
        is_back=False,
    )
    back_cover_uri = load_cover_data_uri(
        args.back_cover,
        ["cover_back.jpg", "cover_back.jpeg", "cover_back.png", "b9861f10.jpeg"],
        is_back=True,
    )

    charts = {
        "f01": fig01_core_paradox(),
        "f02": fig02_tie_band(),
        "f03": fig03_formula_cliff(),
        "f04": fig04_shrinking_panel(),
        "f05": fig05_vote_polarization(),
        "f06": fig06_kish_neff_and_weights(),
        "f07": fig07_bridge_silo(),
        "f08": fig08_population_placebo(),
        "f09": fig09_external_benchmarks(),
        "f10": fig10_regional_drift(),
        "f11": fig11_india_history_rewritten(),
        "f12": fig12_copi_dissent_and_rhetoric(),
        "f13": fig13_india_effect_and_popoviciu(),
        "f14": fig14_three_question_litmus(),
    }
    out_html = Path(args.out_html)
    out_pdf = Path(args.out_pdf)
    html = build_html(charts, front_cover_uri, back_cover_uri)
    out_html.write_text(html, encoding="utf-8")
    render_pdf(out_html, out_pdf)


if __name__ == "__main__":
    main()