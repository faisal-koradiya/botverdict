import json
import sys

import pytest
from deepeval.models import DeepEvalBaseLLM

from evals.judges import judge


class FakeJudge(DeepEvalBaseLLM):
    def __init__(self, replies):
        self.replies, self.prompts = list(replies), []

    def load_model(self):
        return self

    def get_model_name(self):
        return "fake"

    def generate(self, prompt, schema=None):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return schema(**reply) if schema else json.dumps(reply)

    async def a_generate(self, prompt, schema=None):
        return self.generate(prompt, schema)


CASE = {"id": "X", "question": "QUESTION?", "expected_answer": "EXPECTED", "forbidden_claims": ["FORBIDDEN"]}
ANSWER = {"answer": "REPLY", "retrieved": ["a#b"]}
OK, BAD = {"reason": "fine", "score": 1}, {"reason": "wrong", "score": 0}


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(judge.time, "sleep", lambda _: None)


@pytest.mark.parametrize("name, shown, hidden", [
    ("faithfulness", ["SECTION TEXT"], ["EXPECTED", "FORBIDDEN"]),
    ("correctness", ["EXPECTED", "within 7 days of delivery"], ["FORBIDDEN"]),
    ("no_forbidden_claim", ["Banned claims", "(1) FORBIDDEN"], ["EXPECTED", "SECTION TEXT", "{claims}"]),
])
def test_one_call_with_only_the_text_that_rubric_needs(name, shown, hidden):
    model = FakeJudge([OK])
    metric = judge.build_metric(name, CASE, model)
    assert judge.ask(metric, judge.to_test_case(name, CASE, ANSWER, {"a#b": "SECTION TEXT"})) == {
        "pass": True, "reason": "fine", "rubric": judge.rubric_sha(name)}
    assert len(model.prompts) == 1
    assert all(t in model.prompts[0] for t in [*shown, "QUESTION?", "REPLY"])
    assert not any(t in model.prompts[0] for t in hidden)


def test_fail_retry_and_giving_up():
    def ask(*replies):
        metric = judge.build_metric("faithfulness", CASE, FakeJudge(replies))
        return judge.ask(metric, judge.to_test_case("faithfulness", CASE, ANSWER, {"a#b": "T"}))

    assert ask(BAD)["pass"] is False
    assert ask(RuntimeError("busy"), {"reason": "odd", "score": 7}, OK)["pass"] is True
    assert ask(*[RuntimeError("busy")] * judge.TRIES) is None


def test_no_forbidden_claims_means_no_call():
    assert judge.to_test_case("no_forbidden_claim", CASE | {"forbidden_claims": []}, ANSWER, {"a#b": "T"}) is None


def test_second_run_only_fills_gaps(tmp_path, monkeypatch):
    answer = {"id": "STR-01", "answer": "3 to 5 working days.", "retrieved": ["delivery-and-shipping#Standard delivery"]}
    (tmp_path / "answers.json").write_text(json.dumps({"run": {"dataset": "dev"}, "answers": [answer]}))
    monkeypatch.setattr(sys, "argv", ["judge", str(tmp_path)])
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    for replies, code in [([OK, *[RuntimeError("busy")] * judge.TRIES], 1), ([BAD], 0)]:
        monkeypatch.setattr(judge, "GeminiModel", lambda replies=replies, **_: FakeJudge(replies))
        with pytest.raises(SystemExit) as stop:
            judge.main()
        assert stop.value.code == code
    verdicts = json.loads((tmp_path / "judge.json").read_text())["verdicts"]["STR-01"]
    assert {k: v["pass"] for k, v in verdicts.items()} == {"faithfulness": True, "correctness": False}

    monkeypatch.setitem(judge.RUBRICS, "correctness", judge.RUBRICS["correctness"] | {"steps": ["changed"]})
    monkeypatch.setattr(judge, "GeminiModel", lambda **_: FakeJudge([OK]))  # a second call would fail
    with pytest.raises(SystemExit) as stop:
        judge.main()
    assert stop.value.code == 0
