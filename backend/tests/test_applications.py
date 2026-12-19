def register_test_user(
    client,
    email="developer@example.com",
    organization_name="Test Organization",
):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123!",
            "full_name": "Test Developer",
            "organization_name": organization_name,
        },
    )

    assert response.status_code == 201

    data = response.json()

    return {
        "Authorization": f"Bearer {data['access_token']}",
        "X-Organization-ID": data["organization_id"],
    }


def test_create_application(client):
    headers = register_test_user(client)

    payload = {
        "name": "AgentGuard Test",
        "description": "Testing application registration",
        "framework": "FastAPI",
        "environment": "Development",
    }

    response = client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "AgentGuard Test"
    assert data["framework"] == "fastapi"
    assert data["environment"] == "development"
    assert data["status"] == "active"
    assert "id" in data


def test_list_applications(client):
    headers = register_test_user(client)

    payload = {
        "name": "Listing Test",
        "framework": "FastAPI",
        "environment": "Testing",
    }

    create_response = client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert create_response.status_code == 201

    response = client.get(
        "/api/v1/applications",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Listing Test"


def test_retrieve_application(client):
    headers = register_test_user(client)

    payload = {
        "name": "Retrieval Test",
        "framework": "LangChain",
        "environment": "Development",
    }

    create_response = client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert create_response.status_code == 201

    application_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/applications/{application_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == application_id
    assert response.json()["name"] == "Retrieval Test"


def test_retrieve_nonexistent_application(client):
    headers = register_test_user(client)

    response = client.get(
        "/api/v1/applications/"
        "00000000-0000-0000-0000-000000000001",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found"


def test_create_application_with_invalid_name(client):
    headers = register_test_user(client)

    payload = {
        "name": "A",
        "framework": "FastAPI",
        "environment": "Development",
    }

    response = client.post(
        "/api/v1/applications",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 422


def test_create_application_requires_authentication(client):
    response = client.post(
        "/api/v1/applications",
        json={
            "name": "Unauthorized Test",
            "framework": "FastAPI",
            "environment": "Development",
        },
        headers={
            "X-Organization-ID":
                "00000000-0000-0000-0000-000000000001",
        },
    )

    assert response.status_code == 401


def test_list_applications_requires_authentication(client):
    response = client.get(
        "/api/v1/applications",
        headers={
            "X-Organization-ID":
                "00000000-0000-0000-0000-000000000001",
        },
    )

    assert response.status_code == 401


def test_organization_cannot_access_another_organizations_application(
    client,
):
    first_headers = register_test_user(
        client,
        email="first@example.com",
        organization_name="First Organization",
    )

    create_response = client.post(
        "/api/v1/applications",
        json={
            "name": "Private Application",
            "framework": "FastAPI",
            "environment": "Development",
        },
        headers=first_headers,
    )

    assert create_response.status_code == 201

    application_id = create_response.json()["id"]

    second_headers = register_test_user(
        client,
        email="second@example.com",
        organization_name="Second Organization",
    )

    response = client.get(
        f"/api/v1/applications/{application_id}",
        headers=second_headers,
    )

    assert response.status_code == 404


def test_organization_only_lists_its_own_applications(client):
    first_headers = register_test_user(
        client,
        email="first@example.com",
        organization_name="First Organization",
    )

    second_headers = register_test_user(
        client,
        email="second@example.com",
        organization_name="Second Organization",
    )

    client.post(
        "/api/v1/applications",
        json={
            "name": "First Application",
            "framework": "FastAPI",
            "environment": "Development",
        },
        headers=first_headers,
    )

    client.post(
        "/api/v1/applications",
        json={
            "name": "Second Application",
            "framework": "LangChain",
            "environment": "Testing",
        },
        headers=second_headers,
    )

    response = client.get(
        "/api/v1/applications",
        headers=first_headers,
    )

    assert response.status_code == 200

    applications = response.json()

    assert len(applications) == 1
    assert applications[0]["name"] == "First Application"
