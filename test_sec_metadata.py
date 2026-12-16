import unittest
from sec_metadata import normalize_submissions
class MetadataTests(unittest.TestCase):
    def test_future_and_amendment(self):
        p={"cik":123,"filings":{"recent":{"accessionNumber":["0000000123-26-000001","0000000123-26-000002"],"form":["8-K/A","8-K"],"acceptanceDateTime":["2026-12-15T15:00:00Z","2026-12-17T15:00:00Z"],"items":["2.02, 9.01","1.01"]}}}
        rows=normalize_submissions(p,"2026-12-16T00:00:00Z")
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0]["amendment"])
        self.assertIn("earnings",rows[0]["catalysts"])
        self.assertFalse(rows[0]["historical_trade_eligible"])
        self.assertIsNone(rows[0]["direction"])
    def test_naive_time(self):
        with self.assertRaises(ValueError): normalize_submissions({},"2026-12-16T00:00:00")
