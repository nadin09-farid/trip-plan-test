"""Tests follow the blueprint's checks for trip planning:
budget, opening hours, route feasibility.
"""
import pytest
from fastapi.testclient import TestClient

from app.data.places import PLACES
from app.main import app
from app.schemas import TripRequest
from app.services.travel_time import HaversineTravelTime
from app.services.trip_service import generate_trip
from app.timeutil import to_minutes

PROVIDER = HaversineTravelTime()
BY_ID = {p.id: p for p in PLACES}


def make_plan(**overrides):
    base = dict(city="Cairo", days=2, budget_egp=1000, interests=["history"], max_places_per_day=4)
    base.update(overrides)
    req = TripRequest(**base)
    return req, generate_trip(req, PLACES, PROVIDER, solver_seconds=1)


@pytest.mark.parametrize("budget", [0, 300, 1000, 5000])
def test_total_cost_never_exceeds_budget(budget):
    _, plan = make_plan(budget_egp=budget)
    assert plan.total_cost_egp <= budget


def test_every_stop_is_inside_opening_hours():
    _, plan = make_plan(days=3, budget_egp=3000)
    for day in plan.days:
        for stop in day.stops:
            place = BY_ID[stop.place_id]
            assert to_minutes(stop.arrive) >= place.opens
            assert to_minutes(stop.leave) <= place.closes


def test_each_day_fits_inside_the_day_window():
    req, plan = make_plan(days=3, budget_egp=3000, day_start="09:00", day_end="17:00")
    for day in plan.days:
        assert to_minutes(day.stops[0].arrive) >= to_minutes(req.day_start)
        assert to_minutes(day.stops[-1].leave) <= to_minutes(req.day_end)


def test_visits_are_in_time_order():
    _, plan = make_plan(days=2, budget_egp=2000)
    for day in plan.days:
        arrivals = [to_minutes(s.arrive) for s in day.stops]
        assert arrivals == sorted(arrivals)


def test_max_places_per_day_is_respected():
    _, plan = make_plan(days=2, budget_egp=5000, max_places_per_day=2)
    assert all(len(d.stops) <= 2 for d in plan.days)


def test_no_place_is_visited_twice():
    _, plan = make_plan(days=3, budget_egp=5000)
    ids = [s.place_id for d in plan.days for s in d.stops]
    assert len(ids) == len(set(ids))


def test_interests_steer_the_plan():
    _, plan = make_plan(days=1, budget_egp=1000, interests=["islamic"], max_places_per_day=3)
    tags = [t for d in plan.days for s in d.stops for t in BY_ID[s.place_id].tags]
    assert "islamic" in tags


def test_only_places_from_the_requested_city():
    _, plan = make_plan(city="Luxor", budget_egp=2000)
    assert plan.days
    assert all(BY_ID[s.place_id].city == "Luxor" for d in plan.days for s in d.stops)


def test_unknown_city_gives_an_empty_plan():
    _, plan = make_plan(city="Atlantis")
    assert plan.days == []


def test_api_returns_a_plan():
    client = TestClient(app)
    response = client.post("/trips/generate", json={
        "city": "Cairo", "days": 1, "budget_egp": 800, "interests": ["history"],
    })
    assert response.status_code == 200
    body = response.json()
    assert body["city"] == "Cairo"
    assert body["total_cost_egp"] <= 800


@pytest.mark.parametrize("bad", [
    {"city": "Cairo", "days": 0, "budget_egp": 100},
    {"city": "Cairo", "days": 1, "budget_egp": -5},
    {"city": "Cairo", "days": 1, "budget_egp": 100, "day_start": "25:99"},
    {"city": "Cairo", "days": 1, "budget_egp": 100, "day_start": "18:00", "day_end": "09:00"},
])
def test_api_rejects_invalid_requests(bad):
    assert TestClient(app).post("/trips/generate", json=bad).status_code == 422
