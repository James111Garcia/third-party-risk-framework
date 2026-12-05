# Exit plan: Apex Trade Systems (S004)

*Template. Facts from the project data are filled in. Sections marked **[YOU]** need your judgment.*
*All companies and data are fictional.*

| | |
|---|---|
| Plan owner (first line) | Head of Trading |
| Risk oversight (second line) | Third-Party Risk team |
| Approved by | **[YOU]** e.g. Chief Operating Officer (SMF24) |
| Last reviewed / tested | Not yet tested |
| Next test due | **[YOU]** |

## 1. Why this plan is needed

- **Service:** order management and trade execution system.
- **Important business service supported:** IBS01, portfolio management and trading.
- **Impact tolerance:** ability to trade restored within **1 business day (24 hours)**.
- **Tier:** 1 (automatic trigger: supports an important business service and is hard to replace).
- **Substitutability:** Hard. **Contract ends:** 31 January 2028. **Annual spend:** £620,000.
- **Fourth party:** runs on Stratus Cloud (a Stratus outage takes Apex down too).

**Known weaknesses (Parts 5 and 7):**
- Apex's own recovery plan has **never been tested** (key control R2 failed).
- Contract has **no exit assistance** (CL09) and **no source code escrow** (CL11).
- Contract allows incident notice in 72 hours, not 24 (CL06).
- Northbridge had **no exit plan** until this one.

## 2. Exit triggers

*What would start this plan. Write 4–6, mixing events and KRIs.* **[YOU]**

Examples to adapt:
- Apex enters administration or announces it will close
- Trading unavailable for more than X hours
- More than X service-level breaches in a quarter
- A serious security breach at Apex affecting Northbridge
- Regulator instructs Northbridge to exit
- Apex is acquired by a company that fails Northbridge's due diligence

## 3. Exit options

*Compare at least three. Fill in your assessment.* **[YOU]**

| Option | How it works | Time to restore trading | Cost | Main risks |
|---|---|---|---|---|
| A. Broker-assisted trading | Traders phone or message orders to brokers directly | Hours | Low | Slow, manual, error-prone; only workable for a short period |
| B. Alternative OMS provider | Move to another order management system | | | |
| C. Escrowed source code | Run Apex's software ourselves using escrowed code | | | Not currently possible: no escrow clause |

*Which option covers the first 24 hours? Which is the long-term solution?*

## 4. Stressed exit: timeline

*Apex fails suddenly. What happens, who does it, by when?* **[YOU]**

| When | Action | Owner |
|---|---|---|
| First 2 hours | Confirm the failure; invoke this plan; switch to broker-assisted trading | Head of Trading |
| First 24 hours | | |
| First week | | |
| First month | | |
| Months 2–6 | | |

*Check: does trading stay within the 24-hour tolerance? If not, say what would need to change.*

## 5. Non-stressed exit

*A planned move, e.g. at contract end in January 2028.* **[YOU]**
- How much notice is needed?
- How long would migration to a new system take?
- When must the decision be made, working back from January 2028?

## 6. Data and technology

**[YOU]**
- What data must be retrieved? (open orders, trade history, positions, audit trail)
- In what format, and how quickly?
- How do you get it if Apex has failed? (link to the missing CL11 clause)

## 7. People and communication

**[YOU]**
- Who must be told, and in what order? (traders, risk, compliance, brokers, clients if affected, the FCA)
- Who can approve the switch to the fallback option?

## 8. Cost and resources

**[YOU]** Rough estimate: extra staff time, new system licences, project costs, broker fees.

## 9. Actions to make this plan workable

*The gaps that must be fixed for this plan to succeed.* **[YOU]**

| Action | Owner | Deadline |
|---|---|---|
| Seek contract addendum for exit assistance (CL09) | Head of Procurement | |
| Negotiate source code escrow (CL11) | | |
| Require Apex to test its recovery plan, with Northbridge observing (R2) | | |
| Document and test the broker-assisted trading procedure | | |
| Identify and pre-assess at least one alternative OMS provider | | |

## 10. Testing and success criteria

**[YOU]**
- **Test method:** e.g. a tabletop exercise walking through Section 4.
- **Success criteria:** trading restored within 24 hours; no lost or duplicated orders; cost within £X.
- **Test frequency:** at least annually, and after any major change.
