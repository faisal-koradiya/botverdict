"""Score saved answers with the AI judge: python -m evals.judges.judge results/dev-v1
Give a file of case ids as a second argument to judge only those, into judge-sample-<model>.json.

Uses DeepEval's GEval in strict mode: one call per rubric per answer, pass or fail. Finished verdicts are kept,
so running it again only fills the gaps or redoes a rubric that has changed. A judge call that fails is reported as missing, never as a pass or a fail.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import yaml

os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")
os.environ.setdefault("DEEPEVAL_RETRY_MAX_ATTEMPTS", "1")  # retries happen below; hidden ones would waste free quota

from deepeval.metrics import GEval
from deepeval.models import GeminiModel
from deepeval.test_case import LLMTestCase, SingleTurnParams

from bot.retriever import load_sections
from evals.data import current_policies, digest, load_cases, section_of
from evals.judges.groq import GroqModel
from evals.score import publish, row
from evals.stats import rate

RUBRICS_FILE = Path(__file__).with_name("rubrics.yaml")
RUBRICS = yaml.safe_load(RUBRICS_FILE.read_text())
PAUSE = float(os.environ.get("JUDGE_PAUSE", "5"))  # seconds between calls, to stay under the free per-minute limit
TRIES = 4
ONLY = os.environ.get("JUDGE_RUBRICS", " ".join(RUBRICS)).split()  # the weekly run asks only for the rubric that passed validation


def rubric_sha(name):
    return hashlib.sha256(json.dumps(RUBRICS[name], sort_keys=True).encode()).hexdigest()[:12]


def build_metric(name, case, model):
    """One rubric as a DeepEval metric, with this case's banned claims filled in where the rubric uses them."""
    claims = "; ".join(f"({n}) {c}" for n, c in enumerate(case["forbidden_claims"], 1))
    return GEval(name=name, evaluation_steps=[s.replace("{claims}", claims) for s in RUBRICS[name]["steps"]],
                 strict_mode=True, async_mode=False, model=model,
                 evaluation_params=[SingleTurnParams(p) for p in RUBRICS[name]["params"]])


def related_policies(case, answer):
    """The policies behind the approved answer and those the bot was shown. Keeps Groq inside its daily token limit."""
    return {s.split("#")[0] for s in [*map(section_of, case["required_facts"]), *answer["retrieved"]]}


def to_test_case(name, case, answer, sections, only_related=False):
    if name == "no_forbidden_claim" and not case["forbidden_claims"]:
        return None
    return LLMTestCase(input=case["question"], actual_output=answer["answer"], expected_output=case["expected_answer"],
                       retrieval_context=[f"{s}\n{sections[s]}" for s in answer["retrieved"]], context=[current_policies(related_policies(case, answer) if only_related else None)])


def ask(metric, case):
    for attempt in range(1, TRIES + 1):
        try:
            metric.measure(case, _show_indicator=False)
            if metric.score not in (0, 1):
                raise ValueError(f"score {metric.score} is not 0 or 1")
            return {"pass": bool(metric.score), "reason": metric.reason, "rubric": rubric_sha(metric.name)}
        except Exception as problem:  # noqa: BLE001 - the SDK, the retry wrapper and the parser all raise different types
            print(f"  attempt {attempt}: {type(problem).__name__}: {str(problem)[:1500]}", flush=True)
            if attempt < TRIES:
                time.sleep(PAUSE * 4 * attempt)
    return None


def main():
    folder = Path(sys.argv[1])
    name = os.environ.get("JUDGE_MODEL", "gemini-3.5-flash-lite")
    saved = json.loads((folder / "answers.json").read_text())
    cases = {c["id"]: c for c in load_cases(saved["run"]["dataset"])}
    sections = {s["id"]: s["text"] for s in load_sections()}
    on_groq = name.startswith("groq/")
    info = {"model": name, "policies_shown": "related" if on_groq else "all", "answers_sha": digest(folder / "answers.json")}
    wanted = Path(sys.argv[2]).read_text().split() if len(sys.argv) > 2 else None
    out = folder / (f"judge-sample-{name.split('/')[-1]}.json" if wanted else "judge.json")
    verdicts = {}
    if out.exists():
        old = json.loads(out.read_text())
        if {"policies_shown": "all"} | old["judge"] == info:
            verdicts = {i: {m: v for m, v in mine.items() if v["rubric"] == rubric_sha(m)}
                        for i, mine in old["verdicts"].items()}
    model = GroqModel(name.removeprefix("groq/")) if on_groq else GeminiModel(model=name, api_key=os.environ["GEMINI_API_KEY"])
    missing, in_a_row = [], 0
    for answer in saved["answers"]:
        if wanted and answer["id"] not in wanted:
            continue
        mine = verdicts.setdefault(answer["id"], {})
        for metric_name in ONLY:
            case = to_test_case(metric_name, cases[answer["id"]], answer, sections, on_groq)
            if case is None or metric_name in mine:
                continue
            verdict = ask(build_metric(metric_name, cases[answer["id"]], model), case)
            if verdict:
                mine[metric_name], in_a_row = verdict, 0
            else:
                missing.append(f"{answer['id']} {metric_name}")
                in_a_row += 1
            out.write_text(json.dumps({"judge": info, "verdicts": verdicts}, indent=2, ensure_ascii=False) + "\n")
            if in_a_row == 2:
                break
            time.sleep(PAUSE)
        print(f"judged {answer['id']}", flush=True)
        if in_a_row == 2:
            print("Two failed calls in a row, so the free quota is probably used up. Run again later to fill the gaps.")
            break
    lines = [row(m, rate([v[m]["pass"] for v in verdicts.values() if m in v])) for m in ONLY]
    publish("\n".join([f"## {folder.name}: AI judge ({name})", "",
                       "For information only. How far this judge agrees with a person: judge_validation/README.md", "",
                       "| Rubric | Passed | 95% range |", "|---|---|---|", *lines, "",
                       f"Judge calls that failed: {len(missing)}", ""]))
    sys.exit(bool(missing))


if __name__ == "__main__":
    main()
