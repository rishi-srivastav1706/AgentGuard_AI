def registration_payload():
    return {
        "email": "developer@example.com",
        "password": "StrongPassword123!",
        "full_name": "Test Developer",
        "organization_name": "Test Organization",
    }


def test_register_creates_account(client):
    response = client.post(
        "/api/v1/auth/register",
        json=registration_payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "developer@example.com"
    assert data["user"]["full_name"] == "Test Developer"
    assert data["organization_id"]

    assert "password_hash" not in data["user"]


def test_register_rejects_duplicate_email(client):
    payload = registration_payload()

    first_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_returns_access_token(client):
    client.post(
        "/api/v1/auth/register",
        json=registration_payload(),
    )

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "developer@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["user"]["email"] == "developer@example.com"


def test_login_rejects_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json=registration_payload(),
    )

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "developer@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_me_requires_authentication(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_user(client):
    client.post(
        "/api/v1/auth/register",
        json=registration_payload(),
    )

    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "developer@example.com",
            "password": "StrongPassword123!",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "developer@example.com"
    assert "password_hash" not in response.json()