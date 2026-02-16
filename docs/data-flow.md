# Data Flow Documentation

Complete documentation of data flows through the Seed2 Video Transformer platform.

## Table of Contents

1. [Overview](#overview)
2. [Video Upload Flow](#video-upload-flow)
3. [Video Processing Pipeline](#video-processing-pipeline)
4. [Script Generation Flow](#script-generation-flow)
5. [Seedance Generation Flow](#seedance-generation-flow)
6. [Composition and Export Flow](#composition-and-export-flow)
7. [Real-time Updates](#real-time-updates)
8. [Data Models](#data-models)
9. [State Transitions](#state-transitions)

## Overview

The platform processes data through several interconnected pipelines:

```
Upload → Processing → Analysis → Script Generation → AI Generation → Composition → Export
   ↓         ↓           ↓              ↓                  ↓             ↓          ↓
  S3      Database   Database      Database          Database      Database   Database
                                                                                   ↓
                                                                                  S3
```

All pipelines operate asynchronously using Celery workers, with real-time progress updates via WebSocket.

## Video Upload Flow

### Overview

Direct-to-S3 upload using presigned URLs to minimize server load.

### Flow Diagram

```
┌─────────┐
│ Client  │
└────┬────┘
     │
     │ 1. POST /videos/{project_id}/upload
     │    { filename, file_size, mime_type }
     ↓
┌─────────────┐
│   API       │
│  (FastAPI)  │
└──────┬──────┘
       │
       │ 2. Create video record
       ↓
┌─────────────┐
│  PostgreSQL │
└──────┬──────┘
       │
       │ 3. Generate presigned URL
       ↓
┌─────────────┐
│ S3/MinIO    │
└──────┬──────┘
       │
       │ 4. Return upload_url
       ↓
┌─────────┐
│ Client  │
└────┬────┘
     │
     │ 5. PUT video to upload_url
     ↓
┌─────────────┐
│ S3/MinIO    │
└──────┬──────┘
       │
       │ 6. Upload complete
       ↓
┌─────────┐
│ Client  │
└────┬────┘
     │
     │ 7. POST /videos/{video_id}/process
     ↓
┌─────────────┐
│   API       │
└──────┬──────┘
       │
       │ 8. Queue processing task
       ↓
┌─────────────┐
│   Celery    │
│   Worker    │
└─────────────┘
```

### Step-by-Step

**Step 1: Initiate Upload**

Client requests presigned URL:

```http
POST /api/v1/videos/1/upload
Content-Type: application/json

{
  "filename": "webinar-2024.mp4",
  "file_size": 524288000,
  "mime_type": "video/mp4"
}
```

**Step 2: Create Database Record**

API creates video record with pending status.

**Step 3: Generate Presigned URL**

```python
from app.services.storage_service import StorageService

storage = StorageService()
upload_url, expires_at = storage.generate_presigned_upload_url(
    file_path="projects/1/videos/webinar-2024.mp4",
    expires_in=3600  # 1 hour
)
```

**Step 4: Return Response**

```json
{
  "video_id": 1,
  "upload_url": "https://s3.amazonaws.com/bucket/projects/1/videos/webinar-2024.mp4?X-Amz-...",
  "expires_at": "2024-02-16T11:00:00Z"
}
```

**Step 5: Direct Upload to S3**

Client uploads directly to S3 using PUT request.

**Step 6: Trigger Processing**

```http
POST /api/v1/videos/1/process
```

**Step 7: Queue Celery Task**

```python
from app.workers.video_tasks import process_video_task

process_video_task.delay(video_id=1)
```

### Data Transformations

| Stage | Input | Output | Storage |
|-------|-------|--------|---------|
| Upload Request | File metadata | Video ID + Upload URL | PostgreSQL |
| S3 Upload | Video file | S3 object | S3 |
| Processing Queue | Video ID | Task ID | Redis |

## Video Processing Pipeline

### Overview

Parallel processing of video analysis tasks.

### Flow Diagram

```
┌─────────────────┐
│ process_video   │
│   (Celery)      │
└────────┬────────┘
         │
         ├─────────────────┬─────────────────┐
         │                 │                 │
         ↓                 ↓                 ↓
┌────────────────┐ ┌──────────────┐ ┌────────────────┐
│ Extract        │ │ Transcribe   │ │ Detect Scenes  │
│ Metadata       │ │ (Whisper)    │ │ (PySceneDetect)│
│ (FFmpeg)       │ │              │ │                │
└────────┬───────┘ └──────┬───────┘ └────────┬───────┘
         │                 │                  │
         ↓                 ↓                  ↓
┌─────────────────────────────────────────────────┐
│              Update Database                     │
│  - Video metadata (duration, resolution, fps)    │
│  - Transcript with word-level timestamps         │
│  - Scene boundaries and keyframes                │
└─────────────────────────────────────────────────┘
         │
         ↓
┌─────────────────┐
│ Send WebSocket  │
│ Update          │
└─────────────────┘
```

### Processing Steps

**1. Extract Metadata**

Uses FFmpeg to probe video file and extract:
- Duration
- Resolution (width x height)
- Frame rate (FPS)
- Bitrate
- Codec information

**2. Transcribe Audio**

Uses OpenAI Whisper to:
- Extract audio from video
- Transcribe speech to text
- Generate word-level timestamps
- Detect language

**3. Detect Scenes**

Uses PySceneDetect to:
- Analyze frame differences
- Identify scene boundaries
- Calculate scene durations
- Extract keyframes

**4. Update Database**

Saves all extracted data to PostgreSQL:
- Updates video record with metadata
- Creates transcript record with segments
- Creates scene records with timestamps

**5. Send WebSocket Update**

Notifies user of completion via WebSocket connection.

### Performance Considerations

- **Parallel Processing**: Metadata, transcription, and scene detection run in parallel
- **Chunking**: Large videos are processed in chunks
- **Caching**: FFmpeg probes are cached
- **Resource Limits**: Maximum 4 concurrent video processing tasks

## Script Generation Flow

### Overview

AI-powered script generation from video transcript.

### Flow Diagram

```
┌──────────────┐
│   Client     │
└──────┬───────┘
       │
       │ POST /scripts/{project_id}/generate
       ↓
┌──────────────┐
│     API      │
└──────┬───────┘
       │
       │ 1. Fetch transcript
       ↓
┌──────────────┐
│  PostgreSQL  │
└──────┬───────┘
       │
       │ 2. Build prompt
       ↓
┌──────────────┐
│   OpenAI     │
│   GPT-4      │
└──────┬───────┘
       │
       │ 3. Generate script
       ↓
┌──────────────┐
│  Parse &     │
│  Structure   │
└──────┬───────┘
       │
       │ 4. Extract scenes
       ↓
┌──────────────┐
│  PostgreSQL  │
│  (Save)      │
└──────┬───────┘
       │
       │ 5. Return script
       ↓
┌──────────────┐
│   Client     │
└──────────────┘
```

### Prompt Engineering

The script generation uses a structured prompt that includes:
- Source transcript text
- Target platform (Instagram, TikTok, YouTube)
- Desired duration
- Tone preferences
- Platform-specific requirements

Platform-specific guidelines:

**Instagram Reels:**
- Duration: 15-90 seconds
- Start with powerful hook in first 3 seconds
- Fast-paced, engaging content
- Use trending sounds and effects

**TikTok:**
- Duration: 15-180 seconds
- Immediate hook to create curiosity
- Authentic, entertaining style
- Text overlay optimization

**YouTube Shorts:**
- Duration: 15-60 seconds
- Strong opening with clear value proposition
- Professional but engaging
- Optimize for viewer retention

### Response Structure

Generated scripts include:
- Title
- Hook (0-3 seconds)
- Value proposition (3-10 seconds)
- Main content (10-50 seconds)
- Call-to-action (final seconds)
- Scene breakdowns with timestamps
- Visual suggestions
- Voice-over scripts
- Recommended hashtags

### Database Storage

Script data is stored across multiple tables:
- Script metadata (title, platform, duration)
- Scene breakdowns (start/end times, content)
- Visual notes and suggestions
- Voice-over scripts

## Seedance Generation Flow

### Overview

AI video generation using Seedance 2.0 API.

### Flow Diagram

```
┌──────────────┐
│   Client     │
└──────┬───────┘
       │
       │ POST /generation/{project_id}/broll
       ↓
┌──────────────┐
│     API      │
└──────┬───────┘
       │
       │ 1. Create generation record
       ↓
┌──────────────┐
│  PostgreSQL  │
└──────┬───────┘
       │
       │ 2. Call Seedance API
       ↓
┌──────────────┐
│  Seedance    │
│   API        │
└──────┬───────┘
       │
       │ 3. Queue generation job
       ↓
┌──────────────┐
│  Seedance    │
│  Servers     │
└──────┬───────┘
       │
       │ 4. Webhook callback
       │    (when complete)
       ↓
┌──────────────┐
│  Webhook     │
│  Handler     │
└──────┬───────┘
       │
       │ 5. Download video
       ↓
┌──────────────┐
│  S3/MinIO    │
└──────┬───────┘
       │
       │ 6. Update database
       ↓
┌──────────────┐
│  PostgreSQL  │
└──────┬───────┘
       │
       │ 7. Notify user
       ↓
┌──────────────┐
│  WebSocket   │
└──────────────┘
```

### Generation Types

**B-Roll Generation:**
- Single-shot video clips (3-10 seconds)
- Used for supplemental footage
- Configurable aspect ratio, quality, style
- Custom prompts for specific content

**Multi-Shot Generation:**
- Multiple connected shots with transitions
- 2-10 shots per sequence
- Various transition types (fade, dissolve, wipe)
- Maintains consistent style across shots

### Webhook Processing

When Seedance completes generation:
1. Receives webhook callback
2. Downloads generated video
3. Uploads to platform S3 storage
4. Creates asset record in database
5. Updates generation status
6. Notifies user via WebSocket

## Composition and Export Flow

### Overview

Combining clips and assets into final video.

### Flow Diagram

```
┌──────────────┐
│   Client     │
└──────┬───────┘
       │
       │ POST /compositions/{project_id}
       ↓
┌──────────────┐
│     API      │
└──────┬───────┘
       │
       │ 1. Create composition
       ↓
┌──────────────┐
│  PostgreSQL  │
└──────┬───────┘
       │
       │ POST /exports/{composition_id}
       ↓
┌──────────────┐
│  Queue       │
│  Export Task │
└──────┬───────┘
       │
       ↓
┌──────────────────────────────────────┐
│         Celery Worker                 │
│                                       │
│  1. Download assets from S3           │
│  2. Apply effects/transitions         │
│  3. Render with FFmpeg                │
│  4. Upload to S3                      │
│  5. Update database                   │
└──────┬────────────────────────────────┘
       │
       │ Progress updates
       ↓
┌──────────────┐
│  WebSocket   │
└──────────────┘
```

### Composition Structure

Compositions use a multi-track timeline:

**Video Track:**
- Source video clips
- Generated B-roll
- Transitions between clips

**Audio Track:**
- Original audio
- Background music
- Voice-overs

**Text Track:**
- Titles and captions
- Lower thirds
- Call-to-action overlays

**Effects Track:**
- Filters and color grading
- Animations
- Special effects

### Export Process

1. **Asset Collection**: Downloads all required files from S3
2. **Timeline Processing**: Applies timing, transitions, and effects
3. **Rendering**: Uses FFmpeg to encode final video
4. **Quality Control**: Validates output file
5. **Upload**: Stores final video in S3
6. **Cleanup**: Removes temporary files

### Export Presets

**Platform Presets:**
- Instagram: 1080x1920, 30fps, 5Mbps
- TikTok: 1080x1920, 30fps, 5Mbps
- YouTube: 1080x1920, 60fps, 8Mbps

**Quality Presets:**
- 1080p: 1920x1080, 30fps, 8Mbps
- 720p: 1280x720, 30fps, 5Mbps
- 480p: 854x480, 30fps, 2.5Mbps

## Real-time Updates

### WebSocket Connection

Clients establish WebSocket connection with JWT authentication for real-time updates.

### Update Types

**Video Processing:**
```json
{
  "type": "video_processing",
  "data": {
    "video_id": 1,
    "status": "processing",
    "progress": 65.5,
    "stage": "transcription"
  }
}
```

**Generation Update:**
```json
{
  "type": "generation_update",
  "data": {
    "generation_id": 1,
    "status": "completed",
    "result_url": "projects/1/generated/abc123.mp4"
  }
}
```

**Export Progress:**
```json
{
  "type": "export_progress",
  "data": {
    "export_id": 1,
    "progress": 75.0,
    "estimated_time_remaining": 30
  }
}
```

## Data Models

### Key Relationships

```
User
  └── Projects
       ├── Videos
       │    ├── Transcript
       │    └── Scenes
       ├── Scripts
       │    └── ScriptScenes
       ├── Generations
       ├── Assets
       ├── Compositions
       │    └── Timeline
       └── ExportJobs
```

### Database Schema (Simplified)

```sql
-- Core entities
videos (id, project_id, file_path, processing_status, duration)
transcripts (id, video_id, text, segments)
scenes (id, video_id, start_time, end_time)

-- AI generation
scripts (id, project_id, video_id, content, platform)
generations (id, project_id, prompt, status, result_url)
assets (id, project_id, asset_type, file_path, source_type)

-- Output
compositions (id, project_id, timeline, settings)
export_jobs (id, composition_id, status, progress, output_url)
```

## State Transitions

### Video Processing States

```
pending → uploading → processing → completed
                   ↓
                failed
```

### Generation States

```
queued → processing → completed
       ↓           ↓
    cancelled   failed
```

### Export States

```
queued → processing → completed
       ↓           ↓
    cancelled   failed
```

## Performance Metrics

| Operation | Typical Duration | Bottleneck |
|-----------|------------------|------------|
| Upload (100MB) | 30-60s | Network bandwidth |
| Processing (30min video) | 5-10min | CPU (transcription) |
| Script Generation | 10-30s | OpenAI API |
| Seedance Generation | 1-3min | Seedance servers |
| Export (60s video) | 30-90s | CPU (encoding) |

## Error Handling

All flows include:
1. Retry logic for transient failures
2. Database rollback on errors
3. User notification via WebSocket
4. Error logging for debugging
5. Cleanup of temporary files

## Support

For questions about data flows:
- Documentation: https://docs.seed2video.com
- GitHub: https://github.com/yourusername/seed2-long-video-tasks
- Email: dev@seed2video.com
