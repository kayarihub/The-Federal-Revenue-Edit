"""Read-only API clients. Never overwrite fixtures or log SAM credentials."""
import argparse, csv, json, os, urllib.request, urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
USA="https://api.usaspending.gov/api/v2/search/spending_by_award/"
SAM="https://api.sam.gov/opportunities/v2/search"
NAICS=["541511","541512","541519"]
FIELDS=["Award ID","Recipient Name","Award Amount","Awarding Agency","Start Date","End Date"]
def request(url, body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json","User-Agent":"Federal-RevOps-Portfolio/1.0"})
    with urllib.request.urlopen(req,timeout=45) as res:
        return json.load(res)

def save(path, rows, metadata):
    if not rows:
        raise ValueError("No records returned; existing data kept.")
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    with temp.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    temp.replace(path)
    path.with_suffix(".json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")

def fetch_usa(start,end,limit,path):
    payload={"filters":{"award_type_codes":["A","B","C","D"],"time_period":[{"start_date":start,"end_date":end}],"naics_codes":{"require":NAICS}},
             "fields":FIELDS,"page":1,"limit":limit,"sort":"Award Amount","order":"desc","subawards":False}
    response=request(USA,payload)
    rows={}
    for a in response["results"]:
        key=a.get("generated_internal_id") or a.get("internal_id")
        if key is None or a.get("Award Amount") is None: continue
        rows[str(key)]=dict(award_id=key,agency=a.get("Awarding Agency") or "Unknown",
            recipient=a.get("Recipient Name") or "Unknown",amount=float(a["Award Amount"]),
            start_date=a.get("Start Date"),end_date=a.get("End Date"),naics="Selected NAICS (pool)",
            source="USAspending.gov")
    save(path,list(rows.values()),dict(endpoint=USA,request=payload,retrieved_utc=datetime.now(timezone.utc).isoformat(),
         record_count=len(rows),scope="Top returned prime contract awards by cumulative award amount; not period obligations or representative sample."))

def fetch_agencies(start,end,limit,path):
    endpoint="https://api.usaspending.gov/api/v2/search/spending_by_category/awarding_agency/"
    payload={"filters":{"award_type_codes":["A","B","C","D"],"time_period":[{"start_date":start,"end_date":end}],"naics_codes":{"require":NAICS}},
             "limit":limit,"page":1,"spending_level":"transactions"}
    response=request(endpoint,payload)
    rows=[dict(agency=a["name"],obligations=float(a["amount"]),source="USAspending.gov") for a in response["results"] if a.get("amount") is not None]
    save(path,rows,dict(endpoint=endpoint,request=payload,retrieved_utc=datetime.now(timezone.utc).isoformat(),
         record_count=len(rows),has_next=response.get("page_metadata",{}).get("hasNext"),
         scope="Transaction-level net obligations grouped by awarding agency for selected dates and NAICS; not outlays."))

def fetch_sam(start,end,limit,path):
    key=os.environ.get("SAM_API_KEY")
    if not key: raise ValueError("Set SAM_API_KEY locally; no key is bundled.")
    params={"postedFrom":date.fromisoformat(start).strftime("%m/%d/%Y"),
            "postedTo":date.fromisoformat(end).strftime("%m/%d/%Y"),"limit":limit,"offset":0,"ptype":"o","api_key":key}
    try: response=request(SAM+"?"+urllib.parse.urlencode(params))
    except Exception as e: raise RuntimeError(f"SAM request failed ({type(e).__name__}); check key and quota.") from None
    rows={}
    for a in response.get("opportunitiesData",[]):
        nid=a.get("noticeId")
        if not nid: continue
        agency=(a.get("fullParentPathName") or a.get("department") or "Unknown").split(".")[0]
        rows[nid]=dict(notice_id=nid,title=a.get("title") or "Untitled",agency=agency,naics=a.get("naicsCode") or "",
             notice_type=a.get("type") or "",posted_date=(a.get("postedDate") or "")[:10],
             due_date=(a.get("responseDeadLine") or "")[:10],url=f"https://sam.gov/opp/{nid}/view",
             stage="Discovered",estimated_value="",expected_award_date="",capability="",past_performance="",customer_fit="",
             competitive_position="",delivery_readiness="",eligibility="unknown",mandatory_requirements="unknown",
             capacity_confirmed="unknown",source="SAM.gov",assumption_source="Not assessed")
    save(path,list(rows.values()),dict(endpoint=SAM,parameters={k:v for k,v in params.items() if k!="api_key"},
         retrieved_utc=datetime.now(timezone.utc).isoformat(),record_count=len(rows),
         scope="First page of solicitation notices; not verified open or eligible. Values and assessments intentionally blank."))

def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=["usa","usa-agency","sam"])
    p.add_argument("--start",default="2025-10-01");p.add_argument("--end",default="2026-09-30")
    p.add_argument("--limit",type=int,default=100);p.add_argument("--output",type=Path)
    args=p.parse_args()
    if not 1<=args.limit<=100: p.error("limit must be 1–100")
    if date.fromisoformat(args.start)>date.fromisoformat(args.end): p.error("start must precede end")
    out=args.output or ROOT/"data"/"live"/({"usa":"awards.csv","usa-agency":"agency_obligations.csv","sam":"opportunities.csv"}[args.source])
    ({"usa":fetch_usa,"usa-agency":fetch_agencies,"sam":fetch_sam}[args.source])(args.start,args.end,args.limit,out)
    print(f"Saved {out}")
if __name__=="__main__":main()
