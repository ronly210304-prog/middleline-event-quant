import unittest
from engine import simulate
class ResearchTests(unittest.TestCase):
    def test_insufficient(self):
        self.assertEqual(simulate([[.01]*4]*49)["decision"],"PASS")
    def test_positive_paths(self):
        result=simulate([[.01,.02,.03,.04]]*50)
        self.assertEqual(result["simulations"],10000)
        self.assertEqual(result["horizons"]["180"]["p_up"],1.0)
        self.assertEqual(result["decision"],"RESEARCH_ONLY")
    def test_invalid(self):
        self.assertEqual(simulate([[float("nan")]*4]*50)["decision"],"PASS")
if __name__=="__main__": unittest.main()
