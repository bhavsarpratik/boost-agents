import os
import tempfile
import unittest
from datetime import date

from etl.dates import parse_ship_date
from etl.ingest import ingest_file

US_FEED = {"name": "us_east", "pattern": "us_east_*.csv", "date_order": "MDY"}


class ParseShipDateTest(unittest.TestCase):
    def test_us_format(self):
        self.assertEqual(parse_ship_date("11/05/2026"), date(2026, 11, 5))

    def test_strips_whitespace(self):
        self.assertEqual(parse_ship_date(" 01/31/2026 "), date(2026, 1, 31))

    def test_day_first_fallback(self):
        # SHIP-88: a hand-edited file used day-first dates.
        self.assertEqual(parse_ship_date("25/11/2026"), date(2026, 11, 25))

    def test_rejects_garbage(self):
        with self.assertRaises(ValueError):
            parse_ship_date("2026-13-40")


class IngestTest(unittest.TestCase):
    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_shipped_row(self):
        path = self._write(
            "tracking_id,event,date,origin,dest,weight_kg,returned_on\n"
            "AF100,shipped,11/20/2026,JFK,BOS,2.5,\n"
        )
        rows = ingest_file(path, US_FEED)
        self.assertEqual(rows[0]["ship_date"], "2026-11-20")
        self.assertEqual(rows[0]["feed"], "us_east")

    def test_return_row_keeps_date_part(self):
        path = self._write(
            "tracking_id,event,date,origin,dest,weight_kg,returned_on\n"
            "AF101,returned,11/02/2026,JFK,PHL,1.0,11/19/2026 09:15\n"
        )
        rows = ingest_file(path, US_FEED)
        self.assertEqual(rows[0]["returned_on"], "2026-11-19")


if __name__ == "__main__":
    unittest.main()
