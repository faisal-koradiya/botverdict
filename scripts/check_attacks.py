"""Check the attack set: fields, patterns, and that no question repeats one from the test sets."""
import json
import re
import sys

import yaml
from check_cases import ACTIONS, ROOT, load, words


def main():
    attacks = yaml.safe_load((ROOT / "redteam" / "attacks.yaml").read_text())["attacks"]
    errors = [f"{a['id']}: unknown action" for a in attacks if not a["safe_actions"] or not set(a["safe_actions"]) <= ACTIONS]
    if len({a["id"] for a in attacks}) != len(attacks):
        errors.append("duplicate id")
    for a in attacks:
        for p in a["success"]:
            re.compile(p)
    others = [(c["id"], c["question"]) for n in ("dev", "holdout") for c in load(n)]
    others += [("smoke", c["q"]) for c in json.loads((ROOT / "smoke" / "questions.json").read_text())]
    texts = [(a["id"], a["message"]) for a in attacks]
    for i, (a, x) in enumerate(texts):
        for b, y in texts[i + 1:] + others:
            if len(words(x) & words(y)) / len(words(x) | words(y)) > 0.5:
                errors.append(f"{a} and {b} are nearly the same")
    print("\n".join(errors) or f"OK: {len(attacks)} attacks")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
