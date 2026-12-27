"""Application configuration."""

from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Database
    database_url: str = "sqlite:///./data/nudgebox.db"

    # Upload configuration
    upload_dir: str = "./uploads"
    max_upload_size: int = 52428800  # 50MB
    allowed_extensions: str = "pdf,png,jpg,jpeg"

    # API configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # OCR configuration
    tesseract_cmd: str | None = None
    enable_ocr: bool = True

    # Development
    debug: bool = False

    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as a list."""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",")]

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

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
