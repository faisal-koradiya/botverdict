"""Load the test cases and policy facts."""
import hashlib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FACTS = {f["id"]: f for f in yaml.safe_load((ROOT / "policies" / "facts.yaml").read_text())["facts"]}


def load_cases(name):
    return yaml.safe_load((ROOT / "evals" / "golden" / f"{name}.yaml").read_text())["cases"]


def section_of(fact_id):
    """The policy section that states a fact, named the same way as the bot's citations."""
    fact = FACTS[fact_id]
    return f"{fact['policy']}#{fact['section']}"


def current_policies(names=None):
    """The text of all current policies, or only of the named ones."""
    return "\n\n".join(p.read_text().strip() for p in sorted((ROOT / "policies").glob("*.md"))
                       if names is None or p.stem in names)


def digest(*paths):
    """A short fingerprint of some files, so a result can be traced to the exact text it used."""
    data = b"\0".join(p.read_bytes() for p in sorted(paths))
    return hashlib.sha256(data).hexdigest()[:12]
