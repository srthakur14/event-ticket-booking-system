"""Event endpoints: everyone logged in can view, only admins can change."""
from datetime import date, datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, require_admin
from app.models import Booking, Event
from app.schemas import EventIn, EventOut, SeatsIn

router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(get_current_user)])

DUPLICATE_CODE = "An event with this code already exists"


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def upcoming_events():
    return select(Event).where(Event.date_time > utc_now()).order_by(Event.date_time)


def get_event_or_404(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Event not found")
    return event


def code_taken(db: Session, code: str, ignore_id: int | None = None) -> bool:
    found = db.scalar(select(Event).where(Event.code == code))
    return found is not None and found.id != ignore_id


def save(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:  # two requests used the same code at the same time
        db.rollback()
        raise HTTPException(409, DUPLICATE_CODE)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return db.scalars(upcoming_events()).all()


@router.get("/search", response_model=list[EventOut])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
):
    query = upcoming_events()
    if name:
        query = query.where(Event.name.ilike(f"%{name}%"))
    if venue:
        query = query.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        query = query.where(Event.category.ilike(category))
    if date_from:
        query = query.where(Event.date_time >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.where(Event.date_time <= datetime.combine(date_to, time.max))
    if min_price is not None:
        query = query.where(Event.price >= min_price)
    if max_price is not None:
        query = query.where(Event.price <= max_price)
    return db.scalars(query).all()


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    return get_event_or_404(db, event_id)


@router.post("", response_model=EventOut, status_code=201, dependencies=[Depends(require_admin)])
def create_event(data: EventIn, db: Session = Depends(get_db)):
    if code_taken(db, data.code):
        raise HTTPException(409, DUPLICATE_CODE)
    event = Event(**data.model_dump())
    db.add(event)
    save(db)
    return event


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, data: EventIn, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    if code_taken(db, data.code, ignore_id=event_id):
        raise HTTPException(409, DUPLICATE_CODE)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    save(db)
    return event


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    if db.scalar(select(Booking.id).where(Booking.event_id == event_id).limit(1)):
        raise HTTPException(409, "Event has bookings and cannot be deleted")
    db.delete(event)
    db.commit()


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, data: SeatsIn, db: Session = Depends(get_db)):
    event = get_event_or_404(db, event_id)
    # Increment inside the database so simultaneous requests cannot overwrite each other.
    db.execute(
        update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + data.seats)
    )
    db.commit()
    db.refresh(event)
    return event
