"""Figures 1-6 of the paper, from out/results.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
R = json.load(open(OUT / "results.json")); F = R["flow"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "savefig.dpi": 300, "savefig.bbox": "tight"})
INK, BLUE, LIGHT, PURPLE, GREY = "#2D3E50", "#27508A", "#A9B7CC", "#6A4C93", "#C9CED6"
NAME = {"response": "Risk response and recovery\n(NIST MANAGE 2.3)", "communication": "Communication of the incident\n(NIST MANAGE 4.3)", "withdrawal": "Disengagement or deactivation\n(NIST MANAGE 2.4)",
        "accountability": "Accountability structures\n(NIST GOVERN 2)", "monitoring": "Post-deployment monitoring\n(AI Act Art. 72; NIST MANAGE 4.1)", "authority_report": "Report to an authority\n(AI Act Art. 73)",
        "art22": "Automated-decision safeguards\n(GDPR Art. 22)", "art33": "Breach notification\n(GDPR Arts. 33–34)", "art35": "Impact assessment\n(GDPR Art. 35)"}
def spines(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
def box(ax, x, y, w, h, t, fc="white", ec=INK, c=INK, **k):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", color=c, **k)

def arrow(ax, a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.3))

# Figure 1: sample flow
fig, ax = plt.subplots(figsize=(8.6, 7.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 9.4); ax.axis("off")
main = [f"AIID snapshot (latest incident:\n27 February 2026), n = {F['snapshot']:,}",
        f"Labeled post-deployment, or no timing label\nn = {F['post_or_unlabelled']:,}",
        f"Incident dated 1 January 2020 or later\nn = {F['window']:,}",
        f"Risk domain in scope, or no domain label\nn = {F['domain_screened']}",
        f"Final analytic sample\nn = {F['final']}"]
side = [f"Excluded by MIT timing label:\npre-deployment 23; other 8 (n = {F['excluded_pre_or_other_timing']})",
        f"Excluded: incident before 2020\n(n = {F['excluded_pre2020']})",
        f"Excluded by MIT risk domain: malicious use {F['excluded_malicious']};\nmisinformation {F['excluded_misinformation']} (n = {F['excluded_malicious'] + F['excluded_misinformation']})",
        f"Excluded on manual review of the {F['domain_unlabelled_reviewed']} incidents\nwithout a domain label (n = {F['excluded_manual']})"]
for i, t in enumerate(main):
    y = 8.2 - i * 1.95
    box(ax, 0.1, y, 4.7, 0.95, t, fc="#E9EEF6" if i in (0, 4) else "white", fontsize=9, fontweight="bold" if i in (0, 4) else "normal")
    if i < 4:
        arrow(ax, (2.45, y - 0.03), (2.45, y - 0.97)); arrow(ax, (2.45, y - 0.5), (5.2, y - 0.5))
        box(ax, 5.25, y - 0.95, 4.65, 0.9, side[i], ec="#8A94A3", fontsize=8.7)
fig.savefig(OUT / "fig1_flow.png"); plt.close(fig)

# Figure 2: evidence by mechanism
order = sorted(NAME, key=lambda k: R["indicator"][k]["both"]["pct"])
fig, ax = plt.subplots(figsize=(8.4, 5.0))
for y, k in enumerate(order):
    b, e = R["indicator"][k]["both"], R["indicator"][k]["either"]
    ax.barh(y, e["pct"], color=GREY, height=.62, label="At least one model" if y == 0 else None)
    ax.barh(y, b["pct"], color=BLUE, height=.62, label="Both models" if y == 0 else None)
    ax.errorbar(b["pct"], y, xerr=[[b["pct"] - b["lo"]], [b["hi"] - b["pct"]]], fmt="none", ecolor=INK, capsize=2.5, lw=1)
    ax.text(max(e["pct"], b["hi"]) + 1.2, y, f"{b['pct']:.1f}%  ({e['pct']:.1f}%)", va="center", fontsize=8.5, color=INK)
ax.set_yticks(range(len(order))); ax.set_yticklabels([NAME[k] for k in order], fontsize=8); ax.set_xlim(0, 62); ax.set_xlabel("Share of the 480 incidents (%)")
ax.legend(frameon=False, loc="lower right", fontsize=9); spines(ax); fig.savefig(OUT / "fig2_evidence.png"); plt.close(fig)
# Figure 3: validation
V = R["validation"]["by"]; ks = ["response", "communication", "withdrawal", "accountability", "monitoring", "authority_report"]
fig, ax = plt.subplots(figsize=(8.2, 3.9)); x = range(len(ks) + 1); lab = [NAME[k].split("\n")[0].replace("Risk response and recovery", "Response").replace("Communication of the incident", "Communication").replace("Disengagement or deactivation", "Withdrawal").replace("Accountability structures", "Accountability").replace("Post-deployment monitoring", "Monitoring").replace("Report to an authority", "Authority\nreport") for k in ks] + ["Any\nmechanism"]
for j, (f, col, nm, mk) in enumerate((("w_p1", "#8C7CBE", "Coder 1", "o"), ("w_p2", PURPLE, "Coder 2", "s"), ("w_ai", BLUE, "Both models", "D"))):
    ax.scatter([i + (j - 1) * .18 for i in x], [V[k][f] for k in ks + ["any"]], color=col, marker=mk, s=42, label=nm, zorder=3)
ax.set_xticks(list(x)); ax.set_xticklabels(lab, fontsize=8.5); ax.set_ylabel("Estimated share of incidents (%)"); ax.set_ylim(0, 80); ax.grid(axis="y", color="#EEE")
ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=9); spines(ax); fig.savefig(OUT / "fig3_validation.png"); plt.close(fig)
# Figure 4: coverage and risk
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.7), sharey=True, gridspec_kw=dict(width_ratios=[4, 5.4])); q = R["quartile_words"]
A = [(f"<{q[0]:,}", R["any_by_quartile"][0]), (f"{q[0]:,}–{q[1]:,}", R["any_by_quartile"][1]), (f"{q[1]:,}–{q[2]:,}", R["any_by_quartile"][2]), (f">{q[2]:,}", R["any_by_quartile"][3])]
nm = {"Safety/Failures": "Safety/\nfailures", "Discrimination/Bias": "Discrimi-\nnation", "Privacy/Security": "Privacy/\nsecurity", "HCI Issues": "Human–\ncomputer", "Unclassified": "No\nlabel"}
B = [(v, R["any_by_risk"][k]) for k, v in nm.items()]
for ax, D, xl, col in ((axs[0], A, "Words of report text (quartiles)", BLUE), (axs[1], B, "MIT risk domain", "#7C8FB0")):
    p = [d[1]["pct"] for d in D]; ax.bar(range(len(D)), p, .62, color=col)
    ax.errorbar(range(len(D)), p, yerr=[[a - d[1]["lo"] for a, d in zip(p, D)], [d[1]["hi"] - a for a, d in zip(p, D)]], fmt="none", ecolor=INK, capsize=3, lw=1)
    ax.set_xticks(range(len(D))); ax.set_xticklabels([f"{d[0]}\n(n = {d[1]['n']})" for d in D], fontsize=8); ax.set_xlabel(xl); spines(ax)
axs[0].set_ylabel("Incidents with evidence of at least\none mechanism, both models (%)"); fig.tight_layout(); fig.savefig(OUT / "fig4_coverage.png"); plt.close(fig)
# Figure 5: detection
D = R["detection"]; fig, axs = plt.subplots(1, 2, figsize=(10, 4.8), gridspec_kw=dict(width_ratios=[3.2, 5]))
T = D["types"]; parts = [("Internal", D["primary"]["internal"], BLUE), ("Users or affected people", T.get("user_or_affected", 0), "#B8A9D9"), ("Researchers or NGOs", T.get("researcher_or_ngo", 0), "#9C8CC9"),
                         ("Journalists", T.get("journalist_media", 0), "#8170B5"), ("Regulators or government", T.get("regulator_or_government", 0), PURPLE), ("Courts, lawyers, other firms", T.get("court_or_legal", 0) + T.get("other_company", 0), "#4B2E83"),
                         ("External, type differs between models", D["primary"]["external"] - sum(T.values()), "#D6D0E6"), ("Unclear or models disagree", D["primary"]["excluded"], GREY)]
left = 0
for lb, v, col in parts:
    axs[0].barh(0, v, left=left, color=col, edgecolor="white", label=f"{lb} ({v})"); left += v
axs[0].set_xlim(0, 480); axs[0].set_yticks([]); axs[0].set_xlabel("Incidents"); axs[0].legend(frameon=False, fontsize=7.6, loc="upper center", bbox_to_anchor=(.5, -.25), ncol=1); spines(axs[0]); axs[0].set_title("Who first found the problem", fontsize=10)
M = D["main"]; ks = [r["k"] for r in M]; x = range(len(ks))
for j, (f, col, nm_) in enumerate((("internal", BLUE, f"Found internally (n = {D['primary']['internal']})"), ("external", LIGHT, f"Found by outsiders (n = {D['primary']['external']})"))):
    v = [r[f] for r in M]; xs = [i + (j - .5) * .36 for i in x]; axs[1].bar(xs, [a["pct"] for a in v], .34, color=col, label=nm_)
    axs[1].errorbar(xs, [a["pct"] for a in v], yerr=[[a["pct"] - a["lo"] for a in v], [a["hi"] - a["pct"] for a in v]], fmt="none", ecolor=INK, capsize=2.5, lw=1)
axs[1].set_xticks(list(x)); axs[1].set_xticklabels([k.capitalize() for k in ks], fontsize=8.5); axs[1].set_ylabel("With evidence, both models (%)"); axs[1].set_ylim(0, 100)
axs[1].legend(frameon=False, fontsize=8.5, loc="upper right"); spines(axs[1]); axs[1].set_title("Evidence by detection source", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "fig5_detection.png"); plt.close(fig)
# Figure 6: PAGCF architecture
P = [("Phase 1\nPRE-DEPLOYMENT\nASSESSMENT", INK, ["Risk classification\n(AI Act Art. 6, Annexes I and III)", "Risk management file\n(AI Act Art. 9; NIST MAP)", "DPIA or impact assessment\n(GDPR Art. 35; AI Act Art. 27)"], "Dated assessment\nand baseline"),
     ("Phase 2\nCONTINUOUS\nMONITORING", BLUE, ["Monitoring plan\n(AI Act Art. 72; NIST MANAGE 4.1)", "Performance, drift and\nfairness checks (NIST MEASURE)", "User and third-party\nreport intake (NIST MANAGE 4.1)"], "Monitoring log and\nintake register"),
     ("Phase 3\nINCIDENT\nPREPAREDNESS", PURPLE, ["Response and recovery plan\n(NIST MANAGE 2.3)", "Deactivation criteria\n(NIST MANAGE 2.4)", "Notification and communication\n(AI Act Art. 73; GDPR Arts. 33–34;\nNIST MANAGE 4.3)"], "Incident file and\npublic statement"),
     ("Phase 4\nCROSS-FRAMEWORK\nVERIFICATION", "#3C6FB1", ["Provision-by-provision\nevidence review", "Independent audit\nand legal update check", "Lessons fed back\nto Phase 1"], "Evidence index\nand change record")]
fig, ax = plt.subplots(figsize=(10.6, 6.3)); ax.set_xlim(0, 12.2); ax.set_ylim(0, 7.3); ax.axis("off")
for i, (t, col, items, rec) in enumerate(P):
    x = 0.1 + i * 3.05
    box(ax, x, 5.9, 2.7, 1.25, t, fc=col, ec=col, c="white", fontsize=9.5, fontweight="bold")
    if i < 3: arrow(ax, (x + 2.74, 6.52), (x + 3.03, 6.52))
    for j, it in enumerate(items): box(ax, x, 4.55 - j * 1.22, 2.7, 1.05, it, ec=col, fontsize=7.6)
    box(ax, x, 0.55, 2.7, 0.95, rec, fc="#F1F0F7", ec=col, fontsize=8.6, fontweight="bold")
    arrow(ax, (x + 1.35, 2.07), (x + 1.35, 1.54))
ax.text(6.1, 0.17, "Record each phase must leave behind (accountability owner: NIST GOVERN 2; AI Act Art. 17)", ha="center", fontsize=9, color=INK)
fig.savefig(OUT / "fig6_pagcf.png"); plt.close(fig)
print("figures written")
