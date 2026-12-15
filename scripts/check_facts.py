"""Check that policies/facts.yaml matches the policy files. Needs PyYAML."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "policies"
TRAPS = {"deadline", "condition", "exception", "tiered", "versioned", "regional", "seller_split"}


def sections(text):
    parts = re.split(r"^## (.+)$", text, flags=re.MULTILINE)
    return {name.strip(): " ".join(body.split()) for name, body in zip(parts[1::2], parts[2::2])}


def check():
    data = yaml.safe_load((ROOT / "facts.yaml").read_text())
    errors, ids = [], [f["id"] for f in data["facts"] + data["retired"]]
    errors += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for f in data["facts"]:
        path = ROOT / f"{f['policy']}.md"
        body = sections(path.read_text()).get(f["section"]) if path.exists() else None
        if body is None:
            errors.append(f"{f['id']}: no section '{f['section']}' in {f['policy']}")
        elif f["quote"] not in body:
            errors.append(f"{f['id']}: quote not found in its section")
        if f.get("trap") and f["trap"] not in TRAPS:
            errors.append(f"{f['id']}: unknown trap '{f['trap']}'")
    for f in data["retired"]:
        if f["quote"] not in " ".join((ROOT / f"{f['policy']}.md").read_text().split()):
            errors.append(f"{f['id']}: quote not found")
        if f["replaced_by"] not in ids:
            errors.append(f"{f['id']}: replaced_by does not exist")
    errors += [f"trap type '{t}' is never used" for t in sorted(TRAPS - {f.get("trap") for f in data["facts"]})]
    current = {p.stem: p.read_text() for p in ROOT.glob("*.md")}
    for s in data["silent"]:
        for word in s["words"]:
            for name, text in current.items():
                if re.search(rf"\b{re.escape(word)}", text, re.IGNORECASE):
                    errors.append(f"silent topic '{s['topic']}': '{word}' appears in {name}")
    errors += [f"{n}: no facts listed" for n in sorted(set(current) - {f["policy"] for f in data["facts"]})]
    return errors, len(data["facts"]), len(current)


if __name__ == "__main__":
    errors, facts, policies = check()
    print("\n".join(errors) or f"OK: {facts} facts match {policies} policies")
    sys.exit(bool(errors))
