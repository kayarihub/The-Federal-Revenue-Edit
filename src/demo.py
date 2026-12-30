"""Generate fully synthetic, deterministic fixtures. Not derived from government records."""
import csv, random
from pathlib import Path
from datetime import date, timedelta

ROOT=Path(__file__).resolve().parents[1]/"data"/"demo"
AS_OF=date(2026,12,30)
AGENCIES=["Department of Defense","Department of Veterans Affairs","Department of Homeland Security","Department of Energy","General Services Administration","Department of Health and Human Services"]
VENDORS=["Aster Ridge Systems (fictional)","Juniper Federal Solutions (fictional)","Meridian Orchid Technologies (fictional)","Northstar Vale Consulting (fictional)","Cedar Bloom Digital (fictional)","Violet Harbor Analytics (fictional)"]
NAICS=["541511","541512","541519"]
TITLES=["Cloud modernization","Data platform integration","Analytics support","Application sustainment","Cyber compliance support","Enterprise reporting"]

def write(name, rows):
    with (ROOT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    r=random.Random(42)
    awards=[]
    for i in range(360):
        agency=r.choices(AGENCIES,weights=[32,20,16,13,11,8])[0]
        vendor=r.choices(VENDORS,weights=[28,23,18,14,10,7])[0]
        start=date(2023,10,1)+timedelta(days=r.randrange(1096))
        awards.append(dict(award_id=f"DEMO-A-{i+1:04}",agency=agency,recipient=vendor,
             amount=round(r.uniform(.15,12)*1e6,2),start_date=start.isoformat(),
             end_date=(start+timedelta(days=365*r.randint(1,4))).isoformat(),
             naics=r.choice(NAICS),source="SIMULATED"))
    opps=[]
    for i in range(48):
        stage=r.choice(["Discovered","Qualified","Capture","Proposal","Submitted"])
        deadline=AS_OF+timedelta(days=r.randint(-15,110))
        opps.append(dict(notice_id=f"DEMO-O-{i+1:03}",title=r.choice(TITLES)+f" – workstream {i+1}",agency=r.choice(AGENCIES),
           naics=r.choice(NAICS),notice_type="Solicitation",posted_date=(AS_OF-timedelta(days=r.randint(1,110))).isoformat(),
           due_date=deadline.isoformat(),url="",stage=stage,
           estimated_value=r.randrange(3,150)*100000,expected_award_date=(AS_OF+timedelta(days=r.randint(40,330))).isoformat(),
           capability=r.randint(2,5),past_performance=r.randint(2,5),customer_fit=r.randint(2,5),
           competitive_position=r.randint(2,5),delivery_readiness=r.randint(2,5),
           eligibility=r.choices(["pass","fail","unknown"],[85,5,10])[0],
           mandatory_requirements=r.choices(["pass","fail","unknown"],[90,4,6])[0],
           capacity_confirmed=r.choices(["pass","fail","unknown"],[90,4,6])[0],source="SIMULATED",assumption_source="SIMULATED"))
    write("awards.csv",awards);write("opportunities.csv",opps)
if __name__=="__main__":main()
