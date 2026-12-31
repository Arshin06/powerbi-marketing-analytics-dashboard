# Power BI Desktop acceptance checklist — runtime tests pending

1. Open MarketingAnalytics.pbip with both project folders beside it. Enable project/enhanced report format if required. Confirm both pages and all source/model definitions load.
2. Refresh. In model/data view verify clean Campaign Daily rows = 8,688, Campaigns = 12, Regions = 4, Calendar = 181, and three active dimension-to-fact relationships.
3. Clear all slicers. Verify reference KPI values: spend ₹6,782,253; 13,821,447 impressions; 9,995,488 reported reach; 263,284 clicks; 12,605 conversions; 6,467 first purchases; 6,138 returning conversions; ₹1,048.75 CAC; 1.9049% CTR; 4.7876% CVR; ₹33,847,673 attributed revenue; 4.9906x ROAS; ₹8,980,343 contribution after ads; 132.4094% ROI. Card display precision may be lower.
4. Filter Platform = YouTube Ads. Verify 7,474,300 impressions, 1,351 conversions, 711 new customers, spend ₹1,834,282 and negative contribution after ads −₹472,133 (ROI −25.74%). Clear filter.
5. Filter Platform = Meta Ads, Region = West and Month = 2025-06. Compare table with reports/filter_example.csv: 152 attributed conversions; 85 new customers; total spend ₹79,597. Calculate ROI from summed contributions/spend and CAC from 79,597 / 85. Clear filters.
6. Verify March monthly attributed revenue ₹6,883,621 and conversions 2,574. Hover on charts to test tooltips. Test month sorting, all dropdown slicers and table sorting.
7. On second page, verify Search Retarget leads with 2,930 conversions; check new/returning stacked or grouped bar series match the audience table. Check report title, labels and display units for legibility; static previews do not guarantee identical rendering.
8. Save as Power BI report (.pbix) from Desktop only after successful tests, retaining the complete PBIP source in Git. Desktop validation is not claimed by the supplied project.
