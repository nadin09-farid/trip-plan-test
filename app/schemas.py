"""Pydantic models: the contract between the Flutter app, FastAPI and the engine.

Pydantic rejects bad input (for example days=0 or a time like "25:99")
before any planning code runs.
"""
import re

from pydantic import BaseModel, Field, field_validator, model_validator

from app.timeutil import to_minutes

TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class Place(BaseModel):
    """One place from the KEMET places data (later: a PostgreSQL row)."""

    id: int
    name: str
    city: str
    lat: float
    lon: float
    tags: list[str] = []
    ticket_price_egp: int = Field(default=0, ge=0)
    visit_minutes: int = Field(gt=0)
    opens: int = Field(ge=0, le=1440, description="Minutes since midnight")
    closes: int = Field(ge=0, le=1440, description="Minutes since midnight")
    hidden_gem: bool = False


class TripRequest(BaseModel):
    """What the user asks for. Maps to 'Profile and trip' in the blueprint."""

    city: str
    days: int = Field(ge=1, le=7)
    budget_egp: int = Field(ge=0, description="Total budget for tickets")
    interests: list[str] = []
    start_lat: float | None = None  # hotel / starting point (optional)
    start_lon: float | None = None
    day_start: str = "09:00"
    day_end: str = "19:00"
    max_places_per_day: int = Field(default=4, ge=1, le=8)

    @field_validator("day_start", "day_end")
    @classmethod
    def check_time_format(cls, value: str) -> str:
        if not TIME_PATTERN.match(value):
            raise ValueError("use HH:MM, for example 09:00")
        return value

    @model_validator(mode="after")
    def check_day_order(self):
        if to_minutes(self.day_end) <= to_minutes(self.day_start):
            raise ValueError("day_end must be later than day_start")
        return self


class Stop(BaseModel):
    order: int
    place_id: int
    name: str
    lat: float
    lon: float
    arrive: str
    leave: str
    travel_minutes_from_previous: int
    ticket_price_egp: int


class DayPlan(BaseModel):
    day: int
    stops: list[Stop]
    total_travel_minutes: int  # includes the legs from and back to the start
    total_cost_egp: int


class TripPlan(BaseModel):
    city: str
    days: list[DayPlan]
    total_cost_egp: int
    skipped: list[str]  # candidates the optimizer could not fit in
