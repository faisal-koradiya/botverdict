"""Check that LANGSMITH_API_KEY works by sending one small trace. Never prints the key."""
import os
import sys

from langsmith import Client, traceable

if not os.environ.get("LANGSMITH_API_KEY", "").strip():
    sys.exit("LANGSMITH_API_KEY is empty or missing")
client = Client()


@traceable(client=client, project_name="botverdict", name="key check", enabled=True)
def hello():
    return "ok"


try:
    list(client.list_projects(limit=1))
    hello()
    client.flush()
    print("Key accepted, projects:", [p.name for p in client.list_projects(limit=5)])
except Exception as problem:  # noqa: BLE001 - report any refusal in one line
    sys.exit(f"Key check failed: {type(problem).__name__}: {str(problem)[:200]}")
