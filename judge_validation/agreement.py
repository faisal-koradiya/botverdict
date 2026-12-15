"""Compare the AI judge with the owner's labels: python -m judge_validation.agreement judge_validation/human_labels.csv

Reports plain agreement and Cohen's kappa (agreement after allowing for lucky matches) for each rubric.
"""
import csv
import json
import sys
from pathlib import Path

from evals.data import ROOT

HERE = Path(__file__).resolve().parent
RUBRICS = ["faithfulness", "correctness", "no_forbidden_claim"]
MIN_AGREEMENT, MIN_KAPPA = 0.85, 0.70
DISCUSSED = {"SEL-02"}  # the owner asked about this case's policy while labelling


def kappa(pairs):
    """None when one side gave a single verdict to everything: kappa then says nothing."""
    n = len(pairs)
    if not n or any(len({p[side] for p in pairs}) < 2 for side in (0, 1)):
        return None
    same = sum(a == b for a, b in pairs) / n
    human, judge = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    chance = human * judge + (1 - human) * (1 - judge)
    return (same - chance) / (1 - chance)


def compare(labels, verdicts, skip=()):
    report = {}
    for rubric in RUBRICS:
        rows = [(r["id"], r[rubric] == "pass", verdicts[r["id"]][rubric]["pass"])
                for r in labels if r[rubric] and r["id"] not in skip and rubric in verdicts.get(r["id"], {})]
        pairs = [(h, j) for _, h, j in rows]
        agree, k = (sum(h == j for h, j in pairs) / len(pairs) if pairs else 0), kappa(pairs)
        report[rubric] = {
            "answers": len(pairs), "human_fails": sum(not h for h, _ in pairs), "agreement": round(agree, 4),
            "kappa": None if k is None else round(k, 4),
            "trusted": agree >= MIN_AGREEMENT and k is not None and k >= MIN_KAPPA,
            "judge_too_strict": [i for i, h, j in rows if h and not j], "judge_too_lenient": [i for i, h, j in rows if j and not h]}
    return report


def load_verdicts():
    """Each case was labelled for one prompt only, so take that prompt's verdict."""
    verdicts = {}
    for prompt in ("v1", "broken"):
        wanted = (HERE / f"{prompt}_cases.txt").read_text().split()
        found = json.loads((ROOT / "results" / f"dev-{prompt}" / "judge.json").read_text())["verdicts"]
        verdicts |= {i: found[i] for i in wanted if i in found}
    return verdicts


def main():
    with open(sys.argv[1]) as f:
        labels = list(csv.DictReader(f))
    verdicts = load_verdicts()
    print(json.dumps({"all": compare(labels, verdicts), "without_discussed": compare(labels, verdicts, DISCUSSED)}, indent=2))


if __name__ == "__main__":
    main()
