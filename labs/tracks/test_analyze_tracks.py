import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


LAB = Path(__file__).resolve().parent
SCRIPT = LAB / "analyze_tracks.py"
SAMPLE = LAB / "data" / "synthetic_tracks.json"


class TracksLabTest(unittest.TestCase):
    def test_threshold_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "summary.csv"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(SAMPLE), "--threshold", "0.7", "--output", str(output)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("4 detections in 2 track/category groups", result.stdout)
            with output.open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([(row["track_id"], row["detections"]) for row in rows], [("101", "2"), ("102", "2")])

    def test_invalid_reference_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.json"
            output = Path(directory) / "summary.csv"
            data = json.loads(SAMPLE.read_text(encoding="utf-8"))
            data["annotations"][0]["image_id"] = 999
            source.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "--output", str(output)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown image", result.stderr)
            self.assertFalse(output.exists())

    def test_input_cannot_be_used_as_output(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(SAMPLE), "--output", str(SAMPLE)],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must not overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
