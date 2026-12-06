# Third-Party Risk Management Framework

An end-to-end third-party risk management (TPRM) framework for a fictional UK asset manager, built in Python and aligned to **PRA SS2/21**, **FCA SYSC 8** and **DORA**.

> All suppliers, data and findings are **fictional**. I built this project to learn how third-party risk is managed in practice, from supplier tiering to board-level MI.

**Live dashboard:** [link] · **Author:** James Garcia ([LinkedIn](https://linkedin.com/in/james111garcia))

![Dashboard overview](docs/figures/dashboard_overview.png)

## What it covers

| Stage of the lifecycle | What I built | Key result |
|---|---|---|
| Inventory | 40 suppliers mapped to 6 important business services | Register with deliberate real-world problems |
| Materiality and tiering | Trigger + scoring method with documented overrides | 11 Tier 1, 9 Tier 2, 20 Tier 3 |
| Due diligence and risk assessment | 28-question questionnaire, 6 risk domains, inherent → residual scoring against risk appetite | 7 escalations, including ones a simple average had hidden |
| Resilience and concentration | Dependency network (networkx), blast radius, 5 disruption scenarios vs impact tolerances | 8 of 18 impacts breach tolerance; one cloud provider sits behind 5 suppliers |
| Contracts and exit | Review against 15 regulatory clauses; stressed exit plan | 24 gaps; 8 of 11 critical suppliers weak on exit assistance |
| Monitoring and MI | 10 KRIs with RAG thresholds, issue log, escalation rules, Streamlit dashboard | 8 red KRIs in the first full cycle; 4 overdue issues |
| Governance | TPRM policy and business-owner training deck | Framework written up for the business |

## Key findings
1. **Averages hide failures.** The trading platform supplier scored "Medium" until key-control rules were added. It has no exit plan and an untested recovery plan.
2. **Indirect risk is the big one.** A security vendor with an agent on every device can disrupt all 6 important business services at once, the same pattern as **CrowdStrike (July 2024)**. Its tier was overridden to Tier 1.
3. **Fourth parties create hidden concentration.** Five suppliers rely on the same cloud provider, which the firm has no contract with.
4. **Exit is the weakest area.** Most critical contracts lack enforceable exit assistance.

## Project structure
```
data/        generated datasets (CSV)
src/         build_dataset, tiering, build_questionnaire, assessment,
             dependencies, contracts, monitoring, run_all
app/         Streamlit dashboard
docs/        policy, training deck, exit plan, notes, figures
```

## How to run
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/run_all.py
streamlit run app/app.py
```

## Tools
Python · pandas · NumPy · networkx · matplotlib · Streamlit

## Related project
[Portfolio Market Risk Engine]([link]): VaR, Expected Shortfall, backtesting, stress testing and quantum VaR.
