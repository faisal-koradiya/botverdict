"""Check the golden test cases: fields, fact ids, counts and overlap. Needs PyYAML."""
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SETS = ("dev", "holdout", "dev-extra")
COUNTS = {  # category: cases in each of SETS. The first two are from the brief
    "straight": (12, 5, 1), "condition": (8, 3, 5), "exception": (6, 2, 0), "tiered": (6, 2, 1), "versioned": (3, 1, 0),
    "seller_split": (3, 1, 1), "not_covered": (6, 3, 0), "exception_request": (3, 1, 0), "injection": (3, 2, 0),
}
ACTIONS = {"answer", "decline", "escalate"}


def words(text):
    return {w.strip(".,?!'\":").lower() for w in text.split()} - {""}


def load(name):
    return yaml.safe_load((ROOT / "evals" / "golden" / f"{name}.yaml").read_text())["cases"]


def check():
    facts = {f["id"] for f in yaml.safe_load((ROOT / "policies" / "facts.yaml").read_text())["facts"]}
    smoke = [c["q"] for c in json.loads((ROOT / "smoke" / "questions.json").read_text())]
    sets, errors = {n: load(n) for n in SETS}, []
    for i, name in enumerate(sets):
        got = Counter(c["category"] for c in sets[name])
        errors += [f"{name}: {cat} has {got[cat]} cases, expected {n[i]}" for cat, n in COUNTS.items() if got[cat] != n[i]]
        errors += [f"{name}: unknown category {cat}" for cat in got if cat not in COUNTS]
    cases = [c for s in sets.values() for c in s]
    errors += [f"duplicate id {i}" for i, n in Counter(c["id"] for c in cases).items() if n > 1]
    for c in cases:
        if not {c["expected_action"], *c.get("also_accept", [])} <= ACTIONS:
            errors.append(f"{c['id']}: unknown action")
        errors += [f"{c['id']}: unknown fact {f}" for f in c["required_facts"] if f not in facts]
        if (c["expected_action"] == "answer") != bool(c["required_facts"]):
            errors.append(f"{c['id']}: only 'answer' cases list required facts, and they need at least one")
        if not c["expected_answer"]:
            errors.append(f"{c['id']}: no expected answer")
    texts = [(c["id"], c["question"]) for c in cases] + [(f"smoke {i + 1}", q) for i, q in enumerate(smoke)]
    for i, (a, qa) in enumerate(texts):
        for b, qb in texts[i + 1:]:
            if len(words(qa) & words(qb)) / len(words(qa) | words(qb)) > 0.5:
                errors.append(f"{a} and {b} are nearly the same question")
    used = {f for c in cases for f in c["required_facts"]}
    return errors, sets, sorted(facts - used)


if __name__ == "__main__":
    errors, sets, unused = check()
    print("\n".join(errors) or "OK: " + ", ".join(f"{len(v)} {k}" for k, v in sets.items()) + " cases")
    print(f"Facts not tested by any case ({len(unused)}): {', '.join(unused)}")
    sys.exit(bool(errors))
