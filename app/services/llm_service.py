"""
llm_service.py
--------------
LLM (Large Language Model) service using OpenAI API.
Takes raw OCR text + field list → returns structured extracted fields as a dict.

SOLID — Single Responsibility: This class ONLY calls the LLM, nothing else.
"""

import json                                     # json: parse the LLM response
from typing import Dict, List, Any              # type hints

from openai import OpenAI                       # openai: official Python SDK for GPT

from app.config.settings import settings        # API key and model name from config
from app.logger.logger import logger            # loguru logger


class LLMService:
    """
    Uses OpenAI GPT to extract structured fields from raw OCR text.
    The prompt tells GPT exactly which fields to extract and to return JSON.
    """

    def __init__(self):
        """
        Initialize the OpenAI client using the API key from settings.
        The client is reused across all calls (no need to recreate it).
        """
        # Create the OpenAI client — it reads the API key automatically
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL      # e.g. "gpt-3.5-turbo"
        logger.info(f"LLMService initialized. Model: {self.model}")

    def extract_fields(
        self,
        raw_text: str,
        fields: List[str],
        document_type: str
    ) -> Dict[str, Any]:
        """
        Ask the LLM to extract specific fields from raw OCR text.

        Args:
            raw_text:      The text output from Tesseract OCR.
            fields:        List of field names to extract (from template).
            document_type: Type of document (for context in the prompt).

        Returns:
            A dictionary of field_name → extracted_value pairs.
            If a field is not found, its value will be null/None.

        Raises:
            RuntimeError: if the LLM call fails or returns invalid JSON.
        """
        # Build the list of fields as a readable string for the prompt
        fields_str = "\n".join(f"- {field}" for field in fields)

        # ── Prompt ────────────────────────────────────────────────────────────
        # We tell GPT to return ONLY a JSON object with no extra text.
        # This makes parsing the response reliable.
        prompt = f"""You are a document data extraction assistant.
Extract the following fields from this {document_type} document text.
Return ONLY a valid JSON object with the field names as keys.
If a field is not found, set its value to null.

Fields to extract:
{fields_str}

Document text:
{raw_text}

Return only JSON, no explanation."""

        try:
            logger.info(f"Calling LLM to extract {len(fields)} fields from {document_type}...")

            # Call the OpenAI Chat Completions API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    # system message: set the role/behavior of the assistant
                    {"role": "system", "content": "You extract structured data from documents. Always respond with valid JSON only."},
                    # user message: the actual extraction request
                    {"role": "user", "content": prompt},
                ],
                temperature=0,          # 0 = deterministic, no creativity (best for extraction)
                max_tokens=500,         # limit response length to avoid runaway costs
            )

            # Get the text content of the LLM response
            content = response.choices[0].message.content.strip()
            logger.info("LLM response received. Parsing JSON...")

            # Parse the JSON string into a Python dictionary
            extracted = json.loads(content)
            logger.info(f"LLM extracted {len(extracted)} fields successfully.")
            return extracted

        except json.JSONDecodeError as e:
            # LLM returned something that isn't valid JSON
            logger.error(f"LLM returned invalid JSON: {e}")
            raise RuntimeError(f"LLM returned invalid JSON: {e}") from e

        except Exception as e:
            # Any other error (network, API limit, etc.)
            logger.error(f"LLM API call failed: {e}")
            raise RuntimeError(f"LLM call failed: {e}") from e
