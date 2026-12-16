import unittest,tempfile,json
from pathlib import Path
from persistence import save,load
from paper_ledger import initial
class PersistenceTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"state.json"
            with self.assertRaises(PermissionError): save(p,initial())
            save(p,initial(),authorized=True)
            self.assertEqual(load(p),initial())
            x=json.loads(p.read_text())
            x["payload"]["state"]["cash"]="999"
            p.write_text(json.dumps(x))
            with self.assertRaises(ValueError): load(p)
    def test_failed_write(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"state.json"
            save(p,initial(),authorized=True)
            with self.assertRaises(ValueError): save(p,{"bad":float("nan")},authorized=True)
            self.assertEqual(load(p),initial())
