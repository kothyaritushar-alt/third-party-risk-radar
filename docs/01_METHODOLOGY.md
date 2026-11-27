# Methodology & Procedure — Third-Party Risk Radar

This document explains **how** the NexoraPay vendor risk assessment program was run, step by step, and **why** each design choice was made. Every number in the workbook and the Python engine follows the rules below.

> **Scenario.** NexoraPay Technologies is a fictional Indian FinTech/SaaS company (payments + merchant onboarding). It relies on 12 third parties. Management asked the IT Risk team to answer three questions: *Which vendors expose us most? Are their controls good enough? What must be fixed, by whom and by when?*

---

## 0. Framework alignment

| Framework | What it requires | Where it shows up in this project |
|---|---|---|
| ISO/IEC 27001:2022 — A.5.19 to A.5.23 | Supplier security policy, security in agreements, ICT supply chain, monitoring of supplier services, cloud services | Whole lifecycle; questionnaire mapped to Annex A |
| NIST CSF 2.0 — GV.SC (Supply Chain Risk Management) | Know your suppliers, prioritise by criticality, put requirements in contracts, assess and monitor them, plan for exit | Tiering (GV.SC-04), contract clauses (GV.SC-05), assessment (GV.SC-07), exit (GV.SC-10) |
| India DPDP Act 2023 + DPDP Rules 2025 | Fiduciary stays responsible for processors (s.8(1)-(2)); reasonable safeguards incl. 1-year logs (Rule 6); breach intimation, detailed report within 72 h (Rule 7); erasure (s.8(7)) | Questions B1, C1, E1, F2, I1, I2 |
| CERT-In Directions (Apr 2022) | Report cyber incidents within 6 hours; keep ICT logs 180 days | Drives the 24-hour vendor notification requirement (F2) and log retention (E1) |
| RBI outsourcing / payment guidelines | Due diligence, BCP, audit rights and data localisation for regulated outsourcing | Regulatory-exposure factor, G1, H3 |

---

## The 8-step lifecycle

```
 1 Inventory ─► 2 Inherent risk ─► 3 Questionnaire ─► 4 Evidence review
                                                            │
 8 Concentration ◄─ 7 Remediation ◄─ 6 Residual risk ◄─ 5 Control effectiveness
                         │
                         └─► Ongoing monitoring (review cycle set by residual rating)
```

### Step 1 — Build the vendor inventory
**Goal:** you cannot manage a vendor you don't know about.

For each vendor record: service provided, business services it supports, data shared, contract value and dates, relationship owner, and **where it is hosted** (its own provider = the *fourth party*).

*Sheet:* `Vendor Inventory` · *Data:* `data/vendors.csv`

### Step 2 — Score inherent risk (before looking at any controls)
**Goal:** decide how much scrutiny each vendor deserves. Inherent risk = the risk if the vendor had *no* controls at all.

Each vendor is scored 1–5 on five factors:

| Factor | Weight | 1 | 3 | 5 |
|---|---|---|---|---|
| Data Sensitivity | 30% | Public / none | Internal or limited PII | Card, KYC, financial or bulk PII |
| Business Criticality | 25% | Nice to have | Degraded service if down | Revenue / customer service stops |
| System Access / Integration | 20% | No access | API / SSO integration | Privileged or production access |
| Regulatory Exposure | 15% | None | DPDP personal data | RBI / PCI DSS / CERT-In in scope |
| Substitutability | 10% | Easy to replace | 3–6 months to replace | No ready alternative |

```
Inherent score = (Σ factor × weight) × 20        → range 20 – 100
Tier:  ≥80 Critical · 60–79 High · 40–59 Medium · <40 Low
```

The tier sets the **due-diligence depth**: Critical → full questionnaire + evidence + walkthrough; High → full questionnaire + evidence; Medium → full questionnaire, evidence sampled; Low → 8-question *Lite* questionnaire.

**Result:** 2 Critical, 6 High, 3 Medium, 1 Low.

### Step 3 — Issue the security questionnaire
30 questions in 9 weighted domains (see [`02_VENDOR_SECURITY_QUESTIONNAIRE.md`](02_VENDOR_SECURITY_QUESTIONNAIRE.md)):

| Domain | Weight | Domain | Weight |
|---|---|---|---|
| A. Governance & Assurance | 15% | F. Incident Response & Breach Notification | 15% |
| B. Identity & Access Management | 15% | G. Business Continuity & DR | 10% |
| C. Data Protection & Encryption | 15% | H. Sub-processor / Fourth-Party Risk | 10% |
| D. Vulnerability & Patch Management | 10% | I. Privacy & Data Governance | 5% |
| E. Logging & Monitoring | 5% | | |

Four questions are **critical controls** — failures that no amount of good scores elsewhere can compensate for: **A1** independent assurance (ISO 27001 / SOC 2), **B1** MFA, **C1** encryption at rest, **F2** 24-hour breach notification.

### Step 4 — Validate answers against evidence
A vendor saying "yes" is not the same as a vendor proving it. Every answer is classified by the assessor:

| Response | Score | Meaning |
|---|---|---|
| Yes – Evidence Verified | 100% | Control exists **and** evidence was reviewed |
| Yes – Self-Attested | 60% | Vendor claims it, but no evidence → **documentation gap** |
| Partial | 40% | Partly implemented, or evidence shows gaps |
| No | 0% | Not implemented |
| N/A | excluded | Out of scope — removed from the denominator |

The 60% for self-attestation is deliberate: it is how *documentation gaps* lower a vendor's score without treating them as outright failures. Documents requested (SOC 2, ISO certificate, PCI AOC, pen test, DR test, sub-processor list, DPA, cyber insurance) are logged in `Evidence Tracker`, giving an **evidence-completeness %** per vendor.

### Step 5 — Calculate control effectiveness (CE)
```
Domain score = average of the applicable question scores in that domain
CE %         = Σ (domain weight × domain score) / Σ (weights of domains actually assessed)
Rating:  ≥85% Strong · 70–84% Satisfactory · 50–69% Needs Improvement · <50% Weak
```
Dividing by the weights of *assessed* domains keeps Lite-questionnaire vendors comparable.

### Step 6 — Derive residual risk
Residual risk = what is left after controls. It is read from a matrix rather than a formula so that a reviewer can check any rating at a glance:

| Inherent ↓ / CE → | Strong | Satisfactory | Needs Improvement | Weak |
|---|---|---|---|---|
| **Critical** | Medium | High | Critical | Critical |
| **High** | Low | Medium | High | Critical |
| **Medium** | Low | Low | Medium | High |
| **Low** | Low | Low | Low | Medium |

**Critical-control override:** if a Critical/High-inherent vendor has a *Partial* or *No* on any critical control, residual risk cannot be lower than **High**, whatever the matrix says.

The residual rating then drives the oversight model:

| Residual | Treatment | Reassess every | Remediation SLA |
|---|---|---|---|
| Critical | Mitigate — escalate to Risk Committee | 3 months | 30 days |
| High | Mitigate — remediation plan required | 6 months | 60 days |
| Medium | Mitigate / monitor | 12 months | 90 days |
| Low | Accept — standard monitoring | 24 months | 180 days |

#### Worked example 1 — PayStream Gateway (payment processor)
- Inherent: DS 5, BC 5, SA 4, RE 5, SU 4 → (1.50 + 1.25 + 0.80 + 0.75 + 0.40) × 20 = **94 → Critical**
- Domain scores: Governance 52%, IAM 80%, Data 80%, Vuln 55%, Logging 60%, IR 47%, BCP/DR 40%, Sub-processors 20%, Privacy 50%
- CE = (15×0.52 + 15×0.80 + 15×0.80 + 10×0.55 + 5×0.60 + 15×0.467 + 10×0.40 + 10×0.20 + 5×0.50) / 100 = **55.8% → Needs Improvement**
- Matrix: Critical × Needs Improvement = **Critical residual**. Driver: 26 of 30 answers were self-attested (17) or Partial/No (9), and only 1 of 7 requested documents was valid (14% evidence completeness) — mostly *documentation gaps*, not proven failures.

#### Worked example 2 — VeriKYC Solutions (override in action)
- Inherent 78 (High); CE 87.7% (Strong) → matrix says **Low**.
- But F2 (breach notification) is *Partial*: the contract allows 72 hours, NexoraPay needs 24.
- Override applies → **High**. A strong average must not hide a broken critical control.

### Step 7 — Track remediation to closure
Each Partial/No answer (and every critical-control gap) becomes a finding in `Remediation Tracker` with: ISO reference, risk rating, required action, vendor owner, NexoraPay owner, due date (date raised + SLA), status, retest result, and latest update.

Finding rating rules: critical control → rated by the vendor's inherent tier (Critical/High); a *No* → High if the vendor's residual is Critical/High, else Medium; a *Partial* → Medium if residual is Critical/High, else Low.

`Tracked status` is a formula: anything not *Closed* and past its due date shows **Overdue** automatically. A finding is only closed after **retesting** the evidence. Ratings in the register reflect the assessment date; closed findings are re-rated at the next scheduled review.

### Step 8 — Analyse concentration & fourth-party risk
Vendor-by-vendor scoring misses shared dependencies. Three lenses were used:
1. **Hosting dependency** — how many vendors (and which critical business services) sit on the same cloud provider.
2. **Herfindahl-Hirschman Index (HHI)** — sum of squared % shares of spend (0–10,000). Above 2,500 is conventionally "highly concentrated" and 1,500–2,500 "moderately concentrated" (2010 US Horizontal Merger Guidelines; the 2023 Guidelines use a stricter 1,800 threshold). It is borrowed here as a simple yardstick, not a regulatory test.
3. **Single-source services** — business services with no alternative provider (e.g. one payment gateway).

---

## Assumptions & limitations
- All organisations, vendors, responses and documents are **synthetic**; they were designed to be realistic, not to describe any real company.
- Weights, bands and SLAs are professional judgement calibrated for a mid-size regulated FinTech; they sit on the `Methodology` sheet so they can be changed and the whole portfolio re-rates.
- Questionnaire-based assessment relies on vendor honesty; evidence validation, right-to-audit clauses and continuous monitoring (security ratings, news, breach feeds) are the compensating controls in a real program.
- Residual ratings are a point-in-time view (findings issued 9-Oct-2026, tracker as of 25-Nov-2026).
