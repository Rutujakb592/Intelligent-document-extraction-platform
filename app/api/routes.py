"""
routes.py
---------
FastAPI route handlers for the Document Extraction API.
Each route handles one HTTP endpoint.

Routes:
  POST /extract  — Upload a document image and extract fields
  GET  /documents — List all extracted documents
  GET  /documents/{id} — Get one document by ID
"""

import os                                               # os: file system operations
import shutil                                           # shutil: save uploaded file to disk

from fastapi import APIRouter, Depends, File, Form      # FastAPI tools
from fastapi import HTTPException, UploadFile, status   # FastAPI exceptions and status codes
from sqlalchemy.orm import Session                      # SQLAlchemy DB session

from app.database.connection import get_db              # FastAPI dependency for DB session
from app.repositories.document_repository import DocumentRepository  # DB operations
from app.services.ocr_service import OCRService         # OCR text extraction
from app.services.llm_service import LLMService         # LLM field extraction
from app.services.extraction_service import ExtractionService  # pipeline orchestrator
from app.schemas.document import DocumentResponse, ExtractionResult  # response schemas
from app.config.settings import settings                # app settings
from app.logger.logger import logger                    # loguru logger

import json                                             # json: decode stored extracted_data


# ── Router ────────────────────────────────────────────────────────────────────
# APIRouter groups related routes; mounted in main.py with a prefix
router = APIRouter(
    prefix="/api",          # all routes here start with /api
    tags=["documents"],     # group shown in FastAPI /docs UI
)


# ── Shared service instances ──────────────────────────────────────────────────
# Created once and reused across requests (not per-request, stateless services)
ocr_service = OCRService()
llm_service = LLMService()
extraction_service = ExtractionService(ocr_service, llm_service)


# ── POST /api/extract ─────────────────────────────────────────────────────────
@router.post("/extract", response_model=ExtractionResult, status_code=status.HTTP_200_OK)
async def extract_document(
    file: UploadFile = File(...),           # uploaded image file from form data
    document_type: str = Form(...),         # document type string from form data
    db: Session = Depends(get_db),          # DB session injected by FastAPI
):
    """
    Upload a document image and extract structured fields from it.

    - **file**: image file (JPG, PNG, etc.)
    - **document_type**: one of aadhaar | driving | passport | invoice
    """
    logger.info(f"Received upload: {file.filename} | type: {document_type}")

    # ── Validate document type ────────────────────────────────────────────────
    allowed_types = ["aadhaar", "driving", "passport", "invoice"]
    if document_type.lower() not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document_type. Must be one of: {allowed_types}"
        )

    # ── Save uploaded file to disk ────────────────────────────────────────────
    # Create the uploads directory if it doesn't exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Build the full save path
    save_path = os.path.join(settings.UPLOAD_DIR, file.filename)

    # Write file content to disk using shutil
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)   # copy uploaded bytes to file

    logger.info(f"File saved to: {save_path}")

    # ── Run extraction pipeline ───────────────────────────────────────────────
    try:
        result = extraction_service.process_document(save_path, document_type)
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Extraction failed: {str(e)}"
        )

    # ── Save result to database ───────────────────────────────────────────────
    repo = DocumentRepository(db)
    document = repo.create(
        filename=file.filename,
        document_type=document_type,
        raw_text=result["raw_text"],
        extracted_data=result["extracted_data"],
        status=result["status"],
    )

    logger.info(f"Extraction complete. Document id={document.id}")

    # ── Return response ───────────────────────────────────────────────────────
    return ExtractionResult(
        document_id=document.id,
        document_type=document_type,
        fields=result["extracted_data"],
        status=result["status"],
        message="Document processed successfully.",
    )


# ── GET /api/documents ────────────────────────────────────────────────────────
@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    """
    Return a list of all processed documents (newest first, max 50).
    """
    repo = DocumentRepository(db)
    documents = repo.get_all(limit=50)
    logger.info(f"Returning {len(documents)} documents.")
    return documents


# ── GET /api/documents/{id} ───────────────────────────────────────────────────
@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    Return one document by its integer ID.
    Returns 404 if the document does not exist.
    """
    repo = DocumentRepository(db)
    document = repo.get_by_id(document_id)

    if not document:
        # Raise a 404 so the client gets a clear "not found" response
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with id={document_id} not found."
        )

    return document
