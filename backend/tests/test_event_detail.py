from datetime import datetime, timedelta, timezone


def make_event(code="EV1"):
    when = datetime.now(timezone.utc) + timedelta(days=10)
    return {
        "code": code, "name": "Rock Night", "venue": "Grand Arena", "category": "concert",
        "date_time": when.isoformat(), "price": 500, "seats_available": 100,
    }


def test_get_event_returns_its_details(client, admin_headers, user_headers):
    event_id = client.post("/api/events", json=make_event(), headers=admin_headers).json()["id"]

    response = client.get(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["id"] == event_id
    assert response.json()["name"] == "Rock Night"


def test_get_unknown_event_returns_404(client, user_headers):
    assert client.get("/api/events/99", headers=user_headers).status_code == 404


def test_get_event_requires_login(client, admin_headers):
    event_id = client.post("/api/events", json=make_event(), headers=admin_headers).json()["id"]

    assert client.get(f"/api/events/{event_id}").status_code == 401
