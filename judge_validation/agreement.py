"""Compare the AI judge with the owner's labels: python -m judge_validation.agreement round1 [first|fresh]

Reports plain agreement and Cohen's kappa (agreement after allowing for lucky matches) for each rubric.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUBRICS = ["faithfulness", "correctness", "no_forbidden_claim"]
SETS = {
    "first": {"prompts": ("v1", "broken"), "labels": ("human_labels", "human_labels_first_pass")},
    "fresh": {"prompts": ("v2", "v3"), "labels": ("human_labels_fresh",)},
}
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
                for r in labels if r[rubric] in ("pass", "fail") and r["id"] not in skip and rubric in verdicts.get(r["id"], {})]
        pairs = [(h, j) for _, h, j in rows]
        agree, k = (sum(h == j for h, j in pairs) / len(pairs) if pairs else 0), kappa(pairs)
        report[rubric] = {
            "answers": len(pairs), "human_fails": sum(not h for h, _ in pairs), "agreement": round(agree, 4),
            "kappa": None if k is None else round(k, 4),
            "trusted": agree >= MIN_AGREEMENT and k is not None and k >= MIN_KAPPA,
            "judge_too_strict": [i for i, h, j in rows if h and not j], "judge_too_lenient": [i for i, h, j in rows if j and not h]}
    return report


def load_verdicts(round_name, name="first"):
    """Each case was labelled for one prompt only, so take that prompt's verdict."""
    verdicts = {}
    for prompt in SETS[name]["prompts"]:
        wanted = (HERE / f"{prompt}_cases.txt").read_text().split()
        found = json.loads((HERE / "rounds" / round_name / f"{prompt}.json").read_text())["verdicts"]
        verdicts |= {i: found[i] for i in wanted if i in found}
    return verdicts


def main():
    which = sys.argv[2] if len(sys.argv) > 2 else "first"
    verdicts, report = load_verdicts(sys.argv[1], which), {}
    for name in SETS[which]["labels"]:
        with (HERE / f"{name}.csv").open() as f:
            labels = list(csv.DictReader(f))
        report[name] = {"all": compare(labels, verdicts), "without_discussed": compare(labels, verdicts, DISCUSSED)}
    (HERE / "rounds" / sys.argv[1] / "agreement.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, parts in report.items():
        for part, rubrics in parts.items():
            for rubric, r in rubrics.items():
                print(f"{name:<24}{part:<19}{rubric:<20}agree {r['agreement']:.1%}  kappa {r['kappa']}  "
                      f"trusted {r['trusted']}  strict {r['judge_too_strict']}  lenient {r['judge_too_lenient']}")


if __name__ == "__main__":
    main()
