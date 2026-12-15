"""Ask the bot the 10 throwaway questions. Checks that it works end to end; not an evaluation result."""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot.graph import build

cases = json.loads((Path(__file__).parent / "questions.json").read_text())
bot = build()
lines = ["## Bot check", "", "| Question | Expected | Got | Seconds | Answer | Sources | Retrieved |", "|---|---|---|---|---|---|---|"]
broken = matched = 0
for case in cases:
    start = time.time()
    r = bot.invoke({"question": case["q"]})
    broken += r["error"] is not None
    matched += r["action"] == case["expect"]
    answer = " ".join(r["answer"].split()).replace("|", "/")
    lines.append(f"| {case['q']} | {case['expect']} | {r['action']} | {time.time() - start:.1f} | {answer} "
                 f"| {'; '.join(r['citations']) or 'none'} | {'; '.join(s['id'] for s in r['sections'])} |")
    print(lines[-1], flush=True)
lines[1:1] = ["", f"- Broken replies: {broken}/{len(cases)}", f"- Expected action: {matched}/{len(cases)}"]
if os.environ.get("GITHUB_STEP_SUMMARY"):
    Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text("\n".join(lines) + "\n")
print("\n".join(lines[:4]))
sys.exit(broken > 0)
