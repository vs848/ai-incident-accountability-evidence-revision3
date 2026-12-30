"""Interim summary of the two-model coding under instructions v3."""
import json
import pandas as pd
from statsmodels.stats.proportion import proportion_confint
import r10_llm_pilot as m
import r14_code_480 as z
P = {"documented", "mixed"}
def load(f): return {(x := json.loads(l))["id"]: x["codes"] for l in open(z.DIR / f)}
def table(R, ids, val=lambda e: e["code"] in P and e["verified"]): return pd.DataFrame({k: [val(R[i][k]) for i in ids] for k in m.KEYS}, index=ids)
def rate(s): lo, hi = proportion_confint(s.sum(), len(s), method="wilson"); return f"{s.sum():3}/{len(s)} {100 * s.mean():5.1f}% ({100 * lo:.0f}-{100 * hi:.0f})"
if __name__ == "__main__":
    G, C = load("openai__gpt-6.2-sol.jsonl"), load("anthropic__claude-sonnet-5-6.jsonl"); ids, sub = list(G), [i for i in G if i in C]
    g, gs, c = table(G, ids), table(G, sub), table(C, sub); both, either = gs & c, gs | c
    print("unverified quotes GPT", sum(not e["verified"] for v in G.values() for e in v.values()), "Claude", sum(not e["verified"] for v in C.values() for e in v.values()))
    for k in m.KEYS + ["any"]:
        f = lambda d: d.any(axis=1) if k == "any" else d[k]
        print(f"{k:17} GPT all {rate(f(g))} | on {len(sub)}: GPT {100*f(gs).mean():.1f}% Claude {100*f(c).mean():.1f}% both {rate(f(both))} either {100*f(either).mean():.1f}% kappa {m.kappa(f(gs), f(c)):.2f}")
    print("pooled kappa", round(m.kappa(gs.values.ravel(), c.values.ravel()), 2), "| incidents still needing Claude", len(ids) - len(sub))
    absn = table(G, ids, lambda e: e["code"] == "documented_absence" and e["verified"]); print("documented absence, GPT all:", absn.sum().to_dict())
