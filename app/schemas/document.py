"""
document.py  (schemas)
----------------------
Pydantic schemas for request/response validation in FastAPI routes.
Pydantic automatically validates data types and raises clear errors.
These are separate from SQLAlchemy models (schemas = API shape, models = DB shape).
"""

from datetime import datetime                # for timestamp fields
from typing import Optional, Dict, Any       # type hints
from pydantic import BaseModel               # pydantic: data validation library


# ── Request Schema ────────────────────────────────────────────────────────────
class DocumentUploadRequest(BaseModel):
    """
    Data the client must send when requesting document extraction.
    Used to validate the document_type field in the upload form.
    """
    document_type: str          # one of: aadhaar, driving, passport, invoice


# ── Response Schemas ──────────────────────────────────────────────────────────
class DocumentResponse(BaseModel):
    """
    Shape of data returned to the client after processing a document.
    All fields map to the Document ORM model columns.
    """
    id: int                                  # database row ID
    filename: str                            # original uploaded filename
    document_type: str                       # type of document
    raw_text: Optional[str] = None           # OCR-extracted text (may be empty)
    extracted_data: Optional[str] = None     # JSON string of extracted key-value pairs
    status: str                              # processing status
    created_at: datetime                     # when the record was created

    class Config:
        """
        orm_mode=True allows Pydantic to read data from SQLAlchemy ORM objects
        directly instead of requiring plain dicts.
        """
        from_attributes = True              # pydantic v2 equivalent of orm_mode


class ExtractionResult(BaseModel):
    """
    Simplified response shown to user after extraction is complete.
    Contains only the fields useful for display.
    """
    document_id: int                         # ID of the saved document
    document_type: str                       # type of document processed
    fields: Dict[str, Any]                   # extracted key-value pairs
    status: str                              # "completed" or "failed"
    message: str = ""                        # optional human-readable message
