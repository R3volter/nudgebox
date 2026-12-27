"""Document routes."""

import os
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, Tag, document_tags
from app.schemas import (
    DocumentSchema, DocumentCreate, DocumentUpdate,
    DocumentWithExtractedData, TagCreate, TagSchema
)
from app.config import settings
from app.utils.file_utils import (
    generate_unique_filename, validate_file_type,
    ensure_directory_exists, sanitize_filename
)
from app.services.document_service import DocumentProcessor
from app.services.activity_service import ActivityLogger

router = APIRouter(prefix="/api/documents", tags=["documents"])

# Initialize document processor
doc_processor = DocumentProcessor()


@router.post("/upload", response_model=DocumentWithExtractedData)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and process a document."""
    # Validate file type
    is_valid, error_msg = validate_file_type(file.filename, settings.allowed_extensions_list)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    # Ensure upload directory exists
    ensure_directory_exists(settings.upload_path)

    # Generate unique filename
    unique_filename = generate_unique_filename(file.filename)
    file_path = settings.upload_path / unique_filename

    # Read and validate file size
    content = await file.read()
    if len(content) > settings.max_upload_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.max_upload_size / 1024 / 1024} MB"
        )

    # Save file
    with open(file_path, "wb") as f:
        f.write(content)

    # Get file info
    file_ext = Path(file.filename).suffix.lstrip('.').lower()

    # Create document record
    document = Document(
        filename=unique_filename,
        original_filename=sanitize_filename(file.filename),
        file_path=str(file_path),
        file_size=len(content),
        file_type=file_ext,
        mime_type=file.content_type
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    # Process document
    try:
        processed_data = doc_processor.process_document(file_path, file_ext)

        # Update document with extracted data
        document.extracted_text = processed_data.get("extracted_text")
        db.commit()
        db.refresh(document)
    except Exception as e:
        processed_data = {
            "extracted_text": f"Processing error: {str(e)}",
            "suggested_category": None,
            "detected_dates": [],
            "detected_amounts": []
        }

    # Log activity
    ActivityLogger.log_document_upload(db, document.id, document.original_filename)

    # Build response with extracted data
    response_data = DocumentSchema.model_validate(document).model_dump()
    response_data.update({
        "suggested_category": processed_data.get("suggested_category"),
        "detected_dates": processed_data.get("detected_dates", []),
        "detected_amounts": processed_data.get("detected_amounts", [])
    })

    return response_data


@router.get("/", response_model=List[DocumentSchema])
def list_documents(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all documents with optional filtering."""
    query = db.query(Document)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Document.title.like(search_term)) |
            (Document.original_filename.like(search_term)) |
            (Document.description.like(search_term)) |
            (Document.extracted_text.like(search_term))
        )

    if category:
        query = query.filter(Document.category == category)

    query = query.order_by(Document.upload_date.desc())
    documents = query.offset(skip).limit(limit).all()

    return documents


@router.get("/{document_id}", response_model=DocumentSchema)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.put("/{document_id}", response_model=DocumentSchema)
def update_document(
    document_id: int,
    document_update: DocumentUpdate,
    db: Session = Depends(get_db)
):
    """Update document metadata."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Update fields
    update_data = document_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(document, field, value)

    db.commit()
    db.refresh(document)

    return document


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete physical file
    file_path = Path(document.file_path)
    if file_path.exists():
        try:
            os.remove(file_path)
        except Exception as e:
            # Log but don't fail if file deletion fails
            print(f"Warning: Could not delete file {file_path}: {e}")

    # Log before deletion
    ActivityLogger.log_document_delete(db, document.id, document.original_filename)

    # Delete database record
    db.delete(document)
    db.commit()

    return {"message": "Document deleted successfully"}


@router.post("/{document_id}/tags/{tag_id}")
def add_tag_to_document(document_id: int, tag_id: int, db: Session = Depends(get_db)):
    """Add a tag to a document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    if tag not in document.tags:
        document.tags.append(tag)
        db.commit()

    return {"message": "Tag added successfully"}


@router.delete("/{document_id}/tags/{tag_id}")
def remove_tag_from_document(document_id: int, tag_id: int, db: Session = Depends(get_db)):
    """Remove a tag from a document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    if tag in document.tags:
        document.tags.remove(tag)
        db.commit()

    return {"message": "Tag removed successfully"}


@router.get("/download/{document_id}")
async def download_document(document_id: int, db: Session = Depends(get_db)):
    """Download a document file."""
    from fastapi.responses import FileResponse

    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = Path(document.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document file not found")

    return FileResponse(
        path=file_path,
        filename=document.original_filename,
        media_type=document.mime_type or "application/octet-stream"
    )
