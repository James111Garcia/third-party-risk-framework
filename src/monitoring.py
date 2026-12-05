"""
Ongoing monitoring: KRIs with RAG thresholds, an issue log and escalation (Part 8).

Creates:
  data/kri_definitions.csv
  data/kri_history.csv          12 months of KRI values (Jan-Dec 2026) with RAG status
  data/issue_log.csv            findings from Parts 5-7 tracked as issues
  docs/figures/kri_trends.png

History for Jan-Nov 2026 is simulated (fictional). December values are
calculated from the project's actual data and issue log, so they match
everything found in earlier parts.

Run from the project root (after tiering.py, assessment.py and contracts.py):
    python src/monitoring.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "docs" / "figures"
AS_OF = pd.Timestamp("2026-12-05")
MONTHS = pd.period_range("2026-01", "2026-12", freq="M")

# ---------------------------------------------------------------------------
# KRI definitions. Higher values are worse for every KRI here.
# green_max: highest value still Green; amber_max: highest value still Amber.
# ---------------------------------------------------------------------------

KRIS = [
    ("K01", "Tier 1 suppliers with an overdue review", "%", 5, 15, "Leading",
     "Reviews not done on schedule mean risk changes go unnoticed"),
    ("K02", "Open High-rated issues", "count", 2, 5, "Lagging",
     "Volume of serious unresolved supplier risk"),
    ("K03", "Overdue remediation actions", "count", 0, 2, "Leading",
     "Shows whether problems are actually being fixed"),
    ("K04", "Tier 1 suppliers without an exit plan", "%", 10, 25, "Leading",
     "Required for material outsourcing (SS2/21 10.1)"),
    ("K05", "Supplier SLA breaches this month", "count", 2, 5, "Lagging",
     "Service quality problems that may signal deeper issues"),
    ("K06", "Supplier security incidents affecting us (last 3 months)", "count", 0, 1, "Lagging",
     "Direct evidence of cyber and data risk materialising"),
    ("K07", "Contracts expiring within 90 days", "count", 3, 6, "Leading",
     "Renewals need risk review before they lapse"),
    ("K08", "Expired contracts still in use", "count", 0, 0, "Leading",
     "No enforceable protections for a live service"),
    ("K09", "Tier 1 contracts missing a critical clause", "count", 0, 1, "Leading",
     "Gaps in audit, exit, continuity or regulator rights"),
    ("K10", "Assessed suppliers outside risk appetite", "%", 0, 10, "Lagging",
     "Share of Tier 1-2 suppliers with escalated residual risk"),
]

# Simulated history for Jan-Nov (December is calculated). September 2026 is the
# bad month: a faulty security update and a phishing incident at a supplier.
HISTORY = {
    "K01": [0, 0, 9, 9, 9, 18, 18, 9, 9, 9, 18],
    "K02": [3, 3, 3, 4, 4, 4, 5, 6, 7, 8, 9],
    "K03": [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 4],
    "K04": [45, 45, 45, 45, 36, 36, 36, 36, 36, 36, 36],
    "K05": [1, 2, 1, 3, 2, 2, 1, 4, 8, 5, 3],
    "K06": [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2],
    "K07": [2, 3, 2, 4, 3, 5, 3, 2, 4, 6, 8],
    "K08": [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
    "K09": [3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2],
    "K10": [None, None, None, None, None, None, None, None, None, 25, 30],
}

# ---------------------------------------------------------------------------
# Issue log: findings from Parts 5-7, plus some older closed items.
# ---------------------------------------------------------------------------

ISSUES = [
    # id, supplier_id, source, description, rating, owner, raised, due, status, action
    ("I001", "S004", "Assessment (R2)", "Recovery plan for the trading system never tested",
     "High", "Head of Trading", "2026-10-15", "2027-01-15", "In progress",
     "Apex to run a recovery test with Northbridge observing"),
    ("I002", "S004", "Contract review (CL09, CL11)", "No exit assistance or source code escrow",
     "High", "Head of Procurement", "2026-11-01", "2027-03-31", "Open",
     "Seek contract addendum"),
    ("I003", "S004", "Inventory", "No Northbridge exit plan for a critical supplier",
     "High", "Head of Trading", "2026-08-01", "2026-11-30", "Open",
     "Complete and test the Apex exit plan"),
    ("I004", "S006", "Assessment (D2, D3)", "UK client data in India; transfer safeguards not evidenced",
     "High", "Head of Client Operations", "2026-09-10", "2026-11-10", "Open",
     "Obtain signed IDTA and transfer risk assessment"),
    ("I005", "S006", "Scenario test", "Exit would take 240h against a 48h dealing tolerance",
     "High", "Head of Client Operations", "2026-11-20", "2027-05-31", "Open",
     "Pre-arrange standby transfer agent; monthly data extracts"),
    ("I006", "S009", "Contract review (G4)", "Contract expired June 2026 but service still in use",
     "High", "Head of Compliance", "2026-07-05", "2026-09-30", "Open",
     "Sign renewal including required clauses"),
    ("I007", "S010", "Assessment (C5) / contract (CL15)", "Updates pushed to all clients at once; no change management clause",
     "High", "Chief Information Security Officer", "2026-10-01", "2026-12-31", "In progress",
     "Enable staged updates; negotiate change management clause"),
    ("I008", "S011", "Assessment (C1)", "No independent security certification",
     "Medium", "Head of Client Operations", "2026-06-15", "2026-09-15", "Open",
     "Obtain ISO 27001 or Cyber Essentials Plus, or replace supplier"),
    ("I009", "S032", "Assessment (D3)", "UK client data in the US without transfer safeguards",
     "High", "Head of Client Operations", "2026-11-25", "2027-02-28", "Open",
     "Obtain transfer safeguards or move data to UK storage"),
    ("I010", "S001", "Scenario test", "Single cloud region; fund pricing breaches tolerance in an outage",
     "High", "Chief Technology Officer", "2026-11-15", "2027-06-30", "Open",
     "Design and test a warm standby for pricing"),
    ("I011", "S002", "Assessment (C3)", "Two high-severity penetration test findings open",
     "Medium", "Head of Fund Operations", "2026-05-01", "2026-08-01", "Closed",
     "Retest report received 20 Jul 2026 confirming fixes"),
    ("I012", "S030", "Contract review (CL09)", "Licence ends with no transition period",
     "Medium", "Head of Investment Data", "2026-11-01", "2027-02-15", "Open",
     "Negotiate transition period at renewal"),
    ("I013", "S013", "Contract review (CL05)", "Audit rights limited to certifications (standard terms)",
     "Medium", "Chief Technology Officer", "2026-03-01", "2026-06-30", "Risk accepted",
     "Accepted by COO on 20 Jun 2026; reliance on SOC 2 Type II; review annually"),
    ("I014", "S008", "Contract review (CL06)", "Incident notification within 48h, not 24h",
     "Medium", "Head of Client Operations", "2026-04-01", "2027-08-31", "Open",
     "Negotiate 24h notification at renewal"),
    ("I015", "S015", "Monitoring", "Backup restore test failed in Q2",
     "Medium", "Chief Technology Officer", "2026-04-20", "2026-07-31", "Closed",
     "Successful retest evidenced 15 Jul 2026"),
]
CLOSED_STATUSES = {"Closed", "Risk accepted"}


def load(name):
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""]).fillna("")


def escalation(row):
    """Who must know about this issue, under the escalation procedure."""
    if row["status"] in CLOSED_STATUSES:
        return "None (closed)"
    if row["rating"] == "High" and row["overdue"]:
        return "Risk Committee (next meeting)"
    if row["rating"] == "High":
        return "Head of Risk (within 5 business days of raising)"
    if row["overdue"]:
        return "Head of Risk"
    return "Business owner; reported monthly"


def build_issue_log():
    log = pd.DataFrame(ISSUES, columns=["issue_id", "supplier_id", "source", "description", "rating",
                                        "owner", "raised", "due", "status", "action"])
    log["raised"] = pd.to_datetime(log["raised"])
    log["due"] = pd.to_datetime(log["due"])
    open_ = ~log["status"].isin(CLOSED_STATUSES)
    log["overdue"] = open_ & (log["due"] < AS_OF)
    log["days_overdue"] = ((AS_OF - log["due"]).dt.days.where(log["overdue"], 0)).astype(int)
    log["escalate_to"] = log.apply(escalation, axis=1)
    names = load("supplier_inventory.csv").set_index("supplier_id")["name"]
    log.insert(2, "supplier", log["supplier_id"].map(names))
    return log


def december_values(log):
    """Current KRI values, calculated from the project's own data."""
    tiers = load("supplier_tiers.csv")
    tiers["contract_end"] = pd.to_datetime(tiers["contract_end"])
    tier1 = tiers[tiers["tier"] == 1]
    summary = load("supplier_risk_summary.csv")
    gaps = load("contract_gaps.csv")
    open_ = log[~log["status"].isin(CLOSED_STATUSES)]
    days_left = (tiers["contract_end"] - AS_OF).dt.days

    return {
        "K01": 9,      # simulated: 1 of 11 Tier 1 reviews overdue (no review dates in the data)
        "K02": int((open_["rating"] == "High").sum()),
        "K03": int(log["overdue"].sum()),
        "K04": round(100 * (tier1["exit_plan_exists"] == "No").mean()),
        "K05": 2,      # simulated
        "K06": 2,      # simulated: September incidents still within the last 3 months
        "K07": int(((days_left >= 0) & (days_left <= 90)).sum()),
        "K08": int((days_left < 0).sum()),
        "K09": int(gaps[(gaps["priority"] == "Critical") & (gaps["status"] == "Missing")]
                   ["supplier_id"].nunique()),
        "K10": round(100 * (summary["escalate"].astype(str) == "True").mean()),
    }


def rag(value, green_max, amber_max):
    if pd.isna(value):
        return ""
    if value <= green_max:
        return "Green"
    return "Amber" if value <= amber_max else "Red"


def build_history(defs, dec):
    rows = []
    for _, k in defs.iterrows():
        values = HISTORY[k["kri_id"]] + [dec[k["kri_id"]]]
        for month, v in zip(MONTHS, values):
            rows.append({"month": str(month), "kri_id": k["kri_id"], "kri": k["name"],
                         "value": v, "rag": rag(v, k["green_max"], k["amber_max"])})
    return pd.DataFrame(rows)


def plot_trends(defs, history):
    fig, axes = plt.subplots(2, 5, figsize=(18, 7), sharex=True)
    x = range(len(MONTHS))
    for ax, (_, k) in zip(axes.flat, defs.iterrows()):
        h = history[history["kri_id"] == k["kri_id"]]
        vals = pd.to_numeric(h["value"])
        top = max(vals.max(), k["amber_max"] + 1) * 1.25
        # Counts are whole numbers, so draw band edges halfway between them
        # (otherwise a Green limit of 0 gives a Green band with no height).
        pad = 0.5 if k["unit"] == "count" else 0
        g_edge, a_edge = k["green_max"] + pad, k["amber_max"] + pad
        ax.axhspan(-pad, g_edge, color="#a1d99b", alpha=0.5)
        ax.axhspan(g_edge, a_edge, color="#fdd0a2", alpha=0.6)
        ax.axhspan(a_edge, top, color="#fcbba1", alpha=0.6)
        ax.plot(x, vals, color="black", marker="o", markersize=3)
        ax.set_ylim(-pad, top)
        ax.set_title(f"{k['kri_id']} {k['name']}" + (" (%)" if k["unit"] == "%" else ""),
                     fontsize=8.5, wrap=True)
        ax.set_xticks(list(x)[::2])
        ax.set_xticklabels([m.strftime("%b") for m in MONTHS][::2], fontsize=8)
        ax.tick_params(axis="y", labelsize=8)
    fig.suptitle("Third-party risk KRIs, Jan–Dec 2026 (bands: green / amber / red)", fontsize=12)
    plt.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.savefig(FIGURES / "kri_trends.png", dpi=150)
    plt.close(fig)


def main():
    defs = pd.DataFrame(KRIS, columns=["kri_id", "name", "unit", "green_max", "amber_max",
                                       "type", "why_it_matters"])
    log = build_issue_log()
    dec = december_values(log)
    history = build_history(defs, dec)

    defs.to_csv(DATA / "kri_definitions.csv", index=False)
    history.to_csv(DATA / "kri_history.csv", index=False)
    log.to_csv(DATA / "issue_log.csv", index=False, date_format="%Y-%m-%d")
    plot_trends(defs, history)

    now = history[history["month"] == "2026-12"].merge(defs[["kri_id", "type"]], on="kri_id")
    prev = history[history["month"] == "2026-11"].set_index("kri_id")["value"]
    now["last_month"] = now["kri_id"].map(prev)
    print("KRI dashboard, December 2026:")
    print(now[["kri_id", "kri", "type", "last_month", "value", "rag"]].to_string(index=False))
    print("\nRAG count:", now["rag"].value_counts().to_dict())

    open_ = log[~log["status"].isin(CLOSED_STATUSES)]
    print(f"\nIssue log: {len(log)} issues, {len(open_)} open, {int(log['overdue'].sum())} overdue")
    print(open_.sort_values(["overdue", "rating"], ascending=[False, True])
          [["issue_id", "supplier", "rating", "status", "due", "days_overdue", "escalate_to"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
