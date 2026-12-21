import tempfile
import unittest
from pathlib import Path
from hydroguard.ingest import read_battledim_csv

class IngestTests(unittest.TestCase):
    def test_reads_normalized_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "readings.csv"
            path.write_text("timestamp,sensor_id,value,unit\n2024-01-01T00:00:00Z,S1,2.5,m3/h\n", encoding="utf-8")
            self.assertEqual(read_battledim_csv(path)[0]["value"], 2.5)

    def test_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("sensor_id,value\nS1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_battledim_csv(path)

if __name__ == "__main__":
    unittest.main()
