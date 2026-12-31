let
    Source = Csv.Document(File.Contents(DataFolder & "/campaign_daily.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"RecordID", type text}, {"Date", type date}, {"CampaignKey", type text}, {"RegionKey", type text}, {"Impressions", Int64.Type}, {"Reach", Int64.Type}, {"Clicks", Int64.Type}, {"Conversions", Int64.Type}, {"NewCustomers", Int64.Type}, {"Spend", Int64.Type}, {"AttributedRevenue", Int64.Type}, {"AttributedCOGS", Int64.Type}}, "en-US"),
    Trimmed = Table.TransformColumns(Typed, {{"RecordID", Text.Trim, type text}, {"CampaignKey", Text.Trim, type text}, {"RegionKey", Text.Trim, type text}}),
    Cleaned = Table.Distinct(Trimmed, {"RecordID"})
in
    Cleaned
