"""HTTP layer for trips. It only receives, validates and delegates.
No planning logic lives here.
"""
from fastapi import APIRouter, Depends

from app.data.places import PLACES
from app.schemas import Place, TripPlan, TripRequest
from app.services.travel_time import HaversineTravelTime, TravelTimeProvider
from app.services.trip_service import generate_trip

router = APIRouter(prefix="/trips", tags=["trips"])


def get_places() -> list[Place]:
    return PLACES  # later: read from PostgreSQL through a repository


def get_travel_provider() -> TravelTimeProvider:
    return HaversineTravelTime()  # later: GoogleRoutesTravelTime


@router.post("/generate", response_model=TripPlan)
def generate(
    req: TripRequest,
    places: list[Place] = Depends(get_places),
    provider: TravelTimeProvider = Depends(get_travel_provider),
) -> TripPlan:
    # A normal (not async) function: FastAPI runs it in a worker thread,
    # so the CPU-heavy solver does not block other requests.
    return generate_trip(req, places, provider)
