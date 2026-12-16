"""Compare the fixed checks with the owner's correctness labels, as was done for the AI judges:
python -m judge_validation.fixed_checks
"""
import csv
import json

from evals.data import ROOT
from judge_validation.agreement import HERE, MIN_AGREEMENT, MIN_KAPPA, SETS, kappa


def compare():
    passed = {}
    for prompt in SETS["fresh"]["prompts"]:
        scores = {c["id"]: c["passed"] for c in json.loads((ROOT / f"results/dev-{prompt}/scores.json").read_text())["cases"]}
        passed |= {i: scores[i] for i in (HERE / f"{prompt}_cases.txt").read_text().split()}
    with (HERE / "human_labels_fresh.csv").open() as f:
        rows = [(r["id"], r["correctness"] == "pass", passed[r["id"]]) for r in csv.DictReader(f)]
    pairs = [(h, c) for _, h, c in rows]
    agreement, k = sum(h == c for h, c in pairs) / len(pairs), kappa(pairs)
    return {"answers": len(pairs), "agreement": round(agreement, 4), "kappa": round(k, 4),
            "reaches_judge_target": agreement >= MIN_AGREEMENT and k >= MIN_KAPPA,
            "too_strict": [i for i, h, c in rows if h and not c], "too_lenient": [i for i, h, c in rows if c and not h]}


if __name__ == "__main__":
    result = compare()
    (HERE / "rounds" / "fresh-fixed-checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
