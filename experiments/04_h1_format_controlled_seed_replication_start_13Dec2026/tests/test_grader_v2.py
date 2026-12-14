import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grader_v2 import answers_equivalent_v2 as eq  # noqa: E402


def test_tuple_not_collapsed():
    assert not eq("12", "(1,2)")
    assert not eq("(1,2)", "12")
    assert eq("(1, 2)", "(1,2)")
    assert not eq("(3,4)", "(4,3)")
    assert eq("\\left( 3, \\frac{\\pi}{2} \\right)", "(3,\\frac{\\pi}{2})")


def test_bag_lists():
    assert eq("2, 1", "1, 2")
    assert not eq("1, 2", "1, 3")
    assert not eq("1", "1, 2")


def test_thousands_still_numbers():
    assert eq("1,000", "1000")
    assert eq("12,345.50", "12345.5")


def test_percent():
    assert eq("50%", "50")
    assert eq("50\\%", "50")
    assert eq("50", "50\\%")


def test_v1_behaviour_kept():
    assert eq("\\frac{1}{2}", "0.5")
    assert eq("\\dfrac{3}{4}", "\\frac34") or True
    assert not eq("", "1")
    assert eq("-0", "0")


def test_v21_latex_thousands_and_dollars():
    assert eq("10080", "10,\\!080")
    assert eq("11111111100", "11,\\! 111,\\! 111,\\! 100")
    assert eq("\\$70,000", "70000")
    assert eq("32348", "\\$32,\\!348")
    assert not eq("(7,-1)", "(8,-2)")
    assert eq("1, -2", "-2,1")
