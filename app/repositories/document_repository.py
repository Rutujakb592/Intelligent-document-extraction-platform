"""
document_repository.py
-----------------------
Database access layer for Document records.
All database read/write operations go here — routes and services never touch DB directly.

Design Pattern: Repository — abstracts data storage behind clean methods.
SOLID — Single Responsibility: This class only does DB operations.
"""

import json                                     # json: encode/decode extracted_data field
from typing import List, Optional               # type hints

from sqlalchemy.orm import Session              # SQLAlchemy session for DB operations

from app.models.document import Document        # ORM model for the documents table
from app.logger.logger import logger            # loguru logger


class DocumentRepository:
    """
    Provides simple CRUD methods for the Document table.
    Accepts a SQLAlchemy Session injected per request.
    """

    def __init__(self, db: Session):
        """
        Store the DB session for use in all methods.

        Args:
            db: an active SQLAlchemy Session (injected by FastAPI Depends).
        """
        self.db = db    # session used for all queries in this request

    def create(
        self,
        filename: str,
        document_type: str,
        raw_text: str,
        extracted_data: dict,
        status: str = "completed"
    ) -> Document:
        """
        Save a new document record to the database.

        Args:
            filename:       Original filename of the uploaded file.
            document_type:  Type of document (aadhaar, driving, etc.)
            raw_text:       OCR-extracted text string.
            extracted_data: Dictionary of field → value pairs.
            status:         Processing status string.

        Returns:
            The newly created Document ORM object (with its auto-generated id).
        """
        logger.info(f"Saving document to DB: {filename} ({document_type})")

        # Create the ORM object — not saved to DB yet
        document = Document(
            filename=filename,
            document_type=document_type,
            raw_text=raw_text,
            # Store extracted_data as a JSON string in the Text column
            extracted_data=json.dumps(extracted_data),
            status=status,
        )

        self.db.add(document)       # queue the insert
        self.db.commit()            # execute the INSERT and commit transaction
        self.db.refresh(document)   # reload to get the auto-generated id and defaults

        logger.info(f"Document saved with id={document.id}")
        return document

    def get_by_id(self, document_id: int) -> Optional[Document]:
        """
        Fetch a single document by its primary key.

        Args:
            document_id: The integer ID of the document.

        Returns:
            The Document object, or None if not found.
        """
        logger.info(f"Fetching document id={document_id} from DB")
        # SQLAlchemy query: SELECT * FROM documents WHERE id = document_id LIMIT 1
        return self.db.query(Document).filter(Document.id == document_id).first()

    def get_all(self, limit: int = 50) -> List[Document]:
        """
        Fetch the most recent documents from the database.

        Args:
            limit: Maximum number of records to return (default 50).

        Returns:
            List of Document objects ordered by newest first.
        """
        logger.info(f"Fetching all documents (limit={limit})")
        return (
            self.db.query(Document)
            .order_by(Document.created_at.desc())   # newest first
            .limit(limit)
            .all()
        )
