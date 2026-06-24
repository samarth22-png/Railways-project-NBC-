"""
Unit Tests for Excel Writer.

Tests:
- Creation of new Excel sheets.
- Appending single records.
- Batch appending records.
- Ensuring files are closed/released correctly.
"""

import unittest
import os
import pandas as pd
from src.excel_writer import ExcelWriter


class TestExcelWriter(unittest.TestCase):
    """
    TestCase classes checking file export output.
    """

    def setUp(self):
        self.test_file = "test_output.xlsx"
        self.sheet_name = "TestSheet"
        if os.path.exists(self.test_file):
            try:
                os.remove(self.test_file)
            except OSError:
                pass

    def tearDown(self):
        if os.path.exists(self.test_file):
            try:
                os.remove(self.test_file)
            except OSError:
                pass

    def test_append_record(self):
        """
        Verify that a single record gets written as a new row in the target Excel file.
        """
        writer = ExcelWriter(self.test_file, self.sheet_name)
        record = {
            "Year": "2026",
            "Month": "JUNE-2026",
            "Date": "07-06-2026",
            "Shift": "A",
            "Part": "inner",
            "Operation": "BORE",
            "TR": "0.724",
            "RA": "0.0155",
            "PT": "0.5001",
            "Curvature": "",
            "SourceFile": "report1.pdf",
            "ProcessedAt": "2026-06-09 16:40:00"
        }
        writer.append_record(record)

        self.assertTrue(os.path.exists(self.test_file))
        df = pd.read_excel(self.test_file, sheet_name=self.sheet_name, engine="openpyxl")
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["SourceFile"], "report1.pdf")
        self.assertEqual(df.iloc[0]["Operation"], "BORE")
        self.assertEqual(float(df.iloc[0]["TR"]), 0.724)

    def test_append_records_batch(self):
        """
        Verify that a batch of rows is correctly written and formatted.
        """
        writer = ExcelWriter(self.test_file, self.sheet_name)
        records = [
            {
                "Year": "2026",
                "Month": "JUNE-2026",
                "Date": "07-06-2026",
                "Shift": "A",
                "Part": "inner",
                "Operation": "BORE",
                "TR": "0.724",
                "RA": "0.0155",
                "PT": "0.5001",
                "Curvature": "",
                "SourceFile": "report1.pdf",
                "ProcessedAt": "2026-06-09 16:40:00"
            },
            {
                "Year": "2026",
                "Month": "JUNE-2026",
                "Date": "09-06-2026",
                "Shift": "A",
                "Part": "outer",
                "Operation": "OR-TRK",
                "TR": "1.301",
                "RA": "0.0132",
                "PT": "1.0355",
                "Curvature": "18.1943",
                "SourceFile": "report2.pdf",
                "ProcessedAt": "2026-06-09 16:40:00"
            }
        ]
        writer.append_records_batch(records)

        self.assertTrue(os.path.exists(self.test_file))
        df = pd.read_excel(self.test_file, sheet_name=self.sheet_name, engine="openpyxl")
        self.assertEqual(len(df), 2)
        self.assertEqual(df.iloc[0]["SourceFile"], "report1.pdf")
        self.assertEqual(df.iloc[1]["SourceFile"], "report2.pdf")
        self.assertEqual(float(df.iloc[1]["Curvature"]), 18.1943)


if __name__ == '__main__':
    unittest.main()
