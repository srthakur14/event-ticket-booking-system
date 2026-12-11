from datetime import datetime, timedelta, timezone


def make_event(code="EV1", days=10, **overrides):
    when = datetime.now(timezone.utc) + timedelta(days=days)
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "Grand Arena",
        "category": "concert",
        "date_time": when.isoformat(),
        "price": 500,
        "seats_available": 100,
    }
    return {**event, **overrides}


def create(client, headers, **kwargs):
    return client.post("/api/events", json=make_event(**kwargs), headers=headers)


def test_events_require_login(client):
    assert client.get("/api/events").status_code == 401


def test_normal_user_cannot_create_event(client, user_headers):
    assert create(client, user_headers).status_code == 403


def test_admin_creates_event(client, admin_headers):
    response = create(client, admin_headers)

    assert response.status_code == 201
    assert response.json()["code"] == "EV1"
    assert response.json()["id"] == 1


def test_duplicate_event_code_is_rejected(client, admin_headers):
    create(client, admin_headers)

    response = create(client, admin_headers, name="Other")

    assert response.status_code == 409
    assert "code" in response.json()["detail"].lower()


def test_negative_seats_are_rejected(client, admin_headers):
    assert create(client, admin_headers, seats_available=-1).status_code == 422


def test_list_shows_only_upcoming_events_soonest_first(client, admin_headers, user_headers):
    create(client, admin_headers, code="LATE", days=20)
    create(client, admin_headers, code="PAST", days=-2)
    create(client, admin_headers, code="SOON", days=2)

    codes = [e["code"] for e in client.get("/api/events", headers=user_headers).json()]

    assert codes == ["SOON", "LATE"]


def test_search_by_name_is_case_insensitive(client, admin_headers, user_headers):
    create(client, admin_headers, code="A", name="Jazz Evening")
    create(client, admin_headers, code="B", name="Tech Summit")

    found = client.get("/api/events/search?name=jazz", headers=user_headers).json()

    assert [e["code"] for e in found] == ["A"]


def test_search_by_venue_and_category(client, admin_headers, user_headers):
    create(client, admin_headers, code="A", venue="Dome", category="sports")
    create(client, admin_headers, code="B", venue="Hall", category="theatre")

    by_venue = client.get("/api/events/search?venue=dome", headers=user_headers).json()
    by_category = client.get("/api/events/search?category=theatre", headers=user_headers).json()

    assert [e["code"] for e in by_venue] == ["A"]
    assert [e["code"] for e in by_category] == ["B"]


def test_search_by_price_range(client, admin_headers, user_headers):
    create(client, admin_headers, code="CHEAP", price=100)
    create(client, admin_headers, code="MID", price=500)
    create(client, admin_headers, code="PRICEY", price=2000)

    found = client.get("/api/events/search?min_price=200&max_price=1000", headers=user_headers).json()

    assert [e["code"] for e in found] == ["MID"]


def test_search_by_date_range(client, admin_headers, user_headers):
    create(client, admin_headers, code="NEAR", days=3)
    create(client, admin_headers, code="FAR", days=30)
    start = (datetime.now(timezone.utc) + timedelta(days=20)).date().isoformat()

    found = client.get(f"/api/events/search?date_from={start}", headers=user_headers).json()

    assert [e["code"] for e in found] == ["FAR"]


def test_admin_updates_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}", json=make_event(name="Renamed"), headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Renamed"


def test_update_to_existing_code_is_rejected(client, admin_headers):
    create(client, admin_headers, code="A")
    second = create(client, admin_headers, code="B").json()["id"]

    response = client.put(f"/api/events/{second}", json=make_event(code="A"), headers=admin_headers)

    assert response.status_code == 409


def test_update_keeping_own_code_is_allowed(client, admin_headers):
    event_id = create(client, admin_headers, code="A").json()["id"]

    response = client.put(f"/api/events/{event_id}", json=make_event(code="A", price=999), headers=admin_headers)

    assert response.status_code == 200


def test_update_unknown_event_returns_404(client, admin_headers):
    assert client.put("/api/events/99", json=make_event(), headers=admin_headers).status_code == 404


def test_normal_user_cannot_update_or_delete(client, admin_headers, user_headers):
    event_id = create(client, admin_headers).json()["id"]

    assert client.put(f"/api/events/{event_id}", json=make_event(), headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event_id}", headers=user_headers).status_code == 403


def test_admin_deletes_event(client, admin_headers):
    event_id = create(client, admin_headers).json()["id"]

    assert client.delete(f"/api/events/{event_id}", headers=admin_headers).status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []
