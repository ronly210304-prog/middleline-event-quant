import unittest
from decision_engine import decide
class DecisionTests(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(decide({})["decision"],"PASS")
    def test_edge(self):
        s={"p_up":.6,"net_mean":.01,"net_mean_ci95":[.001,.02]}
        e={"decision":"RESEARCH_ONLY","events":50,"days":20,"resamples":10000,"horizons":{"60":s}}
        self.assertEqual(decide(e)["decision"],"RESEARCH_CANDIDATE")
        s["net_mean_ci95"]=[-.001,.02]
        self.assertEqual(decide(e)["decision"],"PASS")
        s["net_mean_ci95"]=[float("nan"),.02]
        self.assertEqual(decide(e)["decision"],"PASS")
