# Seed2 Video Transformer

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)

An AI-powered platform that transforms long-form video content into engaging short-form clips with automated transcription, scene detection, intelligent scripting, and AI-generated B-roll using Seedance 2.0 API.

## Overview

Seed2 Video Transformer is a comprehensive video processing platform designed for content creators who need to repurpose long videos (webinars, podcasts, tutorials) into platform-specific short clips for social media. The platform automates the entire workflow from upload to export, leveraging AI for transcription, script generation, and B-roll creation.

## Features

- **Video Upload & Processing**: Secure S3-based upload with automatic transcription using Whisper AI and scene detection
- **AI-Powered Transcription**: Accurate speech-to-text with word-level timestamps
- **Intelligent Scene Detection**: Automatic detection of scene changes and key moments
- **Script Generation**: AI-driven script creation optimized for different platforms (Instagram, TikTok, YouTube Shorts)
- **Seedance 2.0 Integration**: AI-generated B-roll and multi-shot video sequences
- **Visual Timeline Editor**: Drag-and-drop interface for composing short clips
- **Real-time Updates**: WebSocket-based progress notifications
- **Multi-format Export**: Support for MP4, MOV, WebM with platform-specific presets
- **Project Management**: Organize multiple videos and variations
- **Async Processing**: Celery-based background task queue for heavy operations

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js 14)                    │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────────┐  │
│  │ Upload   │ Analysis │ Script   │ Timeline │ Export       │  │
│  │ Page     │ View     │ Editor   │ Editor   │ Dashboard    │  │
│  └──────────┴──────────┴──────────┴──────────┴──────────────┘  │
│       │              │              │              │             │
│       └──────────────┴──────────────┴──────────────┘             │
│                      │ REST API + WebSocket                      │
└──────────────────────┼───────────────────────────────────────────┘
                       │
┌──────────────────────┼───────────────────────────────────────────┐
│                      ▼                                            │
│              FastAPI Backend                                      │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  API Layer (REST + WebSocket)                              │ │
│  │  - Authentication (JWT)                                     │ │
│  │  - Project Management                                       │ │
│  │  - Video Processing                                         │ │
│  │  - Script Generation                                        │ │
│  │  - Asset Management                                         │ │
│  │  - Composition & Export                                     │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Service Layer                                              │ │
│  │  - Storage (S3/MinIO)                                       │ │
│  │  - Seedance 2.0 API                                         │ │
│  │  - OpenAI (Script Generation)                               │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Background Workers (Celery)                                │ │
│  │  - Video Processing (FFmpeg, Whisper)                       │ │
│  │  - Scene Detection (PySceneDetect)                          │ │
│  │  - Seedance Generation                                      │ │
│  │  - Composition & Rendering                                  │ │
│  │  - Export Tasks                                             │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────┬───────────────────────────────────────────┘
                       │
┌──────────────────────┴───────────────────────────────────────────┐
│                     Infrastructure                                │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐  │
│  │ PostgreSQL   │ Redis        │ MinIO/S3     │ Seedance API │  │
│  │ (Database)   │ (Cache/Queue)│ (Storage)    │ (AI Video)   │  │
│  └──────────────┴──────────────┴──────────────┴──────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Category | Technologies |
|----------|-------------|
| **Backend** | FastAPI, Python 3.11+, SQLAlchemy 2.0, Alembic, Pydantic |
| **Frontend** | Next.js 14, React 18, TypeScript, Tailwind CSS, Zustand |
| **Database** | PostgreSQL 16, Redis 7 |
| **Storage** | MinIO (S3-compatible), AWS S3 |
| **Task Queue** | Celery, Redis (broker), Flower (monitoring) |
| **AI/ML** | OpenAI GPT-4, Whisper AI, Seedance 2.0 API |
| **Video Processing** | FFmpeg, OpenCV, PySceneDetect |
| **Real-time** | WebSockets, Redis Pub/Sub |
| **DevOps** | Docker, Docker Compose |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Launch with Docker Compose

```bash
# Clone the repository
git clone https://github.com/yourusername/seed2-long-video-tasks.git
cd seed2-long-video-tasks

# Create environment file
cp backend/.env.example backend/.env

# Update environment variables (see Environment Variables section)
# Required: OPENAI_API_KEY, SEEDANCE_API_KEY

# Start all services
cd backend
docker-compose up -d

# Check service health
docker-compose ps

# View logs
docker-compose logs -f api
```

Services will be available at:
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin)
- Flower (Celery Monitor): http://localhost:5555

### Run Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Update NEXT_PUBLIC_API_URL=http://localhost:8000

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Development Setup

For detailed development instructions, see [Development Guide](docs/development.md).

### Backend Development

```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install poetry
poetry install

# Start infrastructure only
docker-compose up -d postgres redis minio

# Run database migrations
alembic upgrade head

# Start FastAPI dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery worker (separate terminal)
celery -A app.workers.celery_app worker --loglevel=info

# Start Celery beat scheduler (separate terminal)
celery -A app.workers.celery_app beat --loglevel=info
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server with type checking
npm run dev

# Type check
npm run type-check

# Lint code
npm run lint

# Build for production
npm run build
```

## Project Structure

```
seed2-long-video-tasks/
├── backend/                    # FastAPI backend application
│   ├── alembic/               # Database migrations
│   ├── app/
│   │   ├── api/               # API routes
│   │   │   ├── v1/            # API version 1
│   │   │   │   ├── auth.py    # Authentication endpoints
│   │   │   │   ├── projects.py
│   │   │   │   ├── videos.py
│   │   │   │   ├── scripts.py
│   │   │   │   ├── generation.py
│   │   │   │   ├── compositions.py
│   │   │   │   └── exports.py
│   │   │   └── websocket.py   # WebSocket endpoint
│   │   ├── core/              # Core functionality
│   │   │   ├── security.py    # JWT, password hashing
│   │   │   ├── dependencies.py
│   │   │   └── exceptions.py
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   │   ├── storage_service.py
│   │   │   ├── seedance_service.py
│   │   │   └── auth_service.py
│   │   ├── workers/           # Celery tasks
│   │   │   ├── video_tasks.py
│   │   │   ├── seedance_tasks.py
│   │   │   ├── composition_tasks.py
│   │   │   └── export_tasks.py
│   │   ├── config.py          # Settings
│   │   ├── database.py        # Database setup
│   │   └── main.py            # FastAPI app
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/                   # Next.js frontend application
│   ├── src/
│   │   ├── app/               # Next.js app router
│   │   │   ├── (auth)/        # Authentication pages
│   │   │   ├── (dashboard)/   # Dashboard pages
│   │   │   └── layout.tsx
│   │   ├── components/        # React components
│   │   │   ├── ui/            # Reusable UI components
│   │   │   └── layout/        # Layout components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── stores/            # Zustand state management
│   │   ├── lib/               # Utilities
│   │   │   ├── api.ts         # API client
│   │   │   └── websocket.ts   # WebSocket client
│   │   └── types/             # TypeScript types
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.ts
├── docs/                       # Documentation
│   ├── api/                   # API documentation
│   ├── deployment.md
│   ├── development.md
│   ├── seedance-integration.md
│   └── data-flow.md
├── README.md
└── CHANGELOG.md
```

## Environment Variables

### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | PostgreSQL connection URL | `postgresql+asyncpg://...` | Yes |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` | Yes |
| `SECRET_KEY` | JWT secret key | - | Yes |
| `OPENAI_API_KEY` | OpenAI API key | - | Yes |
| `SEEDANCE_API_KEY` | Seedance 2.0 API key | - | Yes |
| `SEEDANCE_API_URL` | Seedance API endpoint | `https://api.seedance.com/v2` | No |
| `S3_ENDPOINT_URL` | S3/MinIO endpoint | `http://localhost:9000` | Yes |
| `S3_ACCESS_KEY` | S3 access key | `minioadmin` | Yes |
| `S3_SECRET_KEY` | S3 secret key | `minioadmin` | Yes |
| `S3_BUCKET_NAME` | S3 bucket name | `longvideo` | Yes |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` | No |
| `DEBUG` | Debug mode | `false` | No |

### Frontend (.env.local)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` | Yes |
| `NEXT_PUBLIC_WS_URL` | WebSocket URL | `ws://localhost:8000` | Yes |

## API Documentation

Full API documentation is available at:
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

For detailed API reference, see [API Documentation](docs/api/README.md).

### Key Endpoints

- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/projects` - Create project
- `POST /api/v1/videos/{project_id}/upload` - Initiate video upload
- `POST /api/v1/videos/{video_id}/process` - Process video
- `POST /api/v1/scripts/{project_id}/generate` - Generate script
- `POST /api/v1/generation/{project_id}/broll` - Generate B-roll
- `POST /api/v1/compositions/{project_id}` - Create composition
- `POST /api/v1/exports/{composition_id}` - Export video
- `WS /ws?token={jwt}` - WebSocket connection

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Backend: Follow PEP 8, use Black formatter (line length 100)
- Frontend: Follow ESLint rules, use Prettier formatter
- Commit messages: Use conventional commits format

### Testing

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm test
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Next.js](https://nextjs.org/) - React framework
- [Seedance 2.0](https://seedance.com/) - AI video generation
- [OpenAI](https://openai.com/) - GPT-4 and Whisper AI
- [FFmpeg](https://ffmpeg.org/) - Video processing

## Support

For questions and support:
- Open an issue on GitHub
- Email: support@seed2video.com
- Documentation: [docs/](docs/)

## Roadmap

- [ ] Multi-language transcription support
- [ ] Advanced timeline editing features
- [ ] Collaboration and team workspaces
- [ ] Analytics and performance metrics
- [ ] Mobile app (React Native)
- [ ] Plugin system for custom effects
- [ ] AI-powered highlight detection
- [ ] Social media direct publishing
