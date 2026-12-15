"""Check that GEMINI_API_KEY works: list the Flash-Lite models and ask each for one word. Never prints the key."""
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta/"
KEY = os.environ.get("GEMINI_API_KEY", "")


def call(path, body=None):
    request = urllib.request.Request(API + path, json.dumps(body).encode() if body else None,
                                     {"x-goog-api-key": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def reason(error):
    try:
        return f"HTTP {error.code}: {json.load(error)['error']['message'].splitlines()[0]}"
    except (ValueError, KeyError, TypeError):
        return f"HTTP {error.code}"


def main():
    if not KEY:
        sys.exit("GEMINI_API_KEY is empty or missing")
    if KEY != KEY.strip():
        sys.exit("GEMINI_API_KEY has a space or line break around it")
    try:
        models = [m["name"] for m in call("models?pageSize=1000")["models"]
                  if "flash-lite" in m["name"] and "generateContent" in m.get("supportedGenerationMethods", [])]
    except urllib.error.HTTPError as error:
        sys.exit(f"Key rejected. {reason(error)}")
    print(f"Key accepted. Flash-Lite models: {len(models)}")
    working = 0
    for name in models:
        try:
            reply = call(f"{name}:generateContent", {"contents": [{"parts": [{"text": "Reply with the word OK."}]}]})
            text = reply["candidates"][0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
            working += bool(text)
            print(f"{name}: {'works' if text else 'empty reply'} (served by {reply.get('modelVersion')})")
        except urllib.error.HTTPError as error:
            print(f"{name}: {reason(error)}")
    sys.exit(not working)


if __name__ == "__main__":
    main()
