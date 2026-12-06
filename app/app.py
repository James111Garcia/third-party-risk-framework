"""
Northbridge Asset Management: third-party risk dashboard (Part 10).

Reads the CSVs and charts produced by the src/ scripts (single source of truth).
All companies and data are fictional.

Run from the project root:
    streamlit run app/app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "docs" / "figures"
AS_OF = "5 December 2026"

RAG_COLOURS = {"Red": "#f4a6a6", "Amber": "#ffd98a", "Green": "#b6e3b6",
               "High": "#f4a6a6", "Medium": "#ffd98a", "Low": "#b6e3b6",
               "Missing": "#f4a6a6", "Partial": "#ffd98a", "Present": "#b6e3b6"}

st.set_page_config(page_title="Northbridge third-party risk", layout="wide")


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

@st.cache_data
def load(name):
    # keep_default_na=False stops pandas reading the word "None" as missing
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""]).fillna("")


def colour_cells(df, columns):
    """Colour RAG-style values (and black text so they read in dark mode)."""
    def style(v):
        c = RAG_COLOURS.get(str(v))
        return f"background-color: {c}; color: black" if c else ""
    styler = df.style
    fn = styler.map if hasattr(styler, "map") else styler.applymap
    return fn(style, subset=[c for c in columns if c in df.columns])


def show_figure(name, caption=None):
    path = FIGURES / name
    if path.exists():
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.info(f"Chart not found: run `python src/run_all.py` to create {name}.")


try:
    tiers = load("supplier_tiers.csv")
    ibs = load("important_business_services.csv")
    assessments = load("risk_assessments.csv")
    summary = load("supplier_risk_summary.csv")
    blast = load("blast_radius.csv")
    scenarios = load("scenario_results.csv")
    gaps = load("contract_gaps.csv")
    coverage = load("contract_coverage.csv")
    kri_defs = load("kri_definitions.csv")
    kri_hist = load("kri_history.csv")
    issues = load("issue_log.csv")
except FileNotFoundError as e:
    st.error(f"Missing data file: {e.filename}. Run `python src/run_all.py` first.")
    st.stop()

open_issues = issues[~issues["status"].isin(["Closed", "Risk accepted"])]
overdue = issues[issues["overdue"].astype(str) == "True"]
escalated = summary[summary["escalate"].astype(str) == "True"]
kri_now = kri_hist[kri_hist["month"] == kri_hist["month"].max()].merge(
    kri_defs[["kri_id", "type", "green_max", "amber_max"]], on="kri_id")
kri_prev = kri_hist[kri_hist["month"] == sorted(kri_hist["month"].unique())[-2]] \
    .set_index("kri_id")["value"]
kri_now["last_month"] = kri_now["kri_id"].map(kri_prev)

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

st.title("Northbridge Asset Management: third-party risk")
st.caption(f"As at {AS_OF} · all companies and data are fictional · built as a learning project")

tabs = st.tabs(["Overview", "Supplier register", "Risk assessment", "Resilience",
                "Contracts", "Issues", "KRIs", "About"])

# --- Overview --------------------------------------------------------------
with tabs[0]:
    st.subheader("Key messages")
    st.markdown(f"""
- **This is the first full assessment cycle.** Most red KRIs reflect existing problems the new
  framework has found, not a sudden deterioration.
- **{len(escalated)} suppliers are outside risk appetite**, mainly on **exit readiness**
  (Apex, Ledgerpoint), **data leaving the UK** (Ledgerpoint, DocuSafe) and **contract gaps**
  (RegReport, Sentinel).
- **{len(overdue)} actions are overdue**, {int((overdue['rating'] == 'High').sum())} of them High:
  these need Risk Committee decisions.
- **Concentration:** Sentinel Cyber and Stratus Cloud each sit behind 5–6 of our 6 important
  business services; 8 of 18 scenario impacts breach tolerance.
""")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Suppliers", len(tiers))
    c2.metric("Tier 1 (critical)", int((tiers["tier"].astype(int) == 1).sum()))
    c3.metric("Outside appetite", len(escalated))
    c4.metric("Open issues", len(open_issues))
    c5.metric("Overdue actions", len(overdue))

    st.subheader("KRIs this month")
    view = kri_now[["kri_id", "kri", "type", "last_month", "value", "rag"]].rename(columns={
        "kri_id": "ID", "kri": "Indicator", "type": "Type", "last_month": "Last month",
        "value": "This month", "rag": "Status"})
    st.dataframe(colour_cells(view, ["Status"]), hide_index=True, use_container_width=True)

    st.subheader("Decisions needed from the Risk Committee")
    needed = overdue[overdue["rating"] == "High"][["issue_id", "supplier", "description",
                                                   "owner", "due", "days_overdue"]]
    st.dataframe(needed, hide_index=True, use_container_width=True)

# --- Supplier register ------------------------------------------------------
with tabs[1]:
    st.subheader("Supplier register")
    f1, f2, f3 = st.columns(3)
    tier_pick = f1.multiselect("Tier", [1, 2, 3], default=[1, 2, 3])
    cat_pick = f2.multiselect("Category", sorted(tiers["category"].unique()))
    search = f3.text_input("Search by name")
    reg = tiers[tiers["tier"].astype(int).isin(tier_pick)]
    if cat_pick:
        reg = reg[reg["category"].isin(cat_pick)]
    if search:
        reg = reg[reg["name"].str.contains(search, case=False)]
    st.dataframe(reg[["supplier_id", "name", "category", "tier", "materiality_score",
                      "data_access", "location", "substitutability", "exit_plan_exists",
                      "contract_end", "business_owner"]],
                 hide_index=True, use_container_width=True)

    st.subheader("Supplier detail")
    pick = st.selectbox("Choose a supplier", tiers.sort_values("name")["name"])
    s = tiers[tiers["name"] == pick].iloc[0]
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Tier", int(s["tier"]))
    d2.metric("Materiality score", int(s["materiality_score"]))
    d3.metric("Annual spend", f"£{int(s['annual_spend_gbp']):,}")
    d4.metric("Contract ends", s["contract_end"])
    st.markdown(f"**Service:** {s['service_description']}  \n"
                f"**Owner:** {s['business_owner']} · **Location:** {s['location']} · "
                f"**Data access:** {s['data_access']} · **Substitutability:** {s['substitutability']}  \n"
                f"**Important business services:** {s['ibs_supported'] or 'none'} · "
                f"**Fourth parties:** {s['fourth_parties'] or 'none'}")
    if s["override_reason"]:
        st.warning(f"Tier override: {s['override_reason']}")

    a = assessments[assessments["supplier_id"] == s["supplier_id"]]
    if len(a):
        st.markdown("**Risk assessment**")
        st.dataframe(colour_cells(a[["domain", "inherent_risk", "control_effectiveness",
                                     "residual_rating", "findings", "failed_key_controls"]],
                                  ["residual_rating"]),
                     hide_index=True, use_container_width=True)
    else:
        st.caption("Tier 3: light-touch checks only, no full assessment.")
    g = gaps[gaps["supplier_id"] == s["supplier_id"]]
    if len(g):
        st.markdown("**Contract gaps**")
        st.dataframe(colour_cells(g[["clause", "priority", "status", "note", "route"]], ["status"]),
                     hide_index=True, use_container_width=True)
    i = issues[issues["supplier_id"] == s["supplier_id"]]
    if len(i):
        st.markdown("**Issues**")
        st.dataframe(i[["issue_id", "description", "rating", "status", "due", "escalate_to"]],
                     hide_index=True, use_container_width=True)

# --- Risk assessment --------------------------------------------------------
with tabs[2]:
    st.subheader("Residual risk by supplier and domain")
    show_figure("residual_heatmap.png")
    st.subheader("Outside risk appetite")
    out = assessments[assessments["outside_appetite"].astype(str) == "True"]
    st.dataframe(out[["name", "tier", "domain", "inherent_risk", "control_effectiveness",
                      "residual_rating", "failed_key_controls", "findings"]],
                 hide_index=True, use_container_width=True)
    st.caption("Residual = inherent risk reduced by control effectiveness. A failed key control "
               "caps a domain at Weak. Tier 1: no High residual risk; Tier 2: no High in cyber, "
               "data, resilience or regulatory.")

# --- Resilience -------------------------------------------------------------
with tabs[3]:
    st.subheader("Important business services and impact tolerances")
    st.dataframe(ibs, hide_index=True, use_container_width=True)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Blast radius")
        show_figure("blast_radius.png")
    with c2:
        st.subheader("Dependencies")
        show_figure("dependency_network.png")
    st.subheader("Scenario tests")
    pick_s = st.selectbox("Scenario", scenarios["scenario"].unique())
    sc = scenarios[scenarios["scenario"] == pick_s]
    st.caption(f"Assumption: {sc['assumption'].iloc[0]}")
    sc_view = sc[["service", "disruption_h", "tolerance_h", "breach", "how_restored"]].copy()
    sc_view["breach"] = sc_view["breach"].map({"True": "Breach", "False": "Within tolerance"})
    st.dataframe(sc_view, hide_index=True, use_container_width=True)

# --- Contracts --------------------------------------------------------------
with tabs[4]:
    st.subheader("Tier 1 contract gaps against the SS2/21 clause checklist")
    show_figure("contract_gaps.png")
    c1, c2 = st.columns([1, 2])
    with c1:
        st.markdown("**Weighted coverage**")
        cov = coverage.copy()
        cov["weighted_coverage"] = (cov["weighted_coverage"].astype(float) * 100).round().astype(int).astype(str) + "%"
        st.dataframe(cov[["name", "weighted_coverage"]], hide_index=True, use_container_width=True)
    with c2:
        st.markdown("**Gaps and remediation route**")
        st.dataframe(colour_cells(gaps[["name", "clause", "priority", "status", "route"]], ["status"]),
                     hide_index=True, use_container_width=True)

# --- Issues -----------------------------------------------------------------
with tabs[5]:
    st.subheader("Issue log")
    show_closed = st.checkbox("Include closed and risk-accepted issues")
    log = issues if show_closed else open_issues
    log = log.sort_values(["overdue", "rating"], ascending=[False, True])

    def flag_overdue(row):
        colour = "background-color: #f4a6a6; color: black" if str(row["overdue"]) == "True" else ""
        return [colour] * len(row)

    cols = ["issue_id", "supplier", "description", "rating", "owner", "due", "status",
            "days_overdue", "escalate_to", "action"]
    st.dataframe(log[cols + ["overdue"]].style.apply(flag_overdue, axis=1),
                 hide_index=True, use_container_width=True, column_order=cols)
    st.caption("Rows in red are overdue. Closing an issue needs evidence; "
               "risk-accepted issues stay under review.")

# --- KRIs -------------------------------------------------------------------
with tabs[6]:
    st.subheader("KRI trends, Jan–Dec 2026")
    show_figure("kri_trends.png")
    st.caption("Jan–Nov values are simulated; December is calculated from the project data.")
    st.subheader("Definitions")
    st.dataframe(kri_defs, hide_index=True, use_container_width=True)

# --- About ------------------------------------------------------------------
with tabs[7]:
    st.subheader("About this project")
    st.markdown("""
A third-party risk management framework for **Northbridge Asset Management**, a fictional
FCA-regulated UK fund manager with 40 suppliers. All companies and data are fictional.

**What it covers**
- Supplier register and important business services (FCA SYSC 15A)
- Materiality assessment and tiering, with documented overrides
- Due diligence questionnaire; inherent, control and residual risk; key controls; risk appetite
- Dependency mapping, blast radius, concentration and scenario testing
- Contract gap analysis against PRA SS2/21 6.4 and an exit plan template
- KRIs with RAG thresholds, an issue log and escalation rules

**Frameworks referenced:** PRA SS2/21 (as best-practice benchmark), FCA SYSC 8 and SYSC 15A,
FCA lessons from the July 2024 CrowdStrike outage.

**Limitations:** fictional data; scenario durations and workarounds are documented assumptions;
KRI history before December is simulated.
""")
