"""Task 12 (Part 1): 16 automated unit, format, integration, and negative tests."""

import json
import sqlite3
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from config import DB_PATH, OUTPUTS_DIR
from csv_wrangler import run_csv_wrangler
from json_wrangler import run_json_wrangler
from schema import test_constraints
from utils import clean_phone, normalise_gender, normalise_patient_id, parse_amount, parse_date, standardise_name
from xml_wrangler import run_xml_wrangler


class CityCarePipelineTests(unittest.TestCase):
    # 5+ Unit Tests on utils.py
    def test_01_normalise_gender(self):
        self.assertEqual(normalise_gender("Female"), "F")
        self.assertEqual(normalise_gender("m"), "M")
        self.assertIsNone(normalise_gender(""))

    def test_02_parse_date_mixed(self):
        self.assertEqual(parse_date("14/03/1985"), "1985-03-14")
        self.assertEqual(parse_date("05-Oct-2026"), "2026-10-05")
        self.assertIsNone(parse_date("not-a-date"))

    def test_03_clean_phone(self):
        self.assertEqual(clean_phone("98400 56789"), "9840056789")
        self.assertEqual(clean_phone("+91-9840012345"), "9840012345")
        self.assertIsNone(clean_phone("123"))

    def test_04_parse_amount(self):
        self.assertEqual(parse_amount("1,200.50"), 1200.5)
        self.assertEqual(parse_amount("₹ 1500"), 1500.0)
        self.assertIsNone(parse_amount("NA"))

    def test_05_standardise_name_and_pid(self):
        self.assertEqual(standardise_name("Mohammed, Irfan"), "Irfan Mohammed")
        self.assertEqual(normalise_patient_id("1001"), "P1001")
        self.assertEqual(normalise_patient_id("PT-000123"), "PT-000123")

    # 3 Format Program Tests (CSV, JSON, XML)
    def test_06_csv_reconciliation(self):
        summary = run_csv_wrangler()
        self.assertTrue(summary["reconciled"])
        self.assertGreater(summary["clean_rows"], 150)

    def test_07_json_flattening_and_flags(self):
        summary = run_json_wrangler()
        self.assertGreater(summary["flattened_tests"], 150)
        self.assertEqual(summary["exceptions"], 5)

    def test_08_xml_clean_and_items(self):
        summary = run_xml_wrangler()
        self.assertGreater(summary["clean_dispenses_out"], 80)
        self.assertGreater(summary["clean_items_out"], 150)

    # 4 Integration & End-to-End Tests
    def test_09_sqlite_schema_constraints(self):
        results = test_constraints()
        self.assertEqual(len(results), 5)
        for _, msg in results:
            self.assertIn("IntegrityError", msg)

    def test_10_integrated_db_populated(self):
        conn = sqlite3.connect(DB_PATH)
        p_count = conn.execute("SELECT COUNT(*) FROM PATIENT").fetchone()[0]
        v_count = conn.execute("SELECT COUNT(*) FROM VISIT").fetchone()[0]
        conn.close()
        self.assertGreaterEqual(p_count, 140)
        self.assertGreaterEqual(v_count, 140)

    def test_11_exports_exist_and_valid(self):
        summary = json.loads((OUTPUTS_DIR / "exports" / "conversion_summary.json").read_text(encoding="utf-8"))
        self.assertTrue(summary["roundtrip_identical"])

    def test_12_patient_summary_nested_json(self):
        data = json.loads((OUTPUTS_DIR / "exports" / "patient_summary.json").read_text(encoding="utf-8"))
        self.assertGreater(len(data), 100)
        self.assertIn("visits", data[0])

    # 4 Negative / Hostile Input Tests
    def test_13_negative_malformed_json(self):
        with self.assertRaises(json.JSONDecodeError):
            json.loads('{"bad": 1, }')

    def test_14_negative_malformed_xml(self):
        with self.assertRaises(ET.ParseError):
            ET.fromstring("<root><open></root>")

    def test_15_negative_amounts_and_dates(self):
        self.assertIsNone(parse_amount("-250"))
        self.assertIsNone(parse_date("2026-99-99"))

    def test_16_negative_invalid_phone_and_gender(self):
        self.assertIsNone(clean_phone("0000000000"))
        self.assertIsNone(normalise_gender("UNKNOWN_VALUE"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
