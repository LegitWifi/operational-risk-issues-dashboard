# Operational Risk Issues Dashboard (Power BI, SQL, Python, Gen-AI)

An operational risk reporting project on **172,529 real customer complaints** about credit cards and bank accounts (CFPB Consumer Complaint Database, Dec 2011 to Apr 2017). Each complaint is treated as a customer-raised issue and tracked with key risk indicators (KRIs). The work covers trend analysis, root cause analysis, an emerging-risk event, data-quality controls and an executive summary, with a four-page Power BI report built on a star schema.

**Read first:** [Executive summary](docs/EXECUTIVE_SUMMARY.md) · [Power BI build guide](docs/POWERBI_BUILD_GUIDE.md) · [Validation](docs/VALIDATION.md) · [How Gen-AI was used](genai/GENAI_LOG.md)

## Key risk indicators

| KRI | Value |
|---|---|
| Complaints (issues raised) | 172,529 |
| SLA breach rate (late response) | 1.83% |
| Dispute rate (customer rejected the response) | 20.6% |
| Remediation rate (closed with relief) | 31.4% |
| Late routing rate (over 7 days to reach the firm) | 5.7% |
| Vulnerable-customer share (older Americans, servicemembers) | 14.4% |

## Findings

1. **Rising, concentrated volume:** complaints grew 62% from 2013 to 2016; three risk themes make up 77% of them, and 4 of 38 issues make up half.
2. **Emerging risk event:** one firm accounts for 57.2% of all SLA breaches. From September 2016 its monthly complaints tripled and its late-response rate went from 4-8% to 25-78%, while all other firms stayed at 0.4-0.8%.
3. **Remediation reduces repeat risk:** complaints closed with monetary relief are disputed 10.4% of the time, against 25.0% for explanation-only closures.
4. **Conduct themes are disputed most:** Sales & Marketing Conduct (24.9%) and Credit Reporting (24.5%).
5. **Control gap in paper channels:** post and fax complaints are routed late 2.7 to 3.2 times as often as web complaints.

![Monthly trend](images/1_monthly_trend.png)
![Emerging risk](images/4_emerging_risk_sla.png)
![Issue Pareto](images/3_issue_pareto.png)

More previews: [risk themes](images/2_risk_themes.png) · [disputes by response](images/5_dispute_by_response.png) · [late routing by channel](images/6_channel_late_routing.png). These charts are Python previews of the analysis; the interactive report is built in Power BI.

## Power BI report

The data model is a star schema: one fact table (`fact_complaints`, 172,529 rows) and four dimensions (date, issue with risk theme, product, company). The report has four pages:

1. **Executive Overview:** KRI cards, monthly trend with rolling average, risk themes, AI smart narrative
2. **Trends and Emerging Risk:** month-on-month change, SLA breach rate of the top-breach firm vs all others, dispute rate with coverage rule
3. **Root Cause Analysis:** issue Pareto, theme-by-product dispute heat map, volume vs dispute priority matrix
4. **Controls and Data Quality:** late routing by channel, anonymised peer benchmark, data-quality log

All measures are in [`powerbi/dax/measures.dax`](powerbi/dax/measures.dax) (time intelligence, Pareto, dynamic titles, coverage-aware dispute rate). Follow the [build guide](docs/POWERBI_BUILD_GUIDE.md) to assemble the report; page screenshots go in `images/powerbi/`.

## Data quality controls

`src/prep.py` runs checks before any number is published (results in `data/processed/data_quality_checks.csv`):

- 0 duplicate complaint IDs and 0 unmapped issues (the build stops otherwise)
- 1,563 complaints sent to the firm before they were received: flagged, not dropped
- Dispute flag blank for 7,841 complaints, and coverage falls to 11-18% from Feb 2017: dispute rate excludes blanks and is not reported for months under 90% coverage

## Gen-AI

A Gen-AI assistant (Claude) proposed the 38-issue to 9-theme risk taxonomy, drafted the SQL, DAX and executive summary, and flagged the dispute-coverage problem. Every number was verified independently. `genai/draft_summary.py` turns the verified metrics into a prompt for ChatGPT, Copilot or Claude. Details: [GENAI_LOG.md](genai/GENAI_LOG.md).

## How to run

```bash
pip install -r requirements.txt
python src/download_data.py   # fetches the two raw CFPB extracts (about 69 MB)
python src/build.py           # cleans, checks, runs all SQL, exports the Power BI tables
python src/validate.py        # cross-checks every headline measure
python src/charts.py          # preview charts
```

## Repository structure

```
data/raw/            raw CFPB extracts (downloaded, not committed)
data/processed/      query results, data-quality checks, metrics.json
src/                 prep.py (cleaning, KRIs, checks), build.py, validate.py, charts.py, download_data.py
sql/analysis.sql     13 named queries (CTEs, window functions: LAG, RANK, running totals)
powerbi/data/        star-schema CSVs for Power BI
powerbi/dax/         all DAX measures
powerbi/             Power Query script and report theme
genai/               risk taxonomy, Gen-AI log, prompt builder
docs/                executive summary, Power BI build guide, validation
images/              preview charts
```

## Limitations

- The CFPB database is not a statistical sample, and larger firms receive more complaints, so firm comparisons show volumes and rates, not overall firm quality. The peer benchmark uses anonymised labels.
- The extract ends in April 2017 and covers two products only.
- Risk themes are an analyst-defined grouping of CFPB issue types, not a regulatory taxonomy.

## Data source

[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/), public data. The credit card and bank account extracts used here are fetched from a public GitHub copy by `src/download_data.py`.

Author: Rishav Kelwin Toppo · [github.com/LegitWifi](https://github.com/LegitWifi)
