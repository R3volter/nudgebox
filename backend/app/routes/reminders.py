"""Reminder routes."""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Reminder
from app.schemas import ReminderSchema, ReminderCreate, ReminderUpdate
from app.services.activity_service import ActivityLogger

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.post("/", response_model=ReminderSchema)
def create_reminder(reminder: ReminderCreate, db: Session = Depends(get_db)):
    """Create a new reminder."""
    db_reminder = Reminder(**reminder.model_dump())
    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)

    ActivityLogger.log_reminder_create(db, db_reminder.id, db_reminder.title)

    return db_reminder


@router.get("/", response_model=List[ReminderSchema])
def list_reminders(
    skip: int = 0,
    limit: int = 100,
    include_completed: bool = False,
    db: Session = Depends(get_db)
):
    """List reminders."""
    query = db.query(Reminder)

    if not include_completed:
        query = query.filter(Reminder.is_completed == False)

    query = query.order_by(Reminder.remind_at)
    reminders = query.offset(skip).limit(limit).all()

    return reminders


@router.get("/upcoming", response_model=List[ReminderSchema])
def list_upcoming_reminders(days: int = 7, db: Session = Depends(get_db)):
    """List upcoming reminders within specified days."""
    now = datetime.utcnow()
    end_date = now + timedelta(days=days)

    reminders = db.query(Reminder).filter(
        Reminder.is_completed == False,
        Reminder.remind_at >= now,
        Reminder.remind_at <= end_date
    ).order_by(Reminder.remind_at).all()

    return reminders


@router.get("/{reminder_id}", response_model=ReminderSchema)
def get_reminder(reminder_id: int, db: Session = Depends(get_db)):
    """Get a specific reminder."""
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return reminder


@router.put("/{reminder_id}", response_model=ReminderSchema)
def update_reminder(
    reminder_id: int,
    reminder_update: ReminderUpdate,
    db: Session = Depends(get_db)
):
    """Update a reminder."""
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    update_data = reminder_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(reminder, field, value)

    db.commit()
    db.refresh(reminder)

    return reminder


@router.post("/{reminder_id}/complete")
def complete_reminder(reminder_id: int, db: Session = Depends(get_db)):
    """Mark a reminder as completed."""
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.is_completed = True
    reminder.completed_date = datetime.utcnow()
    db.commit()

    return {"message": "Reminder marked as completed"}


@router.delete("/{reminder_id}")
def delete_reminder(reminder_id: int, db: Session = Depends(get_db)):
    """Delete a reminder."""
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    db.delete(reminder)
    db.commit()

    return {"message": "Reminder deleted successfully"}
