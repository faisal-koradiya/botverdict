"""Choose 20 new answers for the final check of the judge: python -m judge_validation.pick_fresh

Ten that the fixed rules pass on action and facts, and ten that they fail, so that there are enough bad answers.
Random with a fixed seed, 20 different questions, from prompts v2 and v3. The AI judge has not seen any of them.
"""
import json
import random
from pathlib import Path

from evals.data import ROOT

HERE = Path(__file__).resolve().parent
good, bad = [], []
for prompt in ("v2", "v3"):
    for case in json.loads((ROOT / "results" / f"dev-{prompt}" / "scores.json").read_text())["cases"]:
        if case["id"] != "SEL-02":  # discussed with the owner during the first labelling
            (good if case["action_ok"] and case["facts_ok"] is not False else bad).append((prompt, case["id"]))
rng, picked = random.Random(2027), {}
for pool in (bad, good):
    rng.shuffle(pool)
    target = len(picked) + 10
    for prompt, case_id in pool:
        if len(picked) < target and case_id not in picked:
            picked[case_id] = prompt
for prompt in ("v2", "v3"):
    (HERE / f"{prompt}_cases.txt").write_text("\n".join(i for i, p in picked.items() if p == prompt) + "\n")
print(len(picked), "picked")
