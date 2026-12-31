let
    Dates = List.Dates(#date(2025, 1, 1), 181, #duration(1, 0, 0, 0)),
    Source = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Source, {{"Date", type date}}),
    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    Month = Table.AddColumn(Year, "MonthNumber", each Date.Month([Date]), Int64.Type),
    MonthName = Table.AddColumn(Month, "Month Name", each Date.ToText([Date], "MMMM", "en-US"), type text),
    YearMonth = Table.AddColumn(MonthName, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    YearMonthNumber = Table.AddColumn(YearMonth, "YearMonthNumber", each [Year]*100 + [MonthNumber], Int64.Type)
in
    YearMonthNumber
