"""
Third-Party Risk Radar - TPRM scoring engine
============================================
Reads the vendor dataset in ../data, applies the NexoraPay TPRM methodology
and writes the Vendor Risk Register, domain scores, concentration analysis
and dashboard charts to ../outputs.

    python src/tprm_engine.py            # run from the repository root
    python src/tprm_engine.py --no-charts

Methodology (see docs/01_METHODOLOGY.md):
  1. Inherent risk   = weighted profile score (5 factors, 1-5)  -> 20-100
  2. Control effectiveness (CE) = weighted questionnaire score   -> 0-100 %
  3. Residual risk   = Inherent tier x CE rating matrix
                       + critical-control override (floor = High)
  4. Review frequency and remediation SLA follow the residual rating.
"""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "outputs"

# ----------------------------------------------------------------- model
INHERENT_WEIGHTS = {            # must sum to 1.0
    "data_sensitivity": 0.30,
    "business_criticality": 0.25,
    "system_access": 0.20,
    "regulatory_exposure": 0.15,
    "substitutability": 0.10,
}
INHERENT_BANDS = [(80, "Critical"), (60, "High"), (40, "Medium"), (0, "Low")]

RESPONSE_SCORE = {
    "Yes - Evidence Verified": 1.0,
    "Yes - Self-Attested": 0.6,   # documentation gap: claimed, not evidenced
    "Partial": 0.4,
    "No": 0.0,
    "N/A": None,                  # excluded from the denominator
}
CE_BANDS = [(85, "Strong"), (70, "Satisfactory"), (50, "Needs Improvement"), (0, "Weak")]

# Residual risk matrix: rows = inherent tier, columns = control effectiveness
RESIDUAL_MATRIX = {
    "Critical": {"Strong": "Medium", "Satisfactory": "High",   "Needs Improvement": "Critical", "Weak": "Critical"},
    "High":     {"Strong": "Low",    "Satisfactory": "Medium", "Needs Improvement": "High",     "Weak": "Critical"},
    "Medium":   {"Strong": "Low",    "Satisfactory": "Low",    "Needs Improvement": "Medium",   "Weak": "High"},
    "Low":      {"Strong": "Low",    "Satisfactory": "Low",    "Needs Improvement": "Low",      "Weak": "Medium"},
}
RANK = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}

# Oversight model driven by residual rating
REVIEW_MONTHS = {"Critical": 3, "High": 6, "Medium": 12, "Low": 24}
REMEDIATION_SLA_DAYS = {"Critical": 30, "High": 60, "Medium": 90, "Low": 180}
TREATMENT = {"Critical": "Mitigate - escalate to Risk Committee",
             "High": "Mitigate - remediation plan required",
             "Medium": "Mitigate / monitor",
             "Low": "Accept - standard monitoring"}

ASSESSMENT_DATE = date(2026, 10, 9)   # findings issued to vendors
AS_OF_DATE = date(2026, 11, 25)       # reporting date


def band(score: float, bands) -> str:
    for threshold, label in bands:
        if score >= threshold:
            return label
    return bands[-1][1]


def add_months(d: date, months: int) -> date:
    m = d.month - 1 + months
    y, m = d.year + m // 12, m % 12 + 1
    return date(y, m, min(d.day, 28))


# ----------------------------------------------------------------- steps
def load():
    return (pd.read_csv(DATA / "vendors.csv"),
            pd.read_csv(DATA / "questionnaire.csv"),
            pd.read_csv(DATA / "domain_weights.csv"),
            pd.read_csv(DATA / "responses.csv", keep_default_na=False),
            pd.read_csv(DATA / "evidence_log.csv", keep_default_na=False),
            pd.read_csv(DATA / "remediation_tracker.csv", parse_dates=["date_raised", "due_date", "closed_date"]))


def inherent_risk(vendors: pd.DataFrame) -> pd.DataFrame:
    v = vendors.copy()
    v["inherent_score"] = sum(v[f] * w for f, w in INHERENT_WEIGHTS.items()) * 20
    v["inherent_score"] = v["inherent_score"].round(1)
    v["inherent_rating"] = v["inherent_score"].apply(lambda s: band(s, INHERENT_BANDS))
    return v


def control_effectiveness(responses, questionnaire, weights) -> tuple[pd.DataFrame, pd.DataFrame]:
    r = responses.merge(questionnaire[["question_id", "domain", "critical_control"]], on="question_id")
    r["score"] = r["response"].map(RESPONSE_SCORE)
    # domain score = mean of applicable questions in that domain
    dom = (r.dropna(subset=["score"]).groupby(["vendor_id", "domain"])["score"].mean()
             .unstack("domain"))
    w = weights.set_index("domain")["weight_pct"]
    dom = dom.reindex(columns=w.index)
    applicable_w = dom.notna().mul(w, axis=1).sum(axis=1)
    ce = (dom.fillna(0).mul(w, axis=1).sum(axis=1) / applicable_w * 100).round(1)

    crit_gaps = (r[(r["critical_control"] == "Y") & (r["score"].notna()) & (r["score"] <= 0.4)]
                 .groupby("vendor_id").size())
    out = pd.DataFrame({"control_effectiveness_pct": ce,
                        "critical_control_gaps": crit_gaps}).fillna({"critical_control_gaps": 0})
    out["critical_control_gaps"] = out["critical_control_gaps"].astype(int)
    out["ce_rating"] = out["control_effectiveness_pct"].apply(lambda s: band(s, CE_BANDS))
    counts = r.pivot_table(index="vendor_id", columns="response", values="question_id", aggfunc="count").fillna(0)
    out["questions_answered"] = counts.drop(columns=["N/A"], errors="ignore").sum(axis=1).astype(int)
    out["self_attested"] = counts.get("Yes - Self-Attested", 0).astype(int)
    out["partial_or_no"] = (counts.get("Partial", 0) + counts.get("No", 0)).astype(int)
    return out.reset_index(), (dom * 100).round(0).reset_index()


def residual_risk(row) -> tuple[str, str]:
    matrix = RESIDUAL_MATRIX[row["inherent_rating"]][row["ce_rating"]]
    if (row["critical_control_gaps"] > 0 and row["inherent_rating"] in ("Critical", "High")
            and RANK[matrix] < RANK["High"]):
        return "High", f"Matrix = {matrix}; raised to High (critical-control gap override)"
    return matrix, "Matrix result"


def evidence_completeness(evidence: pd.DataFrame) -> pd.Series:
    app = evidence[evidence["status"] != "N/A"]
    return (app.assign(ok=app["status"].eq("Valid")).groupby("vendor_id")["ok"].mean() * 100).round(0)


def build_register(vendors, ce, evidence) -> pd.DataFrame:
    reg = inherent_risk(vendors).merge(ce, on="vendor_id")
    reg[["residual_rating", "residual_basis"]] = reg.apply(lambda r: pd.Series(residual_risk(r)), axis=1)
    reg["evidence_completeness_pct"] = reg["vendor_id"].map(evidence_completeness(evidence))
    reg["treatment"] = reg["residual_rating"].map(TREATMENT)
    reg["review_frequency_months"] = reg["residual_rating"].map(REVIEW_MONTHS)
    reg["next_review_date"] = reg["review_frequency_months"].apply(lambda m: add_months(ASSESSMENT_DATE, m))
    reg["remediation_sla_days"] = reg["residual_rating"].map(REMEDIATION_SLA_DAYS)
    reg["_rank"] = reg["residual_rating"].map(RANK)
    reg = reg.sort_values(["_rank", "inherent_score"], ascending=[False, False]).drop(columns="_rank")
    cols = ["vendor_id", "vendor_name", "category", "relationship_owner", "annual_contract_value_inr_lakh",
            "inherent_score", "inherent_rating", "control_effectiveness_pct", "ce_rating",
            "critical_control_gaps", "self_attested", "partial_or_no", "evidence_completeness_pct",
            "residual_rating", "residual_basis", "treatment", "review_frequency_months",
            "next_review_date", "remediation_sla_days"]
    return reg[cols]


def concentration(vendors: pd.DataFrame, register: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    v = vendors.merge(register[["vendor_id", "inherent_rating", "residual_rating"]], on="vendor_id")
    host = v["hosting_provider_4th_party"].str.replace(r" \(self\)", "", regex=True)
    v = v.assign(provider=host)
    grp = v.groupby("provider").agg(
        vendors_dependent=("vendor_id", "count"),
        vendor_list=("vendor_name", lambda s: ", ".join(s)),
        critical_or_high_inherent=("inherent_rating", lambda s: int(s.isin(["Critical", "High"]).sum())),
        spend_inr_lakh=("annual_contract_value_inr_lakh", "sum"),
    ).sort_values("vendors_dependent", ascending=False)
    total_spend = v["annual_contract_value_inr_lakh"].sum()
    grp["spend_share_pct"] = (grp["spend_inr_lakh"] / total_spend * 100).round(1)
    # Herfindahl-Hirschman Index on direct vendor spend (0-10,000)
    share = v["annual_contract_value_inr_lakh"] / total_spend * 100
    hhi_vendor = round(float((share ** 2).sum()))
    hhi_provider = round(float(((grp["spend_inr_lakh"] / total_spend * 100) ** 2).sum()))
    services = (v.assign(svc=v["business_services"].str.split("; ")).explode("svc"))
    svc_total = services["svc"].nunique()
    top = grp.index[0]
    svc_top = services.loc[services["provider"] == top, "svc"].nunique()
    metrics = {"total_spend_inr_lakh": int(total_spend), "hhi_direct_vendor_spend": hhi_vendor,
               "hhi_by_hosting_provider": hhi_provider, "top_provider": top,
               "top_provider_vendor_count": int(grp.iloc[0]["vendors_dependent"]),
               "business_services_total": int(svc_total), "business_services_on_top_provider": int(svc_top),
               "top3_vendor_spend_share_pct": round(float(share.nlargest(3).sum()), 1)}
    return grp.reset_index(), metrics


def remediation_status(rem: pd.DataFrame) -> pd.DataFrame:
    asof = pd.Timestamp(AS_OF_DATE)
    rem = rem.copy()
    rem["computed_status"] = rem.apply(
        lambda r: "Closed" if r["status"] == "Closed"
        else ("Overdue" if r["due_date"] < asof else r["status"]), axis=1)
    rem["days_open"] = rem.apply(
        lambda r: ((r["closed_date"] if pd.notna(r["closed_date"]) else asof) - r["date_raised"]).days, axis=1)
    return rem


# ----------------------------------------------------------------- charts
def charts(register, domains, conc, rem, outdir: Path):
    from charts import make_charts          # local module, matplotlib only
    make_charts(register, domains, conc, rem, outdir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-charts", action="store_true")
    args = ap.parse_args()

    vendors, questionnaire, weights, responses, evidence, rem = load()
    assert abs(sum(INHERENT_WEIGHTS.values()) - 1) < 1e-9
    assert weights["weight_pct"].sum() == 100

    ce, domains = control_effectiveness(responses, questionnaire, weights)
    register = build_register(vendors, ce, evidence)
    conc, metrics = concentration(vendors, register)
    rem = remediation_status(rem)

    OUT.mkdir(exist_ok=True)
    register.to_csv(OUT / "vendor_risk_register.csv", index=False)
    domains.merge(vendors[["vendor_id", "vendor_name"]], on="vendor_id").to_csv(OUT / "domain_scores.csv", index=False)
    conc.to_csv(OUT / "concentration_analysis.csv", index=False)
    rem.to_csv(OUT / "remediation_status.csv", index=False, date_format="%Y-%m-%d")
    pd.Series(metrics).to_csv(OUT / "concentration_metrics.csv", header=["value"])

    print("\nVENDOR RISK REGISTER (sorted by residual risk)")
    print(register[["vendor_id", "vendor_name", "inherent_score", "inherent_rating",
                    "control_effectiveness_pct", "ce_rating", "critical_control_gaps",
                    "residual_rating"]].to_string(index=False))
    print("\nResidual distribution:", register["residual_rating"].value_counts().to_dict())
    print("Concentration:", metrics)
    print("Remediation:", rem["computed_status"].value_counts().to_dict())
    if not args.no_charts:
        charts(register, domains, conc, rem, OUT / "charts")
        print(f"Charts written to {OUT / 'charts'}")


if __name__ == "__main__":
    main()
