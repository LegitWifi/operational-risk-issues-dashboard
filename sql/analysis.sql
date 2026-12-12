-- Operational risk analysis of CFPB consumer complaints (credit cards and bank accounts).
-- Each query starts with "-- name: <query_name>" so src/build.py can run it by name.
-- Rates use flags created in src/prep.py; dispute rate excludes complaints with a blank dispute flag.

-- name: kpis
SELECT COUNT(*)                                                    AS complaints,
       MIN(date_received)                                          AS first_date,
       MAX(date_received)                                          AS last_date,
       COUNT(DISTINCT company)                                     AS firms,
       ROUND(100.0 * AVG(is_untimely), 2)                          AS sla_breach_pct,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1)     AS dispute_pct,
       ROUND(100.0 * AVG(is_relief), 1)                            AS relief_pct,
       ROUND(100.0 * AVG(is_monetary_relief), 1)                   AS monetary_relief_pct,
       ROUND(100.0 * AVG(is_late_routing), 1)                      AS late_routing_pct,
       ROUND(100.0 * AVG(is_vulnerable), 1)                        AS vulnerable_pct
FROM complaints;

-- name: monthly_trend
-- Dispute rate is shown only for months where at least 90% of complaints carry a dispute flag
-- (coverage collapses from January 2017, see data_quality_checks.csv)
WITH m AS (
    SELECT year_month, COUNT(*) AS complaints,
           ROUND(100.0 * COUNT(is_disputed) / COUNT(*), 1)         AS dispute_flag_coverage_pct,
           ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS raw_dispute_pct,
           ROUND(100.0 * AVG(is_untimely), 2)                      AS sla_breach_pct
    FROM complaints WHERE in_trend_window = 1
    GROUP BY year_month)
SELECT year_month, complaints, dispute_flag_coverage_pct,
       CASE WHEN dispute_flag_coverage_pct >= 90 THEN raw_dispute_pct END              AS dispute_pct,
       sla_breach_pct,
       ROUND(100.0 * (complaints - LAG(complaints) OVER (ORDER BY year_month))
             / LAG(complaints) OVER (ORDER BY year_month), 1)                        AS mom_change_pct,
       ROUND(AVG(complaints) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)
                                                                                     AS rolling_3m_avg
FROM m ORDER BY year_month;

-- name: sla_breach_concentration
-- Which firms account for the late (untimely) responses
WITH f AS (SELECT company, COUNT(*) AS complaints, SUM(is_untimely) AS untimely
           FROM complaints GROUP BY company)
SELECT company, complaints, untimely,
       ROUND(100.0 * untimely / complaints, 2)                                           AS sla_breach_pct,
       ROUND(100.0 * untimely / SUM(untimely) OVER (), 1)                                AS share_of_all_breaches_pct,
       ROUND(100.0 * SUM(untimely) OVER (ORDER BY untimely DESC ROWS UNBOUNDED PRECEDING)
             / SUM(untimely) OVER (), 1)                                                 AS cumulative_pct
FROM f WHERE untimely > 0 ORDER BY untimely DESC LIMIT 10;

-- name: emerging_risk_firm
-- Monthly volume and late-response rate for the firm with the most SLA breaches vs all other firms
WITH top_firm AS (SELECT company FROM complaints GROUP BY company ORDER BY SUM(is_untimely) DESC LIMIT 1)
SELECT year_month,
       SUM(CASE WHEN company IN (SELECT company FROM top_firm) THEN 1 ELSE 0 END)            AS top_firm_complaints,
       ROUND(100.0 * SUM(CASE WHEN company IN (SELECT company FROM top_firm) THEN is_untimely END)
             / SUM(CASE WHEN company IN (SELECT company FROM top_firm) THEN 1 END), 1)       AS top_firm_sla_breach_pct,
       ROUND(100.0 * SUM(CASE WHEN company NOT IN (SELECT company FROM top_firm) THEN is_untimely END)
             / SUM(CASE WHEN company NOT IN (SELECT company FROM top_firm) THEN 1 END), 2)   AS other_firms_sla_breach_pct
FROM complaints WHERE in_trend_window = 1
GROUP BY year_month ORDER BY year_month;

-- name: yearly_trend
SELECT strftime('%Y', date_received) AS year, product, COUNT(*) AS complaints
FROM complaints
WHERE strftime('%Y', date_received) BETWEEN '2013' AND '2016'
GROUP BY year, product ORDER BY year, product;

-- name: theme_summary
SELECT risk_theme, COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS share_pct,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1)     AS dispute_pct,
       ROUND(100.0 * AVG(is_untimely), 2)                          AS sla_breach_pct,
       ROUND(100.0 * AVG(is_monetary_relief), 1)                   AS monetary_relief_pct,
       ROUND(100.0 * AVG(is_vulnerable), 1)                        AS vulnerable_pct
FROM complaints GROUP BY risk_theme ORDER BY complaints DESC;

-- name: issue_pareto
WITH i AS (SELECT issue, risk_theme, COUNT(*) AS complaints,
                  ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct
           FROM complaints GROUP BY issue, risk_theme)
SELECT issue, risk_theme, complaints, dispute_pct,
       ROUND(100.0 * complaints / SUM(complaints) OVER (), 1)                              AS share_pct,
       ROUND(100.0 * SUM(complaints) OVER (ORDER BY complaints DESC ROWS UNBOUNDED PRECEDING)
             / SUM(complaints) OVER (), 1)                                                 AS cumulative_pct,
       RANK() OVER (ORDER BY complaints DESC)                                              AS rank
FROM i ORDER BY rank;

-- name: dispute_drivers
-- Issues with at least 500 complaints, ranked by how often customers dispute the firm's response
SELECT issue, risk_theme, COUNT(*) AS complaints,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct,
       ROUND(100.0 * AVG(is_monetary_relief), 1)               AS monetary_relief_pct
FROM complaints GROUP BY issue, risk_theme HAVING COUNT(*) >= 500
ORDER BY dispute_pct DESC;

-- name: product_theme_heatmap
SELECT product, risk_theme, COUNT(*) AS complaints,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct
FROM complaints GROUP BY product, risk_theme ORDER BY product, complaints DESC;

-- name: response_outcomes
SELECT company_response_to_consumer AS response, COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct
FROM complaints GROUP BY response ORDER BY complaints DESC;

-- name: channel_summary
SELECT submitted_via AS channel, COUNT(*) AS complaints,
       ROUND(100.0 * AVG(is_late_routing), 1) AS late_routing_pct,
       ROUND(AVG(days_to_company), 1)         AS avg_days_to_company
FROM complaints GROUP BY channel ORDER BY complaints DESC;

-- name: vulnerable_customers
SELECT CASE WHEN is_vulnerable = 1 THEN 'Older American or Servicemember' ELSE 'Other customers' END AS segment,
       COUNT(*) AS complaints,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct,
       ROUND(100.0 * AVG(is_monetary_relief), 1)               AS monetary_relief_pct,
       ROUND(100.0 * AVG(CASE WHEN risk_theme = 'Collections & Hardship' THEN 1 ELSE 0 END), 1) AS collections_share_pct
FROM complaints GROUP BY segment;

-- name: firm_benchmark
-- Ten firms with the most complaints; peer view for benchmarking, not a ranking of firm quality
SELECT company_group AS firm, COUNT(*) AS complaints,
       ROUND(100.0 * AVG(is_untimely), 2)                      AS sla_breach_pct,
       ROUND(100.0 * SUM(is_disputed) / COUNT(is_disputed), 1) AS dispute_pct,
       ROUND(100.0 * AVG(is_monetary_relief), 1)               AS monetary_relief_pct
FROM complaints GROUP BY firm ORDER BY complaints DESC;
