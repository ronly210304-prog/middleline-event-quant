import unittest
from adaptive_memory import evaluate,calibration
class MemoryTests(unittest.TestCase):
    def test_audit(self):
        p=dict(id="x",horizon=60,p_up=.8,prediction_at="2026-12-01T14:00:00Z",feed="iex")
        o=dict(source_kind="observed",entry_at="2026-12-01T14:30:00Z",available_at="2026-12-01T15:30:00Z",feed="iex",**{"return":-.01})
        rows=evaluate([p,p],{("x",60):o},"2026-12-02T00:00:00Z")
        self.assertEqual(len(rows),1)
        self.assertAlmostEqual(calibration(rows,60)["brier"],.64)
        self.assertEqual(calibration(rows,60)["nontraded"],1)
        self.assertEqual(evaluate([p],{("x",60):o},"2026-12-01T15:00:00Z"),[])
        self.assertEqual(evaluate([dict(p,prediction_at="2026-12-01T15:00:00Z")],{("x",60):o},"2026-12-02T00:00:00Z"),[])
