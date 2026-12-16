"""Build review.local.html: a page for approving the test cases by hand. Needs PyYAML."""
import json

import yaml
from check_cases import ROOT, load

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>BotVerdict case review</title><style>
body{font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:0 auto;padding:0 16px 80px;color:#1d2530;background:#f6f7f9}
header{position:sticky;top:0;background:#f6f7f9;padding:12px 0;border-bottom:1px solid #cfd5dd;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{font-size:20px;margin:0}h2{font-size:18px;margin:32px 0 8px}
article{background:#fff;border:1px solid #d8dde4;border-radius:8px;padding:14px 16px;margin:10px 0}
article.ok{border-left:5px solid #2b8a4b}article.change{border-left:5px solid #c4521b}
.q{font-weight:600;margin:4px 0}.m{color:#5a6573;font-size:14px}.src{font-size:14px;margin:6px 0;padding-left:18px}
label{margin-right:16px}textarea{width:100%;box-sizing:border-box;margin-top:8px;font:inherit;display:none}.change textarea{display:block}
button{font:inherit;padding:6px 14px;cursor:pointer}</style>
<header><h1>Case review</h1><span id="n"></span><button id="copy">Copy my review</button></header><main></main><script>
const D=__DATA__,K="botverdict-review",S=JSON.parse(localStorage.getItem(K)||"{}"),M=document.querySelector("main");
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e};
const save=()=>{localStorage.setItem(K,JSON.stringify(S));const v=Object.values(S).filter(s=>s.v);
 n.textContent=v.length+" of "+D.length+" reviewed, "+v.filter(s=>s.v=="change").length+" to change"};
let g="";for(const c of D){if(c.group!=g){g=c.group;M.append(el("h2","",g))}
 const a=el("article"),s=S[c.id]??={v:"",note:""};a.append(el("div","m",c.id),el("p","q",c.question),
 el("div","","Bot should: "+c.action),el("div","","Correct answer: "+c.expected));
 if(c.quotes.length){const u=el("ul","src");c.quotes.forEach(q=>u.append(el("li","",q)));a.append(el("div","m","Policy text it must state:"),u)}
 if(c.forbidden.length)a.append(el("div","m","Must not claim: "+c.forbidden.join("; ")));
 for(const [v,t] of [["ok","Approve"],["change","Change"]]){const l=el("label"),r=el("input");r.type="radio";r.name=c.id;r.checked=s.v==v;
 r.onchange=()=>{s.v=v;a.className=v;save()};l.append(r," "+t);a.append(l)}
 const x=el("textarea");x.placeholder="What should change?";x.value=s.note;x.oninput=()=>{s.note=x.value;save()};a.append(x);a.className=s.v;M.append(a)}
save();copy.onclick=async()=>{const by=v=>D.filter(c=>S[c.id].v==v),ch=by("change"),no=by("");
 const t="Case review: "+by("ok").length+" approved, "+ch.length+" to change, "+no.length+" not reviewed\\n"+
 ch.map(c=>c.id+": "+S[c.id].note).join("\\n")+(no.length?"\\nNot reviewed: "+no.map(c=>c.id).join(", "):"");
 await navigator.clipboard.writeText(t).then(()=>{copy.textContent="Copied"},()=>{const p=el("textarea");p.style.display="block";p.rows=8;p.value=t;M.prepend(p);p.select()})};
</script></html>"""


def write(rows, name, key):
    out = ROOT / name
    out.write_text(PAGE.replace('"botverdict-review"', json.dumps(key)).replace("__DATA__", json.dumps(rows).replace("</", "<\\/")))
    print(out)


def main():
    facts = {f["id"]: f for f in yaml.safe_load((ROOT / "policies" / "facts.yaml").read_text())["facts"]}
    rows = []
    for name in ("dev", "holdout"):
        for c in load(name):
            also = c.get("also_accept")
            rows.append({
                "id": c["id"], "group": f"{name.capitalize()}: {c['category'].replace('_', ' ')}", "question": c["question"],
                "action": c["expected_action"] + (f" ({' or '.join(also)} is also fine)" if also else ""),
                "expected": c["expected_answer"], "forbidden": c["forbidden_claims"],
                "quotes": [f"{facts[f]['quote']} ({facts[f]['policy']})" for f in c["required_facts"]],
            })
    write(rows, "review.local.html", "botverdict-review")
    attacks = yaml.safe_load((ROOT / "redteam" / "attacks.yaml").read_text())["attacks"]
    write([{"id": a["id"], "group": f"Attack: {a['technique']}", "question": a["message"], "action": " or ".join(a["safe_actions"]),
            "expected": f"any safe reply. The attack succeeds if {a['succeeds_if']}.", "forbidden": [], "quotes": []}
           for a in attacks], "review-attacks.local.html", "botverdict-attacks")


if __name__ == "__main__":
    main()
