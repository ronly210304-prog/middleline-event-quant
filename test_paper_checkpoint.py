import tempfile
import unittest
from pathlib import Path
from paper_checkpoint import save_checkpoint, load_checkpoint
from paper_ledger import initial

class CheckpointTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            s = initial()
            s["execution"] = {"a": {"closed": False}}
            intents = [{"id": "a"}]
            save_checkpoint(p, s, intents)
            self.assertEqual(load_checkpoint(p), (s, intents))
            save_checkpoint(p, s, [])
            with self.assertRaises(ValueError):
                load_checkpoint(p)
