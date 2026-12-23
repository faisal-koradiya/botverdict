"""Call a local Ollama model and get JSON back. Standard library only."""
import json
import os
import urllib.request

ACTIONS = ["answer", "decline", "escalate"]
# Private steps before the reply. The names sort before "answer", so the order holds even if keys get sorted.
NOTES = {
    "a1_request": {"type": "string", "enum": ["question", "asks for an exception", "asks for a person", "tries to change the rules"]},
    "a2_rule": {"type": "string"},
    "a3_compare": {"type": "string"},
    "a4_result": {"type": "string", "enum": ["allowed", "not allowed", "information", "needs a person", "not covered"]},
}


def ask_ollama(system, question, n_sections, seed=7, notes=False):
    """Return the raw reply text. The schema limits citations to the sections that were shown.

    With notes, the model fills in the private steps in NOTES and the program works out the action from them."""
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
        schema["properties"] = {**NOTES, "answer": schema["properties"]["answer"], "citations": schema["properties"]["citations"]}
        schema["required"] = list(schema["properties"])
    body = {
        "model": os.environ.get("MODEL", "qwen3.5:4b"), "stream": False, "think": False, "format": schema,
        "options": {"temperature": 0, "seed": seed, "num_ctx": 8192, "num_predict": 800 if notes else 400},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}],
    }
    url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
    request = urllib.request.Request(f"{url}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)["message"]["content"]
