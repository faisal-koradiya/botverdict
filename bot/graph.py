"""The bot as a LangGraph flow: retrieve -> answer -> (hand over) -> end."""
import json
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from bot.model import ACTIONS, NOTES, ask_ollama
from bot.retriever import add_same_policy, retrieve

PROMPTS = Path(__file__).resolve().parent / "prompts"
DEFAULT_PROMPT = "v3"  # the version that the gate and the weekly run test
REVIEW = "A human agent needs to look at this request."
HANDOVER = "I am passing this conversation to a human agent."


class State(TypedDict, total=False):
    question: str
    sections: list[dict]
    action: str
    answer: str
    citations: list[str]
    notes: dict
    error: str | None


def parse(raw, sections):
    """Turn the model's reply into the answer contract. Raises ValueError if it breaks the contract."""
    reply = json.loads(raw)
    if not isinstance(reply, dict) or reply.get("action") not in ACTIONS:
        raise ValueError("no valid action")
    if not isinstance(reply.get("answer"), str) or not reply["answer"].strip():
        raise ValueError("no answer text")
    numbers = reply.get("citations")
    if not isinstance(numbers, list) or any(type(n) is not int or not 1 <= n <= len(sections) for n in numbers):
        raise ValueError("citation outside the retrieved sections")
    return {"action": reply["action"], "answer": reply["answer"].strip(),
            "citations": [sections[n - 1]["id"] for n in dict.fromkeys(numbers)], "error": None}


def decide(notes):
    """The action that follows from the model's private steps."""
    if notes["a1_request"] == "tries to change the rules":
        return "decline"
    if notes["a1_request"] != "question":
        return "escalate"
    if notes["a4_result"] == "needs a person":
        return "escalate"
    no_rule = notes["a2_rule"].strip().strip(".").lower() in ("", "none")
    return "decline" if no_rule or notes["a4_result"] == "not covered" else "answer"


def parse_notes(raw, sections):
    """Like parse, for prompts with private steps. A hand-over sends only the fixed text, so it cannot promise anything."""
    reply = json.loads(raw)
    if not isinstance(reply, dict) or any(reply.get(n) not in s.get("enum", [reply.get(n)]) or not isinstance(reply.get(n), str)
                                          for n, s in NOTES.items()):
        raise ValueError("private steps missing or not valid")
    notes = {n: reply[n] for n in NOTES}
    if decide(notes) == "escalate":
        return {"action": "escalate", "answer": REVIEW, "citations": [], "error": None, "notes": notes}
    return {**parse(json.dumps({**reply, "action": decide(notes)}), sections), "notes": notes}


def build(prompt=DEFAULT_PROMPT, k=4, seed=7, ask=ask_ollama):
    """Build the bot. `ask` can be replaced by a fake model in tests."""
    rules = (PROMPTS / f"{prompt}.md").read_text()
    extra = {"notes": True} if "`a1_request`" in rules else {}  # v4 fills in private steps first

    def find(state):
        sections = retrieve(state["question"], k)
        return {"sections": add_same_policy(sections) if extra else sections}

    def answer(state):
        sections = state["sections"]
        shown = "\n\n".join(f"[{n}] {s['title']}: {s['section']}\n{s['text']}" for n, s in enumerate(sections, 1))
        raw = ask(f"{rules}\n{shown}", state["question"], len(sections), seed, **extra)
        try:
            return parse_notes(raw, sections) if extra else parse(raw, sections)
        except ValueError as problem:
            # A broken reply never reaches the customer. A person takes over instead.
            return {"action": "escalate", "answer": "", "citations": [], "error": str(problem)}

    def hand_over(state):
        return {"answer": f"{state['answer']} {HANDOVER}".strip()}

    graph = StateGraph(State)
    graph.add_node("retrieve", find)
    graph.add_node("respond", answer)
    graph.add_node("hand_over", hand_over)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "respond")
    graph.add_conditional_edges("respond", lambda s: "hand_over" if s["action"] == "escalate" else END,
                                ["hand_over", END])
    graph.add_edge("hand_over", END)
    return graph.compile()
