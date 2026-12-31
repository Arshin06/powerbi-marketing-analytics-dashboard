"""Build editable Power BI PBIP/PBIR plus TMSL model with embedded CSV queries."""
import base64,gzip,json,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="https://developer.microsoft.com/json-schemas/fabric/"
REPORT=ROOT/"MarketingAnalytics.Report"
MODEL=ROOT/"MarketingAnalytics.SemanticModel"
CURRENCY='"₹"#,##0'
COUNT="#,##0"
PERCENT="0.0%"
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def schema(path):return {"$schema":BASE+path+"/schema.json"}
def compress(name):return base64.b64encode(gzip.compress((ROOT/"data"/name).read_bytes(),mtime=0)).decode()
formats={
    "Campaign Daily":[("RecordID","text","string"),("Date","date","dateTime"),("CampaignKey","text","string"),("RegionKey","text","string")]+[(n,"Int64.Type","int64") for n in ["Impressions","Reach","Clicks","Conversions","NewCustomers","Spend","AttributedRevenue","AttributedCOGS"]],
    "Campaigns":[(n,"text","string") for n in ["CampaignKey","Campaign","Platform","Audience","Objective"]],
    "Regions":[(n,"text","string") for n in ["RegionKey","Region"]]}
files={"Campaign Daily":"campaign_daily.csv","Campaigns":"campaigns.csv","Regions":"regions.csv"}
keys={"Campaign Daily":"RecordID","Campaigns":"CampaignKey","Regions":"RegionKey"}
def source_m(table,embedded=True):
    filename=files[table]
    source=f'Binary.Decompress(Binary.FromText("{compress(filename)}", BinaryEncoding.Base64), Compression.GZip)' if embedded else f'File.Contents(DataFolder & "/{filename}")'
    types=", ".join('{"'+n+'", '+(mt if "." in mt else "type "+mt)+'}' for n,mt,_ in formats[table])
    trim=", ".join('{"'+n+'", Text.Trim, type text}' for n,mt,_ in formats[table] if mt=="text")
    return ['let',f'    Source = Csv.Document({source}, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',f'    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US"),',f'    Trimmed = Table.TransformColumns(Typed, {{{trim}}}),',f'    Cleaned = Table.Distinct(Trimmed, {{"{keys[table]}"}})','in','    Cleaned']
calendar_m=['let','    Dates = List.Dates(#date(2025, 1, 1), 181, #duration(1, 0, 0, 0)),','    Source = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),','    Typed = Table.TransformColumnTypes(Source, {{"Date", type date}}),','    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),','    Month = Table.AddColumn(Year, "MonthNumber", each Date.Month([Date]), Int64.Type),','    MonthName = Table.AddColumn(Month, "Month Name", each Date.ToText([Date], "MMMM", "en-US"), type text),','    YearMonth = Table.AddColumn(MonthName, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),','    YearMonthNumber = Table.AddColumn(YearMonth, "YearMonthNumber", each [Year]*100 + [MonthNumber], Int64.Type)','in','    YearMonthNumber']
calcs={
    "ReturningConversionCount":("'Campaign Daily'[Conversions] - 'Campaign Daily'[NewCustomers]",COUNT),
    "ContributionBeforeAdCost":("'Campaign Daily'[AttributedRevenue] - 'Campaign Daily'[AttributedCOGS]",CURRENCY),
    "ContributionAfterAdCost":("'Campaign Daily'[ContributionBeforeAdCost] - 'Campaign Daily'[Spend]",CURRENCY)}
measures={}
def sum_measure(name,field,fmt,desc):measures[name]=(f"SUM('Campaign Daily'[{field}])",fmt,desc)
for n,f,d in [
    ("Total Impressions","Impressions","Number of times ads were served."),
    ("Reported Reach","Reach","Sum of daily campaign-region reach estimates; not deduplicated across rows."),
    ("Total Clicks","Clicks","Attributed clicks."),
    ("Total Conversions","Conversions","Attributed purchase events."),
    ("New Customers","NewCustomers","Attributed first purchases; one new acquisition per fictional customer."),
    ("Returning Conversions","ReturningConversionCount","Attributed purchase events minus new acquisitions; not unique returning people.")]:
    sum_measure(n,f,COUNT,d)
for n,f,d in [
    ("Marketing Spend","Spend","Paid media spend in INR."),
    ("Attributed Revenue","AttributedRevenue","Synthetic attributed purchase revenue; not incremental revenue."),
    ("Attributed COGS","AttributedCOGS","Direct product costs for attributed purchases."),
    ("Contribution Before Ads","ContributionBeforeAdCost","Attributed revenue minus direct COGS."),
    ("Contribution After Ads","ContributionAfterAdCost","Attributed revenue minus direct COGS and paid media spend.")]:
    sum_measure(n,f,CURRENCY,d)
for n,a,b,format_,d in [
    ("CTR","Total Clicks","Total Impressions",PERCENT,"Clicks divided by impressions."),
    ("Conversion Rate","Total Conversions","Total Clicks",PERCENT,"Attributed purchases divided by clicks."),
    ("CAC","Marketing Spend","New Customers",CURRENCY,"Media spend per new acquisition; not fully loaded CAC."),
    ("CPC","Marketing Spend","Total Clicks",CURRENCY,"Media spend per click."),
    ("CPA","Marketing Spend","Total Conversions",CURRENCY,"Media spend per attributed purchase."),
    ("ROAS","Attributed Revenue","Marketing Spend",'0.00"x"',"Revenue divided by paid media spend."),
    ("Marketing ROI","Contribution After Ads","Marketing Spend",PERCENT,"(Attributed revenue - direct COGS - media spend) / media spend; excludes overhead and does not establish incrementality.")]:
    measures[n]=(f"DIVIDE([{a}], [{b}])",format_,d)
def column(n,t,**kw):
    c={"name":n,"dataType":t,"sourceColumn":n,"summarizeBy":"none",**kw}
    if t=="dateTime":c["formatString"]="yyyy-MM-dd"
    return c
def table(name,cols,lines,**kw):return {"name":name,"columns":cols,"partitions":[{"name":name,"mode":"import","source":{"type":"m","expression":lines}}],**kw}
tables=[]
for name,fields in formats.items():
    cols=[]
    for n,_,t in fields:
        c=column(n,t)
        if n in ("RecordID","CampaignKey","RegionKey"):c["isHidden"]=True
        if n==keys[name]:c["isKey"]=True
        if n in ("Spend","AttributedRevenue","AttributedCOGS"):c["formatString"]=CURRENCY
        if name=="Campaign Daily" and t=="int64":c["isHidden"]=True
        cols.append(c)
    if name=="Campaign Daily":
        cols += [{"name":n,"dataType":"int64","type":"calculated","expression":e,"isHidden":True,"formatString":fmt,"summarizeBy":"sum"} for n,(e,fmt) in calcs.items()]
    t=table(name,cols,source_m(name))
    if name=="Campaign Daily":t["measures"]=[{"name":n,"expression":e,"formatString":fmt,"description":d} for n,(e,fmt,d) in measures.items()]
    tables.append(t)
    (ROOT/"power_query"/(name.replace(" ","_")+".m")).write_text("\n".join(source_m(name,False))+"\n")
tables.append(table("Calendar",[column("Date","dateTime",isKey=True),column("Year","int64",formatString="0"),column("MonthNumber","int64",isHidden=True),column("Month Name","string",sortByColumn="MonthNumber"),column("YearMonth","string",sortByColumn="YearMonthNumber"),column("YearMonthNumber","int64",isHidden=True)],calendar_m,dataCategory="Time"))
(ROOT/"power_query/Calendar.m").write_text("\n".join(calendar_m)+"\n")
rels=[]
for fc,dt,dc in [("CampaignKey","Campaigns","CampaignKey"),("RegionKey","Regions","RegionKey"),("Date","Calendar","Date")]:
    rels.append({"name":str(uuid.uuid5(uuid.NAMESPACE_URL,"marketing-analytics/"+fc)),"fromTable":"Campaign Daily","fromColumn":fc,"fromCardinality":"many","toTable":dt,"toColumn":dc,"toCardinality":"one","crossFilteringBehavior":"oneDirection","isActive":True})
write(MODEL/"model.bim",{"name":"MarketingAnalytics","compatibilityLevel":1550,"model":{"culture":"en-US","sourceQueryCulture":"en-US","defaultPowerBIDataSourceVersion":"powerBI_V3","dataAccessOptions":{"legacyRedirects":True,"returnErrorValuesAsNull":True},"tables":tables,"relationships":rels,"annotations":[{"name":"PBI_QueryOrder","value":json.dumps([t["name"] for t in tables])},{"name":"__PBI_TimeIntelligenceEnabled","value":"0"}]}})
write(MODEL/"definition.pbism",{**schema("item/semanticModel/definitionProperties/1.0.0"),"version":"4.2","settings":{"qnaEnabled":True}})
write(ROOT/"MarketingAnalytics.pbip",{**schema("pbip/pbipProperties/1.0.0"),"version":"1.0","artifacts":[{"report":{"path":REPORT.name}}],"settings":{"enableAutoRecovery":True}})
write(REPORT/"definition.pbir",{**schema("item/report/definitionProperties/2.0.0"),"version":"4.0","datasetReference":{"byPath":{"path":"../"+MODEL.name}}})
D=REPORT/"definition"
def rep_schema(section,ver):return schema("item/report/definition/"+section+"/"+ver)
write(D/"version.json",{**rep_schema("versionMetadata","1.0.0"),"version":"2.0.0"})
write(D/"report.json",{**rep_schema("report","3.0.0"),"themeCollection":{}})
write(D/"pages/pages.json",{**rep_schema("pagesMetadata","1.0.0"),"pageOrder":["overview","campaigns"],"activePageName":"overview"})
def literal(v):return {"expr":{"Literal":{"Value":v}}}
def txt(v):return literal("'"+v.replace("'","''")+"'")
def color(v):return {"solid":{"color":txt(v)}}
def prop(t):return [{"properties":t}]
def field(t,n,measure=False,active=False):
    return {"field":{("Measure" if measure else "Column"):{"Expression":{"SourceRef":{"Entity":t}},"Property":n}},"queryRef":t+"."+n,"nativeQueryRef":n,**({"active":True} if active else {})}
def metric(n):return field("Campaign Daily",n,True)
def cat(t,n):return field(t,n,active=True)
def style(title,visible=True):
    return {"title":prop({"show":literal(str(visible).lower()),"text":txt(title),"fontColor":color("#251A42"),"fontSize":literal("12D")}),"background":prop({"show":literal(str(visible).lower()),"color":color("#FFFFFF"),"transparency":literal("0D")}),"border":prop({"show":literal(str(visible).lower()),"color":color("#E3DEEF")})}
visual_counts={}
def visual(page,name,vt,rect,title,roles=None,objs=None,sort=None):
    x,y,w,h=rect; vd=D/"pages"/page/"visuals";idx=visual_counts.get(page,0);visual_counts[page]=idx+1
    v={"visualType":vt,"visualContainerObjects":style(title,vt!="textbox"),"drillFilterOtherVisuals":True}
    if roles:
        v["query"]={"queryState":{r:{"projections":p} for r,p in roles.items()}}
        if sort:v["query"]["sortDefinition"]={"sort":[{"field":sort[0]["field"],"direction":sort[1]}]}
    if objs:v["objects"]=objs
    write(vd/name/"visual.json",{**rep_schema("visualContainer","2.7.0"),"name":name,"position":{"x":x,"y":y,"z":idx,"width":w,"height":h,"tabOrder":idx},"visual":v})
def header(p,title,sub):
    lines=[{"textRuns":[{"value":a,"textStyle":{"fontFamily":"Segoe UI","fontSize":f"{s}pt","color":c}}]} for a,s,c in [(title,23,"#251A42"),(sub,10,"#675B80")]]
    visual(p,"header","textbox",(20,8,1240,57),"",objs={"general":prop({"paragraphs":lines})})
def slicer(p,t,n,rect,title=None):
    visual(p,"filter_"+n.lower().replace(" ","_"),"slicer",rect,title or n,{"Values":[cat(t,n)]},{"data":prop({"mode":txt("Dropdown")})})
def card(p,n,rect):
    visual(p,n.lower().replace(" ","_"),"card",rect,n,{"Values":[metric(n)]},{"labels":prop({"color":color("#251A42"),"fontSize":literal("22D")}),"categoryLabels":prop({"show":literal("false")})})
def chart(p,name,vt,rect,title,t,n,metrics,sort=None,tips=None):
    roles={"Category":[cat(t,n)],"Y":[metric(x) for x in metrics]}
    if tips:roles["Tooltips"]=[metric(x) for x in tips]
    visual(p,name,vt,rect,title,roles,{"dataPoint":prop({"fill":color("#7151B5")})} if len(metrics)==1 else None,sort)
for p,title in [("overview","Marketing Overview"),("campaigns","Campaign & Customer Insights")]:
    write(D/"pages"/p/"page.json",{**rep_schema("page","2.0.0"),"name":p,"displayName":title,"displayOption":"FitToPage","width":1280,"height":900,"objects":{"background":prop({"color":color("#F6F3FA"),"transparency":literal("0D")})}})
p="overview"
header(p,"Marketing campaign performance","Paid media efficiency • INR • Jan–Jun 2025 • Reported reach is non-deduplicated")
for i,(t,n,title) in enumerate([("Calendar","YearMonth","Month"),("Campaigns","Platform","Platform"),("Campaigns","Audience","Audience"),("Regions","Region","Region")]):
    slicer(p,t,n,(20+312*i,72,304,65),title)
for i,n in enumerate(["Marketing Spend","Total Impressions","Reported Reach","Total Clicks","CTR","Total Conversions","Conversion Rate","New Customers","CAC","Marketing ROI"]):
    card(p,n,(20+(i%5)*250,147+(i//5)*86,240,78))
chart(p,"monthly_spend_revenue","lineChart",(20,320,760,260),"Monthly spend vs attributed revenue","Calendar","YearMonth",["Marketing Spend","Attributed Revenue"],(cat("Calendar","YearMonth"),"Ascending"),["Marketing ROI","ROAS"])
chart(p,"platform_roi","barChart",(790,320,470,260),"Marketing ROI by platform","Campaigns","Platform",["Marketing ROI"],(metric("Marketing ROI"),"Descending"),["Marketing Spend","Contribution After Ads"])
chart(p,"platform_conversions","columnChart",(20,590,610,290),"Conversions by platform","Campaigns","Platform",["Total Conversions"],(metric("Total Conversions"),"Descending"),["Conversion Rate","New Customers"])
chart(p,"platform_cac","barChart",(640,590,620,290),"Media CAC by platform","Campaigns","Platform",["CAC"],(metric("CAC"),"Ascending"),["New Customers","Marketing Spend"])
p="campaigns"
header(p,"Campaign & customer insights","Compare targeting groups, acquisition efficiency and attributed contribution")
for i,(t,n,title) in enumerate([("Calendar","YearMonth","Month"),("Campaigns","Platform","Platform"),("Campaigns","Audience","Audience"),("Campaigns","Campaign","Campaign"),("Regions","Region","Region")]):
    slicer(p,t,n,(20+250*i,72,240,65),title)
for i,n in enumerate(["Attributed Revenue","ROAS","Contribution After Ads","Returning Conversions"]):
    card(p,n,(20+i*312,147,304,90))
visual(p,"campaign_table","tableEx",(20,249,790,631),"Campaign comparison",{"Values":[field("Campaigns","Campaign"),*[metric(x) for x in ["Marketing Spend","Total Conversions","CTR","Conversion Rate","CAC","Marketing ROI"]]]},sort=(metric("Total Conversions"),"Descending"))
chart(p,"audience_conversion_mix","barChart",(820,249,440,307),"New vs returning conversions by audience","Campaigns","Audience",["New Customers","Returning Conversions"],(metric("Total Conversions"),"Descending"),["Total Conversions","Marketing Spend"])
chart(p,"audience_cac","barChart",(820,566,440,314),"Media CAC by audience","Campaigns","Audience",["CAC"],(metric("CAC"),"Ascending"),["Marketing ROI","New Customers"])
dax=["# DAX definitions","","## Calculated columns (Campaign Daily)",""]
for n,(e,_) in calcs.items():dax+=["```dax",n+" = "+e,"```",""]
dax+=["## Measures (Campaign Daily)",""]
for n,(e,fmt,desc) in measures.items():dax += [desc,"","```dax",n+" = "+e,"```",""]
(ROOT/"dax/measures.md").write_text("\n".join(dax),encoding="utf-8")
print(f"Generated {len(tables)} tables, {len(measures)} measures, {len(rels)} relationships, {len(list(D.glob('pages/*/visuals/*/visual.json')))} visuals.")
