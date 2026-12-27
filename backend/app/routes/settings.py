"""Settings and tags routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AppSettings, Tag
from app.schemas import SettingSchema, SettingUpdate, TagCreate, TagSchema, TagUpdate

router = APIRouter(prefix="/api/settings", tags=["settings"])


# Settings endpoints
@router.get("/", response_model=List[SettingSchema])
def list_settings(db: Session = Depends(get_db)):
    """List all settings."""
    settings = db.query(AppSettings).all()
    return settings


@router.get("/{key}", response_model=SettingSchema)
def get_setting(key: str, db: Session = Depends(get_db)):
    """Get a specific setting."""
    setting = db.query(AppSettings).filter(AppSettings.key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    return setting


@router.put("/{key}", response_model=SettingSchema)
def update_setting(
    key: str,
    setting_update: SettingUpdate,
    db: Session = Depends(get_db)
):
    """Update a setting."""
    setting = db.query(AppSettings).filter(AppSettings.key == key).first()

    if not setting:
        # Create new setting if it doesn't exist
        setting = AppSettings(key=key, value=setting_update.value)
        db.add(setting)
    else:
        setting.value = setting_update.value

    db.commit()
    db.refresh(setting)

    return setting


@router.get("/storage/info")
def get_storage_info(db: Session = Depends(get_db)):
    """Get storage information."""
    from app.models import Document
    from app.config import settings as app_settings
    import os

    # Calculate total storage used
    documents = db.query(Document).all()
    total_size = sum(doc.file_size for doc in documents)

    # Get upload directory size
    upload_path = app_settings.upload_path
    if upload_path.exists():
        total_files = len(list(upload_path.glob("*")))
    else:
        total_files = 0

    return {
        "total_documents": len(documents),
        "total_size_bytes": total_size,
        "total_size_mb": round(total_size / 1024 / 1024, 2),
        "total_files": total_files,
        "upload_directory": str(upload_path)
    }


# Tag endpoints
@router.post("/tags", response_model=TagSchema)
def create_tag(tag: TagCreate, db: Session = Depends(get_db)):
    """Create a new tag."""
    # Check if tag already exists
    existing_tag = db.query(Tag).filter(Tag.name == tag.name).first()
    if existing_tag:
        raise HTTPException(status_code=400, detail="Tag already exists")

    db_tag = Tag(**tag.model_dump())
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)

    return db_tag


@router.get("/tags", response_model=List[TagSchema])
def list_tags(db: Session = Depends(get_db)):
    """List all tags."""
    tags = db.query(Tag).order_by(Tag.name).all()
    return tags


@router.get("/tags/{tag_id}", response_model=TagSchema)
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    """Get a specific tag."""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@router.put("/tags/{tag_id}", response_model=TagSchema)
def update_tag(
    tag_id: int,
    tag_update: TagUpdate,
    db: Session = Depends(get_db)
):
    """Update a tag."""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    update_data = tag_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(tag, field, value)

    db.commit()
    db.refresh(tag)

    return tag


@router.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    """Delete a tag."""
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    db.delete(tag)
    db.commit()

    return {"message": "Tag deleted successfully"}
