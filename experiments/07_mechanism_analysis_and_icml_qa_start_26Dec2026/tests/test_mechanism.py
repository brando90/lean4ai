import json
from pathlib import Path

SUMMARY = Path(__file__).resolve().parents[1] / "results/mechanism_summary.json"


def test_exp04_reproduction_and_invariants():
    d = json.loads(SUMMARY.read_text())
    assert d["n_total"] == 500
    assert d["cells"]["base"]["benchmark_score"] == 0.548
    lean_mean = sum(d["cells"][f"lean_{s}"]["benchmark_score"] for s in (42, 43, 44)) / 3
    nl_mean = sum(d["cells"][f"nl_{s}"]["benchmark_score"] for s in (42, 43, 44)) / 3
    assert abs(lean_mean - 0.486) < 1e-6
    assert abs(nl_mean - 0.640) < 1e-6
    assert sum(v["n"] for v in d["per_subject"].values()) == 500
    assert all(v["lean_minus_nl"] < 0 for v in d["per_subject"].values())
    assert d["optimizer_update_audit"]["lean_43"]["global_step"] == 211
    assert d["optimizer_update_audit"]["nl_43"]["global_step"] == 124
    assert d["transitions_vs_base"]["lean"]["unanimous_3of3_forget"] == 46
    assert d["transitions_vs_base"]["lean"]["unanimous_3of3_forget_with_extractable_answer"] == 30
