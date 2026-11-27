"""
Builds workbook/Third_Party_Risk_Radar_NexoraPay.xlsx from the CSVs in ../data.

Every score in the workbook is a live Excel formula driven by the Methodology
sheet, so changing a weight, a band or a vendor response re-rates the portfolio.

    python src/build_workbook.py
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

import tprm_engine as eng

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTFILE = ROOT / "workbook" / "Third_Party_Risk_Radar_NexoraPay.xlsx"

# ------------------------------------------------------------------ styles
FONT = "Arial"
NAVY, TEAL, LIGHT, BORDER_C = "1F3864", "2E75B6", "EAF1FB", "BFBFBF"
F_TITLE = Font(name=FONT, size=16, bold=True, color=NAVY)
F_SUB = Font(name=FONT, size=10, italic=True, color="595959")
F_H = Font(name=FONT, size=10, bold=True, color="FFFFFF")
F_SEC = Font(name=FONT, size=11, bold=True, color=NAVY)
F_B = Font(name=FONT, size=10)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_IN = Font(name=FONT, size=10, color="0000FF")          # hard-coded input
F_LINK = Font(name=FONT, size=10, color="008000")        # pulled from another sheet
FILL_H = PatternFill("solid", fgColor=NAVY)
FILL_SEC = PatternFill("solid", fgColor=LIGHT)
FILL_IN = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color=BORDER_C)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

RATING_FILL = {"Critical": "F4B6B6", "High": "F8CBAD", "Medium": "FFE699", "Low": "C6EFCE",
               "Strong": "C6EFCE", "Satisfactory": "E2EFDA", "Needs Improvement": "FFE699", "Weak": "F4B6B6",
               "Overdue": "F4B6B6", "Open": "EDEDED", "In Progress": "DDEBF7", "Closed": "C6EFCE",
               "Valid": "C6EFCE", "Expired": "F8CBAD", "Not Provided": "F4B6B6"}


def header(ws, row, col, labels, widths=None):
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=lab)
        c.font, c.fill, c.alignment, c.border = F_H, FILL_H, CENTER, BOX
        if widths:
            ws.column_dimensions[L(col + i)].width = widths[i]
    ws.row_dimensions[row].height = 32


def put(ws, row, col, value, font=F_B, fmt=None, align=None, fill=None, border=True):
    c = ws.cell(row=row, column=col, value=value)
    c.font = font
    if fmt:
        c.number_format = fmt
    c.alignment = align or Alignment(vertical="top", wrap_text=isinstance(value, str) and len(str(value)) > 30)
    if fill:
        c.fill = fill
    if border:
        c.border = BOX
    return c


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = F_TITLE
    ws["A2"] = sub
    ws["A2"].font = F_SUB
    ws.sheet_view.showGridLines = False


def rating_cf(ws, rng, labels=None):
    for lab, col in RATING_FILL.items():
        if labels and lab not in labels:
            continue
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{lab}"'],
                                                      fill=PatternFill("solid", fgColor=col)))


def section(ws, row, text, span=6):
    c = ws.cell(row=row, column=1, value=text)
    c.font = F_SEC
    for i in range(1, span + 1):
        ws.cell(row=row, column=i).fill = FILL_SEC


# ------------------------------------------------------------------ data
vendors = pd.read_csv(DATA / "vendors.csv")
questions = pd.read_csv(DATA / "questionnaire.csv", keep_default_na=False)
dweights = pd.read_csv(DATA / "domain_weights.csv")
responses = pd.read_csv(DATA / "responses.csv", keep_default_na=False)
evidence = pd.read_csv(DATA / "evidence_log.csv", keep_default_na=False)
rem = pd.read_csv(DATA / "remediation_tracker.csv", keep_default_na=False)
ce_df, _ = eng.control_effectiveness(responses, questions, dweights)
register = eng.build_register(vendors, ce_df, evidence)          # used only for row order + key-risk text
NV, NQ = len(vendors), len(questions)
VIDS = vendors.vendor_id.tolist()

wb = Workbook()

# ================================================================ Methodology
ms = wb.active
ms.title = "Methodology"
title(ms, "Scoring Methodology & Parameters",
      "Blue values on yellow are model parameters - change them here and every sheet re-rates.")
for col, w in zip("ABCDEF", (34, 14, 16, 18, 16, 60)):
    ms.column_dimensions[col].width = w
M = {}   # cell addresses of parameters
r = 4
section(ms, r, "1. Inherent risk factors (score each vendor 1-5) - weights must total 100%"); r += 1
header(ms, r, 1, ["Factor", "Weight", "1 =", "3 =", "5 ="]); r += 1
FACTOR_TXT = {
 "data_sensitivity": ("Data Sensitivity", "Public / none", "Internal or limited PII", "Card, KYC, financial or bulk PII"),
 "business_criticality": ("Business Criticality", "Nice to have", "Degraded service if down", "Revenue/customer service stops"),
 "system_access": ("System Access / Integration", "No access", "API / SSO integration", "Privileged or production access"),
 "regulatory_exposure": ("Regulatory Exposure", "None", "DPDP personal data", "RBI / PCI DSS / CERT-In in scope"),
 "substitutability": ("Substitutability", "Easy to replace", "3-6 months to replace", "No ready alternative"),
}
M["w_start"] = r
for key, w in eng.INHERENT_WEIGHTS.items():
    name, a, b, c = FACTOR_TXT[key]
    put(ms, r, 1, name); put(ms, r, 2, w, F_IN, "0%", fill=FILL_IN)
    put(ms, r, 3, a); put(ms, r, 4, b); put(ms, r, 5, c)
    M[key] = f"Methodology!$B${r}"; r += 1
put(ms, r, 1, "Total (must be 100%)", F_BOLD); put(ms, r, 2, f"=SUM(B{M['w_start']}:B{r-1})", F_BOLD, "0%")
put(ms, r, 6, "Inherent score = (weighted average of factors) x 20  ->  range 20-100", border=False); r += 2

section(ms, r, "2. Inherent risk tiers (minimum score)"); r += 1
header(ms, r, 1, ["Tier", "Min score", "Due-diligence depth"]); r += 1
DEPTH = {"Critical": "Full questionnaire + evidence review + virtual walkthrough",
         "High": "Full questionnaire + evidence review",
         "Medium": "Full questionnaire, evidence sampled",
         "Low": "Lite questionnaire (8 questions)"}
for thr, lab in eng.INHERENT_BANDS:
    put(ms, r, 1, lab); put(ms, r, 2, thr, F_IN, "0", fill=FILL_IN); put(ms, r, 3, DEPTH[lab])
    ms.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
    M[f"inh_{lab}"] = f"Methodology!$B${r}"; r += 1
r += 1

section(ms, r, "3. Questionnaire response scale"); r += 1
header(ms, r, 1, ["Response", "Score", "Meaning"]); r += 1
MEANING = {"Yes - Evidence Verified": "Control in place and evidence reviewed by assessor",
           "Yes - Self-Attested": "Vendor claims control; no evidence (documentation gap)",
           "Partial": "Control partly implemented or evidence shows gaps",
           "No": "Control not implemented",
           "N/A": "Out of scope - excluded from the denominator"}
s0 = r
for lab, sc in eng.RESPONSE_SCORE.items():
    put(ms, r, 1, lab); put(ms, r, 2, sc if sc is not None else "Excluded", F_IN, "0%", fill=FILL_IN)
    put(ms, r, 3, MEANING[lab]); ms.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5); r += 1
M["scale_lab"] = f"Methodology!$A${s0}:$A${r-2}"
M["scale_val"] = f"Methodology!$B${s0}:$B${r-2}"
r += 1

section(ms, r, "4. Control effectiveness (CE) ratings (minimum %)"); r += 1
header(ms, r, 1, ["CE rating", "Min CE %"]); r += 1
for thr, lab in eng.CE_BANDS:
    put(ms, r, 1, lab); put(ms, r, 2, thr / 100, F_IN, "0%", fill=FILL_IN)
    M[f"ce_{lab}"] = f"Methodology!$B${r}"; r += 1
put(ms, r, 1, "CE % = sum(domain weight x domain score) / sum(weights of assessed domains)", border=False)
r += 2

section(ms, r, "5. Residual risk matrix (inherent tier x CE rating)"); r += 1
ce_order = ["Strong", "Satisfactory", "Needs Improvement", "Weak"]
header(ms, r, 1, ["Inherent \\ CE"] + ce_order); M["mx_hdr"] = f"Methodology!$B${r}:$E${r}"; r += 1
m0 = r
for tier in ["Critical", "High", "Medium", "Low"]:
    put(ms, r, 1, tier, F_BOLD)
    for j, ce in enumerate(ce_order):
        put(ms, r, 2 + j, eng.RESIDUAL_MATRIX[tier][ce], F_IN, align=CENTER)
    r += 1
M["mx_rows"] = f"Methodology!$A${m0}:$A${r-1}"
M["mx_body"] = f"Methodology!$B${m0}:$E${r-1}"
rating_cf(ms, f"B{m0}:E{r-1}", ["Critical", "High", "Medium", "Low"])
put(ms, r, 1, "Override: a 'Partial'/'No' on any critical control (A1, B1, C1, F2) for a Critical/High inherent "
              "vendor floors residual risk at High.", border=False)
ms.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6); r += 2

section(ms, r, "6. Oversight model by residual rating"); r += 1
header(ms, r, 1, ["Residual rating", "Review every (months)", "Remediation SLA (days)", "Risk treatment"]); r += 1
o0 = r
for lab in ["Critical", "High", "Medium", "Low"]:
    put(ms, r, 1, lab); put(ms, r, 2, eng.REVIEW_MONTHS[lab], F_IN, fill=FILL_IN)
    put(ms, r, 3, eng.REMEDIATION_SLA_DAYS[lab], F_IN, fill=FILL_IN); put(ms, r, 4, eng.TREATMENT[lab])
    ms.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5); r += 1
M["ov_lab"] = f"Methodology!$A${o0}:$A${r-1}"
M["ov_rev"] = f"Methodology!$B${o0}:$B${r-1}"
M["ov_sla"] = f"Methodology!$C${o0}:$C${r-1}"
M["ov_trt"] = f"Methodology!$D${o0}:$D${r-1}"
r += 1

section(ms, r, "7. Questionnaire domain weights"); r += 1
header(ms, r, 1, ["Domain", "Weight"]); r += 1
d0 = r
for _, d in dweights.iterrows():
    put(ms, r, 1, d.domain); put(ms, r, 2, d.weight_pct / 100, F_IN, "0%", fill=FILL_IN); r += 1
M["dom_lab"] = f"Methodology!$A${d0}:$A${r-1}"
M["dom_w"] = f"Methodology!$B${d0}:$B${r-1}"
put(ms, r, 1, "Total", F_BOLD); put(ms, r, 2, f"=SUM(B{d0}:B{r-1})", F_BOLD, "0%"); r += 2

section(ms, r, "8. Key dates"); r += 1
put(ms, r, 1, "Findings issued (assessment date)"); put(ms, r, 2, datetime.combine(eng.ASSESSMENT_DATE, datetime.min.time()), F_IN, "dd-mmm-yyyy", fill=FILL_IN)
M["assess"] = f"Methodology!$B${r}"; r += 1
put(ms, r, 1, "Reporting as-of date"); put(ms, r, 2, datetime.combine(eng.AS_OF_DATE, datetime.min.time()), F_IN, "dd-mmm-yyyy", fill=FILL_IN)
M["asof"] = f"Methodology!$B${r}"; r += 1


def inh_band(cell):
    return (f'IF({cell}>={M["inh_Critical"]},"Critical",IF({cell}>={M["inh_High"]},"High",'
            f'IF({cell}>={M["inh_Medium"]},"Medium","Low")))')


def ce_band(cell):
    return (f'IF({cell}="","",IF({cell}>={M["ce_Strong"]},"Strong",IF({cell}>={M["ce_Satisfactory"]},"Satisfactory",'
            f'IF({cell}>={M["ce_Needs Improvement"]},"Needs Improvement","Weak"))))')


# ================================================================ Vendor Inventory
vi = wb.create_sheet("Vendor Inventory")
title(vi, "Vendor Inventory & Inherent Risk Profiling",
      "Step 1-2: every vendor is profiled on 5 factors (blue = assessor input, 1-5). Score and tier are calculated.")
cols = ["Vendor ID", "Vendor", "Category", "Service provided", "Business services supported", "Data shared",
        "Annual contract value (INR lakh)", "Hosting provider (4th party)", "Relationship owner", "Contract start",
        "Contract end", "Data Sensitivity", "Business Criticality", "System Access", "Regulatory Exposure",
        "Substitutability", "Inherent score", "Inherent tier"]
header(vi, 4, 1, cols, [9, 20, 22, 36, 24, 30, 13, 22, 20, 12, 12, 11, 11, 11, 11, 11, 10, 11])
VI0 = 5
for i, v in vendors.iterrows():
    rr = VI0 + i
    vals = [v.vendor_id, v.vendor_name, v.category, v.service_description, v.business_services, v.data_shared,
            v.annual_contract_value_inr_lakh, v.hosting_provider_4th_party, v.relationship_owner,
            datetime.fromisoformat(v.contract_start), datetime.fromisoformat(v.contract_end)]
    for j, val in enumerate(vals, 1):
        put(vi, rr, j, val, F_IN if j == 7 else F_B, "dd-mmm-yy" if j in (10, 11) else ("#,##0" if j == 7 else None),
            align=WRAP)
    for j, f in enumerate(eng.INHERENT_WEIGHTS, 12):
        put(vi, rr, j, int(v[f]), F_IN, align=CENTER, fill=FILL_IN)
    expr = "+".join(f"{L(12+k)}{rr}*{M[f]}" for k, f in enumerate(eng.INHERENT_WEIGHTS))
    put(vi, rr, 17, f"=ROUND(({expr})*20,1)", F_BOLD, "0.0", CENTER)
    put(vi, rr, 18, f"={inh_band(f'Q{rr}')}", F_BOLD, align=CENTER)
VI1 = VI0 + NV - 1
dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", showErrorMessage=True,
                    errorTitle="Score 1-5", error="Factor scores must be whole numbers 1-5")
vi.add_data_validation(dv); dv.add(f"L{VI0}:P{VI1}")
rating_cf(vi, f"R{VI0}:R{VI1}", ["Critical", "High", "Medium", "Low"])
put(vi, VI1 + 1, 6, "Total annual vendor spend", F_BOLD)
put(vi, VI1 + 1, 7, f"=SUM(G{VI0}:G{VI1})", F_BOLD, "#,##0")
vi.freeze_panes = "C5"


def vi_col(letter):
    return f"'Vendor Inventory'!${letter}${VI0}:${letter}${VI1}"


# ================================================================ Questionnaire
qs = wb.create_sheet("Questionnaire")
title(qs, "Vendor Security Questionnaire (30 questions, 9 domains)",
      "Step 3: issued to every vendor. Critical controls drive the residual-risk override; Lite set used for Low-tier vendors.")
qcols = ["ID", "Domain", "Question", "ISO/IEC 27001:2022 Annex A", "NIST CSF 2.0", "India regulatory reference",
         "Critical control", "Lite set", "Evidence expected"]
header(qs, 4, 1, qcols, [6, 26, 60, 16, 12, 28, 10, 8, 36])
for i, q in questions.iterrows():
    for j, val in enumerate([q.question_id, q.domain, q.question, q.iso27001_2022_annex_a, q.nist_csf_2_0,
                             q.india_regulatory_reference, q.critical_control, q.lite_questionnaire,
                             q.evidence_expected], 1):
        put(qs, 5 + i, j, val, align=WRAP if j in (2, 3, 6, 9) else Alignment(vertical="top", horizontal="center" if j in (1, 7, 8) else None))
qs.conditional_formatting.add(f"G5:G{4+NQ}", CellIsRule(operator="equal", formula=['"Y"'],
                              fill=PatternFill("solid", fgColor="F4B6B6"), font=Font(name=FONT, bold=True)))
qs.freeze_panes = "C5"

# ================================================================ Responses
rs = wb.create_sheet("Responses")
title(rs, "Questionnaire Responses & Assessor Validation",
      "Step 4: one row per vendor x question. Change a response (dropdown) and scores, CE and residual risk update.")
header(rs, 4, 1, ["Lookup key", "Vendor ID", "Vendor", "Question ID", "Domain", "Response (validated)", "Score",
                  "Assessor comment"], [10, 9, 20, 9, 28, 22, 8, 64])
RS0 = 5
qdom = questions.set_index("question_id")["domain"]
for i, x in responses.iterrows():
    rr = RS0 + i
    put(rs, rr, 1, f'=B{rr}&"|"&D{rr}', Font(name=FONT, size=9, color="808080"))
    put(rs, rr, 2, x.vendor_id)
    put(rs, rr, 3, f"=INDEX({vi_col('B')},MATCH(B{rr},{vi_col('A')},0))", F_LINK)
    put(rs, rr, 4, x.question_id, align=Alignment(horizontal="center"))
    put(rs, rr, 5, f"=INDEX(Questionnaire!$B$5:$B${4+NQ},MATCH(D{rr},Questionnaire!$A$5:$A${4+NQ},0))", F_LINK)
    put(rs, rr, 6, x.response, F_IN, fill=FILL_IN)
    put(rs, rr, 7, f'=IF(F{rr}="N/A","",INDEX({M["scale_val"]},MATCH(F{rr},{M["scale_lab"]},0)))', F_B, "0%",
        Alignment(horizontal="center"))
    put(rs, rr, 8, x.assessor_comment, align=WRAP)
RS1 = RS0 + len(responses) - 1
dvr = DataValidation(type="list", formula1='"Yes - Evidence Verified,Yes - Self-Attested,Partial,No,N/A"', showErrorMessage=True)
rs.add_data_validation(dvr); dvr.add(f"F{RS0}:F{RS1}")
for lab, colr in (("Partial", "FFE699"), ("No", "F4B6B6"), ("Yes - Self-Attested", "FCE4D6"), ("Yes - Evidence Verified", "C6EFCE")):
    rs.conditional_formatting.add(f"F{RS0}:F{RS1}", CellIsRule(operator="equal", formula=[f'"{lab}"'],
                                  fill=PatternFill("solid", fgColor=colr)))
rs.auto_filter.ref = f"A4:H{RS1}"
rs.freeze_panes = "B5"

# ================================================================ Control Scoring
cs = wb.create_sheet("Control Scoring")
title(cs, "Control Effectiveness Scoring",
      "Step 5: question scores (from Responses) roll up to domain scores and a weighted CE % per vendor. Blank = N/A.")
cs.column_dimensions["A"].width = 30; cs.column_dimensions["B"].width = 9; cs.column_dimensions["C"].width = 8
CS_H = 4
header(cs, CS_H, 1, ["Question / Domain", "Weight", "Critical"])
for j, vid in enumerate(VIDS):
    header(cs, CS_H, 4 + j, [vid], [9])
VC = lambda j: L(4 + j)                                     # vendor column letter
CSQ0 = CS_H + 1
for i, q in questions.iterrows():
    rr = CSQ0 + i
    put(cs, rr, 1, f"{q.question_id} - {q.domain.split('. ',1)[1]}", Font(name=FONT, size=9))
    put(cs, rr, 2, q.domain, Font(name=FONT, size=8, color="808080"))
    put(cs, rr, 3, q.critical_control, align=Alignment(horizontal="center"))
    for j in range(NV):
        put(cs, rr, 4 + j, f'=INDEX(Responses!$G${RS0}:$G${RS1},MATCH({VC(j)}${CS_H}&"|"&LEFT($A{rr},2),'
                           f'Responses!$A${RS0}:$A${RS1},0))', F_B, "0%", Alignment(horizontal="center"))
CSQ1 = CSQ0 + NQ - 1
cs.conditional_formatting.add(f"D{CSQ0}:{VC(NV-1)}{CSQ1}", ColorScaleRule(
    start_type="num", start_value=0, start_color="F8696B", mid_type="num", mid_value=0.5, mid_color="FFEB84",
    end_type="num", end_value=1, end_color="63BE7B"))
r = CSQ1 + 2
section(cs, r, "Domain scores (average of applicable questions)", 3 + NV); r += 1
CSD0 = r
for i, d in dweights.iterrows():
    put(cs, r, 1, d.domain, F_BOLD)
    put(cs, r, 2, f"=INDEX({M['dom_w']},MATCH(A{r},{M['dom_lab']},0))", F_LINK, "0%")
    for j in range(NV):
        c = VC(j)
        put(cs, r, 4 + j, f'=IFERROR(AVERAGEIFS({c}${CSQ0}:{c}${CSQ1},$B${CSQ0}:$B${CSQ1},$A{r}),"")', F_B, "0%",
            Alignment(horizontal="center"))
    r += 1
CSD1 = r - 1
cs.conditional_formatting.add(f"D{CSD0}:{VC(NV-1)}{CSD1}", ColorScaleRule(
    start_type="num", start_value=0, start_color="F8696B", mid_type="num", mid_value=0.5, mid_color="FFEB84",
    end_type="num", end_value=1, end_color="63BE7B"))
r += 1
section(cs, r, "Vendor results", 3 + NV); r += 1
ROW = {}
labels = [("ce", "Control effectiveness %"), ("cer", "CE rating"), ("crit", "Critical-control gaps (Partial/No)"),
          ("ans", "Questions answered"), ("self", "Self-attested answers"), ("pn", "Partial / No answers")]
for key, lab in labels:
    put(cs, r, 1, lab, F_BOLD); ROW[key] = r
    for j, vid in enumerate(VIDS):
        c = VC(j)
        f = {"ce": f'=IFERROR(SUMPRODUCT($B${CSD0}:$B${CSD1},{c}{CSD0}:{c}{CSD1})/SUMPRODUCT($B${CSD0}:$B${CSD1}*({c}{CSD0}:{c}{CSD1}<>"")),"")',
             "cer": f"={ce_band(f'{c}{ROW['ce']}')}",
             "crit": f'=COUNTIFS($C${CSQ0}:$C${CSQ1},"Y",{c}{CSQ0}:{c}{CSQ1},"<=0.4")',
             "ans": f"=COUNT({c}{CSQ0}:{c}{CSQ1})",
             "self": f'=COUNTIFS(Responses!$B${RS0}:$B${RS1},{c}${CS_H},Responses!$F${RS0}:$F${RS1},"Yes - Self-Attested")',
             "pn": f'=COUNTIFS(Responses!$B${RS0}:$B${RS1},{c}${CS_H},Responses!$F${RS0}:$F${RS1},"Partial")'
                   f'+COUNTIFS(Responses!$B${RS0}:$B${RS1},{c}${CS_H},Responses!$F${RS0}:$F${RS1},"No")'}[key]
        put(cs, r, 4 + j, f, F_BOLD if key in ("ce", "cer") else F_B, "0.0%" if key == "ce" else None, CENTER)
    r += 1
cs.row_dimensions[ROW["cer"]].height = 30
rating_cf(cs, f"D{ROW['cer']}:{VC(NV-1)}{ROW['cer']}", ["Strong", "Satisfactory", "Needs Improvement", "Weak"])
cs.freeze_panes = f"D{CSQ0}"


def cs_pick(key, vid_cell):
    return f"INDEX('Control Scoring'!$D${ROW[key]}:${VC(NV-1)}${ROW[key]},MATCH({vid_cell},'Control Scoring'!$D${CS_H}:${VC(NV-1)}${CS_H},0))"


# ================================================================ Evidence Tracker
et = wb.create_sheet("Evidence Tracker")
title(et, "Due-Diligence Evidence Tracker",
      "Step 4: documents requested from each vendor. Completeness = Valid / applicable documents.")
docs = evidence.document.unique().tolist()
header(et, 4, 1, ["Vendor ID", "Vendor"] + docs + ["Evidence completeness"], [9, 20] + [13] * len(docs) + [13])
ET0 = 5
for i, vid in enumerate(VIDS):
    rr = ET0 + i
    put(et, rr, 1, vid); put(et, rr, 2, f"=INDEX({vi_col('B')},MATCH(A{rr},{vi_col('A')},0))", F_LINK)
    ev = evidence[evidence.vendor_id == vid].set_index("document")["status"]
    for j, d in enumerate(docs):
        put(et, rr, 3 + j, ev[d], F_IN, align=CENTER)
    a, b = L(3), L(2 + len(docs))
    put(et, rr, 3 + len(docs), f'=IFERROR(COUNTIF({a}{rr}:{b}{rr},"Valid")/(COUNTA({a}{rr}:{b}{rr})-COUNTIF({a}{rr}:{b}{rr},"N/A")),"")',
        F_BOLD, "0%", CENTER)
ET1 = ET0 + NV - 1
dve = DataValidation(type="list", formula1='"Valid,Expired,Not Provided,N/A"'); et.add_data_validation(dve)
dve.add(f"C{ET0}:{L(2+len(docs))}{ET1}")
rating_cf(et, f"C{ET0}:{L(2+len(docs))}{ET1}", ["Valid", "Expired", "Not Provided"])
ETC = L(3 + len(docs))
et.conditional_formatting.add(f"{ETC}{ET0}:{ETC}{ET1}", ColorScaleRule(
    start_type="num", start_value=0, start_color="F8696B", mid_type="num", mid_value=0.5, mid_color="FFEB84",
    end_type="num", end_value=1, end_color="63BE7B"))
et.freeze_panes = "C5"

# ================================================================ Remediation Tracker
rt = wb.create_sheet("Remediation Tracker")
title(rt, "Remediation Tracker",
      "Step 7: one row per finding. Status (blue) is maintained by the analyst; 'Tracked status' flags Overdue automatically.")
rcols = ["Finding ID", "Vendor ID", "Vendor", "Question / Type", "ISO 27001 ref", "Finding", "Risk rating",
         "Required action", "Vendor owner", "NexoraPay owner", "Date raised", "Due date", "Status",
         "Closed date", "Retest result", "Tracked status", "Days open", "Latest update"]
header(rt, 4, 1, rcols, [10, 8, 18, 9, 12, 44, 9, 44, 22, 18, 11, 11, 11, 11, 9, 11, 8, 40])
RT0 = 5
for i, x in rem.iterrows():
    rr = RT0 + i
    vals = [x.finding_id, x.vendor_id, x.vendor_name, x.question_id, x.iso27001_ref, x.finding, x.risk_rating,
            x.required_action, x.vendor_owner, x.nexorapay_owner,
            datetime.fromisoformat(x.date_raised), datetime.fromisoformat(x.due_date), x.status,
            datetime.fromisoformat(x.closed_date) if x.closed_date else None, x.retest_result]
    for j, val in enumerate(vals, 1):
        put(rt, rr, j, val, F_IN if j in (13, 14, 15) else F_B, "dd-mmm-yy" if j in (11, 12, 14) else None,
            WRAP if j in (6, 8, 9, 10) else Alignment(vertical="top", horizontal="center" if j in (1, 2, 4, 7, 13, 15) else None))
    put(rt, rr, 16, f'=IF(M{rr}="Closed","Closed",IF(L{rr}<{M["asof"]},"Overdue",M{rr}))', F_BOLD, align=CENTER)
    put(rt, rr, 17, f'=IF(N{rr}<>"",N{rr},{M["asof"]})-K{rr}', F_B, "0", CENTER)
    put(rt, rr, 18, x.latest_update, align=WRAP)
RT1 = RT0 + len(rem) - 1
dvs = DataValidation(type="list", formula1='"Open,In Progress,Closed"'); rt.add_data_validation(dvs); dvs.add(f"M{RT0}:M{RT1}")
rating_cf(rt, f"G{RT0}:G{RT1}", ["Critical", "High", "Medium", "Low"])
rating_cf(rt, f"P{RT0}:P{RT1}", ["Overdue", "Open", "In Progress", "Closed"])
rt.auto_filter.ref = f"A4:R{RT1}"
rt.freeze_panes = "D5"

# ================================================================ Risk Register
rg = wb.create_sheet("Risk Register", 1)
title(rg, "Vendor Risk Register - NexoraPay Technologies",
      "Step 6: inherent risk x control effectiveness -> residual risk, treatment and review cycle. All columns are formulas except Key risks.")
gcols = ["Vendor ID", "Vendor", "Category", "Risk owner", "Inherent score", "Inherent tier", "Control effectiveness",
         "CE rating", "Critical-control gaps", "Self-attested answers", "Partial / No answers", "Evidence completeness",
         "Matrix residual", "Residual risk", "Rating basis", "Treatment", "Review every (months)", "Next review",
         "Remediation SLA (days)", "Open findings", "Key risks identified"]
header(rg, 4, 1, gcols, [8, 20, 22, 18, 9, 10, 12, 13, 9, 9, 9, 11, 10, 10, 20, 28, 9, 11, 10, 9, 60])
KEY_RISKS = {
 "V02": "SOC 2 Type II expired, no bridge letter; PCI AOC past renewal; no 24-h breach clause; no DR test; sub-processors undisclosed; DPA unsigned. Contract renews 31-Dec-2026.",
 "V03": "Breach notification 72 h vs 24 h required (fixed post-assessment); KYC video retained 8 yrs; overseas liveness sub-processor; 90-day logs.",
 "V05": "No DR test; payroll bank-file processor not assessed; annual access reviews only; 180-day logs; no SAST/DAST.",
 "V10": "No ISO/SOC assurance; MFA optional (fixed); no IR plan, logging or 24x7 monitoring; DPDP consent-record terms missing.",
 "V01": "Strong controls, but hosts production + 6 other vendors -> concentration / single-region dependency (see Concentration).",
 "V04": "DR tested for database only; several controls self-attested.",
 "V09": "Call recordings retained indefinitely; IR plan in draft; no DR test; 90-day logs.",
 "V06": "Privileged agent on all endpoints; Tier-2 SOC and telemetry outside India.",
 "V07": "Holds source code & pipeline secrets; strong evidence set.",
 "V08": "Strong evidence set; sub-processor reviews self-attested.",
 "V11": "Several controls self-attested; no pen test or DR report provided.",
 "V12": "No breach clause in PO terms; Lite assessment only.",
}
RG0 = 5
for i, vid in enumerate(register.vendor_id.tolist()):
    rr = RG0 + i
    m = lambda col: f"INDEX({vi_col(col)},MATCH($A{rr},{vi_col('A')},0))"
    put(rg, rr, 1, vid, F_BOLD)
    put(rg, rr, 2, f"={m('B')}", F_LINK); put(rg, rr, 3, f"={m('C')}", F_LINK, align=WRAP)
    put(rg, rr, 4, f"={m('I')}", F_LINK, align=WRAP)
    put(rg, rr, 5, f"={m('Q')}", F_LINK, "0.0", CENTER); put(rg, rr, 6, f"={m('R')}", F_LINK, align=CENTER)
    put(rg, rr, 7, f"={cs_pick('ce', f'$A{rr}')}", F_LINK, "0.0%", CENTER)
    put(rg, rr, 8, f"={ce_band(f'G{rr}')}", F_B, align=CENTER)
    put(rg, rr, 9, f"={cs_pick('crit', f'$A{rr}')}", F_LINK, align=CENTER)
    put(rg, rr, 10, f"={cs_pick('self', f'$A{rr}')}", F_LINK, align=CENTER)
    put(rg, rr, 11, f"={cs_pick('pn', f'$A{rr}')}", F_LINK, align=CENTER)
    put(rg, rr, 12, f"=INDEX('Evidence Tracker'!${ETC}${ET0}:${ETC}${ET1},MATCH($A{rr},'Evidence Tracker'!$A${ET0}:$A${ET1},0))",
        F_LINK, "0%", CENTER)
    put(rg, rr, 13, f"=INDEX({M['mx_body']},MATCH(F{rr},{M['mx_rows']},0),MATCH(H{rr},{M['mx_hdr']},0))", F_B, align=CENTER)
    put(rg, rr, 14, f'=IF(AND(I{rr}>0,OR(F{rr}="Critical",F{rr}="High"),OR(M{rr}="Low",M{rr}="Medium")),"High",M{rr})',
        F_BOLD, align=CENTER)
    put(rg, rr, 15, f'=IF(N{rr}<>M{rr},"Override: critical-control gap","Matrix result")', F_B, align=WRAP)
    put(rg, rr, 16, f"=INDEX({M['ov_trt']},MATCH(N{rr},{M['ov_lab']},0))", F_B, align=WRAP)
    put(rg, rr, 17, f"=INDEX({M['ov_rev']},MATCH(N{rr},{M['ov_lab']},0))", F_B, align=CENTER)
    put(rg, rr, 18, f"=EDATE({M['assess']},Q{rr})", F_B, "dd-mmm-yy", CENTER)
    put(rg, rr, 19, f"=INDEX({M['ov_sla']},MATCH(N{rr},{M['ov_lab']},0))", F_B, align=CENTER)
    put(rg, rr, 20, f"=COUNTIFS('Remediation Tracker'!$B${RT0}:$B${RT1},$A{rr},'Remediation Tracker'!$P${RT0}:$P${RT1},\"<>Closed\")",
        F_LINK, align=CENTER)
    put(rg, rr, 21, KEY_RISKS[vid], align=WRAP)
    rg.row_dimensions[rr].height = 44
RG1 = RG0 + NV - 1
for col in ("F", "M", "N"):
    rating_cf(rg, f"{col}{RG0}:{col}{RG1}", ["Critical", "High", "Medium", "Low"])
rating_cf(rg, f"H{RG0}:H{RG1}", ["Strong", "Satisfactory", "Needs Improvement", "Weak"])
put(rg, RG1 + 2, 1, "Rows are ordered by residual risk as at the assessment date. Ratings reflect the assessment position; "
                    "closed findings are re-rated at the next scheduled review.", F_SUB, align=Alignment(wrap_text=False), border=False)
rg.freeze_panes = "C5"

# ================================================================ Concentration
cc = wb.create_sheet("Concentration")
title(cc, "Concentration & Fourth-Party Risk Analysis",
      "Step 8: which providers sit underneath the vendor portfolio, and how concentrated is spend?")
for col, w in zip("ABCDEFG", (30, 14, 16, 14, 14, 14, 60)):
    cc.column_dimensions[col].width = w
r = 4
section(cc, r, "A. Hosting-provider (fourth-party) dependency", 7); r += 1
header(cc, r, 1, ["Hosting provider", "Vendors dependent", "Critical/High inherent", "Spend exposed (INR lakh)",
                  "Share of spend", "Share² (HHI)"]); r += 1
providers = ["NimbusCore Cloud", "AzuraSky Cloud", "MailNest (own data centres)", "Not disclosed"]
CC0 = r
for p in providers:
    crit = f'COUNTIFS({vi_col("H")},A{r}&"*",{vi_col("R")},"Critical")+COUNTIFS({vi_col("H")},A{r}&"*",{vi_col("R")},"High")'
    put(cc, r, 1, p, F_BOLD)
    put(cc, r, 2, f'=COUNTIF({vi_col("H")},A{r}&"*")', F_B, align=CENTER)
    put(cc, r, 3, f"={crit}", F_B, align=CENTER)
    put(cc, r, 4, f'=SUMIF({vi_col("H")},A{r}&"*",{vi_col("G")})', F_B, "#,##0", CENTER)
    put(cc, r, 5, f"=D{r}/SUM($D${CC0}:$D${CC0+len(providers)-1})", F_B, "0.0%", CENTER)
    put(cc, r, 6, f"=(E{r}*100)^2", F_B, "#,##0", CENTER)
    r += 1
CC1 = r - 1
put(cc, r, 1, "HHI by hosting provider (0-10,000)", F_BOLD); put(cc, r, 6, f"=SUM(F{CC0}:F{CC1})", F_BOLD, "#,##0", CENTER)
M["hhi_p"] = f"Concentration!$F${r}"
put(cc, r, 7, "> 2,500 = highly concentrated; 1,500-2,500 = moderate (2010 US Merger Guidelines yardstick)", F_SUB, border=False); r += 2

section(cc, r, "B. Direct vendor spend concentration", 7); r += 1
header(cc, r, 1, ["Vendor", "Spend (INR lakh)", "Share of spend", "Share² (HHI)"]); r += 1
CV0 = r
for i in range(NV):
    put(cc, r, 1, f"='Vendor Inventory'!B{VI0+i}", F_LINK)
    put(cc, r, 2, f"='Vendor Inventory'!G{VI0+i}", F_LINK, "#,##0", CENTER)
    put(cc, r, 3, f"=B{r}/SUM($B${CV0}:$B${CV0+NV-1})", F_B, "0.0%", CENTER)
    put(cc, r, 4, f"=(C{r}*100)^2", F_B, "#,##0", CENTER)
    r += 1
CV1 = r - 1
put(cc, r, 1, "HHI by direct vendor spend", F_BOLD); put(cc, r, 4, f"=SUM(D{CV0}:D{CV1})", F_BOLD, "#,##0", CENTER)
M["hhi_v"] = f"Concentration!$D${r}"; r += 1
put(cc, r, 1, "Top-3 vendors' share of spend", F_BOLD)
put(cc, r, 3, f"=LARGE(C{CV0}:C{CV1},1)+LARGE(C{CV0}:C{CV1},2)+LARGE(C{CV0}:C{CV1},3)", F_BOLD, "0.0%", CENTER)
M["top3"] = f"Concentration!$C${r}"; r += 2

section(cc, r, "C. Business services that depend on NimbusCore Cloud (directly or via a vendor)", 7); r += 1
header(cc, r, 1, ["Business service", "Depends on NimbusCore?"]); r += 1
svcs = sorted({s for v in vendors.business_services for s in v.split("; ")})
SV0 = r
for s in svcs:
    put(cc, r, 1, s)
    put(cc, r, 2, f'=IF(COUNTIFS({vi_col("E")},"*"&A{r}&"*",{vi_col("H")},"NimbusCore*")>0,"Yes","No")', F_B, align=CENTER)
    r += 1
SV1 = r - 1
cc.conditional_formatting.add(f"B{SV0}:B{SV1}", CellIsRule(operator="equal", formula=['"Yes"'],
                              fill=PatternFill("solid", fgColor="F8CBAD")))
put(cc, r, 1, "Services dependent on NimbusCore", F_BOLD)
put(cc, r, 2, f'=COUNTIF(B{SV0}:B{SV1},"Yes")&" of "&COUNTA(A{SV0}:A{SV1})', F_BOLD, align=CENTER)
M["svc"] = f"Concentration!$B${r}"; r += 2

section(cc, r, "D. Analyst conclusions", 7); r += 1
for t in [
    "1. NimbusCore Cloud is a single point of failure: it hosts NexoraPay's own production platform AND six other vendors, "
    "including the payment gateway and KYC provider. One regional outage would stop payments and onboarding at the same time.",
    "2. Payments rely on one gateway (PayStream), which is also the highest residual-risk vendor. There is no failover path.",
    "3. Hosting-provider HHI is far above 2,500 - highly concentrated. Direct vendor spend is also concentrated (top-3 vendors).",
    "4. Recommendations: multi-region DR and a documented exit plan for NimbusCore (INT-002); a secondary payment gateway "
    "with smart routing (INT-001); require vendors to disclose hosting regions and sub-processors (H1/H3) at onboarding.",
]:
    c = cc.cell(row=r, column=1, value=t); c.font = F_B; c.alignment = WRAP
    cc.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7); cc.row_dimensions[r].height = 30; r += 1

# ================================================================ Dashboard
db = wb.create_sheet("Dashboard", 0)
title(db, "Third-Party Risk Radar - Portfolio Dashboard",
      "NexoraPay Technologies (simulated FinTech/SaaS) - TPRM assessment cycle Sep-Oct 2026. All figures are live formulas.")
for col, w in zip("ABCDEFGHIJ", (26, 12, 12, 12, 12, 4, 26, 12, 12, 12)):
    db.column_dimensions[col].width = w
REG = lambda col: f"'Risk Register'!${col}${RG0}:${col}${RG1}"
REM = lambda col: f"'Remediation Tracker'!${col}${RT0}:${col}${RT1}"
kpis = [
    ("Vendors assessed", f"=COUNTA({REG('A')})", "0"),
    ("Critical + High residual", f'=COUNTIF({REG("N")},"Critical")+COUNTIF({REG("N")},"High")', "0"),
    ("Average control effectiveness", f"=AVERAGE({REG('G')})", "0.0%"),
    ("Open findings", f'=COUNTIF({REM("P")},"<>Closed")', "0"),
    ("Overdue findings", f'=COUNTIF({REM("P")},"Overdue")', "0"),
    ("Vendors on NimbusCore", f"=Concentration!$B${CC0}&\" of \"&COUNTA({REG('A')})", None),
]
for k, (lab, f, fmt) in enumerate(kpis):
    rr, cc_ = 4 + (k // 3) * 3, [1, 3, 7][k % 3]
    c = db.cell(row=rr, column=cc_, value=lab); c.font = Font(name=FONT, size=9, color="595959")
    v = db.cell(row=rr + 1, column=cc_, value=f); v.font = Font(name=FONT, size=20, bold=True, color=NAVY)
    if fmt:
        v.number_format = fmt
    v.alignment = Alignment(horizontal="left")
r = 11
section(db, r, "Inherent vs residual risk (vendor count)", 5); r += 1
header(db, r, 1, ["Rating", "Inherent", "Residual"]); r += 1
DB0 = r
for lab in ["Critical", "High", "Medium", "Low"]:
    put(db, r, 1, lab, F_BOLD)
    put(db, r, 2, f'=COUNTIF({REG("F")},A{r})', F_B, align=CENTER)
    put(db, r, 3, f'=COUNTIF({REG("N")},A{r})', F_B, align=CENTER); r += 1
DB1 = r - 1
rating_cf(db, f"A{DB0}:A{DB1}", ["Critical", "High", "Medium", "Low"])

r2 = 11
c = db.cell(row=r2, column=7, value="Findings by rating and tracked status"); c.font = F_SEC
for i in range(7, 12):
    db.cell(row=r2, column=i).fill = FILL_SEC
r2 += 1
sts = ["Overdue", "Open", "In Progress", "Closed"]
header(db, r2, 7, ["Rating"] + sts); r2 += 1
for i in range(8, 12):
    db.column_dimensions[L(i)].width = 11
FS0 = r2
for lab in ["Critical", "High", "Medium", "Low"]:
    put(db, r2, 7, lab, F_BOLD)
    for j, s in enumerate(sts):
        put(db, r2, 8 + j, f'=COUNTIFS({REM("G")},$G{r2},{REM("P")},{L(8+j)}${FS0-1})', F_B, align=CENTER)
    r2 += 1
FS1 = r2 - 1
rating_cf(db, f"G{FS0}:G{FS1}", ["Critical", "High", "Medium", "Low"])

r = max(r, r2) + 1
section(db, r, "Top residual-risk vendors (from Risk Register)", 11); r += 1
header(db, r, 1, ["Vendor", "Inherent", "CE %", "Residual", "Open findings"]); r += 1
TV0 = r
for i in range(5):
    put(db, r, 1, f"='Risk Register'!B{RG0+i}", F_LINK)
    put(db, r, 2, f"='Risk Register'!F{RG0+i}", F_LINK, align=CENTER)
    put(db, r, 3, f"='Risk Register'!G{RG0+i}", F_LINK, "0%", CENTER)
    put(db, r, 4, f"='Risk Register'!N{RG0+i}", F_LINK, align=CENTER)
    put(db, r, 5, f"='Risk Register'!T{RG0+i}", F_LINK, align=CENTER)
    r += 1
rating_cf(db, f"B{TV0}:B{r-1}", ["Critical", "High", "Medium", "Low"])
rating_cf(db, f"D{TV0}:D{r-1}", ["Critical", "High", "Medium", "Low"])
put(db, r + 1, 1, "Concentration: hosting-provider HHI", F_BOLD, align=Alignment(wrap_text=False), border=False)
put(db, r + 1, 3, f"={M['hhi_p']}", F_LINK, "#,##0", border=False)
put(db, r + 2, 1, "Business services on NimbusCore", F_BOLD, align=Alignment(wrap_text=False), border=False)
put(db, r + 2, 3, f"={M['svc']}", F_LINK, border=False)
CH_ROW = r + 4


def finish_chart(ch, ytitle):
    ch.roundedCorners = False
    ch.legend.position = "b"; ch.legend.overlay = False
    ch.y_axis.title = ytitle; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.y_axis.majorGridlines = None
    ch.height, ch.width = 7.5, 13


ch1 = BarChart(); ch1.type = "col"; ch1.grouping = "clustered"; ch1.title = "Inherent vs residual risk"
ch1.add_data(Reference(db, min_col=2, max_col=3, min_row=DB0 - 1, max_row=DB1), titles_from_data=True)
ch1.set_categories(Reference(db, min_col=1, min_row=DB0, max_row=DB1))
finish_chart(ch1, "Vendors")
ch1.series[0].graphicalProperties.solidFill = "A6A6A6"; ch1.series[1].graphicalProperties.solidFill = TEAL
db.add_chart(ch1, f"A{CH_ROW}")
ch2 = BarChart(); ch2.type = "bar"; ch2.grouping = "stacked"; ch2.overlap = 100; ch2.title = "Remediation status by rating"
ch2.add_data(Reference(db, min_col=8, max_col=11, min_row=FS0 - 1, max_row=FS1), titles_from_data=True)
ch2.set_categories(Reference(db, min_col=7, min_row=FS0, max_row=FS1))
finish_chart(ch2, "Findings")
for s, colr in zip(ch2.series, ["DC3C3D", "9C9C9C", "257DE0", "0AAC23"]):
    s.graphicalProperties.solidFill = colr
db.add_chart(ch2, f"G{CH_ROW}")
for chart in (ch1, ch2):
    chart.title.overlay = False

# ================================================================ Cover / README sheet
cv = wb.create_sheet("Read Me", 0)
title(cv, "Third-Party Risk Radar | Vendor Risk Assessment Program",
      "Portfolio project by Tushar Kothyari - simulated organisation: NexoraPay Technologies (FinTech / SaaS, India)")
cv.column_dimensions["A"].width = 4; cv.column_dimensions["B"].width = 28; cv.column_dimensions["C"].width = 100
rows = [
    ("Purpose", "End-to-end third-party risk management (TPRM) cycle for a 12-vendor portfolio: profiling, inherent risk, "
                "security questionnaire, evidence review, control-effectiveness scoring, residual risk, remediation and "
                "concentration-risk analysis."),
    ("Disclaimer", "NexoraPay and all vendors are fictional. Vendor names, responses and documents are synthetic and were "
                   "created to demonstrate methodology. Any resemblance to real companies is coincidental."),
    ("Frameworks", "ISO/IEC 27001:2022 (A.5.19-A.5.23 supplier relationships), NIST CSF 2.0 (GV.SC supply-chain risk), "
                   "India DPDP Act 2023 & DPDP Rules 2025, CERT-In Directions 2022, RBI IT outsourcing expectations."),
    ("How to use", "Blue text on yellow = inputs. Black = formulas. Green = pulled from another sheet. Change a factor score "
                   "(Vendor Inventory), a response (Responses) or a parameter (Methodology) and the register re-rates."),
    ("", ""),
    ("Sheet", "What it shows"),
    ("Dashboard", "KPIs, inherent vs residual distribution, remediation status, top-risk vendors."),
    ("Risk Register", "One row per vendor: inherent, CE %, residual rating, override, treatment, review cycle, key risks."),
    ("Vendor Inventory", "Step 1-2 - vendor profile and 5-factor inherent risk scoring."),
    ("Questionnaire", "Step 3 - 30 questions in 9 domains mapped to ISO 27001:2022, NIST CSF 2.0 and Indian regulation."),
    ("Responses", "Step 4 - 360 vendor answers with assessor validation and comments."),
    ("Evidence Tracker", "Step 4 - documents requested (SOC 2, ISO cert, PCI AOC, DR test, DPA...) and completeness %."),
    ("Control Scoring", "Step 5 - question -> domain -> weighted control-effectiveness %."),
    ("Remediation Tracker", "Step 7 - 44 findings with owners, SLA due dates, status, retest and overdue flag."),
    ("Concentration", "Step 8 - fourth-party hosting dependency, HHI and business-service exposure."),
    ("Methodology", "All scoring parameters: weights, bands, response scale, residual matrix, review & SLA model."),
]
r = 4
for a, b in rows:
    if a == "Sheet":
        header(cv, r, 2, [a, b]); r += 1; continue
    if a:
        cv.cell(row=r, column=2, value=a).font = F_BOLD
        c = cv.cell(row=r, column=3, value=b); c.font = F_B; c.alignment = WRAP
        cv.row_dimensions[r].height = 30 if len(b) > 100 else 16
    r += 1
legend = [("Input (hard-coded)", F_IN, FILL_IN), ("Formula", F_B, None), ("Link to another sheet", F_LINK, None)]
r += 1
cv.cell(row=r, column=2, value="Colour legend").font = F_BOLD; r += 1
for lab, f, fill in legend:
    c = cv.cell(row=r, column=2, value=lab); c.font = f
    if fill:
        c.fill = fill
    r += 1

# sheet order
order = ["Read Me", "Dashboard", "Risk Register", "Vendor Inventory", "Questionnaire", "Responses", "Evidence Tracker",
         "Control Scoring", "Remediation Tracker", "Concentration", "Methodology"]
wb._sheets = [wb[n] for n in order]
for ws in wb.worksheets:
    ws.sheet_properties.tabColor = {"Read Me": NAVY, "Dashboard": TEAL, "Risk Register": "C00000"}.get(ws.title, "8EA9DB")
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToHeight = 0
OUTFILE.parent.mkdir(exist_ok=True)
wb.save(OUTFILE)
print("saved", OUTFILE)
