"""Activity logging service."""

from sqlalchemy.orm import Session
from app.models import ActivityLog


class ActivityLogger:
    """Service for logging user activities."""

    @staticmethod
    def log(
        db: Session,
        activity_type: str,
        entity_type: str,
        description: str,
        entity_id: int = None
    ):
        """Log an activity."""
        activity = ActivityLog(
            activity_type=activity_type,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description
        )
        db.add(activity)
        db.commit()

    @staticmethod
    def log_document_upload(db: Session, document_id: int, filename: str):
        """Log document upload."""
        ActivityLogger.log(
            db,
            activity_type="upload",
            entity_type="document",
            entity_id=document_id,
            description=f"Uploaded document: {filename}"
        )

    @staticmethod
    def log_document_delete(db: Session, document_id: int, filename: str):
        """Log document deletion."""
        ActivityLogger.log(
            db,
            activity_type="delete",
            entity_type="document",
            entity_id=document_id,
            description=f"Deleted document: {filename}"
        )

    @staticmethod
    def log_task_create(db: Session, task_id: int, title: str):
        """Log task creation."""
        ActivityLogger.log(
            db,
            activity_type="create",
            entity_type="task",
            entity_id=task_id,
            description=f"Created task: {title}"
        )

    @staticmethod
    def log_task_complete(db: Session, task_id: int, title: str):
        """Log task completion."""
        ActivityLogger.log(
            db,
            activity_type="complete",
            entity_type="task",
            entity_id=task_id,
            description=f"Completed task: {title}"
        )

    @staticmethod
    def log_reminder_create(db: Session, reminder_id: int, title: str):
        """Log reminder creation."""
        ActivityLogger.log(
            db,
            activity_type="create",
            entity_type="reminder",
            entity_id=reminder_id,
            description=f"Created reminder: {title}"
        )

    @staticmethod
    def log_inbox_entry(db: Session, entry_id: int, title: str):
        """Log inbox entry creation."""
        ActivityLogger.log(
            db,
            activity_type="create",
            entity_type="inbox",
            entity_id=entry_id,
            description=f"Added to inbox: {title}"
        )
