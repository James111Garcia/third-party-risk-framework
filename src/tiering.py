"""
Materiality assessment and criticality tiering (Part 4).

Method (hybrid, as most firms use):
  1. Automatic Tier 1 triggers  - clear cases that are always critical.
  2. Points score               - sorts everything else into Tier 2 or 3.
  3. Documented expert override - risk team judgment, with a written reason.

Based on the materiality criteria in PRA SS2/21 (paragraphs 5.11-5.13, Table 5).

Run from the project root:
    python src/tiering.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# ---------------------------------------------------------------------------
# Scoring weights. Each is a judgment call: be ready to explain why.
# ---------------------------------------------------------------------------

IBS_POINTS = {0: 0, 1: 3}          # supports no service / one service
IBS_POINTS_MULTI = 5               # supports two or more important business services
DATA_POINTS = {"None": 0, "Internal": 1, "Confidential": 2, "Client personal data": 3}
SUBSTITUTABILITY_POINTS = {"Easy": 0, "Moderate": 1, "Hard": 3}
OUTSOURCING_POINTS = 2             # performs something Northbridge would otherwise do itself
HIGH_SPEND_THRESHOLD = 500_000     # spend is context only, so it gets a small weight
HIGH_SPEND_POINTS = 1

TIER1_SCORE = 11                   # score at or above this -> Tier 1
TIER2_SCORE = 6                    # score at or above this -> Tier 2, otherwise Tier 3

REVIEW_FREQUENCY = {1: "Annual", 2: "Every 2 years", 3: "At renewal"}

# ---------------------------------------------------------------------------
# Expert overrides: supplier_id -> (new tier, written rationale).
# Fill these in after reviewing the results. Leave empty until then.
# Example:
#   "S0XX": (1, "Reason the formula under-rates this supplier"),
# ---------------------------------------------------------------------------

OVERRIDES = {
    "S010": (1, "Endpoint security agent with privileged access to every device; one faulty "
                "update could disrupt all six important business services at once (as in the "
                "July 2024 CrowdStrike outage). The data and substitutability criteria understate this."),
    "S014": (2, "Holds all staff bank details and salaries; failure or a breach would cause staff "
                "harm, GDPR exposure and operational disruption, which client-focused criteria miss."),
}


def load_inventory(path=DATA / "supplier_inventory.csv"):
    # keep_default_na=False stops pandas reading the word "None" (a real data_access
    # value) as missing; only truly empty cells are treated as missing.
    df = pd.read_csv(path, parse_dates=["contract_start", "contract_end"],
                     keep_default_na=False, na_values=[""])
    for col in ["ibs_supported", "fourth_parties"]:
        df[col] = df[col].fillna("")
    return df


def count_ibs(ibs_supported):
    return len([x for x in ibs_supported.split(";") if x])


def auto_tier1_reasons(row):
    """Return the list of automatic Tier 1 triggers this supplier meets."""
    reasons = []
    n_ibs = count_ibs(row["ibs_supported"])
    if n_ibs >= 1 and row["substitutability"] == "Hard":
        reasons.append("Supports an important business service and is hard to replace")
    if row["is_outsourcing"] == "Yes" and n_ibs >= 2:
        reasons.append("Outsourcing that supports two or more important business services")
    return reasons


def score_supplier(row):
    """Points for each materiality criterion, so every score can be explained."""
    n_ibs = count_ibs(row["ibs_supported"])
    return {
        "pts_ibs": IBS_POINTS_MULTI if n_ibs >= 2 else IBS_POINTS[n_ibs],
        "pts_data": DATA_POINTS[row["data_access"]],
        "pts_substitutability": SUBSTITUTABILITY_POINTS[row["substitutability"]],
        "pts_outsourcing": OUTSOURCING_POINTS if row["is_outsourcing"] == "Yes" else 0,
        "pts_spend": HIGH_SPEND_POINTS if row["annual_spend_gbp"] >= HIGH_SPEND_THRESHOLD else 0,
    }


def apply_tiering(df, overrides=OVERRIDES):
    """Add scores, triggers, tiers and review frequency to the inventory."""
    out = df.copy()
    points = out.apply(score_supplier, axis=1, result_type="expand")
    out = pd.concat([out, points], axis=1)
    out["materiality_score"] = points.sum(axis=1)
    out["auto_triggers"] = out.apply(lambda r: "; ".join(auto_tier1_reasons(r)), axis=1)

    def formula_tier(r):
        if r["auto_triggers"] or r["materiality_score"] >= TIER1_SCORE:
            return 1
        return 2 if r["materiality_score"] >= TIER2_SCORE else 3

    out["formula_tier"] = out.apply(formula_tier, axis=1)
    out["tier"] = out["formula_tier"]
    out["override_reason"] = ""
    for sid, (tier, reason) in overrides.items():
        mask = out["supplier_id"] == sid
        if not mask.any():
            raise KeyError(f"Override for unknown supplier {sid}")
        if not reason.strip():
            raise ValueError(f"Override for {sid} needs a written rationale")
        out.loc[mask, "tier"] = tier
        out.loc[mask, "override_reason"] = reason

    out["review_frequency"] = out["tier"].map(REVIEW_FREQUENCY)
    return out


def main():
    tiered = apply_tiering(load_inventory())
    tiered.to_csv(DATA / "supplier_tiers.csv", index=False, date_format="%Y-%m-%d")

    print("Suppliers per tier:")
    counts = tiered["tier"].value_counts().sort_index()
    for tier, n in counts.items():
        print(f"  Tier {tier}: {n:2d}  ({n / len(tiered):.0%})")

    cols = ["supplier_id", "name", "materiality_score", "formula_tier", "tier"]
    print("\nAll suppliers, highest score first:")
    print(tiered.sort_values("materiality_score", ascending=False)[cols].to_string(index=False))

    if (tiered["tier"] != tiered["formula_tier"]).any():
        print("\nOverrides applied:")
        print(tiered.loc[tiered["override_reason"] != "", ["name", "formula_tier", "tier",
                                                           "override_reason"]].to_string(index=False))


if __name__ == "__main__":
    main()
