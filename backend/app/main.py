"""Wrapper module for FastAPI application - maintains compatibility with imports from app.main."""

from main import app

__all__ = ["app"]
