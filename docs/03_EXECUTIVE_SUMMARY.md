# Executive Summary — Third-Party Risk Assessment, NexoraPay Technologies

**To:** Chief Information Security Officer; IT Risk Committee  
**From:** IT Risk & Compliance (Third-Party Risk)  
**Assessment cycle:** September–October 2026 · findings issued 9-Oct-2026 · status as of 25-Nov-2026  
**Classification:** Internal — simulated portfolio exercise

---

## 1. Bottom line

- **1 vendor is Critical residual risk:** **PayStream Gateway**, our only payment gateway. Its controls may well exist, but it has not proven them: SOC 2 report expired, PCI DSS AOC past renewal, no DR test, unsigned DPA, sub-processors undisclosed. Its contract renews on **31-Dec-2026**.
- **3 vendors are High residual risk:** VeriKYC Solutions, PeopleLedger HR and Campaignly.
- **NimbusCore Cloud is a single point of failure.** Its own controls are strong, but it hosts our production platform **and 6 of our other 11 vendors**, including the payment gateway and KYC provider. 6 of 11 business services depend on it.
- **44 findings raised; 35 open, 2 overdue** — both overdue items are PayStream critical controls.

## 2. Scope and approach
12 vendors across cloud infrastructure, payments, KYC, CRM, HR/payroll, security tooling, DevOps, collaboration, support, marketing, finance and facilities. Each vendor was:
1. profiled for **inherent risk** (data sensitivity, criticality, access, regulatory exposure, substitutability);
2. sent a **30-question security questionnaire** (ISO/IEC 27001:2022, NIST CSF 2.0, DPDP Act/Rules 2025, CERT-In mapped);
3. asked for **evidence**, with each answer validated as *Verified*, *Self-Attested*, *Partial* or *No*;
4. rated for **residual risk** with a matrix plus a critical-control override.

Full method: [`01_METHODOLOGY.md`](01_METHODOLOGY.md).

## 3. Portfolio results

| Vendor | Service | Inherent | Control eff. | Residual | Next review |
|---|---|---|---|---|---|
| PayStream Gateway | Payment processing | Critical (94) | 55.8% Needs Improvement | **Critical** | Jan-2027 |
| VeriKYC Solutions | Digital / video KYC | High (78) | 87.7% Strong | **High** ▲ | Apr-2027 |
| PeopleLedger HR | HR & payroll | High (63) | 69.6% Needs Improvement | **High** | Apr-2027 |
| Campaignly | Marketing automation | Medium (42) | 38.8% Weak | **High** | Apr-2027 |
| NimbusCore Cloud | Cloud infrastructure | Critical (98) | 97.7% Strong | Medium | Oct-2027 |
| Relaytix CRM | CRM | High (64) | 83.8% Satisfactory | Medium | Oct-2027 |
| TicketWave Support | Support helpdesk | Medium (53) | 68.7% Needs Improvement | Medium | Oct-2027 |
| SentinelEdge MDR | Managed detection & response | High (73) | 91.3% Strong | Low | Oct-2028 |
| CodeHarbor DevOps | Source code & CI/CD | High (66) | 97.7% Strong | Low | Oct-2028 |
| MailNest Workspace | Email & collaboration | High (62) | 98.7% Strong | Low | Oct-2028 |
| LedgerLite Finance | Accounting / ERP | Medium (54) | 87.8% Strong | Low | Oct-2028 |
| OfficeNest Facilities | Facilities (Lite) | Low (26) | 50.8% Needs Improvement | Low | Oct-2028 |

▲ Raised from Low to High by the critical-control override (breach-notification window of 72 h against our 24 h requirement — since fixed by contract addendum, to be re-rated at next review).

**Movement:** inherent Critical/High = 8 vendors → residual Critical/High = 4 vendors. Strong, evidenced controls brought three High-inherent vendors down to Low (SentinelEdge, CodeHarbor, MailNest) and NimbusCore from Critical to Medium. Campaignly moved the other way — Medium inherent, but High residual because its controls are Weak.

![Risk radar](../outputs/charts/01_risk_radar.png)

## 4. Key findings

| # | Finding | Vendors | Why it matters |
|---|---|---|---|
| 1 | **Expired or missing independent assurance** (SOC 2 / ISO / PCI AOC) | PayStream, Campaignly | We cannot show regulators or auditors that our payment and consent data is protected by a tested control set. |
| 2 | **Breach-notification clauses weaker than 24 h** | PayStream, VeriKYC (fixed), OfficeNest | CERT-In expects incidents reported within 6 h and DPDP Rule 7 requires a detailed report to the Board within 72 h; we can't meet either if a vendor tells us late. |
| 3 | **No disaster-recovery test in the last 12 months** | PayStream, PeopleLedger, TicketWave, Campaignly | Recovery times for payments and payroll are unproven. |
| 4 | **Fourth parties unknown or unassessed** | PayStream, PeopleLedger, TicketWave, Campaignly | We are accountable under DPDP s.8 for processing done on our behalf, including by sub-processors. |
| 5 | **Over-retention of personal data** | VeriKYC (KYC videos 8 yrs), TicketWave (call recordings indefinitely) | Conflicts with DPDP erasure obligations (s.8(7), Rule 8). |
| 6 | **Short or no log retention** (none to 180 days) | VeriKYC, PeopleLedger, TicketWave, Campaignly | Below the 1-year retention in DPDP Rule 6; limits investigations. |

## 5. Concentration risk

| Lens | Result | Reading |
|---|---|---|
| Vendors on NimbusCore Cloud | 7 of 12 (incl. our production) | One regional outage stops payments **and** onboarding at the same time |
| Spend exposed to NimbusCore | 81% | |
| HHI by hosting provider | ~6,800 | Highly concentrated (well above 2,500) |
| HHI by direct vendor spend | ~2,050 | Moderate on the 1,500–2,500 band; top 3 vendors = 68% of spend |
| Payment gateways | 1 (PayStream) | No failover path for revenue |

![Concentration](../outputs/charts/04_concentration.png)

## 6. Remediation status (as of 25-Nov-2026)

| Rating | Overdue | Open | In progress | Closed |
|---|---|---|---|---|
| Critical | 2 | 0 | 1 | 0 |
| High | 0 | 5 | 10 | 4 |
| Medium | 0 | 3 | 10 | 5 |
| Low | 0 | 1 | 3 | 0 |

Closed and retested: VeriKYC 24-hour breach clause, Campaignly MFA enforcement, and 7 others.

## 7. Decisions requested from the Risk Committee
1. **Make PayStream's renewal conditional** on: SOC 2 Type II bridge letter or new report, current PCI DSS v4.0 AOC, signed DPA, 24-hour breach clause and a DR test date. If not met by 15-Dec-2026, approve a short-term extension only, with a formal risk acceptance signed by the Head of Payments (INT-004).
2. **Fund a secondary payment gateway** with smart routing (INT-001) and **multi-region DR plus an exit plan for NimbusCore** (INT-002).
3. **Approve the TPRM clause library** (24-h notification, right to audit, sub-processor notice, exit and deletion) for all new and renewing contracts (INT-003).
4. **Campaignly:** approve a 90-day remediation window; if SOC 2 work does not start, move consent data to an assured provider at the Apr-2027 renewal.

## 8. Next steps
- Re-rate VeriKYC and Campaignly after retests (expected Q1-2027).
- Quarterly review of PayStream; monthly status of overdue items to the CISO.
- Add continuous monitoring (external security ratings, breach news) for Critical/High vendors.
