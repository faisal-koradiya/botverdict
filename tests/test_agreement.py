import pytest

from judge_validation.agreement import compare, kappa


def test_kappa_on_a_worked_example():
    pairs = [(True, True)] * 20 + [(True, False)] * 5 + [(False, True)] * 10 + [(False, False)] * 15
    assert kappa(pairs) == pytest.approx(0.4)


def test_kappa_is_undefined_when_one_side_never_varies():
    assert kappa([(True, True), (False, True)]) is None
    assert kappa([]) is None


def test_compare_names_the_disagreements_and_skips_blanks():
    labels = [{"id": i, "faithfulness": f, "correctness": "", "no_forbidden_claim": ""} for i, f in
              [("A", "pass"), ("B", "fail"), ("C", "pass"), ("D", "fail")]]
    verdicts = {i: {"faithfulness": {"pass": p}} for i, p in [("A", True), ("B", False), ("C", False), ("D", True)]}
    result = compare(labels, verdicts)["faithfulness"]
    assert (result["agreement"], result["kappa"], result["trusted"]) == (0.5, 0.0, False)
    assert (result["judge_too_strict"], result["judge_too_lenient"]) == (["C"], ["D"])
    assert compare(labels, verdicts)["correctness"]["answers"] == 0
    assert compare(labels, verdicts, {"C", "D"})["faithfulness"]["trusted"]


def test_compare_does_not_count_an_unanswered_label_as_a_fail():
    labels = [{"id": "A", "faithfulness": "?", "correctness": "?", "no_forbidden_claim": "?"}]
    assert compare(labels, {"A": {"faithfulness": {"pass": True}}})["faithfulness"]["answers"] == 0
