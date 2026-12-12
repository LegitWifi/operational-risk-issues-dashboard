"""Download the two raw CFPB complaint extracts into data/raw (about 69 MB in total).

The data is public CFPB Consumer Complaint Database data
(https://www.consumerfinance.gov/data-research/consumer-complaints/). These two product
extracts (credit cards; bank accounts or services) are fetched from a public GitHub copy.
"""
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = ("https://raw.githubusercontent.com/weztcy/"
        "Bank-and-Credit-Card-Complaints-Risk-Resolution-Analysis/main/dataset/")
FILES = ["credit_card_complaints.csv", "bank_account_or_service_complaints.csv"]

if __name__ == "__main__":
    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = raw / name
        if target.exists():
            print(f"{name} already present")
            continue
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(BASE + name, target)
    print("Done. Next: python src/build.py")
