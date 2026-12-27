"""Database models."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table, Float
from sqlalchemy.orm import relationship
from app.database import Base

# Association table for document tags
document_tags = Table(
    'document_tags',
    Base.metadata,
    Column('document_id', Integer, ForeignKey('documents.id', ondelete='CASCADE')),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete='CASCADE'))
)


class Document(Base):
    """Document model."""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(50), nullable=False)
    mime_type = Column(String(100))

    title = Column(String(255))
    description = Column(Text)
    category = Column(String(100))

    extracted_text = Column(Text)
    metadata_json = Column(Text)

    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tags = relationship("Tag", secondary=document_tags, back_populates="documents")
    reminders = relationship("Reminder", back_populates="document", cascade="all, delete-orphan")


class InboxEntry(Base):
    """Inbox entry model."""
    __tablename__ = "inbox_entries"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text)
    url = Column(String(512))
    entry_type = Column(String(50), default="note")

    is_archived = Column(Boolean, default=False)
    created_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Task(Base):
    """Task model."""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)

    priority = Column(String(20), default="medium")
    status = Column(String(20), default="pending")

    due_date = Column(DateTime)
    completed_date = Column(DateTime)

    created_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    reminders = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")


class Reminder(Base):
    """Reminder model."""
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)

    remind_at = Column(DateTime, nullable=False)
    is_completed = Column(Boolean, default=False)
    completed_date = Column(DateTime)

    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"))

    created_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    document = relationship("Document", back_populates="reminders")
    task = relationship("Task", back_populates="reminders")


class Tag(Base):
    """Tag model."""
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    color = Column(String(20))

    created_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    documents = relationship("Document", secondary=document_tags, back_populates="tags")


class ActivityLog(Base):
    """Activity log model."""
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    activity_type = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer)
    description = Column(Text, nullable=False)

    created_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class AppSettings(Base):
    """Application settings model."""
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text)
    value_type = Column(String(20), default="string")

    modified_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
