"""
PDF Reader Module.

Responsibility:
- Extract digital/native text directly from PDFs.
- Verify whether the PDF contains readable text characters (digital PDF) or if it is purely image-based (scanned PDF).
"""

import pdfplumber


class PDFReader:
    """
    Extracts text from PDF documents and identifies digital/scanned types.
    """

    def __init__(self, file_path: str):
        """
        Initialize the reader for a specific PDF file.
        
        Args:
            file_path (str): Path to the PDF file.
        """
        self.file_path = file_path

    def is_scanned_pdf(self) -> bool:
        """
        Checks if the PDF is scanned (does not contain selectable text).
        
        Returns:
            bool: True if scanned, False if digital text is found.
        """
        with pdfplumber.open(self.file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                # If any page contains non-trivial text, it's digital
                if text and len(text.strip()) > 20:
                    return False
        return True

    def extract_text(self) -> str:
        """
        Extract native text content from the PDF file.
        
        Returns:
            str: Extracted text contents.
        """
        text = ""
        with pdfplumber.open(self.file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- PAGE {page_num} ---\n"
                    text += page_text + "\n"
        return text
