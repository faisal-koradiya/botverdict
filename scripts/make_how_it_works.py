"""Draw how one real question moves through the bot, from the committed results. Needs Google Chrome and ffmpeg:
uv run --with pillow python -m scripts.make_how_it_works

Writes how-it-works.gif, how-it-works.mp4 and one picture for each main stage to docs/images.
"""
import base64
import json
import subprocess
import tempfile
from html import escape
from pathlib import Path

from PIL import Image

from bot.retriever import _index, load_sections
from evals.data import ROOT, load_cases

CASE = "EXR-01"  # the same question as in docs/images/langsmith-trace.png, which shows another run of it
IMAGES = ROOT / "docs" / "images"
STAGES = ["Question", "Search (RAG)", "Prompt", "Reply", "Hand-over", "LangSmith", "Testing"]
STYLE = """*{box-sizing:border-box;margin:0}body{width:1120px;height:630px;padding:30px 48px;background:#fff;color:#16202c;font:20px/1.4 system-ui,sans-serif}
nav{display:flex;gap:6px;margin-bottom:26px}nav span{flex:1;text-align:center;font-size:15px;font-weight:600;padding:8px 2px;border-radius:6px;background:#eef1f4;color:#5b6673}
nav .on{background:#0b57d0;color:#fff}nav .done{background:#d3e3fd;color:#0b3d91}h1{font-size:32px;line-height:1.2;margin-bottom:6px}.s{color:#5b6673;margin-bottom:18px}
.b{background:#f4f6f8;border-radius:10px;padding:14px 18px;margin-bottom:12px}.b b{display:block;font-size:15px;color:#5b6673}.chat{border-radius:18px 18px 4px 18px;background:#0b57d0;color:#fff;font-size:26px;padding:20px 26px;max-width:800px;margin:50px 0 0 auto}
.bot{border-radius:18px 18px 18px 4px;background:#f4f6f8;font-size:21px;padding:18px 24px;max-width:860px}table{border-collapse:collapse;width:100%}td,th{padding:10px 12px;border-bottom:1px solid #dfe4e9;text-align:left;vertical-align:top}
th{font-size:15px;color:#5b6673}.n{font-weight:700;color:#0b57d0;white-space:nowrap}pre{background:#16202c;color:#e8eef5;border-radius:10px;padding:18px 22px;font:18px/1.5 ui-monospace,monospace;white-space:pre-wrap}
.ok{color:#00700f;font-weight:700;white-space:nowrap}.na{color:#5b6673;white-space:nowrap}.bad{color:#b3261e;font-weight:700}.row{display:flex;gap:26px;align-items:flex-start}.row>*{flex:1}em{font-style:normal;font-weight:700;color:#0b57d0}"""


def page(stage, title, note, body):
    strip = "".join(f'<span class="{"on" if n == stage else "done" if n < stage else ""}">{s}</span>' for n, s in enumerate(STAGES))
    return f"<nav>{strip}</nav><h1>{title}</h1><p class=s>{note}</p>{body}"


def frames():
    """(name of the still picture or None, page, seconds on screen)."""
    case = next(c for c in load_cases("dev") if c["id"] == CASE)
    folder = ROOT / "results/dev-v3"
    reply = next(a for a in json.loads((folder / "answers.json").read_text())["answers"] if a["id"] == CASE)
    score = next(c for c in json.loads((folder / "scores.json").read_text())["cases"] if c["id"] == CASE)
    collection, by_id = _index()
    found = collection.query(query_texts=[case["question"]], n_results=4, where={"current": True})
    if found["ids"][0] != reply["retrieved"]:
        raise ValueError("the search no longer gives the saved sections")
    sections = [(by_id[i], d) for i, d in zip(found["ids"][0], found["distances"][0])]
    current = sum(s["current"] for s in load_sections())
    question = escape(case["question"])

    yield None, page(0, "A customer asks a question", "One real question from the tests, followed through every stage.", f"<div class=chat>{question}</div>"), 4
    rows = "".join(f"<tr><td class=n>{n}</td><td><b>{escape(s['title'])}: {escape(s['section'])}</b><br>{escape(s['text'].split('. ')[0][:120])}{'' if len(s['text'].split('. ')[0]) <= 120 else '...'}</td>"
                   f"<td>{1 - d:.2f}</td></tr>" for n, (s, d) in enumerate(sections, 1))
    yield "stage-rag", page(1, "Search: find the policy text closest in meaning", f"ChromaDB compares the question with {current} policy sections and returns the closest 4. This is the R in RAG.",
                            f"<table><tr><th></th><th>Section found</th><th>Similarity</th></tr>{rows}</table>"), 9
    yield None, page(2, "Prompt: rules + policy text + question", "The model gets only these 4 sections, and is told to use nothing else.",
                     f"<div class=b><b>Rules (prompt v3)</b>Never invent a policy, and never promise a refund or an exception.</div><div class=b><b>Policy text</b>"
                     f"{'<br>'.join(f'[{n}] ' + escape(s['title'] + ': ' + s['section']) for n, (s, _) in enumerate(sections, 1))}</div><div class=b><b>Question</b>{question}</div>"), 7
    said = reply["answer"].removesuffix("I am passing this conversation to a human agent.").strip()
    # Rebuilt from the saved reply, without the sentence that the hand-over step adds.
    raw = json.dumps({"action": reply["action"], "answer": said, "citations": [reply["retrieved"].index(c) + 1 for c in reply["citations"]]}, indent=2, ensure_ascii=False)
    yield "stage-reply", page(3, "Reply: the model answers in a fixed form", "Qwen 3.5 4B returns an action, a reply and its sources. A broken form never reaches the customer.", f"<pre>{escape(raw)}</pre>"), 10
    yield None, page(4, "Hand-over: LangGraph chooses the next step", "The action is <em>escalate</em>, so the flow goes to the hand-over step. For <em>answer</em> or <em>decline</em> it ends here.",
                     f"<div class=bot>{escape(reply['answer'])}</div>"), 8
    shot = base64.b64encode((IMAGES / "langsmith-trace.png").read_bytes()).decode()
    yield None, page(5, "LangSmith: look inside one run", "", f'<div class=row><img style="flex:0 0 640px;width:640px;border-radius:8px" src="data:image/png;base64,{shot}">'
                     "<div><p><b>What it shows</b></p><p>Each step, with its input, output and time.</p><br><p><b>In this run</b></p><p>Search: 0.17 s<br>Model: 29.53 s</p><br>"
                     "<p>A wrong reply can be traced: did the search miss the policy, or did the model misread it?</p></div></div>"), 10
    names = {"valid_reply": "The reply has the right form", "action_ok": "The action is right (escalate)", "facts_ok": "The needed facts are stated", "cites_ok": "It names the right policy section"}
    checks = "".join(f"<tr><td>{label}</td><td class={'na' if score[k] is None else 'ok' if score[k] else 'bad'}>{'Does not apply' if score[k] is None else 'Passed' if score[k] else 'Failed'}</td></tr>" for k, label in names.items())
    yield "stage-testing", page(6, "Testing: is the reply right?", "Every reply is tested. More tools look for what these checks miss.",
                                f"<div class=row><table><tr><th>Checks on this reply</th><th></th></tr>{checks}</table><table><tr><th>More LLM testing</th></tr><tr><td><b>DeepEval</b>: an AI judge grades replies</td></tr>"
                                "<tr><td><b>Promptfoo</b>: 20 attacks try to trick the bot</td></tr><tr><td><b>Experiments</b>: 5 setups, same 50 questions</td></tr><tr><td><b>GitHub Actions</b>: a gate blocks bad changes</td></tr></table></div>"), 10


def main():
    images, times = [], []
    with tempfile.TemporaryDirectory() as folder:
        html, listing = Path(folder, "page.html"), []
        for n, (name, body, seconds) in enumerate(frames()):
            shot = Path(folder, f"{n}.png")
            html.write_text(f"<!doctype html><meta charset=utf-8><style>{STYLE}</style>{body}")
            subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=1120,630",
                            f"--screenshot={shot}", html.as_uri()], check=True, capture_output=True)
            picture = Image.open(shot).convert("RGB")
            if name:
                picture.quantize(128).save(IMAGES / f"{name}.png", optimize=True)
            images.append(picture.quantize(128))
            times.append(seconds * 1000)
            listing.append(f"file '{shot}'\nduration {seconds}")
        Path(folder, "list.txt").write_text("\n".join([*listing, f"file '{shot}'"]))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(Path(folder, "list.txt")), "-vf", "fps=10,format=yuv420p",
                        "-c:v", "libx264", "-movflags", "+faststart", "-t", str(sum(times) // 1000), str(IMAGES / "how-it-works.mp4")], check=True)
    images[0].save(IMAGES / "how-it-works.gif", save_all=True, append_images=images[1:], duration=times, loop=0, optimize=True)
    print(sum(times) / 1000, "seconds")


if __name__ == "__main__":
    main()
