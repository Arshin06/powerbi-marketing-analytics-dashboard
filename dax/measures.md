# DAX definitions

## Calculated columns (Campaign Daily)

```dax
ReturningConversionCount = 'Campaign Daily'[Conversions] - 'Campaign Daily'[NewCustomers]
```

```dax
ContributionBeforeAdCost = 'Campaign Daily'[AttributedRevenue] - 'Campaign Daily'[AttributedCOGS]
```

```dax
ContributionAfterAdCost = 'Campaign Daily'[ContributionBeforeAdCost] - 'Campaign Daily'[Spend]
```

## Measures (Campaign Daily)

Number of times ads were served.

```dax
Total Impressions = SUM('Campaign Daily'[Impressions])
```

Sum of daily campaign-region reach estimates; not deduplicated across rows.

```dax
Reported Reach = SUM('Campaign Daily'[Reach])
```

Attributed clicks.

```dax
Total Clicks = SUM('Campaign Daily'[Clicks])
```

Attributed purchase events.

```dax
Total Conversions = SUM('Campaign Daily'[Conversions])
```

Attributed first purchases; one new acquisition per fictional customer.

```dax
New Customers = SUM('Campaign Daily'[NewCustomers])
```

Attributed purchase events minus new acquisitions; not unique returning people.

```dax
Returning Conversions = SUM('Campaign Daily'[ReturningConversionCount])
```

Paid media spend in INR.

```dax
Marketing Spend = SUM('Campaign Daily'[Spend])
```

Synthetic attributed purchase revenue; not incremental revenue.

```dax
Attributed Revenue = SUM('Campaign Daily'[AttributedRevenue])
```

Direct product costs for attributed purchases.

```dax
Attributed COGS = SUM('Campaign Daily'[AttributedCOGS])
```

Attributed revenue minus direct COGS.

```dax
Contribution Before Ads = SUM('Campaign Daily'[ContributionBeforeAdCost])
```

Attributed revenue minus direct COGS and paid media spend.

```dax
Contribution After Ads = SUM('Campaign Daily'[ContributionAfterAdCost])
```

Clicks divided by impressions.

```dax
CTR = DIVIDE([Total Clicks], [Total Impressions])
```

Attributed purchases divided by clicks.

```dax
Conversion Rate = DIVIDE([Total Conversions], [Total Clicks])
```

Media spend per new acquisition; not fully loaded CAC.

```dax
CAC = DIVIDE([Marketing Spend], [New Customers])
```

Media spend per click.

```dax
CPC = DIVIDE([Marketing Spend], [Total Clicks])
```

Media spend per attributed purchase.

```dax
CPA = DIVIDE([Marketing Spend], [Total Conversions])
```

Revenue divided by paid media spend.

```dax
ROAS = DIVIDE([Attributed Revenue], [Marketing Spend])
```

(Attributed revenue - direct COGS - media spend) / media spend; excludes overhead and does not establish incrementality.

```dax
Marketing ROI = DIVIDE([Contribution After Ads], [Marketing Spend])
```
