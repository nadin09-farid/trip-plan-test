"""Step 1 and 2 of the blueprint flow: pick places, apply limits.

Decides WHICH places are allowed into the optimizer:
  - right city
  - can actually be visited inside the opening hours and the day window
  - highest interest score first, while the ticket budget lasts

Later, the 'score' can come from the Recommendation engine instead of this
simple interest matching.
"""
from app.schemas import Place, TripRequest
from app.timeutil import to_minutes


def score_place(place: Place, interests: list[str]) -> int:
    wanted = {i.lower() for i in interests}
    overlap = len(wanted & {t.lower() for t in place.tags})
    return 10 + 15 * overlap + (8 if place.hidden_gem else 0)


def select_candidates(places: list[Place], req: TripRequest) -> list[tuple[Place, int]]:
    day_start = to_minutes(req.day_start)
    day_end = to_minutes(req.day_end)

    pool: list[tuple[Place, int]] = []
    for place in places:
        if place.city.lower() != req.city.lower():
            continue
        earliest_start = max(place.opens, day_start)
        latest_start = min(place.closes, day_end) - place.visit_minutes
        if latest_start < earliest_start:
            continue  # cannot be visited inside today's window
        pool.append((place, score_place(place, req.interests)))

    pool.sort(key=lambda item: item[1], reverse=True)

    chosen: list[tuple[Place, int]] = []
    spent = 0
    max_candidates = req.days * req.max_places_per_day * 2  # keeps the solver fast
    for place, score in pool:
        if len(chosen) >= max_candidates:
            break
        if spent + place.ticket_price_egp > req.budget_egp:
            continue
        chosen.append((place, score))
        spent += place.ticket_price_egp
    return chosen
