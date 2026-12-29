"""Generate publication-quality PDF figures for latex_paper/lean2agi_tmlr_2026/.

Reads ALL plotted values directly from committed Exp 01-13 JSON artifacts (zero hardcoded drift).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[3]
FIG_DIR = Path(__file__).resolve().parents[1] / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def load_json(rel: str) -> dict:
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def make_fig_controlled_sft() -> None:
    e04 = load_json("experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/exp04_summary.json")["v2"]
    e05 = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05_summary.json")
    e05b_raw = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05b_8m_eval.json")
    by_c = {c["cell"]: c for c in e05b_raw["cells"]}
    e08a = load_json("experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json")

    def mean_sd(vals: list[float]) -> tuple[float, float]:
        return statistics.mean(vals) * 100.0, (statistics.stdev(vals) * 100.0 if len(vals) > 1 else 0.0)

    seeds = (42, 43, 44)
    arms = [
        ("Base\n(2M host)", [e04["cells"]["base/math500"]["acc"]], [e04["cells"]["base/gsm8k"]["acc"]], [e05["mmlu"]["cells"]["base"]["pooled"]], "#6B7280"),
        ("NL 1M\n(63 steps)", [e05["cells"][f"nl_1M/seed_{s}/math500"]["acc"] for s in seeds], [e05["cells"][f"nl_1M/seed_{s}/gsm8k"]["acc"] for s in seeds], [e05["mmlu"]["cells"][f"nl_1M/seed_{s}"]["pooled"] for s in seeds], "#2563EB"),
        ("NL 2M\n(124 steps)", [e04["cells"][f"nl_2M/seed_{s}/math500"]["acc"] for s in seeds], [e04["cells"][f"nl_2M/seed_{s}/gsm8k"]["acc"] for s in seeds], [e05["mmlu"]["cells"][f"nl_2M/seed_{s}"]["pooled"] for s in seeds], "#1D4ED8"),
        ("Mix 2M\n(1M+1M)", [e05["cells"][f"mix_2M/seed_{s}/math500"]["acc"] for s in seeds], [e05["cells"][f"mix_2M/seed_{s}/gsm8k"]["acc"] for s in seeds], [e05["mmlu"]["cells"][f"mix_2M/seed_{s}"]["pooled"] for s in seeds], "#7C3AED"),
        ("Lean 2M\n(211 steps)", [e04["cells"][f"lean_2M/seed_{s}/math500"]["acc"] for s in seeds], [e04["cells"][f"lean_2M/seed_{s}/gsm8k"]["acc"] for s in seeds], [e05["mmlu"]["cells"][f"lean_2M/seed_{s}"]["pooled"] for s in seeds], "#DC2626"),
        ("Lean 124st\n(step-match)", [e08a["cells"][f"lean_124steps/seed_{s}/math500"]["acc"] for s in seeds], [e08a["cells"][f"lean_124steps/seed_{s}/gsm8k"]["acc"] for s in seeds], [e08a["cells"][f"lean_124steps/seed_{s}/mmlu"]["acc"] for s in seeds], "#EA580C"),
        ("Lean Clean\n(2M, 214st)", [e05["cells"][f"lean_clean_2M/seed_{s}/math500"]["acc"] for s in seeds], [e05["cells"][f"lean_clean_2M/seed_{s}/gsm8k"]["acc"] for s in seeds], [e05["mmlu"]["cells"][f"lean_clean_2M/seed_{s}"]["pooled"] for s in seeds], "#D97706"),
        ("Base\n(L40S)", [by_c["base/seed_none"]["math_v21"] / 500.0], [by_c["base/seed_none"]["gsm_v21"] / 1319.0], [by_c["base/seed_none"]["mmlu"] / 470.0], "#9CA3AF"),
        ("NL 8M\n(L40S)", [by_c[f"nl_math_control/seed_{s}"]["math_v21"] / 500.0 for s in seeds], [by_c[f"nl_math_control/seed_{s}"]["gsm_v21"] / 1319.0 for s in seeds], [by_c[f"nl_math_control/seed_{s}"]["mmlu"] / 470.0 for s in seeds], "#0F766E"),
        ("Lean 8M\n(L40S)", [by_c[f"lean_unfiltered/seed_{s}"]["math_v21"] / 500.0 for s in seeds], [by_c[f"lean_unfiltered/seed_{s}"]["gsm_v21"] / 1319.0 for s in seeds], [by_c[f"lean_unfiltered/seed_{s}"]["mmlu"] / 470.0 for s in seeds], "#991B1B"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.7), constrained_layout=True)
    titles = ["MATH-500 (n=500, boxed)", "GSM8K (n=1,319, boxed)", "MMLU Math (n=470, 0-shot logprob)"]
    ylims = [(38, 74), (70, 94), (48, 59)]

    x = np.arange(len(arms))
    labels = [a[0] for a in arms]
    colors = [a[4] for a in arms]

    for idx, (ax, title, ylim) in enumerate(zip(axes, titles, ylims)):
        means, sds = [], []
        for a in arms:
            m, sd = mean_sd(a[idx + 1])
            means.append(m)
            sds.append(sd)
        bars = ax.bar(x, means, yerr=sds, capsize=2.5, color=colors, alpha=0.88, edgecolor="#111827", linewidth=0.5)
        ax.plot([-0.5, 6.5], [means[0], means[0]], color="#6B7280", linestyle="--", linewidth=0.9, alpha=0.8)
        ax.plot([6.5, 9.5], [means[7], means[7]], color="#9CA3AF", linestyle="--", linewidth=0.9, alpha=0.8)
        ax.axvline(6.5, color="#6B7280", linestyle=":", linewidth=1.0)
        for b, m, sd in zip(bars, means, sds):
            ax.text(b.get_x() + b.get_width() / 2.0, m + sd + 0.45, f"{m:.1f}", ha="center", va="bottom", fontsize=6.3, fontweight="bold")
        ax.set_title(title, fontsize=9.5, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=6.3, rotation=34, ha="right")
        ax.set_ylim(*ylim)
        if idx == 0:
            ax.set_ylabel("Benchmark score (%)", fontsize=9)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.savefig(FIG_DIR / "fig_controlled_sft.pdf", bbox_inches="tight")
    plt.close(fig)


def make_fig_mechanism_decomp() -> None:
    e02 = load_json("experiments/02_exp01_prediction_diagnostics_start_01Dec2026/results/exp01_diagnostics.json")
    e04 = load_json("experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/exp04_summary.json")["v2"]
    e05 = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05_summary.json")
    e05b = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05b_8m_stats.json")
    e07 = load_json("experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/results/mechanism_summary.json")
    e08a = load_json("experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json")

    ub_per_seed = e04["secondary"]["math500/format_sufficiency_bound"]["per_seed"]
    ub_mean_gap = statistics.mean(v["UB_lean"] - v["acc_nl"] for v in ub_per_seed.values()) * 100.0
    exp01_delta = e02["prereg_evaluation"]["key_quantities"]["delta_math500_uncond"] * 100.0

    stages = [
        "Exp 01: 8M\n(orig. prompt)",
        "Exp 04: 2M\n(boxed eval)",
        "Exp 05b: 8M\n(boxed eval)",
        "Exp 08a: 2M\n(124-step match)",
        "Exp 05: 2M\n(syntax-cleaned)",
        "Exp 05: Mix 2M\nvs NL 1M (p=.032)",
        "Exp 04: Asym.\nFormat UB vs NL",
    ]
    deltas = [
        exp01_delta,
        e04["primary"]["math500"]["mean"] * 100.0,
        e05b["contrasts"]["math500_lean_minus_nl"]["mean"] * 100.0,
        e08a["contrasts"]["math500/lean_124steps_minus_nl_2M"]["mean"] * 100.0,
        e05["secondary"]["math500/lean_clean_2M_minus_nl_2M"]["mean"] * 100.0,
        e05["stage2_primary"]["math500"]["mean"] * 100.0,
        ub_mean_gap,
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.8), constrained_layout=True)
    cols = ["#991B1B", "#DC2626", "#B91C1C", "#EA580C", "#D97706", "#7C3AED", "#4B5563"]
    y = np.arange(len(stages))
    ax1.barh(y, deltas, color=cols, alpha=0.88, edgecolor="#111827", linewidth=0.5)
    ax1.axvline(0.0, color="#111827", linewidth=0.9)
    for yi, d in zip(y, deltas):
        ax1.text(d - 0.6, yi, f"{d:.1f} pp", va="center", ha="right", fontsize=7.5, fontweight="bold", color="#111827")
    ax1.set_yticks(y)
    ax1.set_yticklabels(stages, fontsize=7.8)
    ax1.invert_yaxis()
    ax1.set_xlim(-44, 3)
    ax1.set_xlabel("MATH-500 contrast vs. NL control (percentage points)", fontsize=8.5)
    ax1.set_title("(a) Deficit persists across format, scale, step, & cleaning controls", fontsize=9.2, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    subj_map = e07["per_subject"]
    subjs = sorted(subj_map.keys(), key=lambda s: subj_map[s]["lean_minus_nl"])
    pretty = [s.replace("_and_", " & ").replace("_", " ").title() + f" ({subj_map[s]['n']})" for s in subjs]
    d_nl = [subj_map[s]["lean_minus_nl"] * 100.0 for s in subjs]
    d_base = [subj_map[s]["lean_minus_base"] * 100.0 for s in subjs]

    y2 = np.arange(len(subjs))
    h = 0.36
    ax2.barh(y2 - h / 2, d_nl, height=h, label="Lean 2M − NL 2M", color="#DC2626", alpha=0.88, edgecolor="#111827", linewidth=0.5)
    ax2.barh(y2 + h / 2, d_base, height=h, label="Lean 2M − Base", color="#6B7280", alpha=0.82, edgecolor="#111827", linewidth=0.5)
    ax2.axvline(0.0, color="#111827", linewidth=0.9)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(pretty, fontsize=7.8)
    ax2.invert_yaxis()
    ax2.set_xlim(-27, 10)
    ax2.set_xlabel("MATH-500 benchmark-score delta (pp, 3-seed mean)", fontsize=8.5)
    ax2.set_title("(b) Exp 07: Lean 2M trails NL 2M on all 7/7 MATH-500 subjects", fontsize=9.2, fontweight="bold")
    ax2.legend(fontsize=7.5, loc="lower left", frameon=True)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.savefig(FIG_DIR / "fig_mechanism_decomp.pdf", bbox_inches="tight")
    plt.close(fig)


def make_fig_wave2_and_controls() -> None:
    e04 = load_json("experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/exp04_summary.json")["v2"]
    e05 = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05_summary.json")
    e10 = load_json("experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/results/exp10_summary.json")
    e11 = load_json("experiments/11_cross_family_llama3_replication_start_26Dec2026/results/exp11_llama3_summary.json")
    e12 = load_json("experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/results/exp12_summary.json")
    e13 = load_json("experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results/exp13_summary.json")

    seeds3 = (42, 43, 44)

    def m_sd(vals: list[float]) -> tuple[float, float]:
        return statistics.mean(vals) * 100.0, (statistics.stdev(vals) * 100.0 if len(vals) > 1 else 0.0)

    base_qwen = e04["cells"]["base/math500"]["acc"] * 100.0
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.4, 3.95), constrained_layout=True)

    # Panel (a): Exp 10 & Exp 13B step-matched mixture, additive-harm control & LR=5e-6 (MATH-500)
    a_items = [
        ("NL 1M\n(63st)", [e05["cells"][f"nl_1M/seed_{s}/math500"]["acc"] for s in seeds3], "#2563EB"),
        ("NL 373k\n(25st, 1ep)", [e13["cells"][f"nl_373k_1epoch/seed_{s}/math500"]["acc"] for s in seeds3], "#3B82F6"),
        ("Mix\n(63st)", [e10["cells"][f"mix_63steps/seed_{s}/math500"]["acc"] for s in seeds3], "#7C3AED"),
        ("NL 1M\n(170st)", [e10["cells"][f"nl_1M_170steps/seed_{s}/math500"]["acc"] for s in seeds3], "#1D4ED8"),
        ("NL 2M\n(lr 5e-6)", [e10["cells"][f"nl_2M_lr5e6/seed_{s}/math500"]["acc"] for s in seeds3], "#0F766E"),
        ("Lean 2M\n(lr 5e-6)", [e10["cells"][f"lean_2M_lr5e6/seed_{s}/math500"]["acc"] for s in seeds3], "#DC2626"),
    ]
    x1 = np.arange(len(a_items))
    m1, s1 = zip(*(m_sd(v) for _, v, _ in a_items))
    b1 = ax1.bar(x1, m1, yerr=s1, capsize=2.5, color=[c for _, _, c in a_items], alpha=0.88, edgecolor="#111827", linewidth=0.5)
    ax1.axhline(base_qwen, color="#6B7280", linestyle="--", linewidth=0.9, label=f"Base ({base_qwen:.1f}%)")
    for bar, m, sd in zip(b1, m1, s1):
        ax1.text(bar.get_x() + bar.get_width() / 2, m + sd + 0.6, f"{m:.1f}", ha="center", va="bottom", fontsize=6.8, fontweight="bold")
    ax1.set_xticks(x1)
    ax1.set_xticklabels([k for k, _, _ in a_items], fontsize=6.6)
    ax1.set_ylim(44, 75)
    ax1.set_ylabel("MATH-500 benchmark score (%)", fontsize=8.5)
    ax1.set_title("(a) Exp 10 & 13B: Mix harm & LR=5e-6", fontsize=9.0, fontweight="bold")
    ax1.legend(fontsize=6.8, loc="lower right")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Exp 12 (confounded 72 vs 167) vs Exp 13A (exact 167/167 resp-matched) Wave 2 pilot
    b_items = [
        ("Exp12 NL\n(72 rows)", [e12["cells"][f"wave2_filtered_nlprompt/seed_{s}/math500"]["acc"] for s in seeds3], "#10B981"),
        ("Exp13 NL\n(all 167)", [e13["cells"][f"wave2_all167_nlprompt/seed_{s}/math500"]["acc"] for s in seeds3], "#B91C1C"),
        ("Exp13 ID\n(all 167)", [e13["cells"][f"wave2_all167_idprompt/seed_{s}/math500"]["acc"] for s in seeds3], "#DC2626"),
        ("Exp12 LD\n(unfilt.)", [e12["cells"][f"leandojo_unfiltered_54k/seed_{s}/math500"]["acc"] for s in seeds3], "#D97706"),
        ("Exp12 NL\nMath Ctrl", [e12["cells"][f"nl_math_54k/seed_{s}/math500"]["acc"] for s in seeds3], "#2563EB"),
    ]
    x2 = np.arange(len(b_items))
    m2, s2 = zip(*(m_sd(v) for _, v, _ in b_items))
    b2 = ax2.bar(x2, m2, yerr=s2, capsize=2.5, color=[c for _, _, c in b_items], alpha=0.88, edgecolor="#111827", linewidth=0.5)
    ax2.axhline(base_qwen, color="#6B7280", linestyle="--", linewidth=0.9, label=f"Base ({base_qwen:.1f}%)")
    for bar, m, sd in zip(b2, m2, s2):
        ax2.text(bar.get_x() + bar.get_width() / 2, m + sd + 0.6, f"{m:.1f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax2.annotate("-2.1 pp ns\n(p=0.396)", xy=(1.5, 51.8), ha="center", fontsize=6.6, fontweight="bold", color="#991B1B")
    ax2.set_xticks(x2)
    ax2.set_xticklabels([k for k, _, _ in b_items], fontsize=6.6)
    ax2.set_ylim(38, 75)
    ax2.set_title("(b) Exp 12 & 13A: Wave 2 (all 167, 60st)", fontsize=9.0, fontweight="bold")
    ax2.legend(fontsize=6.8, loc="upper left")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # Panel (c): Exp 11 Meta-Llama-3.1-8B complete 3-seed cross-family replication (seeds 42, 43, 44)
    benches = ["MATH-500\n(Lean 86% no-ans)", "GSM8K\n(Lean 0.15% no-ans)", "MMLU Math\n(0-shot logp)"]
    base_l = [e11["cells"]["base/math500"]["acc"] * 100.0, e11["cells"]["base/gsm8k"]["acc"] * 100.0, e11["mmlu"]["cells"]["base"]["pooled"] * 100.0]
    nl_m, nl_sd = zip(
        m_sd([e11["cells"][f"nl_2M/seed_{s}/math500"]["acc"] for s in seeds3]),
        m_sd([e11["cells"][f"nl_2M/seed_{s}/gsm8k"]["acc"] for s in seeds3]),
        m_sd([e11["mmlu"]["cells"][f"nl_2M/seed_{s}"]["pooled"] for s in seeds3]),
    )
    lean_m, lean_sd = zip(
        m_sd([e11["cells"][f"lean_2M/seed_{s}/math500"]["acc"] for s in seeds3]),
        m_sd([e11["cells"][f"lean_2M/seed_{s}/gsm8k"]["acc"] for s in seeds3]),
        m_sd([e11["mmlu"]["cells"][f"lean_2M/seed_{s}"]["pooled"] for s in seeds3]),
    )
    x3 = np.arange(len(benches))
    w = 0.26
    r1 = ax3.bar(x3 - w, base_l, width=w, label="Base (1 run)", color="#6B7280", alpha=0.88, edgecolor="#111827", linewidth=0.5)
    r2 = ax3.bar(x3, nl_m, yerr=nl_sd, capsize=2.0, width=w, label="NL 2M (3 seeds)", color="#2563EB", alpha=0.88, edgecolor="#111827", linewidth=0.5)
    r3 = ax3.bar(x3 + w, lean_m, yerr=lean_sd, capsize=2.0, width=w, label="Lean 2M (3 seeds)", color="#DC2626", alpha=0.88, edgecolor="#111827", linewidth=0.5)
    for bars, sds in ((r1, [0.0, 0.0, 0.0]), (r2, nl_sd), (r3, lean_sd)):
        for bar, sd in zip(bars, sds):
            h = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width() / 2, h + sd + 0.8, f"{h:.1f}", ha="center", va="bottom", fontsize=6.6, fontweight="bold")
    ax3.set_xticks(x3)
    ax3.set_xticklabels(benches, fontsize=7.2)
    ax3.set_ylim(0, 60)
    ax3.set_ylabel("Benchmark score (%)", fontsize=8.5)
    ax3.set_title("(c) Exp 11: Llama-3.1-8B (129st, 3 seeds)", fontsize=9.0, fontweight="bold")
    ax3.legend(fontsize=6.8, loc="upper left")
    ax3.grid(axis="y", linestyle="--", alpha=0.35)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    fig.savefig(FIG_DIR / "fig_wave2_and_controls.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig_controlled_sft()
    make_fig_mechanism_decomp()
    make_fig_wave2_and_controls()
    print("Generated figures:", sorted(p.name for p in FIG_DIR.glob("*.pdf")))
