# Development Guide

Complete guide for developers working on the Seed2 Video Transformer platform.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Environment Setup](#development-environment-setup)
3. [Project Structure](#project-structure)
4. [Backend Development](#backend-development)
5. [Frontend Development](#frontend-development)
6. [Database Migrations](#database-migrations)
7. [Testing](#testing)
8. [Code Style and Linting](#code-style-and-linting)
9. [Git Workflow](#git-workflow)
10. [Adding New Features](#adding-new-features)
11. [Debugging](#debugging)
12. [Common Tasks](#common-tasks)

## Getting Started

### Prerequisites

**Required:**
- Python 3.11+
- Node.js 18+
- PostgreSQL 16+
- Redis 7+
- Docker and Docker Compose
- Git

**Recommended:**
- VS Code or PyCharm
- Postman or Insomnia (API testing)
- TablePlus or pgAdmin (database management)
- Redis Insight (Redis GUI)

### Quick Setup

```bash
# Clone repository
git clone https://github.com/yourusername/seed2-long-video-tasks.git
cd seed2-long-video-tasks

# Setup backend
cd backend
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install poetry
poetry install
cp .env.example .env

# Setup infrastructure
docker-compose up -d postgres redis minio

# Run migrations
alembic upgrade head

# Setup frontend
cd ../frontend
npm install
cp .env.example .env.local
```

## Development Environment Setup

### Backend Setup (Detailed)

```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install Poetry (Python dependency manager)
pip install poetry

# Install dependencies
poetry install

# Install dev dependencies explicitly
poetry install --with dev

# Create environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

### Environment Variables (.env)

```bash
# Development settings
DEBUG=true
ENVIRONMENT=development
LOG_LEVEL=DEBUG

# Database (local)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/longvideo
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=5

# Redis (local)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# MinIO (local)
S3_ENDPOINT_URL=http://localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_BUCKET_NAME=longvideo
S3_USE_SSL=false

# API Keys (get from respective services)
OPENAI_API_KEY=sk-...
SEEDANCE_API_KEY=your-key

# Security
SECRET_KEY=dev-secret-key-change-in-production
```

### Frontend Setup (Detailed)

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Edit .env.local
nano .env.local
```

### Environment Variables (.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### Start Infrastructure Services

```bash
cd backend

# Start PostgreSQL, Redis, MinIO
docker-compose up -d postgres redis minio

# Verify services are running
docker-compose ps

# Check logs
docker-compose logs -f
```

### Initialize Database

```bash
# Run migrations
alembic upgrade head

# Create test user (optional)
python scripts/create_test_user.py

# Seed test data (optional)
python scripts/seed_data.py
```

## Project Structure

### Backend Structure

```
backend/
├── alembic/                    # Database migrations
│   ├── versions/               # Migration files
│   └── env.py                  # Migration config
├── app/
│   ├── api/                    # API endpoints
│   │   ├── v1/                 # API version 1
│   │   │   ├── auth.py         # Authentication
│   │   │   ├── projects.py     # Projects CRUD
│   │   │   ├── videos.py       # Video upload/processing
│   │   │   ├── scripts.py      # Script generation
│   │   │   ├── generation.py   # Seedance integration
│   │   │   ├── compositions.py # Video composition
│   │   │   └── exports.py      # Video export
│   │   ├── websocket.py        # WebSocket handler
│   │   └── router.py           # Main router
│   ├── core/                   # Core functionality
│   │   ├── security.py         # Auth & security
│   │   ├── dependencies.py     # FastAPI dependencies
│   │   ├── exceptions.py       # Custom exceptions
│   │   └── middleware.py       # Custom middleware
│   ├── models/                 # SQLAlchemy models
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
│   ├── schemas/                # Pydantic schemas
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── project.py
│   │   └── ...
│   ├── services/               # Business logic
│   │   ├── auth_service.py
│   │   ├── storage_service.py  # S3/MinIO
│   │   └── seedance_service.py # Seedance API
│   ├── workers/                # Celery tasks
│   │   ├── celery_app.py       # Celery config
│   │   ├── video_tasks.py      # Video processing
│   │   ├── seedance_tasks.py   # AI generation
│   │   ├── composition_tasks.py # Composition
│   │   └── export_tasks.py     # Export tasks
│   ├── config.py               # Settings
│   ├── database.py             # Database setup
│   └── main.py                 # FastAPI app
├── tests/                      # Test suite
│   ├── conftest.py             # Test fixtures
│   ├── test_api/               # API tests
│   ├── test_services/          # Service tests
│   └── test_workers/           # Worker tests
├── scripts/                    # Utility scripts
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml              # Poetry config
└── alembic.ini                 # Alembic config
```

### Frontend Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── (auth)/             # Auth pages
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── (dashboard)/        # Protected pages
│   │   │   ├── page.tsx        # Dashboard home
│   │   │   ├── projects/       # Projects list
│   │   │   ├── upload/         # Video upload
│   │   │   └── settings/       # User settings
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Landing page
│   │   └── providers.tsx       # Global providers
│   ├── components/             # React components
│   │   ├── ui/                 # Reusable UI (shadcn/ui)
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   └── ...
│   │   ├── layout/             # Layout components
│   │   │   ├── header.tsx
│   │   │   ├── sidebar.tsx
│   │   │   └── footer.tsx
│   │   └── [feature]/          # Feature components
│   ├── hooks/                  # Custom hooks
│   │   ├── useAuth.ts
│   │   ├── useProjects.ts
│   │   ├── useVideo.ts
│   │   └── useWebSocket.ts
│   ├── stores/                 # Zustand stores
│   │   ├── authStore.ts
│   │   ├── projectStore.ts
│   │   └── timelineStore.ts
│   ├── lib/                    # Utilities
│   │   ├── api.ts              # API client
│   │   ├── websocket.ts        # WebSocket client
│   │   └── utils.ts            # Helper functions
│   └── types/                  # TypeScript types
│       └── index.ts
├── public/                     # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

## Backend Development

### Running the Backend

```bash
cd backend
source venv/bin/activate

# Method 1: Development server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Method 2: Using Poetry
poetry run uvicorn app.main:app --reload

# Access:
# - API: http://localhost:8000
# - Docs: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

### Running Celery Workers

Open separate terminals:

```bash
# Terminal 1: Celery worker
cd backend
source venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info --concurrency=4

# Terminal 2: Celery beat (scheduler)
celery -A app.workers.celery_app beat --loglevel=info

# Terminal 3: Flower (monitoring)
celery -A app.workers.celery_app flower --port=5555
# Access: http://localhost:5555
```

### Adding a New API Endpoint

1. **Create Schema** (`app/schemas/feature.py`):

```python
from pydantic import BaseModel

class FeatureCreate(BaseModel):
    name: str
    description: str | None = None

class FeatureResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

2. **Create Model** (`app/models/feature.py`):

```python
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import BaseModel

class Feature(BaseModel):
    __tablename__ = "features"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1024), nullable=True)
```

3. **Create Migration**:

```bash
alembic revision --autogenerate -m "Add feature table"
alembic upgrade head
```

4. **Create Route** (`app/api/v1/features.py`):

```python
from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.feature import Feature
from app.schemas.feature import FeatureCreate, FeatureResponse
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.post("/", response_model=FeatureResponse, status_code=201)
async def create_feature(
    data: FeatureCreate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeatureResponse:
    """Create a new feature."""
    feature = Feature(**data.model_dump())
    db.add(feature)
    await db.commit()
    await db.refresh(feature)
    return FeatureResponse.model_validate(feature)

@router.get("/{feature_id}", response_model=FeatureResponse)
async def get_feature(
    feature_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeatureResponse:
    """Get feature by ID."""
    stmt = select(Feature).where(Feature.id == feature_id)
    result = await db.execute(stmt)
    feature = result.scalar_one_or_none()

    if not feature:
        raise NotFoundException("Feature not found")

    return FeatureResponse.model_validate(feature)
```

5. **Register Route** (`app/api/v1/router.py`):

```python
from app.api.v1 import features

api_router.include_router(features.router, prefix="/features", tags=["Features"])
```

### Adding a Celery Task

Create task in `app/workers/feature_tasks.py`:

```python
import logging
from celery import Task
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name="app.workers.feature_tasks.process_feature")
def process_feature_task(self, feature_id: int) -> dict[str, str]:
    """Process a feature asynchronously."""
    logger.info(f"Processing feature {feature_id}")

    try:
        # Your processing logic here
        result = {"status": "completed", "feature_id": feature_id}
        logger.info(f"Feature {feature_id} processed successfully")
        return result

    except Exception as e:
        logger.error(f"Error processing feature {feature_id}: {e}")
        raise
```

Call task from API:

```python
from app.workers.feature_tasks import process_feature_task

# Queue task
process_feature_task.delay(feature_id)
```

## Frontend Development

### Running the Frontend

```bash
cd frontend

# Development server
npm run dev

# Access: http://localhost:3000

# Type checking
npm run type-check

# Linting
npm run lint
```

### Adding a New Page

1. **Create Page** (`src/app/(dashboard)/feature/page.tsx`):

```typescript
'use client';

import { useEffect } from 'react';
import { useFeatures } from '@/hooks/useFeatures';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export default function FeaturePage() {
  const { features, loading, error, fetchFeatures } = useFeatures();

  useEffect(() => {
    fetchFeatures();
  }, []);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Features</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {features.map((feature) => (
          <Card key={feature.id} className="p-6">
            <h2 className="text-xl font-semibold">{feature.name}</h2>
            <p className="text-gray-600 mt-2">{feature.description}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

2. **Create Hook** (`src/hooks/useFeatures.ts`):

```typescript
import { useState } from 'react';
import { api } from '@/lib/api';

interface Feature {
  id: number;
  name: string;
  description: string | null;
}

export function useFeatures() {
  const [features, setFeatures] = useState<Feature[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchFeatures = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.get('/features');
      setFeatures(response.data);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch features');
    } finally {
      setLoading(false);
    }
  };

  const createFeature = async (data: Omit<Feature, 'id'>) => {
    try {
      const response = await api.post('/features', data);
      setFeatures([...features, response.data]);
      return response.data;
    } catch (err: any) {
      setError(err.message);
      throw err;
    }
  };

  return { features, loading, error, fetchFeatures, createFeature };
}
```

3. **Update API Client** (`src/lib/api.ts`):

```typescript
// Already configured in existing api.ts
// Just use the api instance
```

### Creating a Component

```typescript
// src/components/feature/FeatureCard.tsx
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

interface FeatureCardProps {
  feature: {
    id: number;
    name: string;
    description: string | null;
  };
  onEdit?: (id: number) => void;
  onDelete?: (id: number) => void;
}

export function FeatureCard({ feature, onEdit, onDelete }: FeatureCardProps) {
  return (
    <Card className="p-6">
      <h3 className="text-lg font-semibold">{feature.name}</h3>
      {feature.description && (
        <p className="text-gray-600 mt-2">{feature.description}</p>
      )}

      <div className="flex gap-2 mt-4">
        {onEdit && (
          <Button variant="outline" onClick={() => onEdit(feature.id)}>
            Edit
          </Button>
        )}
        {onDelete && (
          <Button
            variant="destructive"
            onClick={() => onDelete(feature.id)}
          >
            Delete
          </Button>
        )}
      </div>
    </Card>
  );
}
```

## Database Migrations

### Create Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Description of changes"

# Create empty migration
alembic revision -m "Custom migration"
```

### Edit Migration

Edit the generated file in `alembic/versions/`:

```python
def upgrade() -> None:
    # Add upgrade operations
    op.create_table(
        'features',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(1024), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_features_name', 'features', ['name'])

def downgrade() -> None:
    # Add downgrade operations
    op.drop_index('idx_features_name', 'features')
    op.drop_table('features')
```

### Apply Migration

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade abc123

# Rollback one migration
alembic downgrade -1

# Rollback to specific version
alembic downgrade abc123

# Show current version
alembic current

# Show migration history
alembic history
```

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_api/test_auth.py

# Run specific test
pytest tests/test_api/test_auth.py::test_register_user

# Run with verbose output
pytest -v

# Run and stop on first failure
pytest -x
```

### Writing Tests

Example test file (`tests/test_api/test_features.py`):

```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_feature(client: AsyncClient, auth_headers: dict):
    """Test creating a feature."""
    response = await client.post(
        "/api/v1/features",
        headers=auth_headers,
        json={
            "name": "Test Feature",
            "description": "Test description"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Feature"
    assert "id" in data

@pytest.mark.asyncio
async def test_get_feature(client: AsyncClient, test_feature: dict):
    """Test getting a feature."""
    response = await client.get(f"/api/v1/features/{test_feature['id']}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_feature["id"]
```

### Frontend Tests

```bash
cd frontend

# Run tests (if configured)
npm test

# Run with coverage
npm run test:coverage
```

## Code Style and Linting

### Backend

```bash
# Format code with Black
black app/ tests/

# Sort imports with isort
isort app/ tests/

# Lint with flake8
flake8 app/ tests/

# Type checking with mypy
mypy app/

# Run all checks
black app/ && isort app/ && flake8 app/ && mypy app/
```

### Frontend

```bash
# Lint with ESLint
npm run lint

# Format with Prettier (if configured)
npx prettier --write "src/**/*.{ts,tsx}"

# Type check
npm run type-check
```

### Pre-commit Hooks

Install pre-commit hooks:

```bash
# Backend
cd backend
pip install pre-commit
pre-commit install

# This will run black, isort, flake8 before each commit
```

## Git Workflow

### Branch Naming

- Feature: `feature/add-user-authentication`
- Bug fix: `fix/video-upload-error`
- Hotfix: `hotfix/critical-security-patch`
- Refactor: `refactor/improve-database-queries`

### Commit Messages

Follow conventional commits:

```
type(scope): subject

body (optional)

footer (optional)
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (formatting)
- `refactor`: Code refactoring
- `test`: Tests
- `chore`: Build/tooling

Examples:

```bash
git commit -m "feat(api): add video upload endpoint"
git commit -m "fix(frontend): resolve timeline rendering issue"
git commit -m "docs: update API documentation"
```

### Pull Request Process

1. Create feature branch
2. Make changes and commit
3. Push to origin
4. Create pull request
5. Request review
6. Address feedback
7. Merge after approval

## Debugging

### Backend Debugging

**VS Code** (`launch.json`):

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "app.main:app",
        "--reload",
        "--host",
        "0.0.0.0",
        "--port",
        "8000"
      ],
      "jinja": true,
      "justMyCode": false
    }
  ]
}
```

**PyCharm:**
1. Run → Edit Configurations
2. Add Python configuration
3. Script path: uvicorn
4. Parameters: `app.main:app --reload`

**Print Debugging:**

```python
import logging
logger = logging.getLogger(__name__)

# In your code
logger.debug("Variable value: %s", variable)
logger.info("Processing started")
logger.error("Error occurred", exc_info=True)
```

### Frontend Debugging

**Browser DevTools:**
- Network tab for API calls
- Console for errors
- React DevTools for component state

**VS Code** (`launch.json`):

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Next.js",
      "type": "node",
      "request": "launch",
      "runtimeExecutable": "npm",
      "runtimeArgs": ["run", "dev"],
      "port": 3000
    }
  ]
}
```

## Common Tasks

### Reset Database

```bash
# Drop all tables
alembic downgrade base

# Re-create all tables
alembic upgrade head

# Seed test data
python scripts/seed_data.py
```

### Clear Redis Cache

```bash
docker-compose exec redis redis-cli FLUSHALL
```

### Restart All Services

```bash
docker-compose restart
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres

# Backend logs
tail -f logs/app.log
```

### Update Dependencies

```bash
# Backend
cd backend
poetry update

# Frontend
cd frontend
npm update
```

## Best Practices

1. **Write tests** for new features
2. **Document** complex logic
3. **Use type hints** in Python
4. **Follow** code style guidelines
5. **Review** your own code before PR
6. **Keep** commits atomic and focused
7. **Update** documentation as you go
8. **Don't commit** sensitive data
9. **Use** feature flags for WIP features
10. **Ask** for help when stuck

## Resources

- FastAPI: https://fastapi.tiangolo.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Next.js: https://nextjs.org/docs
- Celery: https://docs.celeryproject.org/
- PostgreSQL: https://www.postgresql.org/docs/

## Support

- GitHub Issues: https://github.com/yourusername/seed2-long-video-tasks/issues
- Team Chat: #development channel
- Email: dev@seed2video.com
