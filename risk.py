"""Risk score. Inputs are 0–1. Thresholds live in config.py."""

from __future__ import annotations

from backend.app import config


def risk_score(zone: float, fatigue: float, stress: float, motion: float, isolation: float) -> float:
    raw = (
        config.WEIGHT_ZONE * zone
        + config.WEIGHT_FATIGUE * fatigue
        + config.WEIGHT_STRESS * stress
        + config.WEIGHT_MOTION * motion
        + config.WEIGHT_ISOLATION * isolation
    )
    return round(raw, 4)


def band(score: float) -> str:
    if score < config.RISK_WARNING:
        return "safe"
    if score < config.RISK_CRITICAL:
        return "warning"
    return "critical"


def contributions(zone: float, fatigue: float, stress: float, motion: float, isolation: float) -> dict[str, float]:
    return {
        "zone": round(config.WEIGHT_ZONE * zone, 4),
        "fatigue": round(config.WEIGHT_FATIGUE * fatigue, 4),
        "stress": round(config.WEIGHT_STRESS * stress, 4),
        "motion_anomaly": round(config.WEIGHT_MOTION * motion, 4),
        "isolation": round(config.WEIGHT_ISOLATION * isolation, 4),
    }
