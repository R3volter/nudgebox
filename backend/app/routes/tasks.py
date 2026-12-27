"""Task routes with comprehensive error handling and logging.

This module provides REST API endpoints for task management including:
- CRUD operations (create, read, update, delete)
- Status filtering (pending, completed, overdue)
- Task completion and reopening workflows
- Search functionality across title and description fields
"""

from typing import List, Optional
from datetime import datetime, date
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

from app.database import get_db
from app.models import Task
from app.schemas import TaskSchema, TaskCreate, TaskUpdate
from app.services.activity_service import ActivityLogger

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/", response_model=TaskSchema)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new task.

    Creates a new task record with the provided title and description.
    Optional fields like due_date, priority, and notes are handled as None if not provided.

    **Arguments:**
    - `task` (TaskCreate): Task creation request containing required title and optional fields

    **Returns:**
    - TaskSchema: The newly created task with assigned ID and timestamps

    **Raises:**
    - HTTPException: Database commit errors are caught and logged appropriately
    """
    try:
        logger.info(f"Creating new task: {task.title}")
        db_task = Task(**task.model_dump())
        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        ActivityLogger.log_task_create(db, db_task.id, db_task.title)

        logger.info(f"Task created successfully with ID: {db_task.id}")
        return db_task
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create task for {task.title}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


@router.get("/", response_model=List[TaskSchema])
def list_tasks(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List tasks with optional filtering.

    Retrieves a paginated list of tasks with support for filtering by status,
    priority, and search term (across title and description). Results are ordered
    by creation date in descending order (newest first).

    **Arguments:**
    - `skip` (int): Number of records to skip for pagination (default: 0)
    - `limit` (int): Maximum number of records to return (default: 100)
    - `status` (Optional[str]): Filter by task status (e.g., "pending", "completed")
    - `priority` (Optional[str]): Filter by priority level (e.g., "low", "medium", "high")
    - `search` (Optional[str]): Search term to match against title and description fields

    **Returns:**
    - List[TaskSchema]: List of tasks matching the filters, ordered by creation date descending

    **Example usage:**
        # Get all tasks
        GET /api/tasks
        # Get pending tasks with search filter
        GET /api/tasks?status=pending&search=important
    """
    try:
        logger.info(f"Listing tasks (skip={skip}, limit={limit})")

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
            logger.debug(f"Applying search filter for term: {search}")

        tasks = query.order_by(Task.created_date.desc()).offset(skip).limit(limit).all()

        logger.info(f"Found {len(tasks)} tasks")
        return tasks
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to list tasks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}"
        )


@router.get("/overdue", response_model=List[TaskSchema])
def list_overdue_tasks(db: Session = Depends(get_db)):
    """
    List overdue tasks.

    Retrieves all pending tasks that are past their due date. Tasks are ordered
    by due date (earliest overdue first) to help prioritize work on the most
    critical overdue items first.

    **Returns:**
    - List[TaskSchema]: List of overdue tasks ordered by due date ascending

    **Note:** Only tasks with status "pending" and a due_date that has passed
    are included in the results.
    """
    try:
        now = datetime.utcnow()
        logger.debug("Retrieving overdue tasks")

        tasks = db.query(Task).filter(
            Task.status == "pending",
            Task.due_date < now
        ).order_by(Task.due_date).all()

        logger.info(f"Found {len(tasks)} overdue tasks")
        return tasks
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to list overdue tasks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list overdue tasks: {str(e)}"
        )


@router.get("/due-today", response_model=List[TaskSchema])
def list_tasks_due_today(db: Session = Depends(get_db)):
    """
    List tasks due today.

    Retrieves all pending tasks that have a due date matching today's date.
    The filtering is done efficiently using SQLAlchemy's native datetime comparison,
    with a secondary Python filter to ensure accurate date matching for the day portion.

    **Returns:**
    - List[TaskSchema]: List of tasks due today with status "pending"

    **Note:** Only pending tasks are included. Completed or skipped tasks are not
    returned regardless of their due dates.
    """
    try:
        today = date.today()
        logger.debug("Retrieving tasks due today")

        # Query all pending tasks with a non-None due_date
        tasks = db.query(Task).filter(
            Task.status == "pending",
            Task.due_date.isnot(None)
        ).all()

        # Filter by date in Python to match day, month, and year components
        tasks_today = [
            t for t in tasks
            if t.due_date and t.due_date.date() == today
        ]

        logger.info(f"Found {len(tasks_today)} tasks due today")
        return tasks_today
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to list tasks due today: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks due today: {str(e)}"
        )


@router.get("/{task_id}", response_model=TaskSchema)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific task by ID.

    Fetches a single task record from the database using the provided numeric ID.
    Returns detailed task information including title, description, due date,
    priority, notes, and current status.

    **Arguments:**
    - `task_id` (int): Numeric identifier of the task to retrieve

    **Returns:**
    - TaskSchema: The complete task object if found

    **Raises:**
    - HTTPException: 404 if no task exists with the provided ID
    """
    try:
        logger.info(f"Fetching task with ID: {task_id}")

        task = db.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            logger.warning(f"Task not found for ID: {task_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID {task_id} not found"
            )

        return task
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to fetch task with ID {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch task: {str(e)}"
        )


@router.put("/{task_id}", response_model=TaskSchema)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing task.

    Partially updates a task with only the fields provided in the request.
    Unspecified fields remain unchanged. Supports updating title, description,
    due_date, priority, notes, and status.

    **Arguments:**
    - `task_id` (int): Numeric identifier of the task to update
    - `task_update` (TaskUpdate): Update request containing fields to modify

    **Returns:**
    - TaskSchema: The updated task with new values and refreshed timestamps

    **Raises:**
    - HTTPException: 404 if task with the provided ID does not exist
    """
    try:
        logger.info(f"Updating task with ID: {task_id}")

        task = db.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            logger.warning(f"Task not found for update, ID: {task_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID {task_id} not found"
            )

        # Update only the fields provided in the request
        update_data = task_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        db.commit()
        db.refresh(task)

        logger.info(f"Task updated successfully, ID: {task_id}")
        return task
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update task with ID {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


@router.post("/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    """
    Mark a task as completed.

    Sets the task status to 'completed' and records the completion timestamp.
    This is an idempotent operation - calling it on an already-completed task
    will simply reaffirm its completed status.

    **Arguments:**
    - `task_id` (int): Numeric identifier of the task to complete

    **Returns:**
    - dict: Confirmation message indicating successful completion

    **Raises:**
    - HTTPException: 404 if task with the provided ID does not exist
    """
    try:
        logger.info(f"Completing task with ID: {task_id}")

        task = db.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            logger.warning(f"Task not found for completion, ID: {task_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID {task_id} not found"
            )

        # Only mark as completed if not already done (idempotent behavior)
        if task.status != "completed":
            task.status = "completed"
            task.completed_date = datetime.utcnow()

        db.commit()

        ActivityLogger.log_task_complete(db, task.id, task.title)

        logger.info(f"Task marked as completed, ID: {task_id}")
        return {"message": f"Task '{task.title}' marked as completed"}
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to complete task with ID {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete task: {str(e)}"
        )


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
