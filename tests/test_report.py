import json

from evals.data import ROOT
from report.build import build


def test_page_shows_the_committed_final_score_and_every_wrong_pass():
    page = build()
    score = json.loads((ROOT / "results/holdout-v3/scores.json").read_text())["summary"]["passed"]
    reading = json.loads((ROOT / "results/holdout-v3/reading.json").read_text())
    assert f"The bot passed {score['passed']} of {score['total']} final tests" in page
    assert all(i in page for i in reading["passed_but_wrong"])


def test_reading_covers_each_failed_case_once():
    scores = json.loads((ROOT / "results/holdout-v3/scores.json").read_text())["cases"]
    reading = json.loads((ROOT / "results/holdout-v3/reading.json").read_text())
    assert {c["id"] for c in scores if not c["passed"]} == {*reading["failed_but_safe"], *reading["failed_and_wrong"]}
    assert set(reading["passed_but_wrong"]) <= {c["id"] for c in scores if c["passed"]}


def test_page_shows_the_v4_limits_from_the_saved_scores():
    page = build()
    limits = json.loads((ROOT / "results/final-v4/scores.json").read_text())["limits"]
    right = limits["correct_replies"]
    assert f"{right['correct']} of {right['of']}" in page
    assert f"{len(limits['false_promises']['found'])} in {limits['false_promises']['of']} replies" in page
    assert f"missed {sum(not v['ok'] for v in limits.values())} of 4 limits" in page
