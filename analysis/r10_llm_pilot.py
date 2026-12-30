"""Shared helpers for calling the two models (the module keeps its original name because r20_rq3.py, whose hash is locked, imports it).

  python r10_llm_pilot.py setkey PROVIDER    save an API key in the macOS Keychain (typed input stays hidden)
  python r10_llm_pilot.py models             list models each API key can use

Keys are read from OPENAI_API_KEY / ANTHROPIC_API_KEY or the macOS Keychain (services ai-incident-openai and
ai-incident-anthropic). They are never printed or written to disk.
"""
import getpass, json, os, re, subprocess, sys, time, urllib.error, urllib.request
import numpy as np
from common import INDICATORS

KEYS = list(INDICATORS)
CODES = ["explicit", "implied", "mixed", "absence", "silent", "out_of_scope"]
POSITIVE, NEEDS_QUOTE = {"explicit", "implied", "mixed"}, {"explicit", "implied", "mixed", "absence"}
ITEM = {"type": "object", "properties": {"quote": {"type": "string"}, "code": {"type": "string", "enum": CODES}}, "required": ["quote", "code"], "additionalProperties": False}
SCHEMA = {"type": "object", "properties": {k: ITEM for k in KEYS}, "required": KEYS, "additionalProperties": False}
BASE = {"openai": "https://api.openai.com/v1", "anthropic": "https://api.anthropic.com/v1"}

def api_key(provider):
    k = os.environ.get(f"{provider.upper()}_API_KEY")
    if not k:
        r = subprocess.run(["security", "find-generic-password", "-s", f"ai-incident-{provider}", "-w"], capture_output=True, text=True)
        k = r.stdout.strip()
    if not k: sys.exit(f"No key found for {provider}.")
    return k

def save_key(provider, key):
    """The `security -w` prompt cuts keys at 128 characters, so pass the key through stdin instead."""
    assert provider in BASE and re.fullmatch(r"[A-Za-z0-9_-]{20,}", key), "That does not look like a complete API key."
    subprocess.run(["security", "-i"], input=f'add-generic-password -U -a "{getpass.getuser()}" -s ai-incident-{provider} -w "{key}"\n', text=True, capture_output=True, check=True)
    r = subprocess.run(["security", "find-generic-password", "-s", f"ai-incident-{provider}", "-w"], capture_output=True, text=True)
    assert r.stdout.strip() == key, "The key was not saved correctly."

def set_key(provider):
    key = getpass.getpass(f"Paste your {provider} API key and press Return (nothing will show): ").strip()
    save_key(provider, key); print(f"Saved, {len(key)} characters.")
    os.environ.pop(f"{provider.upper()}_API_KEY", None)
    try: http(provider, "/models"); print("Key accepted by", provider)
    except RuntimeError as e: print("Key rejected:", "invalid key" if "401" in str(e) else str(e)[:200])

def http(provider, path, body=None):
    h = {"Content-Type": "application/json"}
    if provider == "openai": h["Authorization"] = f"Bearer {api_key(provider)}"
    else: h.update({"x-api-key": api_key(provider), "anthropic-version": "2023-06-01"})
    for attempt in range(6):
        try:
            q = urllib.request.Request(BASE[provider] + path, data=None if body is None else json.dumps(body).encode(), headers=h)
            return json.load(urllib.request.urlopen(q, timeout=600))
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:500]
            if e.code not in (408, 409, 429, 500, 502, 503, 529) or attempt == 5 or "insufficient_quota" in msg: raise RuntimeError(f"{provider} {e.code}: {msg}")
        except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:  # OSError covers SSL and dropped connections
            if attempt == 5: raise RuntimeError(f"{provider}: {e}")
        time.sleep(2 ** attempt * 2)

def ask(provider, model, system, text):
    """Return (answer, model version reported by the API, token usage)."""
    if provider == "openai":
        r = http(provider, "/responses", {"model": model, "instructions": system, "input": text, "store": False, "max_output_tokens": 16000,
                                          "text": {"format": {"type": "json_schema", "name": "codes", "schema": SCHEMA, "strict": True}}})
        if r.get("status") != "completed": raise RuntimeError(f"incomplete answer: {r.get('incomplete_details')}")
        out = "".join(c.get("text", "") for o in r["output"] if o["type"] == "message" for c in o["content"])
    else:
        r = http(provider, "/messages", {"model": model, "max_tokens": 16000, "system": system, "messages": [{"role": "user", "content": text}],
                                         "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}})
        if r.get("stop_reason") != "end_turn": raise RuntimeError(f"incomplete answer: {r.get('stop_reason')}")
        out = "".join(b.get("text", "") for b in r["content"] if b["type"] == "text")
    a = json.loads(out)
    assert set(a) == set(KEYS) and all(a[k]["code"] in CODES for k in KEYS), "answer does not match the schema"
    return a, r["model"], r["usage"]

def norm(s):
    s = str(s).lower().translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-", "\u00a0": " "}))
    return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", s)).strip(" .,;:\"'")

def kappa(a, b):
    a, b = np.asarray(a, bool), np.asarray(b, bool); po = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "models":
        for p in BASE:
            try: print(p, sorted(m["id"] for m in http(p, "/models" + ("?limit=100" if p == "anthropic" else ""))["data"]))
            except (RuntimeError, SystemExit) as e: print(p, "unavailable:", e)
    elif cmd == "setkey": set_key(sys.argv[2])
    else: print(__doc__)
