import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from csv_quality_checker import analyze, clean, infer_type, parse_csv

SAMPLE = """name,age,city,score
Alice,30,Taipei,91.5
Bob,,Kaohsiung,77
Alice,30,Taipei,91.5
 Carol ,25,,88
"""


class InferTypeTests(unittest.TestCase):
    def test_types(self):
        self.assertEqual(infer_type(["1", "2", "-3"]), "integer")
        self.assertEqual(infer_type(["1.5", "2"]), "float")
        self.assertEqual(infer_type(["true", "False"]), "boolean")
        self.assertEqual(infer_type(["2026-01-01", "2026-12-31"]), "date")
        self.assertEqual(infer_type(["a", "b"]), "string")
        self.assertEqual(infer_type(["", ""]), "empty")


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.header, self.rows = parse_csv(SAMPLE)
        self.report = analyze(self.rows, self.header)

    def test_counts(self):
        self.assertEqual(self.report["rows"], 4)
        self.assertEqual(self.report["columns"], 4)
        self.assertEqual(self.report["duplicate_rows"], 1)
        self.assertEqual(self.report["empty_rows"], 0)

    def test_missing_and_numeric_summary(self):
        by_name = {c["name"]: c for c in self.report["column_reports"]}
        self.assertEqual(by_name["age"]["missing"], 1)
        self.assertEqual(by_name["age"]["type"], "integer")
        self.assertEqual(by_name["score"]["type"], "float")
        self.assertEqual(by_name["score"]["max"], 91.5)

    def test_empty_input_raises(self):
        with self.assertRaises(ValueError):
            parse_csv("")


class CleanTests(unittest.TestCase):
    def test_clean_trims_and_deduplicates(self):
        header, rows = parse_csv(SAMPLE)
        cleaned = clean(rows, header)
        self.assertEqual(len(cleaned), 3)
        self.assertIn(["Carol", "25", "", "88"], cleaned)


if __name__ == "__main__":
    unittest.main()
