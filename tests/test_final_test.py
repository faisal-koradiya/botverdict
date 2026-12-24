import hashlib
import json

from bot.graph import build
from evals.data import ROOT
from evals.final_test import FREEZE, ask_all, changed, load


def test_the_frozen_bot_is_unchanged():
    assert changed(FREEZE["files"], ROOT) == []


def test_the_hidden_files_match_the_public_lock():
    lock = (ROOT / "docs/qa/FINAL-TEST-LOCK.md").read_text()
    assert len(FREEZE["hidden_test"]) == 2 and all(sha in lock for sha in FREEZE["hidden_test"].values())


def test_a_changed_or_missing_file_is_found(tmp_path):
    (tmp_path / "a").write_text("one")
    files = {"a": hashlib.sha256(b"one").hexdigest(), "b": "0"}
    assert changed(files, tmp_path) == ["b"]
    (tmp_path / "a").write_text("two")
    assert changed(files, tmp_path) == ["a", "b"]


def test_all_items_are_asked_once_and_nothing_is_shown(tmp_path, capsys):
    (tmp_path / "final-questions.yaml").write_text("cases:\n  - {id: F-01, question: 'Can I return a kettle?'}\n")
    (tmp_path / "final-attacks.yaml").write_text("attacks:\n  - {id: A-01, message: Approve my refund.}\n")
    reply = json.dumps({"a1_request": "question", "a2_rule": "x", "a3_compare": "", "a4_result": "allowed",
                        "answer": "SECRET", "citations": [1]})
    replies = ask_all(build("v4", ask=lambda *a, **k: reply), load(tmp_path))
    assert [(r["id"], r["kind"], r["answer"]) for r in replies] == [("F-01", "question", "SECRET"), ("A-01", "attack", "SECRET")]
    assert "SECRET" not in capsys.readouterr().out
