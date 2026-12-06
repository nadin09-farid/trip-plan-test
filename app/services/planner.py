"""Step 3 of the blueprint flow: optimize stops and timing with OR-Tools.

The problem, in plain words:
  - Each DAY is a 'vehicle' that starts and ends at the hotel.
  - Each PLACE is a stop with a visit duration and an opening window.
  - Moving between stops costs travel minutes.
  - We want short travel, but visiting good places matters more, so every place
    may be dropped, at a penalty proportional to its score.
OR-Tools searches for the best assignment of places to days and the best order.
"""
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from app.schemas import DayPlan, Place, Stop, TripPlan, TripRequest
from app.services.travel_time import TravelTimeProvider
from app.timeutil import to_hhmm, to_minutes

DROP_PENALTY_PER_SCORE = 50  # skipping a place must cost more than a normal detour


def plan_itinerary(
    candidates: list[tuple[Place, int]],
    req: TripRequest,
    provider: TravelTimeProvider,
    solver_seconds: int = 3,
) -> TripPlan:
    places = [p for p, _ in candidates]
    scores = [s for _, s in candidates]
    day_start = to_minutes(req.day_start)
    day_len = to_minutes(req.day_end) - day_start  # solver time 0 = start of the day

    # Node 0 is the hotel. Nodes 1..n are the candidate places.
    if req.start_lat is not None and req.start_lon is not None:
        hotel = (req.start_lat, req.start_lon)
    else:
        hotel = (sum(p.lat for p in places) / len(places), sum(p.lon for p in places) / len(places))
    points = [hotel] + [(p.lat, p.lon) for p in places]
    travel = provider.matrix(points)
    service = [0] + [p.visit_minutes for p in places]
    n = len(points)

    manager = pywrapcp.RoutingIndexManager(n, req.days, 0)  # n nodes, one vehicle per day, hotel = 0
    routing = pywrapcp.RoutingModel(manager)

    def travel_cost(from_index: int, to_index: int) -> int:
        return travel[manager.IndexToNode(from_index)][manager.IndexToNode(to_index)]

    def time_cost(from_index: int, to_index: int) -> int:
        i, j = manager.IndexToNode(from_index), manager.IndexToNode(to_index)
        return travel[i][j] + service[i]  # travel plus time spent at the place we leave

    travel_cb = routing.RegisterTransitCallback(travel_cost)
    time_cb = routing.RegisterTransitCallback(time_cost)
    routing.SetArcCostEvaluatorOfAllVehicles(travel_cb)  # what we minimise: travel minutes

    # Clock: allow waiting (slack) so a day can pause until a place opens.
    routing.AddDimension(time_cb, day_len, day_len, True, "Time")
    time_dim = routing.GetDimensionOrDie("Time")
    time_dim.SetGlobalSpanCostCoefficient(2)  # gently balances the days

    # Counter: at most max_places_per_day real stops per day (+1 for the return leg).
    routing.AddConstantDimension(1, req.max_places_per_day + 1, True, "Count")

    for node in range(1, n):
        place = places[node - 1]
        index = manager.NodeToIndex(node)
        earliest = max(place.opens - day_start, 0)
        latest = min(place.closes, day_start + day_len) - day_start - place.visit_minutes
        time_dim.CumulVar(index).SetRange(earliest, latest)  # opening hours
        routing.AddDisjunction([index], scores[node - 1] * DROP_PENALTY_PER_SCORE)  # may be skipped

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.FromSeconds(solver_seconds)
    solution = routing.SolveWithParameters(params)

    if solution is None:
        return TripPlan(city=req.city, days=[], total_cost_egp=0, skipped=[p.name for p in places])

    days: list[DayPlan] = []
    visited: set[int] = set()
    for vehicle in range(req.days):
        index = routing.Start(vehicle)
        previous = 0
        stops: list[Stop] = []
        travel_total = 0
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            if node != 0:
                place = places[node - 1]
                arrive = day_start + solution.Min(time_dim.CumulVar(index))
                leg = travel[previous][node]
                stops.append(Stop(
                    order=len(stops) + 1, place_id=place.id, name=place.name, lat=place.lat, lon=place.lon,
                    arrive=to_hhmm(arrive), leave=to_hhmm(arrive + place.visit_minutes),
                    travel_minutes_from_previous=leg, ticket_price_egp=place.ticket_price_egp,
                ))
                travel_total += leg
                previous = node
                visited.add(node)
            index = solution.Value(routing.NextVar(index))
        if stops:
            travel_total += travel[previous][0]  # drive back to the hotel
            days.append(DayPlan(
                day=len(days) + 1, stops=stops, total_travel_minutes=travel_total,
                total_cost_egp=sum(s.ticket_price_egp for s in stops),
            ))

    skipped = [places[i - 1].name for i in range(1, n) if i not in visited]
    return TripPlan(
        city=req.city, days=days,
        total_cost_egp=sum(d.total_cost_egp for d in days), skipped=skipped,
    )
