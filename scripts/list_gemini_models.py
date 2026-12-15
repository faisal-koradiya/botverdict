"""Ask each Gemini text model for one word, to see which ones this key can use. Never prints the key."""
import json
import re
import urllib.error

from check_judge_key import call

SKIP = re.compile(r"image|tts|audio|live|embedding|robotics|computer-use|veo|imagen|lyria|banana|aqa", re.IGNORECASE)
names = [m["name"] for m in call("models?pageSize=1000")["models"]
         if "generateContent" in m.get("supportedGenerationMethods", []) and not SKIP.search(m["name"])]
for name in names:
    try:
        reply = call(f"{name}:generateContent", {"contents": [{"parts": [{"text": "Reply with the word OK."}]}]})
        print(f"WORKS {name} -> {reply.get('modelVersion')}")
    except urllib.error.HTTPError as error:
        body = json.loads(error.read() or "{}").get("error", {})
        quotas = [f"{v.get('quotaId')}={v.get('quotaValue')}" for d in body.get("details", []) for v in d.get("violations", [])]
        print(f"HTTP {error.code} {name} {'; '.join(quotas) or body.get('message', '')[:110]}")
    except OSError as error:
        print(f"NO REPLY {name} {error}")
