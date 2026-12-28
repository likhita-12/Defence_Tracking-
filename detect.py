"""Episode detection on already prepared samples.

Processed replay files are described in DATASETS.md. This module does not
read the raw research datasets.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.app import config
from backend.app.geo import Zone, classify_zone
from backend.app.risk import band, contributions, risk_score


@dataclass
class Sample:
    t: float
    lat: float
    lon: float
    speed_kmh: float
    fatigue: float
    stress: float


@dataclass
class AlertEvent:
    person_id: str
    kind: str
    severity: str
    action: str
    t: float
    episode_start: float


@dataclass
class PersonFrame:
    zone: str
    zone_value: float
    isolation: float
    motion_anomaly: float
    z: float
    risk: float
    band: str
    contributions: dict[str, float]
    nearest_m: float | None


ACTIONS = {
    "restricted": "Leave the restricted zone and report position. This is advice only.",
    "isolation": "Move toward the nearest teammate. Separation has passed the time threshold.",
    "inactivity": "Confirm the person is well. Speed has stayed under the inactivity threshold.",
    "motion": "Review the track. Speed differs from this person's recent pattern.",
    "risk": "Risk is critical. Check each factor and consider the safer route.",
}

SEVERITY = {
    "restricted": "critical",
    "isolation": "warning",
    "inactivity": "warning",
    "motion": "warning",
    "risk": "critical",
}


def _zscore(value: float, history: list[float]) -> float:
    if len(history) < config.Z_MIN_HISTORY:
        return 0.0
    mean = sum(history) / len(history)
    var = sum((item - mean) ** 2 for item in history) / len(history)
    std = var ** 0.5
    if std == 0:
        if value == mean:
            return 0.0
        return config.Z_THRESHOLD + 1
    return (value - mean) / std


def nearest_teammate_m(person_id: str, points: dict[str, tuple[float, float]]) -> float | None:
    lat, lon = points[person_id]
    others = [other for pid, other in points.items() if pid != person_id]
    if not others:
        return None
    from backend.app.geo import haversine_m

    return min(haversine_m(lat, lon, other[0], other[1]) for other in others)


@dataclass
class Analysis:
    frames: list[dict[str, PersonFrame]] = field(default_factory=list)
    alerts: list[AlertEvent] = field(default_factory=list)


def analyze(people: dict[str, list[Sample]], zones: list[Zone]) -> Analysis:
    if not people:
        return Analysis()
    lengths = {len(series) for series in people.values()}
    if len(lengths) != 1:
        raise ValueError("personnel series must share one timeline")
    n = lengths.pop()
    if n == 0:
        return Analysis()
    ids = list(people)
    residuals = {pid: [] for pid in ids}
    for index in range(n):
        speeds = [people[pid][index].speed_kmh for pid in ids]
        mean_speed = sum(speeds) / len(speeds)
        for pid in ids:
            residuals[pid].append(people[pid][index].speed_kmh - mean_speed)

    iso_start = {pid: None for pid in ids}
    still_start = {pid: None for pid in ids}
    active = {(pid, kind): False for pid in ids for kind in SEVERITY}
    frames: list[dict[str, PersonFrame]] = []
    alerts: list[AlertEvent] = []

    for index in range(n):
        points = {pid: (people[pid][index].lat, people[pid][index].lon) for pid in ids}
        frame: dict[str, PersonFrame] = {}
        for pid in ids:
            sample = people[pid][index]
            zone_name = classify_zone(sample.lat, sample.lon, zones)
            zone_value = config.ZONE_VALUES[zone_name]
            distance = nearest_teammate_m(pid, points)
            separated = distance is None or distance > config.ISOLATION_METRES
            if separated:
                if iso_start[pid] is None:
                    iso_start[pid] = sample.t
                isolated = (sample.t - iso_start[pid]) >= config.ISOLATION_SECONDS
            else:
                iso_start[pid] = None
                isolated = False
            if sample.speed_kmh < config.INACTIVITY_KMH:
                if still_start[pid] is None:
                    still_start[pid] = sample.t
                inactive = (sample.t - still_start[pid]) >= config.INACTIVITY_SECONDS
            else:
                still_start[pid] = None
                inactive = False
            window = config.Z_HISTORY_SECONDS
            history = [
                residuals[pid][older]
                for older in range(index)
                if sample.t - people[pid][older].t <= window
            ]
            z_value = _zscore(residuals[pid][index], history)
            motion = min(1.0, abs(z_value) / config.Z_THRESHOLD)
            isolation_value = 1.0 if isolated else 0.0
            score = risk_score(zone_value, sample.fatigue, sample.stress, motion, isolation_value)
            label = band(score)
            frame[pid] = PersonFrame(
                zone=zone_name,
                zone_value=zone_value,
                isolation=isolation_value,
                motion_anomaly=round(motion, 4),
                z=round(z_value, 4),
                risk=score,
                band=label,
                contributions=contributions(zone_value, sample.fatigue, sample.stress, motion, isolation_value),
                nearest_m=None if distance is None else round(distance, 2),
            )
            flags = {
                "restricted": zone_name == "restricted",
                "isolation": isolated,
                "inactivity": inactive,
                "motion": abs(z_value) > config.Z_THRESHOLD,
                "risk": label == "critical",
            }
            for kind, on in flags.items():
                key = (pid, kind)
                if on and not active[key]:
                    start = sample.t
                    if kind == "isolation" and iso_start[pid] is not None:
                        start = iso_start[pid]
                    if kind == "inactivity" and still_start[pid] is not None:
                        start = still_start[pid]
                    alerts.append(
                        AlertEvent(
                            person_id=pid,
                            kind=kind,
                            severity=SEVERITY[kind],
                            action=ACTIONS[kind],
                            t=sample.t,
                            episode_start=start,
                        )
                    )
                    active[key] = True
                elif not on:
                    active[key] = False
        frames.append(frame)
    return Analysis(frames=frames, alerts=alerts)
