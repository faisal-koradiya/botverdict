"""Decide if a run is good enough to merge: python -m evals.gate results/gate
With --cases it prints the case ids to run instead.
"""
import json
import sys
from pathlib import Path

import yaml

from evals.data import load_cases
from evals.score import publish

RULES = yaml.safe_load(Path(__file__).with_name("thresholds.yaml").read_text())
WHY = {"valid_reply": "broken reply", "action_ok": "wrong action", "facts_ok": "required fact missing", "cites_ok": "wrong citation"}


def judge(scores):
    """Check every limit. A case that was not run is an error, never a pass."""
    by_id = {c["id"]: c for c in scores["cases"]}
    if missing := [i for i in RULES["cases"] if i not in by_id]:
        raise ValueError(f"cases not run: {missing}")
    results = []
    for limit in RULES["limits"]:
        ids = limit.get("cases", RULES["cases"])
        checked = [i for i in ids if by_id[i][limit["check"]] is not None]
        misses = [i for i in checked if not by_id[i][limit["check"]]]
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
    results = judge(scores)
    ok = all(r["ok"] for r in results)
    lines = [f"## Quality gate: {'passed' if ok else 'FAILED'}", "", "| Limit | Passed | Misses allowed | Result |", "|---|---|---|---|"]
    lines += [f"| {r['name']} | {r['total'] - len(r['misses'])}/{r['total']} | {r['allowed']} | {'ok' if r['ok'] else '**FAILED**'} |" for r in results]
    failed = [c for c in scores["cases"] if c["id"] in {i for r in results for i in r["misses"]}]
    for c in failed:
        case, answer = cases[c["id"]], answers[c["id"]]
        why = ", ".join(text for check, text in WHY.items() if c[check] is False) or "search missed the section"
        lines += ["", f"### {c['id']}: {why}", f"- Question: {case['question']}",
                  f"- Expected: {case['expected_action']}. {case['expected_answer']}", f"- Bot: {answer['action']}. {answer['answer']}"]
        print(f"::{'warning' if ok else 'error'} title=Quality gate::{c['id']}: {why}")
    publish("\n".join([*lines, ""]))
    sys.exit(not ok)


if __name__ == "__main__":
    main()
