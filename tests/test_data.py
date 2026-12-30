import unittest, json
from pathlib import Path
import pandas as pd
from src.model import assess
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
class DataTests(unittest.TestCase):
    def test_demo(self):
        a=pd.read_csv(ROOT/"data/demo/awards.csv")
        o=pd.read_csv(ROOT/"data/demo/opportunities.csv")
        self.assertEqual(len(a),360); self.assertEqual(len(o),48)
        self.assertTrue(a.award_id.is_unique and o.notice_id.is_unique)
        self.assertEqual(set(a.source),{"SIMULATED"})
        self.assertEqual(set(o.source),{"SIMULATED"})
        results=[assess(x,date(2026,12,30)) for x in o.to_dict("records")]
        self.assertEqual(sum(r["forecast_included"] for r in results),13)
        self.assertEqual(sum(r["weighted_value"] for r in results),37520000)
    def test_public_snapshot(self):
        a=pd.read_csv(ROOT/"data/snapshot/awards.csv")
        m=json.loads((ROOT/"data/snapshot/awards.json").read_text())
        self.assertEqual(len(a),m["record_count"])
        self.assertTrue(a.award_id.is_unique)
        self.assertEqual(set(a.source),{"USAspending.gov"})
    def test_obligation_scope(self):
        a=pd.read_csv(ROOT/"data/snapshot/agency_obligations.csv")
        m=json.loads((ROOT/"data/snapshot/agency_obligations.json").read_text())
        aw=json.loads((ROOT/"data/snapshot/awards.json").read_text())
        self.assertEqual(m["request"]["filters"],aw["request"]["filters"])
        self.assertEqual(m["request"]["spending_level"],"transactions")
        self.assertEqual(len(a),m["record_count"])
        self.assertEqual(set(a.source),{"USAspending.gov"})
