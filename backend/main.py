"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import init_db
from app.utils.file_utils import ensure_directory_exists
from app.routes import documents, inbox, tasks, reminders, calendar, dashboard, settings as settings_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("Initializing Nudgebox...")

    # Ensure required directories exist
    ensure_directory_exists(settings.upload_path)
    ensure_directory_exists(settings.database_path)

    # Initialize database
    init_db()
    print("Database initialized")

    yield

    # Shutdown
    print("Shutting down Nudgebox...")


# Create FastAPI app
app = FastAPI(
    title="Nudgebox API",
    description="Privacy-first personal life-administration application",
    version="0.1.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents.router)
app.include_router(inbox.router)
app.include_router(tasks.router)
app.include_router(reminders.router)
app.include_router(calendar.router)
app.include_router(dashboard.router)
app.include_router(settings_routes.router)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "Nudgebox",
        "version": "0.1.0",
        "description": "Privacy-first personal life-administration application",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
