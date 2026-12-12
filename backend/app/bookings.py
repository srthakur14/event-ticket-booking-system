"""Booking and cancellation endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.events import get_event_or_404, utc_now
from app.models import Booking, Event, User
from app.schemas import BookingIn, BookingOut

router = APIRouter(tags=["bookings"])


@router.post("/api/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book_tickets(
    event_id: int,
    data: BookingIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = get_event_or_404(db, event_id)
    if event.date_time <= utc_now():
        raise HTTPException(400, "This event has already started")

    # Take the seats in ONE statement that only succeeds if enough are left,
    # so two people can never book the same last seat.
    reserved = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= data.tickets)
        .values(seats_available=Event.seats_available - data.tickets)
    )
    if reserved.rowcount == 0:
        raise HTTPException(400, f"Not enough seats available ({event.seats_available} left)")

    booking = Booking(
        user_id=user.id,
        event_id=event_id,
        tickets=data.tickets,
        total_price=event.price * data.tickets,
        booked_at=utc_now(),
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    return booking


@router.get("/api/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())
    return db.scalars(query).all()


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(403, "You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise HTTPException(409, "Booking is already cancelled")
    if booking.event.date_time <= utc_now():
        raise HTTPException(400, "The event has already started")

    booking.status = "cancelled"
    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    return booking
