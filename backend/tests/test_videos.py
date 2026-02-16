"""Tests for video endpoints."""

import pytest
from httpx import AsyncClient
from unittest.mock import patch, MagicMock


@pytest.mark.asyncio
@patch("app.api.v1.videos.StorageService")
async def test_initiate_upload(mock_storage_service, client: AsyncClient, auth_headers, test_project):
    """Test initiating video upload."""
    # Mock storage service
    mock_instance = MagicMock()
    mock_instance.generate_presigned_upload_url.return_value = (
        "https://example.com/upload-url",
        "2024-12-31T23:59:59Z",
    )
    mock_storage_service.return_value = mock_instance

    project_id = test_project["id"]

    response = await client.post(
        f"/api/v1/videos/{project_id}/upload",
        json={
            "filename": "test-video.mp4",
            "file_size": 1024000,
            "mime_type": "video/mp4",
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert "video_id" in data
    assert "upload_url" in data
    assert "expires_at" in data


@pytest.mark.asyncio
async def test_initiate_upload_invalid_project(client: AsyncClient, auth_headers):
    """Test initiating upload for non-existent project."""
    response = await client.post(
        "/api/v1/videos/99999/upload",
        json={
            "filename": "test-video.mp4",
            "file_size": 1024000,
            "mime_type": "video/mp4",
        },
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_initiate_upload_forbidden(client: AsyncClient, auth_headers_2, test_project):
    """Test initiating upload for another user's project."""
    project_id = test_project["id"]

    response = await client.post(
        f"/api/v1/videos/{project_id}/upload",
        json={
            "filename": "test-video.mp4",
            "file_size": 1024000,
            "mime_type": "video/mp4",
        },
        headers=auth_headers_2,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_video_status(client: AsyncClient, auth_headers, test_project, db_session):
    """Test getting video status."""
    from app.models.video import Video, ProcessingStatus

    # Create a test video
    video = Video(
        project_id=test_project["id"],
        filename="test-video.mp4",
        file_path="test/path/video.mp4",
        file_size=1024000,
        mime_type="video/mp4",
        processing_status=ProcessingStatus.PENDING,
    )
    db_session.add(video)
    await db_session.commit()
    await db_session.refresh(video)

    response = await client.get(
        f"/api/v1/videos/{video.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == video.id
    assert data["filename"] == "test-video.mp4"
    assert data["processing_status"] == "pending"


@pytest.mark.asyncio
async def test_get_video_status_not_found(client: AsyncClient, auth_headers):
    """Test getting status of non-existent video."""
    response = await client.get(
        "/api/v1/videos/99999",
        headers=auth_headers,
    )

    assert response.status_code == 404
    data = response.json()
    assert "Video not found" in data["detail"]


@pytest.mark.asyncio
async def test_get_video_status_forbidden(client: AsyncClient, auth_headers_2, test_project, db_session):
    """Test getting video status for another user's video."""
    from app.models.video import Video, ProcessingStatus

    # Create a test video
    video = Video(
        project_id=test_project["id"],
        filename="test-video.mp4",
        file_path="test/path/video.mp4",
        file_size=1024000,
        mime_type="video/mp4",
        processing_status=ProcessingStatus.PENDING,
    )
    db_session.add(video)
    await db_session.commit()
    await db_session.refresh(video)

    # Try to access with different user
    response = await client.get(
        f"/api/v1/videos/{video.id}",
        headers=auth_headers_2,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
@patch("app.api.v1.videos.process_video_task")
async def test_process_video(mock_task, client: AsyncClient, auth_headers, test_project, db_session):
    """Test starting video processing."""
    from app.models.video import Video, ProcessingStatus

    # Create a test video
    video = Video(
        project_id=test_project["id"],
        filename="test-video.mp4",
        file_path="test/path/video.mp4",
        file_size=1024000,
        mime_type="video/mp4",
        processing_status=ProcessingStatus.PENDING,
    )
    db_session.add(video)
    await db_session.commit()
    await db_session.refresh(video)

    # Mock the Celery task
    mock_task.delay = MagicMock()

    response = await client.post(
        f"/api/v1/videos/{video.id}/process",
        headers=auth_headers,
    )

    assert response.status_code == 202
    data = response.json()
    assert "Video processing started" in data["message"]
    assert data["video_id"] == video.id


@pytest.mark.asyncio
async def test_process_video_not_found(client: AsyncClient, auth_headers):
    """Test processing non-existent video."""
    response = await client.post(
        "/api/v1/videos/99999/process",
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_video_not_found(client: AsyncClient, auth_headers):
    """Test accessing non-existent video returns 404."""
    response = await client.get(
        "/api/v1/videos/99999",
        headers=auth_headers,
    )

    assert response.status_code == 404
    data = response.json()
    assert "Video not found" in data["detail"]


@pytest.mark.asyncio
async def test_unauthorized_video_access(client: AsyncClient, test_project):
    """Test accessing videos without authentication fails."""
    response = await client.get("/api/v1/videos/1")

    assert response.status_code == 403  # HTTPBearer returns 403 when no credentials
