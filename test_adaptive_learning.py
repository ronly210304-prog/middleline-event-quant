import unittest
from adaptive_learning import calibrate
class LearningTests(unittest.TestCase):
    def test_calibration(self):
        ps=[];os={}
        for i in range(40):
            p=dict(id=str(i),horizon=60,p_up=.8,prediction_at="2026-12-01T14:00:00Z",feed="iex")
            ps.append(p)
            os[(str(i),60)]=dict(source_kind="observed",entry_at="2026-12-01T14:30:00Z",available_at="2026-12-01T15:30:00Z",feed="iex",**{"return":.01 if i<20 else -.01})
        x=calibrate(.8,60,ps,os,"2026-12-02T00:00:00Z","iex")
        self.assertAlmostEqual(x["adjusted"],.8-.3*40/90)
        self.assertEqual(calibrate(.8,60,ps,os,"2026-12-01T15:00:00Z","iex")["adjusted"],.8)
        self.assertEqual(calibrate(.8,60,ps,os,"2026-12-02T00:00:00Z","sip")["n"],0)
