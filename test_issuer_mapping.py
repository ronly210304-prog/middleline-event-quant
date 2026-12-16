import unittest
from issuer_mapping import issuer_cik, build_snapshot, resolve
class IssuerTests(unittest.TestCase):
    def setUp(self):
        self.event={"url":"https://www.sec.gov/Archives/edgar/data/1676238/000095010326019315/0000950103-26-019315-index.htm","accession":"0000950103-26-019315","title":"8-K - Braze, Inc. (0001676238) (Filer)"}
        self.time="2026-12-16T05:30:00+00:00"
    def test_issuer_not_accession_prefix(self):
        self.assertEqual(issuer_cik(self.event),"1676238")
        self.assertIsNone(issuer_cik(dict(self.event,title="Other (0000950103) (Filer)")))
    def test_snapshot(self):
        s=build_snapshot({"0":{"cik_str":1676238,"ticker":"BRZE"}},self.time)
        self.assertEqual(resolve(self.event,s,self.time)["symbol"],"BRZE")
        self.assertIsNone(resolve(self.event,s,"2026-12-16T05:29:00+00:00")["symbol"])
        self.assertFalse(resolve(self.event,s,self.time)["historical_trade_eligible"])
    def test_multiple(self):
        s=build_snapshot({"0":{"cik_str":1676238,"ticker":"BRZE"},"1":{"cik_str":1676238,"ticker":"BRZB"}},self.time)
        self.assertIsNone(resolve(self.event,s,self.time)["symbol"])
