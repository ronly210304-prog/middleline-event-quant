import io,json,unittest
from unittest.mock import patch
from market_data import fetch_bars
class MarketDataTests(unittest.TestCase):
    @patch.dict("os.environ",{"APCA_API_KEY_ID":"test","APCA_API_SECRET_KEY":"test"})
    def test_fetch(self):
        def opener(req,timeout):
            self.assertIn("feed=iex",req.full_url)
            return io.BytesIO(json.dumps({"bars":{"TEST":[{"t":"2026-12-16T15:00:00Z","o":100,"h":102,"l":99,"c":101}]}}).encode())
        rows=fetch_bars("TEST","2026-12-16T15:00:00Z","2026-12-16T15:01:00Z",opener)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["close"],101)
    @patch.dict("os.environ",{"APCA_API_KEY_ID":"","APCA_API_SECRET_KEY":""})
    def test_missing_keys(self):
        with self.assertRaises(RuntimeError): fetch_bars("TEST","2026-12-16T15:00:00Z","2026-12-16T15:01:00Z")
