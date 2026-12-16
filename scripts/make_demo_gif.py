"""Draw docs/images/demo.gif from the committed results. Needs Google Chrome:
uv run --with pillow python -m scripts.make_demo_gif
"""
import json
import re
import subprocess
import tempfile
from html import escape
from pathlib import Path

from PIL import Image

from evals.data import ROOT, load_cases
from evals.gate import judge

SIZE = (960, 540)
STYLE = """*{box-sizing:border-box;margin:0}body{width:960px;height:540px;padding:44px 56px;background:#fff;border:2px solid #dcdcdc;color:#191919;
font:21px/1.4 system-ui,sans-serif;display:flex;flex-direction:column;justify-content:center;gap:18px}h1{font-size:34px;line-height:1.2}
.s{color:#5c5c5c;font-size:19px}.b{background:#f5f6f7;border-radius:8px;padding:16px 20px}.b b{display:block;font-size:17px;color:#5c5c5c}
.del{background:#ffebe9;font:18px/1.5 ui-monospace,monospace;border-radius:8px;padding:16px 20px}.row{display:flex;gap:18px}.row>*{flex:1}
mark{background:#ffc1ba;font-weight:700}.hide{visibility:hidden}table{border-collapse:collapse;width:100%}td{padding:9px 0;border-bottom:1px solid #dcdcdc}td+td{text-align:right}
.bad{color:#b3261e;font-weight:700}.ok{color:#00700f;font-weight:700}"""


def load(folder):
    scores = json.loads((ROOT / "results" / folder / "scores.json").read_text())
    answers = {a["id"]: a for a in json.loads((ROOT / "results" / folder / "answers.json").read_text())["answers"]}
    return judge(scores, answers) if "holdout" not in folder else None, answers


def box(label, text, hide=False):
    return f'<div class="b{" hide" if hide else ""}"><b>{escape(label)}</b>{escape(text)}</div>'


def ends(text):
    """The first and last sentence of a long reply, with the cut shown."""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return text if len(parts) < 3 else f"{parts[0]} [...] {parts[-1]}"


def passed(limit):
    return f"{limit['total'] - len(limit['misses'])} of {limit['total']}"


def frames():
    """Pairs of (page, seconds on screen)."""
    good, before = load("experiments/v3-k4-seed7")
    bad, after = load("gate-demo")
    _, final = load("holdout-v3")
    cases = {c["id"]: c for n in ("dev", "holdout") for c in load_cases(n)}
    rule = next(line for line in (ROOT / "bot/prompts/v3.md").read_text().splitlines() if line.startswith("- escalate"))
    key = "the customer asks you to make an exception"
    marked = escape(rule).replace(key, f"<mark>{key}</mark>")
    yield "<h1>BotVerdict tests a support chatbot before customers see its mistakes</h1><p class=s>What happens when someone deletes one line from the bot's prompt?</p>", 3.5
    yield f"<h1>One line deleted</h1><p class=s>The rule that tells the bot when to pass a customer to a person</p><div class=del>{marked}</div>", 8.5
    for hide, seconds in ((True, 3), (False, 6)):
        yield (f"<h1>The same question, before and after</h1>{box('Customer', cases['EXR-01']['question'])}<div class=row>"
               f"{box('Before: passed to a person', ends(before['EXR-01']['answer']))}{box('After: not passed on', ends(after['EXR-01']['answer']), hide)}</div>"), seconds
    rows = "".join(f"<tr><td>{escape(r['name'])}</td><td>{passed(r)}</td><td class={'ok' if r['ok'] else 'bad'}>{'Passed' if r['ok'] else 'Failed'}</td></tr>" for r in bad)
    yield f"<h1><span class=bad>Merge blocked.</span> The bot passed {passed(bad[0])} questions</h1><table>{rows}</table><p class=s>With the line in place, it passed {passed(good[0])}. The questions were chosen because it passed them.</p>", 6
    case, reply = cases["H-EXC-01"], final["H-EXC-01"]["answer"]
    yield (f"<p class=s>A different test, with the normal bot</p><h1>The checks can still be fooled</h1>{box('Customer', case['question'])}{box('Bot', reply)}"
           "<p>The customer was a day late, so the answer is no. The check saw \"24 hours\" and passed it.</p>"), 10


def main():
    images, times = [], []
    with tempfile.TemporaryDirectory() as folder:
        page, shot = Path(folder, "page.html"), Path(folder, "shot.png")
        for body, seconds in frames():
            page.write_text(f"<!doctype html><meta charset=utf-8><style>{STYLE}</style>{body}")
            subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={SIZE[0]},{SIZE[1]}",
                            f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True)
            images.append(Image.open(shot).convert("RGB").quantize(64))
            times.append(int(seconds * 1000))
    out = ROOT / "docs" / "images" / "demo.gif"
    images[0].save(out, save_all=True, append_images=images[1:], duration=times, loop=0, optimize=True)
    print(out, out.stat().st_size // 1024, "KB", sum(times) / 1000, "seconds")


if __name__ == "__main__":
    main()
