# System Architecture - Seed2 Video Transformer

## 1. High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      CLIENT LAYER                            │
│  ┌────────────────────────────────────────────────────────┐  │
│  │           Next.js 14 (App Router + TypeScript)          │  │
│  │  Landing | Auth | Dashboard | Upload | Analysis |       │  │
│  │  Scripts | Timeline Editor | Export | Settings           │  │
│  └───────────────────────┬────────────────────────────────┘  │
└──────────────────────────┼───────────────────────────────────┘
                           │ HTTPS + WebSocket (wss://)
┌──────────────────────────┼───────────────────────────────────┐
│                      API GATEWAY                             │
│  ┌───────────────────────┴────────────────────────────────┐  │
│  │              FastAPI (Python 3.11+)                      │  │
│  │  JWT Auth │ CORS │ Rate Limiting │ Request Logging      │  │
│  │  /api/v1/auth │ /api/v1/projects │ /api/v1/videos      │  │
│  │  /api/v1/scripts │ /api/v1/generation │ /api/v1/exports │  │
│  └──────────┬────────────────────┬────────────────────────┘  │
└─────────────┼────────────────────┼───────────────────────────┘
              │                    │
┌─────────────┼────────────────────┼───────────────────────────┐
│         PROCESSING LAYER         │                           │
│  ┌──────────┴──────────┐   ┌────┴───────────────┐           │
│  │   Celery Workers     │   │  Seedance 2.0 API  │           │
│  │  ┌─video_processing─┐│   │  (ByteDance Cloud) │           │
│  │  │ FFmpeg + Whisper  ││   │  - B-roll gen      │           │
│  │  ├─script_generation┤│   │  - Multi-shot       │           │
│  │  │ OpenAI GPT-4     ││   │  - 2K cinematic     │           │
│  │  ├─composition──────┤│   └────────────────────┘           │
│  │  │ Assembly Engine   ││                                    │
│  │  ├─export───────────┤│                                    │
│  │  │ Multi-format      ││                                    │
│  │  └─────────────────┘│                                    │
│  └─────────────────────┘                                    │
└──────────────┬───────────────────┬───────────────────────────┘
               │                   │
┌──────────────┼───────────────────┼───────────────────────────┐
│          DATA LAYER              │                           │
│  ┌───────────┴───┐  ┌───────────┴──┐  ┌──────────────────┐  │
│  │  PostgreSQL   │  │    Redis     │  │   MinIO (S3)     │  │
│  │  (Metadata,   │  │  (Task Queue,│  │  (Videos, Assets,│  │
│  │   Users, etc) │  │   Cache,     │  │   Exports, etc)  │  │
│  │               │  │   Sessions)  │  │                  │  │
│  └───────────────┘  └──────────────┘  └──────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## 2. Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 14 (App Router) | SSR + SPA web application |
| Frontend | TypeScript | Type safety |
| Frontend | Tailwind CSS | Utility-first styling |
| Frontend | Zustand | Client state management |
| Frontend | TanStack Query | Server state / API caching |
| Backend | Python 3.11+ | API and processing |
| Backend | FastAPI | Async REST API framework |
| Backend | SQLAlchemy 2.0 | Async ORM |
| Backend | Alembic | Database migrations |
| Backend | Celery | Distributed task queue |
| Backend | Pydantic v2 | Data validation |
| Database | PostgreSQL 15+ | Primary data store |
| Cache/Queue | Redis 7+ | Task queue broker + cache |
| Storage | MinIO (S3-compat) | Object storage for media |
| AI - Video | Seedance 2.0 API | Video generation |
| AI - Speech | OpenAI Whisper | Transcription |
| AI - Text | OpenAI GPT-4 | Script generation |
| Video | FFmpeg | Transcoding, composition |
| Video | PySceneDetect | Scene boundary detection |
| Monitoring | Flower | Celery task monitoring |
| Container | Docker + Compose | Containerization |

## 3. Backend Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                        # FastAPI app entry, CORS, middleware
│   ├── config.py                      # Pydantic Settings configuration
│   ├── database.py                    # Async SQLAlchemy engine/session
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py             # Combines all sub-routers
│   │   │   ├── auth.py               # POST /register, /login, /refresh
│   │   │   ├── users.py              # GET/PATCH /me
│   │   │   ├── projects.py           # CRUD /projects
│   │   │   ├── videos.py             # Upload, status, analysis
│   │   │   ├── scripts.py            # Generate, update, hooks
│   │   │   ├── assets.py             # List, extract, tag
│   │   │   ├── generation.py         # B-roll, multi-shot, status
│   │   │   ├── compositions.py       # Timeline CRUD
│   │   │   └── exports.py            # Create, status, download
│   │   └── websocket.py              # Real-time progress updates
│   ├── models/                        # SQLAlchemy 2.0 models
│   │   ├── base.py, user.py, project.py, video.py, transcript.py
│   │   ├── scene.py, script.py, asset.py, generation.py
│   │   ├── composition.py, export_job.py
│   │   └── __init__.py
│   ├── schemas/                       # Pydantic v2 schemas
│   │   ├── auth.py, user.py, project.py, video.py, script.py
│   │   ├── asset.py, generation.py, composition.py, export_job.py
│   │   └── __init__.py
│   ├── services/                      # Business logic
│   │   ├── auth_service.py, video_service.py, transcription_service.py
│   │   ├── scene_detection_service.py, script_generation_service.py
│   │   ├── asset_service.py, seedance_service.py
│   │   ├── composition_service.py, export_service.py, storage_service.py
│   │   └── __init__.py
│   ├── workers/                       # Celery tasks
│   │   ├── celery_app.py, video_tasks.py, seedance_tasks.py
│   │   ├── composition_tasks.py, export_tasks.py
│   │   └── __init__.py
│   ├── core/                          # Cross-cutting concerns
│   │   ├── security.py, exceptions.py, middleware.py, dependencies.py
│   │   └── __init__.py
│   └── utils/
│       ├── ffmpeg.py, file_utils.py
│       └── __init__.py
├── alembic/                           # Database migrations
├── tests/                             # Test suite
├── pyproject.toml                     # Dependencies
├── Dockerfile                         # Multi-stage build
└── docker-compose.yml                 # Full stack
```

## 4. Frontend Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx                 # Root layout with providers
│   │   ├── page.tsx                   # Landing page
│   │   ├── globals.css                # Tailwind + custom styles
│   │   ├── providers.tsx              # React Query + WebSocket providers
│   │   ├── (auth)/
│   │   │   ├── layout.tsx             # Auth layout (centered)
│   │   │   ├── login/page.tsx
│   │   │   └── register/page.tsx
│   │   └── (dashboard)/
│   │       ├── layout.tsx             # Dashboard layout (sidebar + header)
│   │       ├── page.tsx               # Dashboard overview
│   │       ├── upload/page.tsx        # Upload wizard
│   │       ├── settings/page.tsx      # User settings
│   │       └── projects/
│   │           ├── page.tsx           # Project list
│   │           └── [id]/
│   │               ├── page.tsx       # Project detail
│   │               ├── analysis/page.tsx
│   │               ├── scripts/page.tsx
│   │               ├── editor/page.tsx
│   │               └── export/page.tsx
│   ├── components/
│   │   ├── ui/                        # Base: Button, Input, Card, Badge, Progress, etc.
│   │   ├── layout/                    # Sidebar, Header
│   │   ├── video/                     # VideoPlayer, UploadZone, ProcessingStatus
│   │   ├── timeline/                  # TimelineEditor, Track, Clip, PlaybackControls
│   │   ├── scripts/                   # ScriptCard, HookSelector
│   │   ├── assets/                    # AssetGrid, AssetCard
│   │   └── export/                    # ExportProfileCard, ExportProgress
│   ├── hooks/                         # useAuth, useProjects, useVideo, useTimeline, useWebSocket, useExport
│   ├── lib/                           # api.ts, websocket.ts, utils.ts, cn.ts
│   ├── stores/                        # authStore.ts, projectStore.ts, timelineStore.ts (Zustand)
│   └── types/                         # index.ts (all TypeScript interfaces)
├── package.json, tsconfig.json, tailwind.config.ts, next.config.js, Dockerfile
```

## 5. Database Schema

Write FULL CREATE TABLE statements:

```sql
-- Enums
CREATE TYPE subscription_tier AS ENUM ('free', 'pro', 'enterprise');
CREATE TYPE video_status AS ENUM ('uploading', 'processing', 'completed', 'failed');
CREATE TYPE asset_type AS ENUM ('frame', 'audio_clip', 'video_clip', 'generated_broll');
CREATE TYPE generation_type AS ENUM ('broll', 'multishot', 'transition');
CREATE TYPE generation_status AS ENUM ('queued', 'processing', 'completed', 'failed', 'cancelled');
CREATE TYPE export_status AS ENUM ('queued', 'processing', 'completed', 'failed', 'cancelled');
CREATE TYPE moment_type AS ENUM ('hook', 'action', 'emotion', 'statement', 'visual');
CREATE TYPE script_style AS ENUM ('educational', 'entertaining', 'promotional', 'documentary');
CREATE TYPE platform_type AS ENUM ('tiktok', 'reels', 'shorts', 'linkedin', 'custom');

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    subscription_tier subscription_tier DEFAULT 'free',
    email_verified BOOLEAN DEFAULT FALSE,
    storage_used_bytes BIGINT DEFAULT 0,
    storage_limit_bytes BIGINT DEFAULT 10737418240,  -- 10GB default
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_users_email ON users(email);

-- Projects
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    source_video_id UUID,
    thumbnail_url TEXT,
    status VARCHAR(50) DEFAULT 'draft',
    tags JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_tags ON projects USING GIN(tags);

-- Videos
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    file_name VARCHAR(500) NOT NULL,
    file_size BIGINT NOT NULL,
    file_path TEXT NOT NULL,
    mime_type VARCHAR(100) NOT NULL,
    duration DECIMAL(10,2),
    resolution VARCHAR(20),
    fps INTEGER,
    codec VARCHAR(50),
    bitrate INTEGER,
    thumbnail_url TEXT,
    status video_status DEFAULT 'uploading',
    processing_progress INTEGER DEFAULT 0,
    processing_error TEXT,
    uploaded_at TIMESTAMPTZ,
    processed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_videos_user_id ON videos(user_id);
CREATE INDEX idx_videos_status ON videos(status);

-- Transcripts
CREATE TABLE transcripts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID UNIQUE NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    language VARCHAR(10) DEFAULT 'en',
    confidence DECIMAL(4,3),
    segments JSONB NOT NULL DEFAULT '[]',
    speakers_count INTEGER DEFAULT 1,
    full_text TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_transcripts_video_id ON transcripts(video_id);

-- Scenes
CREATE TABLE scenes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    sequence_number INTEGER NOT NULL,
    start_time DECIMAL(10,3) NOT NULL,
    end_time DECIMAL(10,3) NOT NULL,
    duration DECIMAL(10,3) GENERATED ALWAYS AS (end_time - start_time) STORED,
    thumbnail_url TEXT,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_scenes_video_id ON scenes(video_id);
CREATE INDEX idx_scenes_start_time ON scenes(start_time);

-- Key Moments
CREATE TABLE key_moments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    start_time DECIMAL(10,3) NOT NULL,
    end_time DECIMAL(10,3) NOT NULL,
    score INTEGER CHECK (score >= 0 AND score <= 100),
    type moment_type NOT NULL,
    description TEXT NOT NULL,
    thumbnail_url TEXT,
    bookmarked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_key_moments_video_id ON key_moments(video_id);
CREATE INDEX idx_key_moments_score ON key_moments(score DESC);

-- Scripts
CREATE TABLE scripts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    moment_id UUID REFERENCES key_moments(id) ON DELETE SET NULL,
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    hook TEXT NOT NULL,
    body TEXT NOT NULL,
    cta TEXT,
    target_duration INTEGER,
    platform platform_type DEFAULT 'tiktok',
    style script_style DEFAULT 'educational',
    engagement_score INTEGER CHECK (engagement_score >= 0 AND engagement_score <= 100),
    suggested_scenes JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_scripts_project_id ON scripts(project_id);
CREATE INDEX idx_scripts_moment_id ON scripts(moment_id);

-- Hooks
CREATE TABLE hooks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    script_id UUID REFERENCES scripts(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    type VARCHAR(50) NOT NULL,
    effectiveness_score INTEGER CHECK (effectiveness_score >= 0 AND effectiveness_score <= 100),
    duration DECIMAL(4,2),
    favorited BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_hooks_script_id ON hooks(script_id);

-- Assets
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    type asset_type NOT NULL,
    file_path TEXT NOT NULL,
    url TEXT NOT NULL,
    thumbnail_url TEXT,
    timestamp DECIMAL(10,3),
    duration DECIMAL(10,3),
    file_size BIGINT,
    format VARCHAR(20),
    resolution VARCHAR(20),
    tags JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    usage_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_assets_video_id ON assets(video_id);
CREATE INDEX idx_assets_project_id ON assets(project_id);
CREATE INDEX idx_assets_type ON assets(type);
CREATE INDEX idx_assets_tags ON assets USING GIN(tags);

-- Generations (Seedance 2.0 jobs)
CREATE TABLE generations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    type generation_type NOT NULL,
    prompt TEXT NOT NULL,
    reference_images JSONB DEFAULT '[]',
    reference_videos JSONB DEFAULT '[]',
    reference_audio JSONB DEFAULT '[]',
    parameters JSONB NOT NULL DEFAULT '{}',
    status generation_status DEFAULT 'queued',
    progress INTEGER DEFAULT 0,
    queue_position INTEGER,
    estimated_time INTEGER,
    result_asset_id UUID REFERENCES assets(id) ON DELETE SET NULL,
    result_url TEXT,
    error_message TEXT,
    seedance_job_id VARCHAR(255),
    cost DECIMAL(10,4),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ
);
CREATE INDEX idx_generations_user_id ON generations(user_id);
CREATE INDEX idx_generations_project_id ON generations(project_id);
CREATE INDEX idx_generations_status ON generations(status);

-- Compositions (Timeline data)
CREATE TABLE compositions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID UNIQUE NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    duration DECIMAL(10,3),
    resolution VARCHAR(20) DEFAULT '1080x1920',
    aspect_ratio VARCHAR(10) DEFAULT '9:16',
    fps INTEGER DEFAULT 30,
    timeline_data JSONB NOT NULL DEFAULT '{"tracks": []}',
    version INTEGER DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_compositions_project_id ON compositions(project_id);

-- Export Jobs
CREATE TABLE export_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    profiles JSONB NOT NULL DEFAULT '[]',
    watermark_config JSONB,
    status export_status DEFAULT 'queued',
    progress INTEGER DEFAULT 0,
    current_profile VARCHAR(50),
    estimated_time INTEGER,
    results JSONB DEFAULT '[]',
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ
);
CREATE INDEX idx_export_jobs_project_id ON export_jobs(project_id);
CREATE INDEX idx_export_jobs_user_id ON export_jobs(user_id);
CREATE INDEX idx_export_jobs_status ON export_jobs(status);

-- Celery Task Tracking
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    celery_task_id VARCHAR(255) UNIQUE,
    task_name VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    result JSONB,
    error TEXT,
    entity_type VARCHAR(50),
    entity_id UUID,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_tasks_celery_task_id ON tasks(celery_task_id);
CREATE INDEX idx_tasks_entity ON tasks(entity_type, entity_id);
```

## 6. Video Processing Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│ STAGE 1: INGESTION                                          │
│  • Accept upload (MP4, MOV, AVI, WebM, MKV)                │
│  • Validate format & size (max 5GB, 120 min)               │
│  • Store raw file in MinIO (bucket: raw-videos)            │
│  • Extract metadata (FFprobe)                              │
│  • Generate thumbnail                                       │
│  Tech: FFmpeg, MinIO SDK                                    │
│  Time: ~5% of video duration                               │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 2: UNDERSTANDING (parallel tasks)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Transcription │  │Scene Detect  │  │ Face Detection   │  │
│  │ (Whisper)     │  │(PySceneDetect│  │ (OpenCV/dlib)    │  │
│  │ → segments    │  │ → boundaries │  │ → face tracks    │  │
│  │ → speakers    │  │ → thumbnails │  │ → speaker IDs    │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│  Tech: OpenAI Whisper, PySceneDetect, OpenCV                │
│  Time: ~30% of video duration (parallel)                    │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 3: ANALYSIS & SCRIPT GENERATION                       │
│  • Identify key moments (emotion, action, statements)       │
│  • Score moments for virality potential (0-100)            │
│  • Generate 3-5 script variations per moment               │
│  • Create hooks, body, CTAs                                │
│  • Suggest B-roll needs                                    │
│  Tech: OpenAI GPT-4, custom scoring algorithm               │
│  Time: ~10% of video duration                              │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 4: ASSET EXTRACTION                                   │
│  • Extract keyframes at scene boundaries                   │
│  • Extract audio segments for highlights                   │
│  • Extract video clips for Seedance 2.0 input              │
│  • Prepare reference materials (up to 9 images,            │
│    3 video clips, 3 audio clips for Seedance)              │
│  Tech: FFmpeg, Pydub                                        │
│  Time: ~15% of video duration                              │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 5: SEEDANCE 2.0 GENERATION (on-demand)               │
│  • Generate B-roll clips (2-8 seconds each)                │
│  • Generate multi-shot sequences (2-4 shots)               │
│  • Native audio-video sync                                 │
│  • 2K cinematic output                                     │
│  • Store results in MinIO (bucket: generated-assets)       │
│  Tech: Seedance 2.0 API                                     │
│  Time: 30-90 seconds per 5-second clip                     │
└─────────────────────────────────────────────────────────────┘
```

## 7. API Endpoints Summary

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| POST | /api/v1/auth/register | Register new user | No |
| POST | /api/v1/auth/login | Login, get JWT tokens | No |
| POST | /api/v1/auth/refresh | Refresh access token | No |
| POST | /api/v1/auth/logout | Invalidate tokens | Yes |
| GET | /api/v1/users/me | Get current user profile | Yes |
| PATCH | /api/v1/users/me | Update user profile | Yes |
| GET | /api/v1/projects | List user projects | Yes |
| POST | /api/v1/projects | Create new project | Yes |
| GET | /api/v1/projects/{id} | Get project details | Yes |
| PATCH | /api/v1/projects/{id} | Update project | Yes |
| DELETE | /api/v1/projects/{id} | Delete project | Yes |
| POST | /api/v1/projects/{id}/duplicate | Duplicate project | Yes |
| POST | /api/v1/videos/upload/initiate | Start multipart upload | Yes |
| POST | /api/v1/videos/upload/{id}/complete | Complete upload | Yes |
| GET | /api/v1/videos/{id}/status | Get processing status | Yes |
| GET | /api/v1/videos/{id}/analysis | Get analysis results | Yes |
| PATCH | /api/v1/videos/{id}/transcription | Update transcription | Yes |
| POST | /api/v1/videos/{id}/extract-frames | Extract key frames | Yes |
| POST | /api/v1/videos/{id}/extract-audio | Extract audio segment | Yes |
| POST | /api/v1/videos/{vid}/moments/{mid}/scripts | Generate scripts | Yes |
| POST | /api/v1/scripts/{id}/hooks | Generate hook variations | Yes |
| PATCH | /api/v1/scripts/{id} | Update script | Yes |
| GET | /api/v1/projects/{id}/assets | List project assets | Yes |
| POST | /api/v1/assets/tag | Tag assets | Yes |
| GET | /api/v1/assets/{id} | Get asset details | Yes |
| POST | /api/v1/generation/broll | Generate B-roll | Yes |
| POST | /api/v1/generation/multishot | Generate multi-shot | Yes |
| GET | /api/v1/generation/{id} | Get generation status | Yes |
| DELETE | /api/v1/generation/{id} | Cancel generation | Yes |
| POST | /api/v1/compositions | Create composition | Yes |
| GET | /api/v1/compositions/{id} | Get composition | Yes |
| PATCH | /api/v1/compositions/{id} | Update timeline | Yes |
| POST | /api/v1/projects/{id}/export | Create export job | Yes |
| GET | /api/v1/exports/{id} | Get export status | Yes |
| GET | /api/v1/exports/{id}/download | Download export | Yes |
| GET | /api/v1/exports | List export jobs | Yes |
| WS | /ws?token=JWT | Real-time updates | Yes |

## 8. WebSocket Events

```json
// Client → Server
{ "type": "subscribe", "channel": "video:{video_id}" }
{ "type": "subscribe", "channel": "generation:{generation_id}" }
{ "type": "subscribe", "channel": "export:{export_job_id}" }
{ "type": "unsubscribe", "channel": "video:{video_id}" }

// Server → Client
{ "type": "video.processing.started", "video_id": "...", "stages": [...] }
{ "type": "video.processing.progress", "video_id": "...", "stage": "transcription", "progress": 75 }
{ "type": "video.processing.completed", "video_id": "...", "analysis": {...} }
{ "type": "video.processing.failed", "video_id": "...", "error": "..." }

{ "type": "generation.started", "generation_id": "..." }
{ "type": "generation.progress", "generation_id": "...", "progress": 50 }
{ "type": "generation.completed", "generation_id": "...", "result_url": "..." }
{ "type": "generation.failed", "generation_id": "...", "error": "..." }

{ "type": "export.started", "export_job_id": "...", "profile": "tiktok" }
{ "type": "export.progress", "export_job_id": "...", "profile": "tiktok", "progress": 80 }
{ "type": "export.completed", "export_job_id": "...", "download_urls": [...] }
{ "type": "export.failed", "export_job_id": "...", "error": "..." }
```

## 9. Docker Compose Configuration

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: seed2
      POSTGRES_PASSWORD: seed2_dev_password
      POSTGRES_DB: seed2_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U seed2"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://seed2:seed2_dev_password@postgres:5432/seed2_db
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=minioadmin
      - MINIO_SECRET_KEY=minioadmin
      - MINIO_USE_SSL=false
      - JWT_SECRET_KEY=dev-secret-change-in-production
      - SEEDANCE_API_KEY=${SEEDANCE_API_KEY:-mock}
      - OPENAI_API_KEY=${OPENAI_API_KEY:-mock}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      minio:
        condition: service_healthy
    volumes:
      - ./backend:/app

  celery-worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A app.workers.celery_app worker -l info -Q video_processing,seedance_generation,composition,export -c 4
    environment:
      - DATABASE_URL=postgresql+asyncpg://seed2:seed2_dev_password@postgres:5432/seed2_db
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=minioadmin
      - MINIO_SECRET_KEY=minioadmin
      - SEEDANCE_API_KEY=${SEEDANCE_API_KEY:-mock}
      - OPENAI_API_KEY=${OPENAI_API_KEY:-mock}
    depends_on:
      - backend

  celery-beat:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A app.workers.celery_app beat -l info
    environment:
      - DATABASE_URL=postgresql+asyncpg://seed2:seed2_dev_password@postgres:5432/seed2_db
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - backend

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
      - NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
    depends_on:
      - backend

  flower:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A app.workers.celery_app flower --port=5555
    ports:
      - "5555:5555"
    environment:
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis

volumes:
  postgres_data:
  redis_data:
  minio_data:
```

## 10. Environment Variables

### Backend (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL async connection string | postgresql+asyncpg://seed2:password@localhost:5432/seed2_db |
| REDIS_URL | Redis connection string | redis://localhost:6379/0 |
| JWT_SECRET_KEY | Secret for JWT signing | (required, no default) |
| JWT_ACCESS_TOKEN_EXPIRE_MINUTES | Access token TTL | 60 |
| JWT_REFRESH_TOKEN_EXPIRE_DAYS | Refresh token TTL | 30 |
| MINIO_ENDPOINT | MinIO/S3 endpoint | localhost:9000 |
| MINIO_ACCESS_KEY | MinIO access key | minioadmin |
| MINIO_SECRET_KEY | MinIO secret key | minioadmin |
| MINIO_USE_SSL | Use SSL for MinIO | false |
| MINIO_BUCKET_RAW | Raw video bucket | raw-videos |
| MINIO_BUCKET_PROCESSED | Processed video bucket | processed-videos |
| MINIO_BUCKET_ASSETS | Assets bucket | assets |
| MINIO_BUCKET_EXPORTS | Exports bucket | exports |
| SEEDANCE_API_KEY | Seedance 2.0 API key | (required for production) |
| SEEDANCE_API_URL | Seedance 2.0 API base URL | https://api.seedance.ai/v2 |
| OPENAI_API_KEY | OpenAI API key for script gen | (required for production) |
| OPENAI_MODEL | GPT model for scripts | gpt-4 |
| CORS_ORIGINS | Allowed CORS origins | ["http://localhost:3000"] |
| LOG_LEVEL | Logging level | INFO |

### Frontend (.env.local)

| Variable | Description | Default |
|----------|-------------|---------|
| NEXT_PUBLIC_API_URL | Backend API base URL | http://localhost:8000 |
| NEXT_PUBLIC_WS_URL | WebSocket URL | ws://localhost:8000/ws |
| NEXT_PUBLIC_APP_NAME | Application name | Seed2 Video Transformer |

## 11. Security Architecture

### Authentication Flow
```
1. User registers → password hashed with bcrypt (cost 12)
2. User logs in → server returns JWT access_token (1h) + refresh_token (30d)
3. Client sends Authorization: Bearer {access_token} with each request
4. access_token expires → client calls /auth/refresh with refresh_token
5. Server rotates refresh_token on each refresh (one-time use)
6. User logs out → refresh_token invalidated server-side
```

### Authorization
- All endpoints (except auth) require valid JWT
- Resource ownership verified: user can only access their own projects/videos/assets
- Dependency injection: `get_current_user()` extracts user from JWT in every route
- Admin endpoints protected by role check

### Data Protection
- Passwords: bcrypt with cost factor 12
- At rest: MinIO server-side encryption (SSE-S3)
- In transit: TLS 1.3 for all connections
- S3 presigned URLs: 1-hour expiry for downloads
- No PII in logs

### Rate Limiting
- Standard endpoints: 100 req/min per user
- Generation endpoints: 10 req/min per user
- Upload endpoints: 20 req/min per user
- Auth endpoints: 5 req/min per IP (brute-force protection)

## 12. Scalability Strategy

### Horizontal Scaling
- **API servers**: Stateless, scale behind load balancer
- **Celery workers**: Scale independently per queue
  - `video_processing`: CPU-intensive, scale based on queue depth
  - `seedance_generation`: API-bound, scale based on rate limits
  - `composition`: CPU-intensive, scale with video_processing
  - `export`: I/O-intensive, separate scaling
- **Frontend**: Stateless, deploy to CDN (Vercel/Cloudflare)

### Caching Strategy
- **Redis L1**: JWT blacklist, user sessions, rate limit counters
- **Redis L2**: Transcript cache, frequently accessed project data
- **CDN**: Static assets, exported videos, thumbnails

### Database Optimization
- Connection pooling (SQLAlchemy pool_size=20, max_overflow=40)
- Read replicas for analytics queries
- JSONB indexes (GIN) for tags and timeline data
- Partitioning for tasks table (by created_at)

### Target Capacity
| Metric | MVP | Phase 1 | Phase 2 |
|--------|-----|---------|---------|
| Concurrent Users | 100 | 1,000 | 5,000 |
| Videos/Month | 10,000 | 100,000 | 500,000 |
| Storage | 10TB | 100TB | 500TB |
| API Requests/sec | 100 | 1,000 | 5,000 |
