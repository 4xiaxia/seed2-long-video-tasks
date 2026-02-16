# Seedance 2.0 Integration Guide

Complete guide for integrating and using the Seedance 2.0 AI video generation API.

## Table of Contents

1. [Overview](#overview)
2. [Authentication Setup](#authentication-setup)
3. [B-Roll Generation](#b-roll-generation)
4. [Multi-Shot Generation](#multi-shot-generation)
5. [Webhook Integration](#webhook-integration)
6. [Error Handling](#error-handling)
7. [Cost Management](#cost-management)
8. [Optimization Tips](#optimization-tips)
9. [Switching from Mock to Real API](#switching-from-mock-to-real-api)
10. [Troubleshooting](#troubleshooting)

## Overview

Seedance 2.0 is an AI video generation service that creates professional video content from text prompts. This platform integrates Seedance for generating:

- **B-Roll footage**: Single-shot video clips (3-10 seconds)
- **Multi-Shot sequences**: Multiple connected shots with transitions

### Key Features

- High-quality AI-generated video
- Support for various aspect ratios (16:9, 9:16, 1:1)
- Customizable duration and style
- Webhook callbacks for async processing
- Cost-effective video generation

### API Endpoints

```
Base URL: https://api.seedance.com/v2
Authentication: Bearer Token
```

## Authentication Setup

### 1. Obtain API Credentials

1. Sign up at https://seedance.com
2. Navigate to Dashboard → API Keys
3. Generate new API key
4. Copy the API key and webhook secret

### 2. Configure Environment

Add to your `.env` file:

```bash
# Seedance 2.0 API
SEEDANCE_API_URL=https://api.seedance.com/v2
SEEDANCE_API_KEY=sd_live_xxxxxxxxxxxxxxxxxxxx
SEEDANCE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxxxxxx
```

### 3. Verify Connection

Test your API connection:

```python
import httpx

async def test_seedance_connection():
    headers = {
        "Authorization": f"Bearer {SEEDANCE_API_KEY}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{SEEDANCE_API_URL}/account",
            headers=headers
        )

        if response.status_code == 200:
            print("✓ Seedance API connected")
            print(f"Credits: {response.json()['credits']}")
        else:
            print(f"✗ Connection failed: {response.status_code}")
```

## B-Roll Generation

B-Roll is supplemental footage used to enhance the main video content.

### Basic Usage

```python
from app.services.seedance_service import SeedanceService

seedance = SeedanceService()

# Generate B-roll
result = await seedance.generate_broll(
    prompt="Modern office workspace with creative team collaborating",
    duration=5.0,
    parameters={
        "aspect_ratio": "9:16",
        "quality": "high",
        "style": "cinematic"
    }
)

print(f"Job ID: {result['external_job_id']}")
print(f"Status: {result['status']}")
```

### API Request Format

**Endpoint:** `POST /v2/generate/broll`

**Request Body:**

```json
{
  "prompt": "Modern office workspace with creative team collaborating",
  "duration": 5.0,
  "parameters": {
    "aspect_ratio": "9:16",
    "quality": "high",
    "style": "cinematic",
    "seed": 12345,
    "fps": 30,
    "motion_scale": 0.7
  }
}
```

### Parameters

| Parameter | Type | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| `prompt` | string | Description of desired video | Required | - |
| `duration` | float | Length in seconds | 5.0 | 3.0 - 10.0 |
| `aspect_ratio` | string | Video dimensions | "16:9" | "16:9", "9:16", "1:1", "4:3" |
| `quality` | string | Output quality | "high" | "standard", "high", "premium" |
| `style` | string | Visual style | null | "cinematic", "realistic", "artistic", "animated" |
| `seed` | integer | Reproducibility seed | random | Any integer |
| `fps` | integer | Frames per second | 30 | 24, 30, 60 |
| `motion_scale` | float | Camera motion intensity | 0.5 | 0.0 - 1.0 |

### Response

```json
{
  "job_id": "broll_abc123xyz",
  "status": "queued",
  "estimated_time": 120,
  "credits_used": 10
}
```

### Checking Status

```python
# Poll for completion
status = await seedance.get_job_status(job_id)

if status["status"] == "completed":
    video_url = status["result_url"]
    print(f"Video ready: {video_url}")
elif status["status"] == "failed":
    print(f"Generation failed: {status['error_message']}")
```

### Example Prompts

**Good Prompts:**

```python
# Specific and descriptive
"A modern coffee shop interior with natural lighting, customers working on laptops, warm atmosphere"

"Aerial drone shot flying over a coastal city at sunset, golden hour lighting, smooth camera movement"

"Close-up of hands typing on a mechanical keyboard, shallow depth of field, professional lighting"
```

**Poor Prompts:**

```python
# Too vague
"Office"

# Too complex
"A space station orbiting Mars with aliens having a meeting while dragons fly by"

# Contradictory
"Dark nighttime scene with bright sunlight"
```

## Multi-Shot Generation

Multi-shot videos combine multiple scenes with transitions.

### Basic Usage

```python
# Generate multi-shot sequence
result = await seedance.generate_multishot(
    prompts=[
        "Opening scene: Sunrise over city skyline",
        "Mid scene: Busy coffee shop interior, morning rush",
        "Closing scene: Person opening laptop, ready to work"
    ],
    transitions=["fade", "dissolve"],
    parameters={
        "aspect_ratio": "9:16",
        "quality": "high"
    }
)
```

### API Request Format

**Endpoint:** `POST /v2/generate/multishot`

**Request Body:**

```json
{
  "prompts": [
    "Opening scene: Sunrise over city skyline",
    "Mid scene: Busy coffee shop interior, morning rush",
    "Closing scene: Person opening laptop, ready to work"
  ],
  "transitions": ["fade", "dissolve"],
  "duration_per_shot": 4.0,
  "parameters": {
    "aspect_ratio": "9:16",
    "quality": "high",
    "maintain_style": true
  }
}
```

### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `prompts` | array | List of shot descriptions | Required |
| `transitions` | array | Transition types between shots | ["cut"] |
| `duration_per_shot` | float | Seconds per shot | 4.0 |
| `maintain_style` | boolean | Keep consistent style | true |
| `aspect_ratio` | string | Video dimensions | "16:9" |
| `quality` | string | Output quality | "high" |

### Transition Types

- `cut` - Instant cut
- `fade` - Fade to black transition
- `dissolve` - Cross-dissolve blend
- `wipe` - Directional wipe
- `zoom` - Zoom transition

### Shot Count Limits

| Plan | Max Shots | Duration Limit |
|------|-----------|----------------|
| Free | 3 | 15 seconds |
| Basic | 5 | 30 seconds |
| Pro | 10 | 60 seconds |
| Enterprise | Unlimited | Unlimited |

## Webhook Integration

Receive real-time updates via webhooks instead of polling.

### 1. Configure Webhook Endpoint

Add webhook handler to your API (`app/api/v1/webhooks.py`):

```python
from fastapi import APIRouter, Request, HTTPException
from app.services.seedance_service import SeedanceService
from app.config import settings
import hmac
import hashlib

router = APIRouter()
seedance_service = SeedanceService()

@router.post("/seedance-webhook")
async def handle_seedance_webhook(request: Request):
    """Handle Seedance webhook callbacks."""

    # Verify webhook signature
    signature = request.headers.get("X-Seedance-Signature")
    body = await request.body()

    expected_signature = hmac.new(
        settings.seedance_webhook_secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if signature != expected_signature:
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Process webhook
    payload = await request.json()
    result = await seedance_service.handle_webhook(payload)

    # Update database with result
    # Update generation record
    # Notify user via WebSocket

    return {"status": "received"}
```

### 2. Register Webhook URL

When creating generations, include webhook URL:

```python
result = await seedance.generate_broll(
    prompt="...",
    webhook_url="https://yourdomain.com/api/v1/webhooks/seedance-webhook"
)
```

### 3. Webhook Payload

**Generation Started:**

```json
{
  "event": "generation.started",
  "job_id": "broll_abc123xyz",
  "timestamp": "2024-02-16T10:00:00Z"
}
```

**Generation Completed:**

```json
{
  "event": "generation.completed",
  "job_id": "broll_abc123xyz",
  "result_url": "https://storage.seedance.com/videos/abc123.mp4",
  "metadata": {
    "duration": 5.0,
    "resolution": "1920x1080",
    "fps": 30,
    "file_size": 5242880
  },
  "timestamp": "2024-02-16T10:02:30Z"
}
```

**Generation Failed:**

```json
{
  "event": "generation.failed",
  "job_id": "broll_abc123xyz",
  "error": {
    "code": "content_policy_violation",
    "message": "Prompt violates content policy"
  },
  "timestamp": "2024-02-16T10:01:15Z"
}
```

## Error Handling

### Common Errors

**1. Authentication Error (401)**

```json
{
  "error": {
    "code": "invalid_api_key",
    "message": "API key is invalid or expired"
  }
}
```

**Solution:** Verify your API key in environment variables.

**2. Insufficient Credits (402)**

```json
{
  "error": {
    "code": "insufficient_credits",
    "message": "Not enough credits to complete this request"
  }
}
```

**Solution:** Purchase more credits or upgrade plan.

**3. Content Policy Violation (400)**

```json
{
  "error": {
    "code": "content_policy_violation",
    "message": "Prompt contains prohibited content"
  }
}
```

**Solution:** Revise prompt to comply with content policy.

**4. Rate Limit Exceeded (429)**

```json
{
  "error": {
    "code": "rate_limit_exceeded",
    "message": "Too many requests. Try again in 60 seconds."
  }
}
```

**Solution:** Implement exponential backoff retry logic.

### Retry Logic

```python
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)
import httpx

class RateLimitError(Exception):
    pass

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type(RateLimitError)
)
async def generate_with_retry(prompt: str):
    """Generate with automatic retry on rate limit."""
    try:
        result = await seedance.generate_broll(prompt)
        return result
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            raise RateLimitError()
        raise
```

## Cost Management

### Credit Pricing

| Generation Type | Quality | Credits per Second | Example Cost |
|-----------------|---------|-------------------|--------------|
| B-Roll | Standard | 2 | 5s video = 10 credits |
| B-Roll | High | 4 | 5s video = 20 credits |
| B-Roll | Premium | 8 | 5s video = 40 credits |
| Multi-Shot | High | 5 per shot | 3 shots = 60 credits |

### Monitoring Usage

```python
async def check_credits():
    """Check remaining credits."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{SEEDANCE_API_URL}/account",
            headers={"Authorization": f"Bearer {SEEDANCE_API_KEY}"}
        )
        data = response.json()
        return {
            "credits_remaining": data["credits"],
            "monthly_limit": data["monthly_limit"],
            "reset_date": data["reset_date"]
        }
```

### Cost Optimization

1. **Use Standard Quality** for previews
2. **Batch Generate** during off-peak hours
3. **Cache Results** to avoid regeneration
4. **Use Shorter Durations** when possible
5. **Implement User Limits** to prevent abuse

### Usage Tracking

```python
from app.models.generation import Generation

async def track_generation_cost(generation_id: int, credits_used: int):
    """Track generation costs."""
    async with AsyncSessionLocal() as db:
        stmt = select(Generation).where(Generation.id == generation_id)
        result = await db.execute(stmt)
        generation = result.scalar_one()

        generation.credits_used = credits_used
        await db.commit()

        # Update user's total usage
        # Alert if approaching limit
```

## Optimization Tips

### 1. Prompt Engineering

**Be Specific:**
```python
# Good
"Close-up of barista pouring latte art, steam rising, warm cafe lighting"

# Bad
"Coffee shop"
```

**Use Keywords:**
- Lighting: "natural light", "golden hour", "soft lighting"
- Camera: "aerial shot", "close-up", "wide angle"
- Motion: "slow motion", "time-lapse", "smooth pan"
- Style: "cinematic", "documentary", "professional"

### 2. Reuse Seeds

For consistent style across multiple generations:

```python
seed = 42  # Your lucky number

result1 = await seedance.generate_broll(
    prompt="Scene 1",
    parameters={"seed": seed}
)

result2 = await seedance.generate_broll(
    prompt="Scene 2",
    parameters={"seed": seed}  # Same seed = consistent style
)
```

### 3. Preload Common Assets

Cache frequently used B-roll:

```python
COMMON_BROLL = [
    "Modern office workspace",
    "City street time-lapse",
    "Coffee shop interior",
    "Hands typing on keyboard"
]

async def preload_broll():
    """Generate and cache common B-roll."""
    for prompt in COMMON_BROLL:
        result = await seedance.generate_broll(prompt)
        # Store in database/cache
```

### 4. Quality Selection

```python
def select_quality(use_case: str) -> str:
    """Select quality based on use case."""
    quality_map = {
        "preview": "standard",
        "social_media": "high",
        "professional": "premium"
    }
    return quality_map.get(use_case, "high")
```

## Switching from Mock to Real API

The platform includes a mock Seedance service for development. To switch to the real API:

### 1. Update Service Implementation

Replace `app/services/seedance_service.py`:

```python
"""Real Seedance 2.0 API service."""

import logging
import httpx
from typing import Any
from app.config import settings
from app.models.generation import GenerationStatus

logger = logging.getLogger(__name__)


class SeedanceService:
    """Service for Seedance 2.0 API integration."""

    def __init__(self) -> None:
        """Initialize Seedance service."""
        self.api_url = settings.seedance_api_url
        self.api_key = settings.seedance_api_key
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def generate_broll(
        self,
        prompt: str,
        duration: float | None = None,
        parameters: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Generate B-roll video from prompt."""
        logger.info(f"Generating B-roll: {prompt}")

        payload = {
            "prompt": prompt,
            "duration": duration or 5.0,
            **(parameters or {})
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.api_url}/generate/broll",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def generate_multishot(
        self,
        prompts: list[str],
        transitions: list[str] | None = None,
        parameters: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Generate multi-shot video."""
        logger.info(f"Generating multi-shot: {len(prompts)} shots")

        payload = {
            "prompts": prompts,
            "transitions": transitions or [],
            **(parameters or {})
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.api_url}/generate/multishot",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()

    async def get_job_status(self, job_id: str) -> dict[str, Any]:
        """Get generation job status."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.api_url}/jobs/{job_id}",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()

    async def cancel_job(self, job_id: str) -> dict[str, Any]:
        """Cancel a generation job."""
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.api_url}/jobs/{job_id}",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
```

### 2. Update Environment

```bash
# Real API
SEEDANCE_API_URL=https://api.seedance.com/v2
SEEDANCE_API_KEY=sd_live_your_real_key_here
```

### 3. Test Integration

```bash
# Run integration tests
pytest tests/test_seedance_integration.py -v
```

## Troubleshooting

### Issue: Generation Taking Too Long

**Cause:** High server load or complex prompt

**Solutions:**
1. Check estimated time in response
2. Simplify prompt
3. Use webhooks instead of polling
4. Contact support if consistently slow

### Issue: Low Quality Results

**Cause:** Vague prompts or wrong parameters

**Solutions:**
1. Make prompts more specific
2. Increase quality setting
3. Add lighting/camera keywords
4. Review example prompts

### Issue: Webhook Not Receiving Calls

**Cause:** Firewall or incorrect URL

**Solutions:**
1. Verify webhook URL is publicly accessible
2. Check firewall rules
3. Test with ngrok for local development
4. Verify webhook secret is correct

### Issue: Content Policy Violations

**Cause:** Prohibited content in prompt

**Solutions:**
1. Review Seedance content policy
2. Remove sensitive keywords
3. Use more general descriptions
4. Contact support if unclear

### Support

For Seedance-specific issues:
- Documentation: https://docs.seedance.com
- Support: support@seedance.com
- Status: https://status.seedance.com

For platform integration issues:
- GitHub: https://github.com/yourusername/seed2-long-video-tasks/issues
- Email: dev@seed2video.com
