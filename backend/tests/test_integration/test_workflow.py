"""Integration tests for complete user workflows."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_full_registration_to_project_flow(client: AsyncClient):
    """Test complete flow from user registration to project creation."""
    # Step 1: Register a new user
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "workflow@example.com",
            "password": "WorkflowPass123!",
            "full_name": "Workflow User",
        },
    )
    assert register_response.status_code == 201
    user_data = register_response.json()
    assert user_data["email"] == "workflow@example.com"

    # Step 2: Login with the new user
    login_response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "workflow@example.com",
            "password": "WorkflowPass123!",
        },
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert "access_token" in tokens

    # Step 3: Create a project with authentication
    auth_headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    project_response = await client.post(
        "/api/v1/projects",
        json={
            "name": "Workflow Test Project",
            "description": "Created through integration test",
        },
        headers=auth_headers,
    )
    assert project_response.status_code == 201
    project_data = project_response.json()
    assert project_data["name"] == "Workflow Test Project"
    assert project_data["owner_id"] == user_data["id"]

    # Step 4: Verify we can list the created project
    list_response = await client.get(
        "/api/v1/projects",
        headers=auth_headers,
    )
    assert list_response.status_code == 200
    projects = list_response.json()
    assert projects["total"] == 1
    assert projects["projects"][0]["name"] == "Workflow Test Project"


@pytest.mark.asyncio
async def test_project_lifecycle(client: AsyncClient, auth_headers):
    """Test complete project lifecycle: create, update, list, delete."""
    # Step 1: Create a new project
    create_response = await client.post(
        "/api/v1/projects",
        json={
            "name": "Lifecycle Project",
            "description": "Initial description",
        },
        headers=auth_headers,
    )
    assert create_response.status_code == 201
    project = create_response.json()
    project_id = project["id"]
    assert project["name"] == "Lifecycle Project"

    # Step 2: Update the project
    update_response = await client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "name": "Updated Lifecycle Project",
            "description": "Updated description",
        },
        headers=auth_headers,
    )
    assert update_response.status_code == 200
    updated_project = update_response.json()
    assert updated_project["name"] == "Updated Lifecycle Project"
    assert updated_project["description"] == "Updated description"

    # Step 3: Get the project to verify update
    get_response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )
    assert get_response.status_code == 200
    fetched_project = get_response.json()
    assert fetched_project["name"] == "Updated Lifecycle Project"

    # Step 4: List projects and verify it's there
    list_response = await client.get(
        "/api/v1/projects",
        headers=auth_headers,
    )
    assert list_response.status_code == 200
    projects = list_response.json()
    assert any(p["id"] == project_id for p in projects["projects"])

    # Step 5: Delete the project
    delete_response = await client.delete(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == 204

    # Step 6: Verify project is deleted
    get_deleted_response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )
    assert get_deleted_response.status_code == 404


@pytest.mark.asyncio
async def test_multiple_users_isolation(client: AsyncClient):
    """Test that users can only access their own projects."""
    # Create User 1
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "user1@example.com",
            "password": "User1Pass123!",
            "full_name": "User One",
        },
    )
    login1 = await client.post(
        "/api/v1/auth/login",
        json={"email": "user1@example.com", "password": "User1Pass123!"},
    )
    headers1 = {"Authorization": f"Bearer {login1.json()['access_token']}"}

    # Create User 2
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "user2@example.com",
            "password": "User2Pass123!",
            "full_name": "User Two",
        },
    )
    login2 = await client.post(
        "/api/v1/auth/login",
        json={"email": "user2@example.com", "password": "User2Pass123!"},
    )
    headers2 = {"Authorization": f"Bearer {login2.json()['access_token']}"}

    # User 1 creates a project
    project1 = await client.post(
        "/api/v1/projects",
        json={"name": "User 1 Project"},
        headers=headers1,
    )
    project1_id = project1.json()["id"]

    # User 2 creates a project
    project2 = await client.post(
        "/api/v1/projects",
        json={"name": "User 2 Project"},
        headers=headers2,
    )
    project2_id = project2.json()["id"]

    # User 1 should see only their project
    list1 = await client.get("/api/v1/projects", headers=headers1)
    assert list1.json()["total"] == 1
    assert list1.json()["projects"][0]["name"] == "User 1 Project"

    # User 2 should see only their project
    list2 = await client.get("/api/v1/projects", headers=headers2)
    assert list2.json()["total"] == 1
    assert list2.json()["projects"][0]["name"] == "User 2 Project"

    # User 2 should not be able to access User 1's project
    access_attempt = await client.get(
        f"/api/v1/projects/{project1_id}",
        headers=headers2,
    )
    assert access_attempt.status_code == 403


@pytest.mark.asyncio
async def test_token_refresh_workflow(client: AsyncClient, test_user):
    """Test the complete token refresh workflow."""
    # Login to get tokens
    login_response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "TestPass123!",
        },
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    # Use access token to access protected resource
    headers = {"Authorization": f"Bearer {access_token}"}
    project_response = await client.post(
        "/api/v1/projects",
        json={"name": "Test Project"},
        headers=headers,
    )
    assert project_response.status_code == 201

    # Refresh the tokens
    refresh_response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 200
    new_tokens = refresh_response.json()
    new_access_token = new_tokens["access_token"]

    # Verify new access token works
    new_headers = {"Authorization": f"Bearer {new_access_token}"}
    list_response = await client.get(
        "/api/v1/projects",
        headers=new_headers,
    )
    assert list_response.status_code == 200
    assert list_response.json()["total"] >= 1


@pytest.mark.asyncio
async def test_unauthorized_access_flow(client: AsyncClient):
    """Test that unauthorized access is properly prevented."""
    # Try to access projects without authentication
    response1 = await client.get("/api/v1/projects")
    assert response1.status_code == 403

    # Try to create project without authentication
    response2 = await client.post(
        "/api/v1/projects",
        json={"name": "Unauthorized Project"},
    )
    assert response2.status_code == 403

    # Try with invalid token
    invalid_headers = {"Authorization": "Bearer invalid-token"}
    response3 = await client.get(
        "/api/v1/projects",
        headers=invalid_headers,
    )
    assert response3.status_code == 401


@pytest.mark.asyncio
async def test_create_multiple_projects_workflow(client: AsyncClient, auth_headers):
    """Test creating and managing multiple projects."""
    project_names = ["Project Alpha", "Project Beta", "Project Gamma"]
    created_ids = []

    # Create multiple projects
    for name in project_names:
        response = await client.post(
            "/api/v1/projects",
            json={"name": name, "description": f"Description for {name}"},
            headers=auth_headers,
        )
        assert response.status_code == 201
        created_ids.append(response.json()["id"])

    # List all projects
    list_response = await client.get("/api/v1/projects", headers=auth_headers)
    assert list_response.status_code == 200
    projects = list_response.json()
    assert projects["total"] == 3

    # Verify all project names are present
    project_names_in_list = [p["name"] for p in projects["projects"]]
    for name in project_names:
        assert name in project_names_in_list

    # Update one project
    response = await client.patch(
        f"/api/v1/projects/{created_ids[0]}",
        json={"name": "Updated Alpha"},
        headers=auth_headers,
    )
    assert response.status_code == 200

    # Delete one project
    response = await client.delete(
        f"/api/v1/projects/{created_ids[1]}",
        headers=auth_headers,
    )
    assert response.status_code == 204

    # Verify final state
    final_list = await client.get("/api/v1/projects", headers=auth_headers)
    assert final_list.json()["total"] == 2
