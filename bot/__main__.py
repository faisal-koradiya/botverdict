"""Ask the bot one question: python -m bot "Can I return a sale item?" """
import argparse
import json
import sys
import urllib.error

from bot.graph import DEFAULT_PROMPT, build

parser = argparse.ArgumentParser(prog="python -m bot")
parser.add_argument("question")
parser.add_argument("--prompt", default=DEFAULT_PROMPT)
parser.add_argument("--json", action="store_true", help="print the full result as JSON")
args = parser.parse_args()

try:
    result = build(prompt=args.prompt).invoke({"question": args.question})
except urllib.error.URLError as problem:
    sys.exit(f"Cannot reach Ollama ({problem.reason}). Start it with: ollama serve")

if args.json:
    result["sections"] = [s["id"] for s in result["sections"]]
    print(json.dumps(result, indent=2))
else:
    print(f"[{result['action']}] {result['answer']}")
    print("Sources: " + ("; ".join(result["citations"]) or "none"))
