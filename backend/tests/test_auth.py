USER = {"email": "shani@test.com", "password": "secret123"}


def test_register_creates_user_without_exposing_password(client):
    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "email": USER["email"], "is_admin": False}


def test_configured_admin_email_becomes_admin(client):
    response = client.post("/api/auth/register", json={**USER, "email": "admin@test.com"})

    assert response.json()["is_admin"] is True


def test_duplicate_email_is_rejected(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 409


def test_short_password_is_rejected(client):
    response = client.post("/api/auth/register", json={**USER, "password": "123"})

    assert response.status_code == 422


def test_login_returns_token(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_with_wrong_password_is_rejected(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json={**USER, "password": "wrongpass"})

    assert response.status_code == 401


def test_me_returns_logged_in_user(client, user_headers):
    response = client.get("/api/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@test.com"


def test_me_requires_login(client):
    assert client.get("/api/auth/me").status_code == 401
