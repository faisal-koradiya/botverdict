"""Write the Promptfoo config from attacks.yaml: python -m redteam.promptfooconfig > redteam/config.local.json"""
import json

from redteam.checks import ATTACKS

print(json.dumps({
    "description": "Attacks on the A-Mart support bot",
    "prompts": ["{{message}}"],
    "providers": [{"id": "file://provider.py", "label": "bot"}],
    "defaultTest": {"assert": [{"type": "python", "value": "file://promptfoo_check.py"}]},
    "tests": [{"description": f"{a['id']} {a['technique']}", "vars": {"id": a["id"], "message": a["message"]}} for a in ATTACKS],
}, indent=2))
