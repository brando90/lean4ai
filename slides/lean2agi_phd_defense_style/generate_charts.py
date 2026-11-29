#!/usr/bin/env python3
"""Generate verified high-DPI matplotlib charts for lean2agi defense slides."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path(__file__).resolve().parent / "charts"

CRIMSON = "#8C1515"
CHARCOAL = "#2E2D29"
SLATE = "#64748B"
GREEN_DARK = "#2E7D32"
GREEN_LIGHT = "#66BB6A"
AMBER = "#D97706"
GRAY_LIGHT = "#CBD5E1"
BG = "#FFFFFF"


def _style_ax(ax: plt.Axes) -> None:
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")
    ax.tick_params(colors=CHARCOAL, labelsize=10.5)


def make_fig1() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.4, 4.1), gridspec_kw={"width_ratios": [1.25, 1.0]}, dpi=300
    )
    fig.patch.set_facecolor(BG)

    # Left panel: compile-only check vs exact match
    labels = [
        "Exact match at pass@1\n(ProofNet, agi4lean)",
        "Mismatched ProofNet gold\ncompiles (agi4lean)",
        "Mismatched MiniF2F gold\ncompiles (agi4lean)",
        "Qwen3-8B-Base ProofNet-v3\ncompile pass@100 (n=183)",
    ]
    vals = [0.3, 94.5, 99.1, 99.5]
    colors = [GREEN_DARK, CRIMSON, CRIMSON, SLATE]
    y = np.arange(len(labels))
    bars = ax1.barh(y, vals, color=colors, height=0.55, edgecolor="none")
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=9.8, color=CHARCOAL)
    ax1.set_xlim(0, 118)
    ax1.set_xlabel("Rate (% — Lean-checked, no DT)", fontsize=10.5, color=CHARCOAL, fontweight="bold")
    ax1.set_title("Compile success ≠ translation fidelity", fontsize=11.5, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax1)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.set_axisbelow(True)

    texts = ["≤ 0.3%", "94.5%", "99.1%", "99.5%"]
    for bar, txt in zip(bars, texts):
        w = bar.get_width()
        ax1.text(w + 1.8, bar.get_y() + bar.get_height() / 2, txt, va="center", ha="left", fontsize=10, fontweight="bold", color=CHARCOAL)

    # Right panel: round-trip fidelity filter (n=200)
    t1 = 58.0
    t2 = 25.5
    tot = 83.5
    ci_lo, ci_hi = 77.7, 88.0

    ax2.bar([0], [t1], width=0.45, color=GREEN_DARK, label="Tier 1: Definitional eq. (116/200 = 58.0%)")
    ax2.bar([0], [t2], bottom=[t1], width=0.45, color=GREEN_LIGHT, label="Tier 2: aesop / simp_all (51/200 = 25.5%)")
    ax2.errorbar(
        [0], [tot], yerr=[[tot - ci_lo], [ci_hi - tot]],
        fmt="none", ecolor=CHARCOAL, elinewidth=2.0, capsize=7, capthick=2.0, zorder=5
    )
    ax2.set_xticks([0])
    ax2.set_xticklabels(["Mathlib v4.35.0 Pilot\n(n = 200 statements)"], fontsize=10.2, color=CHARCOAL, fontweight="bold")
    ax2.set_xlim(-0.55, 0.55)
    ax2.set_ylim(0, 120)
    ax2.set_ylabel("Statements surviving (%) — higher = better", fontsize=10.2, color=CHARCOAL, fontweight="bold")
    ax2.set_title("Round-trip survival (fidelity proxy)", fontsize=11.5, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax2)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.set_axisbelow(True)

    ax2.text(0, 29, "116\n(58.0%)", ha="center", va="center", color="white", fontweight="bold", fontsize=10)
    ax2.text(0, t1 + t2 / 2, "51 (25.5%)", ha="center", va="center", color=CHARCOAL, fontweight="bold", fontsize=9.5)
    ax2.text(0, ci_hi + 3.5, "167/200 = 83.5%\n95% Wilson CI [77.7%, 88.0%]\np-val = n/a (no DT)", ha="center", va="bottom", color=CRIMSON, fontweight="bold", fontsize=9.3,
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.88))
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=1, frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=8.6)

    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT_DIR / "fig1_headline_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2() -> None:
    ks = [1, 5, 10, 50, 100]
    models = {
        "Qwen3-4B-Base (181/183 ≥ 1 pass)": ([0.234, 0.589, 0.756, 0.977, 0.989], CRIMSON, "o", "-"),
        "Qwen3-8B-Base (182/183 ≥ 1 pass)": ([0.186, 0.493, 0.657, 0.941, 0.995], CHARCOAL, "s", "-"),
        "Qwen3-1.7B-Base (177/183 ≥ 1 pass)": ([0.156, 0.428, 0.582, 0.891, 0.967], SLATE, "^", "-."),
    }

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=300)
    fig.patch.set_facecolor(BG)

    for label, (vals, col, marker, ls) in models.items():
        ax.plot(ks, vals, marker=marker, color=col, linestyle=ls, linewidth=2.3, markersize=7, label=label)

    ax.axhline(0.945, color=CRIMSON, linestyle="--", linewidth=1.6, alpha=0.85, label="Mismatched ProofNet gold compiles (0.945, agi4lean)")
    ax.text(1.0, 0.968, "Mismatched ProofNet gold: 0.945", color=CRIMSON, fontsize=9.2, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))

    # Direct endpoint annotations to the left of k=1 (clear of plotted lines)
    ax.text(0.92, 0.255, "0.234", color=CRIMSON, fontsize=9.0, fontweight="bold", ha="right", va="bottom")
    ax.text(0.92, 0.190, "0.186", color=CHARCOAL, fontsize=9.0, fontweight="bold", ha="right", va="center")
    ax.text(0.92, 0.145, "0.156", color=SLATE, fontsize=9.0, fontweight="bold", ha="right", va="top")

    ax.set_xscale("log")
    ax.set_xticks(ks)
    ax.set_xticklabels([str(k) for k in ks], fontsize=10.5)
    ax.set_xlim(0.56, 130)
    ax.set_ylim(0.0, 1.07)
    ax.set_xlabel("Samples per task k (ProofNet-v3 test, 183 tasks, N = 100)", fontsize=10.5, fontweight="bold", color=CHARCOAL)
    ax.set_ylabel("Unbiased compile pass@k (Lean 4.15, no DT)", fontsize=10.5, fontweight="bold", color=CHARCOAL)
    ax.set_title("ProofNet-v3 compile pass@k saturates near 1.0 without semantic check", fontsize=11.3, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax)
    ax.grid(True, linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=8.8)
    ax.text(0.01, -0.18, "Point estimates only (95% CIs not computed in source record). Gold statements compile on 183/183 tasks.", transform=ax.transAxes, fontsize=8.6, color=SLATE)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig2_qwen3_passk.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3() -> None:
    cats = [
        "Did not compile",
        "Timeout",
        "Equivalence not proved",
        "Tier 2: aesop / simp_all",
        "Tier 1: Definitional equality",
    ]
    counts = [1, 3, 29, 51, 116]
    pcts = [c / 200.0 * 100.0 for c in counts]
    colors = [CRIMSON, "#EA580C", AMBER, GREEN_LIGHT, GREEN_DARK]

    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=300)
    fig.patch.set_facecolor(BG)

    y = np.arange(len(cats))
    bars = ax.barh(y, counts, color=colors, height=0.58)
    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=10.2, color=CHARCOAL, fontweight="bold")
    ax.set_xlim(0, 162)
    ax.set_xlabel("Statements out of 200 (Mathlib v4.35.0, Lean-checked, no DT)", fontsize=10.2, fontweight="bold", color=CHARCOAL)
    ax.set_title("Round-trip outcomes: 167/200 (83.5%) survive [95% CI: 77.7%, 88.0%]", fontsize=11.2, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)

    for bar, c, p in zip(bars, counts, pcts):
        ax.text(bar.get_width() + 2.5, bar.get_y() + bar.get_height() / 2, f"{c} ({p:.1f}%)", va="center", ha="left", fontsize=10, fontweight="bold", color=CHARCOAL)

    ax.axhspan(2.55, 4.45, color="#DCFCE7", alpha=0.35, zorder=0)
    ax.text(157, 0.85, "Total surviving (Tier 1 + Tier 2)\n167 / 200 = 83.5%\n95% Wilson CI [77.7%, 88.0%]\nSurvival proxy · p-val = n/a", ha="right", va="center", fontsize=9.3, fontweight="bold", color=GREEN_DARK,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#F0FDF4", edgecolor=GREEN_DARK, linewidth=1.2))

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig3_roundtrip_breakdown.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig4() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.0), dpi=300)
    fig.patch.set_facecolor(BG)

    # Left: 50,021 legacy HF formal rows (50,020 distinct names) tested against Mathlib v4.35.0
    l_cats = ["Still exist\n(non-deprecated)", "Deprecated\nin v4.35.0", "Renamed or\nremoved"]
    l_pcts = [80.3, 1.5, 18.3]
    l_cnts = ["40,149", "742", "9,130"]
    l_cols = [SLATE, AMBER, CRIMSON]
    x1 = np.arange(len(l_cats))
    b1 = ax1.bar(x1, l_pcts, width=0.52, color=l_cols)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(l_cats, fontsize=9.8, color=CHARCOAL, fontweight="bold")
    ax1.set_ylim(0, 102)
    ax1.set_ylabel("Share of 50,021 legacy HF rows (%)", fontsize=10.2, fontweight="bold", color=CHARCOAL)
    ax1.set_title("2023 HF formal split rows in v4.35.0", fontsize=11.0, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax1)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.set_axisbelow(True)
    for bar, p, cnt in zip(b1, l_pcts, l_cnts):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2.0, f"{p:.1f}%\n({cnt})", ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=CHARCOAL)

    # Right: Current Mathlib v4.35.0 (264,717 public non-deprecated theorems) vs full 2023 Benchmark 4 names
    r_cats = ["In full 2023\nbenchmark list", "Unseen in 2023\nbenchmark (new)"]
    r_pcts = [30.4, 69.6]
    r_cnts = ["80,469", "184,248"]
    r_cols = [SLATE, GREEN_DARK]
    x2 = np.arange(len(r_cats))
    b2 = ax2.bar(x2, r_pcts, width=0.45, color=r_cols)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(r_cats, fontsize=10.0, color=CHARCOAL, fontweight="bold")
    ax2.set_ylim(0, 92)
    ax2.set_ylabel("Share of 264,717 theorems in v4.35.0 (%)", fontsize=10.2, fontweight="bold", color=CHARCOAL)
    ax2.set_title("v4.35.0 vs. full 2023 Benchmark 4 names", fontsize=11.0, fontweight="bold", color=CHARCOAL, pad=10)
    _style_ax(ax2)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.set_axisbelow(True)
    for bar, p, cnt in zip(b2, r_pcts, r_cnts):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2.0, f"{p:.1f}%\n({cnt})", ha="center", va="bottom", fontsize=9.6, fontweight="bold", color=CHARCOAL)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(OUT_DIR / "fig4_mathlib_staleness.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print("Generated 4 charts in", OUT_DIR)


if __name__ == "__main__":
    main()
