"""A DeepEval model for Groq's free plan, which speaks the OpenAI protocol."""
import os

from deepeval.models import DeepEvalBaseLLM
from openai import OpenAI


class GroqModel(DeepEvalBaseLLM):
    def __init__(self, model, api_key=None):
        self.name = model
        # The client waits as long as Groq asks when the per-minute limit is reached.
        self.client = OpenAI(api_key=api_key or os.environ["GROQ_API_KEY"], base_url="https://api.groq.com/openai/v1",
                             max_retries=6, timeout=120)

    def load_model(self):
        return self

    def get_model_name(self):
        return self.name

    def generate(self, prompt, schema=None):
        extra = {}
        if schema:
            shape = schema.model_json_schema() | {"additionalProperties": False}
            extra["response_format"] = {"type": "json_schema", "json_schema": {"name": "verdict", "strict": True, "schema": shape}}
        reply = self.client.chat.completions.create(
            model=self.name, messages=[{"role": "user", "content": prompt}], temperature=0, seed=7,
            max_completion_tokens=1500, reasoning_effort="medium", **extra)
        text = reply.choices[0].message.content
        return schema.model_validate_json(text) if schema else text

    async def a_generate(self, prompt, schema=None):
        return self.generate(prompt, schema)
