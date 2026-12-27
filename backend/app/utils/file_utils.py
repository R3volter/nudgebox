"""Utility functions for file handling."""

import os
import re
import hashlib
from pathlib import Path
from typing import Tuple
from datetime import datetime


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent security issues."""
    # Get base name and extension
    name = Path(filename).stem
    ext = Path(filename).suffix

    # Remove or replace dangerous characters
    name = re.sub(r'[^\w\s\-\.]', '', name)
    name = re.sub(r'[\s]+', '_', name)
    name = name[:200]  # Limit length

    return f"{name}{ext}"


def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename using timestamp and hash."""
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    name = Path(original_filename).stem
    ext = Path(original_filename).suffix

    # Create hash from original filename
    hash_part = hashlib.md5(original_filename.encode()).hexdigest()[:8]

    safe_name = sanitize_filename(name)
    return f"{timestamp}_{hash_part}_{safe_name}{ext}"


def get_file_extension(filename: str) -> str:
    """Get file extension in lowercase."""
    return Path(filename).suffix.lstrip('.').lower()


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def validate_file_type(filename: str, allowed_extensions: list) -> Tuple[bool, str]:
    """Validate if file type is allowed."""
    ext = get_file_extension(filename)

    if not ext:
        return False, "No file extension found"

    if ext not in allowed_extensions:
        return False, f"File type .{ext} not allowed. Allowed types: {', '.join(allowed_extensions)}"

    return True, ""


def ensure_directory_exists(directory: Path) -> None:
    """Ensure directory exists, create if it doesn't."""
    directory.mkdir(parents=True, exist_ok=True)
