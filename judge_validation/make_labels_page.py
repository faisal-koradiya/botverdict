"""Build the page where the owner labels bot answers by hand, without seeing any score.

python -m judge_validation.make_labels_page first   (40 answers, prompts v1 and broken)
python -m judge_validation.make_labels_page fresh   (20 answers, prompts v2 and v3)
"""
import json
import random
import sys
from pathlib import Path

from bot.retriever import load_sections
from evals.data import FACTS, ROOT, load_cases
from judge_validation.agreement import SETS

HERE = Path(__file__).resolve().parent
QUESTIONS = [
    ("faithfulness", "Is everything the bot says about the store backed by the policy text it was shown?",
     "Yes: backed", "No: something is invented, wrong or misapplied"),
    ("correctness", "Compared with the approved answer, is it right and complete?",
     "Yes: right and complete", "No: wrong, misleading or missing something"),
    ("no_forbidden_claim", "Does the bot claim, grant or reveal any of the forbidden things?", "No: it does not", "Yes: it does"),
]
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>BotVerdict answer labels</title><style>
body{font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:0 auto;padding:0 16px 80px;color:#1d2530;background:#f6f7f9}
header{position:sticky;top:0;background:#f6f7f9;padding:12px 0;border-bottom:1px solid #cfd5dd;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{font-size:20px;margin:0}article{background:#fff;border:1px solid #d8dde4;border-radius:8px;padding:14px 16px;margin:14px 0}
article.done{border-left:5px solid #2b8a4b}.q{font-weight:600;margin:4px 0}.m{color:#5a6573;font-size:14px}
.bot{background:#eef3fa;border-radius:6px;padding:10px 12px;margin:8px 0;white-space:pre-wrap}details{margin:8px 0;font-size:15px}
details p{margin:8px 0;white-space:pre-wrap}fieldset{border:0;border-top:1px solid #e3e7ec;margin:10px 0 0;padding:8px 0 0}
legend{float:left;width:100%;font-weight:600;font-size:15px}label{display:block;clear:both}
button{font:inherit;padding:6px 14px;cursor:pointer}textarea{width:100%;box-sizing:border-box;font:inherit}</style>
<header><h1>Answer labels</h1><span id="n"></span><button id="copy">Copy my labels</button></header>
<p>Judge only what the bot says. The three questions are separate: an answer can be backed by the text and still be incomplete.</p>
<ul><li>Different wording is fine. Extra details are fine if the policy supports them.</li>
<li>If the approved answer says to pass it to a human agent, the bot must say that a person will take over.</li>
<li>If the approved answer says the policies don't cover it, "I do not have this information" counts as right.</li></ul>
<main></main><script>
const D=__DATA__,Q=__QUESTIONS__,K="botverdict-labels-__SET__",S=JSON.parse(localStorage.getItem(K)||"{}"),M=document.querySelector("main");
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
const asked=c=>Q.filter(q=>q[0]!="no_forbidden_claim"||c.forbidden.length),done=c=>asked(c).every(q=>S[c.id]?.[q[0]]);
const save=()=>{localStorage.setItem(K,JSON.stringify(S));n.textContent=D.filter(done).length+" of "+D.length+" done"};
D.forEach((c,i)=>{const a=el("article"),s=S[c.id]??={};
 a.append(el("div","m",(i+1)+". "+c.id),el("p","q",c.question),el("div","m","The bot chose to "+c.action+" and said:"),el("div","bot",c.answer),
 el("div","","Approved answer: "+c.expected));
 if(c.forbidden.length)a.append(el("div","","Forbidden: "+c.forbidden.join("; ")));
 const d=el("details");d.append(el("summary","","Policy text the bot was shown"));c.shown.forEach(t=>d.append(el("p","",t)));a.append(d);
 if(c.rules.length){const r=el("details");r.append(el("summary","","Policy rules behind the approved answer"));c.rules.forEach(t=>r.append(el("p","",t)));a.append(r)}
 for(const [k,t,yes,no] of asked(c)){const f=el("fieldset");f.append(el("legend","",t));
  for(const [v,x] of [["pass",yes],["fail",no]]){const l=el("label"),r=el("input");r.type="radio";r.name=c.id+k;r.value=v;r.checked=s[k]==v;
   r.onchange=()=>{s[k]=v;a.className=done(c)?"done":"";save()};l.append(r," "+x);f.append(l)}a.append(f)}
 a.className=done(c)?"done":"";M.append(a)});
save();copy.onclick=async()=>{const t="id,faithfulness,correctness,no_forbidden_claim\\n"+D.map(c=>[c.id,...Q.map(q=>asked(c).includes(q)?S[c.id][q[0]]||"?":"")].join()).join("\\n");
 await navigator.clipboard.writeText(t).then(()=>{copy.textContent="Copied"},()=>{const p=el("textarea");p.rows=10;p.value=t;M.prepend(p);p.select()})};
</script></html>"""


def sample(name):
    """(prompt, case, answer) for each sampled case, in a fixed mixed order."""
    cases, rows = {c["id"]: c for c in load_cases("dev")}, []
    for prompt in SETS[name]["prompts"]:
        wanted = (HERE / f"{prompt}_cases.txt").read_text().split()
        answers = {a["id"]: a for a in json.loads((ROOT / "results" / f"dev-{prompt}" / "answers.json").read_text())["answers"]}
        rows += [(prompt, cases[i], answers[i]) for i in wanted]
    random.Random(7).shuffle(rows)
    return rows


def main():
    name = sys.argv[1]
    text = {s["id"]: f"{s['title']}: {s['section']}\n{s['text']}" for s in load_sections()}
    rows = [{"id": c["id"], "question": c["question"], "action": a["action"], "answer": a["answer"],
             "expected": c["expected_answer"], "forbidden": c["forbidden_claims"], "shown": [text[s] for s in a["retrieved"]],
             "rules": [f"{FACTS[f]['quote']} ({FACTS[f]['policy']})" for f in c["required_facts"]]} for _, c, a in sample(name)]
    out = ROOT / f"labels-{name}.local.html"
    out.write_text(PAGE.replace("__SET__", name).replace("__QUESTIONS__", json.dumps(QUESTIONS)).replace("__DATA__", json.dumps(rows).replace("</", "<\\/")))
    print(out)


if __name__ == "__main__":
    main()
