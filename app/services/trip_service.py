"""The one function the API calls. It wires the steps together in order:
pick places and apply limits (selection.py), then optimize (planner.py).
"""
from app.schemas import Place, TripPlan, TripRequest
from app.services.planner import plan_itinerary
from app.services.selection import select_candidates
from app.services.travel_time import TravelTimeProvider


def generate_trip(
    req: TripRequest,
    places: list[Place],
    provider: TravelTimeProvider,
    solver_seconds: int = 3,
) -> TripPlan:
    candidates = select_candidates(places, req)
    if not candidates:
        return TripPlan(city=req.city, days=[], total_cost_egp=0, skipped=[])
    return plan_itinerary(candidates, req, provider, solver_seconds)
