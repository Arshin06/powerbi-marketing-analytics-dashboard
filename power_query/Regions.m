let
    Source = Csv.Document(File.Contents(DataFolder & "/regions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"RegionKey", type text}, {"Region", type text}}, "en-US"),
    Trimmed = Table.TransformColumns(Typed, {{"RegionKey", Text.Trim, type text}, {"Region", Text.Trim, type text}}),
    Cleaned = Table.Distinct(Trimmed, {"RegionKey"})
in
    Cleaned
