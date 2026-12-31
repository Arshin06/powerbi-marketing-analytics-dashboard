let
    Source = Csv.Document(File.Contents(DataFolder & "/campaigns.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"CampaignKey", type text}, {"Campaign", type text}, {"Platform", type text}, {"Audience", type text}, {"Objective", type text}}, "en-US"),
    Trimmed = Table.TransformColumns(Typed, {{"CampaignKey", Text.Trim, type text}, {"Campaign", Text.Trim, type text}, {"Platform", Text.Trim, type text}, {"Audience", Text.Trim, type text}, {"Objective", Text.Trim, type text}}),
    Cleaned = Table.Distinct(Trimmed, {"CampaignKey"})
in
    Cleaned
