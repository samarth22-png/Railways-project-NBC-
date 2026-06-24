"""
Unit Tests for Field Extractor.

Tests:
- Regex and template parsing on raw text reports.
- Field boundary validations.
- Date and numerical verification logic.
"""

import unittest
from src.field_extractor import FieldExtractor


class TestFieldExtractor(unittest.TestCase):
    """
    TestCase classes checking regex extraction accuracy.
    """

    def test_extract_bearing_parameters(self):
        """
        Verify that dimensions, serial number, clearances are parsed from sample text.
        """
        # 1. Test Bearing Quality format text snippet
        bearing_text = """
        NBC Bearings Railway Division
        Report ID: BR-2026-001
        Inspection Date: 07-06-2026
        Bearing Number: CRB-4587
        Operator Rajesh Kumar
        Surface Roughness Ra 0.80 µm PASS
        Surface Roughness Rz 4.20 µm PASS
        Status: PASS
        """
        
        extractor1 = FieldExtractor(bearing_text)
        data1_list = extractor1.extract_bearing_parameters("BEARING_REPORT.pdf")
        self.assertEqual(len(data1_list), 1)
        data1 = data1_list[0]
        
        self.assertEqual(data1["Date"], "07-06-2026")
        self.assertEqual(data1["Year"], "2026")
        self.assertEqual(data1["Month"], "JUNE-2026")
        self.assertEqual(data1["RA"], "0.80")
        self.assertEqual(data1["PT"], "")
        self.assertEqual(data1["Part"], "inner")
        self.assertEqual(data1["Operation"], "BORE")

        # 2. Test Grinding report format text snippet
        grinding_text = """
        --- PAGE 1 ---
        Modified Profile 6X11 CUP FACE 1 X-328-237853 - 1 - Line09-06-2026 06:57:08
        6X11 CUP FACE 1 X-328-237853 - 4.08mm/Admin/PGI2000 09-06-2026 06:56:52
        Ra 0.3161µm Rt 3.7722µm
        OK
        --- PAGE 2 ---
        Modified Profile 6X11 CUP FACE 2 X-328-237853 - 1 - Line09-06-2026 06:58:15
        6X11 CUP FACE 2 X-328-237853 - 4.08mm/Admin/PGI2000 09-06-2026 06:58:00
        Ra 0.3017µm Rt 2.9172µm
        OK
        """
        
        extractor2 = FieldExtractor(grinding_text)
        data2_list = extractor2.extract_bearing_parameters("STD-RBJ-Grinding-20260609-Shift A-150971.pdf")
        
        # We group by part code, and since there are 2 unique part codes (CUP FACE 1 and CUP FACE 2),
        # we expect exactly 2 records!
        self.assertEqual(len(data2_list), 2)
        
        # Sort by part name to keep assertions deterministic
        data2_list.sort(key=lambda x: x["Operation"])
        
        rec1 = data2_list[0]
        self.assertEqual(rec1["Year"], "2026")
        self.assertEqual(rec1["Month"], "JUNE-2026")
        self.assertEqual(rec1["Date"], "09-06-2026")
        self.assertEqual(rec1["Shift"], "A")
        self.assertEqual(rec1["Part"], "inner")
        self.assertEqual(rec1["Operation"], "CUP-FACE")
        self.assertEqual(rec1["TR"], "3.7722")
        self.assertEqual(rec1["RA"], "0.3161")
        self.assertEqual(rec1["PT"], "")
        self.assertEqual(rec1["SourceFile"], "STD-RBJ-Grinding-20260609-Shift A-150971.pdf")

    def test_validate_fields_valid(self):
        """
        Verify that values within expected limits successfully pass validation.
        """
        valid_data = {
            "Year": "2026",
            "Month": "JUNE-2026",
            "Date": "09-06-2026",
            "Shift": "A",
            "Part": "inner",
            "Operation": "CUP-FACE",
            "TR": "3.7722",
            "RA": "0.3161",
            "PT": "",
            "Curvature": "",
            "SourceFile": "report.pdf",
            "ProcessedAt": "2026-06-09 16:40:00"
        }
        extractor = FieldExtractor("")
        self.assertTrue(extractor.validate_fields(valid_data))

    def test_validate_fields_invalid(self):
        """
        Verify that boundary-violating dimensions return False during validation.
        """
        # Missing date
        invalid_data_1 = {
            "Date": "",
            "TR": "1.02"
        }
        # Non-numeric RA
        invalid_data_2 = {
            "Date": "09-06-2026",
            "RA": "abc"
        }
        
        extractor = FieldExtractor("")
        self.assertFalse(extractor.validate_fields(invalid_data_1))
        self.assertFalse(extractor.validate_fields(invalid_data_2))


if __name__ == '__main__':
    unittest.main()
