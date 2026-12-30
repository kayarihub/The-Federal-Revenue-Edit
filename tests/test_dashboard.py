"""Optional Streamlit smoke test; CI installs the real dependency."""
import unittest, importlib.util
from pathlib import Path
@unittest.skipUnless(importlib.util.find_spec("streamlit"),"Streamlit is not installed")
class DashboardTests(unittest.TestCase):
    def test_default_dashboard(self):
        from streamlit.testing.v1 import AppTest
        at=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
        self.assertEqual(len(at.exception),0,[e.message for e in at.exception])
        self.assertTrue(any("Federal Revenue Edit" in t.value for t in at.title))
        # Scenario controls rerender the same app.
        at.slider[0].set_value(10).run()
        self.assertEqual(len(at.exception),0,[e.message for e in at.exception])
