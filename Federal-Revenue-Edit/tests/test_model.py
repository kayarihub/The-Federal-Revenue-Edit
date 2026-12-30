import unittest
from datetime import date
from src.model import assess,quarter,WEIGHTS
from src.db import query_views
import pandas as pd

ASOF=date(2026,12,30)
def row(**updates):
    r={k:5 for k in WEIGHTS}
    r.update(eligibility="pass",mandatory_requirements="pass",capacity_confirmed="pass",
             due_date="2027-02-01",stage="Capture",estimated_value=1000000,expected_award_date="2027-05-01")
    r.update(updates);return r

class ModelTests(unittest.TestCase):
    def test_bid(self):
        result=assess(row(),ASOF)
        self.assertEqual(result["score"],100)
        self.assertEqual(result["decision"],"BID")
        self.assertEqual(result["weighted_value"],450000)
    def test_failed_gate(self):
        self.assertEqual(assess(row(eligibility="fail"),ASOF)["decision"],"NO BID")
    def test_unknown(self):
        for change in [{"capability":""},{"eligibility":"unknown"},{"due_date":""},{"capability":float("nan")},{"capability":6}]:
            self.assertEqual(assess(row(**change),ASOF)["decision"],"REVIEW")
    def test_expired(self):
        self.assertEqual(assess(row(due_date="2026-12-29"),ASOF)["decision"],"NO BID")
        self.assertEqual(assess(row(due_date="2026-12-29",stage="Submitted"),ASOF)["decision"],"BID")
    def test_forecast_exclusion(self):
        for change in [{"estimated_value":""},{"estimated_value":0},{"stage":"Unknown"},{"expected_award_date":"2025-01-01"}]:
            self.assertFalse(assess(row(**change),ASOF)["forecast_included"])
    def test_thresholds(self):
        self.assertEqual(assess(row(**{k:3 for k in WEIGHTS}),ASOF)["decision"],"REVIEW")
        self.assertEqual(assess(row(**{k:2 for k in WEIGHTS}),ASOF)["decision"],"NO BID")
    def test_sensitivity(self):
        self.assertEqual(assess(row(stage="Discovered"),ASOF,-.25)["weighted_value"],0)
        self.assertEqual(assess(row(stage="Submitted"),ASOF,.5)["weighted_value"],1000000)
    def test_quarter(self):
        self.assertEqual(quarter("2027-12-31"),"2027 Q4")
        self.assertEqual(quarter(""),"Unscheduled")
    def test_sql_totals(self):
        awards=pd.DataFrame([{"agency":"A","recipient":"B","amount":100},{"agency":"A","recipient":"C","amount":300}])
        pipeline=pd.DataFrame([dict(row(),**assess(row(),ASOF),award_quarter="2027 Q2")])
        views=query_views(awards,pipeline)
        self.assertEqual(views["agency_spending"].award_amount.sum(),400)
        self.assertAlmostEqual(views["competitor_share"].sample_share_pct.sum(),100)
        self.assertEqual(views["pipeline_quarter"].weighted_value.sum(),450000)

if __name__=="__main__":unittest.main()
