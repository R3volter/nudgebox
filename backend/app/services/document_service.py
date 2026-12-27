"""Document processing service."""

import re
import fitz  # PyMuPDF
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from PIL import Image
import pytesseract
from app.config import settings


class DocumentProcessor:
    """Service for processing and extracting data from documents."""

    def __init__(self):
        """Initialize document processor."""
        self.enable_ocr = settings.enable_ocr
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    def extract_text_from_pdf(self, file_path: Path) -> Tuple[str, bool]:
        """Extract text from PDF file.

        Returns:
            Tuple of (extracted_text, used_ocr)
        """
        try:
            doc = fitz.open(file_path)
            text = ""
            used_ocr = False

            for page in doc:
                page_text = page.get_text()
                text += page_text + "\n"

            doc.close()

            # If text is mostly empty, try OCR
            if len(text.strip()) < 100 and self.enable_ocr:
                try:
                    ocr_text = self._ocr_pdf(file_path)
                    if len(ocr_text) > len(text):
                        text = ocr_text
                        used_ocr = True
                except Exception:
                    pass  # OCR failed, use extracted text

            return text.strip(), used_ocr
        except Exception as e:
            return f"Error extracting PDF text: {str(e)}", False

    def extract_text_from_image(self, file_path: Path) -> str:
        """Extract text from image using OCR."""
        if not self.enable_ocr:
            return "OCR is disabled"

        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text.strip()
        except pytesseract.TesseractNotFoundError:
            return "Tesseract OCR not installed"
        except Exception as e:
            return f"Error extracting image text: {str(e)}"

    def _ocr_pdf(self, file_path: Path) -> str:
        """Perform OCR on PDF pages."""
        doc = fitz.open(file_path)
        text = ""

        for page_num in range(len(doc)):
            page = doc[page_num]
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            page_text = pytesseract.image_to_string(img)
            text += page_text + "\n"

        doc.close()
        return text.strip()

    def process_document(self, file_path: Path, file_type: str) -> Dict[str, any]:
        """Process document and extract all available information.

        Returns:
            Dictionary with extracted data
        """
        result = {
            "extracted_text": None,
            "used_ocr": False,
            "suggested_category": None,
            "detected_dates": [],
            "detected_amounts": []
        }

        # Extract text based on file type
        if file_type == "pdf":
            text, used_ocr = self.extract_text_from_pdf(file_path)
            result["extracted_text"] = text
            result["used_ocr"] = used_ocr
        elif file_type in ["png", "jpg", "jpeg"]:
            text = self.extract_text_from_image(file_path)
            result["extracted_text"] = text
            result["used_ocr"] = True

        # Analyze extracted text
        if result["extracted_text"]:
            result["suggested_category"] = self._classify_document(result["extracted_text"])
            result["detected_dates"] = self._extract_dates(result["extracted_text"])
            result["detected_amounts"] = self._extract_amounts(result["extracted_text"])

        return result

    def _classify_document(self, text: str) -> Optional[str]:
        """Classify document based on content."""
        text_lower = text.lower()

        # Simple rule-based classification
        categories = {
            "Invoice": ["invoice", "bill", "payment due", "total amount"],
            "Receipt": ["receipt", "purchased", "transaction", "paid"],
            "Contract": ["agreement", "contract", "terms and conditions", "party"],
            "Medical": ["patient", "diagnosis", "prescription", "medical", "doctor"],
            "Financial": ["bank", "account", "statement", "balance", "transaction"],
            "Legal": ["court", "legal", "attorney", "law", "jurisdiction"],
            "Tax": ["tax", "irs", "deduction", "taxable", "1040"],
            "Insurance": ["insurance", "policy", "coverage", "premium", "claim"],
            "Utility": ["utility", "electricity", "water", "gas", "service"],
        }

        scores = {}
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[category] = score

        if scores:
            return max(scores, key=scores.get)

        return None

    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from text."""
        # Common date patterns
        patterns = [
            r'\d{1,2}/\d{1,2}/\d{2,4}',  # MM/DD/YYYY or DD/MM/YYYY
            r'\d{1,2}-\d{1,2}-\d{2,4}',  # MM-DD-YYYY
            r'\d{4}-\d{1,2}-\d{1,2}',    # YYYY-MM-DD
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}',  # Month DD, YYYY
            r'\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}',    # DD Month YYYY
        ]

        dates = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)

        # Return unique dates, limited to first 10
        return list(set(dates))[:10]

    def _extract_amounts(self, text: str) -> List[str]:
        """Extract monetary amounts from text."""
        # Match currency amounts
        patterns = [
            r'\$\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
            r'(?:USD|EUR|GBP)\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # USD 1234.56
            r'\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s?(?:USD|EUR|GBP)',  # 1234.56 USD
        ]

        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            amounts.extend(matches)

        # Return unique amounts, limited to first 10
        return list(set(amounts))[:10]
