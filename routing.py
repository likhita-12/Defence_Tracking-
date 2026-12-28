"""Safer-route suggestion on a grid. Restricted cells are excluded.

This does not command anyone to move. Thresholds live in config.py.
"""

from __future__ import annotations

import heapq
import math

from backend.app import config
from backend.app.geo import Zone, classify_zone, haversine_m


def _centers(bounds: tuple[float, float, float, float], n: int) -> list[list[tuple[float, float]]]:
    south, west, north, east = bounds
    rows = []
    for i in range(n):
        row = []
        lat = south + (i + 0.5) / n * (north - south)
        for j in range(n):
            lon = west + (j + 0.5) / n * (east - west)
            row.append((lat, lon))
        rows.append(row)
    return rows


def _cell_risk(lat: float, lon: float, zones: list[Zone], people: list[tuple[float, float, float]]) -> float:
    zone_name = classify_zone(lat, lon, zones)
    zone_value = config.ZONE_VALUES[zone_name]
    nearest_risk = 0.0
    nearest = None
    for plat, plon, score in people:
        distance = haversine_m(lat, lon, plat, plon)
        if nearest is None or distance < nearest:
            nearest = distance
            nearest_risk = score / 100
    if nearest is not None and nearest < 250:
        return max(zone_value, nearest_risk)
    return zone_value


def safer_route(
    start: tuple[float, float],
    zones: list[Zone],
    people: list[tuple[float, float, float]],
    bounds: tuple[float, float, float, float] | None = None,
) -> list[list[float]]:
    """A* path to the nearest safe-zone centre. Cost = length * (1 + λ * risk)."""
    bounds = bounds or config.MAP_BOUNDS
    n = config.ROUTE_GRID_N
    grid = _centers(bounds, n)
    safe_targets = [zone for zone in zones if zone.kind == "safe" and zone.lat is not None and zone.lon is not None]
    if not safe_targets:
        return []
    goal_point = min(
        ((zone.lat, zone.lon) for zone in safe_targets),
        key=lambda point: haversine_m(start[0], start[1], point[0], point[1]),
    )

    def nearest_cell(point: tuple[float, float]) -> tuple[int, int]:
        best = (0, 0)
        best_d = None
        for i in range(n):
            for j in range(n):
                distance = haversine_m(point[0], point[1], grid[i][j][0], grid[i][j][1])
                if best_d is None or distance < best_d:
                    best_d = distance
                    best = (i, j)
        return best

    def blocked(i: int, j: int) -> bool:
        lat, lon = grid[i][j]
        return classify_zone(lat, lon, zones) == "restricted"

    start_cell = nearest_cell(start)
    if blocked(*start_cell):
        found = None
        for radius in range(1, n):
            i0, j0 = start_cell
            for i in range(max(0, i0 - radius), min(n, i0 + radius + 1)):
                for j in range(max(0, j0 - radius), min(n, j0 + radius + 1)):
                    if not blocked(i, j):
                        found = (i, j)
                        break
                if found:
                    break
            if found:
                start_cell = found
                break
    goal_cell = nearest_cell(goal_point)
    if blocked(*goal_cell):
        return []

    def heuristic(cell: tuple[int, int]) -> float:
        a = grid[cell[0]][cell[1]]
        b = grid[goal_cell[0]][goal_cell[1]]
        return haversine_m(a[0], a[1], b[0], b[1])

    open_heap: list[tuple[float, tuple[int, int]]] = [(heuristic(start_cell), start_cell)]
    came: dict[tuple[int, int], tuple[int, int]] = {}
    cost = {start_cell: 0.0}
    while open_heap:
        _, current = heapq.heappop(open_heap)
        if current == goal_cell:
            break
        i, j = current
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if not (0 <= ni < n and 0 <= nj < n) or blocked(ni, nj):
                    continue
                step = haversine_m(grid[i][j][0], grid[i][j][1], grid[ni][nj][0], grid[ni][nj][1])
                risk = _cell_risk(grid[ni][nj][0], grid[ni][nj][1], zones, people)
                step_cost = step * (1 + config.ROUTE_LAMBDA * risk)
                nxt = (ni, nj)
                new_cost = cost[current] + step_cost
                if new_cost < cost.get(nxt, math.inf):
                    cost[nxt] = new_cost
                    came[nxt] = current
                    heapq.heappush(open_heap, (new_cost + heuristic(nxt), nxt))
    if goal_cell not in came and goal_cell != start_cell:
        return []
    cursor = goal_cell
    cells = [cursor]
    while cursor != start_cell:
        cursor = came[cursor]
        cells.append(cursor)
    cells.reverse()
    return [[grid[i][j][0], grid[i][j][1]] for i, j in cells]


def heatmap(
    people: list[tuple[float, float, float]],
    zones: list[Zone],
    bounds: tuple[float, float, float, float] | None = None,
) -> list[dict]:
    bounds = bounds or config.MAP_BOUNDS
    n = 24
    grid = _centers(bounds, n)
    cells = []
    for i in range(n):
        for j in range(n):
            lat, lon = grid[i][j]
            zone_name = classify_zone(lat, lon, zones)
            value = _cell_risk(lat, lon, zones, people)
            if zone_name == "restricted":
                value = 1.0
            if value < 0.12 and zone_name == "unclassified":
                continue
            cells.append({"lat": round(lat, 5), "lon": round(lon, 5), "value": round(value, 3)})
    return cells
