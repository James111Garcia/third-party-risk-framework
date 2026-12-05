"""
Supplier risk assessment: inherent risk, control effectiveness, residual risk,
risk appetite and escalation (Part 5).

Inherent risk (1-5) comes from what the service IS (inventory data).
Control effectiveness comes from the questionnaire answers and evidence.
Residual risk = inherent risk reduced by controls.

Creates:
  data/risk_assessments.csv   one row per supplier and domain
  data/supplier_risk_summary.csv  one row per supplier
  docs/figures/residual_heatmap.png

Run from the project root (after build_questionnaire.py):
    python src/assessment.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "docs" / "figures"

DOMAINS = ["Cyber security", "Data protection", "Resilience", "Financial health",
           "Regulatory and legal", "Concentration and sub-outsourcing"]
HIGH_SENSITIVITY_DOMAINS = {"Cyber security", "Data protection", "Resilience", "Regulatory and legal"}

# ---------------------------------------------------------------------------
# Inherent risk rules (1-5). Each reflects the service, not the supplier's controls.
# ---------------------------------------------------------------------------

DATA_BASE = {"None": 1, "Internal": 2, "Confidential": 3, "Client personal data": 4}
# Assessor judgment where the rules miss something: supplier_id -> {domain: (score, reason)}
INHERENT_OVERRIDES = {
    "S010": {"Cyber security": (5, "Privileged access on every device; one faulty update "
                                   "could disable all systems at once")},
}

def _cap(x):
    return int(min(max(x, 1), 5))


def inherent_risk(s, shared_fourth_parties, depended_on):
    n_ibs = len([x for x in s["ibs_supported"].split(";") if x])
    offshore = s["location"] not in ("UK", "EU")
    hard = s["substitutability"] == "Hard"
    outsourcing = s["is_outsourcing"] == "Yes"
    fourths = [x for x in s["fourth_parties"].split(";") if x]

    return {
        # Sensitive data and wide reach make a breach worse
        "Cyber security": _cap(DATA_BASE[s["data_access"]] + (n_ibs >= 4)),
        # Client data held outside the UK/EU adds transfer and legal risk
        "Data protection": _cap({"None": 1, "Internal": 1, "Confidential": 2,
                                 "Client personal data": 4}[s["data_access"]] + offshore),
        # The more services depend on it, and the harder it is to replace, the worse an outage
        "Resilience": _cap({0: 1, 1: 3}.get(n_ibs, 4) + hard),
        # A failing supplier hurts more if it's hard to replace or does core work (step-in risk)
        "Financial health": _cap({"Easy": 1, "Moderate": 2, "Hard": 3}[s["substitutability"]]
                                 + outsourcing),
        # Outsourcing, regulatory reporting and offshore delivery raise legal exposure
        "Regulatory and legal": _cap(2 + outsourcing + ("IBS06" in s["ibs_supported"]) + offshore),
        # Shared sub-contractors, lock-in, or being a dependency for other suppliers
        "Concentration and sub-outsourcing": _cap(
            1 + 2 * any(f in shared_fourth_parties for f in fourths) + hard
            + 2 * (s["name"] in depended_on)),
    }


# ---------------------------------------------------------------------------
# Control effectiveness from answers: Yes = 2, Partial = 1, No = 0.
# A "Yes" without required evidence only counts as Partial (trust but verify).
# ---------------------------------------------------------------------------

ANSWER_POINTS = {"Yes": 2, "Partial": 1, "No": 0}
STRONG_AT, ADEQUATE_AT = 0.85, 0.60
CONTROL_REDUCTION = {"Strong": 2, "Adequate": 1, "Weak": 0}

# Key controls: a "No" on any of these caps the domain at Weak, however good the
# other answers are. Averaging alone would let one critical failure hide.
KEY_CONTROLS = {
    "C1": "No independent security certification",
    "C5": "Updates released to all clients at once",
    "D3": "No safeguards for data leaving the UK",
    "R2": "Recovery plan not tested",
    "G4": "No current signed contract",
    "K4": "No exit assistance or data return",
}


def control_effectiveness(answers):
    pts = []
    for _, a in answers.iterrows():
        p = ANSWER_POINTS[a["answer"]]
        if a["answer"] == "Yes" and a["evidence_provided"] == "No":
            p = 1
        pts.append(p)
    pct = sum(pts) / (2 * len(pts))
    rating = "Strong" if pct >= STRONG_AT else ("Adequate" if pct >= ADEQUATE_AT else "Weak")
    failed_keys = answers[(answers["answer"] == "No") & answers["question_id"].isin(KEY_CONTROLS)]
    if len(failed_keys):
        rating = "Weak"
    return rating, pct, list(failed_keys["question_id"])


def residual_rating(score):
    return "High" if score >= 4 else ("Medium" if score == 3 else "Low")


def outside_appetite(tier, domain, rating):
    """Board risk appetite: what must be escalated."""
    if rating != "High":
        return False
    if tier == 1:
        return True                                   # no High residual risk at Tier 1
    return domain in HIGH_SENSITIVITY_DOMAINS         # Tier 2: not in cyber, data or resilience


def load(name):
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""]).fillna("")


def assess():
    tiers = load("supplier_tiers.csv")
    questions = load("questionnaire.csv")
    responses = load("questionnaire_responses.csv").merge(
        questions[["question_id", "domain", "question"]], on="question_id")

    # Fourth parties shared by 3+ suppliers, and suppliers other suppliers depend on
    all_fourths = tiers["fourth_parties"].str.split(";").explode()
    all_fourths = all_fourths[all_fourths != ""]
    counts = all_fourths.value_counts()
    shared = set(counts[counts >= 3].index)
    depended_on = set(all_fourths)

    rows = []
    for _, s in tiers[tiers["tier"].isin([1, 2])].iterrows():
        inh = inherent_risk(s, shared, depended_on)
        for domain, (score, _) in INHERENT_OVERRIDES.get(s["supplier_id"], {}).items():
            inh[domain] = score
        sresp = responses[responses["supplier_id"] == s["supplier_id"]]
        for domain in DOMAINS:
            ans = sresp[sresp["domain"] == domain]
            control, pct, failed_keys = control_effectiveness(ans)
            residual = max(1, inh[domain] - CONTROL_REDUCTION[control])
            rating = residual_rating(residual)
            gaps = ans[(ans["answer"] != "Yes") | (ans["evidence_provided"] == "No")]
            rows.append({
                "supplier_id": s["supplier_id"], "name": s["name"], "tier": s["tier"],
                "domain": domain, "inherent_risk": inh[domain],
                "control_effectiveness": control, "control_score": round(pct, 2),
                "residual_risk": residual, "residual_rating": rating,
                "outside_appetite": outside_appetite(s["tier"], domain, rating),
                "failed_key_controls": "; ".join(f"{k}: {KEY_CONTROLS[k]}" for k in failed_keys),
                "findings": " | ".join(f"{g.question_id}: {g.answer}"
                                       + (" (no evidence)" if g.evidence_provided == "No" else "")
                                       for g in gaps.itertuples()),
            })

    detail = pd.DataFrame(rows)
    detail.to_csv(DATA / "risk_assessments.csv", index=False)

    order = {"High": 3, "Medium": 2, "Low": 1}
    summary = (detail.assign(r=detail["residual_rating"].map(order))
               .groupby(["supplier_id", "name", "tier"])
               .agg(overall=("r", "max"), high_domains=("r", lambda x: int((x == 3).sum())),
                    escalate=("outside_appetite", "any"))
               .reset_index())
    summary["overall"] = summary["overall"].map({v: k for k, v in order.items()})
    summary = summary.sort_values(["escalate", "high_domains", "tier"],
                                  ascending=[False, False, True])
    summary.to_csv(DATA / "supplier_risk_summary.csv", index=False)

    plot_heatmap(detail)
    return detail, summary


def plot_heatmap(detail):
    grid = detail.pivot_table(index=["tier", "name"], columns="domain",
                              values="residual_risk").reindex(columns=DOMAINS)
    grid = grid.sort_index(level=0)
    fig, ax = plt.subplots(figsize=(11, 0.42 * len(grid) + 1.8))
    im = ax.imshow(grid.values, cmap="RdYlGn_r", vmin=1, vmax=5, aspect="auto")
    ax.set_xticks(np.arange(len(DOMAINS)))
    ax.set_xticklabels([d.replace(" and ", "\n& ") for d in DOMAINS], fontsize=9)
    ax.set_yticks(np.arange(len(grid)))
    ax.set_yticklabels([f"T{t}  {n}" for t, n in grid.index], fontsize=9)
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            ax.text(j, i, int(grid.values[i, j]), ha="center", va="center", fontsize=8)
    ax.set_title("Residual risk by supplier and domain (1 = low, 5 = high)")
    fig.colorbar(im, ax=ax, fraction=0.03)
    plt.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.savefig(FIGURES / "residual_heatmap.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    detail, summary = assess()
    print(f"Assessed {summary.shape[0]} suppliers across {len(DOMAINS)} domains\n")
    print("Residual ratings:", detail["residual_rating"].value_counts().to_dict())
    print("\nSupplier summary (escalations first):")
    print(summary.to_string(index=False))
    esc = detail[detail["outside_appetite"]]
    print(f"\n{len(esc)} domain ratings outside appetite:")
    print(esc[["name", "domain", "inherent_risk", "control_effectiveness",
               "residual_rating", "findings"]].to_string(index=False))
