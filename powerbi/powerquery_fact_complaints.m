// Power Query (M) for the fact table. In Power BI: Get data > Blank query > Advanced Editor,
// paste this, and change FolderPath to where you cloned the repo.
let
    FolderPath = "C:\Users\YOU\operational-risk-issues-dashboard\powerbi\data\",
    Source = Csv.Document(
        File.Contents(FolderPath & "fact_complaints.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(
        Promoted,
        {
            {"complaint_id", Int64.Type}, {"date", type date}, {"product_key", Int64.Type},
            {"issue_key", Int64.Type}, {"company_key", Int64.Type}, {"state", type text},
            {"channel", type text}, {"response", type text}, {"days_to_company", Int64.Type},
            {"is_untimely", Int64.Type}, {"is_disputed", Int64.Type}, {"is_relief", Int64.Type},
            {"is_monetary_relief", Int64.Type}, {"is_vulnerable", Int64.Type},
            {"has_narrative", Int64.Type}, {"is_late_routing", Int64.Type}, {"is_open", Int64.Type}
        },
        "en-US"
    )
in
    Typed
