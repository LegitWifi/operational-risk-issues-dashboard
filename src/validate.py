"""Cross-check: recompute each headline measure from the Power BI fact table (pandas)
and compare it with the SQL result. Writes docs/VALIDATION.md. Run after build.py."""
from pathlib import Path
import json

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PBI, OUT = ROOT / "powerbi" / "data", ROOT / "data" / "processed"

f = pd.read_csv(PBI / "fact_complaints.csv")
iss = pd.read_csv(PBI / "dim_issue.csv")
comp = pd.read_csv(PBI / "dim_company.csv")
k = json.loads((OUT / "metrics.json").read_text())["kpis"]
sla = pd.read_csv(OUT / "sla_breach_concentration.csv")
par = pd.read_csv(OUT / "issue_pareto.csv")
yr = pd.read_csv(OUT / "yearly_trend.csv").groupby("year")["complaints"].sum()

fi = f.merge(iss, on="issue_key").merge(comp, on="company_key")
by_issue = fi.groupby("issue").size().sort_values(ascending=False)
breach_by_firm = fi.groupby("company")["is_untimely"].sum().sort_values(ascending=False)
f["year"] = f["date"].str[:4]
y = f.groupby("year").size()

rows = [
    ("Complaints", f"{len(f):,}", f"{int(k['complaints']):,}"),
    ("SLA Breach %", f"{100 * f.is_untimely.mean():.2f}%", f"{k['sla_breach_pct']:.2f}%"),
    ("Dispute %", f"{100 * f.is_disputed.sum() / f.is_disputed.count():.1f}%", f"{k['dispute_pct']:.1f}%"),
    ("Dispute Flag Coverage %", f"{100 * f.is_disputed.count() / len(f):.1f}%", "(pandas only)"),
    ("Remediation %", f"{100 * f.is_relief.mean():.1f}%", f"{k['relief_pct']:.1f}%"),
    ("Monetary Relief %", f"{100 * f.is_monetary_relief.mean():.1f}%", f"{k['monetary_relief_pct']:.1f}%"),
    ("Late Routing %", f"{100 * f.is_late_routing.mean():.1f}%", f"{k['late_routing_pct']:.1f}%"),
    ("Vulnerable Customer %", f"{100 * f.is_vulnerable.mean():.1f}%", f"{k['vulnerable_pct']:.1f}%"),
    ("Avg Days to Company", f"{f.days_to_company.mean():.2f}", "(pandas only)"),
    ("Open Items", f"{int(f.is_open.sum()):,}", "(pandas only)"),
    ("Top 10 issues, cumulative share",
     f"{100 * by_issue.head(10).sum() / len(f):.1f}%", f"{par.loc[9, 'cumulative_pct']:.1f}%"),
    ("Top firm's share of SLA breaches",
     f"{100 * breach_by_firm.iloc[0] / breach_by_firm.sum():.1f}%", f"{sla.loc[0, 'share_of_all_breaches_pct']:.1f}%"),
    ("Complaints 2016 vs 2013 (growth)",
     f"{100 * (y['2016'] / y['2013'] - 1):.1f}%", f"{100 * (yr[2016] / yr[2013] - 1):.1f}%"),
]
lines = ["# Validation: Power BI fact table vs SQL", "",
         "Each measure recomputed in pandas from `powerbi/data/fact_complaints.csv` and compared with the SQL output "
         "in `data/processed`. After building the report, your Power BI cards should show the same values "
         "(with no slicers applied).", "",
         "| Measure | From fact table (pandas) | From SQL | Match |", "|---|---|---|---|"]
ok = True
for name, a, b in rows:
    match = "n/a" if b.startswith("(") else ("yes" if a == b else "NO")
    ok &= match != "NO"
    lines.append(f"| {name} | {a} | {b} | {match} |")
(ROOT / "docs" / "VALIDATION.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
assert ok, "A measure does not match between pandas and SQL"
