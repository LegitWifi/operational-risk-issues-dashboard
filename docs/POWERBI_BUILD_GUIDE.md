# Power BI build guide (about 60 to 90 minutes)

Everything the report needs is already prepared: clean star-schema tables in `powerbi/data/`, every measure in `powerbi/dax/measures.dax`, a theme in `powerbi/risk_theme.json`, and the expected numbers in `docs/VALIDATION.md`. These steps assemble the four report pages in Power BI Desktop (free, Windows).

## Step 1. Load the data

1. Open Power BI Desktop, then **Home > Get data > Text/CSV**.
2. Load all five files from `powerbi/data/`: `fact_complaints`, `dim_date`, `dim_issue`, `dim_product`, `dim_company`. Click **Load** for each one, not Transform.
3. Also load `data/processed/data_quality_checks.csv` (for page 4) and `data/processed/emerging_risk_firm.csv` (optional, for page 2).
4. Check the types in **Table view**: `fact_complaints[date]` and `dim_date[date]` must be **Date**; all `is_*` columns **Whole number**. The script in `powerbi/powerquery_fact_complaints.m` sets these types if you prefer to load the fact table through Power Query.

## Step 2. Build the model (star schema)

In **Model view**, create these relationships (all **many-to-one, single direction**, from the fact table to the dimension):

| From (many) | To (one) |
|---|---|
| fact_complaints[date] | dim_date[date] |
| fact_complaints[issue_key] | dim_issue[issue_key] |
| fact_complaints[product_key] | dim_product[product_key] |
| fact_complaints[company_key] | dim_company[company_key] |

Then select `dim_date`, choose **Table tools > Mark as date table**, and pick the `date` column. Sort `dim_date[month]` by `month_num` (Column tools > Sort by column).

## Step 3. Add the measures

1. **Home > Enter data**, name the table `_Measures`, click **Load**.
2. For each measure in `powerbi/dax/measures.dax`: select `_Measures`, **New measure**, paste one measure, press Enter.
3. Format: all `%` measures as **Percentage, 1 decimal** (SLA Breach % with 2 decimals); `Complaints` as whole number with thousands separator.
4. Delete the default column in `_Measures` so it shows as a measure table.

Tip: you can paste the measure file into Copilot or ChatGPT and ask it to explain any measure line by line. Check every answer against `docs/VALIDATION.md`.

## Step 4. Apply the theme

**View > Themes > Browse for themes** and pick `powerbi/risk_theme.json`.

## Step 5. Build the pages

Add a **slicer for dim_product[product]** and a **slicer for dim_date[year]** on every page (View > Sync slicers to keep them in step).

### Page 1: Executive Overview

| Visual | Fields | Notes |
|---|---|---|
| 6 Card visuals in a row | Complaints, SLA Breach %, Dispute %, Remediation %, Late Routing %, Vulnerable Customer % | Title each card with the KRI name |
| Line chart | X: dim_date[year_month]; Y: Complaints and Complaints Rolling 3M Avg | Filter: dim_date[in_trend_window] = 1 (complete months only) |
| Bar chart (horizontal) | Y: dim_issue[risk_theme]; X: Complaints | Sort descending; add Dispute % to tooltips |
| Smart narrative (Insert > Smart narrative) | Uses the page's visuals | Power BI's built-in AI text summary; edit it so every sentence is correct |
| Text box | Three takeaways from `docs/EXECUTIVE_SUMMARY.md` | Keep it to three lines |

Page title: use a card with the `KPI Headline` measure.

### Page 2: Trends and Emerging Risk

| Visual | Fields | Notes |
|---|---|---|
| Line and clustered column chart | X: dim_date[year_month]; columns: Complaints; line: Complaints MoM % | Trend-window filter as above |
| Line chart | X: dim_date[year_month]; Y: SLA Breach % Top Firm, SLA Breach % Other Firms | This shows the September 2016 spike in one firm while others stay flat |
| Line chart | X: dim_date[year_month]; Y: Dispute %, Dispute Flag Coverage % | Dispute % disappears from January 2017 because coverage drops below 90%: explain this in a text box |
| Table | dim_company[company] (or peer_label), SLA Breaches, Share of SLA Breaches, SLA Breach % | Top N filter: 10 by SLA Breaches |

### Page 3: Root Cause Analysis

| Visual | Fields | Notes |
|---|---|---|
| Line and clustered column chart (Pareto) | X: dim_issue[issue]; columns: Complaints; line: Pareto Cumulative % | Sort by Complaints, descending; add a constant line at 80% on the secondary axis |
| Matrix (heat map) | Rows: dim_issue[risk_theme]; Columns: dim_product[product]; Values: Dispute % | Conditional formatting > Background colour, white to red |
| Scatter chart (priority matrix) | Values: dim_issue[issue]; X: Complaints; Y: Dispute % | Analytics pane: add average lines on both axes; top-right quadrant = high volume and high dispute = priority |
| Clustered bar chart | Y: fact_complaints[response]; X: Dispute % | Shows that complaints closed with relief are disputed far less often |

### Page 4: Controls and Data Quality

| Visual | Fields | Notes |
|---|---|---|
| Bar chart | Y: fact_complaints[channel]; X: Late Routing % | Post and fax complaints are routed late 2.7 to 3.2 times as often as web (email is higher but only 110 complaints) |
| Table | data_quality_checks[check], [value], [treatment] | The data-quality log behind every number |
| Table (peer benchmark) | dim_company[peer_label], Complaints, SLA Breach %, Dispute %, Monetary Relief % | Uses anonymised labels (Firm A = most complaints); swap to dim_company[company] if you want names |
| Clustered column chart | dim_issue[risk_theme] by Vulnerable Customer % | Conduct-risk view of older and servicemember customers |

## Step 6. Check, then publish

1. Clear all slicers and compare the six cards with `docs/VALIDATION.md` (for example Complaints 172,529; SLA Breach % 1.83%; Dispute % 20.6%; Remediation % 31.4%).
2. Save as `powerbi/Operational_Risk_Dashboard.pbix`.
3. Export each page (**File > Export > Export to PDF**, or screenshots) into `images/powerbi/`, then commit and push:

```bash
git add powerbi/Operational_Risk_Dashboard.pbix images/powerbi
git commit -m "Add Power BI report and page screenshots"
git push
```

4. Optional: **Publish > My workspace** and turn on "Publish to web" to get a public link for your CV (only if your Power BI account allows it).
