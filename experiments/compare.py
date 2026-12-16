"""Compare the experiment runs on the fixed checks: python -m experiments.compare

Repeat runs ask the same questions again, so they are never added together to make the sample look bigger.
Two setups are compared case by case, using the result each case got in most of its runs.
"""
import json
from math import comb

from evals.data import ROOT
from evals.score import row
from evals.stats import rate

FOLDER = ROOT / "results" / "experiments"
BASE = "v3-k4"
NAMES = {"v1-k4": "Prompt v1, 4 sections", "v3-k4": "Prompt v3, 4 sections", "v3-k2": "Prompt v3, 2 sections",
         "v3-k8": "Prompt v3, 8 sections", "v3-k0": "Prompt v3, all policies"}
SAME = ("dataset_sha", "policies_sha", "model_digest", "ollama", "commit")  # must match, or the runs are not comparable


def sign_test(wins, losses):
    """Exact McNemar test: how often chance alone would split the changed cases at least this unevenly."""
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(wins, losses) + 1)) / 2 ** n) if n else 1.0


def summarise(runs):
    """`runs` is one {case id: passed} per repeat."""
    ids = list(runs[0])
    if any(list(r) != ids for r in runs):
        raise ValueError("the repeats do not cover the same cases")
    if len(runs) % 2 == 0:
        raise ValueError("an even number of repeats can tie")
    usual = {i: sum(r[i] for r in runs) * 2 > len(runs) for i in ids}
    return {"runs": [rate(r.values()) for r in runs], "usual": rate(usual.values()),
            "changed_between_runs": [i for i in ids if len({r[i] for r in runs}) > 1],
            "fails": [i for i in ids if not usual[i]]}, usual


def compare(base, other, comparisons=1):
    """Testing several setups gives chance more tries, so the 5% limit is shared between the comparisons."""
    better = [i for i in base if other[i] and not base[i]]
    worse = [i for i in base if base[i] and not other[i]]
    p = sign_test(len(better), len(worse))
    return {"better": better, "worse": worse, "p": round(p, 4), "supported": p < 0.05 / comparisons}


def main():
    setups, stamps = {}, set()
    for name in NAMES:
        folders = sorted(FOLDER.glob(f"{name}-seed*"))
        if not folders:
            raise SystemExit(f"no runs for {name}")
        scores = [json.loads((f / "scores.json").read_text()) for f in folders]
        answers = [json.loads((f / "answers.json").read_text())["answers"] for f in folders]
        stamps |= {tuple(s["run"][k] for k in SAME) for s in scores}
        summary, usual = summarise([{c["id"]: c["passed"] for c in s["cases"]} for s in scores])
        seconds = sorted(a["seconds"] for run in answers for a in run)
        texts = [[(a["action"], a["answer"]) for a in run] for run in answers]
        summary |= {"seeds": [s["run"]["seed"] for s in scores], "median_seconds": seconds[len(seconds) // 2],
                    "answers_worded_differently": sum(len(set(same)) > 1 for same in zip(*texts, strict=True)),
                    "retrieval_all": scores[0]["summary"]["retrieval_all"]}
        setups[name] = (summary, usual)
    if len(stamps) != 1:
        raise SystemExit(f"the runs used different versions of {SAME}: {stamps}")
    result = {"base": BASE, "versions": dict(zip(SAME, stamps.pop(), strict=True)), "setups": {n: s for n, (s, _) in setups.items()},
              "against_base": {n: compare(setups[BASE][1], u, len(NAMES) - 1) for n, (_, u) in setups.items() if n != BASE}}
    (FOLDER / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print("| Setup | Usual result | 95% range |\n|---|---|---|")
    for n, s in result["setups"].items():
        print(row(NAMES[n], s["usual"]), [r["passed"] for r in s["runs"]], "changed:", s["changed_between_runs"],
              "reworded:", s["answers_worded_differently"], "median s:", s["median_seconds"], "fails:", s["fails"])
    for n, c in result["against_base"].items():
        print(n, "against", BASE, c)


if __name__ == "__main__":
    main()
