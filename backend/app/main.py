import os
import secrets

from fastapi import FastAPI

from app import auth, bookings, events
from app.database import create_session_factory


def create_app(database_url: str | None = None, admin_email: str | None = None) -> FastAPI:
    """Application factory, so tests can use their own database."""
    app = FastAPI(title="Event Ticket Booking System")
    url = database_url or os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
    app.state.session_factory = create_session_factory(url)
    app.state.admin_email = (admin_email or os.getenv("ADMIN_EMAIL", "")).lower()
    # Without JWT_SECRET a random key is used, so tokens expire on restart.
    app.state.jwt_secret = os.getenv("JWT_SECRET") or secrets.token_hex(32)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app
