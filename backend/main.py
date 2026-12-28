"""Main FastAPI application."""

import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import settings
from app.database import init_db
from app.utils.file_utils import ensure_directory_exists
from app.routes import documents, inbox, tasks, reminders, calendar, dashboard, settings as settings_routes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Initializing Nudgebox...")

    # Ensure required directories exist
    try:
        ensure_directory_exists(settings.upload_path)
        logger.info(f"Created upload directory: {settings.upload_path}")
    except Exception as e:
        logger.error(f"Failed to create upload directory: {e}")
        raise

    try:
        ensure_directory_exists(settings.database_path)
        logger.info(f"Created database directory: {settings.database_path}")
    except Exception as e:
        logger.error(f"Failed to create database directory: {e}")
        raise

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Nudgebox...")


# Create FastAPI app
app = FastAPI(
    title="Nudgebox API",
    description="Privacy-first personal life-administration application",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Security: Add middleware for CORS and security headers after app is created
cors_origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,  # Security: disallow credentials for safety
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Origin", "Accept", "X-Requested-With"],
)

# Security headers middleware using Request response hook
@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """Add security headers to all responses."""
    response = await call_next(request)
    
    # Content-Security-Policy
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "frame-ancestors 'none'; "
    )
    
    # X-Content-Type-Options: prevent MIME type sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    # X-Frame-Options: prevent clickjacking
    response.headers["X-Frame-Options"] = "DENY"
    
    # X-XSS-Protection
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # Strict-Transport-Security (HSTS) - for HTTPS deployments
    if settings.debug:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    # Referrer-Policy
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    # Permissions-Policy (formerly Feature-Policy)
    response.headers["Permissions-Policy"] = (
        "geolocation=(), "
        "camera=(), "
        "microphone=(), "
        "payment=(), "
        "interest-cohort=()"
    )
    
    return response

# Request logging middleware
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log all requests for monitoring."""
    logger.debug(f"Request received: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.debug(f"Response sent: {response.status_code} to {request.client.host if request.client else 'unknown'}")
    return response


# Exception handlers for sensitive data exposure prevention
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions."""
    logger.error(f"Unhandled exception: {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=400,
        content={"detail": "Invalid input", "message": str(exc)}
    )


@app.exception_handler(KeyError)
async def key_error_handler(request: Request, exc: KeyError):
    """Handle missing configuration errors."""
    logger.error(f"Configuration error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Configuration error"}
    )


# Include routers with /api prefix
app.include_router(documents.router, prefix="/api")
app.include_router(inbox.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(reminders.router, prefix="/api")
app.include_router(calendar.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(settings_routes.router, prefix="/api")


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "name": "Nudgebox",
        "version": "0.1.0",
        "description": "Privacy-first personal life-administration application",
        "docs": "/api/docs",
        "health": "/health"
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "0.1.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
