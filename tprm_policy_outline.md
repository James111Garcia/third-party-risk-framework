# Third-Party Risk Management Policy – outline

Target: 3–4 pages, about 1,200–1,600 words. Write in short, firm sentences ("must", "will"). Keep the detail in the appendices.
[YOU] = write this part yourself.

---

## Document control (table at the top)
- Policy owner: Head of Third-Party Risk (2nd line)
- Accountable executive: SMF24 (Chief Operations Function)
- Approved by: Risk Committee, on behalf of the Board
- Version 1.0 · Effective date · Next review: 12 months (or earlier after regulatory change or a major incident)

## 1. Purpose
- [YOU] 2–3 sentences: why the policy exists (protect clients, important business services and the firm from third-party failure), and the regulation it meets (PRA SS2/21, FCA SYSC 8, DORA where relevant, the critical third parties regime).

## 2. Scope and definitions
- Applies to: all arrangements where a third party provides goods or services to the Firm, including intragroup.
- Out of scope: [YOU] decide (e.g. one-off purchases under £10k with no data access).
- Definitions to include: third party, outsourcing, material outsourcing, fourth party, important business service, impact tolerance.

## 3. Roles and responsibilities (use a table)
| Role | Responsibility |
|---|---|
| Board / Risk Committee | Approves policy and risk appetite; receives MI |
| SMF24 | Accountable for the outsourcing and third-party framework |
| Business owner (1st line) | Owns the relationship and risk; completes tiering; monitors performance |
| Procurement | Runs sourcing; makes sure contract clauses are included |
| Third-Party Risk (2nd line) | Sets the framework, reviews and challenges assessments, reports MI |
| Internal Audit (3rd line) | Independent assurance over the framework |
- [YOU] one sentence on why the business, not risk, owns the risk.

## 4. Risk appetite
- Tier 1: no High residual risk in any domain.
- Tier 2: no High residual risk in cyber, data, resilience, or regulatory and legal.
- Anything outside appetite must be remediated, formally accepted, or exited (see section 9).

## 5. Third-party lifecycle requirements
### 5.1 Planning and materiality assessment
- Every new third party must be tiered before contract (Appendix A).
- Triggers: supports an important business service and hard to replace; or outsourcing supporting 2+ important business services → Tier 1.
- Score: Tier 1 ≥ 11, Tier 2 ≥ 6. Overrides allowed with a documented reason, approved by 2nd line.
- Re-tier on any material change.

### 5.2 Due diligence and risk assessment
- Questionnaire depth by tier (Tier 1 full 28 questions, Tier 2 core questions, Tier 3 basic checks).
- Evidence required for key answers (SOC 2 Type II, ISO 27001, tested BCP).
- Inherent risk → control assessment → residual risk, by domain.
- Failing a key control caps the domain at Weak.

### 5.3 Contracting
- Tier 1 and material outsourcing contracts must include the mandatory clauses (Appendix B): audit and access, sub-outsourcing, data location, incident notification, business continuity, termination, exit assistance.
- Gaps need a remediation route: addendum, renewal, or risk acceptance.

### 5.4 Business continuity and exit
- Tier 1: documented exit plan (stressed and non-stressed), tested recovery plan, mapped to impact tolerances.
- [YOU] one sentence on why exit plans are needed even for "stable" suppliers (Apex lesson).

### 5.5 Ongoing monitoring
- Review frequency: Tier 1 annual, Tier 2 every 2 years, Tier 3 on trigger.
- KRIs monitored monthly, with RAG thresholds (Appendix C).
- Fourth-party and concentration risk reviewed at least annually.

### 5.6 Termination and exit
- [YOU] 2–3 sentences: data return and deletion, transition support, notify regulators if material.

## 6. Concentration and fourth-party risk
- Identify suppliers that share a fourth party (e.g. one cloud provider behind several suppliers).
- [YOU] one sentence using the Stratus example and blast radius.

## 7. Incident and issue management
- Suppliers must notify incidents within contractual timeframes.
- Issues are logged with an owner, due date and severity. High issues are reported to the Risk Committee.

## 8. Regulatory notification
- Notify the PRA/FCA before entering material outsourcing, and of significant changes or failures.

## 9. Escalation, risk acceptance and breaches
- Outside appetite → Head of Third-Party Risk → Risk Committee.
- Risk acceptance: time-limited (max 12 months), signed by an appropriate senior owner, with compensating controls. Risk accepted ≠ closed.
- Policy breaches are reported to 2nd line and recorded as issues.

## 10. Training
- All business owners complete TPRM training on appointment and annually. Completion is tracked.

## 11. Reporting
- Monthly MI to Head of Risk; quarterly to Risk Committee; annual to Board.

## Appendices (link to your project files, don't repeat them)
- A: Tiering methodology (src/tiering.py, part4 notes)
- B: Mandatory contract clauses (data/contract_clauses.csv)
- C: KRI definitions (data/kri_definitions.csv)
