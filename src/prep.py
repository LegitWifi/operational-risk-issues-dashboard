"""Clean the CFPB complaint extracts, run data-quality checks and load SQLite.

Each complaint is treated as an operational risk event (an "issue" raised by a
customer). Derived flags turn the raw columns into key risk indicators (KRIs).
"""
from pathlib import Path
import re
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW_FILES = ["credit_card_complaints.csv", "bank_account_or_service_complaints.csv"]
TAXONOMY = ROOT / "genai" / "issue_taxonomy.csv"

RELIEF = {"Closed with monetary relief", "Closed with non-monetary relief", "Closed with relief"}
VULNERABLE_TAGS = {"Older American", "Servicemember", "Older American, Servicemember"}

# Complete months for both products (bank accounts start in March 2012; data ends 10 April 2017)
TREND_START, TREND_END = "2012-03-01", "2017-03-31"


def load_raw() -> pd.DataFrame:
    frames = [pd.read_csv(RAW / f, low_memory=False) for f in RAW_FILES]
    return pd.concat(frames, ignore_index=True)


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    d = raw.copy()
    d["date_received"] = pd.to_datetime(d["date_received"], errors="coerce")
    d["date_sent_to_company"] = pd.to_datetime(d["date_sent_to_company"], errors="coerce")

    tax = pd.read_csv(TAXONOMY)
    d = d.merge(tax[["issue", "risk_theme"]], on="issue", how="left")

    d["days_to_company"] = (d["date_sent_to_company"] - d["date_received"]).dt.days
    d["is_untimely"] = (~d["timely_response"].astype(bool)).astype(int)
    # consumer_disputed is blank for some complaints: keep it NULL, never treat blank as "no"
    d["is_disputed"] = d["consumer_disputed"].map({True: 1, False: 0, "True": 1, "False": 0})
    d["is_relief"] = d["company_response_to_consumer"].isin(RELIEF).astype(int)
    d["is_monetary_relief"] = (d["company_response_to_consumer"] == "Closed with monetary relief").astype(int)
    d["is_vulnerable"] = d["tags"].isin(VULNERABLE_TAGS).astype(int)
    d["has_narrative"] = d["consumer_complaint_narrative"].notna().astype(int)
    d["is_late_routing"] = (d["days_to_company"] > 7).astype(int)
    d["is_open"] = d["company_response_to_consumer"].isin({"In progress"}).astype(int)
    d["year_month"] = d["date_received"].dt.to_period("M").astype(str)
    d["in_trend_window"] = d["date_received"].between(TREND_START, TREND_END).astype(int)
    d["submitted_via"] = d["submitted_via"].fillna("Unknown")
    d["state"] = d["state"].fillna("Unknown")

    top = d["company"].value_counts().head(10).index
    d["company_group"] = d["company"].where(d["company"].isin(top), "All other firms")
    return d


def months_low_coverage(d: pd.DataFrame, threshold: float = 0.9) -> int:
    t = d[d["in_trend_window"] == 1].groupby("year_month")["is_disputed"].apply(lambda s: s.notna().mean())
    return int((t < threshold).sum())


def data_quality(raw: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    """Checks a risk-reporting team would run before publishing numbers."""
    checks = [
        ("Rows loaded", len(raw), "Both extracts combined"),
        ("Duplicate complaint IDs", int(raw["complaint_id"].duplicated().sum()), "Must be 0"),
        ("Unparseable received dates", int(d["date_received"].isna().sum()), "Must be 0"),
        ("Issues without a risk theme", int(d["risk_theme"].isna().sum()), "Taxonomy must cover every issue"),
        ("Sent to company before received", int((d["days_to_company"] < 0).sum()),
         "Negative handling lag: date-entry error, flagged not dropped"),
        ("Routing lag over 30 days", int((d["days_to_company"] > 30).sum()), "Outliers kept, reported separately"),
        ("Dispute flag blank", int(d["is_disputed"].isna().sum()),
         "Excluded from dispute-rate denominator"),
        ("Months with dispute flag on under 90% of complaints", months_low_coverage(d),
         "Dispute rate not reported for these months (from Jan 2017)"),
        ("State missing", int((d["state"] == "Unknown").sum()), "Kept as 'Unknown'"),
        ("Still in progress", int(d["is_open"].sum()), "Open items at extract date"),
    ]
    return pd.DataFrame(checks, columns=["check", "value", "treatment"])


def to_sqlite(d: pd.DataFrame, conn: sqlite3.Connection) -> None:
    cols = ["complaint_id", "date_received", "year_month", "in_trend_window", "product", "issue",
            "risk_theme", "company", "company_group", "state", "submitted_via",
            "company_response_to_consumer", "days_to_company", "is_untimely", "is_disputed",
            "is_relief", "is_monetary_relief", "is_vulnerable", "has_narrative", "is_late_routing", "is_open"]
    t = d[cols].copy()
    t["date_received"] = t["date_received"].dt.strftime("%Y-%m-%d")
    t.to_sql("complaints", conn, index=False, if_exists="replace")


def load_queries(path=ROOT / "sql" / "analysis.sql") -> dict:
    text = Path(path).read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip().rstrip(";") for i in range(1, len(parts), 2)}
