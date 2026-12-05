"""
Due diligence questionnaire and simulated supplier responses (Part 5).

Creates:
  data/questionnaire.csv            the questions, by risk domain
  data/questionnaire_responses.csv  fictional answers from Tier 1 and Tier 2 suppliers

Tier 1 suppliers answer every question; Tier 2 suppliers answer the core
questions only (proportionality). Answers are hand-designed, not random.

Run from the project root (after src/tiering.py):
    python src/build_questionnaire.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# ---------------------------------------------------------------------------
# Questionnaire: (id, domain, question, evidence required?, core question?)
# Core questions are asked of Tier 2 suppliers too; the rest are Tier 1 only.
# ---------------------------------------------------------------------------

QUESTIONS = [
    ("C1", "Cyber security", "Do you hold a current ISO 27001 certificate or SOC 2 Type II report covering this service?", "Yes", "Yes"),
    ("C2", "Cyber security", "Is multi-factor authentication enforced for all privileged and remote access?", "No", "Yes"),
    ("C3", "Cyber security", "Is an independent penetration test run at least annually, with all high-severity findings fixed?", "Yes", "No"),
    ("C4", "Cyber security", "Will you notify Northbridge of security incidents affecting our service within 24 hours?", "No", "Yes"),
    ("C5", "Cyber security", "Are software updates tested and released in stages, rather than to all clients at once?", "No", "No"),
    ("D1", "Data protection", "Is Northbridge data encrypted at rest and in transit?", "No", "Yes"),
    ("D2", "Data protection", "Are all locations where our data is stored or processed documented and agreed with us?", "Yes", "Yes"),
    ("D3", "Data protection", "Where data leaves the UK, are approved transfer safeguards in place (e.g. an IDTA)?", "Yes", "No"),
    ("D4", "Data protection", "Is access to client data restricted to named roles and logged?", "No", "No"),
    ("D5", "Data protection", "Will you securely delete our data at the end of the contract and confirm in writing?", "No", "No"),
    ("R1", "Resilience", "Do you have a documented business continuity and disaster recovery plan for this service?", "Yes", "Yes"),
    ("R2", "Resilience", "Has that plan been tested in the last 12 months?", "Yes", "Yes"),
    ("R3", "Resilience", "Can you restore the service within Northbridge's impact tolerance for the services it supports?", "No", "No"),
    ("R4", "Resilience", "Will you take part in joint resilience testing with Northbridge?", "No", "No"),
    ("R5", "Resilience", "Is the service run from more than one site or cloud region?", "No", "No"),
    ("F1", "Financial health", "Have you provided audited accounts for the last two years?", "Yes", "Yes"),
    ("F2", "Financial health", "Have you been profitable or cash-flow positive in each of the last two years?", "No", "No"),
    ("F3", "Financial health", "Do you hold adequate professional indemnity and cyber insurance?", "Yes", "No"),
    ("F4", "Financial health", "Are you free of litigation that could threaten your business?", "No", "No"),
    ("G1", "Regulatory and legal", "Do you hold all authorisations required to provide this service?", "No", "Yes"),
    ("G2", "Regulatory and legal", "Have you been free of regulatory sanctions in the last three years?", "No", "No"),
    ("G3", "Regulatory and legal", "Does the contract give Northbridge and its regulators full access and audit rights?", "Yes", "Yes"),
    ("G4", "Regulatory and legal", "Is there a current, signed contract covering this service?", "Yes", "Yes"),
    ("G5", "Regulatory and legal", "Do you publish a modern slavery statement and an environmental policy?", "No", "No"),
    ("K1", "Concentration and sub-outsourcing", "Have you provided a list of the key sub-contractors used for our service?", "Yes", "Yes"),
    ("K2", "Concentration and sub-outsourcing", "Will you notify us before changing key sub-contractors, giving us the right to object?", "No", "No"),
    ("K3", "Concentration and sub-outsourcing", "Are your key sub-contractors held to controls equivalent to yours?", "No", "No"),
    ("K4", "Concentration and sub-outsourcing", "Does the contract include exit assistance and data return if the service ends?", "Yes", "Yes"),
]

# ---------------------------------------------------------------------------
# Responses. Each supplier gets a profile, then specific exceptions.
#   strong: every answer Yes, evidence provided
#   mid:    mostly Yes; single-site service (R5) and partial sub-contractor controls (K3)
#   weak:   several partial or missing answers
# Exceptions: supplier_id -> {question_id: (answer, evidence_provided)}
# ---------------------------------------------------------------------------

PROFILES = {
    "S001": "strong", "S002": "strong", "S003": "strong", "S005": "strong",
    "S013": "strong", "S028": "strong",
    "S004": "mid", "S006": "mid", "S007": "mid", "S008": "mid", "S009": "mid",
    "S010": "mid", "S012": "mid", "S014": "mid", "S015": "mid", "S016": "mid",
    "S030": "mid", "S031": "mid",
    "S011": "weak", "S032": "weak",
}

WEAK_DEFAULTS = {"C2": ("Partial", "No"), "C3": ("Partial", "No"), "R2": ("Partial", "No"),
                 "R5": ("No", "No"), "K1": ("Partial", "No"), "F2": ("Partial", "No")}
MID_DEFAULTS = {"R5": ("Partial", "No"), "K3": ("Partial", "No")}

EXCEPTIONS = {
    # Meridian: strong overall, but two high-severity pen test findings still open
    "S002": {"C3": ("Partial", "Yes")},
    # Apex: critical trading system with an untested plan and no exit clause
    "S004": {"R2": ("No", "No"), "R3": ("Partial", "No"), "C3": ("Partial", "Yes"),
             "F1": ("Yes", "No"), "K4": ("No", "No")},
    # Ledgerpoint: UK client data in India; transfer safeguards and locations not evidenced
    "S006": {"D2": ("Partial", "No"), "D3": ("Partial", "No"), "G3": ("Partial", "Yes")},
    # RegReport Pro: contract expired in June 2026
    "S009": {"G4": ("No", "No"), "K2": ("Partial", "No")},
    # Sentinel: pushes updates to all clients at once; limited joint testing
    "S010": {"C5": ("No", "No"), "R4": ("Partial", "No")},
    # PrintPost: weak security and an untested plan
    "S011": {"C1": ("No", "No"), "R2": ("No", "No")},
    # Brightline: no written confirmation of data deletion
    "S012": {"D5": ("Partial", "No")},
    # Officeflow and Nimbus: big providers on standard terms with limited audit rights
    "S013": {"G3": ("Partial", "Yes"), "K2": ("Partial", "No")},
    "S028": {"G3": ("Partial", "Yes")},
    # PayFlex: MFA not yet on all remote access
    "S014": {"C2": ("Partial", "No")},
    # IndexPoint: licence terms give no exit assistance
    "S030": {"K4": ("No", "No")},
    # DocuSafe: only a SOC 2 Type I report; no transfer safeguards for US storage
    "S032": {"C1": ("Partial", "Yes"), "D3": ("No", "No")},
}


def answer_for(profile, qid):
    if profile == "weak" and qid in WEAK_DEFAULTS:
        return WEAK_DEFAULTS[qid]
    if profile == "mid" and qid in MID_DEFAULTS:
        return MID_DEFAULTS[qid]
    return ("Yes", "Yes")


def build():
    questionnaire = pd.DataFrame(QUESTIONS, columns=["question_id", "domain", "question",
                                                     "evidence_required", "core"])
    tiers = pd.read_csv(DATA / "supplier_tiers.csv", keep_default_na=False, na_values=[""])
    assessed = tiers[tiers["tier"].isin([1, 2])]

    rows = []
    for _, s in assessed.iterrows():
        sid = s["supplier_id"]
        profile = PROFILES.get(sid, "mid")
        for _, q in questionnaire.iterrows():
            offshore = s["location"] not in ("UK", "EU")
            if s["tier"] == 2 and q["core"] == "No" and not (q["question_id"] == "D3" and offshore):
                continue                      # Tier 2: core questions, plus D3 if data leaves the UK                     # Tier 2: core questions only
            answer, evidence = EXCEPTIONS.get(sid, {}).get(q["question_id"],
                                                           answer_for(profile, q["question_id"]))
            if q["evidence_required"] == "No":
                evidence = "Not required"
            rows.append({"supplier_id": sid, "question_id": q["question_id"],
                         "answer": answer, "evidence_provided": evidence})

    responses = pd.DataFrame(rows)
    questionnaire.to_csv(DATA / "questionnaire.csv", index=False)
    responses.to_csv(DATA / "questionnaire_responses.csv", index=False)
    print(f"Wrote {len(questionnaire)} questions and {len(responses)} responses "
          f"from {responses['supplier_id'].nunique()} suppliers")
    print(responses["answer"].value_counts().to_string())


if __name__ == "__main__":
    build()
