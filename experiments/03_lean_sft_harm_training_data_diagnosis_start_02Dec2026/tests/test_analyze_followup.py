import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyze_followup as af  # noqa: E402


def _write(d: Path, rows):
    d.mkdir(parents=True, exist_ok=True)
    for name in ("preds_math500.jsonl", "preds_gsm8k.jsonl"):
        with open(d / name, "w") as h:
            for i, (ok, boxed) in enumerate(rows):
                raw = "\\boxed{1}" if boxed else "so it is 1"
                h.write(json.dumps({"id": str(i), "correct": None, "pred_raw": raw, "pred_answer": "", "gold": "1"}) + "\n")
                h.write(json.dumps({"id": str(i), "correct": ok, "pred_raw": raw, "pred_answer": "1" if boxed else "", "gold": "1"}) + "\n")


def test_mcnemar_exact_hand_value():
    assert af.mcnemar_exact(0, 0) == 1.0
    assert abs(af.mcnemar_exact(0, 5) - 2 / 32) < 1e-12


def test_end_to_end_fixture(tmp_path):
    spec = {
        ("lean_2M", "eval_exp01_prompt"): [(True, True), (False, False), (False, False), (False, False)],
        ("lean_2M", "eval_boxed_instruction"): [(True, True), (True, True), (False, True), (False, False)],
        ("nl_2M", "eval_exp01_prompt"): [(True, True), (True, True), (True, True), (False, True)],
        ("nl_2M", "eval_boxed_instruction"): [(True, True), (True, True), (True, True), (False, True)],
        ("base", "eval_exp01_prompt"): [(True, True), (False, True), (False, False), (False, False)],
        ("base", "eval_boxed_instruction"): [(True, True), (False, True), (False, True), (False, False)],
    }
    for (c, p), rows in spec.items():
        _write(tmp_path / c / "seed_42" / p, rows)
    out = tmp_path / "s.json"
    sys.argv = ["x", "--runs", str(tmp_path), "--out", str(out), "--draws", "200"]
    af.main()
    s = json.loads(out.read_text())
    assert s["cells"]["lean_2M/eval_exp01_prompt/math500"]["accuracy"] == 0.25
    assert s["recovery_math500"]["gap_exp01_prompt"] == -0.5 and s["recovery_math500"]["gap_instructed"] == -0.25
    assert s["recovery_math500"]["recovery"] == 0.5
    assert s["prereg_checks"]["P2_pass (>= 10 pp)"] is True
