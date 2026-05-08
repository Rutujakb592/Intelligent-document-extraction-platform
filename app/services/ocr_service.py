"""
ocr_service.py
--------------
OCR (Optical Character Recognition) service using Tesseract via pytesseract.
Responsible for reading text from uploaded image files.

SOLID — Single Responsibility: This class ONLY does OCR, nothing else.
"""

from pathlib import Path                        # Path: clean cross-platform file paths
import pytesseract                              # pytesseract: Python wrapper for Tesseract OCR
from PIL import Image                           # Pillow: open and process images

from app.config.settings import settings        # read Tesseract path from config
from app.logger.logger import logger            # loguru logger


class OCRService:
    """
    Wraps Tesseract OCR to extract raw text from image files.
    One method: extract_text(image_path) -> str
    """

    def __init__(self):
        """
        Set the path to the Tesseract executable.
        The path comes from settings.py (TESSERACT_CMD).
        """
        # Tell pytesseract where tesseract.exe is installed
        pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
        logger.info(f"OCRService initialized. Tesseract path: {settings.TESSERACT_CMD}")

    def extract_text(self, image_path: str) -> str:
        """
        Extract raw text from an image file using Tesseract OCR.

        Args:
            image_path: full path to the image file (JPG, PNG, etc.)

        Returns:
            Extracted text as a plain string.

        Raises:
            FileNotFoundError: if the image file does not exist.
            RuntimeError: if Tesseract fails to process the image.
        """
        path = Path(image_path)

        # Check the file actually exists before trying to open it
        if not path.exists():
            logger.error(f"Image file not found: {image_path}")
            raise FileNotFoundError(f"Image file not found: {image_path}")

        try:
            logger.info(f"Running OCR on file: {path.name}")

            # Open image with Pillow (PIL) — supports JPG, PNG, BMP, TIFF
            image = Image.open(path)

            # Run Tesseract OCR — returns a plain text string
            # lang="eng" means use English language model
            raw_text = pytesseract.image_to_string(image, lang="eng")

            logger.info(f"OCR complete. Extracted {len(raw_text)} characters.")
            return raw_text.strip()   # remove leading/trailing whitespace

        except Exception as e:
            # Log the error and re-raise with a clear message
            logger.error(f"OCR failed for {path.name}: {e}")
            raise RuntimeError(f"OCR processing failed: {e}") from e
