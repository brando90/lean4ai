"""Mega-QA guard: key README numbers must match the committed result JSONs."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
README = (HERE / "README.md").read_text(encoding="utf-8")
D = json.loads((HERE / "results/data_diagnostics.json").read_text())
J = json.loads((HERE / "results/judge_summary.json").read_text())


def fmt(x, nd=4):
    return f"{x:.{nd}f}"


def test_data_numbers_in_readme():
    L, N = D["arms"]["lean_unfiltered"], D["arms"]["nl_math_control"]
    for arm in (L, N):
        for key in ("has_boxed", "has_explicit_answer_marker", "qed_phrase", "has_4space_indented_line",
                    "has_code_fence", "lean3_begin_block", "hit_max_seq_len", "prompt_is_lean_name_only"):
            assert fmt(arm[key]["share"]) in README, key
    assert f"{L['rows']:,}" in README and f"{N['rows']:,}" in README
    assert f"{L['prompt_tokens_total']:,}" in README and f"{N['supervised_tokens_total']:,}" in README
    assert f"`{L['optimizer_steps_at_micro2_accum16']}`" in README and f"`{N['optimizer_steps_at_micro2_accum16']}`" in README
    ov = D["benchmark_overlap_tfidf"]
    assert fmt(ov["math500__lean_unfiltered"]["mean_max_cosine"], 3) in README
    assert fmt(ov["gsm8k__nl_math_control"]["mean_max_cosine"]) in README
    assert all(v["train_rows_with_exact_benchmark_problem"] == 0 for v in ov.values())


def test_judge_numbers_in_readme():
    c = J["lanes"]["codex_vals"]
    assert fmt(c["lean_unfiltered"]["explicit_final_answer"]["share"], 3) in README
    assert fmt(c["nl_math_control"]["explicit_final_answer"]["share"], 3) in README
    assert fmt(c["lean_unfiltered"]["has_math_error_or_hallucination"]["share"], 3) in README
    assert str(c['lean_unfiltered']['quality_1to5']['mean']) in README
    a = J["agreement"]["claude_vals_vs_codex_vals"]
    assert f"{a['fidelity_1to5_mean_abs_diff']:.2f}" in README
    for arm in ("lean_unfiltered", "nl_math_control"):
        k = J["agreement"][f"claude_vals_vs_codex_vals__{arm}"]
        for key in ("has_math_error_or_hallucination_kappa", "worked_computation_kappa"):
            assert f"`{k[key]}`" in README, (arm, key)
