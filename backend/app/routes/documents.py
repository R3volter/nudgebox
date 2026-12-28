"""Document routes for managing uploaded documents with OCR extraction."""

import logging
import os
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from pydantic import ValidationError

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

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/documents", tags=["documents"])

# Initialize document processor
doc_processor = DocumentProcessor()


@router.post("/upload", response_model=DocumentWithExtractedData, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and process a document with OCR extraction.
    
    Accepts PDF, images (PNG, JPG, BMP) and text files for OCR processing.
    Documents are stored in the upload directory and metadata is saved to the database.
    
    Args:
        file: The uploaded document file.
        db: Database session.
        
    Returns:
        The created document with extracted data from OCR.
        
    Raises:
        HTTPException: If file type is invalid or upload fails.
        
    Example:
        POST /api/documents/upload
        Content-Type: multipart/form-data
        File: resume.pdf
    """
    try:
        # Validate file type
        allowed_extensions = settings.ALLOWED_FILE_EXTENSIONS
        file_extension = Path(file.filename).suffix.lower()
        
        if not validate_file_type(file_extension, allowed_extensions):
            logger.warning(f"Invalid file type rejected: {file.filename}")
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"File type '{file_extension}' not allowed. Allowed extensions: {', '.join(allowed_extensions)}"
            )
        
        # Generate unique filename and save file
        unique_filename = generate_unique_filename(file.filename)
        try:
            saved_path = ensure_directory_exists(settings.UPLOAD_DIR)
            
            # Write file to upload directory with proper permissions
            file_path = Path(saved_path) / unique_filename
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
                
        except IOError as e:
            logger.error(f"Failed to save uploaded file {file.filename}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process uploaded file: {str(e)}"
            )
        
        # Extract document data using OCR processor
        try:
            extracted_data = doc_processor.process_file(file)
        except Exception as e:
            logger.error(f"OCR processing failed for {file.filename}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process document content: {str(e)}"
            )
        
        # Create database record
        db_document = Document(
            title=extracted_data.get("title", Path(file.filename).stem),
            file_path=str(file_path),
            mime_type=file.content_type or "application/octet-stream",
            file_size=len(content),
            extracted_data=extracted_data,
            tags=[]  # Tags can be added later
        )
        
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        logger.info(f"Document uploaded and processed: {unique_filename}")
        
        # Convert to schema response
        return DocumentWithExtractedData.model_validate(db_document)
        
    except ValidationError as e:
        logger.error(f"Validation error during upload: {e}")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Database integrity error: {e}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Database conflict during upload: {str(e)}"
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"SQLAlchemy error during upload: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during upload: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentWithExtractedData)
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a document by ID.
    
    Retrieves complete document information including extracted data and tags.
    
    Args:
        document_id: The unique identifier of the document.
        db: Database session.
        
    Returns:
        Document with all associated data.
        
    Raises:
        HTTPException: If document not found.
    """
    try:
        db_document = db.query(Document).filter(Document.id == document_id).first()
        
        if not db_document:
            logger.warning(f"Document not found: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with id '{document_id}' not found"
            )
        
        return DocumentWithExtractedData.model_validate(db_document)
        
    except Exception as e:
        logger.error(f"Error retrieving document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve document: {str(e)}"
        )


@router.get("/", response_model=List[DocumentWithExtractedData])
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List documents with optional search.
    
    Returns paginated list of documents with optional text search in title or content.
    
    Args:
        skip: Number of records to skip for pagination.
        limit: Maximum number of records to return.
        search: Optional search term to filter documents.
        db: Database session.
        
    Returns:
        List of documents matching the criteria.
    """
    try:
        query = Document.select()
        
        # Apply search filter if provided
        if search:
            search_pattern = f"%{search}%"
            query = (query
                .where(Document.title.ilike(search_pattern))
                .union(
                    Tag.select().join(document_tags).join(Document)
                    .where(document_tags.c.text.ilike(search_pattern))
                ).distinct())
        
        total = db.query(Document).count()
        documents = db.execute(query.offset(skip).limit(limit)).scalars()
        
        logger.info(f"Listed {len(documents)} documents (skip={skip}, limit={limit})")
        
        return [DocumentWithExtractedData.model_validate(doc) for doc in documents]
        
    except SQLAlchemyError as e:
        logger.error(f"Database error listing documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while listing documents: {str(e)}"
        )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document by ID.
    
    Permanently removes the document from the database and filesystem.
    
    Args:
        document_id: The unique identifier of the document to delete.
        db: Database session.
        
    Returns:
        204 No Content on success.
        
    Raises:
        HTTPException: If document not found or deletion fails.
    """
    try:
        db_document = db.query(Document).filter(Document.id == document_id).first()
        
        if not db_document:
            logger.warning(f"Document not found for deletion: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with id '{document_id}' not found"
            )
        
        # Delete file from filesystem
        if db_document.file_path and os.path.exists(db_document.file_path):
            try:
                os.remove(db_document.file_path)
                logger.info(f"Deleted document file: {db_document.file_path}")
            except OSError as e:
                logger.error(f"Failed to delete document file {db_document.file_path}: {e}")
        
        # Delete from database
        db.delete(db_document)
        db.commit()
        
        ActivityLogger.log_document_delete(db, document_id, db_document.title)
        
        return None
        
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error deleting document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot delete document due to database constraints: {str(e)}"
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"SQLAlchemy error deleting document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while deleting document: {str(e)}"
        )


@router.patch("/{document_id}", response_model=DocumentSchema)
async def update_document(
    document_id: int,
    updates: DocumentUpdate,
    db: Session = Depends(get_db)
):
    """Update a document's metadata.
    
    Updates only the provided fields, leaving others unchanged.
    
    Args:
        document_id: The unique identifier of the document to update.
        updates: Partial update object with new field values.
        db: Database session.
        
    Returns:
        The updated document.
        
    Raises:
        HTTPException: If document not found or update fails.
    """
    try:
        db_document = db.query(Document).filter(Document.id == document_id).first()
        
        if not db_document:
            logger.warning(f"Document not found for update: {document_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with id '{document_id}' not found"
            )
        
        # Apply updates only to provided fields
        update_dict = updates.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            setattr(db_document, field, value)
        
        db.commit()
        db.refresh(db_document)
        
        logger.info(f"Updated document {document_id}: {update_dict.keys()}")
        
        return DocumentSchema.model_validate(db_document)
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update document: {str(e)}"
        )


@router.get("/{document_id}/tags", response_model=List[TagSchema])
async def get_document_tags(document_id: int, db: Session = Depends(get_db)):
    """Get tags associated with a document.
    
    Args:
        document_id: The unique identifier of the document.
        db: Database session.
        
    Returns:
        List of tags for the document.
    """
    try:
        document_tags_obj = document_tags.join(Document).filter(
            document_tags.c.document_id == document_id,
            Document.id == document_id
        ).all()
        
        return [TagSchema.model_validate(tag) for tag in document_tags_obj]
        
    except Exception as e:
        logger.error(f"Error retrieving tags for document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve document tags: {str(e)}"
        )


@router.post("/{document_id}/tags", response_model=TagSchema)
async def add_document_tag(
    document_id: int,
    tag_data: TagCreate,
    db: Session = Depends(get_db)
):
    """Add a tag to a document.
    
    Args:
        document_id: The unique identifier of the document.
        tag_data: Tag data to create.
        db: Database session.
        
    Returns:
        The created tag association.
    """
    try:
        # Check if document exists
        db_document = db.query(Document).filter(Document.id == document_id).first()
        
        if not db_document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with id '{document_id}' not found"
            )
        
        # Create tag association
        new_tag = Tag(
            text=tag_data.text,
            color=tag_data.color,
        )
        
        db_tags_obj = document_tags(
            document_id=document_id,
            tag=new_tag
        )
        
        db.add(db_tags_obj)
        db.commit()
        db.refresh(db_tags_obj)
        
        logger.info(f"Added tag '{tag_data.text}' to document {document_id}")
        
        return TagSchema.model_validate(db_tags_obj.tag)
        
    except HTTPException:
        raise
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error adding tag to document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot add tag due to database constraints: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding tag to document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add tag: {str(e)}"
        )


@router.delete("/{document_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_document_tag(
    document_id: int,
    tag_id: int,
    db: Session = Depends(get_db)
):
    """Remove a tag from a document.
    
    Args:
        document_id: The unique identifier of the document.
        tag_id: The unique identifier of the tag to remove.
        db: Database session.
    """
    try:
        # Check if document exists
        db_document = db.query(Document).filter(Document.id == document_id).first()
        
        if not db_document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document with id '{document_id}' not found"
            )
        
        # Find and delete tag association
        tag_association = document_tags.join(Tag).filter(
            document_tags.c.document_id == document_id,
            Tag.id == tag_id,
            Document.id == document_id
        ).first()
        
        if not tag_association:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag association not found for document {document_id} and tag {tag_id}"
            )
        
        db.delete(tag_association)
        db.commit()
        
        logger.info(f"Removed tag {tag_id} from document {document_id}")
        
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error removing tag from document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove tag: {str(e)}"
        )

    # Validate file type using multiple methods for security
    is_valid, error_msg = validate_file_type(
        file.filename, 
        settings.allowed_extensions_list,
        allowed_mime_types=settings.allowed_mime_types.split(",")
    )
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
            detail=f"File too large. Maximum size: {settings.max_file_size_mb} MB"
        )

    # Validate image dimensions for image files
    if file_ext in ("png", "jpg", "jpeg"):
        try:
            from PIL import Image
            with Image.open(file_path) as img:
                width, height = img.size
                if width > settings.max_image_width or height > settings.max_image_height:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Image dimensions too large. Maximum {settings.max_image_width}x{settings.max_image_height}"
                    )
        except Exception as e:
            # If we can't read the image or it's not a valid image, reject it
            logger.warning(f"Could not validate image dimensions: {e}")
            raise HTTPException(
                status_code=400,
                detail="Invalid or corrupted image file"
            )

    # Validate file MIME type from actual content (strict validation)
    try:
        from app.utils.file_utils import validate_file_mime_type
        is_mime_valid, mime_error_msg = validate_file_mime_type(
            content, 
            settings.allowed_mime_types.split(",")
        )
        if not is_mime_valid:
            raise HTTPException(status_code=400, detail=mime_error_msg)
    except Exception as e:
        logger.warning(f"MIME type validation failed: {e}")
        # Continue to save file but log the issue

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
