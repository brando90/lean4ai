import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_instructed_prompt_patches_exp01_harness():
    import eval_formatted as ef

    p = ef.instructed_prompt("  What is 1+1? ")
    assert p == "Problem:\nWhat is 1+1?\n\nPut your final answer within \\boxed{}.\n\nSolution:\n"
    assert ef.em.eval_prompt is ef.instructed_prompt
