import unittest
from operation_cycle import cycle
class CycleTests(unittest.TestCase):
    def test_abstain(self):
        t="2026-12-16T14:30:00Z"
        e=dict(id="a",first_seen=t)
        f=dict(id="b",first_seen="2026-12-17T14:30:00Z")
        x=cycle([e,e,f],[],t,{})
        self.assertEqual(x["evaluated"],1)
        self.assertEqual(x["journal"][0]["decision"],"PASS")
        self.assertEqual(x["orders"],0)
        self.assertFalse(x["execution_enabled"])
