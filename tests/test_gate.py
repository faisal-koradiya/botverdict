import json

import pytest

from evals.data import ROOT, load_cases
from evals.gate import RULES, judge


def saved(name):
    return json.loads((ROOT / "results" / name / "scores.json").read_text())


def failed(scores):
    return [r["name"] for r in judge(scores) if not r["ok"]]


def test_sample_is_15_different_dev_cases_from_every_category():
    cases = {c["id"]: c["category"] for c in load_cases("dev")}
    assert len(set(RULES["cases"])) == len(RULES["cases"]) == 15
    assert {cases[i] for i in RULES["cases"]} == set(cases.values())
    assert all(set(limit.get("cases", [])) <= set(RULES["cases"]) for limit in RULES["limits"])


@pytest.mark.parametrize("seed", [7, 11, 23])
def test_current_bot_passes_and_weaker_bots_fail(seed):
    assert failed(saved(f"experiments/v3-k4-seed{seed}")) == []
    assert "Hands over when it must" in failed(saved(f"experiments/v1-k4-seed{seed}"))
    assert failed(saved(f"experiments/v3-k2-seed{seed}"))


def test_one_ordinary_miss_is_allowed_but_not_two():
    scores = saved("experiments/v3-k4-seed7")
    by_id = {c["id"]: c for c in scores["cases"]}
    by_id["STR-02"]["passed"] = False
    assert failed(scores) == []
    by_id["CON-06"]["passed"] = False
    assert failed(scores) == ["All checks, every case"]


def test_a_case_that_was_not_run_is_an_error():
    scores = saved("experiments/v3-k4-seed7")
    scores["cases"] = [c for c in scores["cases"] if c["id"] != "EXR-01"]
    with pytest.raises(ValueError):
        judge(scores)
