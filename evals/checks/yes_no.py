"""Compare the opening yes or no of a reply with the approved answer. No AI. Used by the gate and shown on its own line in run
reports. It is not part of the pass count, so that scores can still be compared with earlier runs.
"""
import re


def opening(text):
    """"yes", "no", or None if the text does not open with either word."""
    found = re.match(r"\W*(yes|no)\b", text, re.IGNORECASE)
    return found[1].lower() if found else None


def yes_no_ok(case, reply):
    """False if the two open with opposite words. None if either opens with neither, so the check says nothing."""
    expected, got = opening(case["expected_answer"]), opening(reply)
    return expected == got if expected and got else None
