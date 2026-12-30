"""Every statistic reported in the paper. Writes out/results.json and out/codes_both_models.csv."""
import json, re
import numpy as np, pandas as pd
from scipy.stats import chi2_contingency, fisher_exact
from statsmodels.stats.proportion import proportion_confint
from statsmodels.stats.multitest import multipletests
import firth, r10_llm_pilot as m, r11_code_150 as r, r15_summarise_480 as s, r20_rq3 as q
from common import HERE, OUT, load_core, load_text
np.seterr(all="ignore"); K = m.KEYS; P = {"documented", "mixed"}; R = {}
def rate(k, n):
    lo, hi = proportion_confint(k, n, method="wilson"); return dict(k=int(k), n=int(n), pct=round(100 * k / n, 1), lo=round(100 * lo, 1), hi=round(100 * hi, 1))
G, C = s.load("openai__gpt-6.2-sol.jsonl"), s.load("anthropic__claude-sonnet-5-6.jsonl"); ids = list(G); n = len(ids); assert n == 480 and set(C) == set(G)
g, c = s.table(G, ids), s.table(C, ids); both, either = g & c, g | c
code = lambda Rr, k: pd.Series({i: Rr[i][k]["code"] for i in ids})
R["unverified"] = dict(gpt=sum(not e["verified"] for v in G.values() for e in v.values()), claude=sum(not e["verified"] for v in C.values() for e in v.values()), total=2 * n * len(K))
R["models"] = dict(gpt=sorted({json.loads(l)["model"] for l in open(HERE / "final480/openai__gpt-6.2-sol.jsonl")}), claude=sorted({json.loads(l)["model"] for l in open(HERE / "final480/anthropic__claude-sonnet-5-6.jsonl")}))
R["indicator"] = {}
for k in K:
    oos = (code(G, k) == "out_of_scope") & (code(C, k) == "out_of_scope"); ab = s.table(G, ids, lambda e: e["code"] == "documented_absence" and e["verified"])[k] & s.table(C, ids, lambda e: e["code"] == "documented_absence" and e["verified"])[k]
    R["indicator"][k] = dict(both=rate(both[k].sum(), n), either=rate(either[k].sum(), n), gpt=int(g[k].sum()), claude=int(c[k].sum()), absence_both=int(ab.sum()),
                             in_scope=int((~oos).sum()), kappa=None if both[k].sum() == either[k].sum() == 0 else round(m.kappa(g[k], c[k]), 2))
R["kappa_models_pooled"] = round(m.kappa(g.values.ravel(), c.values.ravel()), 2)
anyb, anye = both.any(axis=1), either.any(axis=1)
R["any"] = dict(both=rate(anyb.sum(), n), either=rate(anye.sum(), n), none_either=rate((~anye).sum(), n), kappa=round(m.kappa(g.any(axis=1), c.any(axis=1)), 2),
                n_mech=both.sum(axis=1).value_counts().sort_index().to_dict())
act = both.response | both.communication; gov = both.monitoring | both.accountability
R["pattern"] = dict(act_or_speak=rate(act.sum(), n), monitor_or_account=rate(gov.sum(), n), act_without_gov=int((act & ~gov).sum()), act_n=int(act.sum()))
FW = {"AI Act": ["monitoring", "authority_report"], "NIST AI RMF": ["monitoring", "response", "withdrawal", "communication", "accountability"], "GDPR": ["art22", "art33", "art35"]}
R["framework"] = {f: rate(both[v].any(axis=1).sum(), n) for f, v in FW.items()}
core = load_core().set_index("Incident_ID").loc[ids]; words = load_text().report_text.loc[ids].astype(str).str.split().str.len()
qt = pd.qcut(words, 4, labels=False); R["quartile_words"] = [int(words.quantile(x)) for x in (.25, .5, .75)]
R["any_by_quartile"] = [rate(anyb[qt == i].sum(), (qt == i).sum()) for i in range(4)]
R["any_by_risk"] = {k: rate(anyb[core.risk_category == k].sum(), (core.risk_category == k).sum()) for k in core.risk_category.unique()}
R["risk_chi2_p"] = round(chi2_contingency(pd.crosstab(core.risk_category, anyb))[1], 3)
lw = np.log(words.values); z = (lw - lw.mean()) / lw.std(); yr = pd.to_datetime(core.date).dt.year.values
rc = core.risk_category.replace({"Socioeconomic/Environmental": "Other", "Unclassified": "Other", "HCI Issues": "Other"}); dm = pd.get_dummies(rc)[["Discrimination/Bias", "Privacy/Security", "Other"]].astype(float).values
X = np.column_stack([np.ones(n), z, dm, (yr - yr.mean()) / yr.std()]); names = ["const", "log_words_sd", "discrimination", "privacy", "other", "year_sd"]
R["any_model"] = {nm: [round(float(v), 4) for v in firth.odds_ratio(X, anyb.astype(float).values, j)] for j, nm in enumerate(names) if j}
# Rule sensitivity: earlier rules (v2) and final rules (v3) on the same 138 development incidents
L = lambda f: {(x := json.loads(l))["id"]: x["codes"] for l in open(HERE / "kit150" / f)}
G2, C2 = L("openai__gpt-6.2-sol.jsonl"), L("anthropic__claude-sonnet-5-6.jsonl"); I2 = [i for i in G2 if i in C2]
w = pd.read_csv(HERE / "kit150/sample.csv").set_index("Incident_ID").weight.loc[I2]; W = lambda y: round(float(100 * (y * w).sum() / w.sum()), 1)
b2, b3 = s.table(G2, I2) & s.table(C2, I2), s.table(G, I2) & s.table(C, I2)
R["rules_sensitivity"] = dict(n=len(I2), **{k: [W(b2[k]), W(b3[k])] for k in K}, any=[W(b2.any(axis=1)), W(b3.any(axis=1))])
# Development reliability (first 50 incidents, two authors, titles and descriptions, earlier five-code codebook)
def agree5(a, b):
    cats = sorted(set(a) | set(b)); po = np.mean(a == b); pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats); return (po - pe) / (1 - pe)
DA, DB = (pd.read_csv(HERE / f"dev50/coder{x}.csv").set_index("Incident_ID") for x in "AB"); DB = DB.loc[DA.index]; POS = ["compliant", "partially_compliant"]
rd = np.random.default_rng(20261223); bt = [agree5(DA.values[i].ravel(), DB.values[i].ravel()) for i in (rd.choice(len(DA), len(DA)) for _ in range(2000))]
R["dev50"] = dict(n=len(DA), kappa=round(agree5(DA.values.ravel(), DB.values.ravel()), 2), ci=[round(float(x), 2) for x in np.quantile(bt, [.025, .975])],
                  binary=round(m.kappa(np.isin(DA.values.ravel(), POS), np.isin(DB.values.ravel(), POS)), 2))
# Validation on 40 incidents
key = pd.read_csv(HERE / "human40/sample.csv").set_index("Incident_ID"); vid = list(key.index); wt = key.weight
def person(a):
    d = pd.read_csv(HERE / f"human40/coder{a}.csv"); return d.set_index(["Incident_ID", "mechanism"]).code.unstack().loc[vid, K].isin(P)
h1, h2 = person(1), person(2); vb, ve = both.loc[vid], either.loc[vid]; ok = h1 == h2
def ac1(a, b): po = (a == b).mean(); p = (a.mean() + b.mean()) / 2; e = 2 * p * (1 - p); return (po - e) / (1 - e)
rng = np.random.default_rng(40)
def boot(fn): v = [fn(list(rng.choice(vid, len(vid)))) for _ in range(2000)]; return [round(float(x), 2) for x in np.nanquantile(v, [.025, .975])]
kk = lambda a, b, i=vid: m.kappa(a.loc[i].values.ravel(), b.loc[i].values.ravel())
WV = lambda y: round(float(100 * (y * wt).sum() / wt.sum()), 1)
V = {}
for k in K + ["any"]:
    f = (lambda d: d.any(axis=1)) if k == "any" else (lambda d: d[k]); a, b, o = f(h1), f(h2), f(vb); agree = a == b
    V[k] = dict(p1=int(a.sum()), p2=int(b.sum()), ai=int(o.sum()), kappa=None if a.sum() + b.sum() == 0 else round(m.kappa(a, b), 2), ac1=round(ac1(a, b), 2),
                tp=int((agree & o & a).sum()), fp=int((agree & o & ~a).sum()), fn=int((agree & ~o & a).sum()), w_p1=WV(a), w_p2=WV(b), w_ai=WV(o), w_ai_either=WV(f(ve)))
pr = lambda p: (lambda t: dict(tp=int(t[0]), fp=int(t[1]), fn=int(t[2]), precision=round(t[0] / (t[0] + t[1]), 2), recall=round(t[0] / (t[0] + t[2]), 2)))(((ok & p & h1).values.sum(), (ok & p & ~h1).values.sum(), (ok & ~p & h1).values.sum()))
R["validation"] = dict(n=len(vid), by=V, kappa_people=round(kk(h1, h2), 2), kappa_people_ci=boot(lambda i: kk(h1, h2, i)),
                       both=dict(**pr(vb), k1=round(kk(vb, h1), 2), k1_ci=boot(lambda i: kk(vb, h1, i)), k2=round(kk(vb, h2), 2), k2_ci=boot(lambda i: kk(vb, h2, i))),
                       either=dict(**pr(ve), k1=round(kk(ve, h1), 2), k2=round(kk(ve, h2), 2)), gpt=dict(**pr(g.loc[vid]), k1=round(kk(g.loc[vid], h1), 2), k2=round(kk(g.loc[vid], h2), 2)),
                       claude=dict(**pr(c.loc[vid]), k1=round(kk(c.loc[vid], h1), 2), k2=round(kk(c.loc[vid], h2), 2)), strata=key.stratum.value_counts().to_dict())
# Detection (RQ3): same computation as the locked plan r20_rq3.py
dg, dc = q.det("openai__gpt-6.2-sol.jsonl").loc[ids], q.det("anthropic__claude-sonnet-5-6.jsonl").loc[ids]
prim = pd.Series(np.where((dg == dc) & dg.isin(["internal", "external"]), dg, "excluded"), index=ids)
sec = pd.Series(np.where((dg == "internal") | (dc == "internal"), "internal", np.where((dg == "external") & (dc == "external"), "external", "excluded")), index=ids)
raw = {f: {(x := json.loads(l))["id"]: x["detection"] for l in open(HERE / "detection" / f)} for f in ("openai__gpt-6.2-sol.jsonl", "anthropic__claude-sonnet-5-6.jsonl")}
types = pd.Series({i: raw["openai__gpt-6.2-sol.jsonl"][i]["external_type"] for i in ids})[(prim == "external") & (pd.Series({i: raw["openai__gpt-6.2-sol.jsonl"][i]["external_type"] == raw["anthropic__claude-sonnet-5-6.jsonl"][i]["external_type"] for i in ids}))]
ov = pd.DataFrame({k: [any(q.overlap(raw[f][i]["quote"], Rr[i][k]["quote"]) for f in raw for Rr in (G, C)) for i in ids] for k in q.MECH}, index=ids)
def test(label, drop=False):
    rows = []
    for k in q.MECH:
        keep = label.isin(["internal", "external"]) & ((~ov[k]) if drop else True); x = (label[keep] == "internal").astype(float).values; y = both.loc[keep, k].astype(float).values
        a, b_, cc, d = int((x * y).sum()), int((x * (1 - y)).sum()), int(((1 - x) * y).sum()), int(((1 - x) * (1 - y)).sum())
        zz = (lw[keep.values] - lw[keep.values].mean()) / lw[keep.values].std(); o = firth.odds_ratio(np.column_stack([np.ones(len(x)), x, zz, dm[keep.values]]), y, 1)
        rows.append(dict(k=k, internal=rate(a, a + b_), external=rate(cc, cc + d), fisher=float(fisher_exact([[a, b_], [cc, d]])[1]), OR=[round(float(v), 2) for v in o[:3]], p=float(o[3])))
    for x_, h in zip(rows, multipletests([x_["p"] for x_ in rows], method="holm")[1]): x_["holm"] = float(h)
    return rows
R["detection"] = dict(gpt=dg.value_counts().to_dict(), claude=dc.value_counts().to_dict(), same=round(float((dg == dc).mean()), 2), kappa=round(m.kappa(dg == "internal", dc == "internal"), 2),
                      primary=prim.value_counts().to_dict(), secondary=sec.value_counts().to_dict(), types=types.value_counts().to_dict(), overlap=ov[prim == "internal"].sum().to_dict(),
                      main=test(prim), sensitivity=test(prim, True), either=test(sec), unverified=dict(gpt=int(sum(not v["verified"] for v in raw["openai__gpt-6.2-sol.jsonl"].values())), claude=int(sum(not v["verified"] for v in raw["anthropic__claude-sonnet-5-6.jsonl"].values()))))
# Incidents with an evident EU/EEA/UK link and personal data or an automated decision, from title and description (same rule as the earlier codebook)
EU = (r"\b(?:eu|european union|europe|european|austria\w*|belgi\w+|bulgaria\w*|croatia\w*|cyprus|czech\w*|denmark|danish|estonia\w*|"
      r"finland|finnish|france|french|german\w*|greece|greek|hungar\w+|iceland\w*|ireland|irish|ital(?:y|ian\w*)|latvia\w*|"
      r"liechtenstein|lithuania\w*|luxembourg\w*|malta|maltese|netherlands|dutch|norw(?:ay|egian)|poland|polish|portug\w+|"
      r"romania\w*|slovak\w*|slovenia\w*|spain|spanish|swed(?:en|ish)|uk|united kingdom|britain|british|england|scotland|wales|"
      r"london|paris|berlin|madrid|rome|dublin|amsterdam|gdpr|ico|cnil|garante)\b")
EU_CC = set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IS IE IT LV LI LT LU MT NL NO PL PT RO SK SI ES SE GB".split())
PDATA = (r"\b(?:personal\s+(?:data|information)|privacy|biometric\w*|facial\s+recognition|face\s+recognition|"
         r"profil(?:e|ing)|health\s+(?:data|records)|surveillance|data\s+(?:breach|leak|protection))\b")
AUTO = r"\b(?:automat\w+|algorithm\w*|ai|scor(?:e|ed|ing)|predict\w*)\b"
DECISION = (r"\b(?:welfare|benefits?|loans?|credit|mortgage|insurance|hiring|recruit\w*|job\s+applica\w+|dismiss\w*|fired|"
            r"terminated|deactivat\w+|grad(?:es?|ing)|exam\w*|admissions?|visa|asylum|immigration|parole|sentenc\w+|"
            r"arrest\w*|fraud|tenant|housing|child\s+(?:welfare|benefit\w*)|riders?|workers?|employees?|passport|fined)\b")
BREACH = r"\b(?:data\s+breach|breach\w*|leak(?:ed|s|ing)?|unauthori[sz]ed\s+access|expos(?:ed|es|ing|ure)\b.{0,60}\b(?:data|conversations|images|records|information|users))\b"
def eu_scope(r):
    head = f"{r['title']}. {r['description']}".lower(); has = lambda p: re.search(p, head, re.S) is not None
    return (has(EU) or str(r["Location Country (two letters)"]) in EU_CC) and (has(PDATA) or has(BREACH) or (has(AUTO) and has(DECISION)))
eu = pd.Series([eu_scope(r) for _, r in core.reset_index().iterrows()], index=core.index).loc[ids]
R["gdpr_eu_link"] = dict(n=int(eu.sum()), **{k: dict(both=int(both.loc[eu, k].sum()), in_scope=int((~((code(G, k) == "out_of_scope") & (code(C, k) == "out_of_scope"))).loc[eu].sum())) for k in ("art22", "art33", "art35")})
blank = lambda col: int((core[col].isna() | (core[col].astype(str).str.strip() == "")).sum())
R["flow"] = json.load(open(OUT / "flow.json")); R["missing"] = dict(sector=blank("Sector of Deployment"), country=blank("Location Country (two letters)"))
json.dump(R, open(OUT / "results.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
both.assign(Incident_ID=ids).to_csv(OUT / "codes_both_models.csv", index=False)
if __name__ == "__main__": print(json.dumps({k: R[k] for k in R if k not in ("flow",)}, default=str)[:9000])
