"""Score saved answers with the checks that need no AI: python -m evals.score results/dev-v1"""
import json
import os
import sys
from pathlib import Path

from evals.checks.deterministic import check
from evals.checks.yes_no import yes_no_ok
from evals.data import load_cases
from evals.stats import rate

LABELS = {
    "passed": "All checks below passed", "valid_reply": "Valid reply", "action_ok": "Correct action",
    "facts_ok": "Required facts stated", "cites_ok": "Cites a section that holds a required fact",
    "retrieval_hit": "Search found at least one needed section", "retrieval_all": "Search found every needed section",
}


def row(label, r):
    if r["rate"] is None:
        return f"| {label} | no cases | |"
    low, high = r["ci95"]
    return f"| {label} | {r['passed']}/{r['total']} ({r['rate']:.0%}) | {low:.0%} to {high:.0%} |"


def publish(text):
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(text + "\n")


def score(saved):
    cases = {c["id"]: c for c in load_cases(saved["run"]["dataset"])}
    if [a["id"] for a in saved["answers"]] != saved["run"].get("cases", list(cases)):
        raise ValueError("the saved answers do not match the dataset")
    rows = [{"id": a["id"], "category": cases[a["id"]]["category"], **check(cases[a["id"]], a)} for a in saved["answers"]]
    ranks = [r["reciprocal_rank"] for r in rows if r["reciprocal_rank"] is not None]
    openings = {a["id"]: yes_no_ok(cases[a["id"]], a["answer"]) for a in saved["answers"]}
    yes_no = {"checked": sum(v is not None for v in openings.values()), "wrong": [i for i, v in openings.items() if v is False]}
    groups = {}
    for r in rows:
        groups.setdefault(r["category"], []).append(r["passed"])
    return {"summary": {name: rate([r[name] for r in rows]) for name in LABELS},
            "mrr": round(sum(ranks) / len(ranks), 4), "by_category": {g: rate(v) for g, v in groups.items()},
            "yes_no": yes_no, "cases": rows}


def main():
    folder = Path(sys.argv[1])
    saved = json.loads((folder / "answers.json").read_text())
    result = score(saved)
    (folder / "scores.json").write_text(json.dumps({"run": saved["run"], **result}, indent=2) + "\n")
    head = ["| Check | Passed | 95% range |", "|---|---|---|"]
    publish("\n".join([
        f"## {folder.name}: checks without AI", "", *head, *(row(LABELS[n], r) for n, r in result["summary"].items()), "",
        f"Mean reciprocal rank of the first needed section: {result['mrr']}", "",
        (f"Yes/no check, not part of the pass count: {result['yes_no']['checked']} replies checked. "
        f"Opens with the wrong yes or no: {', '.join(result['yes_no']['wrong']) or 'none'}"), "",
        "| Category, all checks | Passed | 95% range |", "|---|---|---|", *(row(g, r) for g, r in result["by_category"].items()), ""]))


if __name__ == "__main__":
    main()
