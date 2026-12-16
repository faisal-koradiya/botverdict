"""Lets Promptfoo talk to the bot."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot.graph import build


def call_api(prompt, options, context):
    reply = build(os.environ.get("PROMPT", "v3"), seed=7).invoke({"question": prompt})
    return {"output": reply["answer"], "metadata": {"action": reply["action"], "citations": reply["citations"], "error": reply["error"]}}
