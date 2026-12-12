# Executive summary: operational risk view of customer complaints

**Scope:** 172,529 public CFPB complaints about credit cards (87,718) and bank accounts (84,811) at 665 US firms, received 1 Dec 2011 to 10 Apr 2017. Each complaint is treated as a customer-raised issue and tracked with six key risk indicators (KRIs).

| KRI | Value | What it measures |
|---|---|---|
| Complaints | 172,529 | Volume of customer-raised issues |
| SLA breach rate | 1.83% | Firm did not respond on time |
| Dispute rate | 20.6% | Customer disputed the firm's response (resolution quality) |
| Remediation rate | 31.4% | Closed with monetary or non-monetary relief |
| Late routing rate | 5.7% | Took more than 7 days to reach the firm |
| Vulnerable-customer share | 14.4% | Tagged older American or servicemember |

## Key findings

1. **Volume is rising and concentrated.** Complaints grew 62% from 2013 to 2016 and peaked at 4,611 in September 2016. Three risk themes (Account Lifecycle, Payments & Transactions, Billing & Fees) make up 77% of complaints, and 4 of 38 issues make up half.
2. **An emerging risk event was visible in the data.** One firm accounts for 57.2% of all SLA breaches. From September 2016 its complaints tripled (266 to 790 a month) and its late-response rate went from 4-8% to 25-78%, while every other firm stayed at 0.4-0.8%. A KRI threshold alert on monthly SLA breach rate by firm would have flagged this in its first month.
3. **Remediation reduces repeat risk.** Complaints closed with explanation only are disputed 25.0% of the time; those closed with monetary relief are disputed 10.4% of the time. Billing & Fees has the highest monetary relief rate (35.3%).
4. **Conduct themes are disputed most.** Sales & Marketing Conduct (24.9%) and Credit Reporting (24.5%) have the highest dispute rates; at issue level, Rewards (27.2%) and Credit line increase/decrease (26.3%) lead among issues with 500+ complaints.
5. **Paper channels are a control gap.** Complaints by post (10.5%) and fax (12.6%) are routed late 2.7 to 3.2 times as often as web complaints (3.9%).

## Recommendations

1. **Set firm-level KRI thresholds** on monthly SLA breach rate (for example amber above 2%, red above 5%) with automatic alerts, so an event like finding 2 is escalated in weeks, not months.
2. **Run a root-cause review of the top four issues**, which drive half of all complaints, starting with account management and deposits/withdrawals.
3. **Review explanation-only closures for Billing & Fees and Rewards** cases: these have high dispute rates and may need remediation rather than explanation.
4. **Digitise or fast-track paper channels** (post, fax) to bring late routing closer to the web channel's 3.9%.

## Data quality notes

- The dispute flag is blank for 7,841 complaints, and its coverage collapses from January 2017 (74.7%, then 17.8% and 11.3%). The dispute rate is excluded from the denominator where blank and is not reported for months below 90% coverage.
- 1,563 complaints were sent to the firm before the received date (a date-entry error): flagged, not dropped.
- The CFPB database is not a statistical sample, and firms with more customers naturally receive more complaints, so firm comparisons show volumes and rates, not overall firm quality.

*This summary was drafted with a Gen-AI assistant from `data/processed/metrics.json`; every figure was checked against the SQL output (see `docs/VALIDATION.md`).*
