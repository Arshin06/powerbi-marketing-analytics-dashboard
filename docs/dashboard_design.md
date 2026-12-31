# Dashboard design and bindings

Canvas: 1280 × 900. Purple #7151B5 for measures, dark plum #251A42 headings, pale lavender #F6F3FA background. Static design previews use teal as a comparison accent and red for negative return. Native formatting depends on Power BI version, locale and visual defaults.

| Page | Visuals and fields |
|---|---|
| Marketing Overview | Month (Calendar[YearMonth]), Platform, Audience, Region slicers; ten KPI cards: Marketing Spend, Total Impressions, Reported Reach, Total Clicks, CTR, Total Conversions, Conversion Rate, New Customers, CAC, Marketing ROI |
| Marketing Overview | Monthly spend vs attributed revenue line chart, platform ROI horizontal bar, platform conversions column, platform CAC bar |
| Campaign & Customer Insights | Month, Platform, Audience, Campaign, Region slicers; four cards: Attributed Revenue, ROAS, Contribution After Ads, Returning Conversions |
| Campaign & Customer Insights | Campaign comparison table sorted by conversions; new vs returning conversions by audience; media CAC by audience |

Supporting tooltip measure bindings include ROI, ROAS, spend, contribution, conversions and new customers where useful. All filters start unselected (H1 2025 inclusive). Slicers are page-local; use equivalent selections across the two pages when comparing. If desired, sync slicers in Desktop and test them. Drill-through is not included; a campaign filter and a table offer exploration without a third page. Desktop runtime checks remain pending.
