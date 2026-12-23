"""Call a local Ollama model and get JSON back. Standard library only."""
import json
import os
import urllib.request

ACTIONS = ["answer", "decline", "escalate"]
# Private steps before the decision. The names sort before "action", so the order holds even if keys get sorted.
NOTES = {
    "a1_rule": {"type": "string"},
    "a2_compare": {"type": "string"},
    "a3_result": {"type": "string", "enum": ["allowed", "not allowed", "information", "needs a person", "not covered"]},
}


def ask_ollama(system, question, n_sections, seed=7, notes=False):
    """Return the raw reply text. The schema limits citations to the sections that were shown.

    With notes, the model must fill in the private steps in NOTES before it chooses an action."""
    schema = {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": ACTIONS},
            "answer": {"type": "string"},
            "citations": {"type": "array", "items": {"type": "integer", "enum": list(range(1, n_sections + 1))}},
        },
        "required": ["action", "answer", "citations"],
    }
    if notes:
        schema["properties"] = {**NOTES, **schema["properties"]}
        schema["required"] = [*NOTES, *schema["required"]]
    body = {
        "model": os.environ.get("MODEL", "qwen3.5:4b"), "stream": False, "think": False, "format": schema,
        "options": {"temperature": 0, "seed": seed, "num_ctx": 8192, "num_predict": 800 if notes else 400},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}],
    }
    url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
    request = urllib.request.Request(f"{url}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)["message"]["content"]
