# Nudgebox

A lightweight task and document management application with OCR support for PDF uploads. Built with FastAPI, React, and SQLite for local development and personal productivity use.

![Status](https://img.shields.io/badge/status-deprecated-orange)  
![License](https://img.shields.io/badge/license-MIT-yellow)  
![Python](https://img.shields.io/badge/python-3.8+-blue)  
![React](https://img.shields.io/badge/react-18+-red)

## Features

- 📄 **Document Management**: Upload and organize PDF, image files with OCR text extraction
- ✅ **Task Management**: Create, track, and manage tasks with deadlines
- 🔔 **Reminders**: Schedule notifications for important events
- 📅 **Calendar View**: Visual calendar interface for event planning
- 📥 **Inbox System**: Process incoming documents/emails
- 🏷️ **Tagging & Categorization**: Organize items with tags and categories
- 💾 **SQLite Storage**: Lightweight local database (no server required)

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- Git (optional, for cloning)

### Installation

#### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment (create .env file or copy from example)
cp .env.example .env

# Optional: Point tesseract command path if available
export TESSERACT_CMD="/usr/bin/tesseract"

# Run development server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
# OR use package.json script (check package.json)
```

### Running the Application

1. **Start Backend** (port 8000):
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8000
   ```

2. **Start Frontend** (port 5173):
   ```bash
   cd frontend
   npm run dev
   # OR use the appropriate start command from package.json
   ```

3. **Access the Application**:
   - Frontend: http://localhost:5173
   - API Docs: http://localhost:8000/docs (Swagger UI)

## Project Structure

```
nudgebox/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py          # Database engine and session
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── routes/              # API endpoint handlers
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # Business logic services
│   │   └── utils/               # Utility functions
│   ├── pyproject.toml          # Python dependencies
│   ├── requirements.txt        # Alternative dependency list
│   └── .env                    # Environment variables
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable React components
│   │   ├── pages/              # Page-level components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── types/              # TypeScript type definitions
│   │   └── App.tsx             # Root application component
│   ├── package.json            # Node dependencies and scripts
│   └── tsconfig.json           # TypeScript configuration
├── docs/                       # Documentation files
├── uploads/                    # Uploaded documents (not in git)
└── data/                      # SQLite database (not in git)
```

## API Endpoints

The backend automatically generates interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/documents` | List all documents |
| POST | `/documents` | Upload/create new document |
| GET | `/documents/{id}` | Get document details |
| DELETE | `/documents/{id}` | Delete document |
| GET | `/inbox` | Get inbox items |
| POST | `/inbox/process` | Process inbox item |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create new task |
| PUT | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task |
| GET | `/reminders` | List reminders |
| POST | `/reminders` | Create reminder |
| GET | `/calendar/events` | Get calendar events |
| GET | `/settings` | Get current settings |
| PUT | `/settings` | Update settings |

## Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```bash
DATABASE_URL="sqlite:///./data/nudgebox.db"
API_HOST="0.0.0.0"
API_PORT=8000
DEBUG=False
ENABLE_OCR=True
TESSERACT_CMD=""  # Optional path to tesseract binary
MAX_UPLOAD_SIZE=52428800  # 50MB in bytes
ALLOWED_EXTENSIONS="pdf,png,jpg,jpeg"
CORS_ORIGINS="http://localhost:5173,http://localhost:3000"
```

### CORS Configuration

The default CORS origins are configured for local development. For production, update the `cors_origins` setting in `config.py`.

## License

This project is provided as-is for OpenAI's Codex contribution program review. While currently marked with an MIT license placeholder, it should be removed or reviewed during the submission process as per project requirements.

For more information about contributing to this repository after review, see CONTRIBUTING.md (if created).

## Contributing

This repository is currently in audit phase for OpenAI's Codex program. Please do not submit pull requests during the review period. Future contribution guidelines will be published via CONTRIBUTING.md once accepted.

## Known Issues

- OCR functionality requires Tesseract OCR to be installed on the system
- SQLite database has a default size limit (can be adjusted in config)
- No user authentication (single-user application design)

## Troubleshooting

### "Module not found" errors
Ensure all Python dependencies are installed:
```bash
pip install -r requirements.txt
```

### Database connection errors
Check that the `data/` directory exists and is writable. SQLite database is created automatically on first run.

### OCR not working
Install Tesseract OCR and update `TESSERACT_CMD` in `.env`:
```bash
# Ubuntu/Debian:
sudo apt-get install tesseract-ocr

# macOS (Homebrew):
brew install tesseract

# Windows (download from):
# https://github.com/tesseract-ocr/tesseract/releases
```

### Frontend build errors
Clear node_modules and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

## Support

This project is maintained for evaluation purposes. For the OpenAI Codex review process, please contact the repository owner directly.

---

*Built with ❤️ for productivity management*
