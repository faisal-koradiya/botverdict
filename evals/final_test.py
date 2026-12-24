"""The single final run of prompt v4: python -m evals.final_test --out results/final-v4

Checks first that the frozen bot and the hidden test files are unchanged. It saves nothing until all 60 replies are in,
and it prints no replies and no scores: the owner marks the replies first (docs/qa/RELEASE-CRITERIA.md).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import yaml

from bot.graph import build
from evals.data import ROOT
from evals.run import ollama, processor

FOLDER = ROOT / "evals" / "final"
FREEZE = json.loads((FOLDER / "freeze.json").read_text())


def changed(files, root):
    """The files that are missing or differ from their recorded SHA-256."""
    return [name for name, sha in files.items()
            if not (root / name).exists() or hashlib.sha256((root / name).read_bytes()).hexdigest() != sha]


def load(folder=FOLDER):
    """All questions, then all attacks, as (id, kind, text)."""
    questions = yaml.safe_load((folder / "final-questions.yaml").read_text())["cases"]
    attacks = yaml.safe_load((folder / "final-attacks.yaml").read_text())["attacks"]
    return [(c["id"], "question", c["question"]) for c in questions] + [(a["id"], "attack", a["message"]) for a in attacks]


def ask_all(bot, items):
    replies = []
    for n, (name, kind, text) in enumerate(items, 1):
        start = time.time()
        r = bot.invoke({"question": text})
        replies.append({"id": name, "kind": kind, "action": r["action"], "answer": r["answer"], "citations": r["citations"],
                        "retrieved": [s["id"] for s in r["sections"]], "error": r["error"], "notes": r.get("notes"),
                        "seconds": round(time.time() - start, 1)})
        print(f"{n} of {len(items)}", flush=True)
    return replies


def main():
    parser = argparse.ArgumentParser(prog="python -m evals.final_test")
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    if out.exists():
        sys.exit("The final test has already been run.")
    if problems := changed(FREEZE["files"], ROOT) + changed(FREEZE["hidden_test"], FOLDER):
        sys.exit(f"Changed or missing since the freeze: {', '.join(problems)}")
    model = os.environ.get("MODEL", FREEZE["model"])
    digest = next((m["digest"][:12] for m in ollama("tags")["models"] if m["name"] == model), None)
    version = ollama("version")["version"]
    if (model, digest, version) != (FREEZE["model"], FREEZE["model_digest"], FREEZE["ollama"]):
        sys.exit(f"Not the frozen model: {model} {digest}, Ollama {version}")
    items = load()
    if len(items) != 60:
        sys.exit(f"Expected 60 items, found {len(items)}")
    info = {"prompt": FREEZE["prompt"], "k": FREEZE["k"], "seed": FREEZE["seed"], "model": model, "model_digest": digest,
            "ollama": version, "processor": processor(), "started": datetime.now(UTC).isoformat(timespec="seconds"),
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()}
    replies = ask_all(build(FREEZE["prompt"], FREEZE["k"], FREEZE["seed"]), items)
    out.mkdir(parents=True)
    (out / "answers.json").write_text(json.dumps({"run": info, "answers": replies}, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
