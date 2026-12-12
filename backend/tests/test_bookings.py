from datetime import datetime, timedelta, timezone


def make_event(code="EV1", days=10, **overrides):
    when = datetime.now(timezone.utc) + timedelta(days=days)
    event = {
        "code": code, "name": "Rock Night", "venue": "Grand Arena", "category": "concert",
        "date_time": when.isoformat(), "price": 500, "seats_available": 10,
    }
    return {**event, **overrides}


def create_event(client, admin_headers, **kwargs):
    return client.post("/api/events", json=make_event(**kwargs), headers=admin_headers).json()["id"]


def book(client, headers, event_id, tickets=2):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_left(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


def other_user_headers(client):
    client.post("/api/auth/register", json={"email": "other@test.com", "password": "secret123"})
    token = client.post("/api/auth/login", json={"email": "other@test.com", "password": "secret123"}).json()
    return {"Authorization": f"Bearer {token['access_token']}"}


# ---------- booking ----------

def test_booking_requires_login(client, admin_headers):
    event_id = create_event(client, admin_headers)

    assert client.post(f"/api/events/{event_id}/book", json={"tickets": 1}).status_code == 401


def test_successful_booking_is_recorded_and_reduces_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = book(client, user_headers, event_id, tickets=3)

    body = response.json()
    assert response.status_code == 201
    assert body["tickets"] == 3
    assert body["total_price"] == 1500
    assert body["status"] == "confirmed"
    assert body["booked_at"]
    assert seats_left(client, user_headers, event_id) == 7


def test_invalid_ticket_counts_are_rejected_and_seats_unchanged(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    for bad in (0, -1, 1.5, "2"):
        response = client.post(f"/api/events/{event_id}/book", json={"tickets": bad}, headers=user_headers)
        assert response.status_code == 422

    assert seats_left(client, user_headers, event_id) == 10


def test_booking_more_than_available_is_rejected(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=2)

    response = book(client, user_headers, event_id, tickets=3)

    assert response.status_code == 400
    assert "seats" in response.json()["detail"].lower()
    assert seats_left(client, user_headers, event_id) == 2


def test_past_event_cannot_be_booked(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, days=-1)

    assert book(client, user_headers, event_id).status_code == 400


def test_booking_unknown_event_returns_404(client, user_headers):
    assert book(client, user_headers, 99).status_code == 404


def test_total_price_keeps_price_at_booking_time(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id, tickets=2)
    client.put(f"/api/events/{event_id}", json=make_event(price=900), headers=admin_headers)

    bookings = client.get("/api/bookings/me", headers=user_headers).json()

    assert bookings[0]["total_price"] == 1000


# ---------- my bookings ----------

def test_my_bookings_lists_only_own_bookings(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id)
    book(client, other_user_headers(client), event_id)

    mine = client.get("/api/bookings/me", headers=user_headers).json()

    assert len(mine) == 1
    assert mine[0]["event"]["name"] == "Rock Night"


# ---------- cancellation ----------

def test_cancel_returns_seats_and_marks_cancelled(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, tickets=4).json()["id"]

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert seats_left(client, user_headers, event_id) == 10


def test_only_owner_can_cancel(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id).json()["id"]

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=other_user_headers(client))

    assert response.status_code == 403
    assert seats_left(client, user_headers, event_id) == 8


def test_booking_cannot_be_cancelled_twice(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id).json()["id"]
    client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 409
    assert seats_left(client, user_headers, event_id) == 10


def test_cannot_cancel_after_event_started(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id).json()["id"]
    client.put(f"/api/events/{event_id}", json=make_event(days=-1), headers=admin_headers)

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 400


def test_cancel_unknown_booking_returns_404(client, user_headers):
    assert client.post("/api/bookings/99/cancel", headers=user_headers).status_code == 404


# ---------- add seats / delete ----------

def test_admin_adds_seats(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60


def test_normal_user_cannot_add_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 5}, headers=user_headers)

    assert response.status_code == 403


def test_add_seats_rejects_invalid_numbers_and_unknown_events(client, admin_headers):
    event_id = create_event(client, admin_headers)

    assert client.post(f"/api/events/{event_id}/add-seats", json={"seats": 0}, headers=admin_headers).status_code == 422
    assert client.post("/api/events/99/add-seats", json={"seats": 5}, headers=admin_headers).status_code == 404


def test_event_with_bookings_cannot_be_deleted(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id)

    assert client.delete(f"/api/events/{event_id}", headers=admin_headers).status_code == 409
