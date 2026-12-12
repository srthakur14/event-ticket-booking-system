from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt, field_serializer, field_validator


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    is_admin: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EventIn(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    category: str = Field(min_length=1)
    date_time: datetime
    price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("date_time")
    @classmethod
    def to_naive_utc(cls, value: datetime) -> datetime:
        """Store every date as UTC without tzinfo so comparisons are consistent."""
        if value.tzinfo is not None:
            value = value.astimezone(timezone.utc).replace(tzinfo=None)
        return value


def as_utc(value: datetime) -> datetime:
    """Dates are stored naive (UTC); tell the client explicitly that they are UTC."""
    return value.replace(tzinfo=timezone.utc)


class EventOut(EventIn):
    model_config = ConfigDict(from_attributes=True)

    id: int

    @field_serializer("date_time")
    def serialize_date_time(self, value: datetime) -> datetime:
        return as_utc(value)


class SeatsIn(BaseModel):
    seats: StrictInt = Field(ge=1)


class BookingIn(BaseModel):
    tickets: StrictInt = Field(ge=1)  # whole numbers only


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventOut

    @field_serializer("booked_at")
    def serialize_booked_at(self, value: datetime) -> datetime:
        return as_utc(value)
