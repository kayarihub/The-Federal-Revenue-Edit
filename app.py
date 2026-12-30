from pathlib import Path
from datetime import date
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.model import assess, quarter, WEIGHTS, STAGES
from src.db import query_views

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="The Federal Revenue Edit",page_icon="◈",layout="wide")
st.markdown("""
<style>
.block-container {padding-top:2.4rem; max-width:1300px}
[data-testid="stMetric"] {background:#fff; border:1px solid #eadde4; border-radius:14px; padding:17px}
h1,h2,h3 {letter-spacing:-.035em}
[data-testid="stSidebar"] {border-right:1px solid #e4d4de}
</style>
""",unsafe_allow_html=True)
PALETTE=["#9B426A","#C888A7","#5C405E","#E4B9CA","#746781","#D3C0D4"]

def load(path):
    return pd.read_csv(path,keep_default_na=False,dtype={"naics":str})
def currency(value):
    return f"${value/1e9:,.2f}B" if abs(value)>=1e9 else f"${value/1e6:,.2f}M" if abs(value)>=1e6 else f"${value:,.0f}"
def bar(df,x,y,horizontal=False):
    if df.empty:
        st.info("No records match these filters.");return
    fig=px.bar(df,x=x,y=y,orientation="h" if horizontal else "v",color_discrete_sequence=PALETTE,
               labels={"agency":"Awarding agency","recipient":"Recipient","award_amount":"Award amount ($)","obligations":"Net obligations ($)","award_quarter":"Award quarter","weighted_value":"Weighted bookings ($)"})
    fig.update_layout(margin=dict(l=10,r=10,t=10,b=10),height=max(320,min(620,45*len(df))) if horizontal else 330,
                      paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",showlegend=False)
    if horizontal: fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig,use_container_width=True)

st.sidebar.title("Federal Revenue Edit")
st.sidebar.caption("Market intelligence / Capture planning")
market_paths={"Demo • simulated awards":ROOT/"data/demo/awards.csv"}
if (ROOT/"data/snapshot/awards.csv").exists(): market_paths={"Public • USAspending snapshot":ROOT/"data/snapshot/awards.csv",**market_paths}
if (ROOT/"data/live/awards.csv").exists(): market_paths["Public • refreshed awards"]=ROOT/"data/live/awards.csv"
market_choice=st.sidebar.selectbox("Market dataset",list(market_paths))
opp_paths={"Demo • simulated opportunities":ROOT/"data/demo/opportunities.csv"}
if (ROOT/"data/live/opportunities.csv").exists(): opp_paths["Public • SAM.gov notices"]=ROOT/"data/live/opportunities.csv"
opp_choice=st.sidebar.selectbox("Capture dataset",list(opp_paths))
award_path=market_paths[market_choice]
opp_path=opp_paths[opp_choice]
awards=load(award_path)
opps=load(opp_path)
awards["amount"]=pd.to_numeric(awards.amount,errors="coerce")
awards=awards.dropna(subset=["amount"])
simulation=opp_choice.startswith("Demo")
as_of=st.sidebar.date_input("Forecast as-of",value=date(2026,12,30) if simulation else date.today(),key=opp_choice+"date")
adjustment=st.sidebar.slider("Win probability scenario (percentage points)",-25,25,0,5)/100
st.sidebar.caption("Scenario shifts stage assumptions; does not change bid scores.")
st.title("The Federal Revenue Edit")
st.caption("Revenue operations • Federal market intelligence • Capture strategy")
st.info(f"Market: {market_choice}  |  Capture: {opp_choice}.  These datasets are independent; no award-to-opportunity linkage is inferred.")
market,capture,forecast,method=st.tabs(["Market intelligence","Capture workbench","Pipeline forecast","Method & provenance"])
with market:
    st.subheader("Federal award landscape")
    metadata=award_path.with_suffix(".json")
    if metadata.exists():
        meta=json.loads(metadata.read_text())
        dates=meta["request"]["filters"]["time_period"][0]
        st.caption(f"API snapshot: {meta['retrieved_utc'][:10]} • filter {dates['start_date']} to {dates['end_date']} • NAICS 541511, 541512, 541519 • top {meta['request']['limit']} results ordered by award amount.")
        st.warning("Cumulative award amounts from a top-ranked sample, not fiscal-year spending obligations or total market size. Competitor shares are within the selected sample only.")
    else: st.warning("SIMULATED EDUCATIONAL DATA — real agency names, fictional vendors and award amounts.")
    ma=st.multiselect("Awarding agency",sorted(set(awards.agency.unique()) | (set(load(award_path.parent/"agency_obligations.csv").agency.unique()) if (award_path.parent/"agency_obligations.csv").exists() else set())),default=[])
    mf=awards[awards.agency.isin(ma)] if ma else awards
    # Placeholder empty pipeline with stable schema for SQL view setup.
    placeholder=pd.DataFrame(columns=["award_quarter","estimated_value","weighted_value","forecast_included","decision"])
    market_views=query_views(mf,placeholder)
    a,b,c=st.columns(3)
    a.metric("Sample award amount",currency(mf.amount.sum()))
    b.metric("Award records",f"{len(mf):,}")
    c.metric("Named recipients",mf.recipient.nunique())
    obligation_path=award_path.parent/"agency_obligations.csv"
    if metadata.exists() and obligation_path.exists():
        om=json.loads(obligation_path.with_suffix(".json").read_text())
        if om["request"]["filters"] == meta["request"]["filters"]:
            agency_totals=load(obligation_path)
            agency_totals=agency_totals[agency_totals.agency.isin(ma)] if ma else agency_totals
            st.subheader("Period obligations by awarding agency")
            st.metric("Net obligations in returned agency rows",currency(agency_totals.obligations.sum()))
            st.caption(f"USAspending transaction-level net obligations • {om['record_count']} agency rows • {'additional pages exist' if om.get('has_next') else 'API reports no additional pages'} • not outlays or cumulative award amounts.")
            bar(agency_totals.sort_values("obligations",ascending=False).head(15),"obligations","agency",True)
            st.download_button("Export period obligations",agency_totals.to_csv(index=False),file_name="agency_obligations.csv",mime="text/csv")
    st.subheader("Cumulative award amounts by agency (top-award sample)")
    bar(market_views["agency_spending"].sort_values("award_amount",ascending=False),"award_amount","agency",True)
    st.subheader("Competitive landscape")
    cs=market_views["competitor_share"].sort_values("award_amount",ascending=False)
    bar(cs.head(10),"award_amount","recipient",True)
    st.dataframe(cs,column_config={"award_amount":st.column_config.NumberColumn(format="dollar"),"sample_share_pct":st.column_config.NumberColumn("Share of selected sample (%)",format="%.2f")},hide_index=True,use_container_width=True)
    st.download_button("Export selected awards",mf.to_csv(index=False),file_name="award_sample.csv",mime="text/csv")
with capture:
    st.subheader("Opportunity qualification")
    st.caption("Edit assumptions and gates; results update across the forecast tab. Edits are session-only unless exported.")
    if simulation: st.warning("SIMULATED opportunities, estimated values, gate outcomes and stage assumptions. Not active solicitations.")
    else: st.warning("Public notices only. Assessments are user inputs, not agency-reported values. Review official notice documents before bidding.")
    ca=st.multiselect("Opportunity agency",sorted(opps.agency.unique()),default=[])
    editable=opps[opps.agency.isin(ca)].copy() if ca else opps.copy()
    rating_fields=list(WEIGHTS)
    for col in rating_fields+["estimated_value"]:
        editable[col]=pd.to_numeric(editable[col],errors="coerce")
    for col in ["expected_award_date"]:
        editable[col]=pd.to_datetime(editable[col],errors="coerce").dt.date
    gate_fields=["eligibility","mandatory_requirements","capacity_confirmed"]
    fields=["notice_id","title","agency","naics","due_date","stage","estimated_value","expected_award_date"]+rating_fields+gate_fields+["source","assumption_source","url"]
    config={"stage":st.column_config.SelectboxColumn(options=list(STAGES)),
            "estimated_value":st.column_config.NumberColumn("Estimated bookings ($)",min_value=0,format="dollar"),
            "expected_award_date":st.column_config.DateColumn("Expected award",format="YYYY-MM-DD"),
            **{k:st.column_config.NumberColumn(k.replace("_"," ").title(),min_value=1,max_value=5,step=1) for k in rating_fields},
            **{k:st.column_config.SelectboxColumn(k.replace("_"," ").title(),options=["pass","fail","unknown"]) for k in gate_fields}}
    edited=st.data_editor(editable[fields],disabled=["notice_id","title","agency","naics","due_date","source","assumption_source","url"],
                          column_config=config,hide_index=True,use_container_width=True,num_rows="fixed",key="editor_"+opp_choice+"_"+str(ca))
    scored=pd.concat([edited.reset_index(drop=True),pd.DataFrame([assess(r,as_of,adjustment) for r in edited.to_dict("records")],columns=["score","decision","probability","forecast_included","weighted_value"])],axis=1)
    scored["estimated_value"]=pd.to_numeric(scored.estimated_value,errors="coerce")
    scored["award_quarter"]=scored.expected_award_date.map(quarter)
    scored["assumption_source"]="SIMULATED / user scenario" if simulation else "User-entered / unverified"
    st.subheader("Bid / no-bid decision queue")
    decision_filter=st.multiselect("Decision filter",["BID","REVIEW","NO BID"],default=[])
    queue=scored[scored.decision.isin(decision_filter)] if decision_filter else scored
    a,b,c=st.columns(3)
    for col,label in zip([a,b,c],["BID","REVIEW","NO BID"]): col.metric(label,int((scored.decision==label).sum()))
    st.dataframe(queue[["notice_id","title","agency","stage","score","decision","estimated_value","probability","weighted_value","url"]].sort_values("score",ascending=False),
                 column_config={"probability":st.column_config.NumberColumn(format="percent"),"estimated_value":st.column_config.NumberColumn(format="dollar"),
                 "weighted_value":st.column_config.NumberColumn(format="dollar"),"url":st.column_config.LinkColumn("Official notice")},hide_index=True,use_container_width=True)
    st.download_button("Export scored capture pipeline",scored.to_csv(index=False),file_name="capture_pipeline.csv",mime="text/csv")
with forecast:
    st.subheader("Probability-weighted contract pipeline")
    st.caption("Includes only BID decisions with a valid stage, positive estimate and non-past expected award date. Bookings scenario, not recognized revenue.")
    pipeline=scored[scored.forecast_included.astype(bool)]
    totals=query_views(mf,scored)["pipeline_quarter"].sort_values("award_quarter")
    a,b,c=st.columns(3)
    a.metric("Qualified forecast opportunities",len(pipeline))
    b.metric("Nominal pipeline",currency(pipeline.estimated_value.sum()))
    c.metric("Weighted bookings",currency(pipeline.weighted_value.sum()))
    bar(totals,"award_quarter","weighted_value")
    st.dataframe(totals,hide_index=True,use_container_width=True,column_config={"nominal_value":st.column_config.NumberColumn(format="dollar"),"weighted_value":st.column_config.NumberColumn(format="dollar")})
    st.caption("Calendar quarters • probability = stage baseline + scenario adjustment, bounded to 0–100%. Excluded opportunities contribute zero but are not treated as zero-probability predictions.")
    st.download_button("Export quarterly forecast",totals.to_csv(index=False),file_name="quarterly_forecast.csv",mime="text/csv")
with method:
    st.subheader("Model transparency")
    st.table(pd.DataFrame({"Criterion":list(WEIGHTS),"Weight (%)":list(WEIGHTS.values())}))
    st.write("Score = sum of weight × rating / 5. 75+ BID; below 55 NO BID; otherwise REVIEW. Failed gate or past deadline (unless submitted) overrides score. Unknown gates, missing ratings or missing deadline require review.")
    st.table(pd.DataFrame({"Stage":list(STAGES),"Assumed win probability":[f"{v:.0%}" for v in STAGES.values()]}))
    st.write("These stage probabilities are illustrative assumptions, not statistically calibrated win predictions. The tool does not establish legal eligibility, clearance, set-aside status or compliance.")
    st.markdown("[USAspending API](https://api.usaspending.gov/docs/endpoints) · [SAM.gov API](https://open.gsa.gov/api/get-opportunities-public-api/) · [FAR Part 10](https://www.acquisition.gov/far/part-10)")
    if metadata.exists(): st.json(json.loads(metadata.read_text()),expanded=False)
    if metadata.exists() and obligation_path.exists(): st.json(json.loads(obligation_path.with_suffix(".json").read_text()),expanded=False)
    if opp_path.with_suffix(".json").exists(): st.json(json.loads(opp_path.with_suffix(".json").read_text()),expanded=False)
