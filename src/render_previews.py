"""Produce static dashboard previews from the reconciled aggregate CSV files."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter,MaxNLocator
ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,"axes.spines.bottom":False,"xtick.color":"#675B80","ytick.color":"#675B80","axes.axisbelow":True})
NAVY="#251A42"; PURPLE="#7151B5"; AQUA="#1C8A84"; MUTED="#675B80"; BORDER="#E3DEEF"; RED="#BE5264"; W,H=1280,900
def csv(n):return pd.read_csv(ROOT/"reports"/(n+".csv"))
def box(x,y,w,h):
    fig.add_artist(FancyBboxPatch((x/W,1-(y+h)/H),w/W,h/H,boxstyle="round,pad=0,rounding_size=0.008",transform=fig.transFigure,facecolor="white",edgecolor=BORDER,linewidth=.9,zorder=-1))
def text(x,y,s,size=12,color=NAVY,weight="normal",ha="left"):
    fig.text(x/W,1-y/H,s,fontsize=size,color=color,fontweight=weight,ha=ha,va="top")
def base(title,subtitle,filters):
    global fig
    fig=plt.figure(figsize=(16,11.25),facecolor="#F6F3FA")
    text(20,12,title,24,NAVY,"bold");text(20,47,subtitle,10,MUTED);text(1260,18,"STATIC DESIGN PREVIEW",10,PURPLE,"bold","right")
    sw=1240/len(filters)-8
    for i,(n,v) in enumerate(filters):
        x=20+i*(sw+8);box(x,72,sw,65);text(x+12,83,n,10,MUTED,"bold");text(x+12,105,v,13);text(x+sw-15,105,"▾",12,MUTED,ha="right")
    text(1260,888,"Synthetic campaign data  •  Jan–Jun 2025  •  Not a Power BI screenshot",9,MUTED,ha="right")
def card(x,y,w,h,label,value,accent=False):
    box(x,y,w,h);text(x+12,y+10,label,11,MUTED,"bold");text(x+12,y+31,value,22,AQUA if accent else NAVY,"bold")
def panel(x,y,w,h,title,unit="",left=60,bottom=38,top=57,right=25):
    box(x,y,w,h);text(x+14,y+12,title,12,NAVY,"bold")
    if unit:text(x+14,y+33,unit,9,MUTED)
    a=fig.add_axes([(x+left)/W,1-(y+h-bottom)/H,(w-left-right)/W,(h-top-bottom)/H],facecolor="white")
    a.tick_params(length=0);return a
def bars(x,y,w,h,title,unit,df,label,value,scale=1,fmt=lambda v:f"{v:,.0f}",ascending=False,left=132):
    a=panel(x,y,w,h,title,unit,left=left,right=48,bottom=32)
    d=df.sort_values(value,ascending=not ascending)
    vals=d[value]/scale
    a.barh(d[label],vals,color=[PURPLE if v>=0 else RED for v in vals],height=.57)
    low=min(0,min(vals)*1.5);high=max(0,max(vals)*1.23)
    a.set_xlim(low,high);a.xaxis.set_major_locator(MaxNLocator(4));a.grid(axis="x",color=BORDER)
    if value=="MarketingROI":
        a.set_xlim(-50, max(high,270));a.set_xticks([-50,0,100,200]);a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.0f}%"))
    elif value=="CAC":a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:,.0f}"))
    a.axvline(0,color="#C8BEDA",linewidth=1)
    span=high-low
    for i,v in enumerate(vals):a.text(max(v,0)+.018*span,i,fmt(v),ha="left",va="center",color=NAVY if v>=0 else RED,fontsize=10)
def finish(n):fig.savefig(ROOT/"reports"/(n+".png"),dpi=145,facecolor=fig.get_facecolor());plt.close(fig)
base("Marketing campaign performance","Paid media efficiency  •  ₹ INR  •  Jan–Jun 2025  •  Reported reach is non-deduplicated",[("Month","All"),("Platform","All"),("Audience","All"),("Region","All")])
k=csv("kpis").iloc[0]
for i,(n,v) in enumerate([
    ("Marketing spend",f"₹{k.Spend/1e5:.2f}L"),("Impressions",f"{k.Impressions/1e6:.2f}M"),("Reported reach",f"{k.Reach/1e6:.2f}M"),("Clicks",f"{k.Clicks:,.0f}"),("CTR",f"{k.CTR:.2%}"),
    ("Conversions",f"{k.Conversions:,.0f}"),("Conversion rate",f"{k.ConversionRate:.2%}"),("New customers",f"{k.NewCustomers:,.0f}"),("Media CAC",f"₹{k.CAC:,.0f}"),("Marketing ROI",f"{k.MarketingROI:.1%}")]):
    card(20+i%5*250,147+i//5*86,240,78,n,v,i==9)
m=csv("month")
a=panel(20,320,760,260,"Monthly spend vs attributed revenue","₹ lakh",left=53,bottom=33)
for n,c,label in [("AttributedRevenue",PURPLE,"Attributed revenue"),("Spend",AQUA,"Media spend")]:
    a.plot(range(len(m)),m[n]/1e5,linewidth=2.7,marker="o",markersize=5,color=c,label=label)
a.set_xticks(range(len(m)),["Jan","Feb","Mar","Apr","May","Jun"]);a.set_ylim(0,79);a.grid(axis="y",color=BORDER);a.legend(loc="upper left",ncol=2,frameon=False)
p=csv("platform")
bars(790,320,470,260,"Marketing ROI by platform","Contribution after ads / spend",p,"Platform","MarketingROI",.01,lambda v:f"{v:.0f}%",left=120)
a=panel(20,590,610,290,"Conversions by platform","Attributed purchase events",left=60,bottom=38)
d=p.sort_values("Conversions",ascending=False);a.bar(d.Platform,d.Conversions,color=[PURPLE,"#917BC9","#AA99D3","#C3B5E1"],width=.62)
a.set_ylim(0,6800);a.grid(axis="y",color=BORDER);a.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:,.0f}"))
for i,v in enumerate(d.Conversions):a.text(i,v+100,f"{v:,}",ha="center",color=NAVY)
bars(640,590,620,290,"Media CAC by platform","₹ per new acquisition • lower is better",p,"Platform","CAC",fmt=lambda v:f"₹{v:,.0f}",ascending=True,left=125)
finish("marketing_overview_preview")
base("Campaign & customer insights","Campaign performance and audience acquisition efficiency  •  Jan–Jun 2025",[("Month","All"),("Platform","All"),("Audience","All"),("Campaign","All"),("Region","All")])
for i,(n,v) in enumerate([("Attributed revenue",f"₹{k.AttributedRevenue/1e7:.2f}Cr"),("ROAS",f"{k.ROAS:.2f}x"),("Contribution after ads",f"₹{k.ContributionAfterAds/1e5:.2f}L"),("Returning conversions",f"{k.ReturningConversions:,.0f}")]):card(20+i*312,147,304,90,n,v,i==2)
box(20,249,790,631);text(34,267,"Campaign comparison",13,NAVY,"bold");text(34,288,"All 12 campaigns • spend in ₹ lakh • CAC in ₹ • ROI after direct COGS and media cost",9,MUTED)
d=csv("campaign").sort_values("Conversions",ascending=False)
a=fig.add_axes([34/W,1-856/H,762/W,537/H]);a.axis("off")
rows=[[r.Campaign,f"{r.Spend/1e5:.2f}",f"{r.Conversions:,}",f"{r.CTR:.2%}",f"{r.ConversionRate:.2%}",f"{r.CAC:,.0f}",f"{r.MarketingROI:.1%}"] for r in d.itertuples()]
tbl=a.table(cellText=rows,colLabels=["Campaign","Spend L","Conv.","CTR","CVR","CAC ₹","ROI"],colWidths=[.25,.13,.12,.12,.12,.13,.13],cellLoc="left",bbox=[0,0,1,1])
tbl.auto_set_font_size(False);tbl.set_fontsize(10)
for (i,j),cell in tbl.get_celld().items():
    cell.set_edgecolor("white");cell.set_linewidth(.8);cell.set_facecolor(NAVY if i==0 else ("#F4F0FA" if i%2==0 else "white"))
    cell.set_text_props(color="white" if i==0 else (RED if j==6 and rows[i-1][6].startswith("-") else NAVY),weight="bold" if i==0 else "normal",ha="left" if j==0 else "right")
a=panel(820,249,440,307,"New vs returning conversions","Audience groups • purchase events",left=131,bottom=36,top=69,right=20)
d=csv("audience").sort_values("Conversions");a.barh(d.Audience,d.NewCustomers,color=PURPLE,height=.58,label="New");a.barh(d.Audience,d.ReturningConversions,left=d.NewCustomers,color=AQUA,height=.58,label="Returning")
a.set_xlim(0,7000);a.grid(axis="x",color=BORDER);a.legend(loc="upper right",bbox_to_anchor=(1,1.15),ncol=2,frameon=False,fontsize=9)
a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:,.0f}"))
bars(820,566,440,314,"Media CAC by audience","₹ per new acquisition • existing-customer campaigns prioritize repeat orders",d,"Audience","CAC",fmt=lambda v:f"₹{v:,.0f}",ascending=True,left=137)
finish("campaign_customer_preview")
