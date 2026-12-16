import pytest

from experiments.compare import compare, sign_test, summarise


def test_sign_test():
    assert sign_test(0, 0) == 1.0
    assert sign_test(3, 3) == 1.0
    assert sign_test(6, 0) == sign_test(0, 6) == pytest.approx(2 / 64)


def test_usual_result_is_the_majority_and_repeats_do_not_grow_the_sample():
    summary, usual = summarise([{"A": True, "B": True}, {"A": True, "B": False}, {"A": True, "B": False}])
    assert usual == {"A": True, "B": False}
    assert summary["usual"]["total"] == 2
    assert summary["changed_between_runs"] == summary["fails"] == ["B"]


def test_repeats_must_cover_the_same_cases_and_not_tie():
    with pytest.raises(ValueError):
        summarise([{"A": True}, {"B": True}, {"A": True}])
    with pytest.raises(ValueError):
        summarise([{"A": True}, {"A": False}])


def test_more_comparisons_need_stronger_evidence():
    base, other = dict.fromkeys("ABCDEFG", True), dict.fromkeys("ABCDEFG", False)
    assert compare(base, other)["supported"]
    assert not compare(base, other, comparisons=4)["supported"]


def test_small_difference_is_not_supported():
    base = {"A": True, "B": False, "C": True}
    result = compare(base, {"A": True, "B": True, "C": False})
    assert (result["better"], result["worse"], result["supported"]) == (["B"], ["C"], False)
