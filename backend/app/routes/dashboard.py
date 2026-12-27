"""Dashboard routes."""

from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, Task, Reminder, InboxEntry, ActivityLog
from app.schemas import DashboardData, DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/", response_model=DashboardData)
def get_dashboard_data(db: Session = Depends(get_db)):
    """Get complete dashboard data."""
    now = datetime.utcnow()
    today = date.today()

    # Get statistics
    total_documents = db.query(Document).count()
    total_tasks = db.query(Task).filter(Task.status == "pending").count()
    total_reminders = db.query(Reminder).filter(Reminder.is_completed == False).count()
    inbox_count = db.query(InboxEntry).filter(InboxEntry.is_archived == False).count()

    # Tasks due today
    all_pending_tasks = db.query(Task).filter(Task.status == "pending", Task.due_date.isnot(None)).all()
    tasks_due_today_list = [t for t in all_pending_tasks if t.due_date.date() == today]
    tasks_due_today_count = len(tasks_due_today_list)

    # Overdue tasks
    overdue_tasks_list = db.query(Task).filter(
        Task.status == "pending",
        Task.due_date < now
    ).order_by(Task.due_date).limit(10).all()
    overdue_tasks_count = len(overdue_tasks_list)

    # Upcoming reminders (next 7 days)
    end_date = now + timedelta(days=7)
    upcoming_reminders_list = db.query(Reminder).filter(
        Reminder.is_completed == False,
        Reminder.remind_at >= now,
        Reminder.remind_at <= end_date
    ).order_by(Reminder.remind_at).limit(10).all()
    upcoming_reminders_count = len(upcoming_reminders_list)

    # Recent documents
    recent_documents = db.query(Document).order_by(
        Document.upload_date.desc()
    ).limit(5).all()

    # Recent activity
    recent_activity = db.query(ActivityLog).order_by(
        ActivityLog.created_date.desc()
    ).limit(10).all()

    # Build response
    stats = DashboardStats(
        total_documents=total_documents,
        total_tasks=total_tasks,
        total_reminders=total_reminders,
        inbox_count=inbox_count,
        tasks_due_today=tasks_due_today_count,
        overdue_tasks=overdue_tasks_count,
        upcoming_reminders=upcoming_reminders_count
    )

    dashboard_data = DashboardData(
        stats=stats,
        tasks_due_today=tasks_due_today_list[:5],
        overdue_tasks=overdue_tasks_list,
        upcoming_reminders=upcoming_reminders_list,
        recent_documents=recent_documents,
        recent_activity=recent_activity
    )

    return dashboard_data
