"""One command rebuilds everything: python src/build.py

1. Clean the raw CFPB extracts and run data-quality checks
2. Load SQLite and run every named query in sql/analysis.sql
3. Export query results (data/processed/) and Power BI star-schema tables (powerbi/data/)
4. Write metrics.json, the verified numbers behind the executive summary
"""
from pathlib import Path
import json
import sqlite3
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prep  # noqa: E402

ROOT = prep.ROOT
OUT = ROOT / "data" / "processed"
PBI = ROOT / "powerbi" / "data"


def star_schema(d: pd.DataFrame) -> dict:
    dim_issue = (pd.read_csv(prep.TAXONOMY)[["issue", "risk_theme"]]
                 .reset_index().rename(columns={"index": "issue_key"}))
    dim_issue["issue_key"] += 1
    dim_product = pd.DataFrame({"product": sorted(d["product"].unique())})
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))
    dim_company = (d.groupby(["company", "company_group"]).size().reset_index(name="complaints")
                   .sort_values("complaints", ascending=False).drop(columns="complaints"))
    dim_company.insert(0, "company_key", range(1, len(dim_company) + 1))
    # Anonymised peer label (Firm A = most complaints) for sharing benchmarks without naming firms
    top = [c for c in dim_company["company"] if c in set(d["company_group"])][:10]
    letters = {c: f"Firm {chr(65 + i)}" for i, c in enumerate(top)}
    dim_company["peer_label"] = dim_company["company"].map(letters).fillna("All other firms")
    days = pd.date_range(d["date_received"].min(), d["date_received"].max(), freq="D")
    dim_date = pd.DataFrame({"date": days})
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = "Q" + dim_date["date"].dt.quarter.astype(str)
    dim_date["month_num"] = dim_date["date"].dt.month
    dim_date["month"] = dim_date["date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["date"].dt.strftime("%Y-%m")
    dim_date["in_trend_window"] = dim_date["date"].between(prep.TREND_START, prep.TREND_END).astype(int)

    f = (d.merge(dim_issue[["issue", "issue_key"]], on="issue")
          .merge(dim_product, on="product")
          .merge(dim_company[["company", "company_key"]], on="company"))
    fact = f[["complaint_id", "date_received", "product_key", "issue_key", "company_key", "state",
              "submitted_via", "company_response_to_consumer", "days_to_company", "is_untimely",
              "is_disputed", "is_relief", "is_monetary_relief", "is_vulnerable", "has_narrative",
              "is_late_routing", "is_open"]].rename(columns={"date_received": "date",
                                                             "submitted_via": "channel",
                                                             "company_response_to_consumer": "response"})
    fact["date"] = fact["date"].dt.strftime("%Y-%m-%d")
    fact["is_disputed"] = fact["is_disputed"].astype("Int64")  # 1 / 0 / blank, so Power BI reads it as whole number
    dim_date["date"] = dim_date["date"].dt.strftime("%Y-%m-%d")
    assert len(fact) == len(d), "Row count changed while building the fact table"
    return {"fact_complaints": fact, "dim_date": dim_date, "dim_issue": dim_issue,
            "dim_product": dim_product, "dim_company": dim_company}


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    PBI.mkdir(parents=True, exist_ok=True)
    raw = prep.load_raw()
    d = prep.clean(raw)
    dq = prep.data_quality(raw, d)
    dq.to_csv(OUT / "data_quality_checks.csv", index=False)
    assert dq.loc[dq.check == "Duplicate complaint IDs", "value"].item() == 0
    assert dq.loc[dq.check == "Issues without a risk theme", "value"].item() == 0

    conn = sqlite3.connect(":memory:")
    prep.to_sqlite(d, conn)
    results = {}
    for name, q in prep.load_queries().items():
        results[name] = pd.read_sql(q, conn)
        results[name].to_csv(OUT / f"{name}.csv", index=False)

    for name, table in star_schema(d).items():
        table.to_csv(PBI / f"{name}.csv", index=False)

    k = results["kpis"].iloc[0].to_dict()
    metrics = {
        "kpis": k,
        "themes": results["theme_summary"].to_dict(orient="records"),
        "top_issues": results["issue_pareto"].head(10).to_dict(orient="records"),
        "dispute_drivers": results["dispute_drivers"].head(8).to_dict(orient="records"),
        "vulnerable": results["vulnerable_customers"].to_dict(orient="records"),
        "responses": results["response_outcomes"].to_dict(orient="records"),
        "channels": results["channel_summary"].to_dict(orient="records"),
        "sla_concentration": results["sla_breach_concentration"].to_dict(orient="records"),
        "monthly": results["monthly_trend"].to_dict(orient="records"),
        "emerging_risk": results["emerging_risk_firm"].to_dict(orient="records"),
        "data_quality": dq.to_dict(orient="records"),
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, default=str))
    return results


if __name__ == "__main__":
    res = main()
    print(res["kpis"].T.to_string(header=False))
    print(f"\nWrote {len(res)} query results to data/processed and the star schema to powerbi/data")
