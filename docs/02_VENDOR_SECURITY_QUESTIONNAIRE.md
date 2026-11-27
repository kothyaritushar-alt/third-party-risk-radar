# Vendor Security Questionnaire (NexoraPay TPRM v1.0)

Issued to every in-scope vendor during due diligence. 30 questions across 9 weighted domains. Each answer is validated by the assessor against the evidence listed in the last column.

**Response options:** Yes - Evidence Verified (100%) · Yes - Self-Attested (60%) · Partial (40%) · No (0%) · N/A (excluded)

🔴 = critical control (a Partial/No here can raise residual risk to at least High).  
Ⓛ = included in the 8-question *Lite* questionnaire used for Low-tier vendors.

## A. Governance & Assurance  — weight 15%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| A1 🔴 | Does the vendor hold a current ISO/IEC 27001 certificate or a SOC 2 Type II report issued within the last 12 months covering the services provided? | A.5.19, A.5.22 | GV.SC-07 | RBI IT Outsourcing MD (assurance) | ISO 27001 certificate + SoA, or SOC 2 Type II report |
| A2 Ⓛ | Is there a documented information security policy approved by management and reviewed at least annually? | A.5.1 | GV.PO-01 | — | Information security policy (with approval & review dates) |
| A3 | Has an independent penetration test been performed in the last 12 months, with high/critical findings remediated? | A.8.8 | ID.RA-01 | — | Pen test executive summary + remediation evidence |
| A4 | Where cardholder data is in scope, does the vendor hold a current PCI DSS v4.0 Attestation of Compliance (AOC)? | A.5.31 | GV.OC-03 | RBI Payment Aggregator guidelines | PCI DSS AOC (service provider) |
| A5 Ⓛ | Are background checks and annual security awareness training completed for staff with access to client data? | A.6.1, A.6.3 | PR.AT-01 | — | HR screening policy + training completion report |

## B. Identity & Access Management  — weight 15%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| B1 🔴 Ⓛ | Is multi-factor authentication enforced for all remote, administrative and privileged access? | A.8.5 | PR.AA-03 | DPDP Rule 6 (access control) | MFA policy + IdP configuration screenshot |
| B2 | Are privileged and user access rights reviewed at least quarterly? | A.5.18 | PR.AA-05 | — | Latest access review sign-off |
| B3 Ⓛ | Is access revoked within 24 hours of staff termination (joiner-mover-leaver process)? | A.5.18, A.6.5 | PR.AA-01 | — | JML procedure + sample of leaver tickets |
| B4 | Does the service support SSO (SAML/OIDC) and role-based access for NexoraPay users? | A.5.15, A.5.17 | PR.AA-02 | — | Product documentation / tenant configuration |

## C. Data Protection & Encryption  — weight 15%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| C1 🔴 Ⓛ | Is NexoraPay data encrypted at rest using AES-256 or equivalent? | A.8.24 | PR.DS-01 | DPDP Rule 6 (encryption) | Encryption standard + configuration evidence |
| C2 Ⓛ | Is data encrypted in transit using TLS 1.2 or higher? | A.8.24 | PR.DS-02 | — | TLS scan result / configuration |
| C3 | Are cryptographic keys managed through a KMS/HSM with documented rotation? | A.8.24 | PR.DS-01 | — | Key management procedure |
| C4 | Is NexoraPay data logically segregated from other tenants? | A.8.22 | PR.IR-01 | — | Architecture document / SOC 2 control reference |

## D. Vulnerability & Patch Management  — weight 10%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| D1 | Are critical security patches applied within 15 days of release? | A.8.8 | PR.PS-02 | — | Patch policy + patch compliance report |
| D2 | Are vulnerability scans performed at least monthly on in-scope systems? | A.8.8 | ID.RA-01 | — | Scan reports (last 3 months) |
| D3 | Is a secure SDLC followed (code review, SAST/DAST) for the application in scope? | A.8.25, A.8.28 | PR.PS-06 | — | SDLC policy + sample scan output |
| D4 | Is endpoint protection / EDR deployed on systems that process client data? | A.8.7 | DE.CM-09 | — | EDR coverage report |

## E. Logging & Monitoring  — weight 5%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| E1 | Are security logs centralised and retained for at least 1 year? | A.8.15 | PR.PS-04 | DPDP Rule 6 (1-yr logs); CERT-In 180-day logs | Logging standard + SIEM retention setting |
| E2 | Is there 24x7 security monitoring with defined alert triage? | A.8.16 | DE.CM-01 | — | SOC runbook / MDR contract |

## F. Incident Response & Breach Notification  — weight 15%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| F1 | Is there a documented incident response plan tested at least annually? | A.5.24, A.5.26 | RS.MA-01 | CERT-In Directions 2022 | IR plan + tabletop exercise report |
| F2 🔴 Ⓛ | Is the vendor contractually bound to notify NexoraPay of security incidents/personal-data breaches within 24 hours? | A.5.20, A.5.24 | GV.SC-05 | DPDP s.8(6) & Rule 7; CERT-In 6-hr reporting | Signed contract / DPA clause |
| F3 | Are root-cause analysis and post-incident reports shared with affected clients? | A.5.27 | RS.AN-03 | — | Sample RCA report / contract clause |

## G. Business Continuity & DR  — weight 10%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| G1 | Is there a documented BCP/DR plan with defined RTO/RPO that meets NexoraPay requirements? | A.5.29, A.5.30 | RC.RP-01 | RBI IT Outsourcing MD (BCP) | BCP/DR plan with RTO/RPO |
| G2 | Has a DR test been performed in the last 12 months, with results documented? | A.5.30 | ID.IM-02 | — | DR test report |
| G3 | Are backups performed, encrypted and tested for restoration at least annually? | A.8.13 | PR.DS-11 | — | Backup policy + restore test record |

## H. Sub-processor / Fourth-Party Risk  — weight 10%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| H1 | Does the vendor maintain a current sub-processor list and notify NexoraPay of changes? | A.5.21 | GV.SC-04 | DPDP s.8(2) (processor contracts) | Sub-processor list + change notification clause |
| H2 | Does the vendor assess the security of its own critical sub-processors? | A.5.21 | GV.SC-07 | — | Vendor's own TPRM procedure / assessment sample |
| H3 | Are data storage and processing locations disclosed (India / cross-border)? | A.5.34, A.5.31 | GV.OC-03 | RBI payment data localisation; DPDP s.16 | Data residency statement |

## I. Privacy & Data Governance  — weight 5%

| ID | Question | ISO 27001:2022 | NIST CSF 2.0 | India reference | Evidence expected |
|---|---|---|---|---|---|
| I1 Ⓛ | Is NexoraPay data returned/deleted on contract termination, with certificate of destruction? | A.8.10 | GV.SC-10 | DPDP s.8(7) & Rule 8 (erasure) | Contract exit clause + deletion procedure |
| I2 | Is a Data Processing Agreement in place restricting processing to NexoraPay's documented instructions? | A.5.34 | GV.SC-05 | DPDP s.8(1)-(2) | Signed DPA |
