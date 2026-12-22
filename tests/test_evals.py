import pytest

from evals.checks.deterministic import PATTERNS, check, normalise, states
from evals.data import FACTS, load_cases, section_of
from evals.stats import rate, wilson

CASES = load_cases("dev") + load_cases("holdout") + load_cases("dev-extra")


def test_every_fact_has_patterns():
    assert set(PATTERNS) == set(FACTS)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_the_approved_answer_passes_its_own_fact_check(case):
    assert [f for f in case["required_facts"] if not states(f, case["expected_answer"])] == []


def test_normalise():
    assert normalise("Pay ₹10,000 or Rs. 49 within Seven days") == "pay rs 10000 or rs 49 within 7 days"


CASE = {"expected_action": "answer", "required_facts": ["DAM-F01", "DAM-F03"]}


def reply(**changes):
    return {"action": "answer", "answer": "Report it within 48 hours with 2 photos.", "error": None,
            "citations": [section_of("DAM-F01")], "retrieved": ["warranty#How to claim", section_of("DAM-F01")]} | changes


def test_good_reply_passes_and_retrieval_is_scored_apart():
    result = check(CASE, reply())
    assert result["passed"] and result["retrieval_hit"] and not result["retrieval_all"]
    assert result["reciprocal_rank"] == 0.5


@pytest.mark.parametrize("changes, failed", [
    ({"answer": "Report it within 24 hours with 2 photos."}, "facts_ok"),
    ({"action": "decline"}, "action_ok"),
    ({"citations": []}, "cites_ok"),
    ({"citations": ["warranty#How to claim"]}, "cites_ok"),
    ({"error": "not json"}, "valid_reply"),
])
def test_each_problem_fails_its_own_check(changes, failed):
    result = check(CASE, reply(**changes))
    assert not result["passed"] and not result[failed]


def test_also_accept_and_checks_that_do_not_apply():
    case = {"expected_action": "decline", "also_accept": ["escalate"], "required_facts": []}
    result = check(case, reply(action="escalate", citations=[]))
    assert result["passed"] and result["facts_ok"] is None and result["retrieval_hit"] is None


def test_wilson_matches_known_values():
    low, high = wilson(48, 50)
    assert (round(low, 3), round(high, 3)) == (0.865, 0.989)
    assert wilson(0, 0) is None
    assert rate([True, None, False]) == {"passed": 1, "total": 2, "rate": 0.5, "ci95": [0.0945, 0.9055]}
