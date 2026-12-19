import csv
import io
import unittest
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "host/logger"))
from capture import parse, capture


class LoggerTest(unittest.TestCase):
    def test_bad_input(self):
        for line in ["", "boot", "3,NaN,OK", "1,-127,OK", "a,1,OK",
                     "2,5,FAULT", "4,126,OK", "3,2e999,OK"]:
            self.assertIsNone(parse(line))

    def test_boundaries(self):
        self.assertEqual(parse("1,-55,OK"), ("1", "-55.00", "OK"))
        self.assertEqual(parse("0,125,OK"), ("0", "125.00", "OK"))
        self.assertEqual(parse("0,,FAULT"), ("0", "", "FAULT"))

    def test_sample(self):
        buf = io.StringIO()
        with (root / "host/logger/sample.txt").open() as stream:
            capture(stream, buf)
        rows = list(csv.reader(io.StringIO(buf.getvalue())))
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[3][2:], ["", "FAULT"])
        self.assertEqual(rows[4][1:], ["8800", "21.75", "OK"])


if __name__ == "__main__":
    unittest.main()
