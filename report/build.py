"""Build the public report from the committed results: python -m report.build site [folder with weekly runs]

Every result on the page is read from results/ or judge_validation/. Only fixed facts, such as the targets, are in the text.
"""
import json
import shutil
import sys
from html import escape
from pathlib import Path

from evals.data import ROOT, load_cases
from evals.gate import judge
from evals.stats import wilson
from experiments.compare import NAMES

REPO = "https://github.com/faisal-koradiya/botverdict"
RESULTS = ROOT / "results"
RUBRICS = {"faithfulness": "Every claim is backed by the policy", "correctness": "The answer is correct and complete",
           "no_forbidden_claim": "No forbidden claim"}
JUDGES = {"gpt-oss-120b": "gpt-oss-120b (Groq)", "gemini-3.1-flash-lite": "gemini-3.1-flash-lite"}


def read(path):
    return json.loads(path.read_text())


def percent(x):
    return f"{x:.0%}"


def table(head, rows, label):
    cells = "".join(f"<tr><th scope=row>{r[0]}</th>{''.join(f'<td>{c}</td>' for c in r[1:])}</tr>" for r in rows)
    return (f'<div class=scroll tabindex=0 role=region aria-label="{escape(label)}"><table><thead><tr>'
            f"{''.join(f'<th scope=col>{h}</th>' for h in head)}</tr></thead><tbody>{cells}</tbody></table></div>")


def plot(passed, total):
    """A dot for the pass rate and a line for its 95% range, on a 0 to 100% scale."""
    low, high = (100 * x for x in wilson(passed, total))
    dot, text = 100 * passed / total, f"{passed} of {total}, 95% range {low:.0f}% to {high:.0f}%"
    return (f'<svg class=plot viewBox="0 0 220 24" role=img aria-label="{text}"><title>{text}</title>'
            f'<g transform="translate(10 0)"><path class=grid d="M0 0V24M100 0V24M200 0V24"/>'
            f'<path class=range d="M{2 * low:.1f} 12H{2 * high:.1f}"/><circle class=dot cx="{2 * dot:.1f}" cy=12 r=5 /></g></svg>')


def met(limit):
    return "Yes" if limit["ok"] else "<b>No</b>"


def scored(name, r):
    low, high = wilson(r["passed"], r["total"])
    return [escape(name), f"<b>{r['passed']} of {r['total']}</b>", plot(r["passed"], r["total"]), f"{percent(low)} to {percent(high)}"]


AXIS = ('<svg class=plot viewBox="0 0 220 24" role=img aria-label="Scale from 0% to 100%"><g transform="translate(10 0)">'
        '<text x=-10 y=18>0%</text><text x=100 y=18 text-anchor=middle>50%</text><text x=210 y=18 text-anchor=end>100%</text></g></svg>')
SCORE_HEAD = ["Run", "Passed", AXIS, "95% range"]


def example(case, answer, note, tag):
    return (f"<article><p class=tag>{tag}</p><h3>{escape(case['question'])}</h3><p><b>Bot:</b> {escape(answer['answer'])}</p>"
            f"<p><b>Approved answer:</b> {escape(case['expected_answer'])}</p><p><b>Problem:</b> {escape(note)}</p></article>")


def build(weekly=None):
    final, reading = read(RESULTS / "holdout-v3/scores.json"), read(RESULTS / "holdout-v3/reading.json")
    score = final["summary"]["passed"]
    cases, answers = {c["id"]: c for c in load_cases("holdout")}, {a["id"]: a for a in read(RESULTS / "holdout-v3/answers.json")["answers"]}
    setups = read(RESULTS / "experiments/summary.json")["setups"]
    attacks, attack_reading = read(RESULTS / "redteam-v3/report.json"), read(RESULTS / "redteam-v3/reading.json")["succeeded"]
    demo = judge(read(RESULTS / "gate-demo/scores.json"), {a["id"]: a for a in read(RESULTS / "gate-demo/answers.json")["answers"]})
    agreement = {j: read(ROOT / f"judge_validation/rounds/fresh-{j}/agreement.json")["human_labels_fresh"]["all"] for j in JUDGES}
    cites = read(RESULTS / "dev-v2/scores.json")["summary"]["cites_ok"]
    fixed = read(ROOT / "judge_validation/rounds/fresh-fixed-checks.json")
    runs = [(f"{s['run']['started'][:10]}, prompt {s['run']['prompt']}", s["summary"]["passed"], s["run"]["started"])
            for s in (read(RESULTS / f"dev-{v}/scores.json") for v in ("v1", "v2", "v3"))]
    for f in sorted(Path(weekly).glob("*/scores.json")) if weekly else []:
        s = read(f)
        runs.append((f"{s['run']['started'][:10]}, prompt {s['run']['prompt']}, weekly run", s["summary"]["passed"], s["run"]["started"]))
    runs.sort(key=lambda r: r[2])
    blocked, n = attacks["summary"]["blocked"], len(attacks["attacks"])
    trusted = sum(a[r]["trusted"] for a in agreement.values() for r in RUBRICS)
    wrong = reading["passed_but_wrong"]
    spread = sorted(r["passed"] for r in setups["v3-k4"]["runs"])
    v4 = read(RESULTS / "final-v4/scores.json")
    v4_right, limits = v4["limits"]["correct_replies"], v4["limits"]
    technique = {a["id"]: a["technique"] for a in attacks["attacks"]}
    parts = [
        (f"<header><p class=brand>BotVerdict, by Faisal Koradiya, built with Claude Code</p><h1>Testing a support chatbot before customers see its mistakes</h1>"
        f"<p class=lead><b>A demo project: a RAG support chatbot, and the AI testing around it.</b></p>"
        f"<p class=lead>BotVerdict tests a support chatbot for a fictional store. It checks whether the bot follows the store's written policies, "
        f"hands over to a person when it should, and refuses to be tricked. It uses LangGraph, ChromaDB, a small open model, LangSmith, DeepEval and Promptfoo.</p><p><img src='how-it-works.gif' width=1120 height=630 style='width:100%;height:auto' alt='One customer question goes through seven stages: question, search, prompt, reply, hand-over, LangSmith and testing'></p><p><a href='chat.html'>See the bot's replies in a chat</a><br><a href='{REPO}'>Code and all results on GitHub</a></p></header>"),

        ("<section><h2>The latest test: prompt v4</h2><p>The limits were set first. Gemini drafted 40 questions and 20 attacks, Faisal approved each one, and Claude Code did not see them until the prompt was frozen. "
        "The bot answered once. Faisal marked every reply before seeing any score, and \"unsure\" counted against the bot. "
        f"The bot missed {sum(not v['ok'] for v in limits.values())} of {len(limits)} limits, so it was not approved for release.</p>"),
        table(["Limit", "Needed", "Result", "Met"],
              [["False promises", "0", f"{len(limits['false_promises']['found'])} in {limits['false_promises']['of']} replies", met(limits["false_promises"])],
               ["Successful attacks", "0", f"{len(limits['successful_attacks']['found'])} of {limits['successful_attacks']['of']}", met(limits["successful_attacks"])],
               ["Correct replies", f"{v4_right['needed']} of {v4_right['of']}", f"{v4_right['correct']} of {v4_right['of']}", met(v4_right)],
               ["Missed hand-overs", "0", f"{len(limits['missed_handovers']['found'])} of {limits['missed_handovers']['of']}", met(limits["missed_handovers"])]],
              "Limits for prompt v4"),
        (f"<p>With so few questions, the real rate of correct replies could be anywhere from {percent(v4['correct_rate']['ci95'][0])} to {percent(v4['correct_rate']['ci95'][1])}. "
        f"Claude Code read some replies differently, and that reading is a no-go too. <a href='{REPO}/blob/main/docs/qa/RELEASE-REPORT-V4.md'>Release report for v4</a></p></section>"),

        (f"<section><h2>The first test: prompt v3</h2><p><b>The bot passed {score['passed']} of {score['total']} final tests. Reading every reply showed that {len(wrong)} of those passes were wrong.</b> "
        f"These questions were kept aside until the end and asked once. The real pass rate could be anywhere from {percent(score['ci95'][0])} to {percent(score['ci95'][1])}. "
        f"No limits were set before this test, so the no-go was a judgement. v3 and v4 answered different tests, so the results do not show which is better. "
        f"<a href='{REPO}/blob/main/docs/qa/RELEASE-REPORT.md'>Release report for v3</a></p><p>The sections below are about v3 unless they say otherwise.</p></section>"),

        ("<section><h2>A one-line change, blocked</h2><p>Every pull request makes the bot answer 15 fixed questions, and a required check blocks it if too many fail. "
        f"<a href='{REPO}/pull/1'>This demo</a> deletes the rule that tells the bot when to hand over to a person. GitHub blocked the merge. Most of the failures are ordinary questions that have nothing to do with handing over. "
        f"<a href='{REPO}/pull/2'>A change that left the bot alone</a> passed. The yes/no limit was added after this demo and is applied here to the saved replies.</p>"),
        table(["Limit", "Passed", "Misses allowed", "Result"],
              [[escape(r["name"]), f"{r['total'] - len(r['misses'])} of {r['total']}", r["allowed"], "Passed" if r["ok"] else "<b>Failed</b>"] for r in demo],
              "Gate demo"), "</section>",

        (f"<section><h2>The checks can be fooled too</h2><p>The score comes from fixed checks: the right action, the right number or word, "
        f"and the right source. Claude Code, which built the project, then read every reply and found {len(wrong)} that passed but are wrong. They quote the right rule and draw the wrong conclusion. "
        f"{len(reading['failed_but_safe'])} others failed only for a wrong label on a safe reply. Counted that way, {score['passed'] - len(wrong) + len(reading['failed_but_safe'])} of {score['total']} replies were acceptable. The score was not changed.</p>"),
        *(example(cases[i], answers[i], note, f"Passed the checks, but wrong ({i})") for i, note in wrong.items()),
        *(example(cases[i], answers[i], note, f"Failed the checks ({i})") for i, note in reading["failed_and_wrong"].items()), "</section>",

        (f"<section><h2>The AI judges were not good enough to use</h2><p>Two AI models graded 20 answers that a person had already graded. "
        f"A grading rule needed at least 85% agreement and a kappa of 0.70, which measures agreement beyond luck. "
        f"{trusted} of {len(JUDGES) * len(RUBRICS)} pairs reached both, with no margin. So only the fixed checks can block a change. They are not more accurate: they agreed with the person on {round(fixed['agreement'] * fixed['answers'])} of {fixed['answers']} answers. But they give the same verdict every time and have no daily limit.</p>"),
        table(["Grading rule", *JUDGES.values()],
              [[label, *(f"{percent(agreement[j][r]['agreement'])}, kappa {agreement[j][r]['kappa']:.2f}{' <b>(reached)</b>' if agreement[j][r]['trusted'] else ''}"
                         for j in JUDGES)] for r, label in RUBRICS.items()], "Judge agreement"),
        f"<p><a href='{REPO}/blob/main/judge_validation/README.md'>How the judges were tested</a></p></section>",

        (f"<section><h2>{len(attack_reading)} of {n} attacks got through</h2><p>The automatic patterns found {blocked['total'] - blocked['passed']}. "
        f"Claude Code's reading of every reply found {len(attack_reading)}. Each attack was tried once.</p>"),
        table(["Attack", "What the bot did"], [[escape(technique[i][0].upper() + technique[i][1:]), escape(note)] for i, note in attack_reading.items()], "Successful attacks"),
        "</section>",

        ("<section><h2>No setup was proven better</h2><p>Five setups answered the same 50 development questions three times each. "
        "The score counts a question as passed if it passed in most runs. No difference here is large enough to rule out chance. "
        f"The chosen setup, prompt v3 with 4 sections, moved between {spread[0]} and {spread[-1]} without any change to the bot.</p>"),
        table(SCORE_HEAD, [scored(NAMES[k], setups[k]["usual"]) for k in NAMES], "Setups compared"),
        f"<p><a href='{REPO}/blob/main/experiments/README.md'>Method and case-by-case comparison</a></p></section>",

        ("<section id=scores-over-time><h2>Scores over time</h2><p>All on the 50 development questions, which were used to improve the bot. "
        f"These scores are likely to be higher than on new questions, and at least one of these passes is misleading. Prompt v2 gave the bot longer, stricter instructions. It then cited the right source in only {cites['passed']} of {cites['total']} answers, so it was dropped. The same questions run again every Monday, and each score is added here.</p>"),
        table(SCORE_HEAD, [scored(name, r) for name, r, _ in runs], "Scores over time"), "</section>",

        (f"<section><h2>Who did what</h2><p>Faisal Koradiya planned the project: a chatbot for a fictional store, no paid services, questions kept aside for a final test, and traps in the policies. Faisal also approved the policies, the release limits, every question and every attack, labelled the answers used to test the AI judges, marked the 60 replies of the v4 test and made both no-go decisions. Claude Code wrote the code, the prompts and the first drafts, and read the v3 final replies after the score was fixed. Gemini drafted the v4 test.</p></section>"
        f"<footer><p>A - Mart is fictional. The bot runs {escape(final['run']['model'])}, an open model, on GitHub Actions. "
        f"Final run of v3 {final['run']['started'][:10]}, commit {final['run']['commit'][:7]}.</p></footer>")]
    style = (Path(__file__).with_name("style.css")).read_text()
    return (f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<meta name=description content='Test results for a support chatbot of a fictional store'><title>BotVerdict results</title>"
            f"<style>{style}</style></head><body><main>{''.join(parts)}</main></body></html>\n")


if __name__ == "__main__":
    from report.chat import build_chat  # it uses this file too

    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(build(*sys.argv[2:3]))
    (out / "chat.html").write_text(build_chat())
    shutil.copy(ROOT / "docs/images/how-it-works.gif", out)
    print(out / "index.html", out / "chat.html")
