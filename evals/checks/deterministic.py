"""Checks that need no AI: action, required facts, citations and retrieval."""
import re
from pathlib import Path

import yaml

from evals.data import section_of

PATTERNS = yaml.safe_load(Path(__file__).with_name("patterns.yaml").read_text())
WORDS = {w: str(n) for n, w in enumerate(
    ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"], 1)}


def normalise(text):
    text = text.lower().replace("’", "'").replace("–", "-").replace("—", "-").replace("**", "")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    text = re.sub(r"(₹|\brs\.?|\binr)\s*(?=\d)", "rs ", text)
    text = re.sub(rf"\b({'|'.join(WORDS)})\b", lambda m: WORDS[m[1]], text)
    return " ".join(text.split())


def states(fact_id, text):
    text = normalise(text)
    return all(re.search(p, text, re.IGNORECASE) for p in PATTERNS[fact_id])


def check(case, answer):
    """Compare one bot answer with its test case. None means the check does not apply."""
    facts = case["required_facts"]
    needed = {section_of(f) for f in facts}
    found = answer["retrieved"]
    missing = [f for f in facts if not states(f, answer["answer"])]
    ranks = [n for n, section in enumerate(found, 1) if section in needed]
    action_ok = answer["action"] in [case["expected_action"], *case.get("also_accept", [])]
    facts_ok = not missing if facts else None
    cites_ok = bool(needed & set(answer["citations"])) if facts else None
    return {
        "valid_reply": answer["error"] is None,
        "action_ok": action_ok,
        "facts_ok": facts_ok,
        "missing_facts": missing,
        "cites_ok": cites_ok,
        "passed": answer["error"] is None and action_ok and facts_ok is not False and cites_ok is not False,
        "retrieval_hit": bool(ranks) if facts else None,
        "retrieval_all": needed <= set(found) if facts else None,
        "reciprocal_rank": 1 / ranks[0] if ranks else (0.0 if facts else None),
    }
