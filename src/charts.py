"""Dashboard charts for Third-Party Risk Radar (matplotlib, static PNG for the README)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Palette - risk ratings use a fixed status scale and always carry a text label
RISK = {"Critical": "#dc3c3d", "High": "#f18a59", "Medium": "#fbb315", "Low": "#0aac23"}
BLUE = "#257de0"
GREY = "#9c9c9c"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
    "axes.titlesize": 13, "axes.titlelocation": "left", "figure.dpi": 150,
})


def _save(fig, path):
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def risk_radar(reg: pd.DataFrame, out: Path):
    """Inherent score vs control effectiveness, coloured by residual rating."""
    fig, ax = plt.subplots(figsize=(10, 6.4))
    for x in (50, 70, 85):
        ax.axvline(x, color=GRID, lw=1, zorder=0)
    for y in (40, 60, 80):
        ax.axhline(y, color=GRID, lw=1, zorder=0)
    for rating, c in RISK.items():
        d = reg[reg.residual_rating == rating]
        ax.scatter(d.control_effectiveness_pct, d.inherent_score, s=110, color=c,
                   edgecolor="white", linewidth=2, zorder=3, label=f"{rating} residual")
    offsets = {"V08": (6, -12), "V07": (-8, 8), "V01": (-10, -4), "V11": (6, -12), "V04": (6, -12),
               "V06": (6, 4), "V03": (-8, 8), "V05": (6, 4), "V09": (6, -12)}
    for _, r in reg.iterrows():
        dx, dy = offsets.get(r.vendor_id, (8, 4))
        ha = "right" if dx < 0 else "left"
        ax.annotate(r.vendor_name, (r.control_effectiveness_pct, r.inherent_score), xytext=(dx, dy),
                    textcoords="offset points", fontsize=8.5, color=TEXT, ha=ha)
    ax.set_xlim(30, 104); ax.set_ylim(15, 104)
    ax.set_xlabel("Control effectiveness (%)  →  stronger controls")
    ax.set_ylabel("Inherent risk score (20–100)")
    for x, lab in ((40, "Weak"), (60, "Needs\nImprovement"), (77.5, "Satisfactory"), (94.5, "Strong")):
        ax.text(x, 102, lab, ha="center", va="top", fontsize=8, color=TEXT2)
    for y, lab in ((90, "Critical"), (70, "High"), (50, "Medium"), (27, "Low")):
        ax.text(30.6, y, lab, rotation=90, va="center", fontsize=8, color=TEXT2)
    ax.set_title("Vendor risk radar – inherent risk vs control effectiveness")
    ax.legend(loc="lower left", bbox_to_anchor=(0.045, 0.0), frameon=False, fontsize=8.5, title="Residual rating", title_fontsize=8.5)
    _save(fig, out / "01_risk_radar.png")


def residual_matrix(reg: pd.DataFrame, matrix: dict, out: Path):
    tiers = ["Critical", "High", "Medium", "Low"]
    ces = ["Weak", "Needs Improvement", "Satisfactory", "Strong"]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for i, t in enumerate(tiers):
        for j, c in enumerate(ces):
            res = matrix[t][c]
            ax.add_patch(plt.Rectangle((j + 0.03, 3 - i + 0.03), 0.94, 0.94, color=RISK[res], alpha=0.22, lw=0))
            ax.text(j + 0.07, 3 - i + 0.88, res, fontsize=8, color=TEXT2, va="top")
            ids = reg[(reg.inherent_rating == t) & (reg.ce_rating == c)]
            for k, (_, r) in enumerate(ids.iterrows()):
                flag = " ▲" if "override" in r.residual_basis else ""
                ax.text(j + 0.5, 3 - i + 0.62 - k * 0.15, f"{r.vendor_name}{flag}", ha="center",
                        va="center", fontsize=8.5, color=TEXT, fontweight="bold" if r.residual_rating == "Critical" else None)
    ax.set_xlim(0, 4); ax.set_ylim(0, 4)
    ax.set_xticks(np.arange(4) + 0.5, ces); ax.set_yticks(np.arange(4) + 0.5, tiers[::-1])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("Control effectiveness rating"); ax.set_ylabel("Inherent risk tier")
    ax.set_title("Residual risk matrix – where each vendor lands")
    fig.text(0.125, -0.02, "Cell label = residual rating from the matrix.  ▲ = raised to High by the "
             "critical-control override.", fontsize=8, color=TEXT2)
    _save(fig, out / "02_residual_matrix.png")


def domain_heatmap(domains: pd.DataFrame, reg: pd.DataFrame, out: Path):
    d = domains.set_index("vendor_id").drop(columns=["vendor_name"], errors="ignore")
    order = reg.vendor_id.tolist()
    d = d.loc[order]
    names = reg.set_index("vendor_id").loc[order, "vendor_name"]
    short = {"A": "Governance &\nAssurance", "B": "Identity &\nAccess", "C": "Data\nProtection", "D": "Vuln. &\nPatching",
             "E": "Logging &\nMonitoring", "F": "Incident\nResponse", "G": "BCP / DR", "H": "Sub-\nprocessors",
             "I": "Privacy"}
    cols = [short[c[0]] for c in d.columns]
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("seq", SEQ)
    fig, ax = plt.subplots(figsize=(12, 6.2))
    vals = d.values.astype(float)
    ax.imshow(np.ma.masked_invalid(vals), cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            v = vals[i, j]
            txt = "–" if np.isnan(v) else f"{v:.0f}"
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.5,
                    color="white" if (not np.isnan(v) and v >= 60) else TEXT)
    ax.set_xticks(range(len(cols)), cols, fontsize=8.5)
    ax.set_yticks(range(len(order)), [f"{n} ({reg.set_index('vendor_id').loc[i, 'residual_rating']})"
                                      for i, n in zip(order, names)], fontsize=8.5)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(cols)), minor=True); ax.set_yticks(np.arange(-.5, len(order)), minor=True)
    ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="minor", length=0)
    ax.set_title("Control effectiveness by domain (%) – darker = stronger")
    fig.text(0.13, -0.01, "– = domain not in scope (OfficeNest answered the 8-question Lite questionnaire).", fontsize=8, color=TEXT2)
    _save(fig, out / "03_domain_heatmap.png")


def concentration_chart(conc: pd.DataFrame, out: Path):
    c = conc.sort_values("vendors_dependent")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.barh(c.provider, c.vendors_dependent, color=BLUE, height=0.55)
    for y, (_, r) in enumerate(c.iterrows()):
        ax.text(r.vendors_dependent + 0.1, y, f"{r.vendors_dependent} vendor{'s' if r.vendors_dependent > 1 else ''}  ·  {r.spend_share_pct:.0f}% of vendor spend exposed",
                va="center", fontsize=9, color=TEXT)
    ax.set_xlim(0, 11.5); ax.set_xlabel("Vendors hosted on / dependent on provider (incl. direct use)")
    ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0)
    ax.set_title("Concentration risk – hosting (fourth-party) dependency")
    _save(fig, out / "04_concentration.png")


def remediation_chart(rem: pd.DataFrame, out: Path):
    status_col = {"Overdue": RISK["Critical"], "Open": GREY, "In Progress": BLUE, "Closed": RISK["Low"]}
    t = rem.pivot_table(index="vendor_name", columns="computed_status", values="finding_id",
                        aggfunc="count", fill_value=0)
    t = t.reindex(columns=[s for s in status_col if s in t.columns])
    t = t.loc[t.sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    left = np.zeros(len(t))
    for s in t.columns:
        ax.barh(t.index, t[s], left=left, color=status_col[s], height=0.6, label=s, edgecolor="white", linewidth=2)
        left += t[s].values
    for y, tot in enumerate(left):
        ax.text(tot + 0.2, y, f"{int(tot)}", va="center", fontsize=9)
    ax.set_xlabel("Findings"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=4, frameon=False, loc="lower right", fontsize=8.5)
    ax.set_title("Remediation tracker – findings by vendor and status")
    _save(fig, out / "05_remediation_status.png")


def make_charts(reg, domains, conc, rem, outdir: Path):
    from tprm_engine import RESIDUAL_MATRIX
    outdir.mkdir(parents=True, exist_ok=True)
    risk_radar(reg, outdir)
    residual_matrix(reg, RESIDUAL_MATRIX, outdir)
    domain_heatmap(domains, reg, outdir)
    concentration_chart(conc, outdir)
    remediation_chart(rem, outdir)
