import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    """Each test gets its own empty SQLite database file."""
    app = create_app(f"sqlite:///{tmp_path}/test.db", admin_email="admin@test.com")
    return TestClient(app)


def _login_headers(client, email, password="secret123"):
    client.post("/api/auth/register", json={"email": email, "password": password})
    token = client.post("/api/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    return _login_headers(client, "admin@test.com")


@pytest.fixture
def user_headers(client):
    return _login_headers(client, "user@test.com")
