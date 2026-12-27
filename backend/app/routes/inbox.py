"""Inbox routes for managing message queue items."""

import logging
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from pydantic import ValidationError

from app.database import get_db
from app.models import InboxEntry
from app.schemas import InboxEntrySchema, InboxEntryCreate, InboxEntryUpdate
from app.services.activity_service import ActivityLogger

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/inbox", tags=["inbox"])


@router.post("/", response_model=InboxEntrySchema, status_code=status.HTTP_201_CREATED)
async def create_inbox_entry(
    entry: InboxEntryCreate,
    db: Session = Depends(get_db),
    skip_logging: bool = False
):
    """Add a new item to the inbox queue.
    
    Creates a new message item in the inbox for processing by workers or manual handling.
    Items are stored until they are processed, deleted, or archived.
    
    Args:
        entry: The inbox entry data to create.
        db: Database session.
        skip_logging: If True, skip activity logging (useful for bulk operations).
        
    Returns:
        The created inbox entry.
        
    Raises:
        HTTPException: If required fields are missing or duplicate detection fails.
    """
    try:
        # Create database model from schema
        db_entry = InboxEntry(
            title=entry.title,
            message=entry.message,
            source=entry.source or "unknown",
            priority=entry.priority or 5,
            status="pending"
        )
        
        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)
        
        if not skip_logging:
            ActivityLogger.log_inbox_entry(db, db_entry.id, db_entry.title)
        
        logger.info(f"Created inbox entry: {db_entry.title} (id={db_entry.id})")
        
        return InboxEntrySchema.model_validate(db_entry)
        
    except IntegrityError as e:
        db.rollback()
        error_msg = str(e).lower()
        if "duplicate" in error_msg or "unique" in error_msg:
            logger.warning(f"Duplicate entry prevented: {entry.title}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An item with this identifier already exists in the inbox"
            )
        logger.error(f"Integrity error creating inbox entry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database constraint violated: {str(e)}"
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"SQLAlchemy error creating inbox entry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while creating entry: {str(e)}"
        )
    except ValidationError as e:
        logger.error(f"Validation error creating inbox entry: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error creating inbox entry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create inbox entry: {str(e)}"
        )


@router.get("/", response_model=List[InboxEntrySchema])
async def list_inbox_entries(
    skip: int = 0,
    limit: int = 100,
    include_archived: bool = False,
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    priority_min: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List inbox entries with optional filtering.
    
    Returns a paginated list of inbox items with various filter options for finding specific messages.
    
    Args:
        skip: Number of records to skip for pagination.
        limit: Maximum number of records to return.
        include_archived: Include archived items in results (default False).
        search: Optional search term to filter by title or message content.
        status_filter: Filter by status (pending, processing, completed, error, archived).
        priority_min: Only return items with priority >= this value.
        db: Database session.
        
    Returns:
        Paginated list of inbox entries matching the criteria.
    """
    try:
        query = InboxEntry.select()
        
        # Apply filters
        if status_filter:
            query = query.where(InboxEntry.status == status_filter)
        
        if priority_min is not None:
            query = query.where(InboxEntry.priority >= priority_min)
        
        if not include_archived:
            query = query.where(InboxEntry.is_archived.is_(False))
        
        if search:
            search_pattern = f"%{search}%"
            query = (query
                .where(InboxEntry.title.ilike(search_pattern))
                .union(
                    query.where(InboxEntry.message.ilike(search_pattern))
                ).distinct())
        
        # Execute query with pagination
        total = db.execute(query).count()
        entries = db.execute(query.order_by(InboxEntry.created_at.desc()).offset(skip).limit(limit)).scalars()
        
        logger.info(f"Listed {min(len(entries), total)} inbox entries (skip={skip}, limit={limit})")
        
        return [InboxEntrySchema.model_validate(entry) for entry in entries]
        
    except SQLAlchemyError as e:
        logger.error(f"Database error listing inbox entries: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while listing entries: {str(e)}"
        )


@router.get("/{entry_id}", response_model=InboxEntrySchema)
async def get_inbox_entry(entry_id: int, db: Session = Depends(get_db)):
    """Get an inbox entry by ID.
    
    Retrieves complete information about a specific inbox item including metadata and message content.
    
    Args:
        entry_id: The unique identifier of the inbox entry.
        db: Database session.
        
    Returns:
        The inbox entry with all data.
        
    Raises:
        HTTPException: If the entry is not found.
    """
    try:
        db_entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
        
        if not db_entry:
            logger.warning(f"Inbox entry not found: {entry_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inbox entry with id '{entry_id}' not found"
            )
        
        return InboxEntrySchema.model_validate(db_entry)
        
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error retrieving inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while retrieving entry: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve inbox entry: {str(e)}"
        )


@router.put("/{entry_id}", response_model=InboxEntrySchema)
async def update_inbox_entry(
    entry_id: int,
    updates: InboxEntryUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing inbox entry.
    
    Updates only the provided fields, leaving others unchanged. Commonly used to change status or priority.
    
    Args:
        entry_id: The unique identifier of the inbox entry.
        updates: Partial update object with new field values.
        db: Database session.
        
    Returns:
        The updated inbox entry.
        
    Raises:
        HTTPException: If entry not found or update fails.
    """
    try:
        db_entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
        
        if not db_entry:
            logger.warning(f"Inbox entry not found for update: {entry_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inbox entry with id '{entry_id}' not found"
            )
        
        # Apply updates only to provided fields
        update_dict = updates.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            setattr(db_entry, field, value)
        
        db.commit()
        db.refresh(db_entry)
        
        logger.info(f"Updated inbox entry {entry_id}: {update_dict.keys()}")
        
        return InboxEntrySchema.model_validate(db_entry)
        
    except HTTPException:
        raise
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error updating inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot update entry due to database constraints: {str(e)}"
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"SQLAlchemy error updating inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while updating entry: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error updating inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update inbox entry: {str(e)}"
        )


@router.patch("/{entry_id}/mark-processed", response_model=InboxEntrySchema)
async def mark_as_processed(
    entry_id: int,
    db: Session = Depends(get_db)
):
    """Mark an inbox entry as processed.
    
    Updates the status to 'completed' and clears pending data. Optionally sets completion timestamp.
    
    Args:
        entry_id: The unique identifier of the inbox entry.
        db: Database session.
        
    Returns:
        The updated entry with completed status.
        
    Raises:
        HTTPException: If entry not found or already processed.
    """
    try:
        db_entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
        
        if not db_entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inbox entry with id '{entry_id}' not found"
            )
        
        # Only allow marking as processed if currently pending or processing
        if db_entry.status in ["completed", "error", "archived"]:
            logger.warning(f"Cannot mark {entry_id} as processed (current status: {db_entry.status})")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Entry '{entry_id}' cannot be marked as processed. Current status: {db_entry.status}"
            )
        
        db_entry.status = "completed"
        db_entry.processed_at = datetime.utcnow()
        db.commit()
        db.refresh(db_entry)
        
        ActivityLogger.log_inbox_status_change(
            db, entry_id, "pending", "completed", "Marked as processed manually"
        )
        
        logger.info(f"Marked inbox entry {entry_id} as completed")
        
        return InboxEntrySchema.model_validate(db_entry)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error marking inbox entry {entry_id} as processed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark entry as processed: {str(e)}"
        )


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_inbox_entry(
    entry_id: int,
    db: Session = Depends(get_db)
):
    """Delete an inbox entry.
    
    Removes the entry from the inbox. Can be used to clear processed items or handle errors.
    
    Args:
        entry_id: The unique identifier of the inbox entry.
        db: Database session.
        
    Returns:
        204 No Content on success.
        
    Raises:
        HTTPException: If entry not found or deletion fails.
    """
    try:
        db_entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
        
        if not db_entry:
            logger.warning(f"Inbox entry not found for deletion: {entry_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inbox entry with id '{entry_id}' not found"
            )
        
        # Only allow deletion if entry is archived or completed
        if db_entry.status not in ["archived", "completed"]:
            logger.warning(f"Attempting to delete active entry {entry_id} (status: {db_entry.status})")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete entry with status '{db_entry.status}'. Mark as archived first."
            )
        
        db.delete(db_entry)
        db.commit()
        
        logger.info(f"Deleted inbox entry: {entry_id} ({db_entry.title})")
        
        return None
        
    except HTTPException:
        raise
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error deleting inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot delete entry due to database constraints: {str(e)}"
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"SQLAlchemy error deleting inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error while deleting entry: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error deleting inbox entry {entry_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete inbox entry: {str(e)}"
        )

    query = db.query(InboxEntry)

    if not include_archived:
        query = query.filter(InboxEntry.is_archived == False)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (InboxEntry.title.like(search_term)) |
            (InboxEntry.content.like(search_term))
        )

    query = query.order_by(InboxEntry.created_date.desc())
    entries = query.offset(skip).limit(limit).all()

    return entries


@router.get("/{entry_id}", response_model=InboxEntrySchema)
def get_inbox_entry(entry_id: int, db: Session = Depends(get_db)):
    """Get a specific inbox entry."""
    entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Inbox entry not found")
    return entry


@router.put("/{entry_id}", response_model=InboxEntrySchema)
def update_inbox_entry(
    entry_id: int,
    entry_update: InboxEntryUpdate,
    db: Session = Depends(get_db)
):
    """Update an inbox entry."""
    entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Inbox entry not found")

    update_data = entry_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entry, field, value)

    db.commit()
    db.refresh(entry)

    return entry


@router.delete("/{entry_id}")
def delete_inbox_entry(entry_id: int, db: Session = Depends(get_db)):
    """Delete an inbox entry."""
    entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Inbox entry not found")

    db.delete(entry)
    db.commit()

    return {"message": "Inbox entry deleted successfully"}


@router.post("/{entry_id}/archive")
def archive_inbox_entry(entry_id: int, db: Session = Depends(get_db)):
    """Archive an inbox entry."""
    entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Inbox entry not found")

    entry.is_archived = True
    db.commit()

    return {"message": "Inbox entry archived successfully"}


@router.post("/{entry_id}/unarchive")
def unarchive_inbox_entry(entry_id: int, db: Session = Depends(get_db)):
    """Unarchive an inbox entry."""
    entry = db.query(InboxEntry).filter(InboxEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Inbox entry not found")

    entry.is_archived = False
    db.commit()

    return {"message": "Inbox entry unarchived successfully"}
