# Marketing Campaign & Customer Insights Dashboard

**Project 06 | Business Analytics Portfolio | Power BI**

A two-page marketing intelligence report for a fictional Indian direct-to-consumer retailer. It compares paid-media acquisition and attributed purchase performance across four advertising platforms, 12 campaigns, three audience groups and four regions. It demonstrates Power Query, star-schema modelling, reusable DAX measures, weighted KPIs, interactive report definitions and business-oriented marketing recommendations.

> **Format and testing status:** This repository contains editable Power BI Project (PBIP), enhanced report (PBIR), and TMSL semantic-model definitions, **not a compiled PBIX**. Data calculations, field references, embedded CSVs and 40/40 project/report JSON schemas passed validation. Windows Power BI Desktop was unavailable, so runtime loading, refresh, DAX execution, interaction and Save As PBIX still require Desktop verification. Both images are static design previews rendered from actual project aggregates, not Power BI screenshots.

## Business problem

An acquisition manager needs to decide whether high-volume campaigns also generate efficient customer acquisitions and meaningful contribution after advertising costs. Optimizing impressions or clicks alone can hide weak conversion and profitability. The report distinguishes awareness, acquisition and attributed purchase efficiency and separates prospecting from retention-focused targeting.

## Project objectives

- Track impressions, non-deduplicated reported reach, clicks, CTR, purchases, conversion rate, media spend, new customers, CAC, ROAS and contribution-based marketing ROI.
- Compare Google Search, Meta Ads, YouTube Ads and Microsoft Ads on consistent KPI definitions.
- Analyze monthly performance, campaigns, audience segments and regions.
- Identify opportunities to improve media allocation and campaign creative through controlled experiments.
- Provide report source files, reproducible data validation, formulas and an explanation suitable for business stakeholders.

## Dataset and source

The source is an **original synthetic paid-media dataset**, generated using a fixed seed (2606). A consistently attributable public dataset covering reach, first purchases, direct cost and spend at campaign-day-region grain was not supplied; the synthetic case gives coherent values for all requested metrics. These data do **not** represent actual platform reporting, customer identities, or a real business. Platform names identify channel categories, not actual observed results.

| Component | Records | Grain |
|---|---:|---|
| Raw campaign_daily.csv | 8,707 | Daily campaign-region record with intentional duplicates |
| Clean Campaign Daily | 8,688 | Campaign × date × region |
| campaigns.csv | 12 | Campaign identifier |
| regions.csv | 4 | Region |
| Calendar | 181 | Each date, 1 Jan–30 Jun 2025 |

Four platforms × three targeting approaches × 181 days × four regions = 8,688 clean fact rows. Each purchase event is classified as a new-customer first purchase or returning purchase event in the simulation. No person-level data is included. Reported reach is a daily campaign-region estimate; summing rows can double-count an individual across time or campaigns. See [data dictionary](data/README.md) and [generator](src/generate_data.py).

## Tools and technologies

Power BI Desktop project format (PBIP/PBIR/TMSL), Power Query M, DAX, Python, pandas, NumPy, SQL (SQLite for independent reconciliation), Matplotlib and JSON Schema.

## Methodology

1. Generate the synthetic campaign data with controlled response assumptions: search billing by click; social/video billing by impression; distinct platform and audience response rates; demand seasonality.
2. Ingest all CSVs through embedded gzip/base64 Power Query queries. Promote headers, set typed columns, trim text keys and deduplicate by stable RecordID (19 removed).
3. Build the Calendar date table and active single-direction relationships from three dimensions to the daily marketing fact.
4. Calculate new/returning conversions and contribution after ad cost, then create measures using sums and weighted ratios rather than averaging row-level ratios.
5. Compare platform, campaign, month, audience and region; design two filtered dashboard pages and render actual-data static previews.
6. Reconcile the aggregated metrics independently in pandas and SQLite and validate project definitions.

## Data model

The model separates daily performance from stable campaign and region attributes. Campaigns contains Platform, Audience and Objective, while Calendar organizes dates into months. Relationships are one-to-many, dimension → fact.

```mermaid
flowchart LR
    Calendar["Calendar: Date (1)"] -->|"Date (*)"| Fact["Campaign Daily: Campaign × Date × Region"]
    Campaigns["Campaigns: CampaignKey (1)"] -->|"CampaignKey (*)"| Fact
    Regions["Regions: RegionKey (1)"] -->|"RegionKey (*)"| Fact
```

See [data model documentation](docs/data_model.md), [Power Query instructions](power_query/README.md) and [18 DAX measures + 3 calculated columns](dax/measures.md).

## Analysis performed and KPI results

### January–June 2025, all filters cleared

| KPI | Value | Definition |
|---|---:|---|
| Marketing spend | ₹67,82,253 | Sum of paid-media cost |
| Impressions | 13,821,447 | Ad deliveries |
| Reported reach (not deduplicated) | 9,995,488 | Sum of daily campaign-region reach estimates |
| Clicks | 263,284 | Total clicks |
| CTR | 1.90% | Clicks ÷ impressions |
| Attributed conversions | 12,605 | Purchase events |
| Conversion rate | 4.79% | Purchases ÷ clicks |
| New customers | 6,467 | Attributed first purchase events |
| Returning conversions | 6,138 | Purchases minus new acquisitions |
| Media CAC | ₹1,048.75 | Media spend ÷ new customers |
| Attributed revenue | ₹3,38,47,673 | Attributed sales (not incremental) |
| Attributed COGS | ₹1,80,85,077 | Direct product cost |
| Contribution after ads | ₹89,80,343 | Revenue − COGS − media spend |
| ROAS | 4.99x | Revenue ÷ media spend |
| Marketing ROI | 132.41% | Contribution after ad cost ÷ media spend |

Reference: [validated aggregate KPI output](reports/kpis.csv). Ratios are calculated over sums in the active filter context. DAX DIVIDE returns blank when a denominator is zero. Media CAC omits other acquisition expenses; ROI excludes fixed and other operating costs. ROAS is not profit and neither metric proves incremental return.

## Dashboard page 1 — Marketing overview

![Marketing overview static design preview](reports/marketing_overview_preview.png)

Ten KPI cards, dropdown slicers for Month, Platform, Audience and Region, a monthly revenue/spend trend, platform ROI, attributed conversions and acquisition-cost comparisons.

## Dashboard page 2 — Campaign & customer insights

![Campaign and customer insights static design preview](reports/campaign_customer_preview.png)

Attributed revenue, ROAS, after-ad contribution and returning purchase KPI cards; sortable campaign comparison table; new vs returning purchase mix and CAC by audience. Five dropdown slicers include Campaign. The native report definitions specify extra tooltip measures on charts; test interactions and rendering in Desktop.

## Key findings

| Platform | Spend (₹ lakh) | Conversions | CTR | Conversion rate | Media CAC | ROI |
|---|---:|---:|---:|---:|---:|---:|
| Google Search | 24.80 | 5,868 | 5.60% | 6.86% | ₹829 | 221.8% |
| Meta Ads | 15.16 | 3,092 | 1.85% | 4.24% | ₹941 | 123.3% |
| Microsoft Ads | 9.52 | 2,294 | 4.51% | 5.76% | ₹825 | 218.7% |
| YouTube Ads | 18.34 | 1,351 | 0.87% | 2.08% | ₹2,580 | −25.7% |

- **Scale does not guarantee efficiency.** YouTube generated 7.47 million impressions (54.1% of total), yet delivered only 1,351 attributed purchases and negative contribution-based ROI. Google Search generated 46.6% of purchase conversions and the largest contribution after ads (₹55.00 lakh).
- **Search channels are efficient in the simulation.** Microsoft Ads has the lowest overall CAC (₹825) and 218.7% ROI; Google Search is close at ₹829 and 221.8% ROI. Their effectiveness is shaped by the synthetic response assumptions.
- **Retargeting converts at scale.** Retargeting delivers 6,300 purchases, 3,073 new acquisitions and 207.7% ROI. Prospecting contributes 3,114 new acquisitions, slightly more than retargeting, and 46.7% ROI. Existing-customer campaigns primarily deliver repeat purchases; their ₹4,330 media CAC is not an appropriate sole performance target.
- **Search Retarget is the top purchase-volume campaign:** 2,930 conversions, 9.01% click-to-purchase conversion rate and ₹728 CAC. YouTube Acquire has −54.4% ROI and ₹2,529 CAC, indicating a review opportunity in this case.
- **March led absolute volume:** 2,574 purchases and ₹68.84 lakh attributed revenue. May had the lowest monthly media CAC (₹995) and highest marketing ROI (140.6%). A full-year or multi-year comparison is required to conclude sustained seasonality.
- **Geographical differences:** West delivered the most purchases (3,677); East had lowest CAC (₹1,014) and highest marketing ROI (137.5%). These differences are synthetic and may reflect volume and random variation rather than genuine regional characteristics.

Underlying tables: [platform](reports/platform.csv), [campaign](reports/campaign.csv), [audience](reports/audience.csv), [region](reports/region.csv), [month](reports/month.csv).

## Technical skills demonstrated

- Star-schema semantic modelling, primary/foreign key validation and filter propagation
- Power Query data type enforcement, text cleanup, duplicate removal and a continuous Calendar
- Calculated columns and DAX measures using SUM and DIVIDE, weighted ratios, additive/non-additive KPI interpretation
- Multi-page report design, dropdown slicers, sortable table and supporting tooltip bindings
- Data-quality checks, independent SQL reconciliation, schema and visual-reference validation
- Interpretation of campaign contribution, CAC, ROAS and attributed ROI with methodological limitations

## Business recommendations

1. Test small budget increments in search channels, using incremental lift and marginal CAC / contribution rather than assuming current averages remain constant.
2. Investigate YouTube Acquire creative, audience, landing-page experience and attribution windows. Because awareness can influence later search purchases, test lift or holdout before cutting spend based on last-touch-like metrics alone.
3. Review prospecting and retargeting as different stages. Track incremental new-customer acquisition for prospecting; measure repeat contribution, retention and reactivation for existing-customer campaigns.
4. Test retargeting frequency caps and audience exclusions to avoid excessive repetition and credit overlap.
5. Validate the apparent regional and monthly differences with real multi-period data and controlled experiments.

See [project conclusions](conclusions.md) for results, insights, limitations and future improvements.

## Limitations and future scope

Synthetic data means no empirical claims about platforms or users can be made. Reach is not unique across aggregated rows. Conversions and new-customer counts are simulated attributed purchase events, not independently deduplicated CRM records. There is no randomized holdout, cross-channel path, attribution-window log, organic revenue, fixed overhead, tax, agency fee, profit/loss statement, identity-level retention, or lifetime value. Six months are insufficient for long-term seasonality. Extend the project with consented first-party records, unified conversion IDs, holdout or geo-experiment results, cohorts, budget targets, creative-level attribution and fully loaded acquisition economics.

## How to open and use

1. Download or clone the complete repository, keeping `MarketingAnalytics.pbip` and the two folders beside it.
2. Install a recent [Power BI Desktop](https://powerbi.microsoft.com/desktop/) on Windows. Enable PBIP and the enhanced report format preview features in Options if your installed version requires them, and restart.
3. Open `MarketingAnalytics.pbip` and select Home → Refresh. The model contains embedded copies of the three CSVs; no absolute file path or credentials are required.
4. Confirm both pages, data totals, model relationships and slicers against the [Desktop verification checklist](docs/desktop_verification.md). Native visuals and formatting may differ from the static previews. Mark Calendar as a date table if requested.
5. Only after successful testing, choose File → Save As → Power BI report (.pbix), if available. A renamed PBIP is not a PBIX.

For reproducibility without Power BI Desktop:

```bash
python -m pip install -r requirements.txt
python src/generate_data.py
python src/validate_data.py
python src/build_project.py
python src/render_previews.py
python src/validate_project.py --schemas
```

The last command requires fetching Microsoft's public JSON schemas. Omit `--schemas` for offline checks; this will not verify schema compliance. [Data verification](reports/data_validation.json), [project verification](reports/project_validation.json), and [dataset metadata](reports/dataset_metadata.json) are already included. Desktop runtime validation is pending.

## Repository structure

```text
MarketingAnalytics.pbip             # Power BI project entry
MarketingAnalytics.Report/          # Enhanced PBIR visual and page definitions
MarketingAnalytics.SemanticModel/   # TMSL semantic model and embedded M
data/                               # Synthetic source CSVs and data dictionary
power_query/                        # M queries for external-file reconstruction
dax/                                # Calculations and DAX verification query
docs/                               # Model, design and Desktop verification
reports/                            # Aggregated CSVs, previews, validation metadata
src/                                # Reproducible generation and validation
conclusions.md                      # Findings, recommendations, limits and scope
requirements.txt                    # Python dependencies
```

References: [Power BI Desktop projects](https://learn.microsoft.com/power-bi/developer/projects/projects-overview), [Power BI report project format](https://learn.microsoft.com/power-bi/developer/projects/projects-report), [semantic model project format](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset), [TMSL reference](https://learn.microsoft.com/analysis-services/tmsl/tabular-model-scripting-language-tmsl-reference).
