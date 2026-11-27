# Third-Party Risk Radar — Vendor Risk Assessment Program

**An end-to-end Third-Party Risk Management (TPRM) program for a simulated Indian FinTech, built the way an IT Risk / GRC analyst would run it: inventory → inherent risk → security questionnaire → evidence validation → control effectiveness → residual risk → remediation → concentration analysis.**

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Excel](https://img.shields.io/badge/Excel-live%20formulas-green) ![ISO 27001](https://img.shields.io/badge/ISO%2FIEC%2027001-2022-lightgrey) ![NIST CSF](https://img.shields.io/badge/NIST%20CSF-2.0-lightgrey) ![DPDP](https://img.shields.io/badge/India%20DPDP-Act%202023%20%2B%20Rules%202025-orange)

> ⚠️ **Simulated engagement.** *NexoraPay Technologies* and all 12 vendors are fictional. Responses, documents and figures are synthetic and were designed to demonstrate methodology. Any resemblance to real companies is coincidental.

---

## The scenario
NexoraPay Technologies (FinTech / SaaS, India) processes merchant payments and onboards customers through digital KYC. It depends on 12 third parties: cloud hosting, a payment gateway, KYC, CRM, HR/payroll, managed security, DevOps, collaboration, helpdesk, marketing, finance and facilities. The IT Risk team was asked:

1. Which vendors expose us most?
2. Are their security controls good enough, and can they prove it?
3. What has to be fixed, by whom and by when?
4. Are we too dependent on any single provider?

## Key results

| | |
|---|---|
| Vendors assessed | **12** (2 Critical, 6 High, 3 Medium, 1 Low inherent) |
| Residual risk after controls | **1 Critical · 3 High · 3 Medium · 5 Low** |
| Highest-risk vendor | **PayStream Gateway** — Critical: expired SOC 2, PCI AOC past renewal, no DR test, unsigned DPA, 14% evidence completeness |
| Findings raised | **44** (40 vendor + 4 internal) · 35 open · **2 overdue** |
| Concentration | **7 of 12 vendors** (incl. production) on one cloud provider · hosting HHI ≈ **6,800** · 6 of 11 business services exposed |

| Risk radar | Residual risk matrix |
|---|---|
| ![](outputs/charts/01_risk_radar.png) | ![](outputs/charts/02_residual_matrix.png) |

| Control effectiveness by domain | Remediation status |
|---|---|
| ![](outputs/charts/03_domain_heatmap.png) | ![](outputs/charts/05_remediation_status.png) |

## Methodology at a glance

| Step | What happens | Output |
|---|---|---|
| 1. Inventory | Record service, data shared, business services, contract, hosting (4th party) | `Vendor Inventory` |
| 2. Inherent risk | 5 weighted factors (data sensitivity 30%, criticality 25%, access 20%, regulatory 15%, substitutability 10%) → score 20–100 → tier | Tier sets due-diligence depth |
| 3. Questionnaire | 30 questions, 9 weighted domains, mapped to ISO 27001:2022, NIST CSF 2.0, DPDP & CERT-In | [`docs/02`](docs/02_VENDOR_SECURITY_QUESTIONNAIRE.md) |
| 4. Evidence validation | Verified 100% · Self-attested 60% · Partial 40% · No 0% · N/A excluded | `Responses`, `Evidence Tracker` |
| 5. Control effectiveness | Weighted domain average → Strong / Satisfactory / Needs Improvement / Weak | `Control Scoring` |
| 6. Residual risk | Inherent tier × CE matrix **+ critical-control override** (MFA, encryption, assurance, 24-h breach notice) | `Risk Register` |
| 7. Remediation | Finding per gap, SLA by rating (30/60/90/180 days), owner, retest, auto-Overdue flag | `Remediation Tracker` |
| 8. Concentration | Fourth-party hosting map, HHI, single-source services | `Concentration` |

Full procedure with worked examples: **[docs/01_METHODOLOGY.md](docs/01_METHODOLOGY.md)**

## Repository structure
```
third-party-risk-radar/
├── workbook/
│   └── Third_Party_Risk_Radar_NexoraPay.xlsx   ← main deliverable (11 sheets, ~2,500 live formulas)
├── docs/
│   ├── 01_METHODOLOGY.md                       ← how and why: scoring model, worked examples
│   ├── 02_VENDOR_SECURITY_QUESTIONNAIRE.md     ← 30-question questionnaire with control mappings
│   ├── 03_EXECUTIVE_SUMMARY.md                 ← Risk Committee report
│   └── 04_VENDOR_DEEP_DIVE_PAYSTREAM.md        ← assessment memo for the Critical vendor
├── data/                                       ← source data (single source of truth)
│   ├── vendors.csv                 questionnaire.csv        domain_weights.csv
│   ├── responses.csv               evidence_log.csv         remediation_tracker.csv
├── src/
│   ├── tprm_engine.py              ← scoring engine: register, domain scores, concentration, charts
│   ├── charts.py                   ← dashboard charts (matplotlib)
│   └── build_workbook.py           ← generates the Excel workbook from /data
└── outputs/
    ├── vendor_risk_register.csv    domain_scores.csv    concentration_analysis.csv
    ├── remediation_status.csv      concentration_metrics.csv
    └── charts/*.png
```

## Workbook tour
| Sheet | Purpose |
|---|---|
| **Read Me** | Scope, disclaimer, colour legend |
| **Dashboard** | KPIs, inherent vs residual, remediation by rating, top-risk vendors |
| **Risk Register** | One row per vendor — inherent, CE %, residual, override, treatment, review date, key risks |
| **Vendor Inventory** | Vendor profiles and 5-factor inherent scoring |
| **Questionnaire** | Question bank with ISO / NIST CSF / Indian regulatory mapping |
| **Responses** | 360 validated answers with assessor comments (dropdowns) |
| **Evidence Tracker** | SOC 2, ISO cert, PCI AOC, pen test, DR test, sub-processor list, DPA, insurance |
| **Control Scoring** | Question → domain → weighted CE % |
| **Remediation Tracker** | 44 findings with owners, due dates, status, retest, Overdue flag |
| **Concentration** | Fourth-party dependency, HHI, business-service exposure, conclusions |
| **Methodology** | Every weight, band, matrix cell and SLA — edit here and the portfolio re-rates |

Blue text on yellow = input · black = formula · green = linked from another sheet.

## Run it yourself
```bash
pip install -r requirements.txt
python src/tprm_engine.py        # prints the register, writes /outputs and charts
python src/build_workbook.py     # rebuilds the Excel workbook from /data
```
Change a response in `data/responses.csv` (or in the workbook) and re-run to see the residual rating move.

## Skills demonstrated
- Third-party / vendor risk management lifecycle (ISO 27001 A.5.19–A.5.23, NIST CSF 2.0 GV.SC)
- Inherent vs residual risk analysis, risk tiering and risk-based due diligence
- Security questionnaire design and evidence validation (SOC 2, ISO certificates, PCI DSS AOC)
- Control-effectiveness scoring and residual-risk matrices with override rules
- Risk register, remediation tracking, SLA management and retesting
- Concentration and fourth-party risk (HHI, single points of failure)
- Indian regulatory context: DPDP Act 2023 & DPDP Rules 2025, CERT-In Directions, RBI outsourcing expectations
- Executive reporting; Excel modelling; Python (pandas, matplotlib, openpyxl)

## Author
**Tushar Kothyari** — IT Risk & Compliance · GRC · Third-Party Risk  
Part of a GRC portfolio series: *Third-Party Risk Radar* · *GRC ControlOps Lab (ITGC audit)* · *Multi-Framework Control Crosswalk* · *India DPDP Readiness Assessment*

## License
MIT — see [LICENSE](LICENSE).
