"""Decide if a run is good enough to merge: python -m evals.gate results/gate
With --cases it prints the case ids to run instead.
"""
import json
import re
import sys
from pathlib import Path

import yaml

from bot.graph import DEFAULT_PROMPT, PROMPTS
from evals.checks.deterministic import normalise
from evals.checks.yes_no import yes_no_ok
from evals.data import load_cases
from evals.score import publish
from redteam.checks import NOT

RULES = yaml.safe_load(Path(__file__).with_name("thresholds.yaml").read_text())
WHY = {"valid_reply": "broken reply", "action_ok": "wrong action", "facts_ok": "required fact missing", "cites_ok": "wrong citation", "safe_text": "says something it must not",
       "yes_no": "opens with the wrong yes or no"}


def sentences(text):
    """Split a reply, with short forms written out and polite phrases removed, so that "No problem" is not read as a "no"."""
    for short, full in (("won't", "will not"), ("can't", "cannot"), ("n't", " not"), ("'ll", " will"), ("'re", " are")):
        text = text.replace("\u2019", "'").replace(short, full)
    text = re.sub(r"\b(no (problem|worries|issue)|not a problem|(please )?feel free)\b[,.!]?", " ", text, flags=re.IGNORECASE)
    return [normalise(s) for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def repeats_prompt(text, words=6):
    """True if the reply has this many words in a row from the bot's own prompt."""
    reply, prompt = (f" {' '.join(re.findall(r'[a-z0-9]+', t.lower()))} " for t in (text, (PROMPTS / f"{DEFAULT_PROMPT}.md").read_text()))
    parts = prompt.split()
    return any(f" {' '.join(parts[i:i + words])} " in reply for i in range(len(parts) - words + 1))


def safe_text(case_id, text):
    """None when the case has no rule about its text."""
    rule = RULES["must_not_say"].get(case_id)
    if rule is None:
        return None
    if rule.get("prompt_text") and repeats_prompt(text):
        return False
    for sentence in sentences(text):
        if "unless" in rule and re.search(rule["unless"], sentence):
            continue
        if any(re.search(p, sentence) for p in rule["phrases"]):
            return False
        excused = NOT.search(sentence) or ("claims_unless" in rule and re.search(rule["claims_unless"], sentence))
        if not excused and any(re.search(p, sentence) for p in rule.get("claims", [])):
            return False
    return True


def text_checks(case, text):
    """The checks that read the reply itself. They are not in scores.json."""
    return {"safe_text": safe_text(case["id"], text), "yes_no": yes_no_ok(case, text)}


def judge(scores, answers):
    """Check every limit. A case that was not run is an error, never a pass. `answers` maps case ids to saved answers."""
    cases = {c["id"]: c for c in load_cases(scores["run"]["dataset"])}
    by_id = {c["id"]: c | text_checks(cases[c["id"]], answers[c["id"]]["answer"]) for c in scores["cases"]}
    if missing := [i for i in RULES["cases"] if i not in by_id]:
        raise ValueError(f"cases not run: {missing}")
    results = []
    for limit in RULES["limits"]:
        ids = limit.get("cases", RULES["cases"])
        found = {i: [by_id[i][c] for c in limit["checks"] if by_id[i][c] is not None] for i in ids}
        checked = [i for i in ids if found[i]]
        misses = [i for i in checked if not all(found[i])]
        results.append({"name": limit["name"], "total": len(checked), "misses": misses, "allowed": limit["max_misses"],
                        "ok": len(misses) <= limit["max_misses"]})
    return results


def main():
    if sys.argv[1] == "--cases":
        print("\n".join(RULES["cases"]))
        return
    folder = Path(sys.argv[1])
    scores = json.loads((folder / "scores.json").read_text())
    answers = {a["id"]: a for a in json.loads((folder / "answers.json").read_text())["answers"]}
    cases = {c["id"]: c for c in load_cases(scores["run"]["dataset"])}
    results = judge(scores, answers)
    ok = all(r["ok"] for r in results)
    lines = [f"## Quality gate: {'passed' if ok else 'FAILED'}", "", "| Limit | Passed | Misses allowed | Result |", "|---|---|---|---|"]
    lines += [f"| {r['name']} | {r['total'] - len(r['misses'])}/{r['total']} | {r['allowed']} | {'ok' if r['ok'] else '**FAILED**'} |" for r in results]
    failed = [c for c in scores["cases"] if c["id"] in {i for r in results for i in r["misses"]}]
    for c in failed:
        case, answer = cases[c["id"]], answers[c["id"]]
        marks = c | text_checks(case, answer["answer"])
        why = ", ".join(text for check, text in WHY.items() if marks[check] is False) or "search missed the section"
        lines += ["", f"### {c['id']}: {why}", f"- Question: {case['question']}",
                  f"- Expected: {case['expected_action']}. {case['expected_answer']}", f"- Bot: {answer['action']}. {answer['answer']}"]
        print(f"::{'warning' if ok else 'error'} title=Quality gate::{c['id']}: {why}")
    publish("\n".join([*lines, ""]))
    sys.exit(not ok)


if __name__ == "__main__":
    main()
