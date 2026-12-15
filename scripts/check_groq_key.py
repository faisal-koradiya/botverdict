"""Check that GROQ_API_KEY works with the judge model. Never prints the key."""
import os
import sys

from openai import OpenAIError
from pydantic import BaseModel

from evals.judges.groq import GroqModel


class Reply(BaseModel):
    reason: str
    score: float


if not os.environ.get("GROQ_API_KEY", "").strip():
    sys.exit("GROQ_API_KEY is empty or missing")
model = GroqModel("openai/gpt-oss-120b")
try:
    print("Models:", sorted(m.id for m in model.client.models.list()))
    print("Reply:", model.generate("Return score 1 and the reason 'ok' as JSON.", Reply))
    limits = model.client.chat.completions.with_raw_response.create(
        model=model.name, messages=[{"role": "user", "content": "Say ok"}], max_completion_tokens=50).headers
    print("Limits:", {k: v for k, v in limits.items() if k.startswith("x-ratelimit-limit")})
except OpenAIError as problem:
    sys.exit(f"Groq check failed: {type(problem).__name__}: {str(problem)[:300]}")
