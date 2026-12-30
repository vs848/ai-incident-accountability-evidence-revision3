"""Rebuild the report text the models read: the first ten reports of each incident, in AIID order, joined with ' ||| '.
Needs incidents.csv and reports.csv from the AIID snapshot in ../snapshot (or the folder in $AIID_SNAPSHOT)."""
import hashlib
import pandas as pd
from common import DATA, SNAPSHOT, load_core

def ids(v):
    v = str(v).strip()
    if v.startswith("[") and v.endswith("]"):
        try: return [int(x) for x in v.strip("[]").split(",") if x.strip()]
        except ValueError: return []
    return []

if __name__ == "__main__":
    inc = pd.read_csv(SNAPSHOT / "incidents.csv").set_index("incident_id")
    rep = pd.read_csv(SNAPSHOT / "reports.csv", low_memory=False)
    rep["report_number"] = pd.to_numeric(rep["report_number"], errors="coerce"); text = rep.set_index("report_number")["text"].to_dict()
    rows = []
    for i in load_core().Incident_ID:
        r = ids(inc.reports[i]); t = [str(text[x]) for x in r[:10] if x in text and pd.notna(text[x])]
        rows.append(dict(Incident_ID=i, report_text=" ||| ".join(t), n_reports=len(r)))
    d = pd.DataFrame(rows); d.to_csv(DATA / "report_text.csv", index=False)
    h = hashlib.sha256("\n".join(d.report_text).encode()).hexdigest()
    print(len(d), "incidents written to data/report_text.csv | sha256 of the text:", h)
    print("matches the text used in the paper" if h == open(DATA / "report_text.sha256").read().split()[0] else "WARNING: differs from the text used in the paper (different snapshot?)")
