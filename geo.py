"""Geometry for zones. This module does not load research datasets."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


class CoordinateError(ValueError):
    pass


def validate_latitude(lat: float) -> float:
    if lat is None or lat < -90 or lat > 90:
        raise CoordinateError("latitude out of range")
    return float(lat)


def validate_longitude(lon: float) -> float:
    if lon is None or lon < -180 or lon > 180:
        raise CoordinateError("longitude out of range")
    return float(lon)


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6_371_000.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def point_in_polygon(lat: float, lon: float, points: list[tuple[float, float]]) -> bool:
    """Even-odd ray cast. `points` are (lat, lon)."""
    inside = False
    j = len(points) - 1
    for i in range(len(points)):
        lat_i, lon_i = points[i]
        lat_j, lon_j = points[j]
        if (lon_i > lon) != (lon_j > lon):
            denom = lon_j - lon_i
            if denom == 0:
                j = i
                continue
            cross_lat = (lat_j - lat_i) * (lon - lon_i) / denom + lat_i
            if lat < cross_lat:
                inside = not inside
        j = i
    return inside


@dataclass
class Zone:
    kind: str
    shape: str
    name: str = ""
    id: int | None = None
    lat: float | None = None
    lon: float | None = None
    radius_m: float | None = None
    points: list[tuple[float, float]] = field(default_factory=list)

    def contains(self, lat: float, lon: float) -> bool:
        if self.shape == "circle":
            if self.lat is None or self.lon is None or self.radius_m is None:
                return False
            return haversine_m(lat, lon, self.lat, self.lon) <= self.radius_m
        if len(self.points) < 3:
            return False
        return point_in_polygon(lat, lon, self.points)

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "kind": self.kind,
            "shape": self.shape,
            "lat": self.lat,
            "lon": self.lon,
            "radius_m": self.radius_m,
            "points": [[lat, lon] for lat, lon in self.points],
        }


def classify_zone(lat: float, lon: float, zones: list[Zone]) -> str:
    """Overlap priority: restricted, then patrol, then safe."""
    hits = [zone.kind for zone in zones if zone.contains(lat, lon)]
    for kind in ("restricted", "patrol", "safe"):
        if kind in hits:
            return kind
    return "unclassified"
