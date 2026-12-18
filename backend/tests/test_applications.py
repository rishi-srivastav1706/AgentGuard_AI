def test_create_application(client):
    payload = {
        "name": "AgentGuard Test",
        "description": "Testing application registration",
        "framework": "FastAPI",
        "environment": "Development",
    }

    response = client.post(
        "/api/v1/applications",
        json=payload,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "AgentGuard Test"
    assert data["framework"] == "fastapi"
    assert data["environment"] == "development"
    assert data["status"] == "active"
    assert "id" in data


def test_list_applications(client):
    payload = {
        "name": "Listing Test",
        "framework": "FastAPI",
        "environment": "Testing",
    }

    client.post(
        "/api/v1/applications",
        json=payload,
    )

    response = client.get("/api/v1/applications")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Listing Test"


def test_retrieve_application(client):
    payload = {
        "name": "Retrieval Test",
        "framework": "LangChain",
        "environment": "Development",
    }

    create_response = client.post(
        "/api/v1/applications",
        json=payload,
    )

    application_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/applications/{application_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == application_id
    assert response.json()["name"] == "Retrieval Test"


def test_retrieve_nonexistent_application(client):
    response = client.get(
        "/api/v1/applications/"
        "00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found"


def test_create_application_with_invalid_name(client):
    payload = {
        "name": "A",
        "framework": "FastAPI",
        "environment": "Development",
    }

    response = client.post(
        "/api/v1/applications",
        json=payload,
    )

    assert response.status_code == 422
