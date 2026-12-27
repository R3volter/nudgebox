"""Task routes."""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import TaskSchema, TaskCreate, TaskUpdate
from app.services.activity_service import ActivityLogger

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/", response_model=TaskSchema)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task."""
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    ActivityLogger.log_task_create(db, db_task.id, db_task.title)

    return db_task


@router.get("/", response_model=List[TaskSchema])
def list_tasks(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List tasks with optional filtering."""
    query = db.query(Task)

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Task.title.like(search_term)) |
            (Task.description.like(search_term))
        )

    query = query.order_by(Task.created_date.desc())
    tasks = query.offset(skip).limit(limit).all()

    return tasks


@router.get("/overdue", response_model=List[TaskSchema])
def list_overdue_tasks(db: Session = Depends(get_db)):
    """List overdue tasks."""
    now = datetime.utcnow()
    tasks = db.query(Task).filter(
        Task.status == "pending",
        Task.due_date < now
    ).order_by(Task.due_date).all()

    return tasks


@router.get("/due-today", response_model=List[TaskSchema])
def list_tasks_due_today(db: Session = Depends(get_db)):
    """List tasks due today."""
    from datetime import date
    today = date.today()

    tasks = db.query(Task).filter(
        Task.status == "pending",
        Task.due_date.isnot(None)
    ).all()

    # Filter by date in Python since SQLite date comparison can be tricky
    tasks_today = [t for t in tasks if t.due_date and t.due_date.date() == today]

    return tasks_today


@router.get("/{task_id}", response_model=TaskSchema)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a specific task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=TaskSchema)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update a task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task


@router.post("/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    """Mark a task as completed."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "completed"
    task.completed_date = datetime.utcnow()
    db.commit()

    ActivityLogger.log_task_complete(db, task.id, task.title)

    return {"message": "Task marked as completed"}


@router.post("/{task_id}/reopen")
def reopen_task(task_id: int, db: Session = Depends(get_db)):
    """Reopen a completed task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "pending"
    task.completed_date = None
    db.commit()

    return {"message": "Task reopened"}


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}
