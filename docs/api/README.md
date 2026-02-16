# API Documentation

Complete API reference for the Seed2 Video Transformer platform.

## Base URL

```
http://localhost:8000/api/v1
```

Production: `https://api.seed2video.com/api/v1`

## Authentication

All endpoints (except authentication endpoints) require JWT authentication via Bearer token.

### Headers

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Token Lifecycle

- Access Token: Expires in 30 minutes
- Refresh Token: Expires in 7 days

## Endpoints

### Authentication

#### Register User

Create a new user account.

```http
POST /auth/register
```

**Request Body:**

```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "full_name": "John Doe"
}
```

**Response:** `201 Created`

```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-02-16T10:00:00Z"
}
```

#### Login

Authenticate and receive access tokens.

```http
POST /auth/login
```

**Request Body:**

```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response:** `200 OK`

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Refresh Token

Get a new access token using refresh token.

```http
POST /auth/refresh
```

**Request Body:**

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Users

#### Get Current User

Retrieve authenticated user's profile.

```http
GET /users/me
```

**Response:** `200 OK`

```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-02-16T10:00:00Z",
  "updated_at": "2024-02-16T10:00:00Z"
}
```

#### Update User Profile

Update user information.

```http
PATCH /users/me
```

**Request Body:**

```json
{
  "full_name": "John Smith"
}
```

**Response:** `200 OK`

### Projects

#### Create Project

Create a new video project.

```http
POST /projects
```

**Request Body:**

```json
{
  "name": "My Webinar Clips",
  "description": "Converting webinar into social clips"
}
```

**Response:** `201 Created`

```json
{
  "id": 1,
  "name": "My Webinar Clips",
  "description": "Converting webinar into social clips",
  "owner_id": 1,
  "status": "draft",
  "created_at": "2024-02-16T10:00:00Z",
  "updated_at": "2024-02-16T10:00:00Z"
}
```

#### List Projects

Get all projects for the authenticated user.

```http
GET /projects?skip=0&limit=20
```

**Query Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `skip` | integer | Number of records to skip | 0 |
| `limit` | integer | Maximum records to return | 20 |

**Response:** `200 OK`

```json
{
  "projects": [
    {
      "id": 1,
      "name": "My Webinar Clips",
      "description": "Converting webinar into social clips",
      "status": "processing",
      "created_at": "2024-02-16T10:00:00Z"
    }
  ],
  "total": 1
}
```

#### Get Project

Retrieve a specific project.

```http
GET /projects/{project_id}
```

**Response:** `200 OK`

```json
{
  "id": 1,
  "name": "My Webinar Clips",
  "description": "Converting webinar into social clips",
  "owner_id": 1,
  "status": "processing",
  "videos": [...],
  "scripts": [...],
  "assets": [...],
  "created_at": "2024-02-16T10:00:00Z",
  "updated_at": "2024-02-16T10:00:00Z"
}
```

#### Update Project

Update project details.

```http
PATCH /projects/{project_id}
```

**Request Body:**

```json
{
  "name": "Updated Project Name",
  "status": "completed"
}
```

#### Delete Project

Delete a project and all associated data.

```http
DELETE /projects/{project_id}
```

**Response:** `204 No Content`

### Videos

#### Initiate Video Upload

Get a presigned URL for uploading video to S3.

```http
POST /videos/{project_id}/upload
```

**Request Body:**

```json
{
  "filename": "webinar-recording.mp4",
  "file_size": 524288000,
  "mime_type": "video/mp4"
}
```

**Response:** `201 Created`

```json
{
  "video_id": 1,
  "upload_url": "https://s3.amazonaws.com/longvideo/projects/1/videos/webinar-recording.mp4?X-Amz-...",
  "expires_at": "2024-02-16T11:00:00Z"
}
```

**Upload Process:**

1. Call this endpoint to get presigned URL
2. Upload video directly to S3 using PUT request:
   ```bash
   curl -X PUT -T video.mp4 "{upload_url}"
   ```
3. Call process endpoint after upload completes

#### Get Video Status

Check video processing status.

```http
GET /videos/{video_id}
```

**Response:** `200 OK`

```json
{
  "id": 1,
  "project_id": 1,
  "filename": "webinar-recording.mp4",
  "file_size": 524288000,
  "duration": 3600.5,
  "width": 1920,
  "height": 1080,
  "fps": 30.0,
  "processing_status": "completed",
  "created_at": "2024-02-16T10:00:00Z"
}
```

**Processing Statuses:**
- `pending` - Awaiting processing
- `uploading` - Upload in progress
- `processing` - Being processed
- `completed` - Processing complete
- `failed` - Processing failed

#### Process Video

Start video processing (transcription and scene detection).

```http
POST /videos/{video_id}/process
```

**Response:** `202 Accepted`

```json
{
  "message": "Video processing started",
  "video_id": 1
}
```

### Scripts

#### Generate Script

Generate AI-powered script from video transcript.

```http
POST /scripts/{project_id}/generate
```

**Request Body:**

```json
{
  "video_id": 1,
  "target_duration": 60,
  "platform": "instagram",
  "tone": "engaging",
  "focus_keywords": ["innovation", "technology"]
}
```

**Platforms:**
- `instagram` - Instagram Reels (15-90s)
- `tiktok` - TikTok (15-180s)
- `youtube` - YouTube Shorts (15-60s)
- `general` - General short-form

**Response:** `201 Created`

```json
{
  "id": 1,
  "project_id": 1,
  "video_id": 1,
  "content": "Hook: Did you know...\n\nBody: Today we're talking about...\n\nCTA: Follow for more!",
  "target_duration": 60,
  "platform": "instagram",
  "scenes": [
    {
      "id": 1,
      "start_time": 0.0,
      "end_time": 5.0,
      "type": "hook",
      "content": "Did you know..."
    }
  ],
  "created_at": "2024-02-16T10:00:00Z"
}
```

#### List Scripts

Get all scripts for a project.

```http
GET /scripts/project/{project_id}?skip=0&limit=20
```

**Response:** `200 OK`

```json
{
  "scripts": [...],
  "total": 5
}
```

#### Get Script

Retrieve a specific script.

```http
GET /scripts/{script_id}
```

#### Update Script

Manually edit script content.

```http
PATCH /scripts/{script_id}
```

**Request Body:**

```json
{
  "content": "Updated script content...",
  "scenes": [...]
}
```

#### Delete Script

```http
DELETE /scripts/{script_id}
```

**Response:** `204 No Content`

### Generation (Seedance 2.0)

#### Generate B-Roll

Generate AI B-roll video using Seedance 2.0.

```http
POST /generation/{project_id}/broll
```

**Request Body:**

```json
{
  "prompt": "Modern office workspace with creative team collaborating",
  "duration": 5.0,
  "parameters": {
    "aspect_ratio": "9:16",
    "quality": "high",
    "style": "cinematic"
  }
}
```

**Response:** `201 Created`

```json
{
  "id": 1,
  "project_id": 1,
  "generation_type": "broll",
  "prompt": "Modern office workspace...",
  "status": "queued",
  "external_job_id": "seedance_broll_a1b2c3d4",
  "created_at": "2024-02-16T10:00:00Z"
}
```

**Generation Statuses:**
- `queued` - Queued for processing
- `processing` - Being generated
- `completed` - Generation complete
- `failed` - Generation failed
- `cancelled` - Cancelled by user

#### Generate Multi-Shot

Generate multi-shot video sequence.

```http
POST /generation/{project_id}/multishot
```

**Request Body:**

```json
{
  "prompts": [
    "Opening scene: City skyline at dawn",
    "Mid scene: Busy coffee shop interior",
    "Closing scene: Person working on laptop"
  ],
  "transitions": ["fade", "dissolve"],
  "parameters": {
    "aspect_ratio": "9:16",
    "quality": "high"
  }
}
```

**Response:** `201 Created`

#### Get Generation Status

Check generation progress.

```http
GET /generation/{generation_id}
```

**Response:** `200 OK`

```json
{
  "id": 1,
  "project_id": 1,
  "generation_type": "broll",
  "status": "completed",
  "result_url": "https://storage.com/generated-video.mp4",
  "metadata": {
    "duration": 5.0,
    "resolution": "1920x1080",
    "fps": 30
  },
  "created_at": "2024-02-16T10:00:00Z",
  "completed_at": "2024-02-16T10:05:00Z"
}
```

#### List Generations

Get all generations for a project.

```http
GET /generation/project/{project_id}?skip=0&limit=20
```

### Assets

#### List Assets

Get all assets (videos, images, audio) for a project.

```http
GET /assets/project/{project_id}?type=video&skip=0&limit=20
```

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `type` | string | Filter by type: `video`, `image`, `audio` |
| `skip` | integer | Pagination offset |
| `limit` | integer | Records per page |

**Response:** `200 OK`

```json
{
  "assets": [
    {
      "id": 1,
      "project_id": 1,
      "asset_type": "video",
      "name": "B-Roll Scene 1",
      "file_path": "projects/1/assets/broll-1.mp4",
      "duration": 5.0,
      "source_type": "generated",
      "metadata": {...}
    }
  ],
  "total": 10
}
```

#### Get Asset

Retrieve specific asset details.

```http
GET /assets/{asset_id}
```

#### Delete Asset

```http
DELETE /assets/{asset_id}
```

### Compositions

#### Create Composition

Create a video composition from clips and assets.

```http
POST /compositions/{project_id}
```

**Request Body:**

```json
{
  "name": "Instagram Reel #1",
  "script_id": 1,
  "timeline": [
    {
      "type": "video",
      "asset_id": 5,
      "start_time": 0.0,
      "end_time": 5.0,
      "track": 1
    },
    {
      "type": "text",
      "content": "Check this out!",
      "start_time": 1.0,
      "duration": 3.0,
      "track": 2,
      "position": "center"
    }
  ],
  "settings": {
    "resolution": "1080x1920",
    "fps": 30,
    "audio_mix": {...}
  }
}
```

**Response:** `201 Created`

```json
{
  "id": 1,
  "project_id": 1,
  "name": "Instagram Reel #1",
  "script_id": 1,
  "status": "draft",
  "duration": 60.0,
  "timeline": [...],
  "created_at": "2024-02-16T10:00:00Z"
}
```

#### Get Composition

```http
GET /compositions/{composition_id}
```

#### Update Composition

```http
PATCH /compositions/{composition_id}
```

#### List Compositions

```http
GET /compositions/project/{project_id}
```

### Exports

#### Create Export Job

Export composition to video file.

```http
POST /exports/{composition_id}
```

**Request Body:**

```json
{
  "format": "mp4",
  "preset": "instagram",
  "settings": {
    "resolution": "1080x1920",
    "bitrate": "5000k",
    "codec": "h264"
  }
}
```

**Presets:**
- `instagram` - 1080x1920, 30fps, optimized for Reels
- `tiktok` - 1080x1920, 30fps, optimized for TikTok
- `youtube` - 1080x1920, 60fps, optimized for Shorts
- `1080p` - 1920x1080, 30fps, standard HD
- `720p` - 1280x720, 30fps
- `480p` - 854x480, 30fps

**Response:** `201 Created`

```json
{
  "id": 1,
  "composition_id": 1,
  "format": "mp4",
  "preset": "instagram",
  "status": "queued",
  "progress": 0.0,
  "created_at": "2024-02-16T10:00:00Z"
}
```

**Export Statuses:**
- `queued` - Queued for processing
- `processing` - Being exported
- `completed` - Export complete
- `failed` - Export failed

#### Get Export Status

Check export progress.

```http
GET /exports/{export_id}
```

**Response:** `200 OK`

```json
{
  "id": 1,
  "composition_id": 1,
  "status": "processing",
  "progress": 45.5,
  "output_url": null,
  "file_size": null,
  "created_at": "2024-02-16T10:00:00Z"
}
```

#### Download Export

Get download URL for completed export.

```http
GET /exports/{export_id}/download
```

**Response:** `200 OK`

```json
{
  "download_url": "https://s3.amazonaws.com/longvideo/exports/video-1.mp4?X-Amz-...",
  "expires_at": "2024-02-16T11:00:00Z"
}
```

#### List Exports

```http
GET /exports/composition/{composition_id}
```

### WebSocket

#### Connect

Establish WebSocket connection for real-time updates.

```
ws://localhost:8000/ws?token={access_token}
```

**Client Messages:**

```json
{
  "type": "ping"
}
```

**Server Messages:**

```json
{
  "type": "pong"
}
```

#### Event Types

**Video Processing Update:**

```json
{
  "type": "video_processing",
  "data": {
    "video_id": 1,
    "status": "processing",
    "progress": 65.5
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
    "result_url": "https://..."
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

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message",
  "type": "error_type"
}
```

### HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 202 | Accepted (async operation) |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Validation Error |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

### Common Errors

**Validation Error (422):**

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Authentication Error (401):**

```json
{
  "detail": "Invalid authentication credentials"
}
```

**Permission Error (403):**

```json
{
  "detail": "You don't have access to this resource"
}
```

## Rate Limiting

Rate limits are applied per user:

- Authentication endpoints: 10 requests per minute
- Video upload: 5 uploads per hour
- AI generation: 20 requests per hour
- Other endpoints: 100 requests per minute

Rate limit headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1708084800
```

## Pagination

All list endpoints support pagination:

**Query Parameters:**
- `skip` - Number of records to skip (default: 0)
- `limit` - Maximum records to return (default: 20, max: 100)

**Response:**

```json
{
  "items": [...],
  "total": 150,
  "skip": 0,
  "limit": 20
}
```

## Filtering and Sorting

Some endpoints support filtering and sorting:

```http
GET /projects?status=active&sort=-created_at&limit=10
```

**Sort Options:**
- Prefix with `-` for descending order
- Multiple sort fields: `sort=status,-created_at`

## Versioning

API version is included in the URL path: `/api/v1/`

Breaking changes will be released as new versions: `/api/v2/`

## SDK Examples

### Python

```python
import httpx

class Seed2Client:
    def __init__(self, api_url: str, token: str):
        self.api_url = api_url
        self.headers = {"Authorization": f"Bearer {token}"}

    async def create_project(self, name: str, description: str):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/projects",
                headers=self.headers,
                json={"name": name, "description": description}
            )
            return response.json()
```

### JavaScript/TypeScript

```typescript
class Seed2Client {
  constructor(private apiUrl: string, private token: string) {}

  async createProject(name: string, description: string) {
    const response = await fetch(`${this.apiUrl}/projects`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ name, description })
    });
    return response.json();
  }
}
```

## Support

For API support:
- GitHub Issues: https://github.com/yourusername/seed2-long-video-tasks/issues
- Documentation: https://docs.seed2video.com
- Email: api-support@seed2video.com
