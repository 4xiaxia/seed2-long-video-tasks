"""Tests for project endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_project(client: AsyncClient, auth_headers):
    """Test creating a new project."""
    response = await client.post(
        "/api/v1/projects",
        json={
            "name": "My New Project",
            "description": "This is a test project",
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "My New Project"
    assert data["description"] == "This is a test project"
    assert "id" in data
    assert "owner_id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_project_without_description(client: AsyncClient, auth_headers):
    """Test creating a project without description."""
    response = await client.post(
        "/api/v1/projects",
        json={"name": "Minimal Project"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Minimal Project"
    assert data["description"] is None


@pytest.mark.asyncio
async def test_create_project_empty_name(client: AsyncClient, auth_headers):
    """Test creating a project with empty name fails."""
    response = await client.post(
        "/api/v1/projects",
        json={"name": ""},
        headers=auth_headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_projects(client: AsyncClient, auth_headers, test_project):
    """Test listing user's projects."""
    response = await client.get(
        "/api/v1/projects",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert "projects" in data
    assert "total" in data
    assert data["total"] >= 1
    assert len(data["projects"]) >= 1
    assert data["projects"][0]["name"] == "Test Project"


@pytest.mark.asyncio
async def test_list_projects_empty(client: AsyncClient, auth_headers):
    """Test listing projects when user has none."""
    response = await client.get(
        "/api/v1/projects",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["projects"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_list_projects_pagination(client: AsyncClient, auth_headers):
    """Test project list pagination."""
    # Create multiple projects
    for i in range(5):
        await client.post(
            "/api/v1/projects",
            json={"name": f"Project {i}"},
            headers=auth_headers,
        )

    # Test with limit
    response = await client.get(
        "/api/v1/projects?limit=2",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data["projects"]) == 2
    assert data["total"] == 5


@pytest.mark.asyncio
async def test_get_project(client: AsyncClient, auth_headers, test_project):
    """Test getting a project by ID."""
    project_id = test_project["id"]

    response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == project_id
    assert data["name"] == "Test Project"
    assert data["description"] == "Test project description"


@pytest.mark.asyncio
async def test_get_project_not_found(client: AsyncClient, auth_headers):
    """Test getting non-existent project returns 404."""
    response = await client.get(
        "/api/v1/projects/99999",
        headers=auth_headers,
    )

    assert response.status_code == 404
    data = response.json()
    assert "Project not found" in data["detail"]


@pytest.mark.asyncio
async def test_get_project_forbidden(client: AsyncClient, auth_headers, auth_headers_2, test_project):
    """Test accessing another user's project fails."""
    project_id = test_project["id"]

    # Try to access with different user's credentials
    response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers_2,
    )

    assert response.status_code == 403
    data = response.json()
    assert "You don't have access to this project" in data["detail"]


@pytest.mark.asyncio
async def test_update_project(client: AsyncClient, auth_headers, test_project):
    """Test updating a project."""
    project_id = test_project["id"]

    response = await client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "name": "Updated Project Name",
            "description": "Updated description",
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == project_id
    assert data["name"] == "Updated Project Name"
    assert data["description"] == "Updated description"


@pytest.mark.asyncio
async def test_update_project_partial(client: AsyncClient, auth_headers, test_project):
    """Test partial update of a project."""
    project_id = test_project["id"]

    response = await client.patch(
        f"/api/v1/projects/{project_id}",
        json={"name": "Only Name Updated"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Only Name Updated"
    assert data["description"] == "Test project description"  # Unchanged


@pytest.mark.asyncio
async def test_update_project_not_found(client: AsyncClient, auth_headers):
    """Test updating non-existent project returns 404."""
    response = await client.patch(
        "/api/v1/projects/99999",
        json={"name": "Updated Name"},
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_project_forbidden(client: AsyncClient, auth_headers, auth_headers_2, test_project):
    """Test updating another user's project fails."""
    project_id = test_project["id"]

    response = await client.patch(
        f"/api/v1/projects/{project_id}",
        json={"name": "Hacked Name"},
        headers=auth_headers_2,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_delete_project(client: AsyncClient, auth_headers, test_project):
    """Test deleting a project."""
    project_id = test_project["id"]

    response = await client.delete(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )

    assert response.status_code == 204

    # Verify project is deleted
    get_response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_project_not_found(client: AsyncClient, auth_headers):
    """Test deleting non-existent project returns 404."""
    response = await client.delete(
        "/api/v1/projects/99999",
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_project_forbidden(client: AsyncClient, auth_headers, auth_headers_2, test_project):
    """Test deleting another user's project fails."""
    project_id = test_project["id"]

    response = await client.delete(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers_2,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_project_not_found(client: AsyncClient, auth_headers):
    """Test accessing non-existent project returns 404."""
    response = await client.get(
        "/api/v1/projects/99999",
        headers=auth_headers,
    )

    assert response.status_code == 404
    data = response.json()
    assert "Project not found" in data["detail"]


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Test accessing projects without authentication fails."""
    response = await client.get("/api/v1/projects")

    assert response.status_code == 403  # HTTPBearer returns 403 when no credentials
