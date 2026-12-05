"""
Builds the fictional dataset for Northbridge Asset Management (Part 3).

Creates:
  data/important_business_services.csv
  data/supplier_inventory.csv

All firms and suppliers are fictional. The data is hand-designed (no
randomness), so every run produces the same files.

Run from the project root:
    python src/build_dataset.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
AS_OF = pd.Timestamp("2026-12-05")   # the "today" the data is built around

# ---------------------------------------------------------------------------
# Important business services (SYSC 15A): what clients rely on, with the
# maximum disruption Northbridge will tolerate.
# ---------------------------------------------------------------------------

IBS_COLUMNS = ["ibs_id", "name", "description", "client_harm_if_disrupted", "impact_tolerance"]

IBS = [
    ("IBS01", "Portfolio management and trading",
     "Make investment decisions and execute trades for client funds",
     "Funds can't react to markets; clients exposed to losses they can't avoid",
     "Ability to trade restored within 1 business day"),
    ("IBS02", "Fund pricing",
     "Calculate and publish daily net asset value (NAV) prices for every fund",
     "Clients can't buy or sell at a fair price",
     "Prices published no later than end of the next business day"),
    ("IBS03", "Client dealing (subscriptions and redemptions)",
     "Process client instructions to invest in and withdraw from funds",
     "Clients can't access their money or invest when they choose",
     "Deals settled no more than 2 business days late"),
    ("IBS04", "Client online account access",
     "Clients view holdings and place instructions through the online portal",
     "Clients can't see or manage their investments",
     "Portal unavailable for no more than 24 hours"),
    ("IBS05", "Client reporting",
     "Issue periodic statements, valuations and tax documents",
     "Clients lack information they need, including for tax returns",
     "Statements issued no more than 5 business days late"),
    ("IBS06", "Regulatory reporting",
     "Submit required reports to the FCA and other authorities",
     "Breach of regulatory obligations; reduced market transparency",
     "Reports submitted no more than 2 business days late"),
]

# ---------------------------------------------------------------------------
# Supplier inventory (the third-party register).
# Fields: id, name, category, service, spend (GBP), contract start, contract end,
# business owner, outsourcing?, data access, location, IBS supported,
# fourth parties, substitutability, exit plan exists?
#
# Deliberate problems built in for later parts to find:
#   - 5 suppliers depend on Stratus Cloud as a fourth party (concentration)
#   - S009 RegReport Pro: contract expired but still in use
#   - S004 Apex Trade Systems: hard to replace, supports trading, no exit plan
#   - S006 Ledgerpoint: India-based, holds UK client personal data
#   - S019 Summit Consulting: highest spend, low importance (tests tiering)
#   - S010 Sentinel Cyber: one security agent on every system (CrowdStrike-style risk)
# ---------------------------------------------------------------------------

SUPPLIER_COLUMNS = [
    "supplier_id", "name", "category", "service_description", "annual_spend_gbp",
    "contract_start", "contract_end", "business_owner", "is_outsourcing",
    "data_access", "location", "ibs_supported", "fourth_parties",
    "substitutability", "exit_plan_exists",
]

SUPPLIERS = [
    # --- Critical and important suppliers (hand-designed) ---
    ("S001", "Stratus Cloud", "Cloud & infrastructure",
     "Primary cloud hosting for core investment and client systems", 950_000,
     "2022-04-01", "2028-03-31", "Chief Technology Officer", "Yes",
     "Client personal data", "UK", "IBS01;IBS02;IBS03;IBS04;IBS05", "", "Hard", "Yes"),
    ("S002", "Meridian Fund Services", "Investment operations",
     "Fund administration and daily NAV calculation", 1_100_000,
     "2021-01-01", "2027-12-31", "Head of Fund Operations", "Yes",
     "Client personal data", "UK", "IBS02;IBS03;IBS05", "Stratus Cloud", "Hard", "Yes"),
    ("S003", "Harbourline Custody", "Investment operations",
     "Custody and safekeeping of fund assets", 780_000,
     "2019-07-01", "2029-06-30", "Head of Fund Operations", "No",
     "Confidential", "UK", "IBS01;IBS03", "Global Settlement Network", "Hard", "Yes"),
    ("S004", "Apex Trade Systems", "Software (SaaS)",
     "Order management and trade execution system", 620_000,
     "2023-02-01", "2028-01-31", "Head of Trading", "Yes",
     "Confidential", "UK", "IBS01", "Stratus Cloud", "Hard", "No"),
    ("S005", "Ticker Data", "Market data",
     "Real-time prices and security reference data", 540_000,
     "2022-10-01", "2027-09-30", "Head of Investment Data", "No",
     "Internal", "UK", "IBS01;IBS02", "Nimbus Cloud", "Moderate", "Yes"),
    ("S006", "Ledgerpoint Transfer Agency", "Investment operations",
     "Transfer agency: investor register and dealing administration", 690_000,
     "2020-05-01", "2027-04-30", "Head of Client Operations", "Yes",
     "Client personal data", "India", "IBS03;IBS05", "Stratus Cloud", "Hard", "Yes"),
    ("S007", "Clientview Portal", "Software (SaaS)",
     "Client online portal and mobile app", 410_000,
     "2023-06-01", "2027-05-31", "Head of Digital", "Yes",
     "Client personal data", "UK", "IBS04", "Stratus Cloud", "Moderate", "Yes"),
    ("S008", "Northstar Payments", "Investment operations",
     "Client payment processing and cash movements", 260_000,
     "2021-09-01", "2027-08-31", "Head of Client Operations", "No",
     "Client personal data", "UK", "IBS03", "", "Hard", "Yes"),
    ("S009", "RegReport Pro", "Software (SaaS)",
     "Regulatory reporting software", 180_000,
     "2023-07-01", "2026-06-30", "Head of Compliance", "Yes",
     "Confidential", "UK", "IBS06", "Nimbus Cloud", "Moderate", "Yes"),
    ("S010", "Sentinel Cyber", "Cyber security",
     "Endpoint protection agent and 24/7 security monitoring on all devices", 310_000,
     "2024-01-01", "2027-12-31", "Chief Information Security Officer", "No",
     "Internal", "US", "IBS01;IBS02;IBS03;IBS04;IBS05;IBS06", "", "Moderate", "No"),
    ("S011", "PrintPost Documents", "Investment operations",
     "Printing and posting of client statements", 120_000,
     "2022-03-01", "2027-02-28", "Head of Client Operations", "Yes",
     "Client personal data", "UK", "IBS05", "", "Easy", "No"),
    ("S012", "Brightline CRM", "Software (SaaS)",
     "Client relationship management system", 230_000,
     "2023-04-01", "2027-03-31", "Head of Distribution", "No",
     "Client personal data", "UK", "IBS04", "Stratus Cloud", "Moderate", "No"),
    ("S013", "Officeflow 365", "Software (SaaS)",
     "Email, documents and collaboration suite", 290_000,
     "2022-02-01", "2027-01-31", "Chief Technology Officer", "No",
     "Confidential", "EU", "IBS01;IBS06", "", "Hard", "No"),
    ("S014", "PayFlex HR", "HR & payroll",
     "Payroll processing and HR records", 150_000,
     "2021-11-01", "2027-10-31", "Head of HR", "Yes",
     "Confidential", "UK", "", "", "Moderate", "No"),
    ("S015", "DataVault Backup", "Cloud & infrastructure",
     "Offsite backup and disaster recovery", 210_000,
     "2022-08-01", "2027-07-31", "Chief Technology Officer", "Yes",
     "Client personal data", "UK", "IBS02;IBS03;IBS04", "Nimbus Cloud", "Moderate", "Yes"),
    ("S016", "Kestrel Risk Analytics", "Software (SaaS)",
     "Portfolio risk analytics platform", 330_000,
     "2024-03-01", "2028-02-29", "Chief Risk Officer", "No",
     "Confidential", "US", "IBS01", "Nimbus Cloud", "Moderate", "No"),
    ("S028", "Nimbus Cloud", "Cloud & infrastructure",
     "Secondary cloud for analytics and disaster recovery", 260_000,
     "2023-01-01", "2027-12-31", "Chief Technology Officer", "Yes",
     "Confidential", "EU", "IBS02", "", "Hard", "Yes"),
    ("S030", "IndexPoint", "Market data",
     "Benchmark index licences used in pricing and client reports", 360_000,
     "2022-02-15", "2027-02-15", "Head of Investment Data", "No",
     "Internal", "US", "IBS02;IBS05", "", "Hard", "No"),
    ("S031", "Telnet Comms", "Cloud & infrastructure",
     "Telephony and network connectivity", 140_000,
     "2021-06-01", "2027-05-31", "Chief Technology Officer", "No",
     "Internal", "UK", "IBS03;IBS04", "", "Moderate", "No"),
    ("S032", "DocuSafe Archive", "Software (SaaS)",
     "Client document storage and e-signature", 95_000,
     "2024-05-01", "2027-04-30", "Head of Client Operations", "No",
     "Client personal data", "US", "IBS03", "Nimbus Cloud", "Moderate", "No"),

    # --- Lower-risk suppliers ---
    ("S017", "Grantley & Co", "Professional services",
     "External audit of the firm and its funds", 420_000,
     "2024-01-01", "2028-12-31", "Chief Financial Officer", "No",
     "Confidential", "UK", "", "", "Moderate", "No"),
    ("S018", "Fairway Legal", "Professional services",
     "Legal advice on fund documentation and regulation", 260_000,
     "2023-01-01", "2027-12-31", "General Counsel", "No",
     "Confidential", "UK", "", "", "Moderate", "No"),
    ("S019", "Summit Consulting", "Professional services",
     "Strategy and change consulting", 1_250_000,
     "2025-09-01", "2026-12-31", "Chief Operating Officer", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S020", "Ironclad Security Testing", "Cyber security",
     "Annual penetration testing", 85_000,
     "2025-01-01", "2027-12-31", "Chief Information Security Officer", "No",
     "Confidential", "UK", "", "", "Easy", "No"),
    ("S021", "Vantage Recruitment", "HR & payroll",
     "Recruitment agency", 140_000,
     "2024-06-01", "2027-05-31", "Head of HR", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S022", "Clearview Cleaning", "Facilities",
     "Office cleaning", 65_000,
     "2023-09-01", "2027-08-31", "Head of Facilities", "No",
     "None", "UK", "", "", "Easy", "No"),
    ("S023", "Greenleaf Catering", "Facilities",
     "Staff catering", 90_000,
     "2024-02-01", "2027-01-31", "Head of Facilities", "No",
     "None", "UK", "", "", "Easy", "No"),
    ("S024", "SecureDoor Facilities", "Facilities",
     "Building security and access control", 110_000,
     "2022-05-01", "2027-04-30", "Head of Facilities", "No",
     "Internal", "UK", "", "", "Moderate", "No"),
    ("S025", "Pinnacle Print", "Facilities",
     "Office printers and managed print", 40_000,
     "2023-03-01", "2027-02-28", "Head of Facilities", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S026", "Courier Express", "Facilities",
     "Courier and post room services", 25_000,
     "2024-04-01", "2027-03-31", "Head of Facilities", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S027", "Helix IT Support", "Cloud & infrastructure",
     "Outsourced IT service desk", 230_000,
     "2023-10-01", "2027-09-30", "Chief Technology Officer", "Yes",
     "Internal", "India", "", "", "Moderate", "No"),
    ("S029", "Quantis ESG Data", "Market data",
     "ESG ratings data", 120_000,
     "2024-07-01", "2027-06-30", "Head of Investment Data", "No",
     "Internal", "UK", "IBS01", "", "Easy", "No"),
    ("S033", "LearnHub", "Software (SaaS)",
     "Staff training and compliance e-learning", 35_000,
     "2024-01-01", "2026-12-31", "Head of HR", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S034", "TravelWise", "Facilities",
     "Business travel booking", 30_000,
     "2023-11-01", "2027-10-31", "Head of Facilities", "No",
     "Internal", "UK", "", "", "Easy", "No"),
    ("S035", "Brightwater Insurance Brokers", "Professional services",
     "Corporate insurance broking", 45_000,
     "2024-03-01", "2027-02-28", "Chief Financial Officer", "No",
     "Confidential", "UK", "", "", "Easy", "No"),
    ("S036", "Coastline Translation", "Professional services",
     "Translation of fund documents", 20_000,
     "2024-09-01", "2027-08-31", "Head of Distribution", "No",
     "Confidential", "UK", "", "", "Easy", "No"),
    ("S037", "Metro Office Supplies", "Facilities",
     "Stationery and office supplies", 15_000,
     "2023-01-01", "2027-12-31", "Head of Facilities", "No",
     "None", "UK", "", "", "Easy", "No"),
    ("S038", "Insight Survey Co", "Professional services",
     "Client satisfaction surveys", 30_000,
     "2025-02-01", "2027-01-31", "Head of Distribution", "No",
     "Client personal data", "UK", "", "", "Easy", "No"),
    ("S039", "Quorum Board Portal", "Software (SaaS)",
     "Board meeting papers and voting software", 25_000,
     "2024-06-01", "2027-05-31", "Company Secretary", "No",
     "Confidential", "UK", "", "", "Moderate", "No"),
    ("S040", "Atlas Shredding", "Facilities",
     "Confidential waste destruction", 12_000,
     "2023-07-01", "2027-06-30", "Head of Facilities", "No",
     "Confidential", "UK", "", "", "Easy", "No"),
]


def build():
    DATA.mkdir(exist_ok=True)

    ibs = pd.DataFrame(IBS, columns=IBS_COLUMNS)
    suppliers = pd.DataFrame(SUPPLIERS, columns=SUPPLIER_COLUMNS).sort_values("supplier_id")
    for col in ["contract_start", "contract_end"]:
        suppliers[col] = pd.to_datetime(suppliers[col])

    # Basic checks: unique ids, valid IBS references, valid categories
    assert suppliers["supplier_id"].is_unique, "Duplicate supplier IDs"
    known_ibs = set(ibs["ibs_id"])
    for sid, refs in zip(suppliers["supplier_id"], suppliers["ibs_supported"]):
        for ref in filter(None, refs.split(";")):
            assert ref in known_ibs, f"{sid} references unknown service {ref}"

    ibs.to_csv(DATA / "important_business_services.csv", index=False)
    suppliers.to_csv(DATA / "supplier_inventory.csv", index=False, date_format="%Y-%m-%d")

    # Summary, so you can see the deliberate problems are present
    stratus = suppliers["fourth_parties"].str.contains("Stratus Cloud")
    expired = suppliers["contract_end"] < AS_OF
    print(f"Wrote {len(ibs)} important business services and {len(suppliers)} suppliers to {DATA}")
    print(f"Suppliers relying on Stratus Cloud as a fourth party: {stratus.sum()}")
    print(f"Expired contracts as at {AS_OF.date()}: {', '.join(suppliers.loc[expired, 'name'])}")
    print("Hard to replace with no exit plan:",
          ", ".join(suppliers.query("substitutability == 'Hard' and exit_plan_exists == 'No'")["name"]))
    print("Client personal data held outside the UK/EU:",
          ", ".join(suppliers.query("data_access == 'Client personal data' and location not in ['UK', 'EU']")["name"]))


if __name__ == "__main__":
    build()
