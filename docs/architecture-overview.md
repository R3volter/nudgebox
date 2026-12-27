# Nudgebox Architecture Overview

## System Architecture

Nudgebox is a personal productivity application built with a three-tier architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend Layer                        │
│                    React SPA (Vite)                          │
│              Port 5173 - Web Browser Client                   │
└─────────────────────────────────────────────────────────────┘
                              ↕ HTTP/HTTPS
┌─────────────────────────────────────────────────────────────┐
│                      API Layer                                │
│                    FastAPI Backend                            │
│              Port 8000 - REST API Gateway                     │
│   • Authentication & Authorization (JWT when needed)         │
│   • Request Validation & Sanitization                        │
│   • Business Logic & Data Transformation                      │
└─────────────────────────────────────────────────────────────┘
                              ↕ SQLAlchemy ORM
┌─────────────────────────────────────────────────────────────┐
│                     Data Layer                                │
│                  SQLite Database                              │
│              Single-file schema migrations                    │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend (FastAPI)
- **Framework:** FastAPI with Pydantic v2 for data validation
- **Database ORM:** SQLAlchemy 2.0 (async-aware, synchronous mode)
- **Database:** SQLite (file-based, no external server required)
- **Validation:** Pydantic v2 models with `.model_validator`
- **Dependency Injection:** FastAPI `Depends()` system
- **Error Handling:** Custom exception handlers with logging
- **Logging:** Python standard library `logging` module

### Frontend (React)
- **Framework:** React 18+ with Vite
- **State Management:** Native React hooks + Context API
- **Routing:** React Router v6+
- **Styling:** CSS Modules or plain CSS
- **HTTP Client:** Axios or native `fetch`

### Data Model
- **Schema:** Custom SQLAlchemy declarative models (non-AutoBase for cleaner imports)
- **Migrations:** SQLite-native schema file management (no Alembic)
- **Relationships:** One-to-one, one-to-many with proper back_populates

## Core Components

### 1. API Routes (`backend/app/routes/`)

Each route module follows a consistent pattern:

```python
@router.get("/endpoint", response_model=ModelSchema)
def list_resources(db: Session = Depends(get_db)):
    """Get paginated list of resources"""
    try:
        # Query and filter logic
        return results
    except Exception as e:
        db.rollback()
        logger.error(str(e))
        raise HTTPException(status_code=500, detail=str(e))
```

**Pattern Components:**
- Try/except blocks with database rollback on errors
- Comprehensive docstrings with parameter documentation
- Logging at info/debug/error levels
- Consistent exception handling (re-raise HTTPExceptions)

### 2. Database Models (`backend/app/models.py`)

SQLAlchemy declarative models with:
- Type-safe relationships using `Mapped` and `mapped_column`
- Automatic timestamps (`created_date`, `updated_date`)
- Status enums for state management
- Proper foreign key constraints

### 3. Pydantic Schemas (`backend/app/schemas/`)

V2-compatible schemas for request/response validation:
- Separate schema classes for each resource type
- Nested schemas for relationships when needed
- `.model_fields()` for field introspection

### 4. Activity Logging (`backend/app/activity_logger.py`)

Event logging system for tracking user actions:
```python
ActivityLogger.log_task_complete(db, task_id, task_title)
ActivityLogger.log_document_action(db, doc_id, action, actor)
```

### 5. Application Entry Point (`backend/main.py`)

FastAPI app configuration:
- CORS middleware for frontend communication
- Centralized exception handlers
- Root path documentation endpoint
- API router prefixing with `/api`

## Database Schema

### Core Tables

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `Document` | Store documents and notes | id, name, content, mime_type |
| `Task` | Track actionable items | id, title, description, status, priority, due_date |
| `CalendarEvent` | Event scheduling | id, title, start, end, timezone |

### Relationship Types

```python
# One-to-One (self-referential)
class Document:
    parent_id = Mapped[Optional[int]]  # Hierarchical nesting
    parent = relationship("Document", remote_side="id", back_populates="children")

# One-to-Many (documents from inbox to tasks)
class Task:
    source_document_id = Mapped[Optional[int]]
    source_document = relationship(
        "Document",
        foreign_keys="Task.source_document_id"
    )
```

## API Endpoints Structure

All routes are prefixed with `/api`:

```
GET    /api/health              # Health check
GET    /api/documents           # List documents
POST   /api/documents           # Create document
GET    /api/documents/{id}      # Get single document
PUT    /api/documents/{id}      # Update document
DELETE /api/documents/{id}      # Delete document
POST   /api/documents/{id}/archive  # Archive

GET    /api/inbox               # List inbox items
POST   /api/inbox               # Create inbox item
DELETE /api/inbox/{id}          # Delete inbox item

GET    /api/tasks               # List tasks (paginated)
GET    /api/tasks/overdue       # Get overdue tasks
GET    /api/tasks/due-today     # Get today's tasks
GET    /api/tasks/{id}          # Get single task
PUT    /api/tasks/{id}          # Update task
POST   /api/tasks/{id}/complete # Mark as completed
```

## File Organization

```
nudgebox/
├── backend/
│   ├── app/
│   │   ├── routes/          # API route modules
│   │   │   ├── documents.py
│   │   │   ├── inbox.py
│   │   │   └── tasks.py
│   │   ├── schemas/         # Pydantic v2 models
│   │   ├── models.py        # SQLAlchemy models
│   │   ├── activity_logger.py
│   │   └── main.py          # App entry point
│   ├── alembic/             # Database migrations (SQLite-native)
│   ├── alembic.ini
│   └── pyproject.toml
├── frontend/                # React SPA
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── docs/                   # Documentation
│   ├── api/
│   ├── architecture-overview.md
│   └── phases/
├── README.md
└── LICENSE
```

## Security Considerations

### Current Implementation (Single-User)
- No multi-user authentication required
- SQLite file in local filesystem
- CORS configured for frontend origin
- Input validation via Pydantic schemas

### Production Ready (Future)
- JWT/OAuth2 authentication hooks available
- Rate limiting middleware pluggable
- SQL injection protection via ORM
- XSS/CORS protections via FastAPI middleware

## Development Workflow

1. **Backend development:**
   - `pip install -r requirements.txt`
   - `uvicorn backend.main:app --reload --port 8000`

2. **Frontend development:**
   - `cd frontend && npm install`
   - `npm run dev` (Vite on port 5173)

3. **Hot reload:** Both server and frontend auto-reload on file changes

4. **Database migrations:** SQLite schema is embedded in models; automatic on startup

## Testing Strategy

- Backend: Unit tests via pytest for route functions
- Frontend: Jest/Vitest for component testing
- Integration: Manual API testing with curl/Postman

## Deployment Considerations

- SQLite works best with file system persistence
- For production, consider PostgreSQL migration path
- Environment variables in `.env` for secrets
- CORS origins configurable via env vars

## License

MIT License - See [LICENSE](../LICENSE)

---

*For detailed API documentation, see `docs/api/schemas.md` and route-level docstrings.*
