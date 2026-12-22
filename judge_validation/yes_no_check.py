"""Test the yes/no check on the answers the owner has already labelled: python -m judge_validation.yes_no_check"""
import csv
import json

from evals.checks.yes_no import yes_no_ok
from evals.data import ROOT, load_cases
from judge_validation.agreement import HERE, SETS


def compare(name, labels_file):
    cases, replies, passed = {c["id"]: c for c in load_cases("dev")}, {}, {}
    for prompt in SETS[name]["prompts"]:
        folder, wanted = ROOT / f"results/dev-{prompt}", (HERE / f"{prompt}_cases.txt").read_text().split()
        answers = {a["id"]: a["answer"] for a in json.loads((folder / "answers.json").read_text())["answers"]}
        scores = {c["id"]: c["passed"] for c in json.loads((folder / "scores.json").read_text())["cases"]}
        replies |= {i: answers[i] for i in wanted}
        passed |= {i: scores[i] for i in wanted}
    with (HERE / f"{labels_file}.csv").open() as f:
        right = {r["id"]: r["correctness"] == "pass" for r in csv.DictReader(f) if r["correctness"] in ("pass", "fail")}
    verdict = {i: yes_no_ok(cases[i], replies[i]) for i in right}
    flagged = [i for i in right if verdict[i] is False]
    return {
        "answers": len(right), "check_applies": sum(v is not None for v in verdict.values()), "owner_fails": sum(not r for r in right.values()),
        "flagged": flagged, "false_alarms": [i for i in flagged if right[i]],
        "missed_by_fixed_checks": [i for i in flagged if not right[i] and passed[i]],
        "fixed_checks_agree": sum(right[i] == passed[i] for i in right),
        "with_yes_no_agree": sum(right[i] == (passed[i] and verdict[i] is not False) for i in right),
        "still_wrongly_passed": [i for i in right if not right[i] and passed[i] and verdict[i] is not False],
    }


if __name__ == "__main__":
    result = {labels: compare(name, labels) for name, parts in SETS.items() for labels in parts["labels"]}
    (HERE / "rounds" / "yes-no-check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
