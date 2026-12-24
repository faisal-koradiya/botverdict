"""Ask the bot every case in a dataset and save its answers: python -m evals.run dev --out results/dev-v1"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from bot.graph import DEFAULT_PROMPT, PROMPTS, build
from evals.data import ROOT, digest, load_cases


def ollama(path):
    url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
    with urllib.request.urlopen(f"{url}/api/{path}", timeout=30) as response:
        return json.load(response)


def processor():
    """Recorded because answers can differ between machine types even at temperature 0."""
    info = Path("/proc/cpuinfo")
    names = [line.split(":", 1)[1].strip() for line in info.read_text().splitlines() if line.startswith("model name")] if info.exists() else []
    return names[0] if names else "unknown"


def main():
    parser = argparse.ArgumentParser(prog="python -m evals.run")
    parser.add_argument("dataset", choices=["dev", "dev-extra", "holdout"])
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--k", type=int, default=4, help="sections to retrieve; 0 gives the bot every current policy")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cases", help="file with the case ids to run, one per line (default: all)")
    parser.add_argument("--final", action="store_true", help="needed for holdout: it is for the final score only")
    args = parser.parse_args()
    if args.dataset == "holdout" and not args.final:
        sys.exit("holdout is for the final score only. Add --final if this is that run.")

    model = os.environ.get("MODEL", "qwen3.5:4b")
    try:
        ollama("version")
    except OSError as problem:
        sys.exit(f"Cannot reach Ollama ({problem}). Start it with: ollama serve")
    info = {
        "dataset": args.dataset, "prompt": args.prompt, "k": args.k, "seed": args.seed, "model": model,
        "model_digest": next(m["digest"][:12] for m in ollama("tags")["models"] if m["name"] == model),
        "ollama": ollama("version")["version"], "processor": processor(),
        "prompt_sha": digest(PROMPTS / f"{args.prompt}.md"),
        "policies_sha": digest(*(ROOT / "policies").glob("*.md")),
        "dataset_sha": digest(ROOT / "evals" / "golden" / f"{args.dataset}.yaml"),
        "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                                 check=True).stdout.strip(),
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    bot, answers = build(args.prompt, args.k, args.seed), []
    wanted = Path(args.cases).read_text().split() if args.cases else None
    for case in load_cases(args.dataset):
        if wanted is not None and case["id"] not in wanted:
            continue
        start = time.time()
        r = bot.invoke({"question": case["question"]})
        answers.append({"id": case["id"], "action": r["action"], "answer": r["answer"], "citations": r["citations"],
                        "retrieved": [s["id"] for s in r["sections"]], "error": r["error"],
                        "seconds": round(time.time() - start, 1), **({"notes": r["notes"]} if "notes" in r else {})})
        print(f"{answers[-1]['seconds']:>6}s  {case['id']}  {r['action']}", flush=True)
    if wanted is not None:
        info["cases"] = [a["id"] for a in answers]
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "answers.json").write_text(json.dumps({"run": info, "answers": answers}, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
