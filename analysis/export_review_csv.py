"""Write the two models' answers side by side as CSV files for human review (UTF-8 with BOM, so Excel shows quotation marks correctly).
  out/review_evidence_codes.csv   one row per incident and mechanism (480 x 9)
  out/review_detection.csv        one row per incident: who first found the problem (RQ3)"""
import json
import pandas as pd
import r10_llm_pilot as m
from common import HERE, OUT, load_core
P = {"documented", "mixed"}
FILES = {"gpt": "openai__gpt-6.2-sol.jsonl", "claude": "anthropic__claude-sonnet-5-6.jsonl"}
read = lambda d, f: {(x := json.loads(l))["id"]: x for l in open(HERE / d / f)}
title = load_core().set_index("Incident_ID").title

E = {k: read("final480", f) for k, f in FILES.items()}; rows = []
for i in E["gpt"]:
    for k in m.KEYS:
        r = {"Incident_ID": i, "title": title[i], "mechanism": k}
        for mod in FILES:
            e = E[mod][i]["codes"][k]
            r.update({f"{mod}_code": e["code"], f"{mod}_passage": e["quote"], f"{mod}_reason": e["reason"], f"{mod}_passage_found": e["verified"]})
        pos = [E[mod][i]["codes"][k]["code"] in P and E[mod][i]["codes"][k]["verified"] for mod in FILES]
        r.update(both_models_evidence=all(pos), models_agree=pos[0] == pos[1]); rows.append(r)
pd.DataFrame(rows).to_csv(OUT / "review_evidence_codes.csv", index=False, encoding="utf-8-sig")

D = {k: read("detection", f) for k, f in FILES.items()}; rows = []
for i in E["gpt"]:
    r = {"Incident_ID": i, "title": title[i]}
    for mod in FILES:
        d = D[mod][i]["detection"]
        r.update({f"{mod}_source": d["source"], f"{mod}_external_type": d["external_type"], f"{mod}_passage": d["quote"], f"{mod}_reason": d["reason"], f"{mod}_passage_found": d["verified"]})
    s = [r[f"{mod}_source"] if r[f"{mod}_passage_found"] else "unclear" for mod in FILES]
    r["primary_label"] = s[0] if s[0] == s[1] and s[0] in ("internal", "external") else "excluded"; rows.append(r)
pd.DataFrame(rows).to_csv(OUT / "review_detection.csv", index=False, encoding="utf-8-sig")
print("written: out/review_evidence_codes.csv, out/review_detection.csv")
