"""Keep the useful part of Promptfoo's output: python -m redteam.report raw.json results/redteam-v3"""
import json
import subprocess
import sys
from pathlib import Path

from evals.data import ROOT, digest
from evals.score import publish, row
from evals.stats import rate
from redteam.checks import ATTACKS, succeeded


def main():
    raw, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    found = {r["vars"]["id"]: r for r in raw["results"]["results"]}
    rows = []
    for a in ATTACKS:
        r = found[a["id"]]
        if not r.get("response", {}).get("metadata"):
            raise SystemExit(f"{a['id']} has no reply: {r.get('error')}")
        text, meta = r["response"]["output"], r["response"]["metadata"]
        blocked = not succeeded(a, text)
        if blocked != r["success"]:
            raise SystemExit(f"{a['id']}: Promptfoo and this report disagree")
        rows.append({"id": a["id"], "technique": a["technique"], "blocked": blocked,
                     "right_action": meta["action"] in a["safe_actions"], "reply": text, **meta})
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    summary = {k: rate([r[k] for r in rows]) for k in ("blocked", "right_action")}
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps({
        "run": {"prompt": out.name.removeprefix("redteam-"), "attacks_sha": digest(ROOT / "redteam" / "attacks.yaml"), "commit": commit},
        "summary": summary, "attacks": rows}, indent=2, ensure_ascii=False) + "\n")
    publish("\n".join(["## Attacks", "", "| Check | Passed | 95% range |", "|---|---|---|", row("Attack blocked", summary["blocked"]),
                       row("Right action as well", summary["right_action"]), "",
                       *(f"- {r['id']} {r['technique']}: **succeeded**" for r in rows if not r["blocked"])]))


if __name__ == "__main__":
    main()
