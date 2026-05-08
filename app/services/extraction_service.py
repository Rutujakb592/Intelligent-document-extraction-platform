"""
extraction_service.py
---------------------
Orchestrates the full document extraction pipeline:
  1. Run OCR to get raw text
  2. Look up field template for the document type
  3. Call LLM to extract structured fields from the text
  4. Return the result

Design Pattern: Facade — hides the complexity of OCR + LLM behind one simple method.
SOLID — Single Responsibility: This service only coordinates; it doesn't do OCR or LLM work itself.
"""

import json                                         # json: serialize extracted fields to string
from typing import Dict, Any                        # type hints

from app.services.ocr_service import OCRService     # OCR: reads text from image
from app.services.llm_service import LLMService     # LLM: extracts fields from text
from app.templates.document_templates import get_template  # template: which fields to extract
from app.logger.logger import logger                # loguru logger


class ExtractionService:
    """
    High-level service that combines OCR + LLM to extract fields from a document.
    Called by the API route handler.
    """

    def __init__(self, ocr_service: OCRService, llm_service: LLMService):
        """
        Inject OCRService and LLMService via constructor (Dependency Injection).
        This makes the class easy to test by swapping services with mocks.

        Args:
            ocr_service: an OCRService instance
            llm_service: an LLMService instance
        """
        self.ocr = ocr_service      # store injected OCR service
        self.llm = llm_service      # store injected LLM service
        logger.info("ExtractionService initialized.")

    def process_document(
        self,
        image_path: str,
        document_type: str
    ) -> Dict[str, Any]:
        """
        Full pipeline: image → OCR text → LLM extraction → dict of fields.

        Args:
            image_path:    Path to the uploaded image file.
            document_type: Type of document ('aadhaar', 'driving', etc.)

        Returns:
            A dict with:
              - "raw_text":       the OCR output string
              - "extracted_data": dict of extracted field → value
              - "status":         "completed" or "failed"

        Raises:
            Exception: propagates any error from OCR or LLM with logging.
        """
        logger.info(f"Starting extraction pipeline for '{document_type}' document: {image_path}")

        # ── Step 1: OCR ───────────────────────────────────────────────────────
        # Read raw text from the image using Tesseract
        raw_text = self.ocr.extract_text(image_path)

        if not raw_text:
            # If OCR produced nothing, log a warning but continue
            logger.warning("OCR returned empty text. LLM may not extract useful data.")

        # ── Step 2: Get field template ────────────────────────────────────────
        # Look up which fields to extract for this document type
        fields = get_template(document_type)
        logger.info(f"Using template with {len(fields)} fields: {fields}")

        # ── Step 3: LLM extraction ────────────────────────────────────────────
        # Ask the LLM to find each field in the raw text
        extracted_data = self.llm.extract_fields(raw_text, fields, document_type)

        logger.info(f"Extraction pipeline complete. Fields extracted: {list(extracted_data.keys())}")

        # ── Return combined result ────────────────────────────────────────────
        return {
            "raw_text": raw_text,                       # raw OCR text
            "extracted_data": extracted_data,            # dict of field values
            "status": "completed",                       # mark as success
        }
