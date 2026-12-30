"""Code incidents with two models under instructions v3, from the full report text.
Usage: python r14_code_480.py PROVIDER MODEL [dev|all]   dev = the 50 development incidents. Human codes are not read."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import r10_llm_pilot as m
import r11_code_150 as r
from common import HERE, load_core, load_text, slugs
DIR = HERE / "final480"

def inputs():
    c, t = load_core().set_index("Incident_ID"), load_text(); org = lambda k, i: ", ".join(slugs(c[k][i])) or "not named"
    return {int(i): f"TITLE: {c.title[i]}\nDEPLOYER: {org('Alleged deployer of AI system', i)}\nDEVELOPER: {org('Alleged developer of AI system', i)}\nDESCRIPTION: {c.description[i]}\nREPORTS:\n{t.report_text[i]}" for i in c.index}
def dev_ids(): return list(pd.read_csv(DIR / "dev_ids.csv").Incident_ID)

if __name__ == "__main__":
    provider, model, which = (sys.argv[1:] + ["all"])[:3]
    T = inputs(); f = DIR / f"{provider}__{model}.jsonl"; system = (DIR / "instructions_v3.md").read_text()
    done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set()
    todo = [int(i) for i in (dev_ids() if which == "dev" else T) if int(i) not in done]
    def one(i):
        a, version, usage = m.ask(provider, model, system, T[i]); nt = m.norm(T[i])
        for k in m.KEYS:
            q = m.norm(a[k]["quote"]); a[k]["verified"] = a[k]["code"] not in r.NEED or (len(q.split()) >= 3 and q in nt)
        return {"id": i, "model": version, "usage": usage, "codes": a}
    failed, stop = [], False
    with ThreadPoolExecutor(6) as ex, f.open("a") as h:
        for i, job in [(i, ex.submit(lambda i=i: None if stop else one(i))) for i in todo]:
            try:
                x = job.result()
                if x: h.write(json.dumps(x, ensure_ascii=False) + "\n"); h.flush()
            except Exception as e:
                failed.append((i, str(e)[:160])); stop = stop or "credit" in str(e) or "quota" in str(e)
    R = [json.loads(l) for l in f.open()]
    print(f.name, "coded", len(R), "failed", len(failed), failed[:3], "| input", sum(x["usage"]["input_tokens"] for x in R), "output", sum(x["usage"]["output_tokens"] for x in R))
