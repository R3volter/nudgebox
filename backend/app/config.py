"""Application configuration."""

import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import urlparse


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Database
    database_url: str = "sqlite:///./data/nudgebox.db"

    # Upload configuration - Security: strict file type validation
    upload_dir: str = "./uploads"
    max_upload_size: int = 52428800  # 50MB
    allowed_extensions: str = "pdf,png,jpg,jpeg"
    allowed_mime_types: str = "application/pdf,image/png,image/jpeg,image/jpg"

    # API configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    # Security - Enable by default in production, disable for development
    cors_allow_all_origins: bool = False
    
    # File upload security
    max_file_size_mb: int = 50
    max_image_width: int = 8000
    max_image_height: int = 8000

    # OCR configuration
    tesseract_cmd: str | None = None
    enable_ocr: bool = True

    # Development - Use env var override with default False for security
    debug: bool = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")

    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as a list, validated."""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",")]

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list, properly validated."""
        origins = [origin.strip() for origin in self.cors_origins.split(",")]
        
        # Filter out invalid or wildcard origins for security
        valid_origins = []
        for origin in origins:
            if origin and not origin == "*":
                # Only allow HTTP/HTTPS origins
                try:
                    parsed = urlparse(origin)
                    if parsed.scheme in ("http", "https"):
                        valid_origins.append(origin)
                except Exception:
                    # Skip invalid URLs
                    pass
        return valid_origins
    
    def validate_cors_origins(self, new_origin: str) -> bool:
        """Validate if a new origin can be added to CORS allowlist."""
        if not new_origin or new_origin == "*":
            return False
        try:
            parsed = urlparse(new_origin)
            return parsed.scheme in ("http", "https") and parsed.hostname is not None
        except Exception:
            return False

    def validate_cors_origin(self, new_origin: str) -> bool:
        """Alias for validate_cors_origins - validates a single origin."""
        return self.validate_cors_origins(new_origin)

    @property
    def upload_path(self) -> Path:
        """Get upload directory as Path."""
        return Path(self.upload_dir)

    @property
    def database_path(self) -> Path:
        """Get database directory as Path."""
        if self.database_url.startswith("sqlite:///"):
            db_file = self.database_url.replace("sqlite:///", "")
            return Path(db_file).parent
        return Path("./data")


settings = Settings()
