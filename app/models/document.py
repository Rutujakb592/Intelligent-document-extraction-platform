"""
document.py  (models)
---------------------
SQLAlchemy ORM model for storing extracted document data.
Each row in the 'documents' table represents one processed document.
Uses SQLAlchemy Column types to define the DB schema.
"""

from datetime import datetime                        # Python standard datetime
from sqlalchemy import Column, Integer, String, Text, DateTime  # SQLAlchemy column types
from sqlalchemy import Enum as SAEnum               # SQLAlchemy Enum for doc type
import enum                                         # Python enum for document type choices

from app.database.connection import Base            # base class all models inherit from


# ── Document Type Enum ────────────────────────────────────────────────────────
class DocumentType(str, enum.Enum):
    """
    Allowed document types the platform can process.
    Using str+enum allows JSON serialization without extra steps.
    """
    AADHAAR  = "aadhaar"    # Aadhaar Card
    DRIVING  = "driving"    # Driving Licence
    PASSPORT = "passport"   # Passport
    INVOICE  = "invoice"    # Invoice


# ── ORM Model ─────────────────────────────────────────────────────────────────
class Document(Base):
    """
    Represents a single processed document stored in the database.
    Maps to the 'documents' table in PostgreSQL / SQLite.
    """

    __tablename__ = "documents"     # DB table name

    # Primary key — auto-incremented integer ID
    id = Column(Integer, primary_key=True, index=True)

    # Original uploaded file name (e.g., "aadhaar_scan.png")
    filename = Column(String(255), nullable=False)

    # Type of document (aadhaar / driving / passport / invoice)
    document_type = Column(
        SAEnum(DocumentType),       # stores one of the enum values
        nullable=False
    )

    # Raw text extracted by OCR (Tesseract output)
    raw_text = Column(Text, nullable=True)

    # JSON string of key-value fields extracted by LLM
    # e.g. '{"name": "John Doe", "dob": "01-01-1990"}'
    extracted_data = Column(Text, nullable=True)

    # Processing status: "pending" | "completed" | "failed"
    status = Column(String(50), default="pending")

    # Timestamp when this record was created
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<Document id={self.id} type={self.document_type} status={self.status}>"
