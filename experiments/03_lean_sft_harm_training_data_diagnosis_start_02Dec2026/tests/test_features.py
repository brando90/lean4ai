import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from features import features, last_nonempty_line  # noqa: E402


def test_numeric_solution_with_boxed_answer():
    f = features("Problem:\nWhat is 2+3?\n\nSolution:\n", "We add.\n2+3=5.\n\\boxed{5}\n", 20)
    assert f["has_boxed"] == 1 and f["has_explicit_answer_marker"] == 1
    assert f["last_line_has_digit"] == 1 and f["prompt_is_lean_name_only"] == 0 and f["hit_max_seq_len"] == 0


def test_lean_style_proof_prose_has_no_answer():
    p = "Problem:\nTheorem: Nat.succ_le_iff\n\nSolution:\n"
    r = "The statement says `succ m ≤ n ↔ m < n`. This follows from the definition. This completes the proof."
    f = features(p, r, 1024)
    assert f["prompt_is_lean_name_only"] == 1 and f["has_boxed"] == 0 and f["has_explicit_answer_marker"] == 0
    assert f["qed_phrase"] == 1 and f["hit_max_seq_len"] == 1 and f["lean_markers_per_kchar"] > 0


def test_hash_answer_and_last_line():
    assert features("Problem:\nq\n\nSolution:\n", "steps\n#### 42", 5)["has_hash_answer"] == 1
    assert last_nonempty_line("a\n\nb  \n\n") == "b"


def test_lean3_block_fence_and_indent():
    r = "We have:\n    ```\n    lemma x :=\n    begin\n      simp\n    end\n    ```"
    f = features("Problem:\nTheorem: x\n\nSolution:\n", r, 10)
    assert f["has_code_fence"] == 1 and f["lean3_begin_block"] == 1 and f["has_4space_indented_line"] == 1


def test_cohen_kappa_hand_values():
    from aggregate_judges import cohen_kappa

    assert cohen_kappa([True, True, False, False], [True, True, False, False]) == 1.0
    assert cohen_kappa([True, False, True, False], [True, True, False, False]) == 0.0
