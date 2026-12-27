"""Pydantic schemas for API request/response validation."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# Document schemas
class DocumentBase(BaseModel):
    """Base document schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None


class DocumentCreate(DocumentBase):
    """Document creation schema."""
    pass


class DocumentUpdate(DocumentBase):
    """Document update schema."""
    pass


class TagSchema(BaseModel):
    """Tag schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    color: Optional[str] = None
    created_date: datetime


class DocumentSchema(DocumentBase):
    """Document response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    mime_type: Optional[str] = None
    extracted_text: Optional[str] = None
    upload_date: datetime
    modified_date: datetime
    tags: List[TagSchema] = []


class DocumentWithExtractedData(DocumentSchema):
    """Document with extracted metadata."""
    suggested_category: Optional[str] = None
    detected_dates: List[str] = []
    detected_amounts: List[str] = []


# Inbox schemas
class InboxEntryBase(BaseModel):
    """Base inbox entry schema."""
    title: str = Field(..., min_length=1, max_length=255)
    content: Optional[str] = None
    url: Optional[str] = None
    entry_type: str = "note"


class InboxEntryCreate(InboxEntryBase):
    """Inbox entry creation schema."""
    pass


class InboxEntryUpdate(BaseModel):
    """Inbox entry update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = None
    url: Optional[str] = None
    entry_type: Optional[str] = None
    is_archived: Optional[bool] = None


class InboxEntrySchema(InboxEntryBase):
    """Inbox entry response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_archived: bool
    created_date: datetime
    modified_date: datetime


# Task schemas
class TaskBase(BaseModel):
    """Base task schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: str = "medium"
    due_date: Optional[datetime] = None


class TaskCreate(TaskBase):
    """Task creation schema."""
    pass


class TaskUpdate(BaseModel):
    """Task update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskSchema(TaskBase):
    """Task response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    completed_date: Optional[datetime] = None
    created_date: datetime
    modified_date: datetime


# Reminder schemas
class ReminderBase(BaseModel):
    """Base reminder schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    remind_at: datetime
    document_id: Optional[int] = None
    task_id: Optional[int] = None


class ReminderCreate(ReminderBase):
    """Reminder creation schema."""
    pass


class ReminderUpdate(BaseModel):
    """Reminder update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    remind_at: Optional[datetime] = None
    is_completed: Optional[bool] = None


class ReminderSchema(ReminderBase):
    """Reminder response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_completed: bool
    completed_date: Optional[datetime] = None
    created_date: datetime
    modified_date: datetime


# Tag schemas
class TagCreate(BaseModel):
    """Tag creation schema."""
    name: str = Field(..., min_length=1, max_length=100)
    color: Optional[str] = None


class TagUpdate(BaseModel):
    """Tag update schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color: Optional[str] = None


# Dashboard schemas
class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_documents: int
    total_tasks: int
    total_reminders: int
    inbox_count: int
    tasks_due_today: int
    overdue_tasks: int
    upcoming_reminders: int


class DashboardData(BaseModel):
    """Complete dashboard data."""
    stats: DashboardStats
    tasks_due_today: List[TaskSchema]
    overdue_tasks: List[TaskSchema]
    upcoming_reminders: List[ReminderSchema]
    recent_documents: List[DocumentSchema]
    recent_activity: List['ActivityLogSchema']


# Activity log schemas
class ActivityLogSchema(BaseModel):
    """Activity log response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    activity_type: str
    entity_type: str
    entity_id: Optional[int] = None
    description: str
    created_date: datetime


# Settings schemas
class SettingSchema(BaseModel):
    """Application setting schema."""
    model_config = ConfigDict(from_attributes=True)

    key: str
    value: Optional[str] = None
    value_type: str = "string"


class SettingUpdate(BaseModel):
    """Setting update schema."""
    value: str


# Calendar schemas
class CalendarEvent(BaseModel):
    """Calendar event schema."""
    id: int
    title: str
    type: str  # task, reminder
    date: datetime
    is_completed: bool = False
    priority: Optional[str] = None


class CalendarData(BaseModel):
    """Calendar data schema."""
    events: List[CalendarEvent]
