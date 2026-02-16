# Long Video to Short Video - Backend API

Production-ready FastAPI backend for the Long Video to Short Video platform.

## Tech Stack

- **Python 3.11+**
- **FastAPI** - Modern async web framework
- **SQLAlchemy 2.0** - Async ORM
- **PostgreSQL** - Primary database
- **Redis** - Cache and message broker
- **Celery** - Distributed task queue
- **MinIO/S3** - Object storage
- **Alembic** - Database migrations
- **JWT** - Authentication

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py          # Authentication endpoints
│   │       ├── users.py         # User management
│   │       ├── projects.py      # Project CRUD
│   │       ├── videos.py        # Video upload & processing
│   │       ├── scripts.py       # Script generation
│   │       ├── assets.py        # Asset management
│   │       ├── generation.py    # Seedance integration
│   │       ├── compositions.py  # Timeline management
│   │       ├── exports.py       # Export jobs
│   │       └── router.py        # Main router
│   ├── core/
│   │   ├── dependencies.py      # FastAPI dependencies
│   │   ├── security.py          # JWT & password hashing
│   │   ├── exceptions.py        # Custom exceptions
│   │   └── middleware.py        # Request logging & error handling
│   ├── models/                  # SQLAlchemy models
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── video.py
│   │   ├── transcript.py
│   │   ├── scene.py
│   │   ├── script.py
│   │   ├── asset.py
│   │   ├── generation.py
│   │   ├── composition.py
│   │   └── export_job.py
│   ├── schemas/                 # Pydantic schemas
│   ├── services/                # Business logic
│   │   ├── auth_service.py
│   │   ├── storage_service.py
│   │   └── seedance_service.py
│   ├── workers/                 # Celery tasks
│   │   ├── celery_app.py
│   │   ├── video_tasks.py
│   │   ├── seedance_tasks.py
│   │   ├── composition_tasks.py
│   │   └── export_tasks.py
│   ├── config.py                # Configuration
│   ├── database.py              # Database setup
│   └── main.py                  # FastAPI app
├── alembic/                     # Database migrations
├── tests/                       # Test suite (to be added)
├── pyproject.toml              # Dependencies
├── Dockerfile                  # Multi-stage build
├── docker-compose.yml          # Full stack setup
└── .env.example                # Environment variables template

```

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Docker & Docker Compose (recommended)
- PostgreSQL (if running locally)
- Redis (if running locally)
- MinIO or S3 (if running locally)

### 2. Setup with Docker (Recommended)

```bash
# Clone and navigate to backend
cd backend

# Copy environment file
cp .env.example .env

# Edit .env with your configuration
nano .env

# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f api

# API will be available at http://localhost:8000
# API documentation at http://localhost:8000/docs
# Flower (Celery monitor) at http://localhost:5555
```

### 3. Local Development Setup

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Copy and configure environment
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In separate terminals, start workers
celery -A app.workers.celery_app worker --loglevel=info -Q video
celery -A app.workers.celery_app worker --loglevel=info -Q generation
celery -A app.workers.celery_app worker --loglevel=info -Q export
celery -A app.workers.celery_app beat --loglevel=info
```

## Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Key Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/logout` - Logout user

### Projects
- `POST /api/v1/projects` - Create project
- `GET /api/v1/projects` - List user projects
- `GET /api/v1/projects/{id}` - Get project
- `PATCH /api/v1/projects/{id}` - Update project
- `DELETE /api/v1/projects/{id}` - Delete project

### Videos
- `POST /api/v1/videos/{project_id}/upload` - Initiate video upload
- `GET /api/v1/videos/{id}` - Get video status
- `POST /api/v1/videos/{id}/process` - Start video processing

### Scripts
- `POST /api/v1/scripts/{project_id}/generate` - Generate script
- `GET /api/v1/scripts/{id}` - Get script
- `PATCH /api/v1/scripts/{id}` - Update script
- `POST /api/v1/scripts/hooks/generate` - Generate hook suggestions

### Generation (Seedance)
- `POST /api/v1/generation/{project_id}/broll` - Generate B-roll
- `POST /api/v1/generation/{project_id}/multishot` - Generate multi-shot
- `GET /api/v1/generation/{id}` - Get generation status
- `GET /api/v1/generation/project/{project_id}` - List generations

### Compositions
- `POST /api/v1/compositions/{project_id}` - Create composition
- `GET /api/v1/compositions/{id}` - Get composition
- `PATCH /api/v1/compositions/{id}` - Update timeline

### Exports
- `POST /api/v1/exports` - Create export job
- `GET /api/v1/exports/{id}` - Get export status
- `GET /api/v1/exports/{id}/download` - Get download URL
- `GET /api/v1/exports/project/{project_id}` - List exports

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT signing key (change in production!)
- `S3_ENDPOINT_URL` - MinIO/S3 endpoint
- `OPENAI_API_KEY` - OpenAI API key for script generation
- `SEEDANCE_API_KEY` - Seedance 2.0 API key

## Celery Workers

The backend uses Celery for asynchronous task processing:

- **video queue** - Video processing, transcription, scene detection
- **generation queue** - Seedance B-roll and multi-shot generation
- **composition queue** - Preview rendering
- **export queue** - Final video export rendering

## Testing

```bash
# Run tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app

# Run specific test file
poetry run pytest tests/test_auth.py
```

## Production Deployment

### Docker Production Build

```bash
# Build production image
docker build -t longvideo-backend:latest --target application .

# Run with environment variables
docker run -d \
  --env-file .env.production \
  -p 8000:8000 \
  longvideo-backend:latest
```

### Important Production Settings

1. Change `SECRET_KEY` to a strong random value
2. Set `DEBUG=false`
3. Configure proper CORS origins
4. Use SSL for database and Redis connections
5. Set up proper logging and monitoring
6. Configure backup strategy for PostgreSQL
7. Use a managed S3 service or properly secured MinIO
8. Set up rate limiting
9. Configure proper worker concurrency
10. Set up health checks and auto-scaling

## Architecture Notes

### Async Throughout
The entire application uses async/await for maximum performance with async SQLAlchemy, async routes, and async services.

### Authentication
JWT-based authentication with access and refresh tokens. All endpoints except `/auth/register` and `/auth/login` require authentication.

### File Storage
Uses S3-compatible storage (MinIO for development, S3 for production) with presigned URLs for secure uploads and downloads.

### Task Queue
Celery handles long-running tasks:
- Video processing (FFmpeg)
- AI transcription (Whisper)
- Scene detection (PySceneDetect)
- Script generation (OpenAI)
- Video generation (Seedance 2.0)
- Video rendering and export

### Database
PostgreSQL with async SQLAlchemy 2.0. JSONB fields for flexible data storage (transcripts, timeline data, etc.).

## Seedance Integration

The Seedance service (`app/services/seedance_service.py`) is currently a mock implementation. To integrate with the real Seedance 2.0 API:

1. Update `seedance_service.py` with actual API calls
2. Implement webhook handler for generation status updates
3. Handle file downloads from Seedance storage
4. Update task workers to poll or receive webhooks

## Monitoring

- **Flower**: Celery task monitoring at http://localhost:5555
- **Health Check**: GET /health
- **Logs**: Structured logging with request IDs
- **Metrics**: Add Prometheus/Grafana for production

## License

Proprietary - All rights reserved

## Support

For issues and questions, please contact the development team.
