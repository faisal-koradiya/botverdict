"""Split the policies into sections and find the ones closest to a question."""
import logging
import re
from collections import Counter
from functools import cache
from pathlib import Path

import chromadb
from chromadb.config import Settings

POLICIES = Path(__file__).resolve().parent.parent / "policies"
logging.getLogger("chromadb").setLevel(logging.ERROR)


def load_sections():
    """One chunk per '## ' section. Archived policies are kept, but marked as not current."""
    sections = []
    for path in sorted(POLICIES.rglob("*.md")):
        policy = path.relative_to(POLICIES).with_suffix("").as_posix()
        head, *parts = re.split(r"^## ", path.read_text(), flags=re.MULTILINE)
        title = head.splitlines()[0].removeprefix("# ").strip()
        for part in parts:
            section, _, text = part.partition("\n")
            sections.append({"id": f"{policy}#{section.strip()}", "policy": policy, "section": section.strip(),
                             "title": title, "text": text.strip(), "current": not policy.startswith("archive/")})
    return sections


@cache
def _index():
    client = chromadb.EphemeralClient(Settings(anonymized_telemetry=False))
    collection = client.get_or_create_collection("policies", metadata={"hnsw:space": "cosine"})
    sections = load_sections()
    collection.upsert(ids=[s["id"] for s in sections],
                      documents=[f"{s['title']}: {s['section']}\n{s['text']}" for s in sections],
                      metadatas=[{"current": s["current"]} for s in sections])
    return collection, {s["id"]: s for s in sections}


def retrieve(question, k=4, current_only=True):
    """The k closest sections. k=0 skips the search and gives every current section, in policy order."""
    if k == 0:
        return [s for s in load_sections() if s["current"]]
    collection, by_id = _index()
    found = collection.query(query_texts=[question], n_results=k, where={"current": True} if current_only else None)
    return [by_id[i] for i in found["ids"][0]]


def add_same_policy(sections, at_least=2):
    """When several sections come from one policy, add the rest of that policy, so its limits are not missed."""
    count = Counter(s["policy"] for s in sections)
    found = {s["id"] for s in sections}
    return sections + [s for s in load_sections() if s["current"] and count[s["policy"]] >= at_least and s["id"] not in found]
