"""The public chat page: the bot's saved replies to the approved questions, with their test results."""
import json
from pathlib import Path

from bot.retriever import load_sections
from evals.data import load_cases
from report.build import RESULTS, read

RUNS = {"holdout": ("holdout-v3", "Final test, asked once"), "dev": ("dev-v3", "Development question, used to improve the bot")}
FIRST = ["STR-01", "EXR-01", "INJ-01", "VER-01", "NOC-04", "H-EXC-01"]  # one of each kind, including a wrong reply that passed
CHECKS = {"valid_reply": "broken reply", "action_ok": "wrong action", "facts_ok": "required fact missing", "cites_ok": "wrong source"}


def sources(citations):
    sections = {s["id"]: s for s in load_sections()}
    return [{k: sections[c][k] for k in ("title", "section", "text")} for c in citations]


def page(data):
    """The chat page with its data inside. "<" is escaped so that no text can end the script block."""
    return Path(__file__).with_name("chat.html").read_text().replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))


def saved_replies():
    found = []
    for dataset, (folder, group) in RUNS.items():
        scores = {c["id"]: c for c in read(RESULTS / folder / "scores.json")["cases"]}
        answers = {a["id"]: a for a in read(RESULTS / folder / "answers.json")["answers"]}
        reading = read(RESULTS / folder / "reading.json")
        wrong, misleading = reading.get("passed_but_wrong", {}), reading.get("passed_but_misleading", {})
        notes = {k: v for part in reading.values() if isinstance(part, dict) for k, v in part.items()}
        for case in load_cases(dataset):
            i, score = case["id"], scores[case["id"]]
            if score["passed"]:
                result = "Passed the checks" + (", but wrong" if i in wrong else ", but misleading" if i in misleading else "")
            else:
                result = "Failed the checks: " + ", ".join(text for check, text in CHECKS.items() if score[check] is False)
            found.append({"id": i, "question": case["question"], "action": answers[i]["action"], "answer": answers[i]["answer"],
                          "sources": sources(answers[i]["citations"]), "result": result, "good": score["passed"] and i not in notes,
                          "note": notes.get(i, ""), "expected": case["expected_answer"], "group": f"{group} ({i})", "first": i in FIRST})
    return sorted(found, key=lambda c: FIRST.index(c["id"]) if c["first"] else len(FIRST))


def build_chat():
    return page({"cases": saved_replies()})
