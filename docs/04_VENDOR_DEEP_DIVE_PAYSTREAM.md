# Vendor Risk Assessment Memo — PayStream Gateway (V02)

| | |
|---|---|
| **Service** | Payment gateway, card tokenisation and settlement for all merchant payments |
| **Business services** | Payments (revenue-critical) |
| **Data shared** | Cardholder data, transaction data, merchant bank details |
| **Hosting (4th party)** | NimbusCore Cloud — the same provider that hosts NexoraPay production |
| **Relationship owner** | Head of Payments |
| **Contract** | 01-Jul-2023 → **31-Dec-2026** (renewal pending) · ACV INR 120 lakh |
| **Assessment** | Full questionnaire + evidence review + walkthrough · findings issued 09-Oct-2026 |

## 1. Rating summary

| Measure | Result |
|---|---|
| Inherent risk | **94 / 100 — Critical** (Data 5 · Criticality 5 · Access 4 · Regulatory 5 · Substitutability 4) |
| Control effectiveness | **55.8% — Needs Improvement** |
| Evidence completeness | **14%** (1 of 7 applicable documents valid — cyber insurance only) |
| Critical-control gaps | 2 (A1 assurance, F2 breach notification) |
| **Residual risk** | **Critical** → escalate to Risk Committee · reassess every 3 months · 30-day SLA on critical findings |

## 2. Why the residual risk is Critical
PayStream is not known to have suffered a breach, and several of its controls are probably in place. The problem is that **NexoraPay cannot prove it**. Of 30 answers, only 4 were backed by evidence; 17 were self-attested and 9 were Partial/No. For our most critical, PCI-scoped vendor, an unproven control has to be treated as a risk.

| Domain | Score | What we found |
|---|---|---|
| Governance & Assurance | 52% | SOC 2 Type II period ended Aug-2025, no bridge letter; PCI DSS AOC dated Jul-2025 past annual renewal; pen-test summary not shared |
| Identity & Access | 80% | MFA and SSO evidenced; access reviews and leaver process self-attested |
| Data Protection | 80% | Encryption at rest/in transit evidenced (tokenisation); key management self-attested |
| Vulnerability Mgmt | 55% | Code review only — no SAST/DAST in pipeline |
| Logging & Monitoring | 60% | Self-attested only |
| Incident Response | 47% | IR plan never tested; contract says "without undue delay" — no 24-hour SLA |
| BCP / DR | 40% | **No DR test in 12 months**; single-region deployment on NimbusCore |
| Sub-processors | 20% | Sub-processor list not provided after two requests; no assessment of own suppliers |
| Privacy | 50% | DPA drafted but **unsigned**; only generic confidentiality clause in MSA |

## 3. Compounding factors
- **Single gateway:** all merchant payments route through PayStream; no failover.
- **Correlated failure:** PayStream and NexoraPay production both run on NimbusCore Cloud. A NimbusCore regional outage takes both down at once.
- **Regulatory exposure:** cardholder data (PCI DSS), payment-system regulation (RBI), personal data (DPDP), incident reporting (CERT-In 6-hour rule). A 'without undue delay' clause leaves NexoraPay unable to meet those clocks.

## 4. Findings and required actions

| ID | Rating | Finding | Action | Due | Status |
|---|---|---|---|---|---|
| TPR-001 | Critical | SOC 2 Type II expired, no bridge letter | Provide bridge letter / new report | 08-Nov-2026 | **Overdue** |
| TPR-005 | Critical | No 24-h breach-notification clause | Contract amendment | 08-Nov-2026 | **Overdue** (in progress with vendor legal) |
| TPR-006 | High | No DR test | Full DR test within 90 days | 08-Dec-2026 | In progress |
| TPR-007 | High | Sub-processor list not provided | Provide list + change-notification clause | 08-Dec-2026 | Open |
| TPR-008 | High | Own sub-processors not assessed | Implement sub-processor assessment | 08-Dec-2026 | In progress |
| TPR-002 | Medium | PCI DSS AOC past renewal | Provide v4.0 AOC (QSA scheduled Dec-2026) | 07-Jan-2027 | In progress |
| TPR-004 | Medium | IR plan untested | Annual tabletop exercise | 07-Jan-2027 | In progress |
| TPR-009 | Medium | DPA unsigned | Execute DPDP-aligned DPA | 07-Jan-2027 | Open |
| TPR-003 | Medium | No SAST/DAST | Add to CI/CD | 07-Jan-2027 | Closed — retest pass |

## 5. Recommendation
1. **Conditional renewal (INT-004, due 15-Dec-2026):** renew only once PayStream provides a SOC 2 bridge letter, a current PCI AOC, a signed DPA with a 24-hour breach clause, and a committed DR-test date.
2. **If conditions are not met:** a 3-month extension only, with a formal **risk acceptance** signed by the Head of Payments and noted by the CISO.
3. **Reduce dependency:** onboard a secondary payment gateway with smart routing (INT-001, Mar-2027).
4. **Monitoring:** quarterly reassessment; monthly overdue report to the CISO; residual rating to be re-evaluated once TPR-001 and TPR-005 close.

*Prepared by: IT Risk & Compliance (TPRM) · simulated organisation — all details fictional.*
