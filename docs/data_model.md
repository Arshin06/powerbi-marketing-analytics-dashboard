# Star schema and semantic model

The fact table **Campaign Daily** contains one row per date × campaign × region, storing additive activity and attributed finance amounts. Campaigns and Regions hold unique stable keys; Calendar contains dates and month attributes.

| Dimension (one side) | Fact (many side) | Filter direction |
|---|---|---|
| Campaigns[CampaignKey] | 'Campaign Daily'[CampaignKey] | Campaigns → Campaign Daily |
| Regions[RegionKey] | 'Campaign Daily'[RegionKey] | Regions → Campaign Daily |
| Calendar[Date] | 'Campaign Daily'[Date] | Calendar → Campaign Daily |

All three relationships are active, single-direction and one-to-many. The fact contains 8,688 rows; Campaigns 12, Regions 4, Calendar 181. Hidden keys and numeric raw columns avoid accidental drag-and-drop implicit aggregations. Month Name sorts by MonthNumber; YearMonth sorts by YearMonthNumber. Use explicit measures for every KPI. Model has 3 calculated columns (returning conversion count, contribution before ad cost and contribution after ad cost), and 18 measures.

CTR = total clicks / total impressions; CVR = attributed purchases / total clicks; media CAC = spend / modelled first purchases, CPA = spend / purchase events. ROAS = attributed revenue / spend, marketing ROI = (attributed revenue − direct COGS − spend) / spend. These are weighted ratios calculated on sums (never mean of individual daily ratios). Reported Reach is a sum of daily estimates and is **not** a deduplicated count of persons. Returning Conversions is a purchase-event count, not unique people. Ad cost excludes creative, staff and agency fees and marketing ROI excludes overhead.
