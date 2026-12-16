import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from engine import parse_entry
class FeedTests(unittest.TestCase):
    def test_classification(self):
        e=ET.fromstring('<entry xmlns="http://www.w3.org/2005/Atom"><id>urn:tag:0000123456-26-000001</id><updated>2026-12-15T12:00:00Z</updated><summary>Item 2.02 and Item 1.01</summary></entry>')
        result=parse_entry(e,{"a":"http://www.w3.org/2005/Atom"},datetime(2026,12,16,tzinfo=timezone.utc))
        self.assertEqual(result["catalysts"],["material_agreement","earnings"])
        self.assertFalse(result["historical_trade_eligible"])
        self.assertIsNone(parse_entry(e,{"a":"http://www.w3.org/2005/Atom"},datetime(2026,12,14,tzinfo=timezone.utc)))
