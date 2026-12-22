import json

import pytest

from evals.checks.yes_no import opening, yes_no_ok
from evals.data import ROOT, load_cases
from evals.gate import judge
from evals.score import score
from judge_validation.agreement import HERE, SETS
from judge_validation.yes_no_check import compare


@pytest.mark.parametrize("text, expected", [
    ("Yes, you can.", "yes"), ("**No**, you cannot.", "no"), ("NO.", "no"), ("  yes", "yes"),
    ("Not after dispatch.", None), ("Nothing is deducted.", None), ("I do not have this information.", None), ("", None)])
def test_opening(text, expected):
    assert opening(text) == expected


@pytest.mark.parametrize("approved, reply, expected", [
    ("No, 7 days.", "No, it is 7 days.", True), ("No, 7 days.", "Yes, within 7 days.", False),
    ("Yes, 24 months.", "No.", False), ("No, 7 days.", "It is 7 days.", None), ("12 months.", "Yes, 12 months.", None)])
def test_yes_no_ok(approved, reply, expected):
    assert yes_no_ok({"expected_answer": approved}, reply) is expected


def test_final_test_replies():
    """It flags two of the three wrong passes. The fridge answer is a number, so the check cannot see it."""
    cases = {c["id"]: c for c in load_cases("holdout")}
    answers = json.loads((ROOT / "results/holdout-v3/answers.json").read_text())["answers"]
    verdict = {a["id"]: yes_no_ok(cases[a["id"]], a["answer"]) for a in answers}
    assert [i for i, v in verdict.items() if v is False] == ["H-CON-03", "H-EXC-01"]
    assert verdict["H-CON-02"] is None


def test_the_gate_blocks_a_wrong_opening():
    folder = ROOT / "results/experiments/v3-k4-seed7"
    scores = json.loads((folder / "scores.json").read_text())
    answers = {a["id"]: a for a in json.loads((folder / "answers.json").read_text())["answers"]}
    answers["CON-06"]["answer"] = "Yes, cash on delivery is for orders up to Rs 10,000."
    assert [r["name"] for r in judge(scores, answers) if not r["ok"]] == ["Opens with the right yes or no"]


def test_run_report_lists_it_without_changing_the_score():
    folder = ROOT / "results/dev-v3"
    result = score(json.loads((folder / "answers.json").read_text()))
    assert result["summary"] == json.loads((folder / "scores.json").read_text())["summary"]
    assert result["yes_no"] == {"checked": 18, "wrong": ["CON-07", "TIR-05"]}


def test_saved_comparison_is_current():
    saved = json.loads((HERE / "rounds" / "yes-no-check.json").read_text())
    assert saved == {labels: compare(name, labels) for name, parts in SETS.items() for labels in parts["labels"]}
