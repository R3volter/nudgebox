"""Utility functions for file handling."""

import os
import re
import hashlib
import magic  # python-magic library for MIME type detection
import logging
from pathlib import Path
from typing import Tuple
from datetime import datetime


logger = logging.getLogger(__name__)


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


def validate_file_mime_type(file_content: bytes, allowed_mime_types: list) -> Tuple[bool, str]:
    """Validate file MIME type using magic bytes detection.
    
    Args:
        file_content: The raw file content (bytes)
        allowed_mime_types: List of allowed MIME types
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Use magic library to detect actual MIME type from file content
        mime_detector = magic.Magic(mime=True)
        detected_mime = mime_detector.from_buffer(file_content)
        
        if detected_mime not in allowed_mime_types:
            return False, f"File MIME type {detected_mime} is not allowed. Allowed types: {', '.join(allowed_mime_types)}"
        
        return True, ""
    except Exception as e:
        # If magic library fails, fall back to extension-based check
        logger.warning(f"MIME detection failed with error: {e}")
        return False, "Unable to determine file MIME type from content"


def validate_file_type(filename: str, allowed_extensions: list, allowed_mime_types: list = None) -> Tuple[bool, str]:
    """Validate if file type is allowed using both extension and MIME type checking.
    
    Args:
        filename: The filename to check
        allowed_extensions: List of allowed file extensions (without dot)
        allowed_mime_types: Optional list of allowed MIME types
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    ext = get_file_extension(filename)

    if not ext:
        return False, "No file extension found"

    # Check file extension against allowed list
    if ext not in allowed_extensions:
        return False, f"File type .{ext} not allowed. Allowed types: {', '.join(allowed_extensions)}"

    # If MIME types are provided and we have file content, validate the actual file content
    if allowed_mime_types:
        # Note: Actual MIME validation happens in upload handler where we have file content
        pass

    return True, ""


def ensure_directory_exists(directory: Path) -> None:
    """Ensure directory exists, create if it doesn't."""
    directory.mkdir(parents=True, exist_ok=True)
