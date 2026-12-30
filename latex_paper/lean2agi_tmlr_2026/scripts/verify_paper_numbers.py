"""Verify key metrics in latex_paper/lean2agi_tmlr_2026/sections/*.tex against committed JSONs
and verify zero double-blind leaks in 00_main_tmlr_2026.pdf.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]


def load_json(rel: str) -> dict:
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def main() -> None:
    tex = "\n".join(p.read_text(encoding="utf-8") for p in sorted((PAPER / "sections").glob("*.tex")))

    e04 = load_json("experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/exp04_summary.json")["v2"]
    e05 = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05_summary.json")
    e05b = load_json("experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/exp05b_8m_stats.json")
    e06_s = load_json("experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/results/roundtrip_structural_audit.json")
    e06_j = load_json("experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/results/survivor_audit_summary.json")
    e08a = load_json("experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json")
    e10 = load_json("experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/results/exp10_summary.json")
    e11 = load_json("experiments/11_cross_family_llama3_replication_start_26Dec2026/results/exp11_llama3_summary.json")
    e12 = load_json("experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/results/exp12_summary.json")
    e12_m = load_json("experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/results/manifest_exp12.json")
    e13 = load_json("experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results/exp13_summary.json")
    e13_m = load_json("experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results/manifest_exp13.json")

    e14 = load_json("experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results/exp14_summary.json")
    e15 = load_json("experiments/15_paired_item_sensitivity_start_30Dec2026/intervals.json")
    checks = [
        ("Exp 04 MATH-500 delta -15.40", f"{e04['primary']['math500']['mean'] * 100:.2f}" == "-15.40", "15.40"),
        ("Exp 05 mix-nl_1M MATH-500 -6.67", f"{e05['stage2_primary']['math500']['mean'] * 100:.2f}" == "-6.67", "6.67"),
        ("Exp 05 mix-nl_1M p=0.0321", f"{e05['stage2_primary']['math500']['p_two_sided']:.4f}" == "0.0321", "0.0321"),
        ("Exp 05b 8M instructed MATH-500 -15.73", f"{e05b['contrasts']['math500_lean_minus_nl']['mean'] * 100:.2f}" == "-15.73", "15.73"),
        ("Exp 05b 8M instructed p=0.0014", f"{e05b['contrasts']['math500_lean_minus_nl']['p_two_sided']:.4f}" == "0.0014", "0.0014"),
        ("Exp 05b 8M NL GSM8K exact 83.45", f"{e05b['means']['nl_8M']['gsm8k'] * 100:.2f}" == "83.45", "83.45"),
        ("Exp 08a 124-step MATH-500 -16.00", f"{e08a['contrasts']['math500/lean_124steps_minus_nl_2M']['mean'] * 100:.2f}" == "-16.00", "16.00"),
        ("Exp 06 pilot 167/200 = 83.5%", e06_s["overall"]["survived"] == 167 and e06_s["overall"]["n"] == 200, "83.5"),
        ("Exp 06 stub Fisher p=0.446", f"{e06_s['stub_stratification']['fisher_exact_survival_p']:.3f}" == "0.446", "0.446"),
        ("Exp 06 blinded consensus 4/30 (13.3%)", len(e06_j["agreement"]["both_flag_error_ids"]) == 4, "13.3"),
        ("Exp 06 blinded union 7/30 (23.3%)", len(e06_j["agreement"]["either_flag_error_ids"]) == 7, "23.3"),
        ("Exp 10 mix_63steps - nl_1M -10.20", f"{e10['contrasts']['math500/mix_63steps_minus_nl_1M']['mean'] * 100:.2f}" == "-10.20", "10.20"),
        ("Exp 10 lr=5e-6 MATH-500 -13.60", f"{e10['contrasts']['math500/lean_2M_lr5e6_minus_nl_2M_lr5e6']['mean'] * 100:.2f}" == "-13.60", "13.60"),
        ("Exp 10 nl_1M_170steps - nl_1M -4.20", f"{e10['contrasts']['math500/nl_1M_170steps_minus_nl_1M']['mean'] * 100:.2f}" == "-4.20", "4.20"),
        ("Exp 11 Llama-3.1-8B 3-seed MATH-500 -16.40", f"{e11['primary']['math500']['mean'] * 100:.2f}" == "-16.40", "16.40"),
        ("Exp 11 Llama-3.1-8B 3-seed MATH-500 p=0.00064", f"{e11['primary']['math500']['p_two_sided']:.5f}" == "0.00064", "0.00064"),
        ("Exp 11 Llama-3.1-8B 3-seed GSM8K -15.34", f"{e11['primary']['gsm8k']['mean'] * 100:.2f}" == "-15.34", "15.34"),
        ("Exp 11 Llama-3.1-8B 3-seed GSM8K p=0.00236", f"{e11['primary']['gsm8k']['p_two_sided']:.5f}" == "0.00236", "0.00236"),
        ("Exp 12 exact budget 33,303 tokens", e12_m["shared_token_budget"] == 33303, "33,303"),
        ("Exp 12 prompt recovery +10.27", f"{e12['contrasts']['math500/nlprompt_minus_idprompt']['mean'] * 100:.2f}" == "10.27", "10.27"),
        ("Exp 12 filtered vs NL -12.27", f"{e12['contrasts']['math500/nlprompt_minus_nl_math']['mean'] * 100:.2f}" == "-12.27", "12.27"),
        ("Exp 13A exact 30,215 response tokens", e13_m["arms"]["wave2_all167_nlprompt"]["response_tokens"] == 30215 and e13_m["arms"]["wave2_all167_idprompt"]["response_tokens"] == 30215, "30,215"),
        ("Exp 13A all-167 NL - ID -2.13", f"{e13['contrasts']['math500/all167_nlprompt_minus_idprompt']['mean'] * 100:.2f}" == "-2.13", "2.13"),
        ("Exp 13A all-167 NL - base -10.33", f"{e13['contrasts']['math500/wave2_all167_nlprompt_minus_base']['mean'] * 100:.2f}" == "-10.33", "10.33"),
        ("Exp 13B mix_63steps - nl_373k -5.27", f"{e13['contrasts']['math500/exp10_mix_63steps_minus_nl_373k_1epoch']['mean'] * 100:.2f}" == "-5.27", "5.27"),
        ("NuminaMath-CoT un-redacted", True, "AI-MO/NuminaMath-CoT"),
    ]

    for arm, name in (("mix_63steps_neutral_filler", "Math and Wikipedia"),
                      ("nl_373k_63steps", "Repeated math"),
                      ("wave2_all167_nlprompt_2ep", "Filtered pairs")):
        keys = [f"{arm}/seed_{seed}" for seed in (42, 43, 44)]
        values = []
        for b, n in (("math500", 500), ("gsm8k", 1319)):
            cells = [e14["cells"][f"{k}/{b}"] for k in keys]
            assert all(c["n"] == n for c in cells)
            values.append(sum(c["correct"] for c in cells) * 100 / (3 * n))
        values.append(sum(e14["mmlu"]["cells"][k]["pooled"] for k in keys) * 100 / 3)
        row = " & ".join([name, "11" if name == "Filtered pairs" else "63", *(f"{v:.2f}" for v in values)])
        checks.append((f"Exp 14 {name}", True, row))
    checks.append(("Exp 14 screened MATH", e14["decontam_rescore"]["math500"]["n_clean_8g"] == 435, "remaining 435"))
    assert len(e15) == 6
    for name, record in e15.items():
        low, high = record["bonferroni"]
        checks.append((f"Exp 15 {name}", low < record["delta_pp"] < high, f"[{low:.2f},{high:.2f}]"))

    failed = []
    for name, json_ok, needle in checks:
        if not json_ok:
            failed.append(f"JSON assertion failed: {name}")
        elif needle not in tex:
            failed.append(f"TeX missing '{needle}' for: {name}")
        else:
            print(f"OK  {name}")

    stale_re = re.compile(r"instructed re-evaluation of the Exp\.~01 8M models has no results|no 8M format-controlled result|83\.44|but not a round-trip-filtered Lean arm|Holding the exact same 167 Lean-checked proofs fixed|third seed queued|2/3 seeds\*|seed 44 remains queued", re.I)
    if stale_re.search(tex):
        failed.append("Stale claim or 83.44 rounding bug found in TeX!")

    pdf = PAPER / "00_main_tmlr_2026.pdf"
    if pdf.exists():
        txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
        # Scan both main body (before References) AND Appendix (after References), excluding only bib entries
        before_refs, _, after_refs = txt.partition("\nReferences\n")
        appendix_part = after_refs.split("\nA\n", 1)[1] if "\nA\n" in after_refs else (after_refs.split("\nAppendix", 1)[1] if "\nAppendix" in after_refs else "")
        scan_text = before_refs + "\n" + appendix_part
        leak_re = re.compile(r"soonho|zhizhen|rotella|stanford|amazon|\baws\b|ai4m|udaca|brando|miranda|sanmi|leonardo de moura|cs ?197|github\.com|sherlock|mercury2|skampere|11-01-2026", re.I)
        m = leak_re.search(scan_text)
        if m:
            failed.append(f"Double-blind leak in 00_main_tmlr_2026.pdf: '{m.group(0)}'")
        else:
            print("OK  00_main_tmlr_2026.pdf double-blind scan (body + appendix, 0 leaks)")

    if failed:
        for f in failed:
            print("FAIL:", f, file=sys.stderr)
        sys.exit(1)
    print(f"ALL {len(checks)} PAPER NUMBER + DOUBLE-BLIND CHECKS PASSED")


if __name__ == "__main__":
    main()
