import unittest
from engine import enrich_events
from issuer_mapping import build_snapshot
class EnrichmentTests(unittest.TestCase):
    def test_enrichment(self):
        t="2026-12-16T05:30:00+00:00"
        old="2026-12-16T05:25:00+00:00"
        event={"url":"https://www.sec.gov/Archives/edgar/data/1676238/000095010326019315/0000950103-26-019315-index.htm","accession":"0000950103-26-019315","title":"8-K - Braze, Inc. (0001676238) (Filer)","first_seen":old,"outcomes":{}}
        data={"a":event}
        snap=build_snapshot({"0":{"cik_str":1676238,"ticker":"BRZE"}},t)
        self.assertEqual(enrich_events(data,snap,t),1)
        self.assertEqual(event["first_seen"],old)
        self.assertFalse(event["issuer_mapping"]["historical_trade_eligible"])
        self.assertEqual(event["mapping_decision_at"],t)
        self.assertEqual(event["outcomes"],{})
        self.assertEqual(enrich_events(data,snap,t),1)
