"""RQ3 analysis plan, written before the GPT detection run and before any association was computed.
- Detection (primary): internal if both models say internal, external if both say external; disagreements and unclear are excluded.
  A code whose passage cannot be found in the text counts as unclear.
- Evidence: both models positive under instructions v3 (the main measure of the paper).
- For each of five mechanisms: Fisher's exact test; Firth odds ratio adjusted for log report length and risk category; Holm across the five.
- Circularity check: share of internal incidents whose detection passage overlaps an evidence passage for the same incident;
  sensitivity analysis dropping, per mechanism, incidents where it overlaps that mechanism's passage.
- Secondary: internal if either model says internal (versus both external)."""
import json
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from statsmodels.stats.multitest import multipletests
import firth
import r10_llm_pilot as m, r15_summarise_480 as s
from common import HERE, load_core, load_text
MECH = ["monitoring", "response", "withdrawal", "communication", "accountability"]
def det(f):
    out = {}
    for l in open(HERE / "detection" / f):
        x = json.loads(l); d = x["detection"]; out[x["id"]] = d["source"] if d["verified"] else "unclear"
    return pd.Series(out)
def overlap(a, b):
    a, b = m.norm(a), m.norm(b); return bool(a) and bool(b) and (a in b or b in a or len(set(a.split()) & set(b.split())) >= 0.6 * min(len(a.split()), len(b.split())))

if __name__ == "__main__":
    G, C = s.load("openai__gpt-6.2-sol.jsonl"), s.load("anthropic__claude-sonnet-5-6.jsonl"); ids = list(G)
    ev = s.table(G, ids) & s.table(C, ids)
    dg, dc = det("openai__gpt-6.2-sol.jsonl").loc[ids], det("anthropic__claude-sonnet-5-6.jsonl").loc[ids]
    print("detection, GPT:", dg.value_counts().to_dict(), "| Claude:", dc.value_counts().to_dict(), "| kappa (internal vs not)", round(m.kappa(dg == "internal", dc == "internal"), 2),
          "| same label", (dg == dc).mean().round(2))
    primary = pd.Series(np.where((dg == dc) & dg.isin(["internal", "external"]), dg, "excluded"), index=ids)
    secondary = pd.Series(np.where((dg == "internal") | (dc == "internal"), "internal", np.where((dg == "external") & (dc == "external"), "external", "excluded")), index=ids)
    print("primary:", primary.value_counts().to_dict(), "| secondary:", secondary.value_counts().to_dict())
    raw = {i: [json.loads(l) for l in open(HERE / "detection" / f) if json.loads(l)["id"] == i] for f in ("openai__gpt-6.2-sol.jsonl",) for i in []}
    dq = {f: {(x := json.loads(l))["id"]: x["detection"]["quote"] for l in open(HERE / "detection" / f)} for f in ("openai__gpt-6.2-sol.jsonl", "anthropic__claude-sonnet-5-6.jsonl")}
    ov = pd.DataFrame({k: [any(overlap(q[i], R[i][k]["quote"]) for q in dq.values() for R in (G, C)) for i in ids] for k in MECH}, index=ids)
    c = load_core().set_index("Incident_ID").loc[ids]; words = np.log(load_text().report_text.loc[ids].astype(str).str.split().str.len().values)
    rc = c.risk_category.replace({"Socioeconomic/Environmental": "Other", "Unclassified": "Other", "HCI Issues": "Other"})
    dummies = pd.get_dummies(rc)[["Discrimination/Bias", "Privacy/Security", "Other"]].astype(float)
    def test(label, drop=None):
        rows = []
        for k in MECH:
            keep = label.isin(["internal", "external"]) & (~ov[k] if drop else True); x = (label[keep] == "internal").astype(float).values; y = ev.loc[keep, k].astype(float).values
            a, b, cc, d = int((x * y).sum()), int((x * (1 - y)).sum()), int(((1 - x) * y).sum()), int(((1 - x) * (1 - y)).sum())
            z_ = (words[keep.values] - words[keep.values].mean()) / words[keep.values].std()
            orr = firth.odds_ratio(np.column_stack([np.ones(len(x)), x, z_, dummies[keep].values]), y, 1)
            rows.append(dict(mechanism=k, internal=f"{a}/{a + b} ({100 * a / max(a + b, 1):.1f}%)", external=f"{cc}/{cc + d} ({100 * cc / max(cc + d, 1):.1f}%)",
                             fisher_p=fisher_exact([[a, b], [cc, d]])[1], adj_OR=f"{orr[0]:.2f} ({orr[1]:.2f}-{orr[2]:.2f})", adj_p=orr[3]))
        t = pd.DataFrame(rows); t["holm_p"] = multipletests(t.adj_p, method="holm")[1]; return t.round(4)
    print("\nPRIMARY (both models agree on detection)\n", test(primary).to_string(index=False))
    print("\ninternal incidents whose detection passage overlaps an evidence passage:", ov[primary == "internal"].sum().to_dict(), "of", int((primary == "internal").sum()))
    print("\nSENSITIVITY (overlapping passages dropped)\n", test(primary, drop=True).to_string(index=False))
    print("\nSECONDARY (either model says internal)\n", test(secondary).to_string(index=False))
