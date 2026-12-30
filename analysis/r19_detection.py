"""Code who first found the problem, separately from the accountability codes. Neither model sees any accountability code.
Usage: python r19_detection.py PROVIDER MODEL [N]   (N = only the first N incidents, for a format check)"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import r10_llm_pilot as m
import r14_code_480 as z
from common import HERE
DIR = HERE / "detection"
TYPES = ["user_or_affected", "journalist_media", "researcher_or_ngo", "regulator_or_government", "court_or_legal", "other_company", "not_applicable"]
SCHEMA = {"type": "object", "properties": {"quote": {"type": "string"}, "reason": {"type": "string"}, "source": {"type": "string", "enum": ["internal", "external", "unclear"]},
          "external_type": {"type": "string", "enum": TYPES}}, "required": ["quote", "reason", "source", "external_type"], "additionalProperties": False}

def ask(provider, model, system, text):
    if provider == "openai":
        r = m.http(provider, "/responses", {"model": model, "instructions": system, "input": text, "store": False, "max_output_tokens": 4000,
                                            "text": {"format": {"type": "json_schema", "name": "detection", "schema": SCHEMA, "strict": True}}})
        if r.get("status") != "completed": raise RuntimeError(f"incomplete answer: {r.get('incomplete_details')}")
        out = "".join(c.get("text", "") for o in r["output"] if o["type"] == "message" for c in o["content"])
    else:
        r = m.http(provider, "/messages", {"model": model, "max_tokens": 4000, "system": system, "messages": [{"role": "user", "content": text}],
                                           "output_config": {"format": {"type": "json_schema", "schema": SCHEMA}}})
        if r.get("stop_reason") != "end_turn": raise RuntimeError(f"incomplete answer: {r.get('stop_reason')}")
        out = "".join(b.get("text", "") for b in r["content"] if b["type"] == "text")
    a = json.loads(out); assert a["source"] in ("internal", "external", "unclear") and a["external_type"] in TYPES
    return a, r["model"], r["usage"]

if __name__ == "__main__":
    provider, model = sys.argv[1:3]; limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    T = z.inputs(); system = (DIR / "instructions_detection.md").read_text(); f = DIR / f"{provider}__{model}.jsonl"
    done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set(); todo = [i for i in list(T)[:limit] if i not in done]
    def one(i):
        # Up to three attempts when a passage cannot be found in the text; a code still unverified counts as unclear in the analysis.
        for attempt in range(3):
            a, version, usage = ask(provider, model, system, T[i]); q = m.norm(a["quote"])
            a["verified"] = a["source"] == "unclear" or (len(q.split()) >= 3 and q in m.norm(T[i])); a["attempts"] = attempt + 1
            if a["verified"]: break
        return {"id": i, "model": version, "usage": usage, "detection": a}
    failed, stop = [], False
    with ThreadPoolExecutor(6) as ex, f.open("a") as h:
        for i, job in [(i, ex.submit(lambda i=i: None if stop else one(i))) for i in todo]:
            try:
                x = job.result()
                if x: h.write(json.dumps(x, ensure_ascii=False) + "\n"); h.flush()
            except Exception as e:
                failed.append((i, str(e)[:160])); stop = stop or "credit" in str(e) or "quota" in str(e)
    R = [json.loads(l) for l in f.open()]
    print(f.name, "coded", len(R), "failed", len(failed), failed[:2], "| input", sum(x["usage"]["input_tokens"] for x in R), "output", sum(x["usage"]["output_tokens"] for x in R))
