"""Draft codes for the 150-incident kit: two models code independently with instructions v2.
Usage: python r11_code_150.py PROVIDER MODEL. Earlier rules (v2), kept for the rule-sensitivity comparison."""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import r10_llm_pilot as m
from common import HERE, load_core, load_text, slugs

DIR = HERE / "kit150"
CODES = ["documented", "mixed", "documented_absence", "not_documented", "out_of_scope"]
NEED = set(CODES[:3])
ITEM = {"type": "object", "properties": {"quote": {"type": "string"}, "reason": {"type": "string"}, "code": {"type": "string", "enum": CODES}}, "required": ["quote", "reason", "code"], "additionalProperties": False}
m.CODES = CODES
m.SCHEMA = {"type": "object", "properties": {k: ITEM for k in m.KEYS}, "required": m.KEYS, "additionalProperties": False}

def inputs():
    """Text exactly as shown to the development coders: title, organisations, description, first 30,000 characters of the reports."""
    c, t = load_core().set_index("Incident_ID"), load_text(); d = {}
    for i in pd.read_csv(DIR / "sample.csv").Incident_ID:
        org = lambda k: ", ".join(slugs(c[k][i])) or "not named"
        d[int(i)] = f"TITLE: {c.title[i]}\nDEPLOYER: {org('Alleged deployer of AI system')}\nDEVELOPER: {org('Alleged developer of AI system')}\nDESCRIPTION: {c.description[i]}\nREPORTS:\n{str(t.report_text[i])[:30000]}"
    return d

if __name__ == "__main__":
    provider, model = sys.argv[1:3]
    T = inputs(); f = DIR / f"{provider}__{model}.jsonl"; system = (DIR / "instructions_v2.md").read_text()
    done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set()
    def one(i):
        a, version, usage = m.ask(provider, model, system, T[i]); nt = m.norm(T[i])
        for k in m.KEYS:
            q = m.norm(a[k]["quote"]); a[k]["verified"] = a[k]["code"] not in NEED or (len(q.split()) >= 3 and q in nt)
        return {"id": i, "model": version, "usage": usage, "codes": a}
    failed = []
    with ThreadPoolExecutor(5) as ex, f.open("a") as h:
        for i, job in [(i, ex.submit(one, i)) for i in T if i not in done]:
            try: h.write(json.dumps(job.result(), ensure_ascii=False) + "\n"); h.flush()
            except Exception as e: failed.append((i, str(e)[:200]))
    R = [json.loads(l) for l in f.open()]
    print(f.name, len(R), "failed", failed, "| input", sum(r["usage"]["input_tokens"] for r in R), "output", sum(r["usage"]["output_tokens"] for r in R))
