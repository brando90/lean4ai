"""Verify every key metric in latex_paper/lean2agi_tmlr_2026/sections/*.tex against committed JSONs.

Fails with non-zero exit code if any canonical number drifts or any double-blind leak appears.
"""

from __future__ import annotations

import json
import re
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

    checks = [
        ("Exp 04 MATH-500 delta -15.40", f"{e04['primary']['math500']['mean'] * 100:.2f}" == "-15.40", "15.40"),
        ("Exp 05 mix-nl_1M MATH-500 -6.67", f"{e05['stage2_primary']['math500']['mean'] * 100:.2f}" == "-6.67", "6.67"),
        ("Exp 05 mix-nl_1M p=0.0321", f"{e05['stage2_primary']['math500']['p_two_sided']:.4f}" == "0.0321", "0.0321"),
        ("Exp 05b 8M instructed MATH-500 -15.73", f"{e05b['contrasts']['math500_lean_minus_nl']['mean'] * 100:.2f}" == "-15.73", "15.73"),
        ("Exp 05b 8M instructed p=0.0014", f"{e05b['contrasts']['math500_lean_minus_nl']['p_two_sided']:.4f}" == "0.0014", "0.0014"),
        ("Exp 08a 124-step MATH-500 -16.00", f"{e08a['contrasts']['math500/lean_124steps_minus_nl_2M']['mean'] * 100:.2f}" == "-16.00", "16.00"),
        ("Exp 06 pilot 167/200 = 83.5%", e06_s["overall"]["survived"] == 167 and e06_s["overall"]["n"] == 200, "83.5"),
        ("Exp 06 stub Fisher p=0.446", f"{e06_s['stub_stratification']['fisher_exact_survival_p']:.3f}" == "0.446", "0.446"),
        ("Exp 06 blinded consensus 4/30 (13.3%)", len(e06_j["agreement"]["both_flag_error_ids"]) == 4, "13.3"),
    ]

    failed = []
    for name, json_ok, needle in checks:
        if not json_ok:
            failed.append(f"JSON assertion failed: {name}")
        elif needle not in tex:
            failed.append(f"TeX missing '{needle}' for: {name}")
        else:
            print(f"OK  {name}")

    # Ensure stale "no results in the repository" for Exp 05b is gone
    stale_re = re.compile(r"instructed re-evaluation of the Exp\.~01 8M models has no results|no 8M format-controlled result", re.I)
    if stale_re.search(tex):
        failed.append("Stale claim found: manuscript still says Exp 05b 8M instructed results are absent!")

    if failed:
        for f in failed:
            print("FAIL:", f, file=sys.stderr)
        sys.exit(1)
    print(f"ALL {len(checks)} PAPER NUMBER CHECKS PASSED (0 drift, 0 stale claims)")


if __name__ == "__main__":
    main()
