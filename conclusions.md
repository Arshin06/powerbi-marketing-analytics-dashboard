# Project conclusions — Marketing campaign & customer insights

## Analytical results

Across 181 days of the fictional marketing case, 8,688 validated daily fact rows yielded 13.82 million impressions, 9.995 million non-deduplicated reported reach, 263,284 clicks, 12,605 attributable purchases, and 6,467 new acquisitions. Weighted CTR was 1.90%; click-to-purchase conversion rate was 4.79%. INR spend was ₹67.82 lakh and attributed revenue was ₹3.38 crore (4.99x ROAS). After direct product COGS and media cost, the contribution was ₹89.80 lakh, equivalent to 132.4% contribution-based ROI. Media CAC was ₹1,048.75.

| Observation | Evidence | Interpretation |
|---|---|---|
| Search drives high purchase volume | Google Search: 5,868 purchases; ROI 221.8% | Consider a controlled incremental test |
| Low-cost acquisition | Microsoft Ads CAC ₹825; Google Search ₹829 | Similar acquisition efficiency within the simulated mix |
| Awareness versus conversion | YouTube 54.1% impressions, −25.7% ROI | High reach alone does not establish purchase value; investigate assisted conversion |
| Audience acquisition versus repeat | Prospecting 3,114 new customers; retargeting 3,073; existing-customer campaigns 2,489 returning conversions | Different groups require different KPIs |
| Campaign performance | Search Retarget 2,930 purchases; YouTube Acquire −54.4% ROI | Diagnose conversion and creative before changing allocation |
| Time and region | March 2,574 purchases; May ROI 140.6%; West 3,677 purchases | Separate volume from efficiency, and verify real seasonality |

## Recommendations

- Use controlled incrementality tests to compare search spend increases against prospecting experiments.
- Audit YouTube landing page and creative, while measuring assisted and incremental impact before reallocating awareness budget.
- Monitor prospecting acquisition cost separately from retention contribution, repeat purchase rate and reactivation.
- Audit attribution definition, frequency, audience exclusion and conversion identifiers before evaluating performance.
- Collect more time periods and test specific regions rather than assuming differences in the simulated results generalize.

## Limitations

The project uses entirely synthetic data. Reach estimates are not deduplicated across daily campaign-region rows. New acquisitions are modelled counts; there are no CRM identities or customer cohorts. Attributed revenue is not incremental revenue. Media CAC and contribution-based ROI omit fixed, creative, agency and overhead costs. Analysis is descriptive, not causal. The Power BI project and its 40 report/project JSON files are structurally validated; Desktop runtime testing is pending.

## Future improvements

Integrate permissioned customer and conversion records; document attribution windows and allocation; add holdout and geo-lift test data; expand to longitudinal retention and LTV; include budget/target variance, fully loaded cost and long-period seasonality; verify all Power BI interactions and export a PBIX using Desktop.
