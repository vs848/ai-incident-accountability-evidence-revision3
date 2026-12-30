"""Paths and shared helpers. All paths are relative to this file."""
from pathlib import Path
import os, re
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SNAPSHOT = Path(os.environ.get("AIID_SNAPSHOT", HERE.parent / "snapshot"))
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

INDICATORS = {
    "monitoring": ("Post-deployment monitoring", "EU AI Act Art. 72; NIST MANAGE 4.1"),
    "authority_report": ("Serious-incident report to an authority", "EU AI Act Art. 73"),
    "response": ("Risk response and recovery", "NIST MANAGE 2.3"),
    "withdrawal": ("Disengagement or deactivation", "NIST MANAGE 2.4"),
    "communication": ("Communication of incidents and errors", "NIST MANAGE 4.3"),
    "accountability": ("Accountability structures", "NIST GOVERN 2"),
    "art22": ("Automated-decision safeguards", "GDPR Art. 22"),
    "art33": ("Personal-data breach notification", "GDPR Arts. 33-34"),
    "art35": ("Data-protection impact assessment", "GDPR Art. 35"),
}

def load_core():
    return pd.read_csv(DATA / "core_sample_480.csv")

def load_text():
    """Report text rebuilt from the AIID snapshot by build_report_text.py (not distributed: publishers' copyright)."""
    f = DATA / "report_text.csv"
    if not f.exists(): raise SystemExit("data/report_text.csv is missing. Run: python analysis/build_report_text.py")
    return pd.read_csv(f, low_memory=False).set_index("Incident_ID")

def slugs(value):
    names = re.findall(r'"([^"]+)"', str(value))
    names = [s.replace("-", " ") for s in names if not s.startswith("unknown")]
    return [n for n in names if len(n) > 2]
