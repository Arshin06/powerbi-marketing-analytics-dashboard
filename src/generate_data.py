"""Generate a reproducible synthetic digital-marketing dataset, not actual company data."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(2606)
# Platform base CTR, click-to-order CVR, CPC (search) or CPM (display/video), average order value, and contribution margin.
platforms = [
    ("Search","Google Search",.051,.058,28,2850,.48,870),
    ("Meta","Meta Ads",.017,.036,375,2460,.45,2250),
    ("YouTube","YouTube Ads",.008,.018,240,2330,.43,4250),
    ("Microsoft","Microsoft Ads",.041,.049,23,2780,.48,510),
]
# Objective, targeting type, CTR lift, CVR lift, new-customer share, reach factor.
audiences = [
    ("Acquire","Prospecting",.92,.80,.88,.82),
    ("Retarget","Retargeting",1.35,1.55,.49,.59),
    ("Repeat","Existing customers",1.12,1.24,.11,.68),
]
regions = [("N","North",1.15),("S","South",1.05),("W","West",1.23),("E","East",.76)]
campaigns, records = [], []
dates = pd.date_range("2025-01-01","2025-06-30",freq="D")
for k,(short,platform,ctr,cvr,bid,aov,margin,volume) in enumerate(platforms):
    for a,(suffix,audience,ct,cv,new_share,reach_factor) in enumerate(audiences):
        key=f"C{k*3+a+1:02d}"
        campaigns.append(dict(CampaignKey=key,Campaign=f"{short} {suffix}",Platform=platform,Audience=audience,Objective=["New customer acquisition","Conversion","Repeat purchase"][a]))
        for date in dates:
            season=(1+.25*(date.month==3)+.18*(date.month==6))*(1+.09*(date.dayofweek in (5,6)))
            for rk,region,geo_vol in regions:
                imp=max(30,round(volume*geo_vol*season*[1,.63,.41][a]*rng.lognormal(0,.24)))
                reach=int(np.clip(round(imp*reach_factor*rng.uniform(.9,1.1)),1,imp))
                clicks=int(rng.binomial(imp,min(.95,ctr*ct*rng.uniform(.86,1.14))))
                conversions=int(rng.binomial(clicks,min(.9,cvr*cv*rng.uniform(.85,1.15))))
                new=int(rng.binomial(conversions,new_share))
                billable = clicks if short in ('Search','Microsoft') else imp/1000
                spend=max(1,round(billable*bid*[1,1.12,.9][a]*rng.uniform(.83,1.19)))
                # Every conversion represents one attributed purchase event. A new customer can be
                # credited only once in this fictional attribution process; the remainder are repeat purchases.
                rev=int(round(sum(rng.lognormal(np.log(aov)-.5*.28**2,.28,conversions))))
                cogs=int(round(rev*(1-margin)*rng.uniform(.93,1.08)))
                records.append(dict(RecordID=f"M{len(records)+1:06d}",Date=date.strftime("%Y-%m-%d"),CampaignKey=key,RegionKey=rk,Impressions=imp,Reach=reach,Clicks=clicks,Conversions=conversions,NewCustomers=new,Spend=spend,AttributedRevenue=rev,AttributedCOGS=cogs))
fact=pd.DataFrame(records)
raw=fact.copy()
dirty_rows=rng.choice(raw.index,size=27,replace=False)
raw.loc[dirty_rows,"CampaignKey"]=" "+raw.loc[dirty_rows,"CampaignKey"]+" "
raw=pd.concat([raw,raw.sample(19,random_state=42)],ignore_index=True).sample(frac=1,random_state=6).reset_index(drop=True)
raw.to_csv(ROOT/"data/campaign_daily.csv",index=False)
pd.DataFrame(campaigns).to_csv(ROOT/"data/campaigns.csv",index=False)
pd.DataFrame([{"RegionKey":r,"Region":n} for r,n,_ in regions]).to_csv(ROOT/"data/regions.csv",index=False)
result={"seed":2606,"raw_rows":len(raw),"clean_rows":len(fact),"duplicates":19,"dirty_key_rows_original":27,"campaigns":len(campaigns),"platforms":len(platforms),"regions":len(regions),"date_range":[str(dates.min().date()),str(dates.max().date())],"days":len(dates)}
(ROOT/"reports/dataset_metadata.json").write_text(json.dumps(result,indent=2)+"\n")
print(result)
