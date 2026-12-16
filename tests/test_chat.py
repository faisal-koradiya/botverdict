import json
import re

from evals.data import ROOT, load_cases
from report.chat import build_chat, page, saved_replies


def test_public_page_shows_every_saved_reply_unchanged():
    data = json.loads(re.search(r"<script id=data type=application/json>(.*?)</script>", build_chat(), re.DOTALL)[1])
    shown = {c["id"]: c for c in data["cases"]}
    assert shown.keys() == {c["id"] for name in ("dev", "holdout") for c in load_cases(name)}
    for folder in ("dev-v3", "holdout-v3"):
        for a in json.loads((ROOT / "results" / folder / "answers.json").read_text())["answers"]:
            assert (shown[a["id"]]["answer"], shown[a["id"]]["action"]) == (a["answer"], a["action"])


def test_wrong_passes_are_labelled():
    found = {c["id"]: c for c in saved_replies()}
    assert found["H-EXC-01"]["result"] == "Passed the checks, but wrong" and not found["H-EXC-01"]["good"]
    assert all(c["good"] == (c["result"] == "Passed the checks") for c in found.values())
    assert all(c["result"] != "Failed the checks: " for c in found.values())


def test_text_cannot_close_the_script_block():
    assert "</script><b>" not in page({"cases": ["</script><b>"]})
