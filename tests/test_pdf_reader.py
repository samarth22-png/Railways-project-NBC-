"""
Unit Tests for PDF Reader.

Tests:
- Identification of digital PDFs.
- Mock/Identification of scanned PDFs.
- Direct text extraction on native PDFs.
"""

import unittest
from unittest.mock import patch, MagicMock
from src.pdf_reader import PDFReader


class TestPDFReader(unittest.TestCase):
    """
    TestCase classes checking correct extraction of digital text.
    """

    def test_is_scanned_pdf_positive(self):
        """
        Verify that a scanned (image-only) PDF returns True for is_scanned_pdf().
        """
        # Mock pdfplumber to return no selectable text (empty text)
        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "   \n  "  # Trivial text
            mock_pdf.pages = [mock_page]
            mock_open.return_value.__enter__.return_value = mock_pdf
            
            reader = PDFReader("dummy_scanned.pdf")
            self.assertTrue(reader.is_scanned_pdf())

    def test_is_scanned_pdf_negative(self):
        """
        Verify that a digital PDF returns False for is_scanned_pdf().
        """
        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "Modified Profile\nRa 0.3161"
            mock_pdf.pages = [mock_page]
            mock_open.return_value.__enter__.return_value = mock_pdf
            
            reader = PDFReader("dummy_digital.pdf")
            self.assertFalse(reader.is_scanned_pdf())

    def test_extract_text_native(self):
        """
        Verify that text is extracted correctly from digital PDF documents.
        """
        with patch('pdfplumber.open') as mock_open:
            mock_pdf = MagicMock()
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "Modified Profile\nRa 0.3161"
            mock_pdf.pages = [mock_page]
            mock_open.return_value.__enter__.return_value = mock_pdf
            
            reader = PDFReader("dummy_digital.pdf")
            text = reader.extract_text()
            self.assertIsNotNone(text)
            self.assertIn("Modified Profile", text)
            self.assertIn("Ra 0.3161", text)


if __name__ == '__main__':
    unittest.main()
