"""Calendar routes."""

from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task, Reminder
from app.schemas import CalendarData, CalendarEvent

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


@router.get("/", response_model=CalendarData)
def get_calendar_events(
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """Get calendar events (tasks and reminders) within date range."""
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    except ValueError:
        # Default to current month if dates are invalid
        now = datetime.utcnow()
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        # Get last day of month
        if start.month == 12:
            end = start.replace(year=start.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = start.replace(month=start.month + 1, day=1) - timedelta(days=1)
        end = end.replace(hour=23, minute=59, second=59)

    events = []

    # Get tasks with due dates in range
    tasks = db.query(Task).filter(
        Task.due_date.isnot(None),
        Task.due_date >= start,
        Task.due_date <= end
    ).all()

    for task in tasks:
        events.append(CalendarEvent(
            id=task.id,
            title=task.title,
            type="task",
            date=task.due_date,
            is_completed=(task.status == "completed"),
            priority=task.priority
        ))

    # Get reminders in range
    reminders = db.query(Reminder).filter(
        Reminder.remind_at >= start,
        Reminder.remind_at <= end
    ).all()

    for reminder in reminders:
        events.append(CalendarEvent(
            id=reminder.id,
            title=reminder.title,
            type="reminder",
            date=reminder.remind_at,
            is_completed=reminder.is_completed
        ))

    # Sort events by date
    events.sort(key=lambda e: e.date)

    return CalendarData(events=events)
