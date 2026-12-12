# Validation: Power BI fact table vs SQL

Each measure recomputed in pandas from `powerbi/data/fact_complaints.csv` and compared with the SQL output in `data/processed`. After building the report, your Power BI cards should show the same values (with no slicers applied).

| Measure | From fact table (pandas) | From SQL | Match |
|---|---|---|---|
| Complaints | 172,529 | 172,529 | yes |
| SLA Breach % | 1.83% | 1.83% | yes |
| Dispute % | 20.6% | 20.6% | yes |
| Dispute Flag Coverage % | 95.5% | (pandas only) | n/a |
| Remediation % | 31.4% | 31.4% | yes |
| Monetary Relief % | 20.8% | 20.8% | yes |
| Late Routing % | 5.7% | 5.7% | yes |
| Vulnerable Customer % | 14.4% | 14.4% | yes |
| Avg Days to Company | 2.94 | (pandas only) | n/a |
| Open Items | 788 | (pandas only) | n/a |
| Top 10 issues, cumulative share | 74.7% | 74.7% | yes |
| Top firm's share of SLA breaches | 57.2% | 57.2% | yes |
| Complaints 2016 vs 2013 (growth) | 62.0% | 62.0% | yes |
