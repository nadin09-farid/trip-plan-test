"""Builds Google Maps links for one day of a trip.

Two things, both only text manipulation (no network calls):

1. directions_url(stops): a normal Google Maps link. It needs NO API key.
   Opening it shows the route in Google Maps (website or phone app).
2. embed_url(stops, api_key): a link for the Maps Embed API, which can be shown
   INSIDE our page in an iframe. This one needs an API key.

A "stop" is a dict with "lat" and "lon", as returned by POST /trips/generate.
Stops must already be in visiting order.
"""
from urllib.parse import urlencode


def _point(stop: dict) -> str:
    return f"{stop['lat']:.6f},{stop['lon']:.6f}"


def directions_url(stops: list[dict]) -> str:
    """Google Maps link: first stop = start, last stop = end, others = waypoints."""
    if not stops:
        raise ValueError("a day needs at least one stop")
    if len(stops) == 1:
        return "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": _point(stops[0])})
    params = {
        "api": 1,
        "origin": _point(stops[0]),
        "destination": _point(stops[-1]),
        "travelmode": "driving",
    }
    if len(stops) > 2:
        params["waypoints"] = "|".join(_point(s) for s in stops[1:-1])
    return "https://www.google.com/maps/dir/?" + urlencode(params)


def embed_url(stops: list[dict], api_key: str) -> str:
    """Maps Embed API link (shows the route with lettered markers A, B, C...)."""
    if not stops:
        raise ValueError("a day needs at least one stop")
    if len(stops) == 1:
        params = {"key": api_key, "q": _point(stops[0])}
        return "https://www.google.com/maps/embed/v1/place?" + urlencode(params)
    params = {
        "key": api_key,
        "origin": _point(stops[0]),
        "destination": _point(stops[-1]),
        "mode": "driving",
    }
    if len(stops) > 2:
        params["waypoints"] = "|".join(_point(s) for s in stops[1:-1])
    return "https://www.google.com/maps/embed/v1/directions?" + urlencode(params)

