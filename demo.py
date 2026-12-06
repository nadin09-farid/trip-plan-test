"""Run the planner without starting a server: python demo.py"""
from app.data.places import PLACES
from app.schemas import TripRequest
from app.services.travel_time import HaversineTravelTime
from app.services.trip_service import generate_trip

request = TripRequest(
    city="Cairo", days=2, budget_egp=1200,
    interests=["islamic", "history"], max_places_per_day=4,
)
plan = generate_trip(request, PLACES, HaversineTravelTime())

print(f"Trip in {plan.city}: total tickets {plan.total_cost_egp} EGP\n")
for day in plan.days:
    print(f"Day {day.day}  (travel {day.total_travel_minutes} min, tickets {day.total_cost_egp} EGP)")
    for s in day.stops:
        print(f"  {s.arrive}-{s.leave}  {s.name:<32} +{s.travel_minutes_from_previous} min drive, {s.ticket_price_egp} EGP")
    print()
print("Skipped:", ", ".join(plan.skipped) or "none")
