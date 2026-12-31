"""Validate data and compute weighted KPIs using pandas and independent SQLite sums."""
from pathlib import Path
import json, sqlite3
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
raw=pd.read_csv(ROOT/"data/campaign_daily.csv")
C=pd.read_csv(ROOT/"data/campaigns.csv")
R=pd.read_csv(ROOT/"data/regions.csv")
f=raw.copy()
for n in ["RecordID","CampaignKey","RegionKey"]:f[n]=f[n].str.strip()
f=f.drop_duplicates("RecordID").copy()
checks={}
def check(name,x):
    checks[name]=bool(x)
    assert x,name
check("raw_minus_duplicates",len(raw)-len(f)==19)
check("unique_keys",f.RecordID.is_unique and C.CampaignKey.is_unique and R.RegionKey.is_unique)
check("no_missing_values",not f.isna().any().any() and not C.isna().any().any() and not R.isna().any().any())
check("relationships_resolve",set(f.CampaignKey)<=set(C.CampaignKey) and set(f.RegionKey)<=set(R.RegionKey))
check("daily_campaign_region_grain",not f.duplicated(["Date","CampaignKey","RegionKey"]).any())
check("full_date_coverage",len(f)==181*12*4 and set(f.Date)==set(pd.date_range("2025-01-01","2025-06-30").strftime("%Y-%m-%d")))
check("consistent_funnel",((f.Impressions>=f.Reach)&(f.Impressions>=f.Clicks)&(f.Clicks>=f.Conversions)&(f.Conversions>=f.NewCustomers)&(f.NewCustomers>=0)&(f.Reach>0)&(f.Spend>0)).all())
check("attributed_cost_sanity",((f.AttributedRevenue>=f.AttributedCOGS)&(f.AttributedCOGS>=0)&((f.Conversions>0)|(f.AttributedRevenue==0))).all())
f["Month"]=f.Date.str[:7]
f=f.merge(C,on="CampaignKey",validate="many_to_one").merge(R,on="RegionKey",validate="many_to_one")
sums=["Impressions","Reach","Clicks","Conversions","NewCustomers","Spend","AttributedRevenue","AttributedCOGS"]
conn=sqlite3.connect(":memory:")
f.to_sql("campaign",conn,index=False)
def ratios(a):
    a=a.copy()
    for n,d1,d2 in [("CTR","Clicks","Impressions"),("ConversionRate","Conversions","Clicks"),("CAC","Spend","NewCustomers"),("ROAS","AttributedRevenue","Spend"),("CPC","Spend","Clicks"),("CPA","Spend","Conversions")]:
        a[n]=a[d1]/a[d2].replace(0,np.nan)
    a["ReturningConversions"]=a.Conversions-a.NewCustomers
    a["ContributionBeforeAds"]=a.AttributedRevenue-a.AttributedCOGS
    a["ContributionAfterAds"]=a.ContributionBeforeAds-a.Spend
    a["MarketingROI"]=a.ContributionAfterAds/a.Spend.replace(0,np.nan)
    return a
def summary(name,groups,subset=None):
    df=f if subset is None else f.query(subset)
    a=df.groupby(groups,as_index=False)[sums].sum() if groups else pd.DataFrame([df[sums].sum()])
    a=ratios(a)
    where="" if subset is None else " WHERE "+subset.replace("==","=").replace(" and "," AND ")
    select=", ".join(groups+[f"SUM({n}) AS {n}" for n in sums])
    group=" GROUP BY "+", ".join(groups) if groups else ""
    sql=pd.read_sql_query("SELECT "+select+" FROM campaign"+where+group,conn)
    if groups:sql=sql.sort_values(groups).reset_index(drop=True);a=a.sort_values(groups).reset_index(drop=True)
    check(name+"_sqlite_reconciliation",a[sums].equals(sql[sums]))
    s=ratios(sql)
    check(name+"_weighted_metrics",np.allclose(a[["CTR","ConversionRate","CAC","ROAS","MarketingROI"]],s[["CTR","ConversionRate","CAC","ROAS","MarketingROI"]],equal_nan=True))
    a.to_csv(ROOT/"reports"/(name+".csv"),index=False,float_format="%.8f")
for name,groups in [("kpis",[]),("platform",["Platform"]),("campaign",["Campaign","Platform","Audience"]),("audience",["Audience"]),("region",["Region"]),("month",["Month"]),("platform_month",["Platform","Month"])]:summary(name,groups)
summary("filter_example",["Campaign"],"Platform == 'Meta Ads' and Region == 'West' and Month == '2025-06'")
(ROOT/"reports/data_validation.json").write_text(json.dumps(checks,indent=2)+"\n")
print(pd.read_csv(ROOT/"reports/kpis.csv").to_string(index=False))
print(f"{len(checks)} checks passed.")
