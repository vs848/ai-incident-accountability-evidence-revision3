"""Rebuild the sample funnel from the public snapshot."""
import json
import pandas as pd
from common import OUT, SNAPSHOT, load_core

inc = pd.read_csv(SNAPSHOT / "incidents.csv")
mit = pd.read_csv(SNAPSHOT / "classifications_MIT.csv")
mit = mit[mit["Published"] == True].drop_duplicates("Incident ID").set_index("Incident ID")
inc["timing"] = inc["incident_id"].map(mit["Timing"])
inc["domain"] = inc["incident_id"].map(mit["Risk Domain"]).fillna("").str.lower()
inc["year"] = pd.to_datetime(inc["date"]).dt.year

flow = {"snapshot": len(inc), "snapshot_latest_incident": str(pd.to_datetime(inc["date"]).max().date())}
flow["excluded_pre_or_other_timing"] = int(inc["timing"].isin(["Pre-deployment", "Other"]).sum())
a = inc[~inc["timing"].isin(["Pre-deployment", "Other"])]
flow["post_or_unlabelled"] = len(a)
flow["excluded_pre2020"] = int((a["year"] < 2020).sum())
b = a[a["year"] >= 2020]
flow["window"] = len(b)
malicious = b["domain"].str.contains("malicious")
misinfo = b["domain"].str.contains("misinformation")
flow["excluded_malicious"], flow["excluded_misinformation"] = int(malicious.sum()), int(misinfo.sum())
c = b[~malicious & ~misinfo]
flow["domain_screened"] = len(c)
flow["domain_unlabelled_reviewed"] = int((c["domain"] == "").sum())
core = load_core()
assert set(core["Incident_ID"]) <= set(c["incident_id"])
excluded = c[~c["incident_id"].isin(core["Incident_ID"])]
flow["excluded_manual"] = len(excluded)
flow["excluded_manual_all_unlabelled"] = bool((excluded["domain"] == "").all())
flow["final"] = len(core)
flow["by_year"] = pd.to_datetime(core["date"]).dt.year.value_counts().sort_index().to_dict()
excluded[["incident_id", "date", "title"]].to_csv(OUT / "manually_excluded_88.csv", index=False)
json.dump(flow, open(OUT / "flow.json", "w"), indent=1, default=int)
print(json.dumps(flow, indent=1, default=int))
