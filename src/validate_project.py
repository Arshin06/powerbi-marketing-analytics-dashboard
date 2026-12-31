"""Validate static project structure; optionally validate official PBIR JSON schemas."""
import argparse, base64, gzip, json, re
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--schemas",action="store_true")
parser.add_argument("--schema-cache",type=Path)
args=parser.parse_args()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
model=read(ROOT/"MarketingAnalytics.SemanticModel/model.bim")["model"]
tables={t["name"]:t for t in model["tables"]}
columns={n:{c["name"] for c in t["columns"]} for n,t in tables.items()}
measures={n:{m["name"] for m in t.get("measures",[])} for n,t in tables.items()}
assert len(tables)==4 and len(model["relationships"])==3
for r in model["relationships"]:
    assert r["fromColumn"] in columns[r["fromTable"]] and r["toColumn"] in columns[r["toTable"]]
    assert r["fromCardinality"]=="many" and r["toCardinality"]=="one" and r["crossFilteringBehavior"]=="oneDirection"
for t,filename in [("Campaign Daily","campaign_daily.csv"),("Campaigns","campaigns.csv"),("Regions","regions.csv")]:
    code="\n".join(tables[t]["partitions"][0]["source"]["expression"])
    b64=re.search(r'Binary.FromText\("([^"]+)"',code).group(1)
    assert gzip.decompress(base64.b64decode(b64))==(ROOT/"data"/filename).read_bytes()
report=ROOT/"MarketingAnalytics.Report"
assert (ROOT/read(ROOT/"MarketingAnalytics.pbip")["artifacts"][0]["report"]["path"]).is_dir()
assert (report/read(report/"definition.pbir")["datasetReference"]["byPath"]["path"]).resolve().is_dir()
d=report/"definition"
pages=read(d/"pages/pages.json")["pageOrder"]
visuals=list(d.glob("pages/*/visuals/*/visual.json"))
for p in pages:
    page=read(d/"pages"/p/"page.json")
    names=set()
    for vf in (d/"pages"/p/"visuals").glob("*/visual.json"):
        v=read(vf); assert v["name"] not in names; names.add(v["name"])
        pos=v["position"]
        assert pos["x"]>=0 and pos["y"]>=0 and pos["x"]+pos["width"]<=page["width"] and pos["y"]+pos["height"]<=page["height"],vf
        for role in v["visual"].get("query",{}).get("queryState",{}).values():
            for proj in role["projections"]:
                kind,ref=next(iter(proj["field"].items()))
                entity=ref["Expression"]["SourceRef"]["Entity"]
                assert ref["Property"] in (measures if kind=="Measure" else columns)[entity],vf
files=[ROOT/"MarketingAnalytics.pbip",ROOT/"MarketingAnalytics.SemanticModel/definition.pbism",report/"definition.pbir",*d.rglob("*.json")]
result={"tables":len(tables),"relationships":len(model["relationships"]),"measures":sum(map(len,measures.values())),"pages":len(pages),"visuals":len(visuals),"project_paths":"PASS","visual_field_refs_and_bounds":"PASS","embedded_csv_exact_match":"PASS","schema_validation":"NOT RUN","Power_BI_Desktop_runtime_test":"NOT RUN (Desktop unavailable)"}
if args.schemas:
    from referencing import Registry, Resource
    from jsonschema.validators import validator_for
    cache={}
    if args.schema_cache:
        for f in args.schema_cache.glob("*.json"):
            s=read(f)
            if "$id" in s: cache[s["$id"]]=s
    def retrieve(uri):
        if uri not in cache:
            if not uri.startswith("https://developer.microsoft.com/json-schemas/"): raise ValueError(uri)
            with urlopen(uri,timeout=20) as resp: cache[uri]=json.load(resp)
        return Resource.from_contents(cache[uri])
    reg=Registry(retrieve=retrieve)
    errors=[]; validated=0
    for f in files:
        doc=read(f); uri=doc["$schema"]
        try:
            resource=retrieve(uri); cls=validator_for(resource.contents)
            validator=cls(resource.contents,registry=reg)
            found=list(validator.iter_errors(doc))
            if found: errors += [f"{f.relative_to(ROOT)}: {e.json_path}: {e.message[:350]}" for e in found]
            else: validated+=1
        except Exception as ex: errors.append(f"{f.relative_to(ROOT)}: {type(ex).__name__}: {str(ex)[:200]}")
    result["schema_validation"]=f"{validated}/{len(files)} files pass"
    result["schema_errors"]=errors
    if errors: print("\n".join(errors[:30]))
print(json.dumps(result,indent=2))
(ROOT/"reports/project_validation.json").write_text(json.dumps(result,indent=2)+"\n")
if args.schemas and errors: raise SystemExit(1)
