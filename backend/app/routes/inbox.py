"""Inbox routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import InboxEntry
from app.schemas import InboxEntrySchema, InboxEntryCreate, InboxEntryUpdate
from app.services.activity_service import ActivityLogger

router = APIRouter(prefix="/api/inbox", tags=["inbox"])


@router.post("/", response_model=InboxEntrySchema)
def create_inbox_entry(entry: InboxEntryCreate, db: Session = Depends(get_db)):
    """Create a new inbox entry."""
    db_entry = InboxEntry(**entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)

    ActivityLogger.log_inbox_entry(db, db_entry.id, db_entry.title)

    return db_entry


@router.get("/", response_model=List[InboxEntrySchema])
def list_inbox_entries(
    skip: int = 0,
    limit: int = 100,
    include_archived: bool = False,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List inbox entries."""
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
