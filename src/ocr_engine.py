"""
OCR Engine Module.

Responsibility:
- Convert scanned PDF pages to high-resolution images.
- Use OCR (Optical Character Recognition) via Tesseract OCR or PaddleOCR to extract text.
"""

from typing import Any, Dict, List
import os
import pdfplumber
import pytesseract
from PIL import Image
import numpy as np


class OCREngine:
    """
    Applies OCR to images or scanned documents to retrieve raw text.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the OCR engine with configurations.
        
        Args:
            config (Dict[str, Any]): Settings dictionary for OCR.
        """
        self.config = config
        
        # Configure Tesseract path if provided in config
        tesseract_cmd = config.get("ocr", {}).get("tesseract_cmd")
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def convert_pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert pages of a PDF to PIL Image objects using pdfplumber's rendering engine.
        
        Args:
            pdf_path (str): Path to the scanned PDF.
            
        Returns:
            List[Image.Image]: List of PIL Image objects.
        """
        images = []
        dpi = self.config.get("ocr", {}).get("dpi", 300)
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                # Render page to image using high resolution
                page_img = page.to_image(resolution=dpi)
                images.append(page_img.original)
                
        return images

    def extract_text_from_images(self, images: List[Image.Image]) -> str:
        """
        Perform OCR on image list and consolidate the extracted text.
        
        Args:
            images (List[Image.Image]): List of image objects.
            
        Returns:
            str: Consolidated text extracted via OCR.
        """
        full_text = ""
        lang = self.config.get("ocr", {}).get("lang", "eng")
        ocr_engine_type = self.config.get("ocr", {}).get("engine", "tesseract").lower()

        # Initialize PaddleOCR if selected
        paddle_ocr_instance = None
        if ocr_engine_type == "paddleocr":
            try:
                from paddleocr import PaddleOCR
                paddle_ocr_instance = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
            except Exception as e:
                print(f"Error loading PaddleOCR: {e}. Falling back to Tesseract.")
                ocr_engine_type = "tesseract"

        for idx, img in enumerate(images, start=1):
            text = ""
            if ocr_engine_type == "paddleocr" and paddle_ocr_instance:
                try:
                    img_np = np.array(img.convert("RGB"))
                    result = paddle_ocr_instance.ocr(img_np, cls=True)
                    if result and result[0]:
                        text = "\n".join([line[1][0] for line in result[0] if line])
                except Exception as e:
                    print(f"PaddleOCR failed on page {idx}: {e}. Falling back to Tesseract.")
                    ocr_engine_type = "tesseract"

            if ocr_engine_type == "tesseract" or not text:
                try:
                    text = pytesseract.image_to_string(img, lang=lang)
                except Exception as e:
                    # Final fallback using PaddleOCR if Tesseract fails and we haven't tried it
                    if ocr_engine_type != "paddleocr":
                        try:
                            from paddleocr import PaddleOCR
                            paddle_ocr_instance = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
                            img_np = np.array(img.convert("RGB"))
                            result = paddle_ocr_instance.ocr(img_np, cls=True)
                            if result and result[0]:
                                text = "\n".join([line[1][0] for line in result[0] if line])
                        except Exception as ocr_err:
                            raise RuntimeError(f"OCR failed for both Tesseract and PaddleOCR: {e} | {ocr_err}")
                    else:
                        raise e

            full_text += f"\n--- PAGE {idx} ---\n"
            full_text += text + "\n"
            
        return full_text
