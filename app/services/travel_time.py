"""Travel time between points.

The planner only needs one thing: a matrix of minutes between every pair of
points. That is the TravelTimeProvider interface.

Today: HaversineTravelTime estimates minutes from straight-line distance, so
the example runs with no API key.
Later: write a GoogleRoutesTravelTime class with the same matrix() method that
calls the Google Routes API (computeRouteMatrix) and caches results in Redis.
The planner will not need to change.
"""
import math
from typing import Protocol

Point = tuple[float, float]  # (latitude, longitude)


class TravelTimeProvider(Protocol):
    def matrix(self, points: list[Point]) -> list[list[int]]:
        """Return minutes[i][j] to travel from points[i] to points[j]."""
        ...


def haversine_km(a: Point, b: Point) -> float:
    """Straight-line distance on the earth's surface, in kilometres."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    d_lat, d_lon = lat2 - lat1, lon2 - lon1
    h = math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lon / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


class HaversineTravelTime:
    def __init__(self, avg_speed_kmh: float = 25.0, detour_factor: float = 1.3, overhead_min: int = 5):
        self.avg_speed_kmh = avg_speed_kmh  # slow on purpose: city traffic
        self.detour_factor = detour_factor  # roads are longer than straight lines
        self.overhead_min = overhead_min    # parking, walking to the entrance

    def matrix(self, points: list[Point]) -> list[list[int]]:
        n = len(points)
        result = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    km = haversine_km(points[i], points[j]) * self.detour_factor
                    result[i][j] = round(km / self.avg_speed_kmh * 60) + self.overhead_min
        return result
