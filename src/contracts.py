"""
Contract clause checklist and gap analysis for Tier 1 suppliers (Part 7).

The checklist is based on PRA SS2/21 paragraph 6.4 and FCA SYSC 8.
Contract reviews are simulated (fictional) and hand-designed to match the
findings from Parts 5 and 6.

Creates:
  data/contract_clauses.csv        the checklist
  data/contract_reviews.csv        clause status for each Tier 1 supplier
  data/contract_gaps.csv           every gap, prioritised, with a remediation route
  data/contract_coverage.csv       weighted coverage score per supplier
  docs/figures/contract_gaps.png

Run from the project root (after tiering.py):
    python src/contracts.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "docs" / "figures"
AS_OF = pd.Timestamp("2026-12-05")

# (id, clause, what it gives Northbridge, priority)
CLAUSES = [
    ("CL01", "Service description and SLAs", "Clear, measurable service levels", "High"),
    ("CL02", "Sub-outsourcing controls", "Notice of new sub-contractors and a right to object", "High"),
    ("CL03", "Data location", "Known data locations and notice before they change", "High"),
    ("CL04", "Data security requirements", "Specific security standards the supplier must meet", "Critical"),
    ("CL05", "Audit and access rights", "Inspection rights for Northbridge and its regulators", "Critical"),
    ("CL06", "Incident notification", "Notice of incidents within 24 hours", "Critical"),
    ("CL07", "Business continuity", "Tested plans aligned to Northbridge's impact tolerances", "Critical"),
    ("CL08", "Termination rights", "Right to exit for breach, regulator instruction or risk change", "High"),
    ("CL09", "Exit assistance", "Supplier support and a transition period to move the service", "Critical"),
    ("CL10", "Data return and deletion", "Data returned in a usable format, then securely deleted", "High"),
    ("CL11", "Access on insolvency / escrow", "Data (and source code for software) if the supplier fails", "High"),
    ("CL12", "Regulator cooperation", "Supplier cooperates with the FCA and PRA", "Critical"),
    ("CL13", "Insurance", "Minimum insurance cover held by the supplier", "Medium"),
    ("CL14", "Change of control notice", "Notice of ownership change or financial distress", "Medium"),
    ("CL15", "Change management", "Notice and staged rollout of changes affecting the service", "High"),
]
PRIORITY_WEIGHT = {"Critical": 3, "High": 2, "Medium": 1}
STATUS_SCORE = {"Present": 1.0, "Partial": 0.5, "Missing": 0.0}

# Clause status by supplier. Anything not listed is "Present". Notes explain each gap.
EXCEPTIONS = {
    "S001": {"CL05": ("Partial", "Standard terms: audit via certifications and pooled audits only"),
             "CL09": ("Partial", "Standard 30-day transition period"),
             "CL02": ("Partial", "Sub-contractor list published online; no right to object")},
    "S002": {"CL11": ("Partial", "Data access on insolvency covered; no escrow of pricing models")},
    "S003": {"CL09": ("Partial", "Transition support capped at 60 days")},
    "S004": {"CL09": ("Missing", "No exit assistance or transition period"),
             "CL11": ("Missing", "No source code escrow for the trading system"),
             "CL07": ("Partial", "Supplier must have a plan, but no testing obligation"),
             "CL06": ("Partial", "Incident notice within 72 hours, not 24")},
    "S006": {"CL03": ("Partial", "Processing locations in India not listed in the contract"),
             "CL09": ("Partial", "90-day transition, too slow for client dealing tolerance"),
             "CL10": ("Partial", "Data return format not specified")},
    "S008": {"CL06": ("Partial", "Incident notice within 48 hours")},
    "S010": {"CL15": ("Missing", "No notice or staged rollout of agent updates"),
             "CL07": ("Partial", "No commitment to recovery support after a faulty update")},
    "S013": {"CL05": ("Partial", "Standard terms: audit via certifications only"),
             "CL02": ("Partial", "No right to object to sub-contractors"),
             "CL09": ("Partial", "Standard data export only, no transition support")},
    "S015": {"CL06": ("Partial", "Incident notice within 48 hours")},
    "S028": {"CL05": ("Partial", "Standard terms: audit via certifications only"),
             "CL09": ("Partial", "Standard 30-day transition period")},
    "S030": {"CL09": ("Missing", "Licence ends with no transition period"),
             "CL10": ("Partial", "Licensed data must be deleted, no return"),
             "CL05": ("Partial", "Audit rights limited to licence compliance")},
}


def load(name):
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""]).fillna("")


def remediation_route(priority, status, contract_end):
    """Fix at renewal if soon enough; urgent critical gaps need an addendum now."""
    months_to_renewal = (contract_end - AS_OF).days / 30.4
    if months_to_renewal < 0:
        return "Contract expired: renew with this clause"
    if priority == "Critical" and status == "Missing":
        return "Escalate: seek addendum now (critical clause missing)"
    if months_to_renewal <= 12:
        return f"Negotiate at renewal ({contract_end:%b %Y})"
    if priority == "Critical":
        return "Seek addendum now (renewal over 12 months away)"
    return f"Negotiate at renewal ({contract_end:%b %Y}); track until then"


def analyse():
    clauses = pd.DataFrame(CLAUSES, columns=["clause_id", "clause", "purpose", "priority"])
    tiers = load("supplier_tiers.csv")
    tier1 = tiers[tiers["tier"] == 1].copy()
    tier1["contract_end"] = pd.to_datetime(tier1["contract_end"])

    rows = []
    for _, s in tier1.iterrows():
        for _, c in clauses.iterrows():
            status, note = EXCEPTIONS.get(s["supplier_id"], {}).get(c["clause_id"], ("Present", ""))
            rows.append({"supplier_id": s["supplier_id"], "name": s["name"],
                         "clause_id": c["clause_id"], "clause": c["clause"],
                         "priority": c["priority"], "status": status, "note": note,
                         "contract_end": s["contract_end"]})
    reviews = pd.DataFrame(rows)

    gaps = reviews[reviews["status"] != "Present"].copy()
    gaps["route"] = gaps.apply(lambda g: remediation_route(g["priority"], g["status"],
                                                           g["contract_end"]), axis=1)
    gaps["rank"] = gaps["priority"].map({"Critical": 0, "High": 1, "Medium": 2}) * 2 + \
        gaps["status"].map({"Missing": 0, "Partial": 1})
    gaps = gaps.sort_values(["rank", "name"]).drop(columns="rank")

    w = reviews["priority"].map(PRIORITY_WEIGHT)
    reviews["weighted"] = reviews["status"].map(STATUS_SCORE) * w
    coverage = (reviews.assign(w=w).groupby(["supplier_id", "name"])
                .apply(lambda d: d["weighted"].sum() / d["w"].sum(), include_groups=False)
                .rename("weighted_coverage").reset_index()
                .sort_values("weighted_coverage"))

    clauses.to_csv(DATA / "contract_clauses.csv", index=False)
    reviews.drop(columns="weighted").to_csv(DATA / "contract_reviews.csv", index=False,
                                            date_format="%Y-%m-%d")
    gaps.to_csv(DATA / "contract_gaps.csv", index=False, date_format="%Y-%m-%d")
    coverage.to_csv(DATA / "contract_coverage.csv", index=False)
    plot(reviews, clauses)
    return clauses, reviews, gaps, coverage


def plot(reviews, clauses):
    grid = reviews.pivot(index="name", columns="clause_id", values="status")
    grid = grid[clauses["clause_id"]]
    order = grid.apply(lambda r: (r != "Present").sum(), axis=1).sort_values(ascending=False).index
    grid = grid.loc[order]
    codes = grid.replace({"Present": 0, "Partial": 1, "Missing": 2}).infer_objects().values
    cmap = plt.matplotlib.colors.ListedColormap(["#a1d99b", "#fdd0a2", "#e6550d"])

    fig, ax = plt.subplots(figsize=(13, 0.5 * len(grid) + 2))
    ax.imshow(codes, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    labels = [f"{cid}\n{c[:14]}" for cid, c in zip(clauses["clause_id"], clauses["clause"])]
    ax.set_xticks(np.arange(len(labels)))
    ax.set_xticklabels(labels, fontsize=7)
    ax.set_yticks(np.arange(len(grid)))
    ax.set_yticklabels(grid.index, fontsize=9)
    for i in range(codes.shape[0]):
        for j in range(codes.shape[1]):
            if codes[i, j]:
                ax.text(j, i, "Partial" if codes[i, j] == 1 else "MISSING",
                        ha="center", va="center", fontsize=6.5)
    ax.set_title("Tier 1 contract gaps against the SS2/21 clause checklist "
                 "(green = present, amber = partial, red = missing)")
    plt.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.savefig(FIGURES / "contract_gaps.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    clauses, reviews, gaps, coverage = analyse()
    print(f"Reviewed {reviews['supplier_id'].nunique()} Tier 1 contracts against "
          f"{len(clauses)} clauses: {len(gaps)} gaps "
          f"({(gaps['status'] == 'Missing').sum()} missing, {(gaps['status'] == 'Partial').sum()} partial)\n")
    print("Weighted coverage (lowest first):")
    print(coverage.to_string(index=False, formatters={"weighted_coverage": "{:.0%}".format}))
    print("\nGaps, most serious first:")
    print(gaps[["name", "clause", "priority", "status", "route"]].to_string(index=False))
